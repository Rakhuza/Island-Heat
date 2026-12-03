class_name RotaCorrida
extends Resource
## Uma rota possível dentro de um evento. A rota é detectada quando o carro
## passa pelo checkpoint no marcador indicado.

## Identificador curto, usado nos recordes ("asfalto", "terra").
@export var id: String = ""
## Nome mostrado ao jogador.
@export var nome: String = ""
## Marcador do trecho onde fica o checkpoint desta rota.
@export var marcador: String = ""
@export var tamanho_checkpoint := Vector3(16, 10, 16)
