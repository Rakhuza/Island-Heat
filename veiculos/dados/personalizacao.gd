class_name Personalizacao
extends Resource
## Como o jogador personalizou um carro. Por enquanto só a pintura; rodas,
## vidros, altura e adesivos entram aqui como novos campos (com o padrão
## "de fábrica" e a conversão em para_dicionario()/de_dicionario()).
##
## Contrato: o CarroVisual lê cor_pintura (transparente = cor de fábrica do
## ModeloCarro). Quem guarda no save é a GaragemJogador.

## Cor da carroceria. Alfa 0 = cor de fábrica do modelo.
@export var cor_pintura := Color(0, 0, 0, 0)


func tem_pintura() -> bool:
	return cor_pintura.a > 0.0


func para_dicionario() -> Dictionary:
	var d := {}
	if tem_pintura():
		d["cor_pintura"] = cor_pintura.to_html(false)
	return d


static func de_dicionario(d: Dictionary) -> Personalizacao:
	var p := Personalizacao.new()
	var cor: Variant = d.get("cor_pintura", "")
	if cor is String and Color.html_is_valid(cor):
		p.cor_pintura = Color.html(cor)
	return p
