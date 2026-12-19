class_name CargaFeixes
extends RefCounted
## Os feixes de toras que se veem numa florestal (feixe_1, feixe_2…: a camada de
## baixo, da frente para trás, e depois a de cima) e as cintas (cinta_1…, uma
## por baia), que só prendem a baia cheia. Só o visual: o peso é da Carreta e
## quem põe e tira os feixes é a GruaToras.
##
## Contrato:
##   recebe   o modelo 3D da carreta e o ModeloCarreta (criar())
##   oferece  atualizar(postos, soltas) a cada quadro

var _feixes: Array[Node3D] = []
var _cintas: Array[Node3D] = []


## Pega os nós do modelo. Devolve null se a carga dele não é de feixes.
static func criar(visual: Node3D, modelo: ModeloCarreta) -> CargaFeixes:
	if modelo.feixes <= 0:
		return null
	var c := CargaFeixes.new()
	for i in modelo.feixes:
		c._feixes.append(visual.find_child("feixe_%d" % (i + 1), true, false) as Node3D)
	for i in modelo.baias:
		c._cintas.append(visual.find_child("cinta_%d" % (i + 1), true, false) as Node3D)
	c.atualizar(0, false)
	return c


## Mostra os `postos` primeiros feixes e, se não estão soltas, as cintas das
## baias cheias.
func atualizar(postos: int, soltas: bool) -> void:
	for i in _feixes.size():
		if _feixes[i] != null:
			_feixes[i].visible = i < postos
	var de_cima := _feixes.size() - _cintas.size()
	for i in _cintas.size():
		if _cintas[i] != null:
			_cintas[i].visible = not soltas and de_cima + i < postos
