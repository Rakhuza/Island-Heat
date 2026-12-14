extends Node
## Teste das peças de desempenho, sem física: o catálogo (peças, marcas e as
## três faixas em cada categoria), e as regras da Montagem (rendimento da
## marca, eletrônica destravando o motor, pneus trocando o composto, peça que
## não serve sendo ignorada, potencial e preço) e os ajustes (faixa aberta
## pela peça, efeito de cada um, tração só nos integrais, save), nitro
## (potência e garrafa pela marca e pela vazão, corte acima da ficha) e
## controle de largada (ganho pelo giro e pelo piso), turbo ou compressor
## (ganho, atraso, eletrônica) e redução de peso, e o que serve num caminhão
## diesel (bomba injetora, peças só de carro e só de caminhão).
## Uso: godot --headless --path . res://testes/pecas.tscn

const SABIA := preload("res://veiculos/dados/modelos/vetra_sabia.tres") # carburador
const HAYATE := preload("res://veiculos/dados/modelos/kaizen_hayate.tres") # injeção
const MESA := preload("res://veiculos/dados/modelos/bridger_mesa.tres") # integral

var _falhas: Array[String] = []


func _ready() -> void:
	_catalogo()
	_montagem_vazia()
	_rendimento_das_marcas()
	_eletronica()
	_pneus_e_suspensao()
	_cambio_e_limitador()
	_potencial_preco_e_invalidas()
	_ajustes()
	_potencial_do_carro()
	_aerodinamica()
	_massa_girante()
	_chassi()
	_nitro()
	_largada()
	_turbo_e_peso()
	_diesel_e_caminhao()
	if _falhas.is_empty():
		print("PECAS OK")
		get_tree().quit()
	else:
		for f in _falhas:
			print("FALHA: ", f)
		get_tree().quit(1)


func _catalogo() -> void:
	var pecas := PecaDesempenho.todas()
	var marcas := MarcaPeca.todas()
	_conferir(pecas.size() == 79, "79 peças no catálogo (%d)" % pecas.size())
	_conferir(marcas.size() == 26, "26 marcas no catálogo (%d)" % marcas.size())
	for cat: String in PecaDesempenho.CATEGORIAS:
		_conferir(not PecaDesempenho.da_categoria(cat).is_empty(), "peças em %s" % cat)
		for faixa in [MarcaPeca.Faixa.ECONOMICA, MarcaPeca.Faixa.INTERMEDIARIA, MarcaPeca.Faixa.PREMIUM]:
			var tem := false
			for m: MarcaPeca in marcas.values():
				if m.faixa == faixa and not m.categorias.is_empty() and m.fabrica(cat):
					tem = true
			_conferir(tem, "marca %s em %s" % [MarcaPeca.NOMES_FAIXA[faixa], cat])
	for p: PecaDesempenho in pecas.values():
		_conferir(p.categoria in PecaDesempenho.CATEGORIAS, "%s: categoria conhecida" % p.id())
		_conferir(p.nome != "" and p.preco_base > 0, "%s: nome e preço" % p.id())
		for campo: String in p.efeitos:
			_conferir(campo in PecaDesempenho.EFEITOS, "%s: efeito %s conhecido" % [p.id(), campo])
		_conferir((p.categoria == "pneus") == (p.composto != null), "%s: só pneu tem composto" % p.id())
	for m: MarcaPeca in marcas.values():
		for cat: String in m.categorias:
			_conferir(cat in PecaDesempenho.CATEGORIAS or cat in ["controle_largada", "embreagem", "autoblocante", "barras", "rodas", "aerodinamica", "nitro"],
				"%s: categoria %s conhecida" % [m.id(), cat])


func _montagem_vazia() -> void:
	var vazia := Montagem.new().preparacao_para(SABIA)
	var fabrica := Preparacao.de_fabrica(SABIA)
	_conferir(is_equal_approx(vazia.forca_motor, fabrica.forca_motor) and is_equal_approx(vazia.aderencia, fabrica.aderencia)
		and is_equal_approx(vazia.curso_suspensao, fabrica.curso_suspensao), "montagem vazia = de fábrica")


func _rendimento_das_marcas() -> void:
	var anterior := 0.0
	for id_marca: String in ["paralela", "furia", "dustbowl", "rovere"]:
		var m := _montar(SABIA, {"escape": ["escape_rua", id_marca]})
		var f := m.preparacao_para(SABIA).forca_motor
		_conferir(f > anterior, "escape de rua: %s rende mais que a anterior" % id_marca)
		anterior = f
	var dustbowl := _montar(SABIA, {"escape": ["escape_rua", "dustbowl"]}).preparacao_para(SABIA).forca_motor
	_conferir(is_equal_approx(dustbowl, Preparacao.FORCA_REFERENCIA * (1.0 + 0.02 * 0.98)), "ganho × rendimento (Dustbowl 0,98)")


func _eletronica() -> void:
	var ganho := 0.07 * 1.10 # admissão de competição, Rovere
	var sem := _montar(SABIA, {"admissao": ["admissao_competicao", "rovere"]}).preparacao_para(SABIA).forca_motor
	_conferir(is_equal_approx(sem, Preparacao.FORCA_REFERENCIA * (1.0 + ganho * PecaDesempenho.FRACAO_SEM_ELETRONICA)),
		"admissão de competição sem ignição rende só parte")
	var com := _montar(SABIA, {"admissao": ["admissao_competicao", "rovere"], "ignicao": ["ignicao_competicao", "faisca"]})
	_conferir(com.nivel_eletronica(SABIA) == 3, "ignição de competição vale no Sabiá (carburador)")
	var f_com := com.preparacao_para(SABIA).forca_motor
	var esperado := Preparacao.FORCA_REFERENCIA * (1.0 + ganho) * (1.0 + 0.03 * 0.87)
	_conferir(is_equal_approx(f_com, esperado), "com a ignição no nível, a admissão rende tudo")
	var modulo := _montar(SABIA, {"modulo": ["modulo_competicao", "ohmberg"]})
	_conferir(modulo.nivel_eletronica(SABIA) == 0, "módulo de injeção não vale no Sabiá (carburador)")
	_conferir(modulo.nivel_eletronica(HAYATE) == 3, "módulo de injeção vale no Hayate")
	var rua := _montar(SABIA, {"admissao": ["admissao_rua", "rovere"]}).preparacao_para(SABIA).forca_motor
	_conferir(is_equal_approx(rua, Preparacao.FORCA_REFERENCIA * (1.0 + 0.02 * 1.10)), "peça de rua não depende da eletrônica")


func _pneus_e_suspensao() -> void:
	var misto := _montar(SABIA, {"pneus": ["pneu_misto", "caicara"]}).preparacao_para(SABIA)
	_conferir(is_equal_approx(float(misto.aderencia_por_piso["terra"]), 1.0), "pneu misto: terra 1,0")
	_conferir(is_equal_approx(misto.aderencia, 1.25 * (1.0 + (0.9 - 1.0) * PecaDesempenho.EFEITO_MARCA_NO_PNEU)),
		"pneu: a marca mexe pouco na aderência")
	# A suspensão multiplica a aderência do pneu novo, qualquer que seja a ordem no dicionário.
	var ambos := _montar(SABIA, {"suspensao": ["suspensao_competicao", "arceau"], "pneus": ["pneu_semi_slick", "valcorsa"]}).preparacao_para(SABIA)
	var semi := 1.68 * (1.0 + 0.06 * PecaDesempenho.EFEITO_MARCA_NO_PNEU)
	_conferir(is_equal_approx(ambos.aderencia, semi * (1.0 + 0.03 * 1.08)), "suspensão aplicada depois do pneu")
	_conferir(ambos.curso_suspensao < Preparacao.de_fabrica(SABIA).curso_suspensao, "suspensão baixa o carro")
	_conferir(float(ambos.aderencia_por_piso["terra"]) < 0.3, "suspensão baixa perde na terra")


func _cambio_e_limitador() -> void:
	var fabrica := Montagem.new().preparacao_para(SABIA).ajustada_para(SABIA)
	var cambio := _montar(SABIA, {"cambio": ["cambio_competicao", "rovere"]}).preparacao_para(SABIA).ajustada_para(SABIA)
	_conferir(cambio.velocidade_maxima < fabrica.velocidade_maxima and cambio.potencia_rodas > fabrica.potencia_rodas,
		"câmbio curto: menos final, mais força")
	var limitador := _montar(SABIA, {"limitador": ["limitador_competicao", "ohmberg"]}).preparacao_para(SABIA).ajustada_para(SABIA)
	_conferir(limitador.velocidade_maxima > fabrica.velocidade_maxima, "limitador estica o corte")
	_conferir(is_equal_approx(limitador.potencia_rodas, fabrica.potencia_rodas), "limitador não muda a potência")


func _potencial_preco_e_invalidas() -> void:
	var m := _montar(SABIA, {"forjado": ["forjado_competicao", "rovere"], "escape": ["escape_esportiva", "furia"],
		"modulo": ["modulo_rua", "faisca"]})
	_conferir(m.potencial_usado(SABIA) == 5 + 2, "potencial soma só as peças que servem (%d)" % m.potencial_usado(SABIA))
	var escape: PecaDesempenho = PecaDesempenho.todas()["escape_esportiva"]
	_conferir(escape.preco_com(MarcaPeca.todas()["rovere"]) == roundi(2000 * 1.7), "preço = base × marca")
	var invalida := Montagem.new()
	invalida.pecas = {"escape": {"peca": "nao_existe", "marca": "rovere"}, "freios": {"peca": "freios_rua", "marca": "caicara"},
		"pneus": {"peca": "escape_rua", "marca": "paralela"}}
	var p := invalida.preparacao_para(SABIA)
	_conferir(is_equal_approx(p.forca_motor, Preparacao.FORCA_REFERENCIA) and is_equal_approx(p.freio, 1.0),
		"peça inexistente, marca que não fabrica e categoria errada são ignoradas")
	var trocada := _montar(SABIA, {"escape": ["escape_rua", "furia"]})
	trocada.instalar(escape, MarcaPeca.todas()["dustbowl"])
	_conferir(trocada.peca("escape") == escape and trocada.marca("escape").id() == "dustbowl", "instalar troca a peça da categoria")
	trocada.remover("escape")
	_conferir(trocada.esta_vazia(), "remover volta à de fábrica")


func _ajustes() -> void:
	var fabrica := Montagem.new().preparacao_para(SABIA)
	var m := Montagem.new()
	m.ajustes = {"altura": -1.0, "relacao": 1.0}
	_conferir(is_equal_approx(Ajustes.valor("altura", m, SABIA), -Ajustes.AMPLITUDES[0]), "de fábrica, o ajuste vai só até a faixa estreita")
	var baixo := m.preparacao_para(SABIA)
	_conferir(baixo.curso_suspensao < fabrica.curso_suspensao and baixo.aderencia > fabrica.aderencia, "mais baixo: agarra mais no asfalto")
	_conferir(float(baixo.aderencia_por_piso["terra"]) < float(fabrica.aderencia_por_piso["terra"]), "mais baixo: perde na terra")
	_conferir(baixo.velocidade_maxima > fabrica.velocidade_maxima, "relação longa: chega mais longe")
	m.instalar(PecaDesempenho.todas()["suspensao_competicao"], MarcaPeca.todas()["arceau"])
	_conferir(is_equal_approx(Ajustes.amplitude("altura", m, SABIA), 1.0), "suspensão de competição abre a faixa toda")
	_conferir(is_equal_approx(Ajustes.valor("altura", m, SABIA), -1.0), "com a peça, o ajuste guardado vale inteiro")
	m.remover("suspensao")
	_conferir(is_equal_approx(Ajustes.valor("altura", m, SABIA), -Ajustes.AMPLITUDES[0]), "sem a peça, o mesmo ajuste volta a ser limitado")
	var freio := Montagem.new()
	freio.ajustes = {"balanco_freio": 0.25}
	_conferir(is_equal_approx(freio.preparacao_para(SABIA).balanco_freio, 0.5 + 0.12 * 0.25), "balanço de freio para a frente")
	_conferir(is_equal_approx(Montagem.new().preparacao_para(SABIA).balanco_freio, 0.5), "de fábrica, freio igual nos dois eixos")
	var tracao := Montagem.new()
	tracao.ajustes = {"tracao": -0.25}
	_conferir(not Ajustes.disponivel("tracao", SABIA), "tração não é ajustável num carro de tração traseira")
	_conferir(is_equal_approx(tracao.preparacao_para(SABIA).ajustada_para(SABIA).tracao_dianteira, 0.0), "Sabiá continua só traseira")
	_conferir(is_equal_approx(tracao.preparacao_para(MESA).ajustada_para(MESA).tracao_dianteira, 0.5 - 0.2 * 0.25), "Mesa manda mais para trás")
	_conferir(is_equal_approx(Montagem.new().preparacao_para(MESA).ajustada_para(MESA).tracao_dianteira, 0.5), "integral de fábrica: metade para cada eixo")
	var volta := Montagem.de_dicionario(m.para_dicionario())
	_conferir(is_equal_approx(float(volta.ajustes.get("altura", 0.0)), -1.0) and is_equal_approx(float(volta.ajustes.get("relacao", 0.0)), 1.0), "ajustes vão e voltam do save")


func _potencial_do_carro() -> void:
	var competicao: Montagem = load("res://testes/dados/sabia_competicao.tres")
	_conferir(competicao.potencial_usado(SABIA) <= SABIA.potencial, "o Sabiá aguenta a montagem de competição de teste")
	_conferir(is_zero_approx(competicao.perda_por_instabilidade(SABIA)), "dentro do potencial, nada muda")
	var brise: ModeloCarro = load("res://veiculos/dados/modelos/lucienne_brise.tres")
	var excesso := competicao.potencial_usado(brise) - brise.potencial
	_conferir(excesso > 0, "a mesma montagem passa do potencial do Lucienne Brise")
	var sem_perda := competicao.copia()
	var brise_folgado := brise.duplicate() as ModeloCarro
	brise_folgado.potencial = 60
	var esperado := sem_perda.preparacao_para(brise_folgado).aderencia * (1.0 - minf(excesso * Montagem.PERDA_POR_PONTO, Montagem.PERDA_MAXIMA))
	_conferir(is_equal_approx(competicao.preparacao_para(brise).aderencia, esperado), "acima do potencial, perde aderência por ponto")
	var tudo := competicao.copia()
	tudo.instalar(PecaDesempenho.todas()["cambio_competicao"], MarcaPeca.todas()["rovere"])
	_conferir(is_equal_approx(tudo.perda_por_instabilidade(load("res://veiculos/dados/modelos/ricci_grillo.tres")), Montagem.PERDA_MAXIMA),
		"a perda tem teto")


func _aerodinamica() -> void:
	var hayate := HAYATE
	_conferir(is_zero_approx(Montagem.new().preparacao_para(hayate).pressao_kg()), "de fábrica, sem pressão aerodinâmica")
	var asa := Personalizacao.new()
	asa.pecas["aerofolio"] = "kaizen_hayate_asa_gt"
	var com_asa := Montagem.new().preparacao_para(hayate, asa)
	_conferir(is_equal_approx(com_asa.pressao_kg(), 60.0) and is_equal_approx(com_asa.arrasto_extra, 0.05), "a asa GT dá 60 kg atrás e 5% de arrasto")
	_conferir(is_zero_approx(com_asa.pressao_dianteira), "a asa só empurra a traseira")
	var bagageiro := Personalizacao.new()
	bagageiro.pecas["aerofolio"] = "lucienne_escapade_bicicletas"
	var escapade: ModeloCarro = load("res://veiculos/dados/modelos/lucienne_escapade.tres")
	var bicicletas := Montagem.new().preparacao_para(escapade, bagageiro)
	_conferir(is_zero_approx(bicicletas.pressao_kg()) and bicicletas.arrasto_extra > 0.0, "bicicletas no teto: só arrasto")
	_conferir(is_zero_approx(Montagem.new().preparacao_para(SABIA, asa).pressao_kg()), "a asa de outro carro não conta")
	var kit := _montar(hayate, {"aerodinamica": ["aerodinamica_competicao", "vento_sul"]})
	var com_kit := kit.preparacao_para(hayate, asa)
	_conferir(is_equal_approx(com_kit.pressao_kg(), 60.0 + (50.0 + 25.0) * 0.86), "defletor da Vento Sul rende 86%")
	kit.ajustes = {"asa": 1.0}
	var asa_alta := kit.preparacao_para(hayate, asa)
	_conferir(asa_alta.pressao_traseira > com_kit.pressao_traseira and asa_alta.arrasto_extra > com_kit.arrasto_extra, "mais ângulo na asa: mais pressão e mais arrasto")
	var fabrica_final := Montagem.new().preparacao_para(hayate).ajustada_para(hayate)
	_conferir(absf(fabrica_final.velocidade_final() - fabrica_final.velocidade_maxima) < 0.5, "de fábrica, o ar segura o carro na velocidade da ficha")
	var so_asa := Montagem.new().preparacao_para(hayate, asa).ajustada_para(hayate)
	_conferir(so_asa.velocidade_final() < fabrica_final.velocidade_final() - 1.0, "a asa tira velocidade final (%.1f km/h)" % (fabrica_final.velocidade_final() - so_asa.velocidade_final()))
	var esticado := _montar(hayate, {"limitador": ["limitador_competicao", "ohmberg"]})
	esticado.ajustes = {"relacao": 0.25}
	var sem_asa := esticado.preparacao_para(hayate).ajustada_para(hayate)
	var com_asa_final := esticado.preparacao_para(hayate, asa).ajustada_para(hayate)
	_conferir(com_asa_final.velocidade_final() < sem_asa.velocidade_final(), "com o corte esticado, o arrasto da asa tira velocidade final")


func _massa_girante() -> void:
	var fabrica := Montagem.new().preparacao_para(SABIA)
	_conferir(is_equal_approx(fabrica.fator_aceleracao(SABIA.massa), 1.0) and is_equal_approx(fabrica.fator_frenagem(SABIA.massa), 1.0),
		"de fábrica, a massa girante não muda nada")
	var leve: Montagem = load("res://testes/dados/sabia_leve.tres")
	var p := leve.preparacao_para(SABIA)
	_conferir(p.fator_aceleracao(SABIA.massa) > 1.0 and p.fator_frenagem(SABIA.massa) > 1.0, "rodas leves: acelera e freia melhor")
	var so_embreagem := _montar(SABIA, {"embreagem": ["embreagem_competicao", "rovere"]}).preparacao_para(SABIA)
	_conferir(so_embreagem.fator_aceleracao(SABIA.massa) > 1.0 and is_equal_approx(so_embreagem.fator_frenagem(SABIA.massa), 1.0),
		"embreagem e volante: só a aceleração")
	var aco := Personalizacao.new()
	aco.pecas["aros"] = "rali_branco"
	_conferir(Montagem.new().preparacao_para(SABIA, aco).fator_aceleracao(SABIA.massa) < 1.0, "aro de aço pesa mais que o de série")
	var liga := Personalizacao.new()
	liga.pecas["aros"] = "colmeia_bronze"
	_conferir(Montagem.new().preparacao_para(SABIA, liga).fator_aceleracao(SABIA.massa) > 1.0, "aro de liga pesa menos")


func _chassi() -> void:
	var fabrica := Montagem.new().preparacao_para(SABIA)
	_conferir(is_zero_approx(fabrica.travamento) and is_equal_approx(fabrica.aderencia_frente, 1.0) and is_equal_approx(fabrica.aderencia_tras, 1.0),
		"de fábrica: diferencial aberto e equilíbrio neutro")
	var alb := _montar(SABIA, {"autoblocante": ["autoblocante_competicao", "waldner"]})
	_conferir(is_equal_approx(alb.preparacao_para(SABIA).travamento, 0.7 * 1.06), "autoblocante da Waldner trava 74%")
	alb.ajustes = {"travamento": 1.0}
	_conferir(is_equal_approx(alb.preparacao_para(SABIA).travamento, 1.0), "o ajuste de travamento não passa de travado")
	var paralela := _montar(SABIA, {"autoblocante": ["autoblocante_rua", "paralela"]})
	_conferir(is_equal_approx(paralela.preparacao_para(SABIA).travamento, 0.3 * 0.75), "autoblocante paralelo trava menos")
	var barras := _montar(SABIA, {"barras": ["barras_competicao", "arceau"]})
	var com_barras := barras.preparacao_para(SABIA)
	_conferir(com_barras.aderencia > fabrica.aderencia and float(com_barras.aderencia_por_piso["terra"]) < float(fabrica.aderencia_por_piso["terra"]),
		"barras: curva melhor no asfalto, sofre na terra")
	barras.ajustes = {"barras": 1.0}
	var traseira_solta := barras.preparacao_para(SABIA)
	_conferir(traseira_solta.aderencia_tras < 1.0 and traseira_solta.aderencia_frente > 1.0, "equilíbrio para trás: a traseira agarra menos")
	var chassi: Montagem = load("res://testes/dados/sabia_chassi.tres")
	_conferir(chassi.preparacao_para(SABIA).travamento > 0.0, "montagem de teste do chassi tem autoblocante")


func _nitro() -> void:
	var fabrica := Montagem.new().preparacao_para(SABIA)
	_conferir(is_zero_approx(fabrica.nitro_potencia) and is_zero_approx(fabrica.nitro_duracao), "de fábrica: sem nitro")
	var rel := _montar(SABIA, {"nitro": ["nitro_competicao", "relampago"]})
	var p := rel.preparacao_para(SABIA)
	_conferir(is_equal_approx(p.nitro_potencia, 0.5 * 1.06) and is_equal_approx(p.nitro_duracao, 10.0 * 1.06), "Relâmpago: 53% por 10,6 s")
	var fog := _montar(SABIA, {"nitro": ["nitro_competicao", "foguete"]}).preparacao_para(SABIA)
	_conferir(fog.nitro_potencia < p.nitro_potencia and fog.nitro_duracao < p.nitro_duracao, "Foguete rende menos que a Relâmpago")
	rel.ajustes = {"vazao": 1.0}
	var forte := rel.preparacao_para(SABIA)
	_conferir(forte.nitro_potencia > p.nitro_potencia and forte.nitro_duracao < p.nitro_duracao, "vazão forte: mais força, garrafa mais curta")
	var sem_nitro := Montagem.new()
	sem_nitro.ajustes = {"vazao": 0.25}
	_conferir(is_zero_approx(sem_nitro.preparacao_para(SABIA).nitro_potencia), "vazão sem nitro não faz nada")
	_conferir(p.fator_corte_nitro() > 1.0 and is_equal_approx(fabrica.fator_corte_nitro(), 1.0), "com nitro, o corte passa da ficha")
	_conferir(rel.potencial_usado(SABIA) == 4, "nitro de competição consome 4 do potencial")


func _largada() -> void:
	var fabrica := Montagem.new().preparacao_para(SABIA)
	_conferir(is_zero_approx(fabrica.ganho_largada("asfalto")), "de fábrica: sem controle de largada")
	var ctrl := _montar(SABIA, {"controle_largada": ["controle_largada_competicao", "ohmberg"]})
	ctrl.ajustes = {"giro_largada": -0.5}
	var baixo := ctrl.preparacao_para(SABIA)
	_conferir(is_equal_approx(baixo.ganho_largada("asfalto"), Preparacao.GANHO_LARGADA * 1.07), "giro baixo: ganho cheio no asfalto")
	_conferir(is_zero_approx(baixo.ganho_largada("terra")), "giro baixo: nada na terra")
	ctrl.ajustes = {"giro_largada": 0.5}
	var alto := ctrl.preparacao_para(SABIA)
	_conferir(alto.ganho_largada("terra") > alto.ganho_largada("asfalto"), "giro alto: melhor na terra")
	_conferir(Ajustes.amplitude("giro_largada", ctrl, SABIA) == 1.0, "o controle de largada abre o giro todo")


func _turbo_e_peso() -> void:
	var fabrica := Montagem.new().preparacao_para(SABIA).ajustada_para(SABIA)
	_conferir(is_zero_approx(fabrica.ganho_turbo) and is_equal_approx(fabrica.massa, SABIA.massa), "de fábrica: sem turbo e com a massa do modelo")
	var turbo := _montar(SABIA, {"sobrealimentacao": ["sobrealimentacao_competicao", "rovere"], "ignicao": ["ignicao_competicao", "ohmberg"]})
	var t := turbo.preparacao_para(SABIA).ajustada_para(SABIA)
	_conferir(is_equal_approx(t.ganho_turbo, 0.4 * 1.1) and is_equal_approx(t.atraso_turbo, 2.0 / 1.1), "turbo da Rovere: 44%, enche em 1,8 s")
	_conferir(t.velocidade_final() > fabrica.velocidade_final() + 1.0, "turbo cheio passa da velocidade da ficha, até o corte")
	turbo.instalar(PecaDesempenho.todas()["limitador_competicao"], MarcaPeca.todas()["ohmberg"])
	_conferir(turbo.preparacao_para(SABIA).ajustada_para(SABIA).velocidade_final() > t.velocidade_final() + 3.0, "com limitador, o turbo vai mais longe")
	var sem_eletronica := _montar(SABIA, {"sobrealimentacao": ["sobrealimentacao_competicao", "rovere"]}).preparacao_para(SABIA)
	_conferir(is_equal_approx(sem_eletronica.ganho_turbo, 0.4 * 1.1 * PecaDesempenho.FRACAO_SEM_ELETRONICA) and sem_eletronica.atraso_turbo > t.atraso_turbo,
		"sem eletrônica, o turbo rende menos e demora mais")
	var compressor := _montar(SABIA, {"sobrealimentacao": ["sobrealimentacao_compressor", "dustbowl"], "ignicao": ["ignicao_esportiva", "tengu"]}).preparacao_para(SABIA)
	_conferir(compressor.ganho_turbo > 0.0 and is_zero_approx(compressor.atraso_turbo), "compressor: força na hora")
	var leve := _montar(SABIA, {"alivio": ["alivio_competicao", "corsini"]}).preparacao_para(SABIA).ajustada_para(SABIA)
	_conferir(is_equal_approx(leve.massa, SABIA.massa * (1.0 - 0.12 * 1.06)), "alívio de competição da Corsini: 12,7% mais leve")


## Montagem com {categoria: [id da peça, id da marca]}.
func _montar(_modelo: ModeloCarro, itens: Dictionary) -> Montagem:
	var m := Montagem.new()
	for cat: String in itens:
		m.pecas[cat] = {"peca": itens[cat][0], "marca": itens[cat][1]}
	return m


## Um caminhão diesel de teste (o Sabiá com outro tipo e outra alimentação).
func _caminhao_diesel() -> ModeloCarro:
	var m := SABIA.duplicate() as ModeloCarro
	m.tipo = ModeloCarro.Tipo.CAMINHAO
	m.alimentacao = ModeloCarro.Alimentacao.DIESEL
	return m


func _diesel_e_caminhao() -> void:
	var caminhao := _caminhao_diesel()
	var todas := PecaDesempenho.todas()
	var servem_no_caminhao := ["bomba_injetora_rua", "bomba_injetora_competicao", "escape_competicao",
		"sobrealimentacao_esportiva", "autoblocante_rua", "pneu_rua", "pneu_misto", "pneu_semi_slick",
		"aerodinamica_caminhao_rua", "alivio_rua", "limitador_rua"]
	for id_peca: String in servem_no_caminhao:
		_conferir((todas[id_peca] as PecaDesempenho).serve_em(caminhao), "%s serve no caminhão diesel" % id_peca)
	var so_de_carro := ["ignicao_rua", "modulo_rua", "nitro_rua", "controle_largada_competicao",
		"freio_de_mao_rua", "pneu_drift", "pneu_esportivo", "aerodinamica_rua", "sobrealimentacao_compressor"]
	for id_peca: String in so_de_carro:
		_conferir(not (todas[id_peca] as PecaDesempenho).serve_em(caminhao), "%s não serve no caminhão diesel" % id_peca)
		_conferir((todas[id_peca] as PecaDesempenho).serve_em(HAYATE if id_peca == "modulo_rua" else SABIA), "%s continua servindo num carro" % id_peca)
	for id_peca: String in ["bomba_injetora_rua", "aerodinamica_caminhao_rua"]:
		_conferir(not (todas[id_peca] as PecaDesempenho).serve_em(SABIA), "%s não serve no Sabiá" % id_peca)

	# A bomba injetora destrava o motor do diesel, como a ignição no carburado.
	var ganho := 0.07 * 1.10 # admissão de competição, Rovere
	var sem := _montar(caminhao, {"admissao": ["admissao_competicao", "rovere"]}).preparacao_para(caminhao).forca_motor
	_conferir(is_equal_approx(sem, Preparacao.FORCA_REFERENCIA * (1.0 + ganho * PecaDesempenho.FRACAO_SEM_ELETRONICA)),
		"admissão de competição sem bomba rende só parte")
	var com := _montar(caminhao, {"admissao": ["admissao_competicao", "rovere"], "bomba_injetora": ["bomba_injetora_competicao", "sertao_diesel"]})
	_conferir(com.nivel_eletronica(caminhao) == 3, "bomba de competição vale no diesel")
	var sertao := MarcaPeca.todas()["sertao_diesel"] as MarcaPeca
	_conferir(is_equal_approx(com.preparacao_para(caminhao).forca_motor, Preparacao.FORCA_REFERENCIA * (1.0 + ganho) * (1.0 + 0.03 * sertao.rendimento)),
		"com a bomba no nível, a admissão rende tudo")
	var ignicao := _montar(caminhao, {"ignicao": ["ignicao_competicao", "faisca"]})
	_conferir(ignicao.nivel_eletronica(caminhao) == 0 and is_equal_approx(ignicao.preparacao_para(caminhao).forca_motor, Preparacao.FORCA_REFERENCIA),
		"ignição num diesel é ignorada")

	# A aerodinâmica de caminhão tira arrasto: a final cresce.
	var fabrica := Montagem.new().preparacao_para(caminhao).ajustada_para(caminhao)
	var aero := _montar(caminhao, {"aerodinamica": ["aerodinamica_caminhao_competicao", "corsini"]}).preparacao_para(caminhao).ajustada_para(caminhao)
	_conferir(is_equal_approx(aero.arrasto_extra, -0.14) and is_zero_approx(aero.pressao_traseira), "carenagem: -14% de arrasto, sem pressão")
	_conferir(aero.velocidade_final() > fabrica.velocidade_final(), "com a carenagem, a final cresce (%.0f contra %.0f km/h)" % [aero.velocidade_final(), fabrica.velocidade_final()])
	_conferir(sertao.fabrica("bomba_injetora") and sertao.faixa == MarcaPeca.Faixa.ECONOMICA, "Sertão Diesel: bomba injetora, econômica")


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
