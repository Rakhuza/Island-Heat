class_name GerenciadorCorrida
extends Node3D
## Conduz uma prova: monta os checkpoints do evento no trecho, cronometra e
## detecta a rota e a chegada.
##
## Contrato:
##   recebe   um EventoCorrida, o Trecho e o carro participante;
##   oferece  estado, tempo, rota e os sinais iniciou, terminou(resultado)
##            e voltou_largada. Também emite Eventos.corrida_iniciada e
##            Eventos.corrida_terminada para o resto do jogo.
## Não sabe de HUD, câmera, recordes nem dinheiro.

signal iniciou
signal terminou(resultado: Dictionary)
## O carro voltou à largada depois de terminar.
signal voltou_largada

enum Estado { AGUARDANDO, CORRENDO, TERMINADA }

const ID_LARGADA := "largada"
const ID_CHEGADA := "chegada"
const PREFIXO_ROTA := "rota:"

var evento: EventoCorrida
var carro: Carro
var estado := Estado.AGUARDANDO
var tempo := 0.0
var rota := ""


func preparar(novo_evento: EventoCorrida, trecho: Trecho, participante: Carro) -> void:
	evento = novo_evento
	carro = participante
	for filho in get_children():
		filho.queue_free()
	_checkpoint(ID_LARGADA, trecho.marcador(evento.marcador_largada), evento.tamanho_largada)
	_checkpoint(ID_CHEGADA, trecho.marcador(evento.marcador_chegada), evento.tamanho_chegada)
	for r in evento.rotas:
		_checkpoint(PREFIXO_ROTA + r.id, trecho.marcador(r.marcador), r.tamanho_checkpoint)
	reiniciar()


## Volta ao estado de espera na largada.
func reiniciar() -> void:
	estado = Estado.AGUARDANDO
	tempo = 0.0
	rota = ""


func _physics_process(delta: float) -> void:
	if estado == Estado.CORRENDO:
		tempo += delta


func _checkpoint(id: String, pos: Vector3, tamanho: Vector3) -> void:
	var c := Checkpoint.criar(id, pos, tamanho)
	add_child(c)
	c.carro_entrou.connect(_on_entrou)
	c.carro_saiu.connect(_on_saiu)


func _on_entrou(id: String, corpo: Node3D) -> void:
	if corpo != carro:
		return
	if id.begins_with(PREFIXO_ROTA):
		if estado == Estado.CORRENDO:
			rota = id.trim_prefix(PREFIXO_ROTA)
	elif id == ID_CHEGADA:
		if estado == Estado.CORRENDO:
			_terminar()
	elif id == ID_LARGADA:
		if estado == Estado.TERMINADA:
			reiniciar()
			voltou_largada.emit()


func _on_saiu(id: String, corpo: Node3D) -> void:
	if corpo != carro:
		return
	if id == ID_LARGADA and estado == Estado.AGUARDANDO and evento.larga_ao_sair:
		estado = Estado.CORRENDO
		tempo = 0.0
		rota = ""
		if evento.mensagem_largada != "":
			Eventos.aviso.emit(evento.mensagem_largada)
		iniciou.emit()
		Eventos.corrida_iniciada.emit(evento)


func _terminar() -> void:
	estado = Estado.TERMINADA
	var resultado := {
		"evento": evento.id,
		"rota": rota,
		"preparacao": carro.preparacao.nome if carro.preparacao != null else "",
		"tempo": tempo,
	}
	terminou.emit(resultado)
	Eventos.corrida_terminada.emit(resultado)
