class_name GaragemJogador
extends RefCounted
## Os carros do jogador: qual está em uso, como cada um foi personalizado
## (aparência) e montado (peças de desempenho), e o estoque de peças de
## desempenho guardadas fora dos carros. Persiste na seção "garagem" do
## Salvamento:
##     {"carro": "vetra_sabia",
##      "carros": {"vetra_sabia": {"cor_pintura": "d9521a", "pecas": {"aros": "rali_branco"},
##          "desempenho": {"pecas": {"escape": {"peca": "escape_rua", "marca": "furia"}}}}},
##      "estoque": [{"peca": "pneu_misto", "marca": "caicara"}]}
## Saves sem "desempenho" ou "estoque" carregam com os carros de fábrica.
##
## Contrato: oferece modelos, pecas (PecaVisual por categoria), indice, estoque,
## modelo_atual(), personalizacao_atual(), montagem_atual(), indice_de(id),
## modelo_de(id), personalizacao_de(id), montagem_de(id),
## pecas_compativeis(categoria), opcoes_desempenho(categoria), no_estoque(),
## escolher(indice), pintar(cor), instalar(categoria, id),
## instalar_desempenho(categoria, id_peca, id_marca), ajustar(ajuste, valor) e
## carregar(). Quem aplica no carro é quem chama (main.gd). A peça de desempenho que sai do carro vai para
## o estoque, e a que entra sai do estoque se estiver lá. Por enquanto todos os
## modelos e peças estão liberados; compra e desbloqueio entram com o dinheiro.

const SECAO := "garagem"

var modelos: Array[ModeloCarro] = []
## Peças de estilo disponíveis, por categoria (PecaVisual.carregar_todas()).
var pecas: Dictionary = {}
var indice := 0
var _personalizacoes: Dictionary = {} # id do modelo -> Personalizacao
var _montagens: Dictionary = {} # id do modelo -> Montagem
## Peças de desempenho guardadas: [{"peca": id, "marca": id}].
var estoque: Array[Dictionary] = []


## Sem lista, usa todos os modelos de veiculos/dados/modelos/.
func _init(lista: Array[ModeloCarro] = []) -> void:
	modelos = lista if not lista.is_empty() else ModeloCarro.carregar_todos()
	pecas = PecaVisual.carregar_todas()


func carregar() -> void:
	var dados := Salvamento.ler(SECAO)
	var carros: Variant = dados.get("carros", {})
	if carros is Dictionary:
		for id: String in carros:
			var d: Variant = carros[id]
			if d is Dictionary:
				_personalizacoes[id] = Personalizacao.de_dicionario(d)
				var desempenho: Variant = (d as Dictionary).get("desempenho", {})
				if desempenho is Dictionary and not (desempenho as Dictionary).is_empty():
					_montagens[id] = Montagem.de_dicionario(desempenho)
	estoque.clear()
	var guardadas: Variant = dados.get("estoque", [])
	if guardadas is Array:
		for item: Variant in guardadas:
			if item is Dictionary and str(item.get("peca", "")) != "" and str(item.get("marca", "")) != "":
				estoque.append({"peca": str(item["peca"]), "marca": str(item["marca"])})
	indice = 0
	var escolhido := str(dados.get("carro", ""))
	for i in modelos.size():
		if modelos[i].id() == escolhido:
			indice = i


func modelo_atual() -> ModeloCarro:
	return modelos[indice]


## Personalização do carro em uso (criada vazia, de fábrica, se não houver).
func personalizacao_atual() -> Personalizacao:
	return personalizacao_de(modelo_atual().id())


## Montagem do carro em uso (vazia, de fábrica, se não houver).
func montagem_atual() -> Montagem:
	return montagem_de(modelo_atual().id())


## Personalização de um carro do jogador, pelo id do modelo.
func personalizacao_de(id: String) -> Personalizacao:
	if not _personalizacoes.has(id):
		_personalizacoes[id] = Personalizacao.new()
	return _personalizacoes[id]


## Montagem de um carro do jogador, pelo id do modelo.
func montagem_de(id: String) -> Montagem:
	if not _montagens.has(id):
		_montagens[id] = Montagem.new()
	return _montagens[id]


## Posição do modelo na lista (-1 se não houver).
func indice_de(id: String) -> int:
	for i in modelos.size():
		if modelos[i].id() == id:
			return i
	return -1


func modelo_de(id: String) -> ModeloCarro:
	var i := indice_de(id)
	return modelos[i] if i >= 0 else null


func escolher(novo_indice: int) -> void:
	indice = posmod(novo_indice, modelos.size())
	_gravar()


## Cor transparente volta à cor de fábrica.
func pintar(cor: Color) -> void:
	var p := personalizacao_atual().duplicate() as Personalizacao
	p.cor_pintura = cor
	_personalizacoes[modelo_atual().id()] = p
	_gravar()


## Peças da categoria que servem no carro em uso.
func pecas_compativeis(categoria: String) -> Array[PecaVisual]:
	var lista: Array[PecaVisual] = []
	for p: PecaVisual in pecas.get(categoria, []):
		if p.serve_em(modelo_atual()):
			lista.append(p)
	return lista


## Instala a peça no carro em uso. Id vazio volta à peça de fábrica.
func instalar(categoria: String, id_peca: String) -> void:
	var p := personalizacao_atual().duplicate() as Personalizacao
	p.pecas = p.pecas.duplicate()
	if id_peca == "":
		p.pecas.erase(categoria)
	else:
		p.pecas[categoria] = id_peca
	_personalizacoes[modelo_atual().id()] = p
	_gravar()


## Peças de desempenho que servem no carro em uso, de cada marca que as
## fabrica: [{"peca": PecaDesempenho, "marca": MarcaPeca}], por nível, faixa
## da marca e rendimento.
func opcoes_desempenho(categoria: String) -> Array[Dictionary]:
	var marcas: Array = MarcaPeca.todas().values().filter(func(m: MarcaPeca) -> bool: return m.fabrica(categoria))
	marcas.sort_custom(func(a: MarcaPeca, b: MarcaPeca) -> bool:
		if a.faixa != b.faixa:
			return a.faixa < b.faixa
		return a.rendimento < b.rendimento if a.rendimento != b.rendimento else a.nome < b.nome)
	var lista: Array[Dictionary] = []
	for p: PecaDesempenho in PecaDesempenho.da_categoria(categoria):
		if not p.serve_em(modelo_atual()):
			continue
		for m: MarcaPeca in marcas:
			lista.append({"peca": p, "marca": m})
	return lista


func no_estoque(id_peca: String, id_marca: String) -> bool:
	return _indice_estoque(id_peca, id_marca) >= 0


## Instala a peça de desempenho da marca no carro em uso. id_peca vazio volta
## à de fábrica. A peça que sai vai para o estoque; a que entra sai dele, se
## estiver lá.
func instalar_desempenho(categoria: String, id_peca: String, id_marca: String) -> void:
	var m := montagem_atual().copia()
	var atual: Variant = m.pecas.get(categoria, {})
	if atual is Dictionary and str(atual.get("peca", "")) == id_peca and str(atual.get("marca", "")) == id_marca:
		return
	if atual is Dictionary and not (atual as Dictionary).is_empty():
		estoque.append({"peca": str(atual.get("peca", "")), "marca": str(atual.get("marca", ""))})
	if id_peca == "":
		m.pecas.erase(categoria)
	else:
		var i := _indice_estoque(id_peca, id_marca)
		if i >= 0:
			estoque.remove_at(i)
		m.pecas[categoria] = {"peca": id_peca, "marca": id_marca}
	_montagens[modelo_atual().id()] = m
	_gravar()


## Muda um ajuste do carro em uso (de -1 a 1; 0 = posição de fábrica). O
## valor fica limitado pela peça que destrava o ajuste.
func ajustar(ajuste: String, valor: float) -> void:
	var m := montagem_atual().copia()
	var a := Ajustes.amplitude(ajuste, m, modelo_atual())
	var v := clampf(valor, -a, a)
	if is_zero_approx(v):
		m.ajustes.erase(ajuste)
	else:
		m.ajustes[ajuste] = v
	_montagens[modelo_atual().id()] = m
	_gravar()


func _indice_estoque(id_peca: String, id_marca: String) -> int:
	for i in estoque.size():
		if estoque[i]["peca"] == id_peca and estoque[i]["marca"] == id_marca:
			return i
	return -1


func _gravar() -> void:
	var carros := {}
	var ids := _personalizacoes.keys()
	for id: String in _montagens:
		if not ids.has(id):
			ids.append(id)
	for id: String in ids:
		var d: Dictionary = {}
		if _personalizacoes.has(id):
			d = (_personalizacoes[id] as Personalizacao).para_dicionario()
		if _montagens.has(id):
			var desempenho := (_montagens[id] as Montagem).para_dicionario()
			if not desempenho.is_empty():
				d["desempenho"] = desempenho
		if not d.is_empty():
			carros[id] = d
	var dados := {"carro": modelo_atual().id(), "carros": carros}
	if not estoque.is_empty():
		dados["estoque"] = estoque.duplicate(true)
	Salvamento.gravar(SECAO, dados)
