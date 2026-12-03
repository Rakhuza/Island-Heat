class_name Encontro
extends Resource
## Um encontro de rua: lugar, horário, quem aparece e o desafio que se pode
## receber. Os carros ficam estacionados enquanto o encontro está aberto.

@export var id: String = ""
@export var nome: String = ""
## Marcador do trecho onde fica o encontro.
@export var marcador: String = ""
## Distância, em metros, em que o jogador está "no encontro".
@export var raio: float = 22.0

@export_group("Horário")
## Hora de abertura e de fechamento (pode virar a meia-noite: 19 a 2).
@export_range(0.0, 24.0, 0.25) var abre: float = 19.0
@export_range(0.0, 24.0, 0.25) var fecha: float = 2.0
@export var mensagem_fechado: String = ""

@export_group("Quem aparece")
## Piloto que lança o desafio. Depois de aceito, ele passa a correr contra o
## jogador e não fica mais no encontro.
@export var desafiante: Piloto
## Carros parados só para dar vida ao encontro.
@export var figurantes: Array[ModeloCarro] = []

@export_group("Falas")
@export_multiline var fala_chegada: String = ""
@export_multiline var fala_desafio: String = ""
## Fala quando o desafio já foi aceito antes.
@export_multiline var fala_vazio: String = ""
