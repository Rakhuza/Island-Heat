class_name ModeloCarro
extends Resource
## Um modelo de carro (Vetra Sabiá, Montana Tufão…): nome, aparência e o
## tamanho da carroceria para a colisão. Adicionar um carro é gerar o modelo 3D
## (ferramentas/blender/) e criar um .tres em veiculos/dados/modelos/.
##
## Por enquanto todos os modelos usam a mesma física (entre-eixos, rodas e
## massa de Carro); peso e tração por modelo entram junto com as peças.
##
## Contrato do modelo 3D (.glb): chão em y = 0, frente em -Z, nós das rodas
## roda_de, roda_dd, roda_te e roda_td com a origem no centro da roda, nó
## "lanternas" para a luz de freio e material "pintura" para a cor.

@export var nome: String = ""
@export var marca: String = ""
@export_multiline var descricao: String = ""
## Modelo 3D. Sem ele, o carro é desenhado com caixas (graybox).
@export var cena: PackedScene
@export var cor_pintura: Color = Color(0.85, 0.32, 0.1)

@export_group("Encaixe na física")
## Altura do chão do modelo em relação ao corpo, com a suspensão em repouso
## na preparação de asfalto. Com preparações mais altas o carro sobe sozinho.
@export var altura_chao: float = -0.60
## Caixa de colisão da carroceria (tamanho e centro, no espaço do carro).
@export var colisao_carroceria := Vector3(1.75, 0.55, 4.15)
@export var centro_carroceria := Vector3(0, 0.05, 0)
## Caixa de colisão da cabine.
@export var colisao_cabine := Vector3(1.5, 0.45, 2.5)
@export var centro_cabine := Vector3(0, 0.52, 0.55)
