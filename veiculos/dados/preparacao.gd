class_name Preparacao
extends Resource
## O acerto completo de um carro, no espaço relativo ao carro de referência.
## Ninguém escolhe uma Preparacao pronta: ela é calculada. A Montagem do carro
## parte de Preparacao.de_fabrica(modelo) (o acerto de série do ModeloCarro) e,
## nas próximas etapas da tunagem, aplica peças e ajustes (docs/tunagem.md).
## Os valores são pensados para direção arcade, não para simulação.
##
## Os números são relativos: forca_motor contra FORCA_REFERENCIA,
## velocidade_maxima e marchas contra VELOCIDADE_REFERENCIA, tracao_dianteira
## para um carro de tração traseira. O Carro usa ajustada_para(modelo), que
## aplica a ficha do ModeloCarro: preparação final = preparação × ficha do modelo.
## Os valores padrão são os do carro de referência (pneu de rua, suspensão
## baixa e firme, câmbio longo).

## Potência a que forca_motor se refere, em cv (usada só na ré).
const POTENCIA_REFERENCIA := 80.0
## Velocidade máxima do câmbio de referência, em km/h. A do modelo vale com ele.
const VELOCIDADE_REFERENCIA := 195.0
## Velocidade máxima de cada marcha no câmbio de referência, em km/h.
const MARCHAS_REFERENCIA: Array[float] = [50.0, 88.0, 125.0, 160.0, 195.0]
## Curva das marchas de um câmbio com outro número de marchas (velocidade de
## troca da marcha i de n ∝ (i/n)^CURVA_MARCHAS, como as de referência).
const CURVA_MARCHAS := 0.85
## Força de motor de referência, em N. Uma preparação com forca_motor
## diferente muda a potência na mesma proporção.
const FORCA_REFERENCIA := 9500.0
## Potência nas rodas por cv do modelo, em W (arcade: um pouco acima do real).
const WATTS_POR_CV := 1000.0
## O arrasto é calibrado para o ar segurar o carro de fábrica nesta fração da
## velocidade máxima da ficha (1 = nela). O corte do motor fica logo acima
## (Carro.FAIXA_CORTE): de fábrica quem manda na final é o ar, e por isso o
## arrasto extra tira velocidade final e a potência a mais a dá.
const FOLGA_ARRASTO := 1.0
const ARRASTO_MINIMO := 0.15
## Massa girante de referência (rodas e motor), em kg equivalentes: o carro de
## fábrica. A física compara com ela (ver fator_aceleracao()).
const MASSA_ROTATIVA_RODAS := 120.0
const MASSA_ROTATIVA_MOTOR := 80.0
## Velocidade em que se mede a pressão aerodinâmica nos dados (150 km/h), em m/s.
const VELOCIDADE_AERO := 150.0 / 3.6
## Giro de largada ideal em cada piso: no asfalto, giro baixo (o pneu agarra
## melhor patinando pouco); na terra e na grama, alto (o pneu cava).
const GIRO_IDEAL := {"asfalto": -0.5, "paralelepipedo": 0.0, "terra": 0.5, "grama": 0.5}
## Aderência a mais que o controle de largada tira do pneu com o giro ideal.
const GANHO_LARGADA := 0.08
## Pisos em que vale a aderencia_terra do modelo.
const PISOS_FORA_DE_ESTRADA := ["terra", "grama"]

@export_group("Motor e câmbio")
## Acerto do motor, em N: a potência do carro é multiplicada por
## forca_motor / FORCA_REFERENCIA (e a força da ré cresce com ele).
@export var forca_motor: float = FORCA_REFERENCIA
## Velocidade máxima em km/h, contra VELOCIDADE_REFERENCIA: abaixo dela, as
## marchas são mais curtas, o carro acelera um pouco mais e chega menos longe.
@export var velocidade_maxima: float = VELOCIDADE_REFERENCIA
## Velocidade máxima de cada marcha, em km/h (o HUD mostra a marcha).
@export var marchas: PackedFloat32Array = PackedFloat32Array(MARCHAS_REFERENCIA)
## Corte do motor (limitador de giro): multiplica a velocidade em que o motor
## corta sem mudar as marchas nem a potência. 1,0 = de fábrica. Só adianta com
## potência a mais que a de fábrica: sem ela, o ar segura o carro antes.
@export var corte_giro: float = 1.0

@export_group("Suspensão")
## Distância de repouso da suspensão, em metros (altura do carro).
@export var curso_suspensao: float = 0.28
## Rigidez da mola (N/m por roda).
@export var rigidez_mola: float = 46000.0
## Amortecimento (N·s/m por roda).
@export var amortecimento: float = 3800.0

@export_group("Pneus")
## Aderência base do pneu (coeficiente de atrito).
@export var aderencia: float = 1.45
## Multiplicador de aderência por tipo de piso.
@export var aderencia_por_piso: Dictionary = {
	"asfalto": 1.0,
	"terra": 0.45,
	"paralelepipedo": 0.65,
	"grama": 0.35,
}
## Equilíbrio entre os eixos: multiplica a aderência das rodas da frente e das
## de trás (ajuste das barras estabilizadoras). Menos atrás, o carro sai de
## traseira; menos na frente, sai de frente. 1 de fábrica.
@export var aderencia_frente: float = 1.0
@export var aderencia_tras: float = 1.0
## Quanto da aderência traseira sobra com o freio de mão puxado.
@export var aderencia_freio_de_mao: float = 0.3
## Divisão da tração: 0 = só traseira, 1 = só dianteira, 0.5 = integral.
## (Nos carros de tração integral, quem decide a divisão é divisao_integral.)
## Numa preparação, vale para o carro de referência (traseira); em outro carro,
## o que ela manda para a frente vira aproximação da integral.
@export_range(0.0, 1.0) var tracao_dianteira: float = 0.0

## Autoblocante: quanto da força que uma roda motriz patina passa para a outra
## roda do eixo (0 = diferencial aberto, de fábrica; 1 = travado).
@export_range(0.0, 1.0) var travamento: float = 0.0
## Só nos carros de tração integral: a fração da força que vai para a frente
## (ajuste de tração). 0,5 = metade para cada eixo.
@export_range(0.0, 1.0) var divisao_integral: float = 0.5

@export_group("Direção")
## Ângulo máximo de esterço, em graus, parado.
@export var direcao_maxima: float = 30.0
## Ângulo de esterço que sobra em velocidade alta, em graus.
@export var direcao_em_alta: float = 8.0

@export_group("Massa girante")
## Massa equivalente do que gira, em kg: rodas e pneus (giram ao acelerar e ao
## frear) e motor, volante e embreagem (só ao acelerar). De fábrica, os valores
## de referência, em que a ficha foi calibrada; menos que isso, o carro
## acelera (e, nas rodas, freia) como se fosse mais leve.
@export var massa_rotativa_rodas: float = MASSA_ROTATIVA_RODAS
@export var massa_rotativa_motor: float = MASSA_ROTATIVA_MOTOR

@export_group("Aerodinâmica")
## Pressão aerodinâmica em cada eixo, em N por (m/s)²: empurra o eixo para baixo
## com o quadrado da velocidade, e a mola passa a carregar mais peso (mais
## aderência). Use pressao_de_kg() para converter de kg a 150 km/h.
@export var pressao_dianteira: float = 0.0
@export var pressao_traseira: float = 0.0
## Arrasto a mais das peças de fora do carro, em fração do arrasto do modelo
## (0,05 = 5% a mais): pesa na aceleração em alta e, quando o corte do motor
## passa do limite do ar, tira velocidade final (ver velocidade_final()).
@export var arrasto_extra: float = 0.0

@export_group("Turbo ou compressor")
## Potência a mais com a pressão cheia, em fração (0,25 = 25% a mais). De
## fábrica, a do turbo de série do modelo (ModeloCarro.turbo; 0 = aspirado).
@export var ganho_turbo: float = 0.0
## Segundos acelerando para a pressão encher (0 = compressor: na hora).
@export var atraso_turbo: float = 0.0

@export_group("Massa")
## Multiplica a massa do modelo (redução de peso). 1 de fábrica.
@export var fator_massa: float = 1.0

@export_group("Nitro")
## Duração da garrafa cheia, em segundos de nitro ligado (0 = sem nitro).
@export var nitro_duracao: float = 0.0
## Potência a mais com o nitro ligado, em fração (0,3 = 30% a mais).
@export var nitro_potencia: float = 0.0

@export_group("Largada")
## Controle de largada: força do controle (0 = sem; 1 = o de referência,
## escalado pela marca). Na largada, segura a força do motor no limite do pneu
## (sem patinar) e, com o giro certo para o piso, tira um pouco mais dele.
@export var controle_largada: float = 0.0
## Giro de largada (ajuste), de -1 (baixo) a 1 (alto). O melhor depende do
## piso: baixo no asfalto, alto na terra (ver GIRO_IDEAL).
@export_range(-1.0, 1.0) var giro_largada: float = 0.0

@export_group("Freios")
## Multiplicador da força de freio.
@export var freio: float = 1.0
## Fração da frenagem que vai para as rodas da frente (balanço de freio).
## 0,5 = igual nos dois eixos.
@export_range(0.2, 0.8) var balanco_freio: float = 0.5

## Calculados por ajustada_para() (não são editados no .tres):
## potência que chega às rodas, em W;
var potencia_rodas := 0.0
## coeficiente de arrasto do ar (força = arrasto × v², v em m/s);
var arrasto := 0.42
## massa do carro, em kg (a do modelo × fator_massa).
var massa := 1150.0


## Quanto a força do motor rende a mais por girar menos massa, num carro de
## massa m: (m + girante de fábrica) / (m + girante desta preparação). 1 de fábrica.
func fator_aceleracao(m: float) -> float:
	return (m + (MASSA_ROTATIVA_RODAS + MASSA_ROTATIVA_MOTOR)) / (m + (massa_rotativa_rodas + massa_rotativa_motor))


## O mesmo para o freio, em que só as rodas contam.
func fator_frenagem(m: float) -> float:
	return (m + MASSA_ROTATIVA_RODAS) / (m + massa_rotativa_rodas)


## Com o nitro ligado, o motor passa do corte: a velocidade em que ele corta
## cresce como a final de um carro com essa potência a mais (raiz cúbica,
## porque o ar cresce com o cubo da velocidade).
func fator_corte_nitro() -> float:
	return pow(1.0 + nitro_potencia, 1.0 / 3.0)


## Na largada, com controle de largada: quanto a aderência das rodas motrizes
## cresce neste piso (0 sem controle; GANHO_LARGADA com o giro ideal e o
## controle de referência).
func ganho_largada(piso: String) -> float:
	if controle_largada <= 0.0:
		return 0.0
	var acerto := maxf(0.0, 1.0 - absf(giro_largada - float(GIRO_IDEAL.get(piso, 0.0))))
	return GANHO_LARGADA * controle_largada * acerto


## Massa girante total, em kg equivalentes.
func massa_rotativa() -> float:
	return massa_rotativa_rodas + massa_rotativa_motor


## Coeficiente de pressão (N por (m/s)²) que dá estes kg a 150 km/h.
static func pressao_de_kg(kg: float) -> float:
	return kg * 9.8 / (VELOCIDADE_AERO * VELOCIDADE_AERO)


## Pressão aerodinâmica total a 150 km/h, em kg.
func pressao_kg() -> float:
	return (pressao_dianteira + pressao_traseira) * VELOCIDADE_AERO * VELOCIDADE_AERO / 9.8


func aderencia_no(piso: String) -> float:
	return aderencia * float(aderencia_por_piso.get(piso, 0.8))


## Potência nas rodas com a pressão do turbo cheia (ou o compressor), em W.
func potencia_cheia() -> float:
	return potencia_rodas * (1.0 + ganho_turbo)


## Velocidade final de verdade, em km/h, numa preparação já ajustada ao
## modelo: onde a força do motor (com o corte, que tira a força entre
## velocidade_maxima e FAIXA_CORTE acima dela) empata com o ar (com o arrasto
## extra) e o rolamento, com a pressão do turbo cheia. De fábrica, é a
## velocidade máxima da ficha; arrasto extra ou relação longa a baixam, e
## potência a mais a sobe até o corte.
func velocidade_final() -> float:
	var k := arrasto * (1.0 + arrasto_extra)
	var r := 4.0 * Carro.ROLAMENTO
	var corte := velocidade_maxima / 3.6
	var teto := corte * (1.0 + Carro.FAIXA_CORTE)
	var baixo := 1.0
	var alto := teto
	for _i in 40:
		var v := (baixo + alto) * 0.5
		var fracao := clampf((teto - v) / (corte * Carro.FAIXA_CORTE), 0.0, 1.0)
		if potencia_cheia() / v * fracao > k * v * v + r * v:
			baixo = v
		else:
			alto = v
	return baixo * 3.6


## Números para a ficha da garagem, numa preparação já ajustada ao modelo:
## potência nas rodas (cv, com o turbo cheio), turbo (ganho e atraso), massa,
## velocidade final (km/h, velocidade_final()),
## aderência no asfalto e na terra, força de freio, pressão aerodinâmica,
## massa girante, travamento, equilíbrio entre eixos, nitro (potência a mais e
## duração da garrafa) e controle de largada (ganho no asfalto e na terra).
func resumo() -> Dictionary:
	return {
		"potencia": potencia_cheia() / WATTS_POR_CV,
		"turbo": ganho_turbo,
		"atraso_turbo": atraso_turbo,
		"massa": massa,
		"velocidade": velocidade_final(),
		"asfalto": aderencia_no("asfalto"),
		"terra": aderencia_no("terra"),
		"freio": freio,
		"aero": pressao_kg(),
		"girante": massa_rotativa(),
		"travamento": travamento,
		"equilibrio": aderencia_frente / aderencia_tras,
		"nitro": nitro_potencia,
		"nitro_duracao": nitro_duracao,
		"largada_asfalto": ganho_largada("asfalto"),
		"largada_terra": ganho_largada("terra"),
		"controle_largada": controle_largada,
	}


## Esta preparação aplicada à ficha de um modelo. Devolve uma cópia. Sem
## modelo, usa um ModeloCarro de fábrica (igual ao carro de referência).
##
## - Potência nas rodas = potência do modelo × WATTS_POR_CV, × forca_motor /
##   FORCA_REFERENCIA, × a raiz do encurtamento das marchas (um câmbio mais
##   curto acelera um pouco mais e chega menos longe).
## - Velocidade máxima e marchas crescem com a do modelo e com o corte_giro
##   (o limitador estica o corte sem mexer na potência).
## - Arrasto: calibrado para que a potência do modelo, com a preparação de
##   referência, equilibre o ar e o rolamento na velocidade máxima
##   (FOLGA_ARRASTO). Assim a ficha diz a verdade: potência = aceleração,
##   velocidade máxima = final.
func ajustada_para(modelo: ModeloCarro) -> Preparacao:
	var m := modelo if modelo != null else ModeloCarro.new()
	var p := duplicate() as Preparacao
	var escala := m.velocidade_maxima / VELOCIDADE_REFERENCIA
	p.forca_motor = forca_motor * m.potencia / POTENCIA_REFERENCIA
	p.velocidade_maxima = velocidade_maxima * escala * corte_giro
	var novas := PackedFloat32Array()
	for v in marchas:
		novas.append(v * escala * corte_giro)
	p.marchas = novas
	var encurtamento := VELOCIDADE_REFERENCIA / maxf(velocidade_maxima, 1.0)
	var potencia_modelo := m.potencia * WATTS_POR_CV
	p.potencia_rodas = potencia_modelo * forca_motor / FORCA_REFERENCIA * sqrt(encurtamento)
	# A potência da ficha de um motor turbo de série é com o turbo cheio: sem
	# pressão, ele rende menos (o arrasto continua calibrado pela ficha).
	p.potencia_rodas /= 1.0 + m.turbo
	var v_ar := m.velocidade_maxima * FOLGA_ARRASTO / 3.6
	var rolamento := 4.0 * Carro.ROLAMENTO * v_ar * v_ar
	p.arrasto = maxf((potencia_modelo - rolamento) / pow(v_ar, 3.0), ARRASTO_MINIMO)
	p.massa = m.massa * fator_massa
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
	if m.tracao == ModeloCarro.Tracao.INTEGRAL:
		p.tracao_dianteira = divisao_integral
	return p


## Velocidades de troca do câmbio de referência com n marchas, em km/h. Com
## MARCHAS_REFERENCIA.size() marchas, são as de referência; com outro número,
## seguem a mesma curva (cada marcha um pouco mais longa que a anterior).
static func marchas_de_referencia(n: int) -> PackedFloat32Array:
	if n == MARCHAS_REFERENCIA.size():
		return PackedFloat32Array(MARCHAS_REFERENCIA)
	var lista := PackedFloat32Array()
	for i in range(1, maxi(n, 1) + 1):
		lista.append(VELOCIDADE_REFERENCIA * pow(float(i) / float(n), CURVA_MARCHAS))
	return lista


## O acerto de série do modelo (grupo "De fábrica" do ModeloCarro): pneu,
## suspensão e relação do câmbio sobre os valores de referência. Sem modelo,
## devolve a preparação de referência.
static func de_fabrica(modelo: ModeloCarro) -> Preparacao:
	var p := Preparacao.new()
	if modelo == null:
		return p
	p.velocidade_maxima = VELOCIDADE_REFERENCIA * modelo.relacao_cambio
	var marchas_fabrica := PackedFloat32Array()
	for v in marchas_de_referencia(modelo.marchas):
		marchas_fabrica.append(v * modelo.relacao_cambio)
	p.marchas = marchas_fabrica
	p.ganho_turbo = modelo.turbo
	p.atraso_turbo = modelo.atraso_turbo
	p.curso_suspensao = modelo.altura_suspensao
	p.rigidez_mola = modelo.rigidez_mola
	p.amortecimento = modelo.amortecimento
	if modelo.pneu != null:
		p.aderencia = modelo.pneu.aderencia
		p.aderencia_por_piso = modelo.pneu.aderencia_por_piso.duplicate()
		p.aderencia_freio_de_mao = modelo.pneu.aderencia_freio_de_mao
	return p
