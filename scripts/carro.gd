class_name Carro
extends RigidBody3D
## Carro arcade com suspensão por raycast (uma por roda).
## Cada roda lê o tipo de piso em que está (metadado "piso" no corpo atingido)
## e aplica a aderência da preparação para aquele piso.

signal piso_mudou(piso: String)

@export var preparacao: Preparacao

const MASSA := 1150.0
const RAIO_RODA := 0.33
const GRAVIDADE := 9.8
const VELOCIDADE_RE := 30.0 # km/h
## Abaixo desta velocidade (km/h) o carro conta como parado.
const VELOCIDADE_PARADO := 1.5
## Tempo segurando S já parado até engatar a ré, quando a frenagem veio do movimento.
const ATRASO_RE := 1.0

## Modelo 3D (gerado por ferramentas/blender/gerar_vetra_sabia.py). Sem ele,
## o carro volta a ser desenhado com caixas.
const MODELO := "res://modelos/carros/vetra_sabia.glb"
## Altura do chão do modelo em relação ao corpo com a suspensão em repouso
## (preparação de asfalto). Com a de terra o carro fica mais alto sozinho.
const ALTURA_MODELO := -0.60
## Nós das rodas no modelo, na mesma ordem de POSICOES.
const RODAS_MODELO := ["roda_de", "roda_dd", "roda_te", "roda_td"]

## Posições das rodas no corpo do carro (frente = -Z).
const POSICOES := [
	Vector3(-0.82, -0.05, -1.30), # dianteira esquerda
	Vector3(0.82, -0.05, -1.30),  # dianteira direita
	Vector3(-0.82, -0.05, 1.25),  # traseira esquerda
	Vector3(0.82, -0.05, 1.25),   # traseira direita
]

var controle_ativo := true
var esterco_atual := 0.0 # graus, positivo = direita
var marcha := 1 # -1 = ré
var em_re := false
var piso_atual := "asfalto"
var rodas_no_chao := 0
var derrapando := false

var _comp := [0.0, 0.0, 0.0, 0.0]   # distância até o chão de cada roda
var _no_chao := [false, false, false, false]
var _giro := [0.0, 0.0, 0.0, 0.0]
var _visuais: Array[Node3D] = []     # pivô de esterço de cada roda
var _giros: Array[Node3D] = []       # nó que gira com a roda
var _teleporte_pendente := false
var _teleporte_destino := Transform3D()
var _luz_freio: StandardMaterial3D
var _freio_desde_movimento := false # S está sendo segurado desde antes de parar
var _espera_re := 0.0


func _ready() -> void:
	mass = MASSA
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3(0, -0.4, 0.05)
	can_sleep = false
	continuous_cd = true
	angular_damp = 0.6
	collision_layer = 2
	collision_mask = 1
	var mat := PhysicsMaterial.new()
	mat.friction = 0.3
	physics_material_override = mat
	_montar_visual()


func aplicar_preparacao(p: Preparacao) -> void:
	preparacao = p


func velocidade_kmh() -> float:
	return linear_velocity.dot(-global_transform.basis.z) * 3.6


func teleportar(destino: Transform3D) -> void:
	_teleporte_destino = destino
	_teleporte_pendente = true


func _integrate_forces(state: PhysicsDirectBodyState3D) -> void:
	if _teleporte_pendente:
		state.transform = _teleporte_destino
		state.linear_velocity = Vector3.ZERO
		state.angular_velocity = Vector3.ZERO
		_teleporte_pendente = false


func _physics_process(delta: float) -> void:
	if preparacao == null:
		return
	var p := preparacao
	var base := global_transform.basis
	var up := base.y
	var frente := -base.z
	var vel_kmh := velocidade_kmh()
	var veloc := absf(vel_kmh)

	# --- Entrada ---
	var acel := 0.0
	var freio := 0.0
	var direcao := 0.0
	var freio_mao := false
	if controle_ativo:
		acel = Input.get_action_strength("acelerar")
		freio = Input.get_action_strength("frear")
		direcao = Input.get_action_strength("direita") - Input.get_action_strength("esquerda")
		freio_mao = Input.is_action_pressed("freio_de_mao")

	# --- Direção: menos esterço em velocidade alta ---
	var t_vel := clampf(veloc / 140.0, 0.0, 1.0)
	var esterco_alvo := direcao * lerpf(p.esterco_maximo, p.esterco_em_alta, t_vel)
	esterco_atual = move_toward(esterco_atual, esterco_alvo, 140.0 * delta)

	# --- Câmbio automático ---
	marcha = p.marchas.size()
	for i in p.marchas.size():
		if veloc < p.marchas[i] - 2.0:
			marcha = i + 1
			break

	# --- Freio e marcha à ré ---
	# Segurando S em movimento: freia até parar. Parado, continuando a segurar,
	# engata a ré depois de ATRASO_RE. Se soltar e apertar S de novo já parado,
	# engata a ré na hora.
	var freio_apertado := freio > 0.05
	var acel_apertado := acel > 0.05
	var parado := veloc < VELOCIDADE_PARADO
	if not freio_apertado:
		_freio_desde_movimento = false
		_espera_re = 0.0
	if acel_apertado:
		em_re = false
	elif em_re and vel_kmh > 5.0:
		em_re = false # o carro está indo para a frente (descida, empurrão)
	if freio_apertado and not em_re and not parado and vel_kmh > 0.0:
		_freio_desde_movimento = true
	if freio_apertado and parado and not em_re:
		if _freio_desde_movimento:
			_espera_re += delta
			if _espera_re >= ATRASO_RE:
				em_re = true
		else:
			em_re = true

	# --- Força do motor (marchas curtas = mais força na mesma velocidade) ---
	var forca_total := 0.0
	var dando_re := false
	var intensidade_freio := 0.0
	if acel_apertado and vel_kmh > -VELOCIDADE_PARADO:
		var teto := p.marchas[marcha - 1]
		var mult := 1.6 * sqrt(40.0 / teto)
		var corte := clampf(1.0 - pow(veloc / p.velocidade_maxima, 2.0), 0.0, 1.0)
		forca_total = p.forca_motor * mult * corte * acel
	elif acel_apertado:
		# W andando de ré: freia primeiro.
		intensidade_freio = acel
	elif em_re and freio_apertado:
		dando_re = true
		var corte_re := clampf(1.0 - veloc / VELOCIDADE_RE, 0.0, 1.0)
		forca_total = -p.forca_motor * 0.5 * corte_re * freio
	elif freio_apertado:
		# Freando, ou parado esperando a ré engatar (segura o carro).
		intensidade_freio = freio
	if em_re:
		marcha = -1
	var freando := intensidade_freio > 0.0
	var forca_freio_roda := MASSA * GRAVIDADE * 1.1 * intensidade_freio / 4.0

	# --- Rodas ---
	var space := get_world_3d().direct_space_state
	var comprimento := p.curso_suspensao + RAIO_RODA
	var massa_roda := MASSA / 4.0
	rodas_no_chao = 0
	var pisos := {}
	derrapando = false

	for i in 4:
		var local: Vector3 = POSICOES[i]
		var origem := global_transform * local
		var q := PhysicsRayQueryParameters3D.create(origem, origem - up * comprimento, 1)
		q.exclude = [get_rid()]
		var hit := space.intersect_ray(q)
		if hit.is_empty():
			_no_chao[i] = false
			_comp[i] = comprimento
			continue
		var ponto: Vector3 = hit["position"]
		var dist := origem.distance_to(ponto)
		_no_chao[i] = true
		_comp[i] = dist
		rodas_no_chao += 1

		var piso := "asfalto"
		var corpo: Object = hit["collider"]
		if corpo != null and corpo.has_meta("piso"):
			piso = str(corpo.get_meta("piso"))
		pisos[piso] = int(pisos.get(piso, 0)) + 1

		# Mola e amortecedor
		var compressao := comprimento - dist
		var offset := ponto - global_position
		var vel_ponto := linear_velocity + angular_velocity.cross(offset)
		var vel_mola := vel_ponto.dot(up)
		var f_mola := p.rigidez_mola * compressao - p.amortecimento * vel_mola
		f_mola = clampf(f_mola, 0.0, MASSA * GRAVIDADE * 2.5)
		apply_force(up * f_mola, offset)

		# Direção da roda
		var dianteira := i < 2
		var frente_roda := frente
		if dianteira:
			frente_roda = frente.rotated(up, -deg_to_rad(esterco_atual))
		var lado := frente_roda.cross(up).normalized()
		var v_lat := vel_ponto.dot(lado)
		var v_long := vel_ponto.dot(frente_roda)

		# Aderência disponível nesta roda
		var mu := p.aderencia_no(piso)
		if freio_mao and not dianteira:
			mu *= p.aderencia_freio_de_mao
		var limite := mu * f_mola

		# Força lateral: tenta anular o deslizamento lateral
		var f_lat := -v_lat * massa_roda / delta * 0.85

		# Força longitudinal: motor, freio, freio de mão e rolamento
		var f_long := 0.0
		var parte_motor := p.tracao_dianteira if dianteira else (1.0 - p.tracao_dianteira)
		f_long += forca_total * parte_motor * 0.5
		if freando:
			f_long -= signf(v_long) * minf(forca_freio_roda, absf(v_long) * massa_roda / delta)
		if freio_mao and not dianteira:
			f_long -= signf(v_long) * minf(MASSA * GRAVIDADE * 0.5, absf(v_long) * massa_roda / delta)
		f_long -= v_long * 6.0

		# Círculo de atrito: a soma não passa do limite do pneu
		var f := Vector2(f_long, f_lat)
		if f.length() > limite:
			f = f.normalized() * limite
			if absf(v_lat) > 2.0:
				derrapando = true

		# Aplica perto da altura do centro de massa para o carro não capotar à toa
		var ponto_forca := ponto + up * 0.4 - global_position
		apply_force(frente_roda * f.x + lado * f.y, ponto_forca)

		_giro[i] += v_long / RAIO_RODA * delta

	# Piso predominante
	var novo_piso := piso_atual
	var maior := 0
	for k in pisos.keys():
		if int(pisos[k]) > maior:
			maior = int(pisos[k])
			novo_piso = str(k)
	if novo_piso != piso_atual:
		piso_atual = novo_piso
		piso_mudou.emit(piso_atual)

	# Arrasto do ar e pressão aerodinâmica
	var v := linear_velocity
	apply_central_force(-v * v.length() * 0.42)
	if rodas_no_chao > 0:
		apply_central_force(-up * v.length() * 18.0)
	else:
		# No ar: endireita o carro devagar
		var eixo := up.cross(Vector3.UP)
		apply_torque(eixo * MASSA * 6.0 - angular_velocity * MASSA * 0.6)

	_atualizar_visual(dando_re or freando)


# ---------------------------------------------------------------- visual

func _montar_visual() -> void:
	var col := CollisionShape3D.new()
	var caixa := BoxShape3D.new()
	caixa.size = Vector3(1.75, 0.55, 4.15)
	col.shape = caixa
	col.position = Vector3(0, 0.05, 0)
	add_child(col)
	var col2 := CollisionShape3D.new()
	var caixa2 := BoxShape3D.new()
	caixa2.size = Vector3(1.5, 0.45, 2.5)
	col2.shape = caixa2
	col2.position = Vector3(0, 0.52, 0.55)
	add_child(col2)

	var modelo := _carregar_modelo()
	var altura_farol := 0.04 if modelo else 0.1
	for lado in [-0.6, 0.6]:
		var luz := SpotLight3D.new()
		luz.position = Vector3(lado, altura_farol, -2.1)
		luz.spot_range = 60.0
		luz.spot_angle = 28.0
		luz.light_energy = 6.0
		luz.light_color = Color(1, 0.95, 0.85)
		luz.rotation_degrees = Vector3(-4, 0, 0)
		add_child(luz)

	for i in 4:
		var pivo := Node3D.new()
		pivo.position = POSICOES[i]
		add_child(pivo)
		var giro := Node3D.new()
		pivo.add_child(giro)
		_visuais.append(pivo)
		_giros.append(giro)
		var roda: Node3D = modelo.find_child(RODAS_MODELO[i], true, false) if modelo else null
		if roda:
			# A roda passa a seguir a suspensão e o esterço. O modelo põe as rodas
			# um pouco para dentro da posição da física (só no visual).
			var dx := roda.position.x - float(POSICOES[i].x)
			roda.get_parent().remove_child(roda)
			giro.add_child(roda)
			roda.transform = Transform3D(Basis.IDENTITY, Vector3(dx, 0, 0))
		else:
			_roda_caixas(giro)


## Instancia o modelo 3D e prepara as luzes. Retorna null se não houver modelo.
func _carregar_modelo() -> Node3D:
	if not ResourceLoader.exists(MODELO):
		_carroceria_caixas()
		return null
	var modelo: Node3D = (load(MODELO) as PackedScene).instantiate()
	modelo.name = "Modelo"
	modelo.position = Vector3(0, ALTURA_MODELO, 0)
	add_child(modelo)
	var lanternas := modelo.find_child("lanternas", true, false) as MeshInstance3D
	if lanternas:
		var base := lanternas.get_active_material(0) as StandardMaterial3D
		_luz_freio = base.duplicate() if base else StandardMaterial3D.new()
		_luz_freio.emission_enabled = true
		_luz_freio.emission = Color(1, 0.12, 0.08)
		lanternas.material_override = _luz_freio
	else:
		_luz_freio = StandardMaterial3D.new()
	return modelo


func _carroceria_caixas() -> void:
	var pintura := StandardMaterial3D.new()
	pintura.albedo_color = Color(0.85, 0.32, 0.1)
	pintura.metallic = 0.4
	pintura.roughness = 0.35
	_caixa(Vector3(1.75, 0.5, 4.1), Vector3(0, 0.05, 0), pintura)
	var vidro := StandardMaterial3D.new()
	vidro.albedo_color = Color(0.08, 0.1, 0.14)
	vidro.roughness = 0.1
	vidro.metallic = 0.6
	_caixa(Vector3(1.45, 0.45, 1.9), Vector3(0, 0.5, 0.25), vidro)

	var farol := StandardMaterial3D.new()
	farol.albedo_color = Color(1, 0.95, 0.8)
	farol.emission_enabled = true
	farol.emission = Color(1, 0.95, 0.8)
	farol.emission_energy_multiplier = 3.0
	_caixa(Vector3(0.35, 0.12, 0.05), Vector3(-0.6, 0.1, -2.06), farol)
	_caixa(Vector3(0.35, 0.12, 0.05), Vector3(0.6, 0.1, -2.06), farol)
	_luz_freio = StandardMaterial3D.new()
	_luz_freio.albedo_color = Color(0.5, 0.02, 0.02)
	_luz_freio.emission_enabled = true
	_luz_freio.emission = Color(1, 0.05, 0.05)
	_luz_freio.emission_energy_multiplier = 0.6
	_caixa(Vector3(0.4, 0.12, 0.05), Vector3(-0.6, 0.12, 2.06), _luz_freio)
	_caixa(Vector3(0.4, 0.12, 0.05), Vector3(0.6, 0.12, 2.06), _luz_freio)


func _roda_caixas(giro: Node3D) -> void:
	var borracha := StandardMaterial3D.new()
	borracha.albedo_color = Color(0.06, 0.06, 0.06)
	var aro := StandardMaterial3D.new()
	aro.albedo_color = Color(0.75, 0.75, 0.78)
	aro.metallic = 0.8
	var pneu := MeshInstance3D.new()
	var cil := CylinderMesh.new()
	cil.top_radius = RAIO_RODA
	cil.bottom_radius = RAIO_RODA
	cil.height = 0.26
	pneu.mesh = cil
	pneu.material_override = borracha
	pneu.rotation_degrees = Vector3(0, 0, 90)
	giro.add_child(pneu)
	var raio := MeshInstance3D.new()
	var bx := BoxMesh.new()
	bx.size = Vector3(0.27, 0.5, 0.08)
	raio.mesh = bx
	raio.material_override = aro
	giro.add_child(raio)


func _caixa(tamanho: Vector3, pos: Vector3, mat: Material) -> void:
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = tamanho
	m.mesh = b
	m.position = pos
	m.material_override = mat
	add_child(m)


func _atualizar_visual(freando: bool) -> void:
	for i in 4:
		var local: Vector3 = POSICOES[i]
		var pivo := _visuais[i]
		pivo.position = local - Vector3.UP * (float(_comp[i]) - RAIO_RODA)
		if i < 2:
			pivo.rotation.y = -deg_to_rad(esterco_atual)
		_giros[i].rotation.x = -float(_giro[i])
	_luz_freio.emission_energy_multiplier = 4.0 if freando else 0.6
