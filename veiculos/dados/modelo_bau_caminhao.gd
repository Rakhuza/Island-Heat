class_name ModeloBauCaminhao
extends ModeloImplemento
## Baú de um caminhão sem carreta (docs/caminhoes.md, quinta leva): o mesmo
## jeito do baú da carreta (ModeloCarreta, grupo Baú), mas no caminhão. A carga
## são fileiras de paletes, carregadas da frente para trás na doca do pátio de
## cargas, com as portas de trás abertas.
##
## Coordenadas no corpo do caminhão (frente = -Z). O .glb do caminhão tem os
## nós "porta_e" e "porta_d" (com a origem na dobradiça) e "paletes_1",
## "paletes_2"… (uma fileira cada, da frente para trás), que a CargaPaletes
## move; e, num refrigerado, a "ventoinha" da máquina de frio, que o
## CarroVisual gira.

## Fileiras de paletes que cabem e a distância entre elas, em metros. Cheias,
## o meio delas fica em carga_base.
@export var fileiras: int = 2
@export var passo_fileira: float = 1.3
## Centro do fundo da carga cheia, no corpo, e a altura dela.
@export var carga_base: Vector3 = Vector3(0, 0.46, 0.8)
@export var carga_altura: float = 1.3
## Onde o baú termina atrás (+Z): é o que encosta na doca.
@export var traseira: float = 2.3
## Altura do assoalho do baú, no corpo: a chapa niveladora da doca desce até ele.
@export var piso: float = 0.45
## Quanto cada porta de trás gira para abrir, em graus.
@export var abertura_portas: float = 267.0
## Caixa de colisão do baú.
@export var tamanho_caixa: Vector3 = Vector3(2.0, 2.0, 3.0)
@export var posicao_caixa: Vector3 = Vector3(0, 1.31, 0.8)


## Meio da fileira de paletes `i` (a partir de 0), em Z.
func lugar_da_fileira(i: int) -> float:
	return carga_base.z + passo_fileira * (i - (fileiras - 1) * 0.5)


## Os meios de todas as fileiras, da frente para trás.
func lugares() -> Array[float]:
	var lista: Array[float] = []
	for i in fileiras:
		lista.append(lugar_da_fileira(i))
	return lista


## Centro de uma carga deste peso (kg), no corpo: os paletes têm sempre a mesma
## altura e, pela metade, ficam na frente.
func centro_da_carga(kg: float) -> Vector3:
	var cheia := clampf(kg / carga_maxima, 0.0, 1.0) if carga_maxima > 0.0 else 0.0
	return carga_base + Vector3(0.0, carga_altura * 0.5, -passo_fileira * fileiras * (1.0 - cheia) * 0.5)


func criar() -> Implemento:
	return BauCaminhao.new(self)
