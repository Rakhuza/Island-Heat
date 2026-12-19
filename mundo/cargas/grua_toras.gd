class_name GruaToras
extends Patio
## Uma grua de toras do pátio de cargas (docs/carretas.md), ao lado da pista. A
## de carga (poe = true) pega os feixes numa mesa de roletes, que os traz do
## depósito, e os põe um a um na florestal; a de descarga tira os feixes dela e
## os deixa na mesa, que os leva para a serraria. Trabalha sozinha com a
## carreta parada ao lado, com ou sem cavalo, virada para qualquer um dos dois
## sentidos; se a carreta anda, devolve o que leva e volta ao lugar. A pista
## corre ao longo do eixo X e a origem é o meio dela, no chão; a grua fica ao
## norte (-Z).
##
## Contrato:
##   recebe   poe (antes de entrar na árvore)
##   oferece  luzes (do Patio), trabalhando e levando (tem um feixe na garra)
##   faz      soma e tira o peso de um feixe (Carreta.definir_peso_carga()) na
##            hora em que a garra o solta ou o pega

const MATERIAL := "toras"
const MODELO := preload("res://veiculos/dados/carretas/florestal.tres")
## O meio da carga a até isto do meio da pista (ao longo e de lado), o ângulo
## com ela (graus) e a velocidade máxima (km/h).
const FOLGA_AO_LONGO := 1.5
const FOLGA_DE_LADO := 1.4
const ANGULO := 10.0
const VELOCIDADE := 2.0

## A grua: o ombro, as duas lanças iguais e a garra.
const BASE := Vector3(0, 0, -5.2)
const ALTURA_OMBRO := 5.2
const LANCA := 5.7
## Do pulso ao fundo do feixe na garra, e a altura do pulso em viagem, com o
## feixe acima dos fueiros.
const PULSO_AO_FUNDO := 2.1
const ALTURA_VIAGEM := 6.35
## Segundos de uma viagem levando um feixe e de uma com a garra vazia.
const VIAGEM_CHEIA := 2.1
const VIAGEM_VAZIA := 1.4

## A mesa de roletes: onde a garra pega (ou solta) e até onde o feixe corre.
const MESA := Vector3(0, 0.75, -9.5)
const CURSO_MESA := 5.2
const VELOCIDADE_MESA := 3.6

const COR_VERDE := Color(0.2, 0.42, 0.28)
const COR_CREME := Color(0.86, 0.82, 0.7)
const COR_AMARELO := Color(0.95, 0.75, 0.1)
const COR_MADEIRA := Color(0.5, 0.37, 0.25)
const COR_ESCURA := Color(0.12, 0.12, 0.13)

## PARADA, em cima da mesa; LEVANDO um feixe para a carreta; VOLTANDO dela de
## garra vazia; BUSCANDO um feixe na carreta; TRAZENDO ele para a mesa;
## DESISTINDO: a carreta saiu, volta para a mesa com o que tiver.
enum Passo { PARADA, LEVANDO, VOLTANDO, BUSCANDO, TRAZENDO, DESISTINDO }

var poe := true
var trabalhando := false
var levando := false

var _passo := Passo.PARADA
var _tempo := 0.0
var _duracao := 1.0
## O fundo do feixe, no começo e no fim da viagem, na grua; e onde está agora.
var _de := MESA
var _para := MESA
var _fundo := MESA
var _carreta: Carreta
## O feixe da carreta que a viagem põe ou tira.
var _vez := 0
## Quanto falta para o feixe da mesa chegar (carga) ou quanto já correu (descarga).
var _mesa := 0.0
var _aberta := 1.0
var _avisou: Carreta

var _giro: Node3D
var _lanca: Node3D
var _braco: Node3D
var _garra: Node3D
var _dentes: Array[Node3D] = []
var _feixe_garra: Node3D
var _feixe_mesa: Node3D


func _ready() -> void:
	_montar_grua()
	_montar_mesa()
	_mesa = 0.0 if poe else CURSO_MESA
	_por_no_lugar()


func _physics_process(delta: float) -> void:
	_mesa = move_toward(_mesa, 0.0 if poe else CURSO_MESA, VELOCIDADE_MESA * delta)
	var c := _ao_lado()
	if c == null:
		_avisou = null
	if _passo == Passo.PARADA:
		_comecar(c)
	else:
		if c != _carreta and _passo in [Passo.LEVANDO, Passo.BUSCANDO]:
			_viajar(Passo.DESISTINDO, MESA)
		_tempo = minf(_tempo + delta, _duracao)
		if _tempo >= _duracao:
			_chegar()
	trabalhando = _passo != Passo.PARADA
	_aberta = move_toward(_aberta, 0.0 if levando else 1.0, delta * 4.0)
	_por_no_lugar()


## A florestal parada ao lado da grua, que ainda tem feixe para pôr ou tirar.
func _ao_lado() -> Carreta:
	for no in get_tree().get_nodes_in_group(Carreta.GRUPO):
		var c := no as Carreta
		if c == null or c.modelo.feixes <= 0 or not MATERIAL in c.modelo.materiais or c.velocidade_kmh() > VELOCIDADE:
			continue
		var d := to_local(c.global_transform * c.modelo.carga_base)
		var tras := global_basis.inverse() * c.global_basis.z
		if absf(d.x) < FOLGA_AO_LONGO and absf(d.z) < FOLGA_DE_LADO and absf(d.y) < 4.0 \
				and absf(rad_to_deg(atan2(tras.z, absf(tras.x)))) < ANGULO:
			return c
	return null


func _comecar(c: Carreta) -> void:
	if c == null:
		return
	var postos := c.feixes_postos()
	var acabou := postos >= c.modelo.feixes if poe else postos <= 0
	if acabou:
		if _avisou == null:
			_avisou = c
			Eventos.aviso.emit("A florestal já está cheia. Para descarregar, pare na grua da serraria." if poe else "A florestal está vazia. Para carregar, pare na grua do depósito de toras.")
		elif _carreta == c:
			_carreta = null
			Eventos.aviso.emit("Florestal cheia: %s. As cintas prendem quando você andar." % c.descrever_carga() if poe else "Florestal vazia. Pode sair.")
		return
	if not c.lona_livre():
		c.abrir_lona()
	if _avisou != c:
		_avisou = c
		Eventos.aviso.emit("A grua vai pôr as toras, um feixe por vez. Dá para sair antes de encher." if poe else "A grua vai tirar as toras, um feixe por vez.")
	# A mesa precisa ter um feixe para pegar, ou estar livre para o próximo.
	var pronta := _mesa <= 0.0 if poe else _mesa >= CURSO_MESA * 0.5
	if not c.lona_livre() or not pronta:
		return
	_carreta = c
	_vez = postos if poe else postos - 1
	if poe:
		levando = true
		_mesa = CURSO_MESA
		_viajar(Passo.LEVANDO, _lugar())
	else:
		_viajar(Passo.BUSCANDO, _lugar())


func _viajar(passo: Passo, para: Vector3) -> void:
	_passo = passo
	_de = _fundo
	_para = para
	_tempo = 0.0
	_duracao = VIAGEM_CHEIA if levando else VIAGEM_VAZIA


func _chegar() -> void:
	match _passo:
		Passo.LEVANDO:
			levando = false
			_carreta.definir_peso_carga((_vez + 1) * _carreta.modelo.peso_do_feixe(), MATERIAL)
			_viajar(Passo.VOLTANDO, MESA)
		Passo.BUSCANDO:
			levando = true
			_carreta.definir_peso_carga(_vez * _carreta.modelo.peso_do_feixe(), MATERIAL)
			_viajar(Passo.TRAZENDO, MESA)
		Passo.TRAZENDO:
			levando = false
			_mesa = 0.0
			_passo = Passo.PARADA
		Passo.DESISTINDO:
			# Na carga, o feixe volta para a mesa.
			if levando:
				_mesa = 0.0
			levando = false
			_carreta = null
			_passo = Passo.PARADA
		_:
			_passo = Passo.PARADA


## O fundo do feixe da vez na carreta, na grua.
func _lugar() -> Vector3:
	return to_local(_carreta.global_transform * _carreta.modelo.lugar_do_feixe(_vez))


# ------------------------------------------------------------------ movimento

func _por_no_lugar() -> void:
	if _passo in [Passo.LEVANDO, Passo.BUSCANDO]:
		_para = _lugar()
	var t := _tempo / _duracao if _passo != Passo.PARADA else 1.0
	_fundo = _caminho(_de, _para, t)
	_mirar(_fundo + Vector3.UP * PULSO_AO_FUNDO)
	_feixe_garra.visible = levando
	_garra.position = _fundo + Vector3.UP * PULSO_AO_FUNDO
	for i in _dentes.size():
		_dentes[i].rotation.x = (-1.0 if i % 2 == 0 else 1.0) * deg_to_rad(24.0) * _aberta
	_feixe_mesa.position = MESA + Vector3(0, 0, -_mesa)
	_feixe_mesa.visible = _mesa < CURSO_MESA - 0.01


## De um lugar a outro em volta da grua: sobe, gira pelo lado do destino (a mesa
## fica atrás dela) e desce.
func _caminho(de: Vector3, para: Vector3, t: float) -> Vector3:
	var a := de - BASE
	var b := para - BASE
	var ga := atan2(a.x, a.z)
	var gb := atan2(b.x, b.z)
	# A mesa está em ±180 graus: o giro vai pelo lado do outro ponto.
	if absf(absf(ga) - PI) < 0.02:
		ga = PI if gb >= 0.0 else -PI
	if absf(absf(gb) - PI) < 0.02:
		gb = PI if ga >= 0.0 else -PI
	var gira := smoothstep(0.22, 0.78, t)
	var g := lerpf(ga, gb, gira)
	var raio := lerpf(Vector2(a.x, a.z).length(), Vector2(b.x, b.z).length(), gira)
	var viagem := ALTURA_VIAGEM - PULSO_AO_FUNDO
	var y := lerpf(de.y, maxf(viagem, de.y), smoothstep(0.0, 0.34, t)) if t < 0.5 else lerpf(maxf(viagem, para.y), para.y, smoothstep(0.66, 1.0, t))
	return BASE + Vector3(sin(g) * raio, y, cos(g) * raio)


## Gira a grua e dobra as duas lanças até o pulso chegar ao ponto.
func _mirar(pulso: Vector3) -> void:
	var d := pulso - BASE
	_giro.rotation.y = atan2(-d.z, d.x)
	var r := Vector2(d.x, d.z).length()
	var h := d.y - ALTURA_OMBRO
	var alcance := clampf(sqrt(r * r + h * h), 0.1, LANCA * 2.0 - 0.01)
	var ombro := atan2(h, r) + acos(alcance / (2.0 * LANCA))
	var cotovelo := atan2(h - LANCA * sin(ombro), r - LANCA * cos(ombro))
	_lanca.rotation.z = ombro
	_braco.rotation.z = cotovelo - ombro


# ------------------------------------------------------------------ cenário

## Pendura uma caixa ou um cilindro do Patio em outro nó.
func _em(pai: Node3D, no: Node3D) -> Node3D:
	remove_child(no)
	pai.add_child(no)
	return no


func _montar_grua() -> void:
	_caixa(BASE + Vector3(0, 0.3, 0), Vector3(2.0, 0.6, 2.0), COR_CONCRETO, true)
	_cilindro(BASE + Vector3(0, 2.6, 0), 0.42, 4.2, COR_AMARELO, 20)
	_colisao_cilindro(BASE + Vector3(0, 2.6, 0), 0.45, 4.2)
	_cilindro(BASE + Vector3(0, 4.72, 0), 0.62, 0.16, COR_ACO, 20)
	_giro = Node3D.new()
	_giro.position = BASE + Vector3(0, ALTURA_OMBRO, 0)
	add_child(_giro)
	# A casa de máquinas, atrás do ombro, e a cabine ao lado.
	_em(_giro, _caixa(Vector3(-0.55, -0.1, 0), Vector3(1.5, 0.75, 1.1), COR_VERDE, false))
	_em(_giro, _caixa(Vector3(-1.4, -0.05, 0), Vector3(0.5, 0.65, 1.3), COR_ESCURA, false))
	_em(_giro, _caixa(Vector3(0.25, 0.25, 1.05), Vector3(1.2, 1.4, 0.95), COR_CREME, false))
	_em(_giro, _caixa(Vector3(0.36, 0.42, 1.05), Vector3(1.02, 0.72, 0.99), Color(0.12, 0.2, 0.24), false))
	_lanca = Node3D.new()
	_giro.add_child(_lanca)
	_em(_lanca, _caixa(Vector3(LANCA * 0.5, 0, 0), Vector3(LANCA, 0.42, 0.32), COR_VERDE, false))
	_em(_lanca, _caixa(Vector3(LANCA * 0.42, 0.3, 0), Vector3(LANCA * 0.5, 0.14, 0.14), COR_ACO, false))
	_braco = Node3D.new()
	_braco.position = Vector3(LANCA, 0, 0)
	_lanca.add_child(_braco)
	_em(_braco, _caixa(Vector3(LANCA * 0.5, 0, 0), Vector3(LANCA, 0.3, 0.24), COR_AMARELO, false))
	for no: Node3D in [_lanca, _braco]:
		var eixo := _em(no, _cilindro(Vector3.ZERO, 0.27, 0.46, COR_ACO, 16))
		eixo.rotation.x = PI / 2.0
	# A garra: pende do pulso, com o feixe sempre ao longo da pista.
	_garra = Node3D.new()
	add_child(_garra)
	_em(_garra, _cilindro(Vector3(0, -0.25, 0), 0.11, 0.6, COR_ACO, 12))
	_em(_garra, _caixa(Vector3(0, -0.62, 0), Vector3(0.75, 0.24, 0.55), COR_VERDE, false))
	for x: float in [-0.3, 0.3]:
		for lado: float in [1.0, -1.0]:
			var dente := Node3D.new()
			dente.position = Vector3(x, -0.66, lado * 0.22)
			_garra.add_child(dente)
			_em(dente, _caixa(Vector3(0, -0.02, lado * 0.5), Vector3(0.1, 0.14, 1.1), COR_VERDE, false))
			_em(dente, _caixa(Vector3(0, -0.55, lado * 0.99), Vector3(0.1, 1.1, 0.12), COR_VERDE, false))
			var ponta := _em(dente, _caixa(Vector3(0, -1.2, lado * 0.82), Vector3(0.1, 0.12, 0.5), COR_ACO, false))
			ponta.rotation.x = lado * deg_to_rad(28.0)
			_dentes.append(dente)
	_feixe_garra = _feixe(0)
	_feixe_garra.position = Vector3(0, -PULSO_AO_FUNDO, 0)
	_garra.add_child(_feixe_garra)


## A mesa de roletes, o depósito (ou a serraria) em que ela entra, as pilhas ao
## lado e as faixas da pista.
func _montar_mesa() -> void:
	var fim := MESA.z - CURSO_MESA - 1.3
	for x: float in [-1.1, 1.1]:
		_caixa(Vector3(x, 0.5, (MESA.z + 1.2 + fim) * 0.5), Vector3(0.16, 0.24, MESA.z + 1.2 - fim), COR_AMARELO, true)
		for z: float in [MESA.z + 0.9, MESA.z - 1.4]:
			_caixa(Vector3(x, 0.2, z), Vector3(0.16, 0.4, 0.16), COR_ACO, false)
	var z := MESA.z + 1.0
	while z > fim:
		var rolete := _cilindro(Vector3(0, 0.66, z), 0.085, 2.1, COR_ACO, 10)
		rolete.rotation.z = PI / 2.0
		z -= 0.48
	_feixe_mesa = _feixe(3)
	add_child(_feixe_mesa)
	# O galpão: aberto na frente, por onde os feixes entram e saem.
	var frente := MESA.z - 2.1
	var meio := (frente + fim) * 0.5
	var fundo := frente - fim
	for x: float in [-2.5, 2.5]:
		_caixa(Vector3(x, 1.9, meio), Vector3(0.2, 3.8, fundo), COR_MADEIRA, true)
	_caixa(Vector3(0, 1.9, fim), Vector3(5.2, 3.8, 0.2), COR_MADEIRA, true)
	_caixa(Vector3(0, 3.9, meio + 0.2), Vector3(5.8, 0.2, fundo + 1.0), COR_VERDE, false)
	_caixa(Vector3(0, 3.35, frente), Vector3(5.2, 0.9, 0.18), COR_CREME, false)
	_letreiro(Vector3(0, 3.35, frente + 0.11), "TORAS" if poe else "SERRARIA", 58, 0.0)
	for x: float in [-4.4, 4.4]:
		for k in 2:
			var monte := _feixe(1 + k + (2 if x > 0.0 else 0))
			monte.position = Vector3(x, 0.05 + 1.02 * k, MESA.z - 3.6)
			add_child(monte)
		for dx: float in [-1.0, 1.0]:
			_caixa(Vector3(x + dx, 0.45, MESA.z - 2.35), Vector3(0.14, 0.9, 0.14), COR_AMARELO, false)
	_placa(Vector3(0, 9.6, BASE.z), "CARGA DE TORAS" if poe else "DESCARGA DE TORAS", Color(0.75, 1.0, 0.8), 64)
	for dz: float in [-1.75, 1.75]:
		_caixa(Vector3(0, 0.012, dz), Vector3(20.0, 0.02, 0.16), Color(0.95, 0.85, 0.3), false)
	_caixa(Vector3(0, 0.014, 0), Vector3(0.5, 0.02, 3.4), COR_VERDE, false)
	var luz := OmniLight3D.new()
	luz.position = BASE + Vector3(0, 8.6, 1.5)
	luz.light_color = Color(1.0, 0.92, 0.78)
	luz.light_energy = 3.0
	luz.omni_range = 16.0
	luzes.append(luz)
	add_child(luz)


## Uma cópia de um dos feixes da camada de baixo da florestal, com a origem no
## meio do fundo e ao longo do eixo X.
func _feixe(qual: int) -> Node3D:
	var raiz := MODELO.cena_modelo.instantiate()
	var de := raiz.find_child("feixe_%d" % (qual % MODELO.baias + 1), true, false) as Node3D
	var no := Node3D.new()
	var copia := de.duplicate() as Node3D
	copia.position = Vector3.ZERO
	copia.rotation.y = PI / 2.0
	copia.visible = true
	no.add_child(copia)
	raiz.free()
	return no
