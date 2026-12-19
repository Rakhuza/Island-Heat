extends Node
## Salvamento em user:// (autoload "Salvamento").
## Cada sistema guarda a sua parte numa seção própria:
##     Salvamento.gravar("recordes", dados)
##     var dados := Salvamento.ler("recordes")
## O arquivo tem um número de versão. Quando o formato mudar, aumente VERSAO e
## converta os dados antigos em _migrar(), em vez de descartá-los.

const CAMINHO := "user://save.json"
const VERSAO := 5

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
	var versao := int(arquivo.get("versao", 1))
	if versao < 2:
		# Versão 2: os recordes passaram de "evento|rota|preparação" para
		# "evento|rota|carro" (saíram as preparações Asfalto e Terra). Os antigos
		# não dizem com que carro foram feitos, então não há como convertê-los.
		var secoes: Variant = arquivo.get("secoes", {})
		if secoes is Dictionary:
			(secoes as Dictionary).erase("recordes")
	# Versão 3: a garagem ganhou "desempenho" em cada carro (peças e ajustes) e
	# o "estoque" de peças. Os saves anteriores não têm essas chaves e carregam
	# com os carros de fábrica e o estoque vazio, sem conversão. A física da
	# velocidade final também mudou (o ar segura o carro na velocidade da
	# ficha), mas os recordes ficam: a diferença é de décimos de segundo.
	# Versão 4: seções "carretas" (onde ficou cada carreta e as rampas) e
	# "opcoes" (engate realista ou assistido), e "frota" (os veículos do
	# jogador estacionados no mundo e os carros travados na cegonha). Os saves
	# anteriores não têm essas seções e carregam com a cegonha vazia no pátio,
	# o engate realista e nenhum veículo fora da garagem.
	# Versão 5: "implementos" na seção "frota" (a carga da caçamba de cada
	# caminhão) e a seção "obras" (os montes despejados). Sem conversão: os
	# saves anteriores carregam com as caçambas vazias e nenhum monte.
	# Na seção "obras", "cacambas" (as de entulho no chão) entrou sem mudar a
	# versão: sem a chave, o jogo põe as iniciais no pátio.
	# Na seção "carretas", "peso_carga" e "material" (a carga) e
	# "segunda" (a que ela puxa, num bitrem) também: sem as chaves, vazia e sem
	# outra atrás. E "portas" (as do baú): sem a chave, fechadas. A carreta que falta na
	# lista começa no lugar inicial dela. "conteiner" e "conteiner_virado" (o
	# que o porta-contêiner leva): sem as chaves, nenhum. A seção "conteineres"
	# (a pilha do terminal) também entrou sem mudar a versão: sem ela, o jogo
	# põe os iniciais.
	return arquivo
