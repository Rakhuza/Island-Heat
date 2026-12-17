class_name PatioObras
extends Node3D
## O pátio de obras: um terreno de terra com três silos (terra, areia e
## pedra), onde um basculante para embaixo da bica e carrega, e espaço para
## despejar. O chão fica em y = 0 do nó, com a entrada a leste (+X); passa-se
## por baixo dos silos ao longo do eixo X.
##
## Contrato:
##   recebe   carro (o do jogador; só ele carrega)
##   oferece  luzes (para o ciclo do dia), bicas ({id do material: posição no
##            mundo do ponto de carga, no chão}), carregando e
##            cacambas_iniciais() (as de entulho de um jogo novo)

## Tamanho do terreno (X, Z), em metros.
const TAMANHO := Vector2(84, 76)
## Os silos, de norte para sul, e o X deles no pátio.
const MATERIAIS := ["terra", "areia", "pedra"]
const X_SILOS := -12.0
const DISTANCIA_SILOS := 20.0
## Vão livre embaixo do silo: altura e meia largura entre os pés.
const ALTURA_BICA := 3.75
const MEIO_VAO := 2.7
## O centro da caçamba a até isto da bica (ao longo e de lado) carrega.
const FOLGA_AO_LONGO := 1.5
const FOLGA_DE_LADO := 1.2
## Só carrega parado (km/h), depois de esperar um pouco.
const VELOCIDADE := 2.0
const ESPERA := 0.6
## Segundos para encher uma caçamba vazia.
const SEGUNDOS_CHEIO := 9.0

## Entulho (kg) das caçambas de um jogo novo.
const CACAMBAS := [0.0, 3200.0, 5500.0]

const COR_TERRENO := Color(0.55, 0.42, 0.28)
const COR_ACO := Color(0.42, 0.45, 0.48)
const COR_CONCRETO := Color(0.6, 0.59, 0.56)

var carro: Carro
var luzes: Array[Light3D] = []
var bicas: Dictionary = {}
## Material que está caindo agora ("" = nenhum).
var carregando := ""

var _caindo: Dictionary = {}
var _espera := 0.0
var _dentro := false
var _recusou := ""


func _ready() -> void:
	_terreno()
	for i in MATERIAIS.size():
		_silo(MATERIAIS[i], Vector3(X_SILOS, 0, (i - 1) * DISTANCIA_SILOS))
	_placa(Vector3(TAMANHO.x * 0.5 - 3.0, 7.5, 0), "PÁTIO DE OBRAS", Color(1, 0.75, 0.35), 110)
	_placa(Vector3(20, 3.6, 0), "DESPEJO", Color(1, 0.95, 0.8), 72)
	_placa_cacambas(Vector3(9, 0, -TAMANHO.y * 0.5 - 0.3))
	for z: float in [-30.0, 30.0]:
		_poste(Vector3(26, 0, z))
		_poste(Vector3(-30, 0, z))


## As caçambas de entulho de um jogo novo, encostadas na mureta norte e com a
## ponta para o pátio, como na lista do CacambasMundo.
func cacambas_iniciais() -> Array:
	var lista: Array = []
	var q := global_basis.get_rotation_quaternion()
	for i in CACAMBAS.size():
		var p := global_transform * Vector3(4.0 + 5.0 * i, 0.05, -TAMANHO.y * 0.5 + 3.4)
		lista.append({"entulho": CACAMBAS[i], "posicao": [p.x, p.y, p.z], "giro": [q.x, q.y, q.z, q.w]})
	return lista


# ------------------------------------------------------------------ carga

func _physics_process(delta: float) -> void:
	var antes := carregando
	carregando = ""
	if carro != null and not carro.freeze:
		_avisar_entrada()
		carregando = _carregar(delta)
	if carregando != antes:
		for id: String in _caindo:
			(_caindo[id] as CPUParticles3D).emitting = id == carregando


## Enche um pouco a caçamba, se ela está no lugar. Devolve o material.
func _carregar(delta: float) -> String:
	var b := carro.implemento as Basculante
	var aqui := _bica_em_cima(b)
	if aqui == "":
		_espera = 0.0
		_recusou = ""
		return ""
	if absf(carro.velocidade_kmh()) > VELOCIDADE or b.angulo > 0.5 or b.subindo:
		_espera = 0.0
		return ""
	var m := MaterialCarga.buscar(aqui)
	if b.carga > 0.0 and b.material != aqui:
		if _recusou != aqui:
			_recusou = aqui
			Eventos.aviso.emit("A caçamba já tem %s. Despeje antes de carregar %s." % [MaterialCarga.descrever(b.carga, b.material), m.nome])
		return ""
	var cabe := b.capacidade(aqui)
	if b.carga >= cabe - 0.5:
		return ""
	if _espera == 0.0:
		Eventos.aviso.emit("Carregando %s. Dá para sair antes de encher." % m.nome)
	_espera += delta
	if _espera < ESPERA:
		return ""
	b.carregar(b.carga + cabe / SEGUNDOS_CHEIO * delta, aqui)
	if b.carga >= cabe - 0.5:
		Eventos.aviso.emit("Caçamba cheia: %s. Parado, K ergue a caçamba para despejar." % MaterialCarga.descrever(b.carga, aqui))
	return aqui


## O silo com a bica sobre o meio da caçamba, ou "".
func _bica_em_cima(b: Basculante) -> String:
	if b == null:
		return ""
	var meio := carro.global_transform * (b.dados as ModeloBasculante).centro_carga
	for id: String in bicas:
		var d := global_basis.inverse() * (meio - (bicas[id] as Vector3))
		if absf(d.x) < FOLGA_AO_LONGO and absf(d.z) < FOLGA_DE_LADO and absf(d.y) < 4.0:
			return id
	return ""


func _avisar_entrada() -> void:
	var p := global_transform.affine_inverse() * carro.global_position
	var dentro := absf(p.x) < TAMANHO.x * 0.5 and absf(p.z) < TAMANHO.y * 0.5 and absf(p.y) < 6.0
	if dentro and not _dentro:
		if carro.implemento is Basculante:
			Eventos.aviso.emit("Pátio de obras: pare com a caçamba embaixo de um silo para carregar terra, areia ou pedra.")
		elif carro.implemento is Poliguindaste:
			Eventos.aviso.emit("Pátio de obras: as caçambas de entulho ficam junto da mureta norte, à direita.")
	_dentro = dentro


# ------------------------------------------------------------------ cenário

func _terreno() -> void:
	_caixa(Vector3(0, -0.5, 0), Vector3(TAMANHO.x, 1.0, TAMANHO.y), COR_TERRENO, true, Pisos.TERRA)
	# Mureta de blocos de concreto em três lados; a leste, a entrada.
	var mx := TAMANHO.x * 0.5
	var mz := TAMANHO.y * 0.5
	var x := -mx + 1.5
	while x < mx:
		for z: float in [-mz + 0.4, mz - 0.4]:
			_caixa(Vector3(x, 0.45, z), Vector3(2.8, 0.9, 0.6), COR_CONCRETO, true)
		x += 3.0
	var zz := -mz + 1.5
	while zz < mz:
		_caixa(Vector3(-mx + 0.4, 0.45, zz), Vector3(0.6, 0.9, 2.8), COR_CONCRETO, true)
		zz += 3.0


## Um silo sobre quatro pés, com a bica embaixo, o monte de estoque atrás e as
## faixas no chão que mostram onde parar.
func _silo(id: String, p: Vector3) -> void:
	var m := MaterialCarga.buscar(id)
	for dx: float in [-2.2, 2.2]:
		for dz: float in [-MEIO_VAO - 0.2, MEIO_VAO + 0.2]:
			_caixa(p + Vector3(dx, 2.6, dz), Vector3(0.35, 5.2, 0.35), COR_ACO, true)
			_caixa(p + Vector3(dx, 0.5, dz), Vector3(0.7, 1.0, 0.7), Color(0.95, 0.75, 0.1), true)
	for dz: float in [-MEIO_VAO - 0.2, MEIO_VAO + 0.2]:
		_caixa(p + Vector3(0, 4.9, dz), Vector3(4.8, 0.35, 0.3), COR_ACO, false)
	# funil (pirâmide de cabeça para baixo) e o corpo do silo
	var funil := MeshInstance3D.new()
	var cone := CylinderMesh.new()
	cone.top_radius = 3.5
	cone.bottom_radius = 0.75
	cone.height = 1.7
	cone.radial_segments = 4
	cone.rings = 1
	funil.mesh = cone
	funil.rotation.y = PI / 4.0
	funil.position = p + Vector3(0, ALTURA_BICA + 0.25 + 0.85, 0)
	funil.material_override = _cor(COR_ACO)
	add_child(funil)
	_caixa(p + Vector3(0, ALTURA_BICA + 0.12, 0), Vector3(1.2, 0.3, 1.2), Color(0.2, 0.2, 0.22), false)
	_caixa(p + Vector3(0, 7.2, 0), Vector3(5.0, 3.0, 5.0), COR_ACO, true)
	_caixa(p + Vector3(0, 7.2, 0), Vector3(5.06, 0.9, 5.06), m.cor, false)
	var topo := MeshInstance3D.new()
	topo.mesh = MonteCarga.malha_unitaria()
	topo.scale = Vector3(2.3, 1.1, 2.3)
	topo.position = p + Vector3(0, 8.65, 0)
	topo.material_override = m.superficie(3.0)
	add_child(topo)
	for dx: float in [-1.0, 1.0]:
		_placa(p + Vector3(dx * 2.9, 7.2, 0), m.nome.to_upper(), Color.WHITE, 90, dx)
	# estoque, atrás do silo
	var estoque := MonteCarga.criar(id, 95000.0)
	add_child(estoque)
	estoque.position = p + Vector3(-19.0, 0, 0)
	estoque.solido = true
	# faixas: os lados do corredor e a linha em que fica a cabine
	for dz: float in [-1.75, 1.75]:
		_caixa(p + Vector3(0, 0.012, dz), Vector3(15.0, 0.02, 0.16), Color(0.95, 0.85, 0.3), false)
	_caixa(p + Vector3(0, 0.014, 0), Vector3(0.5, 0.02, 3.4), m.cor, false)

	bicas[id] = global_transform * p
	var caindo := MaterialCaindo.criar(Vector3(0.4, 0.05, 0.4), 0.42)
	caindo.color = m.cor
	caindo.position = p + Vector3(0, ALTURA_BICA, 0)
	add_child(caindo)
	_caindo[id] = caindo


## Placa de chapa em dois postes, atrás da mureta, virada para o pátio.
func _placa_cacambas(p: Vector3) -> void:
	for dx: float in [-2.6, 2.6]:
		_caixa(p + Vector3(dx, 1.5, -0.1), Vector3(0.14, 3.0, 0.14), COR_ACO, false)
	_caixa(p + Vector3(0, 2.6, 0), Vector3(6.4, 0.9, 0.06), Color(0.85, 0.6, 0.08), false)
	var l := Label3D.new()
	l.text = "CAÇAMBAS DE ENTULHO"
	l.position = p + Vector3(0, 2.6, 0.04)
	l.font_size = 64
	l.pixel_size = 0.0075
	l.modulate = Color(0.08, 0.08, 0.08)
	l.outline_size = 0
	l.double_sided = false
	add_child(l)


func _poste(p: Vector3) -> void:
	_caixa(p + Vector3(0, 4.0, 0), Vector3(0.25, 8, 0.25), Color(0.3, 0.3, 0.3), false)
	var luz := OmniLight3D.new()
	luz.position = p + Vector3(0, 7.8, 0)
	luz.light_color = Color(1.0, 0.85, 0.6)
	luz.light_energy = 3.0
	luz.omni_range = 26.0
	luzes.append(luz)
	add_child(luz)


func _caixa(p: Vector3, tamanho: Vector3, cor: Color, colide: bool, piso := Pisos.ASFALTO) -> void:
	var malha := MeshInstance3D.new()
	var caixa := BoxMesh.new()
	caixa.size = tamanho
	malha.mesh = caixa
	malha.material_override = _cor(cor)
	if not colide:
		malha.position = p
		add_child(malha)
		return
	var corpo := StaticBody3D.new()
	corpo.collision_layer = 1
	corpo.collision_mask = 0
	corpo.set_meta("piso", piso)
	corpo.position = p
	corpo.add_child(malha)
	var forma := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = tamanho
	forma.shape = s
	corpo.add_child(forma)
	add_child(corpo)


func _cor(cor: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.roughness = 0.9
	return m


## Letreiro: virado para +X ou -X (lado = 1 ou -1), ou para quem olha (0).
func _placa(p: Vector3, texto: String, cor: Color, tamanho: int, lado := 0.0) -> void:
	var l := Label3D.new()
	l.text = texto
	l.position = p
	l.font_size = tamanho
	l.pixel_size = 0.012 if lado != 0.0 else 0.02
	l.modulate = cor
	l.outline_size = 16
	if lado == 0.0:
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	else:
		l.rotation.y = lado * PI / 2.0
	add_child(l)
