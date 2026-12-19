class_name CargaPaletes
extends RefCounted
## O que se vê mexer num baú: as portas de trás (porta_e, porta_d, com a origem
## na dobradiça) e as fileiras de paletes (paletes_1, paletes_2…, da frente
## para trás). Na doca, cada fileira desliza do armazém até o lugar dela, ou
## volta; fora dela, aparece ou some no lugar. Só o visual: o peso e o estado
## das portas são da Carreta.
##
## Contrato:
##   recebe   o modelo 3D da carreta e o ModeloCarreta (criar())
##   oferece  atualizar(delta, abertas, cheias, deslizando) a cada quadro,
##            abertura (0 = fechadas, 1 = encostadas na lateral) e parada()

## Segundos para as portas abrirem ou fecharem.
const DURACAO_PORTAS := 2.0
## Velocidade dos paletes (m/s) e quanto eles entram no armazém.
const VELOCIDADE := 3.2
const RECUO := 3.4

var abertura := 0.0

var _angulo := 0.0
## [Node3D, sentido do giro]
var _portas: Array = []
var _fileiras: Array[Node3D] = []
var _lugares: Array[Vector3] = []
## Quanto cada fileira está para trás do lugar dela, e quanto fica fora do baú.
var _falta: Array[float] = []
var _fora: Array[float] = []


## Pega os nós do modelo. Devolve null se ele não tem portas.
static func criar(visual: Node3D, modelo: ModeloCarreta) -> CargaPaletes:
	if not modelo.tem_portas():
		return null
	var c := CargaPaletes.new()
	c._angulo = deg_to_rad(modelo.abertura_portas)
	for par: Array in [["porta_d", 1.0], ["porta_e", -1.0]]:
		var no := visual.find_child(par[0], true, false) as Node3D
		if no != null:
			c._portas.append([no, par[1]])
	for i in modelo.fileiras:
		var no := visual.find_child("paletes_%d" % (i + 1), true, false) as Node3D
		if no == null:
			continue
		var fora := modelo.traseira - modelo.lugar_da_fileira(i) + RECUO
		no.visible = false
		c._fileiras.append(no)
		c._lugares.append(no.position)
		c._fora.append(fora)
		c._falta.append(fora)
	return c


## Leva as portas ao estado pedido e as `cheias` primeiras fileiras para dentro.
func atualizar(delta: float, abertas: bool, cheias: int, deslizando: bool) -> void:
	var alvo := 1.0 if abertas else 0.0
	if abertura != alvo:
		abertura = move_toward(abertura, alvo, delta / DURACAO_PORTAS)
		for par: Array in _portas:
			(par[0] as Node3D).rotation.y = float(par[1]) * _angulo * smoothstep(0.0, 1.0, abertura)
	for i in _fileiras.size():
		var destino := 0.0 if i < cheias else _fora[i]
		_falta[i] = move_toward(_falta[i], destino, VELOCIDADE * delta) if deslizando else destino
		# Com as portas fechadas ninguém vê: nem desenha.
		_fileiras[i].visible = _falta[i] < _fora[i] and abertura > 0.0
		_fileiras[i].position = _lugares[i] + Vector3(0.0, 0.0, _falta[i])


## Nenhuma fileira está no meio do caminho.
func parada() -> bool:
	for i in _falta.size():
		if _falta[i] > 0.0 and _falta[i] < _fora[i]:
			return false
	return true
