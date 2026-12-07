class_name Recordes
extends RefCounted
## Melhores tempos por evento, rota e carro (id do ModeloCarro). Persistem no
## Salvamento.

const SECAO := "recordes"

var _tempos: Dictionary = {} # "evento|rota|carro" -> segundos


func carregar() -> void:
	_tempos = Salvamento.ler(SECAO)


## Registra um resultado. Devolve true se for recorde novo.
func registrar(resultado: Dictionary) -> bool:
	var chave := _chave(resultado["evento"], resultado["rota"], resultado["carro"])
	var t := float(resultado["tempo"])
	if _tempos.has(chave) and t >= float(_tempos[chave]):
		return false
	_tempos[chave] = t
	Salvamento.gravar(SECAO, _tempos)
	return true


## Melhor tempo, ou -1 se não houver.
func melhor(evento: String, rota: String, carro: String) -> float:
	return float(_tempos.get(_chave(evento, rota, carro), -1.0))


func _chave(evento: String, rota: String, carro: String) -> String:
	return "%s|%s|%s" % [evento, rota, carro]
