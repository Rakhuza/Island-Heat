class_name Preparacao
extends Resource
## Uma preparação (setup) do carro. Trocar de preparação é trocar este recurso.
## Os valores são pensados para direção arcade, não para simulação.

@export var nome: String = "Preparação"
@export_multiline var descricao: String = ""

@export_group("Motor e câmbio")
## Força de tração máxima nas rodas motrizes, em newtons.
@export var forca_motor: float = 9000.0
## Velocidade máxima em km/h.
@export var velocidade_maxima: float = 190.0
## Velocidade máxima de cada marcha, em km/h. Marchas curtas = números menores.
@export var marchas: PackedFloat32Array = PackedFloat32Array([45, 80, 115, 150, 190])

@export_group("Suspensão")
## Distância de repouso da suspensão, em metros (altura do carro).
@export var curso_suspensao: float = 0.35
## Rigidez da mola (N/m por roda).
@export var rigidez_mola: float = 38000.0
## Amortecimento (N·s/m por roda).
@export var amortecimento: float = 3200.0

@export_group("Pneus")
## Aderência base do pneu (coeficiente de atrito).
@export var aderencia: float = 1.35
## Multiplicador de aderência por tipo de piso.
@export var aderencia_por_piso: Dictionary = {
	"asfalto": 1.0,
	"terra": 0.55,
	"paralelepipedo": 0.7,
	"grama": 0.45,
}
## Quanto da aderência traseira sobra com o freio de mão puxado.
@export var aderencia_freio_de_mao: float = 0.35
## Divisão da tração: 0 = só traseira, 1 = só dianteira, 0.5 = integral.
@export_range(0.0, 1.0) var tracao_dianteira: float = 0.0

@export_group("Direção")
## Ângulo máximo de esterço, em graus, parado.
@export var direcao_maxima: float = 32.0
## Ângulo de esterço que sobra em velocidade alta, em graus.
@export var direcao_em_alta: float = 9.0


func aderencia_no(piso: String) -> float:
	return aderencia * float(aderencia_por_piso.get(piso, 0.8))


## Todas as preparações de uma pasta, em ordem alfabética de arquivo.
## Para criar uma preparação nova, basta salvar um .tres nesta pasta.
static func carregar_todas(pasta := "res://veiculos/dados/preparacoes") -> Array[Preparacao]:
	var lista: Array[Preparacao] = []
	var arquivos := Array(ResourceLoader.list_directory(pasta))
	arquivos.sort()
	for arquivo: String in arquivos:
		if not arquivo.ends_with(".tres") and not arquivo.ends_with(".res"):
			continue
		var p := load(pasta.path_join(arquivo)) as Preparacao
		if p != null:
			lista.append(p)
	return lista
