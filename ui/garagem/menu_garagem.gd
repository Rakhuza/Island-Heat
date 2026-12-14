class_name MenuGaragem
extends Control
## Menu da garagem: escolher o carro, a pintura, as peças de estilo
## (aerofólio, aros, faróis, lanternas), as peças de desempenho (uma linha por
## categoria de PecaDesempenho) e os ajustes (uma linha por ajuste de Ajustes,
## com id "ajuste:<nome>"). As linhas rolam: só VISIVEIS aparecem de cada vez.
## O detalhe mostra a ficha do carro antes e depois da peça ou do ajuste.
##
## Carro, pintura e peças de estilo mudam na hora, a cada seta. Nas peças de
## desempenho, as setas só escolhem a opção (peça e marca) e Enter instala:
## assim, quando as peças custarem dinheiro, ninguém compra o que só passou
## olhando. A peça que sai vai para o estoque da garagem. Os ajustes mudam na
## hora, até onde a peça que os destrava deixa.
##
## Contrato:
##   recebe   abrir(garagem, paleta);
##   oferece  os sinais carro_escolhido(indice), pintura_escolhida(cor),
##            peca_escolhida(categoria, id),
##            desempenho_escolhido(categoria, id_peca, id_marca),
##            ajuste_escolhido(ajuste, valor) e fechado.
## Não mexe no carro nem na garagem: quem escuta os sinais (main.gd) aplica, e
## o menu só lê a GaragemJogador para mostrar o estado.
## Cor transparente em pintura_escolhida = cor de fábrica; id vazio em
## peca_escolhida ou desempenho_escolhido = peça de fábrica.

signal carro_escolhido(indice: int)
signal pintura_escolhida(cor: Color)
signal peca_escolhida(categoria: String, id_peca: String)
signal desempenho_escolhido(categoria: String, id_peca: String, id_marca: String)
signal ajuste_escolhido(ajuste: String, valor: float)
signal fechado

## Linhas de cima: carro, pintura e as categorias de PecaVisual. Depois delas
## vêm as categorias de PecaDesempenho e os ajustes ("ajuste:altura", …).
const LINHAS_ESTILO := ["carro", "pintura", "aerofolio", "aros", "farois", "lanternas"]
const NOMES_LINHAS := {
	"carro": "Carro",
	"pintura": "Pintura",
}
## Quantas linhas cabem na tela de uma vez.
const VISIVEIS := 7
const LARGURA := 640.0
const COLUNA_VALOR := 236.0
const ALTURA_LINHA := 40.0
const TOPO_LINHAS := 74.0
const COR_SELECIONADA := Color(1.0, 0.85, 0.35)
const COR_NORMAL := Color(0.85, 0.85, 0.85)
const COR_APAGADA := Color(0.5, 0.5, 0.5)
const COR_DESEMPENHO := Color(0.6, 0.85, 1.0)
const COR_AJUSTE := Color(0.65, 1.0, 0.7)
const PREFIXO_AJUSTE := "ajuste:"

var garagem: GaragemJogador
var paleta: PaletaPintura
## Todas as linhas, de cima para baixo.
var linhas: Array[String] = []

var _linha := 0
## Primeira linha que aparece na tela.
var _primeira := 0
## -1 = cor de fábrica; 0.. = índice na paleta.
var _indice_cor := -1
## Opção escolhida (ainda não instalada) em cada categoria de desempenho:
## categoria -> índice em GaragemJogador.opcoes_desempenho() (-1 = de fábrica).
var _candidatos: Dictionary = {}
var _valores: Array[Label] = []
var _titulos: Array[Label] = []
var _amostra: ColorRect
var _descricao: Label
var _seta_cima: Label
var _seta_baixo: Label


func _init() -> void:
	linhas.assign(LINHAS_ESTILO)
	for cat: String in PecaDesempenho.CATEGORIAS:
		linhas.append(cat)
	for ajuste: String in Ajustes.ORDEM:
		linhas.append(PREFIXO_AJUSTE + ajuste)


func _ready() -> void:
	visible = false
	# Abaixo do relógio do HUD e acima da ajuda de controles.
	position = Vector2(1600.0 - LARGURA - 30.0, 130)
	var altura_painel := TOPO_LINHAS + VISIVEIS * ALTURA_LINHA + 270.0
	var fundo := Panel.new()
	fundo.size = Vector2(LARGURA, altura_painel)
	var estilo := StyleBoxFlat.new()
	estilo.bg_color = Color(0.05, 0.05, 0.07, 0.82)
	estilo.border_color = Color(1.0, 0.85, 0.35, 0.6)
	estilo.set_border_width_all(2)
	estilo.set_corner_radius_all(6)
	fundo.add_theme_stylebox_override("panel", estilo)
	add_child(fundo)
	_texto("GARAGEM", 28, Vector2(24, 14), COR_SELECIONADA)
	_seta_cima = _texto("▲", 16, Vector2(LARGURA - 40, TOPO_LINHAS - 22), COR_NORMAL)
	_seta_baixo = _texto("▼", 16, Vector2(LARGURA - 40, TOPO_LINHAS + VISIVEIS * ALTURA_LINHA - 6), COR_NORMAL)
	for i in VISIVEIS:
		var y := TOPO_LINHAS + i * ALTURA_LINHA
		_titulos.append(_texto("", 18, Vector2(24, y), COR_NORMAL))
		var valor := _texto("", 18, Vector2(COLUNA_VALOR, y), COR_NORMAL)
		# Texto longo é cortado na borda do painel, em vez de vazar.
		valor.clip_text = true
		valor.size = Vector2(LARGURA - COLUNA_VALOR - 16.0, ALTURA_LINHA)
		_valores.append(valor)
	_amostra = ColorRect.new()
	_amostra.size = Vector2(24, 24)
	add_child(_amostra)
	var y_desc := TOPO_LINHAS + VISIVEIS * ALTURA_LINHA + 14.0
	_descricao = _texto("", 16, Vector2(24, y_desc), Color(0.8, 0.8, 0.8))
	_descricao.custom_minimum_size = Vector2(LARGURA - 48.0, 0)
	_descricao.autowrap_mode = TextServer.AUTOWRAP_WORD
	var ajuda := _texto("↑↓ escolher   ←→ mudar   Enter: instalar peça de desempenho   Esc: sair\nControle: direcional, A instala, B sai   • = escolhida, ainda não instalada", 14,
		Vector2(24, altura_painel - 56), Color(0.7, 0.7, 0.7))
	ajuda.custom_minimum_size = Vector2(LARGURA - 48.0, 0)


func abrir(nova_garagem: GaragemJogador, nova_paleta: PaletaPintura) -> void:
	garagem = nova_garagem
	paleta = nova_paleta
	_linha = 0
	_primeira = 0
	_candidatos.clear()
	_sincronizar_cor()
	visible = true
	_atualizar()


func fechar() -> void:
	if not visible:
		return
	visible = false
	fechado.emit()


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	if event.is_action_pressed("ui_up"):
		_linha = posmod(_linha - 1, linhas.size())
	elif event.is_action_pressed("ui_down"):
		_linha = posmod(_linha + 1, linhas.size())
	elif event.is_action_pressed("ui_left"):
		_mudar(-1)
	elif event.is_action_pressed("ui_right"):
		_mudar(1)
	elif event.is_action_pressed("ui_accept") and _e_desempenho(linhas[_linha]):
		_instalar_candidato(linhas[_linha])
	elif event.is_action_pressed("ui_accept") or event.is_action_pressed("ui_cancel") \
			or event.is_action_pressed("menu_garagem"):
		get_viewport().set_input_as_handled()
		fechar()
		return
	else:
		# Enquanto o menu está aberto, nenhuma outra tecla chega ao jogo.
		if event is InputEventKey or event is InputEventJoypadButton:
			get_viewport().set_input_as_handled()
		return
	get_viewport().set_input_as_handled()
	_atualizar()


## Muda o valor da linha selecionada (-1 = anterior, 1 = próximo).
func _mudar(passo: int) -> void:
	var linha: String = linhas[_linha]
	if _e_ajuste(linha):
		var ajuste := _ajuste(linha)
		var modelo := garagem.modelo_atual()
		if not Ajustes.disponivel(ajuste, modelo):
			return
		var a := Ajustes.amplitude(ajuste, garagem.montagem_atual(), modelo)
		var atual := Ajustes.valor(ajuste, garagem.montagem_atual(), modelo)
		var novo := clampf(atual + passo * Ajustes.PASSO, -a, a)
		if not is_equal_approx(novo, atual):
			ajuste_escolhido.emit(ajuste, novo)
		return
	if _e_desempenho(linha):
		var n := garagem.opcoes_desempenho(linha).size()
		if n > 0:
			# -1 (fábrica), 0, 1, ... e volta. Só escolhe: Enter instala.
			_candidatos[linha] = posmod(_candidato(linha) + 1 + passo, n + 1) - 1
		return
	match linha:
		"carro":
			# Quem escuta escolhe o carro na garagem; depois o menu lê de volta.
			carro_escolhido.emit(posmod(garagem.indice + passo, garagem.modelos.size()))
			_sincronizar_cor()
			_candidatos.clear()
		"pintura":
			# -1 (fábrica), 0, 1, ... tamanho-1, e volta.
			_indice_cor = posmod(_indice_cor + 1 + passo, paleta.tamanho() + 1) - 1
			pintura_escolhida.emit(_cor_escolhida())
		_:
			var opcoes := garagem.pecas_compativeis(linha)
			if opcoes.is_empty():
				return
			# -1 (fábrica), 0, 1, ... e volta.
			var atual := _indice_peca(linha, opcoes)
			var novo := posmod(atual + 1 + passo, opcoes.size() + 1) - 1
			peca_escolhida.emit(linha, "" if novo < 0 else opcoes[novo].id())


func _instalar_candidato(categoria: String) -> void:
	var i := _candidato(categoria)
	if i == _indice_instalado(categoria):
		return
	if i < 0:
		desempenho_escolhido.emit(categoria, "", "")
	else:
		var opcao: Dictionary = garagem.opcoes_desempenho(categoria)[i]
		desempenho_escolhido.emit(categoria, (opcao["peca"] as PecaDesempenho).id(), (opcao["marca"] as MarcaPeca).id())


func _e_desempenho(linha: String) -> bool:
	return linha in PecaDesempenho.CATEGORIAS


func _e_ajuste(linha: String) -> bool:
	return linha.begins_with(PREFIXO_AJUSTE)


func _ajuste(linha: String) -> String:
	return linha.substr(PREFIXO_AJUSTE.length())


## Opção escolhida na categoria; sem escolha, a instalada.
func _candidato(categoria: String) -> int:
	return int(_candidatos.get(categoria, _indice_instalado(categoria)))


## Posição da peça instalada entre as opções (-1 = de fábrica).
func _indice_instalado(categoria: String) -> int:
	var item: Variant = garagem.montagem_atual().pecas.get(categoria, {})
	if not item is Dictionary:
		return -1
	var opcoes := garagem.opcoes_desempenho(categoria)
	for i in opcoes.size():
		if (opcoes[i]["peca"] as PecaDesempenho).id() == str(item.get("peca", "")) \
				and (opcoes[i]["marca"] as MarcaPeca).id() == str(item.get("marca", "")):
			return i
	return -1


func _cor_escolhida() -> Color:
	return Color(0, 0, 0, 0) if _indice_cor < 0 else paleta.cores[_indice_cor]


## Acerta o índice da cor com a pintura salva do carro em uso.
func _sincronizar_cor() -> void:
	var p := garagem.personalizacao_atual()
	_indice_cor = paleta.indice_de(p.cor_pintura) if p.tem_pintura() else -1


## Posição da peça de estilo instalada entre as opções (-1 = de fábrica).
func _indice_peca(categoria: String, opcoes: Array[PecaVisual]) -> int:
	var id_peca := garagem.personalizacao_atual().peca(categoria)
	for i in opcoes.size():
		if opcoes[i].id() == id_peca:
			return i
	return -1


func _valor(linha: String) -> String:
	if _e_ajuste(linha):
		return _barra(_ajuste(linha))
	if _e_desempenho(linha):
		var i := _candidato(linha)
		if i < 0:
			return "De fábrica"
		# Nível (ou composto, nos pneus) e marca; o nome da peça fica no detalhe.
		var opcao: Dictionary = garagem.opcoes_desempenho(linha)[i]
		var p: PecaDesempenho = opcao["peca"]
		var tipo := p.composto.nome if p.composto != null else p.nome_nivel()
		return "%s · %s" % [tipo, (opcao["marca"] as MarcaPeca).nome]
	match linha:
		"carro":
			return garagem.modelo_atual().nome_com_ano()
		"pintura":
			return "De fábrica" if _indice_cor < 0 else paleta.nomes[_indice_cor]
		_:
			var opcoes := garagem.pecas_compativeis(linha)
			if opcoes.is_empty():
				return "—"
			var i := _indice_peca(linha, opcoes)
			return "De fábrica" if i < 0 else opcoes[i].nome


func _vazia(linha: String) -> bool:
	if linha in ["carro", "pintura"]:
		return false
	if _e_ajuste(linha):
		return not Ajustes.disponivel(_ajuste(linha), garagem.modelo_atual())
	if _e_desempenho(linha):
		return garagem.opcoes_desempenho(linha).is_empty()
	return garagem.pecas_compativeis(linha).is_empty()


func _atualizar() -> void:
	# Rola para a linha selecionada ficar à vista.
	_primeira = clampi(_primeira, _linha - VISIVEIS + 1, _linha)
	_primeira = clampi(_primeira, 0, maxi(linhas.size() - VISIVEIS, 0))
	_seta_cima.visible = _primeira > 0
	_seta_baixo.visible = _primeira + VISIVEIS < linhas.size()
	var modelo := garagem.modelo_atual()
	_amostra.visible = false
	for slot in VISIVEIS:
		var i := _primeira + slot
		if i >= linhas.size():
			_titulos[slot].text = ""
			_valores[slot].text = ""
			continue
		var linha: String = linhas[i]
		var sel := i == _linha
		var vazia := _vazia(linha)
		var texto := _valor(linha)
		if _e_desempenho(linha) and _candidato(linha) != _indice_instalado(linha):
			texto += "  •"
		_titulos[slot].text = _nome_linha(linha)
		_valores[slot].text = ("◀  %s  ▶" if sel and not vazia else "%s") % texto
		var base := COR_DESEMPENHO if _e_desempenho(linha) else (COR_AJUSTE if _e_ajuste(linha) else COR_NORMAL)
		var cor := COR_SELECIONADA if sel else (COR_APAGADA if vazia else base)
		_valores[slot].modulate = cor
		_titulos[slot].modulate = cor
		if linha == "pintura":
			_amostra.visible = true
			_amostra.position = Vector2(LARGURA - 52.0, TOPO_LINHAS + slot * ALTURA_LINHA + 3)
	_amostra.color = modelo.cor if _indice_cor < 0 else paleta.cores[_indice_cor]
	_descricao.text = _detalhe(linhas[_linha])


func _detalhe(linha: String) -> String:
	var modelo := garagem.modelo_atual()
	if _e_ajuste(linha):
		return _detalhe_ajuste(_ajuste(linha))
	if _e_desempenho(linha):
		return _detalhe_desempenho(linha)
	match linha:
		"carro", "pintura":
			return "%s\n%d cv · %d kg · %d km/h · tração %s · %s · pneu %s\n%s" % [modelo.descricao,
				roundi(modelo.potencia), roundi(modelo.massa), roundi(modelo.velocidade_maxima),
				modelo.nome_tracao(), modelo.nome_alimentacao(), modelo.nome_pneu().to_lower(),
				_potencial(garagem.montagem_atual(), garagem.montagem_atual())]
		_:
			var n := garagem.pecas_compativeis(linha).size()
			var texto := "%d opções para o %s, além da de fábrica." % [n, modelo.nome_completo()]
			if linha == "aros":
				var aro := PecaVisual.buscar(PecaVisual.todas(), "aros", garagem.personalizacao_atual().peca("aros"))
				texto += " Os aros contam na massa girante: roda mais leve acelera e freia melhor."
				if aro == null:
					return texto + "\nDe fábrica: o peso de série."
				var diferenca := roundi((aro.peso_roda - 1.0) * 100.0)
				return texto + "\n%s: %s%d%% de peso em relação à roda de série." % [aro.nome, "+" if diferenca > 0 else "", diferenca]
			if linha != "aerofolio":
				return texto + " Só muda a aparência."
			var peca := PecaVisual.buscar(PecaVisual.todas(), "aerofolio", garagem.personalizacao_atual().peca("aerofolio"))
			texto += " A peça da linha Aerofólio conta na física: asas e kits dão pressão, o que fica para fora do carro dá arrasto, e no caminhão o defletor e a lona tiram arrasto."
			if peca == null or not peca.tem_aero():
				return texto + "\nA de agora não muda nada na física."
			return texto + "\n%s: pressão a 150 km/h de %d kg na frente e %d kg atrás · arrasto %s%d%%." % [
				peca.nome, roundi(peca.pressao_dianteira_kg), roundi(peca.pressao_traseira_kg),
				"+" if peca.arrasto >= 0.0 else "", roundi(peca.arrasto * 100.0)]


func _detalhe_desempenho(categoria: String) -> String:
	var opcoes := garagem.opcoes_desempenho(categoria)
	if opcoes.is_empty():
		return "Nenhuma peça desta categoria serve no %s." % garagem.modelo_atual().nome_completo()
	var i := _candidato(categoria)
	var instalada := i == _indice_instalado(categoria)
	# A ficha com a opção escolhida, contra a montagem de agora.
	var depois := garagem.montagem_atual().copia()
	if i < 0:
		depois.remover(categoria)
	else:
		depois.instalar(opcoes[i]["peca"], opcoes[i]["marca"])
	var ficha := _comparar(garagem.montagem_atual(), depois)
	var potencial := _potencial(garagem.montagem_atual(), depois)
	if i < 0:
		var acao := "Instalada." if instalada else "Enter: voltar à de fábrica (a que sai vai para o estoque)."
		return "Peça de fábrica. %s\n%s\n%s" % [acao, ficha, potencial]
	var opcao: Dictionary = opcoes[i]
	var p: PecaDesempenho = opcao["peca"]
	var m: MarcaPeca = opcao["marca"]
	var situacao := ""
	var modelo := garagem.modelo_atual()
	if categoria in PecaDesempenho.CATEGORIAS_DESTRAVADAS and p.nivel >= 2 \
			and p.nivel > garagem.montagem_atual().nivel_eletronica(modelo):
		var eletronica: String = {
			ModeloCarro.Alimentacao.CARBURADOR: "ignição",
			ModeloCarro.Alimentacao.INJECAO: "módulo",
			ModeloCarro.Alimentacao.DIESEL: "bomba injetora",
		}.get(modelo.alimentacao, "eletrônica")
		situacao = "Sem %s do mesmo nível, rende só %d%% do ganho. " % [eletronica, roundi(PecaDesempenho.FRACAO_SEM_ELETRONICA * 100.0)]
	if instalada:
		situacao += "Instalada."
	else:
		situacao += "No estoque. Enter instala." if garagem.no_estoque(p.id(), m.id()) else "Enter instala."
	return "%s (%s). %s\n%s, %s: rende %d%% · %s · consome %d de potencial\n%s\n%s · %s" % [
		p.nome, p.nome_nivel(), p.descricao, m.nome, m.nome_faixa().to_lower(), roundi(m.rendimento * 100.0),
		Formato.dinheiro(p.preco_com(m)), p.potencial, ficha, potencial, situacao]


func _detalhe_ajuste(ajuste: String) -> String:
	var modelo := garagem.modelo_atual()
	if not Ajustes.disponivel(ajuste, modelo):
		return "%s: o %s não tem este ajuste. %s" % [Ajustes.nome(ajuste), modelo.nome_completo(), Ajustes.DADOS[ajuste]["descricao"]]
	var montagem := garagem.montagem_atual()
	var categoria: String = Ajustes.DADOS[ajuste]["peca"]
	var peca := montagem.peca_valida(categoria, modelo)
	var nome_peca: String = PecaDesempenho.NOMES_CATEGORIAS.get(categoria, categoria).to_lower()
	var faixa := "Faixa de fábrica, estreita: peças de %s alargam." % nome_peca
	if categoria not in PecaDesempenho.CATEGORIAS:
		faixa = "Faixa de fábrica, estreita: a peça que alarga (%s) entra na segunda leva." % nome_peca
	elif peca != null:
		faixa = "Faixa alargada pela peça de %s (%s)." % [nome_peca, peca.nome_nivel()]
	var sem := montagem.copia()
	sem.ajustes.erase(ajuste)
	return "%s\n%s\nFábrica → agora: %s" % [Ajustes.DADOS[ajuste]["descricao"], faixa, _comparar(sem, montagem)]


## Barra do ajuste: só as posições que a peça deixa alcançar, com ● na atual.
func _barra(ajuste: String) -> String:
	var modelo := garagem.modelo_atual()
	if not Ajustes.disponivel(ajuste, modelo):
		return "—"
	var a := Ajustes.amplitude(ajuste, garagem.montagem_atual(), modelo)
	var v := Ajustes.valor(ajuste, garagem.montagem_atual(), modelo)
	var marcas := ""
	var posicao := -a
	while posicao <= a + 0.001:
		marcas += "●" if is_equal_approx(posicao, v) else "·"
		posicao += Ajustes.PASSO
	return "%s %s %s" % [Ajustes.DADOS[ajuste]["menos"], marcas, Ajustes.DADOS[ajuste]["mais"]]


## Potencial usado de quanto o carro aguenta, antes e depois; avisa se passa.
func _potencial(antes: Montagem, depois: Montagem) -> String:
	var modelo := garagem.modelo_atual()
	var usado_antes := antes.potencial_usado(modelo)
	var usado_depois := depois.potencial_usado(modelo)
	var texto := "Potencial %d de %d" % [usado_depois, modelo.potencial]
	if usado_antes != usado_depois:
		texto = "Potencial %d → %d de %d" % [usado_antes, usado_depois, modelo.potencial]
	if depois.excesso_de_potencial(modelo) > 0:
		texto += " (acima: instável, %d%% menos aderência)" % roundi(depois.perda_por_instabilidade(modelo) * 100.0)
	return texto


## A ficha do carro com uma montagem e com a outra: o que muda aparece com →.
func _comparar(antes: Montagem, depois: Montagem) -> String:
	var modelo := garagem.modelo_atual()
	var visual := garagem.personalizacao_atual()
	var a := antes.preparacao_para(modelo, visual).ajustada_para(modelo).resumo()
	var d := depois.preparacao_para(modelo, visual).ajustada_para(modelo).resumo()
	var itens: Array[String] = []
	itens.append(_item("Potência", a["potencia"], d["potencia"], 0, " cv"))
	if a["turbo"] > 0.0 or d["turbo"] > 0.0:
		itens.append(_item("Turbo", a["turbo"] * 100.0, d["turbo"] * 100.0, 0, "%"))
		if a["atraso_turbo"] > 0.0 or d["atraso_turbo"] > 0.0:
			itens.append(_item("Enche em", a["atraso_turbo"], d["atraso_turbo"], 1, " s"))
	if absf(a["massa"] - modelo.massa) > 0.5 or absf(d["massa"] - modelo.massa) > 0.5:
		itens.append(_item("Massa", a["massa"], d["massa"], 0, " kg"))
	itens.append(_item("Final", a["velocidade"], d["velocidade"], 0, " km/h"))
	itens.append(_item("Asfalto", a["asfalto"], d["asfalto"], 2, ""))
	itens.append(_item("Terra", a["terra"], d["terra"], 2, ""))
	itens.append(_item("Freio", a["freio"], d["freio"], 2, ""))
	if a["aero"] > 0.5 or d["aero"] > 0.5:
		itens.append(_item("Pressão", a["aero"], d["aero"], 0, " kg"))
	if a["travamento"] > 0.005 or d["travamento"] > 0.005:
		itens.append(_item("Autoblocante", a["travamento"] * 100.0, d["travamento"] * 100.0, 0, "%"))
	if absf(a["equilibrio"] - 1.0) > 0.001 or absf(d["equilibrio"] - 1.0) > 0.001:
		itens.append(_item("Frente/trás", a["equilibrio"], d["equilibrio"], 2, ""))
	if a["controle_largada"] > 0.0 or d["controle_largada"] > 0.0:
		itens.append(_item("Largada (asfalto)", a["largada_asfalto"] * 100.0, d["largada_asfalto"] * 100.0, 1, "%"))
		itens.append(_item("Largada (terra)", a["largada_terra"] * 100.0, d["largada_terra"] * 100.0, 1, "%"))
	if a["nitro"] > 0.0 or d["nitro"] > 0.0:
		itens.append(_item("Nitro", a["nitro"] * 100.0, d["nitro"] * 100.0, 0, "%"))
		itens.append(_item("Garrafa", a["nitro_duracao"], d["nitro_duracao"], 1, " s"))
	var girante_fabrica := Preparacao.MASSA_ROTATIVA_RODAS + Preparacao.MASSA_ROTATIVA_MOTOR
	if absf(a["girante"] - girante_fabrica) > 0.5 or absf(d["girante"] - girante_fabrica) > 0.5:
		itens.append(_item("Massa girante", a["girante"], d["girante"], 0, " kg"))
	return " · ".join(itens)


func _item(rotulo: String, antes: float, depois: float, casas: int, unidade: String) -> String:
	if absf(antes - depois) < pow(10.0, -casas) * 0.5:
		return "%s %s%s" % [rotulo, Formato.decimal(antes, casas), unidade]
	return "%s %s → %s%s" % [rotulo, Formato.decimal(antes, casas), Formato.decimal(depois, casas), unidade]


func _nome_linha(linha: String) -> String:
	if NOMES_LINHAS.has(linha):
		return NOMES_LINHAS[linha]
	if _e_ajuste(linha):
		return Ajustes.nome(_ajuste(linha))
	return PecaVisual.NOMES_CATEGORIAS.get(linha, PecaDesempenho.NOMES_CATEGORIAS.get(linha, linha))


func _texto(texto: String, tamanho: int, pos: Vector2, cor: Color) -> Label:
	var l := Label.new()
	l.text = texto
	l.position = pos
	l.add_theme_font_size_override("font_size", tamanho)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 4)
	l.modulate = cor
	add_child(l)
	return l
