class_name ModeloCarro
extends Resource
## Um modelo de carro: identidade, massa, colisão e aparência.
## Todos os modelos usam, por enquanto, as mesmas posições de roda e o mesmo
## raio (Carro.POSICOES e Carro.RAIO_RODA).

@export var nome: String = ""
@export var marca: String = ""
@export_multiline var descricao: String = ""
## Massa em kg.
@export var massa: float = 1150.0
## Preparação com que o carro sai de fábrica.
@export var preparacao_padrao: Preparacao

@export_group("Aparência")
## Cena do modelo 3D (.glb). Vazio = carro desenhado com caixas.
## O modelo deve ter os nós roda_de, roda_dd, roda_te e roda_td e, se quiser
## luz de freio, um nó "lanternas". A cor é aplicada ao material "pintura".
@export var cena_modelo: PackedScene
## Altura do chão do modelo em relação ao corpo, com a suspensão em repouso.
@export var altura_modelo: float = -0.60
@export var cor := Color(0.85, 0.32, 0.1)

@export_group("Colisão")
@export var tamanho_carroceria := Vector3(1.7, 0.55, 4.0)
@export var posicao_carroceria := Vector3(0, 0.05, 0)
@export var tamanho_cabine := Vector3(1.4, 0.45, 1.9)
@export var posicao_cabine := Vector3(0, 0.5, 0.25)
