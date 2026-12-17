class_name ModeloPoliguindaste
extends ModeloImplemento
## Poliguindaste: dois braços que giram para trás, pegam a caçamba de entulho
## (CacambaEntulho) do chão e a põem no assoalho, e o contrário.
##
## Coordenadas no corpo do caminhão (frente = -Z). O .glb do caminhão tem os
## nós "braco" (origem no eixo, apontando para cima), "cilindro" e "haste"
## (origem no pé do cilindro; a haste tem um metro), "corrente_f" e
## "corrente_t" (penduradas da ponta do braço) e "patolas" (as sapatas
## erguidas), que o CarroVisual move. Ângulos em graus: 0 = braço em pé,
## positivo = para trás.

## Eixo dos braços e o comprimento deles, até a ponta.
@export var eixo: Vector3 = Vector3(0, 0.40, 2.87)
@export var comprimento: float = 2.60
## Braços com a caçamba no assoalho e com ela no chão.
@export var angulo_assoalho: float = -38.67
@export var angulo_chao: float = 70.22
## Do eixo da ponta ao fundo da caçamba, pendurada nas correntes.
@export var altura_pendurada: float = 2.05
## Onde o cilindro prende no braço (distância do eixo).
@export var olhal: float = 0.90
## Ângulo das correntes presas nos pinos da caçamba, em graus.
@export var angulo_corrente: float = 36.78
## Quanto as sapatas descem até o chão.
@export var curso_patolas: float = 0.32
## O peso pendurado atrás do eixo de trás é das sapatas: para a massa, a
## caçamba nunca passa deste Z.
@export var apoio_patolas: float = 1.70
## Segundos de cada giro dos braços e da descida das sapatas.
@export var duracao: float = 4.2
@export var duracao_patolas: float = 1.0


## Ponta dos braços neste ângulo, no corpo.
func ponta(angulo: float) -> Vector3:
	var a := deg_to_rad(angulo)
	return eixo + Vector3(0, cos(a), sin(a)) * comprimento


## Centro do fundo da caçamba pendurada com os braços neste ângulo, no corpo.
func fundo_cacamba(angulo: float) -> Vector3:
	return ponta(angulo) - Vector3(0, altura_pendurada, 0)


func criar() -> Implemento:
	return Poliguindaste.new(self)
