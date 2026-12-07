class_name GerenciadorCorrida
extends Node3D
## Conduz uma prova: monta os checkpoints do evento no trecho, cronometra,
## detecta a rota e a chegada de cada carro e calcula a colocação.
##
## Contrato:
##   recebe   um EventoCorrida, o Trecho, o carro do jogador e os carros rivais
##            (cada rival com um ControladorPiloto, ligado só durante a prova);
##   oferece  estado, tempo, rota (do jogador) e os sinais iniciou,
##            terminou(resultado) e voltou_largada. Também emite
##            Eventos.corrida_iniciada e Eventos.corrida_terminada.
## A prova começa quando o JOGADOR sai da largada. Ela termina para o jogador
## quando ele chega; os rivais que ainda não chegaram continuam correndo.
## Numa prova legal (EventoCorrida.proibe_nitro), o nitro de todos fica
## desligado da largada até a chegada do jogador; ao reiniciar, os rivais voltam
## às vagas com a garrafa cheia. Não sabe de HUD, câmera, recordes nem dinheiro.

signal iniciou
signal terminou(resultado: Dictionary)
## O jogador voltou à largada depois de terminar.
signal voltou_largada

enum Estado { AGUARDANDO, CORRENDO, TERMINADA }

const ID_LARGADA := "largada"
const ID_CHEGADA := "chegada"
const PREFIXO_ROTA := "rota:"

var evento: EventoCorrida
var trecho: Trecho
var jogador: Carro
var rivais: Array[Carro] = []
var estado := Estado.AGUARDANDO
## Tempo do jogador desde a largada.
var tempo := 0.0
## Rota detectada do jogador ("" enquanto não passou por nenhuma).
var rota := ""

var _relogio := 0.0
## Por carro: {"rota": String, "chegada": float (-1 = não chegou)}
var _situacao: Dictionary = {}


func preparar(novo_evento: EventoCorrida, novo_trecho: Trecho, carro_jogador: Carro, carros_rivais: Array[Carro] = []) -> void:
	evento = novo_evento
	trecho = novo_trecho
	jogador = carro_jogador
	rivais = carros_rivais
	for filho in get_children():
		filho.queue_free()
	_checkpoint(ID_LARGADA, trecho.marcador(evento.marcador_largada), evento.tamanho_largada)
	_checkpoint(ID_CHEGADA, trecho.marcador(evento.marcador_chegada), evento.tamanho_chegada)
	for r in evento.rotas:
		_checkpoint(PREFIXO_ROTA + r.id, trecho.marcador(r.marcador), r.tamanho_checkpoint)
	reiniciar()


## Volta ao estado de espera: os rivais voltam às suas vagas e param.
## O jogador não é movido (quem decide isso é quem chamou).
func reiniciar() -> void:
	estado = Estado.AGUARDANDO
	tempo = 0.0
	rota = ""
	_relogio = 0.0
	_situacao.clear()
	_bloquear_nitro(false)
	for i in rivais.size():
		var r := rivais[i]
		if r.controlador != null:
			r.controlador.ativo = false
		r.encher_nitro()
		r.teleportar(trecho.transform_largada(i + 1))


## Colocação de cada carro, do primeiro ao último. Quem não chegou fica no fim.
## Itens: {"nome": String, "tempo": float (-1 = não chegou), "jogador": bool}
func classificacao() -> Array[Dictionary]:
	var lista: Array[Dictionary] = []
	for c in _participantes():
		var chegada := float(_situacao.get(c, {}).get("chegada", -1.0))
		lista.append({"nome": c.nome_piloto, "tempo": chegada, "jogador": c == jogador})
	lista.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var ta: float = a["tempo"]
		var tb: float = b["tempo"]
		if ta < 0.0:
			return false
		if tb < 0.0:
			return true
		return ta < tb)
	return lista


func _physics_process(delta: float) -> void:
	if estado != Estado.AGUARDANDO:
		_relogio += delta
	if estado == Estado.CORRENDO:
		tempo += delta


func _participantes() -> Array[Carro]:
	var lista: Array[Carro] = [jogador]
	lista.append_array(rivais)
	return lista


func _checkpoint(id: String, pos: Vector3, tamanho: Vector3) -> void:
	var c := Checkpoint.criar(id, pos, tamanho)
	add_child(c)
	c.carro_entrou.connect(_on_entrou)
	c.carro_saiu.connect(_on_saiu)


func _on_entrou(id: String, corpo: Node3D) -> void:
	var carro := corpo as Carro
	if carro == null or not _participantes().has(carro):
		return
	if estado == Estado.AGUARDANDO:
		return
	var s: Dictionary = _situacao.get(carro, {"rota": "", "chegada": -1.0})
	_situacao[carro] = s
	if id.begins_with(PREFIXO_ROTA):
		if float(s["chegada"]) < 0.0:
			s["rota"] = id.trim_prefix(PREFIXO_ROTA)
			if carro == jogador and estado == Estado.CORRENDO:
				rota = s["rota"]
	elif id == ID_CHEGADA:
		if float(s["chegada"]) < 0.0:
			s["chegada"] = _relogio
			if carro.controlador != null and carro != jogador:
				carro.controlador.ativo = false
			if carro == jogador and estado == Estado.CORRENDO:
				_terminar()
	elif id == ID_LARGADA:
		if carro == jogador and estado == Estado.TERMINADA:
			reiniciar()
			voltou_largada.emit()


func _on_saiu(id: String, corpo: Node3D) -> void:
	if corpo != jogador:
		return
	if id == ID_LARGADA and estado == Estado.AGUARDANDO and evento.larga_ao_sair:
		estado = Estado.CORRENDO
		tempo = 0.0
		rota = ""
		_relogio = 0.0
		for r in rivais:
			_situacao[r] = {"rota": "", "chegada": -1.0}
			if r.controlador != null:
				r.controlador.ativo = true
		if evento.mensagem_largada != "":
			Eventos.aviso.emit(evento.mensagem_largada)
		if evento.proibe_nitro:
			_bloquear_nitro(true)
			if jogador.tem_nitro():
				Eventos.aviso.emit("Prova legal: o nitro foi lacrado na vistoria.")
		iniciou.emit()
		Eventos.corrida_iniciada.emit(evento)


func _bloquear_nitro(bloquear: bool) -> void:
	for c in _participantes():
		if c != null:
			c.nitro_bloqueado = bloquear


func _terminar() -> void:
	estado = Estado.TERMINADA
	jogador.nitro_bloqueado = false
	var lista := classificacao()
	var posicao := 1
	for i in lista.size():
		if lista[i]["jogador"]:
			posicao = i + 1
	var resultado := {
		"evento": evento.id,
		"rota": rota,
		"carro": jogador.modelo.id() if jogador.modelo != null else "",
		"nome_carro": jogador.modelo.nome_completo() if jogador.modelo != null else "",
		"tempo": tempo,
		"posicao": posicao,
		"participantes": lista.size(),
		"classificacao": lista,
	}
	terminou.emit(resultado)
	Eventos.corrida_terminada.emit(resultado)
