class_name Piloto
extends Resource
## Um corredor da ilha: quem é, com que carro corre e como dirige.
## Por enquanto só rivais controlados pela IA; recrutamento entra na fase 3.

## Identificador único, usado no progresso salvo.
@export var id: String = ""
@export var nome: String = ""
@export_multiline var descricao: String = ""
@export var modelo: ModeloCarro
## Preparação usada nas provas. Vazio = a preparação padrão do modelo.
@export var preparacao: Preparacao
## Cor do carro. Transparente = a cor do modelo.
@export var cor := Color(0, 0, 0, 0)

@export_group("Estilo")
## Id da rota que o piloto prefere quando a prova tem mais de uma ("asfalto", "terra").
@export var rota_preferida: String = ""
## 1,0 = piloto automático dos testes. Menor = mais lento.
@export_range(0.4, 1.1, 0.01) var ritmo: float = 0.8


func preparacao_efetiva() -> Preparacao:
	return preparacao if preparacao != null else modelo.preparacao_padrao


## Cópia do modelo com a cor do piloto, para não alterar o recurso original.
func modelo_efetivo() -> ModeloCarro:
	if cor.a <= 0.0:
		return modelo
	var m := modelo.duplicate() as ModeloCarro
	m.cor = cor
	return m
