class_name Preparacao
extends Resource
## Uma preparação (setup) do carro. Trocar de preparação é trocar este recurso.
## Os valores são pensados para direção arcade, não para simulação.
##
## Os números de uma preparação valem para o carro de referência, o Vetra
## Sabiá (POTENCIA_REFERENCIA cv, VELOCIDADE_REFERENCIA km/h, tração
## traseira). Em outro carro, o Carro usa ajustada_para(modelo), que aplica a
## ficha do ModeloCarro: preparação final = preparação × ficha do modelo.

## Potência do carro de referência, em cv.
const POTENCIA_REFERENCIA := 80.0
## Velocidade máxima do carro de referência com a preparação de asfalto, em km/h.
const VELOCIDADE_REFERENCIA := 195.0
## Pisos em que vale a aderencia_terra do modelo.
const PISOS_FORA_DE_ESTRADA := ["terra", "grama"]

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
## Numa preparação, vale para o carro de referência (traseira); em outro carro,
## o que ela manda para a frente vira aproximação da integral.
@export_range(0.0, 1.0) var tracao_dianteira: float = 0.0

@export_group("Direção")
## Ângulo máximo de esterço, em graus, parado.
@export var direcao_maxima: float = 32.0
## Ângulo de esterço que sobra em velocidade alta, em graus.
@export var direcao_em_alta: float = 9.0

@export_group("Freios")
## Multiplicador da força de freio.
@export var freio: float = 1.0


func aderencia_no(piso: String) -> float:
	return aderencia * float(aderencia_por_piso.get(piso, 0.8))


## Esta preparação aplicada à ficha de um modelo. Devolve uma cópia; sem
## modelo, devolve a própria preparação. No carro de referência, a cópia tem
## exatamente os mesmos números.
func ajustada_para(modelo: ModeloCarro) -> Preparacao:
	if modelo == null:
		return self
	var p := duplicate() as Preparacao
	p.forca_motor = forca_motor * modelo.potencia / POTENCIA_REFERENCIA
	var escala := modelo.velocidade_maxima / VELOCIDADE_REFERENCIA
	p.velocidade_maxima = velocidade_maxima * escala
	var novas := PackedFloat32Array()
	for v in marchas:
		novas.append(v * escala)
	p.marchas = novas
	p.aderencia = aderencia * modelo.aderencia
	var por_piso := aderencia_por_piso.duplicate()
	for piso: String in PISOS_FORA_DE_ESTRADA:
		if por_piso.has(piso):
			por_piso[piso] = float(por_piso[piso]) * modelo.aderencia_terra
	p.aderencia_por_piso = por_piso
	p.direcao_maxima = direcao_maxima * modelo.agilidade
	p.direcao_em_alta = direcao_em_alta * modelo.agilidade
	p.freio = freio * modelo.freios
	# A preparação manda tracao_dianteira para a frente no carro de referência
	# (traseira, 0); aqui, isso vira o quanto ela aproxima o carro da integral.
	var base := 0.0
	match modelo.tracao:
		ModeloCarro.Tracao.DIANTEIRA:
			base = 1.0
		ModeloCarro.Tracao.INTEGRAL:
			base = 0.5
	p.tracao_dianteira = lerpf(base, 0.5, clampf(tracao_dianteira / 0.5, 0.0, 1.0))
	return p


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
