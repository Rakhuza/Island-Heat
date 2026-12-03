class_name Personalizacao
extends Resource
## Como o jogador personalizou um carro: a pintura e as peças de estilo
## (aerofólio, aros, faróis, lanternas). Itens novos entram aqui como campos,
## com o padrão "de fábrica" e a conversão em para_dicionario()/de_dicionario().
##
## Contrato: o CarroVisual lê cor_pintura (transparente = cor de fábrica do
## ModeloCarro) e pecas (categoria -> id da PecaVisual; sem a categoria = de
## fábrica). Quem guarda no save é a GaragemJogador.

## Cor da carroceria. Alfa 0 = cor de fábrica do modelo.
@export var cor_pintura := Color(0, 0, 0, 0)
## Peças instaladas: {"aros": "rali_branco", "aerofolio": "kaizen_hayate_asa_gt"}.
@export var pecas: Dictionary = {}


## Id da peça instalada na categoria, ou "" (de fábrica).
func peca(categoria: String) -> String:
	return str(pecas.get(categoria, ""))


func tem_pintura() -> bool:
	return cor_pintura.a > 0.0


func para_dicionario() -> Dictionary:
	var d := {}
	if tem_pintura():
		d["cor_pintura"] = cor_pintura.to_html(false)
	if not pecas.is_empty():
		d["pecas"] = pecas.duplicate()
	return d


static func de_dicionario(d: Dictionary) -> Personalizacao:
	var p := Personalizacao.new()
	var cor: Variant = d.get("cor_pintura", "")
	if cor is String and Color.html_is_valid(cor):
		p.cor_pintura = Color.html(cor)
	var pecas_salvas: Variant = d.get("pecas", {})
	if pecas_salvas is Dictionary:
		for categoria: Variant in pecas_salvas:
			var id_peca := str(pecas_salvas[categoria])
			if id_peca != "":
				p.pecas[str(categoria)] = id_peca
	return p
