class_name VeiculoSimples
extends RigidBody3D
## Um carro do tráfego comum: só o modelo 3D, pintado, com uma caixa de
## colisão, movido por quem o controla (sem rodas simuladas, suspensão, pneus
## nem motor). As rodas giram pela distância andada; à noite, acendem as
## lentes dos faróis e as lanternas (sem luz de verdade, que custa caro). A
## partir de DISTANCIA_LONGE da câmera, vira uma malha só (duas chamadas de
## desenho em vez de umas 37).
##
## A física da batida tem quatro modos (Modo), e só os carros perto de quem
## pode bater neles saem do primeiro:
## - CONDUZIDO: congelado (cinemático), posto na rota a cada quadro; não custa
##   nada na física.
## - SOLTO: um corpo com a massa do modelo, que o motorista empurra até a
##   velocidade e o rumo pedidos (conduzir()) com a aceleração, a freada e a
##   virada que um carro tem. Quem bate nele sente a massa dele, e ele sente a
##   batida: o motorista só corrige aos poucos.
## - BATIDO: quando a batida o tira do que o motorista pedia além de
##   PERDE_MS / PERDE_GIRO (ou o inclina), ele perde o controle e desliza: os
##   pneus seguram muito de lado e pouco na frente (motorista no freio), com a
##   gravidade e uma sapata rente ao chão.
## - DESTROCO: parado onde a batida o deixou, congelado de novo (um obstáculo
##   que não custa nada), até alguém bater outra vez ou ele voltar a nascer.
##
## Contrato: montar(modelo, cor); posicionar(no_chao, frente, metros) põe o
## carro com as rodas no ponto `no_chao`, olhando para `frente` (com a rampa),
## e gira as rodas pelos metros andados (só no modo CONDUZIDO);
## girar_rodas(metros); luzes(farois, freio); soltar(velocidade, batido),
## conduzir(alvo, frente, velocidade), bater(), congelar(destroco) e
## assentado() para quem o controla trocar de modo. Oferece modelo, modo,
## comprimento e largura.

enum Modo { CONDUZIDO, SOLTO, BATIDO, DESTROCO }

## As rodas do modelo; as duas últimas só existem nos caminhões 6x4.
const RODAS := ["roda_de", "roda_dd", "roda_te", "roda_td", "roda_te2", "roda_td2"]
## A partir desta distância (m) da câmera, o modelo completo (umas 37
## superfícies, cada uma uma chamada de desenho) dá lugar à versão de longe:
## uma malha só, com duas superfícies (a pintura e o resto, com a cor média de
## cada material nos vértices). Quem troca é a própria Godot (visibility range).
const DISTANCIA_LONGE := 70.0
const MATERIAIS_FAROL := ["farol", "neblina", "assinatura_clara"]
## Aceleração, freada e aceleração lateral (m/s²) e aceleração de giro
## (rad/s²) com que o motorista corrige o carro solto.
const ACEL_SOLTO := 3.0
const FREIO_SOLTO := 8.0
const LATERAL_SOLTO := 6.0
const GIRO_SOLTO := 3.0
## Rigidez (1/s) com que o motorista puxa o carro solto para o ponto da rota.
const MOLA_ROTA := 2.5
## Desvio do que o motorista pedia (m/s no plano, rad/s no giro) e inclinação
## (y da base) a partir dos quais ele perde o controle.
const PERDE_MS := 3.5
const PERDE_GIRO := 1.2
const PERDE_INCLINACAO := 0.9
## Batido, no chão: o quanto os pneus seguram de lado e na frente (m/s²) e o
## giro que se perde por segundo (rad/s²).
const ATRITO_LADO := 7.0
const ATRITO_FRENTE := 5.0
const ATRITO_GIRO := 1.5
## Altura (m) do centro de massa acima do chão: baixa, como num carro (a caixa
## inteira teria o centro alto demais e capotaria à toa).
const ALTURA_CENTRO := 0.5
## Batido, abaixo destas velocidades (m/s, rad/s) por TEMPO_ASSENTAR s, ele
## está assentado (parou de deslizar).
const ASSENTADO_MS := 0.7
const ASSENTADO_GIRO := 0.3
const TEMPO_ASSENTAR := 1.2

## Medidas do modelo 3D (chão e caixa) por id do modelo, calculadas uma vez.
static var _medidas := {}
## Malha de longe por id do modelo, e a cor média de cada material.
static var _longe := {}
static var _cores := {}
static var _material_resto: StandardMaterial3D

var modelo: ModeloCarro
var modo := Modo.CONDUZIDO
var comprimento := 4.0
var largura := 1.7

var _rodas: Array[Node3D] = []
var _giro_base: Array[Basis] = []
var _angulo := 0.0
var _lentes: Array[StandardMaterial3D] = []
var _lanterna: StandardMaterial3D
var _raio := 0.33
var _farois := false
var _freio := false
var _sapata: CollisionShape3D
## O que o motorista pede no modo SOLTO: o ponto da rota, a direção e a
## velocidade (m/s) ao longo dela.
var _alvo := Vector3.ZERO
var _frente_alvo := Vector3.FORWARD
var _velocidade_alvo := 0.0
var _parado := 0.0


func _init() -> void:
	collision_layer = 2 # como os carros: o jogador bate nele
	freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	var material := PhysicsMaterial.new()
	material.friction = 0.3 # quem segura o carro batido são os pneus (_pneus())
	physics_material_override = material
	max_contacts_reported = 4
	_aplicar_modo(Modo.CONDUZIDO)


func montar(m: ModeloCarro, cor: Color) -> void:
	modelo = m
	_raio = m.raio_roda
	var visual := m.cena_modelo.instantiate() as Node3D
	visual.name = "Modelo"
	add_child(visual)
	var med := _medir(m, visual)
	var longe := _malha_longe(m, visual)
	CarroVisual.pintar_modelo(visual, cor)
	# A origem do VeiculoSimples fica no chão, entre as rodas.
	visual.position = Vector3(0, -float(med["chao"]), 0)
	for no in visual.find_children("*", "GeometryInstance3D", true, false):
		(no as GeometryInstance3D).visibility_range_end = DISTANCIA_LONGE
	var malha_longe := MeshInstance3D.new()
	malha_longe.name = "Longe"
	malha_longe.mesh = longe
	malha_longe.position = visual.position
	malha_longe.visibility_range_begin = DISTANCIA_LONGE
	var pintura := StandardMaterial3D.new()
	pintura.albedo_color = cor
	pintura.roughness = 0.5
	malha_longe.set_surface_override_material(0, pintura)
	malha_longe.set_surface_override_material(1, _resto())
	add_child(malha_longe)
	var caixa: AABB = med["caixa"]
	comprimento = caixa.size.z
	largura = caixa.size.x
	var forma := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(caixa.size.x, maxf(caixa.size.y - 0.25, 0.5), caixa.size.z)
	forma.shape = box
	forma.position = caixa.get_center() - Vector3(0, float(med["chao"]) - 0.125, 0)
	add_child(forma)
	# A caixa fica acima do meio-fio, para o carro conduzido não tropeçar; a
	# sapata, rente ao chão, só existe no carro batido (que cai sobre ela).
	_sapata = CollisionShape3D.new()
	_sapata.name = "Sapata"
	var base_sapata := BoxShape3D.new()
	base_sapata.size = Vector3(caixa.size.x * 0.9, 0.24, caixa.size.z * 0.9)
	_sapata.shape = base_sapata
	_sapata.position = Vector3(forma.position.x, 0.15, forma.position.z)
	_sapata.disabled = modo != Modo.BATIDO
	add_child(_sapata)
	mass = m.massa
	center_of_mass = Vector3(forma.position.x, ALTURA_CENTRO, forma.position.z)
	for nome: String in RODAS:
		var roda := visual.find_child(nome, true, false) as Node3D
		if roda != null:
			_rodas.append(roda)
			_giro_base.append(roda.basis)
	_preparar_luzes(visual)


## Põe as rodas no chão em `no_chao`, olhando para `frente`, e gira as rodas.
func posicionar(no_chao: Vector3, frente: Vector3, metros: float) -> void:
	var base := global_basis
	if frente.length_squared() > 0.0001:
		base = Basis.looking_at(frente.normalized(), Vector3.UP)
	global_transform = Transform3D(base, no_chao)
	girar_rodas(metros)


func girar_rodas(metros: float) -> void:
	if metros != 0.0:
		_angulo = fmod(_angulo - metros / _raio, TAU)
		var giro := Basis(Vector3.RIGHT, _angulo)
		for i in _rodas.size():
			_rodas[i].basis = _giro_base[i] * giro


## Vira um corpo com massa, andando a `velocidade` (m/s, no mundo): SOLTO,
## com o motorista no controle, ou já BATIDO (um destroço em que vão bater).
func soltar(velocidade: Vector3, batido := false) -> void:
	_aplicar_modo(Modo.BATIDO if batido else Modo.SOLTO)
	linear_velocity = velocidade
	angular_velocity = Vector3.ZERO
	_alvo = global_position
	_frente_alvo = -global_basis.z
	_velocidade_alvo = velocidade.length()


## O que o motorista quer no modo SOLTO: chegar ao ponto `alvo` da rota,
## olhando para `frente`, a `velocidade` m/s.
func conduzir(alvo: Vector3, frente: Vector3, velocidade: float) -> void:
	_alvo = alvo
	_frente_alvo = frente
	_velocidade_alvo = velocidade


## Perde o controle (desliza com os pneus segurando de lado).
func bater() -> void:
	if modo != Modo.BATIDO:
		_aplicar_modo(Modo.BATIDO)


## Congela de novo: na rota (CONDUZIDO) ou parado onde está (DESTROCO).
func congelar(destroco: bool) -> void:
	_aplicar_modo(Modo.DESTROCO if destroco else Modo.CONDUZIDO)


## Batido e parado (já não desliza nem gira) há TEMPO_ASSENTAR s.
func assentado() -> bool:
	return modo == Modo.BATIDO and _parado > TEMPO_ASSENTAR


func _aplicar_modo(novo: Modo) -> void:
	modo = novo
	var congelado := novo == Modo.CONDUZIDO or novo == Modo.DESTROCO
	if congelado:
		linear_velocity = Vector3.ZERO
		angular_velocity = Vector3.ZERO
	freeze = congelado
	collision_mask = 0 if congelado else 1 | 2 # cenário e carros
	gravity_scale = 1.0 if novo == Modo.BATIDO else 0.0
	contact_monitor = novo == Modo.BATIDO # os pneus precisam saber se tocam o chão
	can_sleep = false
	_parado = 0.0
	if _sapata != null:
		_sapata.set_deferred("disabled", novo != Modo.BATIDO)


func _integrate_forces(estado: PhysicsDirectBodyState3D) -> void:
	if modo == Modo.SOLTO:
		_motorista(estado)
	elif modo == Modo.BATIDO:
		_pneus(estado)


## O motorista corrige o carro solto, com os limites de um carro: acelera e
## freia na direção em que o carro aponta, vira o carro para onde quer ir e os
## pneus seguram o resto (o carro não anda de lado). Se a batida o tirou demais
## do que ele queria, perde o controle.
func _motorista(estado: PhysicsDirectBodyState3D) -> void:
	var dt := estado.step
	var v := estado.linear_velocity
	var base := estado.transform.basis
	var frente := Vector3(_frente_alvo.x, 0.0, _frente_alvo.z).normalized()
	if frente == Vector3.ZERO:
		frente = -base.z
	var ate := _alvo - estado.transform.origin
	var desejada := frente * _velocidade_alvo + Vector3(ate.x, 0.0, ate.z) * MOLA_ROTA
	desejada = desejada.limit_length(_velocidade_alvo + 3.0)
	var plano := Vector3(v.x, 0.0, v.z)
	var corpo_frente := Vector3(-base.z.x, 0.0, -base.z.z).normalized()
	# Aponta para onde quer ir (quase parado, para o rumo da faixa).
	var rumo := desejada.normalized() if desejada.length() > 1.0 else frente
	if rumo.dot(frente) < 0.0:
		rumo = frente # não dá meia-volta para voltar à faixa
	var erro_rumo := corpo_frente.signed_angle_to(rumo, Vector3.UP)
	var giro_desejado := clampf(erro_rumo * 3.0, -1.2, 1.2) * clampf(plano.length() / 3.0, 0.25, 1.0)
	var v_frente := plano.dot(corpo_frente)
	var v_lado := plano - corpo_frente * v_frente
	var quer := desejada.dot(corpo_frente)
	if absf(quer - v_frente) > PERDE_MS or v_lado.length() > PERDE_MS \
			or absf(estado.angular_velocity.y - giro_desejado) > PERDE_GIRO or base.y.y < PERDE_INCLINACAO:
		_aplicar_modo(Modo.BATIDO)
		return
	# Na frente do carro: acelera ou freia; de lado: os pneus seguram.
	var dif := quer - v_frente
	if v_frente >= 0.0:
		v_frente += clampf(dif, -FREIO_SOLTO * dt, ACEL_SOLTO * dt)
	else:
		v_frente += clampf(dif, -ACEL_SOLTO * dt, FREIO_SOLTO * dt)
	v_lado = v_lado.move_toward(Vector3.ZERO, LATERAL_SOLTO * dt)
	plano = corpo_frente * v_frente + v_lado
	# Na altura, segue o chão da rota (sem gravidade: a caixa não toca o chão).
	var vy := clampf(ate.y * 8.0, -4.0, 4.0)
	estado.linear_velocity = Vector3(plano.x, vy, plano.z)
	var w := estado.angular_velocity
	w.y = move_toward(w.y, giro_desejado, GIRO_SOLTO * dt)
	# Rolagem e arfagem: a caixa volta a ficar alinhada com o chão.
	w.x = move_toward(w.x, 0.0, GIRO_SOLTO * dt)
	w.z = move_toward(w.z, 0.0, GIRO_SOLTO * dt)
	estado.angular_velocity = w


## Batido: no chão, os pneus seguram muito de lado e pouco na frente.
func _pneus(estado: PhysicsDirectBodyState3D) -> void:
	var dt := estado.step
	var v := estado.linear_velocity
	var w := estado.angular_velocity
	var base := estado.transform.basis
	var no_chao := false
	if base.y.y > 0.7:
		for k in estado.get_contact_count():
			if estado.get_contact_local_normal(k).y > 0.7:
				no_chao = true
				break
	if no_chao:
		var lado := Vector3(base.x.x, 0.0, base.x.z).normalized()
		var frente := Vector3(-base.z.x, 0.0, -base.z.z).normalized()
		var v_lado := v.dot(lado)
		var v_frente := v.dot(frente)
		v -= lado * (v_lado - move_toward(v_lado, 0.0, ATRITO_LADO * dt))
		v -= frente * (v_frente - move_toward(v_frente, 0.0, ATRITO_FRENTE * dt))
		w.y = move_toward(w.y, 0.0, ATRITO_GIRO * dt)
		estado.linear_velocity = v
		estado.angular_velocity = w
	if v.length() < ASSENTADO_MS and w.length() < ASSENTADO_GIRO:
		_parado += dt
	else:
		_parado = 0.0


func luzes(farois: bool, freio: bool) -> void:
	if farois == _farois and freio == _freio:
		return
	if farois != _farois:
		for l in _lentes:
			l.emission_enabled = farois
	_farois = farois
	_freio = freio
	if _lanterna != null:
		_lanterna.emission_energy_multiplier = 4.0 if freio else (0.6 if farois else 0.0)


func _preparar_luzes(raiz: Node) -> void:
	for no in raiz.find_children("*", "MeshInstance3D", true, false):
		var malha := no as MeshInstance3D
		for i in malha.get_surface_override_material_count():
			var material := malha.get_active_material(i) as StandardMaterial3D
			if material != null and (material.resource_name in MATERIAIS_FAROL or material.resource_name.begins_with("lente_")):
				var lente := material.duplicate() as StandardMaterial3D
				lente.emission_enabled = false
				malha.set_surface_override_material(i, lente)
				_lentes.append(lente)
	var lanternas := raiz.find_child("lanternas", true, false) as MeshInstance3D
	if lanternas != null:
		var base := lanternas.get_active_material(0) as StandardMaterial3D
		_lanterna = base.duplicate() if base != null else StandardMaterial3D.new()
		_lanterna.emission_enabled = true
		_lanterna.emission = Color(1, 0.12, 0.08)
		_lanterna.emission_energy_multiplier = 0.0
		lanternas.material_override = _lanterna


## A versão de longe do modelo: todas as superfícies numa malha só, com a
## pintura na superfície 0 e o resto (cor média de cada material nos
## vértices) na 1. Feita uma vez por modelo.
static func _malha_longe(m: ModeloCarro, visual: Node3D) -> ArrayMesh:
	if _longe.has(m.id()):
		return _longe[m.id()]
	var pintura := SurfaceTool.new()
	pintura.begin(Mesh.PRIMITIVE_TRIANGLES)
	var resto := SurfaceTool.new()
	resto.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tem := [false, false]
	for no in visual.find_children("*", "MeshInstance3D", true, false):
		var mi := no as MeshInstance3D
		if mi.mesh == null or not mi.visible:
			continue
		var t := _no_modelo(mi, visual)
		for sup in mi.mesh.get_surface_count():
			if mi.mesh.surface_get_primitive_type(sup) != Mesh.PRIMITIVE_TRIANGLES:
				continue
			var mat := mi.get_active_material(sup)
			var e_pintura := mat != null and mat.resource_name == CarroVisual.MATERIAL_PINTURA
			var destino := pintura if e_pintura else resto
			tem[0 if e_pintura else 1] = true
			var cor := Color.WHITE if e_pintura else _cor_media(mat)
			var arrays := mi.mesh.surface_get_arrays(sup)
			var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var normais: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
			var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
			if indices.is_empty():
				indices.resize(vertices.size())
				for k in vertices.size():
					indices[k] = k
			for k in indices:
				destino.set_color(cor)
				if not normais.is_empty():
					destino.set_normal((t.basis * normais[k]).normalized())
				destino.add_vertex(t * vertices[k])
	var malha := ArrayMesh.new()
	# Sempre as duas superfícies, na mesma ordem (um triângulo vazio se faltar).
	for k in 2:
		var st: SurfaceTool = pintura if k == 0 else resto
		if not tem[k]:
			for v in 3:
				st.set_color(Color.BLACK)
				st.add_vertex(Vector3.ZERO)
		st.index()
		st.commit(malha)
	_longe[m.id()] = malha
	return malha


## Cor média de um material: a cor dele vezes a média da textura, se houver.
static func _cor_media(mat: Material) -> Color:
	var base := mat as BaseMaterial3D
	if base == null:
		return Color(0.3, 0.3, 0.3)
	if _cores.has(base):
		return _cores[base]
	var cor := base.albedo_color
	if base.albedo_texture != null:
		var img := base.albedo_texture.get_image()
		if img != null:
			if img.is_compressed():
				img.decompress()
			img.resize(1, 1, Image.INTERPOLATE_BILINEAR)
			cor *= img.get_pixel(0, 0)
	if base.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
		cor = cor.darkened(0.5) # vidros: escuros e opacos de longe
	cor.a = 1.0
	_cores[base] = cor
	return cor


static func _resto() -> StandardMaterial3D:
	if _material_resto == null:
		_material_resto = StandardMaterial3D.new()
		_material_resto.vertex_color_use_as_albedo = true
		_material_resto.roughness = 0.6
	return _material_resto


## Chão (altura da base das rodas, no espaço do modelo) e caixa do modelo.
static func _medir(m: ModeloCarro, visual: Node3D) -> Dictionary:
	if _medidas.has(m.id()):
		return _medidas[m.id()]
	var caixa := AABB()
	var primeira := true
	for no in visual.find_children("*", "MeshInstance3D", true, false):
		var mi := no as MeshInstance3D
		if mi.mesh == null:
			continue
		var a := _no_modelo(mi, visual) * mi.mesh.get_aabb()
		caixa = a if primeira else caixa.merge(a)
		primeira = false
	var chao := caixa.position.y
	var roda := visual.find_child(RODAS[0], true, false) as Node3D
	if roda != null:
		chao = _no_modelo(roda, visual).origin.y - m.raio_roda
	var med := {"chao": chao, "caixa": caixa}
	_medidas[m.id()] = med
	return med


static func _no_modelo(no: Node3D, raiz: Node3D) -> Transform3D:
	var t := Transform3D.IDENTITY
	var n: Node = no
	while n != null and n != raiz:
		if n is Node3D:
			t = (n as Node3D).transform * t
		n = n.get_parent()
	return t
