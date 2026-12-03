extends Node
## Relógio do jogo (autoload "Relogio"). A hora anda sozinha e decide quando
## os encontros acontecem e como está o céu.
##
## Contrato: oferece hora (0 a 24), texto(), esta_entre(), adiantar() e o sinal
## global Eventos.hora_mudou, emitido a cada minuto do jogo.

## Minutos do jogo por segundo real. 1,0 = um dia inteiro em 24 minutos.
const MINUTOS_POR_SEGUNDO := 1.0
## Hora em que a sessão começa: fim de tarde, com o encontro abrindo logo.
const HORA_INICIAL := 18.5

var hora := HORA_INICIAL
var pausado := false
var _ultimo_minuto := -1


func _process(delta: float) -> void:
	if pausado:
		return
	_avancar(delta * MINUTOS_POR_SEGUNDO / 60.0)


## Pula o tempo, por exemplo esperando na garagem.
func adiantar(horas: float) -> void:
	_avancar(horas)


func definir(nova_hora: float) -> void:
	hora = fposmod(nova_hora, 24.0)
	_avisar()


## "21:05"
func texto() -> String:
	var minutos := int(hora * 60.0)
	return "%02d:%02d" % [minutos / 60, minutos % 60]


## Se a hora atual está no intervalo [inicio, fim), que pode virar a meia-noite (19 a 2).
func esta_entre(inicio: float, fim: float) -> bool:
	if inicio <= fim:
		return hora >= inicio and hora < fim
	return hora >= inicio or hora < fim


func _avancar(horas: float) -> void:
	hora = fposmod(hora + horas, 24.0)
	_avisar()


func _avisar() -> void:
	var minuto := int(hora * 60.0)
	if minuto != _ultimo_minuto:
		_ultimo_minuto = minuto
		Eventos.hora_mudou.emit(hora)
