class_name ModeloCarreta
extends Resource
## Um modelo de carreta (semirreboque): massa, freio, arrasto, rodas, pés de
## apoio, colisão e aparência. O plano está em docs/caminhoes.md.
##
## Coordenadas no corpo da carreta, com a origem no pino-rei (onde ela encaixa
## na quinta roda do cavalo) e a frente em -Z, como nos carros: as rodas e a
## traseira ficam em +Z.
##
## A colisão vem de cena_colisao: uma cena com CollisionShape3D soltos (partes
## fixas) e, opcionalmente, os pivôs "rampa_traseira" e "secao_superior"
## (Node3D com CollisionShape3D dentro), que giram em X entre as posições de
## RAMPAS (recolhidas, andar de cima, andar de baixo). O .glb tem os mesmos
## pivôs, com a origem na dobradiça, e as rodas roda_<eixo><e|d> (roda_1e,
## roda_1d…), na ordem de eixos.

## Posições das rampas. RECOLHIDAS: para andar na estrada. CIMA: rampa
## traseira no chão e a seção de trás do andar de cima abaixada até o de
## baixo, para subir ao andar de cima. BAIXO: rampa traseira no chão e o andar
## de cima no lugar, para entrar no andar de baixo.
enum Rampas { RECOLHIDAS, CIMA, BAIXO }
## Andares da carga.
enum Andar { BAIXO, CIMA }

const NOMES_RAMPAS := {
	Rampas.RECOLHIDAS: "recolhidas",
	Rampas.CIMA: "abertas para o andar de cima",
	Rampas.BAIXO: "abertas para o andar de baixo",
}

@export var nome: String = ""
@export var fabricante: String = ""
@export_multiline var descricao: String = ""
## Massa vazia, em kg.
@export var massa: float = 8000.0
## Força total de freio, em N. Não cresce com a carga: carregada, a carreta
## freia mais longe.
@export var freio: float = 40000.0
## Arrasto do ar: força = arrasto × v², em N (v em m/s).
@export var arrasto: float = 3.0
## Centro de massa no corpo, em metros.
@export var centro_massa: Vector3 = Vector3(0, -0.1, 6.5)
## Onde a carreta termina atrás (+Z), em metros: afasta a câmera do cavalo.
@export var traseira: float = 13.5

@export_group("Rodas")
## Posição de cada eixo em Z (para trás do pino-rei), em metros.
@export var eixos: PackedFloat32Array = PackedFloat32Array([8.8, 10.1, 11.4])
@export var meia_bitola: float = 0.95
## Altura acima do chão (m) onde a força lateral dos pneus age (ver ModeloCarro).
@export var altura_forca_lateral: float = 0.4
@export var raio_roda: float = 0.45
## Altura do ponto de fixação das rodas, no corpo.
@export var altura_rodas: float = -0.65
@export var curso: float = 0.25
@export var rigidez_mola: float = 200000.0
@export var amortecimento: float = 15000.0

@export_group("Pés de apoio")
## Distância do pino-rei aos pés (para trás), meia distância entre eles e a
## altura onde ficam presos, em metros. Desengatada, a frente da carreta fica
## sobre eles, na altura da quinta roda.
@export var pes_z: float = 1.6
@export var pes_x: float = 1.0
@export var pes_altura: float = -0.45
@export var pes_curso: float = 0.8

@export_group("Rampas")
## Ângulo em X (graus) de cada pivô em cada posição de Rampas: [recolhidas,
## cima, baixo].
@export var angulos_rampa_traseira: PackedFloat32Array = PackedFloat32Array([-90.0, 20.5, 20.5])
@export var angulos_secao_superior: PackedFloat32Array = PackedFloat32Array([0.0, 18.1, 0.0])

## Quanto aparece no mundo (estacionada): Frequencia.Nivel.
@export var frequencia: Frequencia.Nivel = Frequencia.Nivel.COMUM

@export_group("Carga")
## Piso de cada andar, no corpo: (altura do piso, onde começa em Z, onde
## termina em Z). Os carros travados ficam um atrás do outro; quantos cabem
## depende do comprimento deles.
@export var andar_baixo: Vector3 = Vector3(-0.25, 1.4, 13.2)
@export var andar_cima: Vector3 = Vector3(1.35, 0.5, 13.2)
## Dobradiça da seção basculante do andar de cima, em Z: um carro travado
## depois dela sobe e desce com a seção.
@export var inicio_secao: float = 8.2

@export_group("Aparência")
@export var cena_modelo: PackedScene
@export var cena_colisao: PackedScene
@export var cor := Color(0.85, 0.85, 0.83)


## Identificador estável (o nome do arquivo .tres), usado no save.
func id() -> String:
	return resource_path.get_file().get_basename()


## Posições das rodas no corpo, eixo a eixo, esquerda e direita.
func posicoes_rodas() -> Array[Vector3]:
	var lista: Array[Vector3] = []
	for z in eixos:
		lista.append(Vector3(-meia_bitola, altura_rodas, z))
		lista.append(Vector3(meia_bitola, altura_rodas, z))
	return lista


func nome_rampas(estado: Rampas) -> String:
	return NOMES_RAMPAS.get(estado, "")


func piso_do_andar(andar: Andar) -> Vector3:
	return andar_cima if andar == Andar.CIMA else andar_baixo
