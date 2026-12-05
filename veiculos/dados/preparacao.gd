class_name Preparacao
extends Resource
## Uma preparação (setup) do carro. Trocar de preparação é trocar este recurso.
## Os valores são pensados para direção arcade, não para simulação.
##
## Os números de uma preparação são relativos: forca_motor contra
## FORCA_REFERENCIA, velocidade_maxima e marchas contra VELOCIDADE_REFERENCIA
## (a da preparação de asfalto), tracao_dianteira para um carro de tração
## traseira. O Carro usa ajustada_para(modelo), que aplica a ficha do
## ModeloCarro: preparação final = preparação × ficha do modelo.

## Potência a que forca_motor se refere, em cv (usada só na ré).
const POTENCIA_REFERENCIA := 80.0
## Velocidade máxima da preparação de asfalto, em km/h. A do modelo vale com ela.
const VELOCIDADE_REFERENCIA := 195.0
## Força de motor da preparação de referência (asfalto), em N. Uma preparação
## com forca_motor diferente muda a potência na mesma proporção.
const FORCA_REFERENCIA := 9500.0
## Potência nas rodas por cv do modelo, em W (arcade: um pouco acima do real).
const WATTS_POR_CV := 1000.0
## O arrasto é calibrado para o carro chegar a esta fração acima da velocidade
## máxima; o corte do motor o segura nela.
const FOLGA_ARRASTO := 1.06
const ARRASTO_MINIMO := 0.15
## Pisos em que vale a aderencia_terra do modelo.
const PISOS_FORA_DE_ESTRADA := ["terra", "grama"]

@export var nome: String = "Preparação"
@export_multiline var descricao: String = ""

@export_group("Motor e câmbio")
## Acerto do motor, em N: a potência do carro é multiplicada por
## forca_motor / FORCA_REFERENCIA (e a força da ré cresce com ele).
@export var forca_motor: float = 9000.0
## Velocidade máxima em km/h, contra VELOCIDADE_REFERENCIA: abaixo dela, as
## marchas são mais curtas, o carro acelera um pouco mais e chega menos longe.
@export var velocidade_maxima: float = 190.0
## Velocidade máxima de cada marcha, em km/h (o HUD mostra a marcha).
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

## Calculados por ajustada_para() (não são editados no .tres):
## potência que chega às rodas, em W;
var potencia_rodas := 0.0
## coeficiente de arrasto do ar (força = arrasto × v², v em m/s).
var arrasto := 0.42


func aderencia_no(piso: String) -> float:
	return aderencia * float(aderencia_por_piso.get(piso, 0.8))


## Esta preparação aplicada à ficha de um modelo. Devolve uma cópia. Sem
## modelo, usa um ModeloCarro de fábrica (igual ao carro de referência).
##
## - Potência nas rodas = potência do modelo × WATTS_POR_CV, × forca_motor /
##   FORCA_REFERENCIA, × a raiz do encurtamento das marchas (a de terra, com
##   marchas curtas, acelera um pouco mais e chega menos longe).
## - Velocidade máxima e marchas crescem com a do modelo.
## - Arrasto: calibrado para que a potência do modelo, com a preparação de
##   referência, equilibre o ar e o rolamento um pouco acima da velocidade
##   máxima. Assim a ficha diz a verdade: potência = aceleração, velocidade
##   máxima = final.
func ajustada_para(modelo: ModeloCarro) -> Preparacao:
	var m := modelo if modelo != null else ModeloCarro.new()
	var p := duplicate() as Preparacao
	var escala := m.velocidade_maxima / VELOCIDADE_REFERENCIA
	p.forca_motor = forca_motor * m.potencia / POTENCIA_REFERENCIA
	p.velocidade_maxima = velocidade_maxima * escala
	var novas := PackedFloat32Array()
	for v in marchas:
		novas.append(v * escala)
	p.marchas = novas
	var encurtamento := VELOCIDADE_REFERENCIA / maxf(velocidade_maxima, 1.0)
	var potencia_modelo := m.potencia * WATTS_POR_CV
	p.potencia_rodas = potencia_modelo * forca_motor / FORCA_REFERENCIA * sqrt(encurtamento)
	var v_ar := m.velocidade_maxima * FOLGA_ARRASTO / 3.6
	var rolamento := 4.0 * Carro.ROLAMENTO * v_ar * v_ar
	p.arrasto = maxf((potencia_modelo - rolamento) / pow(v_ar, 3.0), ARRASTO_MINIMO)
	p.aderencia = aderencia * m.aderencia
	var por_piso := aderencia_por_piso.duplicate()
	for piso: String in PISOS_FORA_DE_ESTRADA:
		if por_piso.has(piso):
			por_piso[piso] = float(por_piso[piso]) * m.aderencia_terra
	p.aderencia_por_piso = por_piso
	p.direcao_maxima = direcao_maxima * m.agilidade
	p.direcao_em_alta = direcao_em_alta * m.agilidade
	p.freio = freio * m.freios
	# A preparação manda tracao_dianteira para a frente no carro de referência
	# (traseira, 0); aqui, isso vira o quanto ela aproxima o carro da integral.
	var base := 0.0
	match m.tracao:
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
