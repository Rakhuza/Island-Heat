class_name BracoEnchimento
extends Patio
## O braço de enchimento do pátio de cargas (docs/carretas.md): uma plataforma
## ao lado da pista, coberta, com um braço para cada boca do tanque. Parado
## embaixo dela, em qualquer dos dois sentidos, o tanque abre as tampas, os
## braços giram até as bocas e descem, e só então a gasolina entra. Atrás ficam
## os tanques de armazenagem, dentro do dique. A pista corre ao longo do eixo X
## e a origem é o meio dela, no chão.
##
## Contrato:
##   recebe   carro (o do jogador; só a carreta dele enche)
##   oferece  luzes (do Patio), carregando e descidos (de 0 a 1)

const MATERIAL := "gasolina"
## O meio do tanque a até isto do meio da pista (ao longo e de lado), e o ângulo
## (graus) com ela.
const FOLGA_AO_LONGO := 1.2
const FOLGA_DE_LADO := 0.8
const ANGULO := 8.0
const VELOCIDADE := 2.0
## Segundos para encher um tanque vazio, e para os braços girarem e descerem.
const SEGUNDOS_CHEIO := 15.0
const DURACAO_BRACOS := 2.4

## Onde cada braço gira, ao longo da pista e na beira da plataforma.
const PIVOS_X := [-4.5, -1.5, 1.5, 4.5]
const PIVO_Z := 2.75
const ALTURA_BRACO := 4.75
## Cano de descida: recolhido, e quanto entra na boca.
const CANO_RECOLHIDO := 0.5
const ENTRA_NA_BOCA := 0.12

const COR_ZARCAO := Color(0.62, 0.24, 0.17)
const COR_MARINHO := Color(0.1, 0.16, 0.26)
const COR_CLARA := Color(0.82, 0.83, 0.82)
const COR_AMARELO := Color(0.95, 0.75, 0.1)

var carro: Carro
## Está entrando gasolina agora.
var carregando := false
## 0 = os braços recolhidos, 1 = dentro das bocas.
var descidos := 0.0

var _bracos: Array[MeshInstance3D] = []
var _canos: Array[MeshInstance3D] = []
## A boca de cada braço, no nó da plataforma.
var _alvos: Array[Vector3] = []
## O tanque que já ouviu o aviso das tampas.
var _avisado: Carreta


func _ready() -> void:
	for x: float in PIVOS_X:
		_alvos.append(Vector3(x, 3.2, 0.0))
	_montar_plataforma()
	_montar_tanques()
	_mover_bracos()


func _physics_process(delta: float) -> void:
	carregando = false
	var c := _embaixo()
	if c == null:
		_avisado = null
	var cabe := c != null and c.velocidade_kmh() <= VELOCIDADE and c.aceita(MATERIAL) and c.peso_carga < c.modelo.carga_maxima
	if cabe:
		if not c.lona_livre() and descidos == 0.0:
			_abrir(c)
		elif c.lona_livre():
			_mirar(c)
	var alvo := 1.0 if cabe and c.lona_livre() else 0.0
	if descidos != alvo:
		descidos = move_toward(descidos, alvo, delta / DURACAO_BRACOS)
		_mover_bracos()
	if cabe and descidos >= 1.0:
		carregando = true
		if not c.encher(c.modelo.carga_maxima / SEGUNDOS_CHEIO * delta, MATERIAL):
			Eventos.aviso.emit("Tanque cheio: %s. As tampas fecham quando você andar." % c.descrever_carga())


## O tanque do jogador parado embaixo da plataforma, ou null.
func _embaixo() -> Carreta:
	if carro == null or carro.freeze or carro.carreta == null:
		return null
	for c in carro.carreta.unidades():
		if c.modelo.tampas.is_empty() or not MATERIAL in c.modelo.materiais:
			continue
		var d := to_local(c.global_transform * c.modelo.carga_base)
		var frente := global_basis.inverse() * c.global_basis.z
		if absf(d.x) < FOLGA_AO_LONGO and absf(d.z) < FOLGA_DE_LADO and absf(d.y) < 4.0 \
				and absf(rad_to_deg(atan2(frente.z, absf(frente.x)))) < ANGULO:
			return c
	return null


func _abrir(c: Carreta) -> void:
	c.abrir_lona()
	if _avisado != c:
		_avisado = c
		Eventos.aviso.emit("Abrindo as tampas para carregar %s. Dá para sair antes de encher." % MaterialCarga.buscar(MATERIAL).nome)


## Cada braço vai à boca que está na frente dele, para qualquer lado que o
## caminhão esteja virado.
func _mirar(c: Carreta) -> void:
	var bocas: Array[Vector3] = []
	for b in c.modelo.tampas:
		bocas.append(to_local(c.global_transform * b))
	bocas.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.x < b.x)
	for i in mini(bocas.size(), _alvos.size()):
		_alvos[i] = bocas[i]


## Primeiro o braço gira por cima até a boca; depois o cano desce.
func _mover_bracos() -> void:
	var gira := smoothstep(0.0, 0.55, descidos)
	var desce := smoothstep(0.55, 1.0, descidos)
	for i in _bracos.size():
		var pivo := Vector3(PIVOS_X[i], ALTURA_BRACO, PIVO_Z)
		var dobrado := pivo + Vector3(2.3, 0.0, 0.0)
		var boca := Vector3(_alvos[i].x, ALTURA_BRACO, _alvos[i].z)
		var ponta := pivo + (dobrado - pivo).slerp(boca - pivo, gira)
		var ao_longo := ponta - pivo
		_bracos[i].transform = Transform3D(Basis(Vector3.UP, atan2(-ao_longo.z, ao_longo.x)).scaled_local(Vector3(ao_longo.length(), 1.0, 1.0)), (pivo + ponta) * 0.5)
		var comprimento := lerpf(CANO_RECOLHIDO, ALTURA_BRACO - _alvos[i].y + ENTRA_NA_BOCA, desce)
		_canos[i].transform = Transform3D(Basis.from_scale(Vector3(1.0, comprimento, 1.0)), ponta + Vector3.DOWN * comprimento * 0.5)


# ------------------------------------------------------------------ cenário

func _montar_plataforma() -> void:
	# Pés, cobertura e testeira.
	for x: float in [-7.6, 0.0, 7.6]:
		for z: float in [-3.25, 4.7]:
			_caixa(Vector3(x, 3.1, z), Vector3(0.3, 6.2, 0.3), COR_CLARA, true)
			_caixa(Vector3(x, 0.5, z), Vector3(0.7, 1.0, 0.7), COR_AMARELO, true)
	_caixa(Vector3(0, 6.3, 1.0), Vector3(16.6, 0.2, 8.8), COR_CLARA, false)
	for z: float in [-3.4, 5.4]:
		_caixa(Vector3(0, 6.45, z), Vector3(16.6, 0.9, 0.12), COR_ZARCAO, false)
		_caixa(Vector3(0, 5.95, z), Vector3(16.6, 0.1, 0.14), COR_MARINHO, false)
	for x: float in [-8.3, 8.3]:
		_caixa(Vector3(x, 6.45, 1.0), Vector3(0.12, 0.9, 8.8), COR_ZARCAO, false)
		_caixa(Vector3(x, 5.95, 1.0), Vector3(0.14, 0.1, 8.8), COR_MARINHO, false)
		_letreiro(Vector3(x + signf(x) * 0.08, 6.45, 1.0), "COMBUSTÍVEL", 62, signf(x) * PI / 2.0)
	_letreiro(Vector3(0, 6.45, -3.48), "PORTOMAR COMBUSTÍVEIS", 62, PI)
	_letreiro(Vector3(0, 6.45, 5.48), "PORTOMAR COMBUSTÍVEIS", 62, 0.0)
	# O piso da plataforma, o guarda-corpo e a escada.
	_caixa(Vector3(0, 3.2, 3.7), Vector3(13.4, 0.12, 1.7), COR_ACO, true)
	for y: float in [3.75, 4.2]:
		_caixa(Vector3(0, y, 4.5), Vector3(13.4, 0.05, 0.05), COR_AMARELO, false)
		for x: float in [-6.7, 6.7]:
			_caixa(Vector3(x, y, 3.7), Vector3(0.05, 0.05, 1.6), COR_AMARELO, false)
	for k in 7:
		_caixa(Vector3(-6.7 + k * 13.4 / 6.0, 3.72, 4.5), Vector3(0.05, 1.0, 0.05), COR_AMARELO, false)
	for k in 12:
		_caixa(Vector3(6.95 + k * 0.27, 3.05 - k * 0.27, 3.7), Vector3(0.28, 0.05, 1.1), COR_ACO, false)
	for z: float in [3.14, 4.26]:
		var viga := _caixa(Vector3(8.4, 1.6, z), Vector3(4.5, 0.16, 0.06), COR_AMARELO, false)
		viga.rotation.z = -PI / 4.0
	# O cano mestre, os pivôs e os braços.
	_caixa(Vector3(0, ALTURA_BRACO, PIVO_Z + 0.3), Vector3(10.6, 0.22, 0.22), COR_ZARCAO, false)
	for x: float in [-5.2, 5.2]:
		_caixa(Vector3(x, 2.4, PIVO_Z + 0.3), Vector3(0.22, 4.8, 0.22), COR_ZARCAO, true)
	for x: float in PIVOS_X:
		_cilindro(Vector3(x, ALTURA_BRACO, PIVO_Z), 0.17, 0.42, COR_ACO)
		_caixa(Vector3(x, ALTURA_BRACO, PIVO_Z + 0.15), Vector3(0.14, 0.14, 0.3), COR_ACO, false)
		var braco := _caixa(Vector3.ZERO, Vector3(1.0, 0.13, 0.13), COR_CLARA, false) as MeshInstance3D
		_bracos.append(braco)
		_canos.append(_cilindro(Vector3.ZERO, 0.085, 1.0, COR_ZARCAO))
	# Faixas da pista e a marca do meio do tanque.
	for z: float in [-1.75, 1.75]:
		_caixa(Vector3(0, 0.012, z), Vector3(22.0, 0.02, 0.16), Color(0.95, 0.85, 0.3), false)
	_caixa(Vector3(0, 0.014, 0), Vector3(0.5, 0.02, 3.4), COR_ZARCAO, false)
	for x: float in [-4.5, 4.5]:
		var luz := OmniLight3D.new()
		luz.position = Vector3(x, 5.9, 0.6)
		luz.light_color = Color(1.0, 0.95, 0.85)
		luz.light_energy = 2.5
		luz.omni_range = 11.0
		luzes.append(luz)
		add_child(luz)


## Dois tanques de armazenagem dentro do dique, e os canos até a plataforma.
func _montar_tanques() -> void:
	var z := 9.7
	for x: float in [-4.6, 3.4]:
		var p := Vector3(x, 0, z)
		_cilindro(p + Vector3(0, 3.3, 0), 3.0, 6.6, COR_CLARA, 28)
		_cilindro(p + Vector3(0, 1.1, 0), 3.03, 2.2, COR_ZARCAO, 28)
		_cilindro(p + Vector3(0, 2.28, 0), 3.04, 0.16, COR_MARINHO, 28)
		_cilindro(p + Vector3(0, 6.65, 0), 3.06, 0.14, COR_ACO, 28)
		_cilindro(p + Vector3(0.9, 6.95, 0.4), 0.3, 0.5, COR_ACO)
		_colisao_cilindro(p + Vector3(0, 3.3, 0), 3.0, 6.6)
		# Do tanque ao cano mestre.
		_caixa(p + Vector3(0, 0.45, -4.6), Vector3(0.2, 0.2, 3.8), COR_ZARCAO, false)
	_caixa(Vector3(0, 0.45, PIVO_Z + 0.3), Vector3(10.6, 0.2, 0.2), COR_ZARCAO, false)
	for dz: float in [-3.7, 3.7]:
		_caixa(Vector3(-0.6, 0.4, z + dz), Vector3(15.6, 0.8, 0.25), COR_CONCRETO, true)
	for x: float in [-8.4, 7.2]:
		_caixa(Vector3(x, 0.4, z), Vector3(0.25, 0.8, 7.4), COR_CONCRETO, true)
