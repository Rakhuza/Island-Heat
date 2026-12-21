class_name CargaPaletes
extends RefCounted
## O que se vê mexer num baú: as portas de trás (porta_e, porta_d, com a origem
## na dobradiça), as fileiras de paletes (paletes_1, paletes_2…, da frente para
## trás) e, num bitrem, a passagem entre os dois baús (porta_enrolar, com a
## origem em cima, e a ponte, a chapa que desce entre os assoalhos). Na doca,
## cada fileira desliza do armazém até o lugar dela, ou volta (as do baú da
## frente, por dentro do de trás); fora dela, aparece ou some no lugar. Só o
## visual: o peso e o estado das portas são da Carreta.
##
## Contrato:
##   recebe   o modelo 3D da carreta e o ModeloCarreta (criar()), ou o de um
##            caminhão com baú e as medidas dele (criar_para())
##   oferece  atualizar(delta, abertas, passagem_aberta, cheias, deslizando) a
##            cada quadro, definir_fim(z), abertura (das portas: 0 = fechadas,
##            1 = encostadas na lateral), passagem (0 a 1) e parada()

## Segundos para as portas, ou a passagem, abrirem ou fecharem.
const DURACAO_PORTAS := 2.0
const DURACAO_PASSAGEM := 2.0
## Velocidade dos paletes (m/s) e quanto eles entram no armazém.
const VELOCIDADE := 3.2
const RECUO := 3.4
## O que sobra da porta de enrolar, aberta.
const ENROLADA := 0.04

var abertura := 0.0
var passagem := 0.0

var _angulo := 0.0
## [Node3D, sentido do giro]
var _portas: Array = []
var _enrolar: Node3D
var _ponte: Node3D
var _fileiras: Array[Node3D] = []
var _lugares: Array[Vector3] = []
var _meios: Array[float] = []
## Quanto cada fileira está para trás do lugar dela, e quanto fica fora do baú.
var _falta: Array[float] = []
var _fora: Array[float] = []
var _fim := 0.0


## Pega os nós do modelo. Devolve null se ele não leva paletes.
static func criar(visual: Node3D, modelo: ModeloCarreta) -> CargaPaletes:
	if modelo.fileiras <= 0:
		return null
	var lugares: Array[float] = []
	for i in modelo.fileiras:
		lugares.append(modelo.lugar_da_fileira(i))
	return criar_para(visual, lugares, modelo.abertura_portas, modelo.traseira)


## O mesmo, para quem não é carreta (o baú de um caminhão, ModeloBauCaminhao):
## o meio de cada fileira em Z, quanto as portas giram (graus) e onde o baú
## termina atrás.
static func criar_para(visual: Node3D, lugares: Array[float], abertura_portas: float, traseira: float) -> CargaPaletes:
	if lugares.is_empty():
		return null
	var c := CargaPaletes.new()
	c._angulo = deg_to_rad(abertura_portas)
	c._fim = traseira
	for par: Array in [["porta_d", 1.0], ["porta_e", -1.0]]:
		var no := visual.find_child(par[0], true, false) as Node3D
		if no != null:
			c._portas.append([no, par[1]])
	c._enrolar = visual.find_child("porta_enrolar", true, false) as Node3D
	c._ponte = visual.find_child("ponte", true, false) as Node3D
	for i in lugares.size():
		var no := visual.find_child("paletes_%d" % (i + 1), true, false) as Node3D
		if no == null:
			continue
		var fora := c._fim - lugares[i] + RECUO
		no.visible = false
		c._fileiras.append(no)
		c._lugares.append(no.position)
		c._meios.append(lugares[i])
		c._fora.append(fora)
		c._falta.append(fora)
	return c


## Onde fica a doca, em Z no corpo desta carreta: a traseira dela ou, para o baú
## da frente de um bitrem, a do de trás.
func definir_fim(z: float) -> void:
	if is_equal_approx(z, _fim):
		return
	_fim = z
	for i in _fora.size():
		var fora := _fim - _meios[i] + RECUO
		_falta[i] = fora if _falta[i] >= _fora[i] else minf(_falta[i], fora)
		_fora[i] = fora


## Leva as portas e a passagem ao estado pedido e as `cheias` primeiras fileiras
## para dentro.
func atualizar(delta: float, abertas: bool, passagem_aberta: bool, cheias: int, deslizando: bool) -> void:
	var alvo := 1.0 if abertas else 0.0
	if abertura != alvo:
		abertura = move_toward(abertura, alvo, delta / DURACAO_PORTAS)
		for par: Array in _portas:
			(par[0] as Node3D).rotation.y = float(par[1]) * _angulo * smoothstep(0.0, 1.0, abertura)
	alvo = 1.0 if passagem_aberta else 0.0
	if passagem != alvo:
		passagem = move_toward(passagem, alvo, delta / DURACAO_PASSAGEM)
		# Primeiro desce a chapa, depois sobem as portas de enrolar.
		if _ponte != null:
			_ponte.rotation.x = PI * 0.5 * smoothstep(0.0, 0.5, passagem)
		if _enrolar != null:
			_enrolar.scale.y = lerpf(1.0, ENROLADA, smoothstep(0.4, 1.0, passagem))
	var a_vista := abertura > 0.0 or passagem > 0.0
	for i in _fileiras.size():
		var destino := 0.0 if i < cheias else _fora[i]
		_falta[i] = move_toward(_falta[i], destino, VELOCIDADE * delta) if deslizando else destino
		# Com tudo fechado ninguém vê: nem desenha.
		_fileiras[i].visible = _falta[i] < _fora[i] and a_vista
		_fileiras[i].position = _lugares[i] + Vector3(0.0, 0.0, _falta[i])


## Nenhuma fileira está no meio do caminho.
func parada() -> bool:
	for i in _falta.size():
		if _falta[i] > 0.0 and _falta[i] < _fora[i]:
			return false
	return true
