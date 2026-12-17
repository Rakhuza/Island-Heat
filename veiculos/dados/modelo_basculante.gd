class_name ModeloBasculante
extends ModeloImplemento
## Caçamba basculante: gira na dobradiça de trás e a tampa abre sozinha.
##
## Coordenadas no corpo do caminhão (frente = -Z), com a caçamba deitada. O
## .glb do caminhão tem os nós "cacamba" (origem na dobradiça) e, dentro dela,
## "tampa" (origem no eixo de cima da tampa), "carga" (o monte de material,
## origem no fundo) e "pistao_topo"; e, no chassi, "pistao" (origem no pé do
## pistão, com um metro de altura), que o CarroVisual estica até "pistao_topo".

## Dobradiça da caçamba no chassi.
@export var dobradica: Vector3 = Vector3(0, 0.26, 2.9)
## Ângulo da caçamba toda erguida, em graus.
@export_range(10.0, 60.0, 1.0) var angulo_maximo: float = 48.0
## Segundos para subir (ou descer) inteira.
@export var duracao: float = 7.0
## Massa da caçamba vazia (já contada na massa do caminhão) e o centro dela:
## erguida, o centro de massa do caminhão vai junto.
@export var massa_cacamba: float = 1800.0
@export var centro_cacamba: Vector3 = Vector3(0, 0.8, 0.8)
## Centro da carga com a caçamba cheia.
@export var centro_carga: Vector3 = Vector3(0, 0.9, 0.8)
## Caixa de colisão da caçamba, que gira com ela.
@export var tamanho_caixa: Vector3 = Vector3(2.36, 1.1, 4.7)
@export var posicao_caixa: Vector3 = Vector3(0, 0.85, 0.8)


func criar() -> Implemento:
	return Basculante.new(self)
