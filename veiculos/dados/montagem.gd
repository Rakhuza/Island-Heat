class_name Montagem
extends Resource
## O que o dono fez no desempenho de um carro: peças de desempenho instaladas
## e ajustes. Vazia = o carro como sai de fábrica. Serve ao jogador (por carro,
## na garagem) e aos rivais (Piloto.montagem). A aparência fica na
## Personalizacao.
##
## Contrato: preparacao_para(modelo) devolve o acerto do carro (antes da ficha);
## o Carro aplica a ficha com Preparacao.ajustada_para(). Hoje só há o acerto
## de fábrica; as peças (etapa 2) e os ajustes (etapa 4) entram aqui, na ordem
## fábrica → peças → ajustes (docs/tunagem.md).

## Peças instaladas: categoria -> id da peça. Vazio = peças de fábrica.
@export var pecas: Dictionary = {}
## Ajustes: nome do ajuste -> valor. Sem o ajuste = posição de fábrica.
@export var ajustes: Dictionary = {}


func esta_vazia() -> bool:
	return pecas.is_empty() and ajustes.is_empty()


func preparacao_para(modelo: ModeloCarro) -> Preparacao:
	return Preparacao.de_fabrica(modelo)
