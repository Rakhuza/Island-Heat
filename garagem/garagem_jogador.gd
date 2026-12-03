class_name GaragemJogador
extends RefCounted
## Os carros do jogador: qual está em uso e como cada um foi personalizado.
## Persiste na seção "garagem" do Salvamento:
##     {"carro": "vetra_sabia", "carros": {"vetra_sabia": {"cor_pintura": "d9521a"}}}
##
## Contrato: oferece modelos, indice, modelo_atual(), personalizacao_atual(),
## escolher(indice), pintar(cor) e carregar(). Quem aplica no carro é quem
## chama (main.gd). Por enquanto todos os modelos estão liberados; compra e
## desbloqueio entram com o dinheiro (fase 2).

const SECAO := "garagem"

var modelos: Array[ModeloCarro] = []
var indice := 0
var _personalizacoes: Dictionary = {} # id do modelo -> Personalizacao


## Sem lista, usa todos os modelos de veiculos/dados/modelos/.
func _init(lista: Array[ModeloCarro] = []) -> void:
	modelos = lista if not lista.is_empty() else ModeloCarro.carregar_todos()


func carregar() -> void:
	var dados := Salvamento.ler(SECAO)
	var carros: Variant = dados.get("carros", {})
	if carros is Dictionary:
		for id: String in carros:
			var d: Variant = carros[id]
			if d is Dictionary:
				_personalizacoes[id] = Personalizacao.de_dicionario(d)
	indice = 0
	var escolhido := str(dados.get("carro", ""))
	for i in modelos.size():
		if modelos[i].id() == escolhido:
			indice = i


func modelo_atual() -> ModeloCarro:
	return modelos[indice]


## Personalização do carro em uso (criada vazia, de fábrica, se não houver).
func personalizacao_atual() -> Personalizacao:
	var id := modelo_atual().id()
	if not _personalizacoes.has(id):
		_personalizacoes[id] = Personalizacao.new()
	return _personalizacoes[id]


func escolher(novo_indice: int) -> void:
	indice = posmod(novo_indice, modelos.size())
	_gravar()


## Cor transparente volta à cor de fábrica.
func pintar(cor: Color) -> void:
	var p := personalizacao_atual().duplicate() as Personalizacao
	p.cor_pintura = cor
	_personalizacoes[modelo_atual().id()] = p
	_gravar()


func _gravar() -> void:
	var carros := {}
	for id: String in _personalizacoes:
		var d: Dictionary = (_personalizacoes[id] as Personalizacao).para_dicionario()
		if not d.is_empty():
			carros[id] = d
	Salvamento.gravar(SECAO, {"carro": modelo_atual().id(), "carros": carros})
