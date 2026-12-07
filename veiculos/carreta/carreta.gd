class_name Carreta
extends RigidBody3D
## Semirreboque (docs/caminhoes.md): um veículo próprio, sem motor, que fica
## onde foi deixado e engata na quinta roda de um cavalo mecânico. A física é a
## mesma das rodas do carro (RodaVeiculo), sem tração. Desengatada, a frente
## fica sobre os pés de apoio e as rodas ficam freadas; engatada, uma
## articulação liga o pino-rei à quinta roda (gira livre para os lados, pouco
## para cima e para baixo) e a carreta freia junto com o cavalo, com a força
## fixa da ficha (carregada, freia mais longe). O chão da carreta é cenário
## (camada 1): os carros sobem pelas rampas e andam nos dois andares, e o peso
## deles pesa sobre ela (RodaVeiculo devolve as forças ao chão que se move).
##
## Contrato:
##   recebe   um ModeloCarreta (antes de entrar na cena)
##   oferece  engatar(cavalo, assistido), desengatar(), trator, rampas,
##            proximas_rampas(), velocidade_kmh(), teleportar(),
##            procurar_engate(cavalo) (estático), mais_proxima(posicao, raio),
##            para_dicionario() e restaurar(dados) (o save, seção "carretas")
##   emite    estado_mudou (engatou, desengatou ou mudou as rampas)

signal estado_mudou

const GRUPO := "carretas"
## Engate realista: o pino-rei a até esta distância da quinta roda (no plano),
## com o cavalo e a carreta alinhados até este ângulo e o cavalo quase parado.
const DISTANCIA_ENGATE := 0.5
const ANGULO_ENGATE := 30.0
## Engate assistido: basta parar perto; o jogo alinha a carreta.
const DISTANCIA_ASSISTIDO := 3.0
const ANGULO_ASSISTIDO := 45.0
## Diferença de altura que o engate aceita entre o pino-rei e a quinta roda.
const ALTURA_ENGATE := 0.4
## Até onde (m, da quinta roda ao pino-rei) o engate enxerga a carreta para
## orientar o jogador.
const RAIO_PROCURA := 8.0
## Velocidade máxima do cavalo para engatar, desengatar e mexer nas rampas, em km/h.
const VELOCIDADE_MANOBRA := 3.0
## Andando acima disto (km/h), as rampas recolhem sozinhas.
const VELOCIDADE_RECOLHE := 5.0
## Segundos para uma rampa ir de uma posição à outra.
const DURACAO_RAMPA := 1.5
## Folga da articulação para cima e para baixo e de lado (graus).
const FOLGA_ARFAGEM := 10.0
const FOLGA_ROLAGEM := 5.0
## Pés de apoio: rodinhas duras que seguram a frente parada.
const RAIO_PE := 0.08
const RIGIDEZ_PES := 600000.0
const AMORTECIMENTO_PES := 60000.0
const PIVOS := ["rampa_traseira", "secao_superior"]
## Até onde (m) o carro alcança as rampas de uma carreta parada, e até onde o
## cavalo ganha a dica de engate.
const RAIO_RAMPAS := 20.0
const RAIO_DICA := 10.0

## Engate assistido (opção do jogador, em Salvamento "opcoes").
static var engate_assistido := false

@export var modelo: ModeloCarreta

## Cavalo engatado (null = desengatada).
var trator: Carro
var rampas: ModeloCarreta.Rampas = ModeloCarreta.Rampas.RECOLHIDAS
var rodas: Array[RodaVeiculo] = []
var pes: Array[RodaVeiculo] = []
## Ângulo atual de cada pivô (graus), que anda até o da posição das rampas.
var angulos: Dictionary = {}
var rodas_no_chao := 0

var _junta: Generic6DOFJoint3D
var _prep_rodas := Preparacao.new()
var _prep_pes := Preparacao.new()
var _quadro := RodaVeiculo.Quadro.new()
## nome do pivô → {"base": Transform3D, "formas": [CollisionShape3D], "locais": [Transform3D]}
var _pivos_colisao: Dictionary = {}
## nome do pivô → [Node3D do modelo, Transform3D de repouso]
var _pivos_visuais: Dictionary = {}
var _rodas_visuais: Array[Node3D] = []
var _bases_rodas: Array[Vector3] = []
var _no_pes: Node3D
var _teleporte_pendente := false
var _teleporte_destino := Transform3D()


func _ready() -> void:
	add_to_group(GRUPO)
	mass = modelo.massa
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = modelo.centro_massa
	can_sleep = false
	angular_damp = 0.6
	linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	linear_damp = 0.0
	# O chão da carreta é cenário: as rodas dos carros o enxergam.
	collision_layer = 1
	collision_mask = 1 | 2
	set_meta("piso", Pisos.ASFALTO)
	var mat := PhysicsMaterial.new()
	mat.friction = 0.6
	physics_material_override = mat

	_prep_rodas.curso_suspensao = modelo.curso
	_prep_rodas.rigidez_mola = modelo.rigidez_mola
	_prep_rodas.amortecimento = modelo.amortecimento
	_prep_pes.curso_suspensao = modelo.pes_curso
	_prep_pes.rigidez_mola = RIGIDEZ_PES
	_prep_pes.amortecimento = AMORTECIMENTO_PES
	for posicao in modelo.posicoes_rodas():
		rodas.append(RodaVeiculo.new(posicao, modelo.raio_roda, false))
	for lado in [-1.0, 1.0]:
		pes.append(RodaVeiculo.new(Vector3(lado * modelo.pes_x, modelo.pes_altura, modelo.pes_z), RAIO_PE, false))
	_montar_colisao()
	_montar_visual()
	for nome: String in PIVOS:
		angulos[nome] = _angulo_alvo(nome)
	_aplicar_pivos()


## Cria uma carreta do modelo, pronta para pôr na cena.
static func criar(novo: ModeloCarreta) -> Carreta:
	var c := Carreta.new()
	c.modelo = novo
	c.name = "Carreta"
	return c


func engatada() -> bool:
	return trator != null and is_instance_valid(trator)


func velocidade_kmh() -> float:
	return linear_velocity.length() * 3.6


## Posição do pino-rei no mundo.
func pino_rei() -> Vector3:
	return global_position


## Põe a carreta num lugar, parada (use desengatada).
func teleportar(destino: Transform3D) -> void:
	_teleporte_pendente = true
	_teleporte_destino = destino
	global_transform = destino


func _integrate_forces(state: PhysicsDirectBodyState3D) -> void:
	if _teleporte_pendente:
		state.transform = _teleporte_destino
		state.linear_velocity = Vector3.ZERO
		state.angular_velocity = Vector3.ZERO
		_teleporte_pendente = false


## Onde está e como estão as rampas, para o save.
func para_dicionario() -> Dictionary:
	var p := global_position
	var frente := -global_basis.z
	return {
		"modelo": modelo.id(),
		"posicao": [p.x, p.y, p.z],
		"angulo": atan2(-frente.x, -frente.z),
		"rampas": int(rampas),
	}


## Volta ao lugar salvo por para_dicionario() (use depois de pôr na cena).
func restaurar(dados: Dictionary) -> void:
	var p: Array = dados.get("posicao", [0.0, 0.0, 0.0])
	var base := Basis(Vector3.UP, float(dados.get("angulo", 0.0)))
	teleportar(Transform3D(base, Vector3(float(p[0]), float(p[1]), float(p[2]))))
	definir_rampas(clampi(int(dados.get("rampas", 0)), 0, ModeloCarreta.Rampas.size() - 1) as ModeloCarreta.Rampas, true)


# ------------------------------------------------------------------ engate

## Procura a carreta que o cavalo pode engatar agora. Devolve
## {"carreta": Carreta ou null, "motivo": texto para o jogador (vazio = pode)}.
static func procurar_engate(cavalo: Carro, assistido := engate_assistido) -> Dictionary:
	var resposta := {"carreta": null, "motivo": "Nenhuma carreta atrás do caminhão."}
	if cavalo.modelo == null or not cavalo.modelo.tem_quinta_roda():
		resposta["motivo"] = "Este caminhão não tem quinta roda."
		return resposta
	var quinta := cavalo.global_transform * cavalo.modelo.quinta_roda
	var limite := DISTANCIA_ASSISTIDO if assistido else DISTANCIA_ENGATE
	var limite_angulo := ANGULO_ASSISTIDO if assistido else ANGULO_ENGATE
	var melhor := INF
	for no in cavalo.get_tree().get_nodes_in_group(GRUPO):
		var c := no as Carreta
		if c == null or c.engatada():
			continue
		var d := quinta - c.pino_rei()
		var plano := Vector2(d.x, d.z).length()
		if plano > RAIO_PROCURA or plano >= melhor:
			continue
		melhor = plano
		resposta["carreta"] = c
		var angulo := rad_to_deg(_yaw(cavalo.global_basis).angle_to(_yaw(c.global_basis)))
		if plano > limite:
			resposta["motivo"] = "Dê ré até o pino-rei da carreta ficar sobre a quinta roda (falta %.1f m)." % plano
		elif absf(angulo) > limite_angulo:
			resposta["motivo"] = "Alinhe o caminhão com a carreta para engatar."
		elif absf(d.y) > ALTURA_ENGATE:
			resposta["motivo"] = "A quinta roda não está na altura do pino-rei."
		elif absf(cavalo.velocidade_kmh()) > VELOCIDADE_MANOBRA:
			resposta["motivo"] = "Pare para engatar a carreta."
		else:
			resposta["motivo"] = ""
	return resposta


## A carreta mais perto da posição (pelo pino-rei), até o raio; null se não há.
static func mais_proxima(posicao: Vector3, raio: float) -> Carreta:
	var arvore := Engine.get_main_loop() as SceneTree
	var melhor: Carreta = null
	var menor := raio
	for no in arvore.get_nodes_in_group(GRUPO):
		var c := no as Carreta
		if c == null:
			continue
		var d := c.pino_rei().distance_to(posicao)
		# Mede também até a traseira, onde ficam as rampas.
		d = minf(d, (c.global_transform * Vector3(0, 0, c.modelo.traseira)).distance_to(posicao))
		if d < menor:
			menor = d
			melhor = c
	return melhor


static func _yaw(base: Basis) -> Vector2:
	var frente := -base.z
	return Vector2(frente.x, frente.z).normalized()


## Engata no cavalo: o pino-rei vai para a quinta roda e a articulação fecha.
## No assistido, a carreta também se alinha com o cavalo.
func engatar(cavalo: Carro, assistido := engate_assistido) -> void:
	if engatada():
		return
	var quinta := cavalo.global_transform * cavalo.modelo.quinta_roda
	var base := global_basis
	if assistido:
		var frente := -cavalo.global_basis.z
		frente.y = 0.0
		base = Basis.looking_at(frente.normalized(), Vector3.UP)
	global_transform = Transform3D(base.orthonormalized(), quinta)
	linear_velocity = cavalo.linear_velocity
	angular_velocity = Vector3.ZERO
	rampas = ModeloCarreta.Rampas.RECOLHIDAS
	_junta = Generic6DOFJoint3D.new()
	_junta.name = "Engate"
	get_parent().add_child(_junta)
	_junta.global_transform = Transform3D(cavalo.global_basis.orthonormalized(), quinta)
	for eixo in ["x", "y", "z"]:
		_junta.set("linear_limit_%s/enabled" % eixo, true)
		_junta.set("linear_limit_%s/upper_distance" % eixo, 0.0)
		_junta.set("linear_limit_%s/lower_distance" % eixo, 0.0)
	_junta.set("angular_limit_x/enabled", true)
	_junta.set("angular_limit_x/upper_angle", deg_to_rad(FOLGA_ARFAGEM))
	_junta.set("angular_limit_x/lower_angle", -deg_to_rad(FOLGA_ARFAGEM))
	_junta.set("angular_limit_y/enabled", false)
	_junta.set("angular_limit_z/enabled", true)
	_junta.set("angular_limit_z/upper_angle", deg_to_rad(FOLGA_ROLAGEM))
	_junta.set("angular_limit_z/lower_angle", -deg_to_rad(FOLGA_ROLAGEM))
	_junta.node_a = _junta.get_path_to(cavalo)
	_junta.node_b = _junta.get_path_to(self)
	trator = cavalo
	cavalo.carreta = self
	estado_mudou.emit()


## Solta do cavalo: os pés de apoio descem e as rodas ficam freadas.
func desengatar() -> void:
	if _junta != null:
		_junta.queue_free()
		_junta = null
	if trator != null and is_instance_valid(trator) and trator.carreta == self:
		trator.carreta = null
	trator = null
	estado_mudou.emit()


# ------------------------------------------------------------------ rampas

## Passa para a próxima posição das rampas (recolhidas → andar de cima →
## andar de baixo → recolhidas). Só parada. Devolve false se não deu.
func proximas_rampas() -> bool:
	if velocidade_kmh() > VELOCIDADE_MANOBRA:
		return false
	definir_rampas(((rampas + 1) % ModeloCarreta.Rampas.size()) as ModeloCarreta.Rampas)
	return true


func definir_rampas(estado: ModeloCarreta.Rampas, imediato := false) -> void:
	rampas = estado
	if imediato:
		for nome: String in PIVOS:
			angulos[nome] = _angulo_alvo(nome)
		_aplicar_pivos()
	estado_mudou.emit()


func _angulo_alvo(nome: String) -> float:
	var lista := modelo.angulos_rampa_traseira if nome == "rampa_traseira" else modelo.angulos_secao_superior
	return lista[rampas] if rampas < lista.size() else 0.0


func _aplicar_pivos() -> void:
	for nome: String in _pivos_colisao:
		var info: Dictionary = _pivos_colisao[nome]
		var giro := Transform3D(Basis(Vector3.RIGHT, deg_to_rad(float(angulos.get(nome, 0.0)))), Vector3.ZERO)
		var pivo: Transform3D = (info["base"] as Transform3D) * giro
		var formas: Array = info["formas"]
		var locais: Array = info["locais"]
		for i in formas.size():
			(formas[i] as CollisionShape3D).transform = pivo * (locais[i] as Transform3D)
	for nome: String in _pivos_visuais:
		var par: Array = _pivos_visuais[nome]
		var no := par[0] as Node3D
		var repouso := par[1] as Transform3D
		no.transform = repouso * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(float(angulos.get(nome, 0.0)))), Vector3.ZERO)


# ------------------------------------------------------------------ física

func _physics_process(delta: float) -> void:
	if modelo == null:
		return
	var preso := engatada()
	if trator != null and not preso:
		desengatar()
	var q := _quadro
	q.corpo = self
	q.espaco = get_world_3d().direct_space_state
	q.delta = delta
	q.up = global_basis.y
	q.frente = -global_basis.z
	q.preparacao = _prep_rodas
	q.massa = mass
	q.massa_roda = mass / rodas.size()
	q.angulo_direcao = 0.0
	q.freio_de_mao = false
	q.largando = false
	q.freio_motor = 0.0
	# Engatada, freia junto com o cavalo; solta, fica freada (estacionamento).
	var intensidade := trator.freio_pedido if preso else 1.0
	var freio_roda := modelo.freio * intensidade / rodas.size()
	rodas_no_chao = 0
	for roda in rodas:
		roda.simular(q, 0.0, freio_roda, 0.0)
		rodas_no_chao += 1 if roda.no_chao else 0
	if not preso:
		q.preparacao = _prep_pes
		for pe in pes:
			pe.simular(q, 0.0, mass * RodaVeiculo.GRAVIDADE, 0.0)
	var v := linear_velocity
	apply_central_force(-v * v.length() * modelo.arrasto)

	# Andando, as rampas recolhem; e cada pivô anda até a posição pedida.
	if rampas != ModeloCarreta.Rampas.RECOLHIDAS and velocidade_kmh() > VELOCIDADE_RECOLHE:
		definir_rampas(ModeloCarreta.Rampas.RECOLHIDAS)
		Eventos.aviso.emit("As rampas da carreta recolheram.")
	var mudou := false
	for nome: String in PIVOS:
		var alvo := _angulo_alvo(nome)
		var atual := float(angulos.get(nome, alvo))
		if not is_equal_approx(atual, alvo):
			var passo := absf(_angulo_extremo(nome)) / DURACAO_RAMPA * delta
			angulos[nome] = move_toward(atual, alvo, maxf(passo, 1.0 * delta))
			mudou = true
	if mudou:
		_aplicar_pivos()


func _angulo_extremo(nome: String) -> float:
	var lista := modelo.angulos_rampa_traseira if nome == "rampa_traseira" else modelo.angulos_secao_superior
	var maior := 0.0
	for a in lista:
		maior = maxf(maior, absf(a))
	return maior


func _process(_delta: float) -> void:
	for i in mini(_rodas_visuais.size(), rodas.size()):
		var roda := rodas[i]
		var no := _rodas_visuais[i]
		var base := _bases_rodas[i]
		no.position = Vector3(base.x, roda.posicao.y - (roda.distancia - roda.raio), base.z)
		no.rotation.x = -roda.giro
	if _no_pes != null:
		_no_pes.visible = not engatada()


# ------------------------------------------------------------------ montagem

func _montar_colisao() -> void:
	if modelo.cena_colisao == null:
		return
	var cena := modelo.cena_colisao.instantiate()
	for filho in cena.get_children():
		if filho is CollisionShape3D:
			add_child((filho as CollisionShape3D).duplicate())
		elif filho is Node3D and String(filho.name) in PIVOS:
			var info := {"base": (filho as Node3D).transform, "formas": [], "locais": []}
			for f in filho.get_children():
				if f is CollisionShape3D:
					var copia := (f as CollisionShape3D).duplicate() as CollisionShape3D
					add_child(copia)
					(info["formas"] as Array).append(copia)
					(info["locais"] as Array).append((f as CollisionShape3D).transform)
			_pivos_colisao[String(filho.name)] = info
	cena.free()


func _montar_visual() -> void:
	if modelo.cena_modelo == null:
		return
	var visual := modelo.cena_modelo.instantiate() as Node3D
	visual.name = "Visual"
	add_child(visual)
	for nome: String in PIVOS:
		var no := visual.find_child(nome, true, false) as Node3D
		if no != null:
			_pivos_visuais[nome] = [no, no.transform]
	for i in modelo.eixos.size():
		for lado in ["e", "d"]:
			var no := visual.find_child("roda_%d%s" % [i + 1, lado], true, false) as Node3D
			if no != null:
				_rodas_visuais.append(no)
				_bases_rodas.append(no.position)
	_no_pes = visual.find_child("pes", true, false) as Node3D
