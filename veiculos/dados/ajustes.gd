class_name Ajustes
extends RefCounted
## Os ajustes (regulagens) do carro: o que o dono regula dentro do que as peças
## permitem. Cada ajuste é um valor de -1 a 1 (0 = posição de fábrica),
## guardado em Montagem.ajustes. A peça que destrava o ajuste decide até onde
## ele vai: de fábrica, só AMPLITUDES[0] para cada lado; com a peça de Rua,
## AMPLITUDES[1]; e assim até a de Competição. Trocar por uma peça mais fraca
## não apaga o ajuste: ele só passa a valer até onde a peça nova deixa.
##
## Contrato: a Montagem chama aplicar(preparacao, nome, valor) depois das
## peças, para cada ajuste disponível no modelo, com valor já limitado por
## valor(). O plano está em docs/tunagem.md. Ignição, mapa do módulo e corte de
## giro ficam para quando o dano entrar: sem desgaste, seriam potência de graça.

const ORDEM := ["altura", "firmeza", "barras", "relacao", "balanco_freio", "travamento", "tracao", "asa", "vazao", "giro_largada"]
## nome, peça (categoria de PecaDesempenho) que destrava, o que fica em cada
## ponta e a descrição.
const DADOS := {
	"altura": {
		"nome": "Altura", "peca": "suspensao", "menos": "Baixa", "mais": "Alta",
		"descricao": "Mais baixo agarra mais no asfalto e sofre na terra; mais alto, o contrário.",
	},
	"firmeza": {
		"nome": "Firmeza", "peca": "suspensao", "menos": "Macia", "mais": "Firme",
		"descricao": "Firme agarra um pouco mais no asfalto liso; macia passa melhor no paralelepípedo e na terra.",
	},
	"barras": {
		"nome": "Equilíbrio das barras", "peca": "barras", "menos": "Frente", "mais": "Trás",
		"descricao": "Passa rigidez de uma barra para a outra. Mais na frente, o carro sai de frente e fica seguro; mais atrás, gira mais fácil e sai de traseira. Barras de competição deixam ir mais longe.",
	},
	"relacao": {
		"nome": "Relação final", "peca": "cambio", "menos": "Curta", "mais": "Longa",
		"descricao": "Curta acelera mais e corta antes da velocidade final. Longa só chega mais longe com o motor preparado; de fábrica, o ar já segura o carro e ela só tira aceleração.",
	},
	"balanco_freio": {
		"nome": "Balanço de freio", "peca": "freios", "menos": "Traseira", "mais": "Dianteira",
		"descricao": "Mais na frente, o carro freia reto e sai de frente; mais atrás, gira na freada.",
	},
	"travamento": {
		"nome": "Travamento", "peca": "autoblocante", "menos": "Fraco", "mais": "Forte",
		"descricao": "Forte, a roda que patina passa quase toda a força para a outra: sai melhor das curvas e o carro escorrega de traseira com mais facilidade. Só faz efeito com autoblocante.",
	},
	"tracao": {
		"nome": "Tração", "peca": "autoblocante", "menos": "Traseira", "mais": "Dianteira",
		"descricao": "Só nos carros de tração integral: quanto da força vai para cada eixo. Mais atrás, o carro sai de traseira; mais na frente, sai de frente.",
		"so_integral": true,
	},
	"asa": {
		"nome": "Ângulo da asa", "peca": "aerodinamica", "menos": "Baixo", "mais": "Alto",
		"descricao": "Mais ângulo, mais pressão atrás e mais arrasto: o carro fica plantado nas curvas rápidas e perde na reta. Só faz efeito com uma asa ou aba no carro.",
	},
	"vazao": {
		"nome": "Vazão do nitro", "peca": "nitro", "menos": "Fraca", "mais": "Forte",
		"descricao": "Forte, o nitro empurra mais e a garrafa acaba antes; fraca, empurra menos por mais tempo. Só faz efeito com nitro.",
	},
	"giro_largada": {
		"nome": "Giro de largada", "peca": "controle_largada", "menos": "Baixo", "mais": "Alto",
		"descricao": "Baixo sai melhor no asfalto; alto, na terra e na grama, onde o pneu precisa cavar. Só faz efeito com controle de largada.",
	},
}
## Até onde o ajuste vai, pelo nível da peça que o destrava (0 = de fábrica).
const AMPLITUDES := [0.25, 0.5, 0.75, 1.0]
## Quanto cada seta muda o valor.
const PASSO := 0.25


static func nome(ajuste: String) -> String:
	return str(DADOS.get(ajuste, {}).get("nome", ajuste))


## O ajuste existe neste carro (a tração só nos integrais).
static func disponivel(ajuste: String, modelo: ModeloCarro) -> bool:
	if not DADOS.has(ajuste):
		return false
	if DADOS[ajuste].get("so_integral", false):
		return modelo != null and modelo.tracao == ModeloCarro.Tracao.INTEGRAL
	return true


## Até onde o ajuste vai para cada lado com as peças da montagem.
static func amplitude(ajuste: String, montagem: Montagem, modelo: ModeloCarro) -> float:
	var nivel := 0
	var peca := montagem.peca_valida(str(DADOS.get(ajuste, {}).get("peca", "")), modelo) if montagem != null else null
	if peca != null:
		nivel = clampi(peca.nivel, 0, AMPLITUDES.size() - 1)
	return AMPLITUDES[nivel]


## O valor que vale: o guardado na montagem, limitado pela amplitude.
static func valor(ajuste: String, montagem: Montagem, modelo: ModeloCarro) -> float:
	if montagem == null or not disponivel(ajuste, modelo):
		return 0.0
	var a := amplitude(ajuste, montagem, modelo)
	return clampf(float(montagem.ajustes.get(ajuste, 0.0)), -a, a)


## Aplica o ajuste ao acerto (valor de -1 a 1; 0 não muda nada).
static func aplicar(p: Preparacao, ajuste: String, v: float) -> void:
	if is_zero_approx(v):
		return
	match ajuste:
		"altura":
			p.curso_suspensao *= 1.0 + 0.18 * v
			p.aderencia *= 1.0 - 0.02 * v
			_multiplicar_pisos(p, Preparacao.PISOS_FORA_DE_ESTRADA, 1.0 + 0.1 * v)
		"firmeza":
			p.rigidez_mola *= 1.0 + 0.3 * v
			p.amortecimento *= 1.0 + 0.25 * v
			p.aderencia *= 1.0 + 0.015 * v
			_multiplicar_pisos(p, ["paralelepipedo", "terra", "grama"], 1.0 - 0.06 * v)
		"relacao":
			var m := 1.0 + 0.08 * v
			p.velocidade_maxima *= m
			var novas := PackedFloat32Array()
			for marcha in p.marchas:
				novas.append(marcha * m)
			p.marchas = novas
		"balanco_freio":
			p.balanco_freio = 0.5 + 0.12 * v
		"tracao":
			p.divisao_integral = 0.5 + 0.2 * v
		"barras":
			# Barra mais dura num eixo tira aderência dele (o pneu carregado de
			# um lado rende menos do que o outro perde).
			p.aderencia_frente *= 1.0 + 0.04 * v
			p.aderencia_tras *= 1.0 - 0.04 * v
		"travamento":
			p.travamento = clampf(p.travamento * (1.0 + 0.5 * v), 0.0, 1.0)
		"asa":
			p.pressao_traseira *= 1.0 + 0.5 * v
			p.arrasto_extra *= 1.0 + 0.3 * v
		"vazao":
			p.nitro_potencia *= 1.0 + 0.4 * v
			p.nitro_duracao *= 1.0 - 0.35 * v
		"giro_largada":
			p.giro_largada = v


static func _multiplicar_pisos(p: Preparacao, pisos: Array, m: float) -> void:
	var por_piso := p.aderencia_por_piso.duplicate()
	for piso: String in pisos:
		if por_piso.has(piso):
			por_piso[piso] = float(por_piso[piso]) * m
	p.aderencia_por_piso = por_piso
