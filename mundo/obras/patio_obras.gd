class_name PatioObras
extends Patio
## O pátio de obras: um terreno de terra com três silos (terra, areia e
## pedra), onde um basculante para embaixo da bica e carrega, a caixa d'água,
## onde o caminhão-pipa para com a boca do tanque embaixo da bica e enche, e
## espaço para despejar. O chão fica em y = 0 do nó, com a entrada a leste
## (+X); passa-se por baixo dos silos e da caixa d'água ao longo do eixo X.
##
## Contrato:
##   recebe   carro (o do jogador; só ele carrega)
##   oferece  luzes (do Patio, para o ciclo do dia), bicas ({id do material: posição no
##            mundo do ponto de carga, no chão}; a da água é a da caixa d'água), carregando,
##            cacambas_iniciais() (as de entulho de um jogo novo) e
##            vaga_prancha() (onde a prancha começa, com espaço atrás para os
##            caminhões subirem)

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

## A caixa d'água: ao norte do silo de terra, na mesma fila. A bica fica
## mais baixa que a dos silos, porque desce até a boca do tanque.
const Z_CAIXA_AGUA := -31.0
const ALTURA_BICA_AGUA := 3.3
## A boca do tanque a até isto da bica (ao longo e de lado) enche.
const FOLGA_BOCA_AO_LONGO := 1.0
const FOLGA_BOCA_DE_LADO := 0.8
## Segundos para encher um tanque vazio.
const SEGUNDOS_AGUA := 15.0

## Entulho (kg) das caçambas de um jogo novo.
const CACAMBAS := [0.0, 3200.0, 5500.0]

## O pino-rei da prancha num jogo novo, junto da mureta sul, virada para a saída.
const VAGA_PRANCHA := Vector3(34, 1.32, 32.5)

const COR_TERRENO := Color(0.55, 0.42, 0.28)

var carro: Carro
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
	_caixa_agua(Vector3(X_SILOS, 0, Z_CAIXA_AGUA))
	_placa(Vector3(TAMANHO.x * 0.5 - 3.0, 7.5, 0), "PÁTIO DE OBRAS", Color(1, 0.75, 0.35), 110)
	_placa(Vector3(20, 3.6, 0), "DESPEJO", Color(1, 0.95, 0.8), 72)
	_placa_cacambas(Vector3(9, 0, -TAMANHO.y * 0.5 - 0.3))
	for dz: float in [-2.0, 2.0]:
		_caixa(VAGA_PRANCHA + Vector3(-6.4, 0.012 - VAGA_PRANCHA.y, dz), Vector3(15.5, 0.02, 0.15), Color(0.95, 0.9, 0.75), false)
	for z: float in [-30.0, 28.0]:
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


func vaga_prancha() -> Transform3D:
	return global_transform * Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0)), VAGA_PRANCHA)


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


## Enche um pouco a caçamba (ou o tanque), se ela está no lugar. Devolve o material.
func _carregar(delta: float) -> String:
	if carro.implemento is Pipa:
		return _encher_pipa(carro.implemento as Pipa, delta)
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


## Enche o tanque do caminhão-pipa parado com a boca embaixo da bica da caixa d'água.
func _encher_pipa(p: Pipa, delta: float) -> String:
	var boca := carro.global_transform * (p.dados as ModeloPipa).boca
	var d := global_basis.inverse() * (boca - (bicas[Pipa.MATERIAL] as Vector3))
	if absf(d.x) > FOLGA_BOCA_AO_LONGO or absf(d.z) > FOLGA_BOCA_DE_LADO or absf(d.y) > 4.0:
		_espera = 0.0
		return ""
	if absf(carro.velocidade_kmh()) > VELOCIDADE or p.aspergindo:
		_espera = 0.0
		return ""
	var cabe := p.capacidade(Pipa.MATERIAL)
	if p.carga >= cabe - 0.5:
		return ""
	if _espera == 0.0:
		Eventos.aviso.emit("Enchendo o tanque. Dá para sair antes de encher.")
	_espera += delta
	if _espera < ESPERA:
		return ""
	p.carregar(p.carga + cabe / SEGUNDOS_AGUA * delta, Pipa.MATERIAL)
	if p.carga >= cabe - 0.5:
		Eventos.aviso.emit("Tanque cheio: %s. K abre a barra de aspersão, parado ou andando." % MaterialCarga.descrever(p.carga, Pipa.MATERIAL))
	return Pipa.MATERIAL


## O silo com a bica sobre o meio da caçamba, ou "".
func _bica_em_cima(b: Basculante) -> String:
	if b == null:
		return ""
	var meio := carro.global_transform * (b.dados as ModeloBasculante).centro_carga
	for id: String in bicas:
		if id == Pipa.MATERIAL:
			continue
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
		elif carro.implemento is Pipa:
			Eventos.aviso.emit("Pátio de obras: pare com a boca do tanque embaixo da bica da caixa d'água, ao norte dos silos, para encher.")
		elif carro.implemento is Poliguindaste:
			Eventos.aviso.emit("Pátio de obras: as caçambas de entulho ficam junto da mureta norte, à direita.")
		elif carro.modelo.tem_quinta_roda() and carro.carreta == null:
			Eventos.aviso.emit("Pátio de obras: a prancha rebaixada espera junto da mureta sul, se ninguém a levou.")
	_dentro = dentro


# ------------------------------------------------------------------ cenário

func _terreno() -> void:
	_caixa(Vector3(0, -0.5, 0), Vector3(TAMANHO.x, 1.0, TAMANHO.y), COR_TERRENO, true, Pisos.TERRA)
	_mureta(TAMANHO)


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


## A caixa d'água: um tanque redondo sobre quatro pés, com a bica em cotovelo
## descendo no meio do corredor, e as faixas no chão, como nos silos.
func _caixa_agua(p: Vector3) -> void:
	var azul := Color(0.12, 0.30, 0.55)
	for dx: float in [-2.2, 2.2]:
		for dz: float in [-MEIO_VAO - 0.2, MEIO_VAO + 0.2]:
			_caixa(p + Vector3(dx, 3.6, dz), Vector3(0.35, 7.2, 0.35), COR_ACO, true)
			_caixa(p + Vector3(dx, 0.5, dz), Vector3(0.7, 1.0, 0.7), Color(0.95, 0.75, 0.1), true)
	for dz: float in [-MEIO_VAO - 0.2, MEIO_VAO + 0.2]:
		_caixa(p + Vector3(0, 6.9, dz), Vector3(4.8, 0.35, 0.3), COR_ACO, false)
	_caixa(p + Vector3(0, 7.15, 0), Vector3(5.2, 0.25, 6.2), COR_ACO, true)
	_cilindro(p + Vector3(0, 8.8, 0), 2.8, 3.0, azul, 24)
	_tronco(p + Vector3(0, 10.55, 0), 0.4, 2.9, 0.5, 24, azul.darkened(0.2))
	for dx: float in [-1.0, 1.0]:
		_placa(p + Vector3(dx * 2.85, 8.8, 0), "ÁGUA", Color.WHITE, 90, dx)
	# a bica: um cano que desce do fundo do tanque e vira para o corredor
	_caixa(p + Vector3(0, (7.0 + ALTURA_BICA_AGUA + 0.5) * 0.5, -1.4), Vector3(0.22, 7.0 - ALTURA_BICA_AGUA - 0.5, 0.22), azul.darkened(0.3), false)
	_caixa(p + Vector3(0, ALTURA_BICA_AGUA + 0.5, -0.7), Vector3(0.22, 0.22, 1.6), azul.darkened(0.3), false)
	_caixa(p + Vector3(0, ALTURA_BICA_AGUA + 0.25, 0), Vector3(0.3, 0.5, 0.3), Color(0.2, 0.2, 0.22), false)
	# registro vermelho no cano
	_cilindro(p + Vector3(0, 5.0, -1.4), 0.2, 0.08, Color(0.62, 0.05, 0.04), 10).rotation.z = PI / 2.0
	for dz: float in [-1.75, 1.75]:
		_caixa(p + Vector3(0, 0.012, dz), Vector3(15.0, 0.02, 0.16), Color(0.95, 0.85, 0.3), false)
	_caixa(p + Vector3(0, 0.014, 0), Vector3(0.5, 0.02, 3.4), Color(0.45, 0.65, 0.85), false)

	bicas[Pipa.MATERIAL] = global_transform * p
	var caindo := AguaCaindo.criar(Vector3(0.08, 0.02, 0.08), 0.35, Vector3.DOWN, 2.5)
	caindo.amount = 160
	caindo.position = p + Vector3(0, ALTURA_BICA_AGUA, 0)
	add_child(caindo)
	_caindo[Pipa.MATERIAL] = caindo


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
