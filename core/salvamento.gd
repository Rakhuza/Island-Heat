extends Node
## Salvamento em user:// (autoload "Salvamento").
## Cada sistema guarda a sua parte numa seção própria:
##     Salvamento.gravar("recordes", dados)
##     var dados := Salvamento.ler("recordes")
## O arquivo tem um número de versão. Quando o formato mudar, aumente VERSAO e
## converta os dados antigos em _migrar(), em vez de descartá-los.

const CAMINHO := "user://save.json"
const VERSAO := 1

var _secoes: Dictionary = {}
var _so_memoria := false


func _ready() -> void:
	_carregar()


## Para testes automáticos: esquece o que foi carregado e para de gravar no
## disco, para que os testes não mexam no save do jogador.
func modo_teste() -> void:
	_so_memoria = true
	_secoes = {}


func ler(secao: String) -> Dictionary:
	var dados: Variant = _secoes.get(secao, {})
	return (dados as Dictionary).duplicate(true) if dados is Dictionary else {}


func gravar(secao: String, dados: Dictionary) -> void:
	_secoes[secao] = dados.duplicate(true)
	_escrever()


func _carregar() -> void:
	if not FileAccess.file_exists(CAMINHO):
		return
	var texto := FileAccess.get_file_as_string(CAMINHO)
	var conteudo: Variant = JSON.parse_string(texto)
	if not conteudo is Dictionary:
		push_warning("Salvamento: arquivo ilegível, começando do zero.")
		return
	var arquivo: Dictionary = _migrar(conteudo)
	var secoes: Variant = arquivo.get("secoes", {})
	if secoes is Dictionary:
		_secoes = secoes


func _escrever() -> void:
	if _so_memoria:
		return
	var f := FileAccess.open(CAMINHO, FileAccess.WRITE)
	if f == null:
		push_warning("Salvamento: não foi possível gravar %s." % CAMINHO)
		return
	f.store_string(JSON.stringify({"versao": VERSAO, "secoes": _secoes}, "\t"))


## Converte arquivos de versões anteriores para a atual.
func _migrar(arquivo: Dictionary) -> Dictionary:
	var _versao := int(arquivo.get("versao", 1))
	# Exemplo para o futuro:
	# if _versao < 2:
	#     ...converter...
	return arquivo
