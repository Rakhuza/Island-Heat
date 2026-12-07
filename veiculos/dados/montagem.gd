class_name Montagem
extends Resource
## O que o dono fez no desempenho de um carro: peças de desempenho instaladas
## e ajustes. Vazia = o carro como sai de fábrica. Serve ao jogador (por carro,
## na garagem) e aos rivais (Piloto.montagem). A aparência fica na
## Personalizacao.
##
## Contrato: preparacao_para(modelo) devolve o acerto do carro (antes da ficha);
## o Carro aplica a ficha com Preparacao.ajustada_para(). A ordem é fábrica →
## pneus → outras peças → ajustes (Ajustes.ORDEM, cada um limitado pela peça que
## o destrava) → instabilidade, se as peças passam do potencial do carro. O
## plano está em docs/tunagem.md. Peça que não existe, marca que não a fabrica
## ou peça que não serve no modelo (a ignição num carro de injeção) é ignorada:
## a montagem pode passar de um carro para outro sem quebrar.

## Aderência perdida por ponto de potencial usado acima do que o carro aguenta
## (ModeloCarro.potencial), até PERDA_MAXIMA.
const PERDA_POR_PONTO := 0.02
const PERDA_MAXIMA := 0.3

## Peças instaladas: categoria -> {"peca": id da PecaDesempenho, "marca": id da
## MarcaPeca}. Sem a categoria = peça de fábrica.
@export var pecas: Dictionary = {}
## Ajustes: nome (um de Ajustes.ORDEM) -> valor de -1 a 1. Sem o ajuste =
## posição de fábrica (0).
@export var ajustes: Dictionary = {}


func esta_vazia() -> bool:
	return pecas.is_empty() and ajustes.is_empty()


## Cópia independente (os dicionários também são copiados).
func copia() -> Montagem:
	var m := Montagem.new()
	m.pecas = pecas.duplicate(true)
	m.ajustes = ajustes.duplicate(true)
	return m


## Para o save: {"pecas": {...}, "ajustes": {...}} (sem as chaves vazias).
func para_dicionario() -> Dictionary:
	var d := {}
	if not pecas.is_empty():
		d["pecas"] = pecas.duplicate(true)
	if not ajustes.is_empty():
		d["ajustes"] = ajustes.duplicate(true)
	return d


## Do save. Itens malformados são descartados.
static func de_dicionario(d: Dictionary) -> Montagem:
	var m := Montagem.new()
	var salvas: Variant = d.get("pecas", {})
	if salvas is Dictionary:
		for cat: Variant in salvas:
			var item: Variant = salvas[cat]
			if item is Dictionary and str(item.get("peca", "")) != "" and str(item.get("marca", "")) != "":
				m.pecas[str(cat)] = {"peca": str(item["peca"]), "marca": str(item["marca"])}
	var ajustes_salvos: Variant = d.get("ajustes", {})
	if ajustes_salvos is Dictionary:
		m.ajustes = (ajustes_salvos as Dictionary).duplicate(true)
	return m


## Instala a peça da marca na categoria dela (troca a que estava).
func instalar(peca: PecaDesempenho, marca: MarcaPeca) -> void:
	pecas[peca.categoria] = {"peca": peca.id(), "marca": marca.id()}


## Volta a categoria à peça de fábrica.
func remover(categoria: String) -> void:
	pecas.erase(categoria)


## A peça instalada na categoria, ou null (de fábrica ou desconhecida).
func peca(categoria: String) -> PecaDesempenho:
	var item: Variant = pecas.get(categoria, {})
	if not item is Dictionary:
		return null
	return PecaDesempenho.todas().get(str((item as Dictionary).get("peca", "")), null)


## A marca da peça instalada na categoria, ou null.
func marca(categoria: String) -> MarcaPeca:
	var item: Variant = pecas.get(categoria, {})
	if not item is Dictionary:
		return null
	return MarcaPeca.todas().get(str((item as Dictionary).get("marca", "")), null)


## Nível da eletrônica que vale no modelo (ignição ou módulo; 0 = de fábrica).
func nivel_eletronica(modelo: ModeloCarro) -> int:
	var nivel := 0
	for cat: String in PecaDesempenho.CATEGORIAS_ELETRONICA:
		var p := peca_valida(cat, modelo)
		if p != null:
			nivel = maxi(nivel, p.nivel)
	return nivel


## Pontos de potencial que as peças válidas no modelo consomem.
func potencial_usado(modelo: ModeloCarro) -> int:
	var total := 0
	for cat: String in pecas:
		var p := peca_valida(cat, modelo)
		if p != null:
			total += p.potencial
	return total


## personalizacao: a aparência do carro, que conta pelo aerofólio (pressão e
## arrasto) e pelos aros (peso): a peça que se vê é a que funciona. Pode ser null.
func preparacao_para(modelo: ModeloCarro, personalizacao: Personalizacao = null) -> Preparacao:
	var p := Preparacao.de_fabrica(modelo)
	if personalizacao != null and personalizacao.peca("aerofolio") != "":
		var asa := PecaVisual.buscar(PecaVisual.todas(), "aerofolio", personalizacao.peca("aerofolio"))
		if asa != null and asa.serve_em(modelo):
			asa.aplicar_aero(p)
	if personalizacao != null and personalizacao.peca("aros") != "":
		var aro := PecaVisual.buscar(PecaVisual.todas(), "aros", personalizacao.peca("aros"))
		if aro != null and aro.serve_em(modelo):
			p.massa_rotativa_rodas *= aro.peso_roda
	if pecas.is_empty() and ajustes.is_empty():
		return p
	var eletronica := nivel_eletronica(modelo)
	# Pneus primeiro: eles trocam a aderência inteira, as outras peças multiplicam.
	var ordem: Array = pecas.keys()
	ordem.sort_custom(func(a: String, b: String) -> bool: return a == "pneus" and b != "pneus")
	for cat: String in ordem:
		var peca_cat := peca_valida(cat, modelo)
		if peca_cat == null:
			continue
		var fator := marca(cat).rendimento
		if cat in PecaDesempenho.CATEGORIAS_DESTRAVADAS and peca_cat.nivel >= 2 and peca_cat.nivel > eletronica:
			fator *= PecaDesempenho.FRACAO_SEM_ELETRONICA
		peca_cat.aplicar(p, fator)
	for ajuste: String in Ajustes.ORDEM:
		if ajustes.has(ajuste):
			Ajustes.aplicar(p, ajuste, Ajustes.valor(ajuste, self, modelo))
	p.aderencia *= 1.0 - perda_por_instabilidade(modelo)
	return p


## Pontos de potencial usados acima do que o carro aguenta (0 = dentro).
func excesso_de_potencial(modelo: ModeloCarro) -> int:
	if modelo == null:
		return 0
	return maxi(potencial_usado(modelo) - modelo.potencial, 0)


## Fração da aderência que o carro perde por estar acima do potencial.
func perda_por_instabilidade(modelo: ModeloCarro) -> float:
	return minf(excesso_de_potencial(modelo) * PERDA_POR_PONTO, PERDA_MAXIMA)


## A peça da categoria, se ela existe, é da categoria, serve no modelo e a
## marca a fabrica; senão null.
func peca_valida(categoria: String, modelo: ModeloCarro) -> PecaDesempenho:
	var p := peca(categoria)
	var m := marca(categoria)
	if p == null or m == null or p.categoria != categoria or not m.fabrica(categoria) or not p.serve_em(modelo):
		return null
	return p
