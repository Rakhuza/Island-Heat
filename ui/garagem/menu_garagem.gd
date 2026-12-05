class_name MenuGaragem
extends Control
## Menu da garagem: escolher o carro, a pintura, as peças de estilo
## (aerofólio, aros, faróis, lanternas) e a preparação. Cada mudança vale na
## hora (o carro na frente da câmera já aparece trocado).
##
## Contrato:
##   recebe   abrir(garagem, paleta, preparacoes, indice_prep);
##   oferece  os sinais carro_escolhido(indice), pintura_escolhida(cor),
##            peca_escolhida(categoria, id), preparacao_escolhida(indice) e
##            fechado.
## Não mexe no carro nem na garagem: quem escuta os sinais (main.gd) aplica, e
## o menu só lê a GaragemJogador para mostrar o estado.
## Cor transparente em pintura_escolhida = cor de fábrica; id vazio em
## peca_escolhida = peça de fábrica.

signal carro_escolhido(indice: int)
signal pintura_escolhida(cor: Color)
signal peca_escolhida(categoria: String, id_peca: String)
signal preparacao_escolhida(indice: int)
signal fechado

## Linhas do menu, de cima para baixo. As do meio são as categorias de PecaVisual.
const LINHAS := ["carro", "pintura", "aerofolio", "aros", "farois", "lanternas", "preparacao"]
const NOMES_LINHAS := {
	"carro": "Carro",
	"pintura": "Pintura",
	"preparacao": "Preparação",
}
const ALTURA_LINHA := 46.0
const TOPO_LINHAS := 74.0
const COR_SELECIONADA := Color(1.0, 0.85, 0.35)
const COR_NORMAL := Color(0.85, 0.85, 0.85)
const COR_APAGADA := Color(0.5, 0.5, 0.5)

var garagem: GaragemJogador
var paleta: PaletaPintura
var preparacoes: Array[Preparacao] = []

var _linha := 0
var _indice_prep := 0
## -1 = cor de fábrica; 0.. = índice na paleta.
var _indice_cor := -1
var _valores: Array[Label] = []
var _titulos: Array[Label] = []
var _amostra: ColorRect
var _descricao: Label


func _ready() -> void:
	visible = false
	position = Vector2(1080, 120)
	var altura_painel := TOPO_LINHAS + LINHAS.size() * ALTURA_LINHA + 210.0
	var fundo := Panel.new()
	fundo.size = Vector2(500, altura_painel)
	var estilo := StyleBoxFlat.new()
	estilo.bg_color = Color(0.05, 0.05, 0.07, 0.82)
	estilo.border_color = Color(1.0, 0.85, 0.35, 0.6)
	estilo.set_border_width_all(2)
	estilo.set_corner_radius_all(6)
	fundo.add_theme_stylebox_override("panel", estilo)
	add_child(fundo)
	_texto("GARAGEM", 28, Vector2(24, 14), COR_SELECIONADA)
	for i in LINHAS.size():
		var y := TOPO_LINHAS + i * ALTURA_LINHA
		_titulos.append(_texto(_nome_linha(LINHAS[i]), 21, Vector2(24, y), COR_NORMAL))
		_valores.append(_texto("", 21, Vector2(170, y), COR_NORMAL))
	_amostra = ColorRect.new()
	_amostra.size = Vector2(24, 24)
	_amostra.position = Vector2(448, TOPO_LINHAS + LINHAS.find("pintura") * ALTURA_LINHA + 3)
	add_child(_amostra)
	var y_desc := TOPO_LINHAS + LINHAS.size() * ALTURA_LINHA + 10.0
	_descricao = _texto("", 17, Vector2(24, y_desc), Color(0.8, 0.8, 0.8))
	_descricao.custom_minimum_size = Vector2(452, 0)
	_descricao.autowrap_mode = TextServer.AUTOWRAP_WORD
	var ajuda := _texto("↑↓ escolher   ←→ mudar   Enter ou Esc: sair\nControle: direcional, A ou B para sair", 15,
		Vector2(24, altura_painel - 56), Color(0.7, 0.7, 0.7))
	ajuda.custom_minimum_size = Vector2(452, 0)


func abrir(nova_garagem: GaragemJogador, nova_paleta: PaletaPintura, lista_prep: Array[Preparacao], indice_prep: int) -> void:
	garagem = nova_garagem
	paleta = nova_paleta
	preparacoes = lista_prep
	_indice_prep = indice_prep
	_linha = 0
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
		_linha = posmod(_linha - 1, LINHAS.size())
	elif event.is_action_pressed("ui_down"):
		_linha = posmod(_linha + 1, LINHAS.size())
	elif event.is_action_pressed("ui_left"):
		_mudar(-1)
	elif event.is_action_pressed("ui_right"):
		_mudar(1)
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
	var linha: String = LINHAS[_linha]
	match linha:
		"carro":
			# Quem escuta escolhe o carro na garagem; depois o menu lê de volta.
			carro_escolhido.emit(posmod(garagem.indice + passo, garagem.modelos.size()))
			_sincronizar_cor()
		"pintura":
			# -1 (fábrica), 0, 1, ... tamanho-1, e volta.
			_indice_cor = posmod(_indice_cor + 1 + passo, paleta.tamanho() + 1) - 1
			pintura_escolhida.emit(_cor_escolhida())
		"preparacao":
			_indice_prep = posmod(_indice_prep + passo, preparacoes.size())
			preparacao_escolhida.emit(_indice_prep)
		_:
			var opcoes := garagem.pecas_compativeis(linha)
			if opcoes.is_empty():
				return
			# -1 (fábrica), 0, 1, ... e volta.
			var atual := _indice_peca(linha, opcoes)
			var novo := posmod(atual + 1 + passo, opcoes.size() + 1) - 1
			peca_escolhida.emit(linha, "" if novo < 0 else opcoes[novo].id())


func _cor_escolhida() -> Color:
	return Color(0, 0, 0, 0) if _indice_cor < 0 else paleta.cores[_indice_cor]


## Acerta o índice da cor com a pintura salva do carro em uso.
func _sincronizar_cor() -> void:
	var p := garagem.personalizacao_atual()
	_indice_cor = paleta.indice_de(p.cor_pintura) if p.tem_pintura() else -1


## Posição da peça instalada entre as opções (-1 = de fábrica).
func _indice_peca(categoria: String, opcoes: Array[PecaVisual]) -> int:
	var id_peca := garagem.personalizacao_atual().peca(categoria)
	for i in opcoes.size():
		if opcoes[i].id() == id_peca:
			return i
	return -1


func _valor(linha: String) -> String:
	match linha:
		"carro":
			return garagem.modelo_atual().nome_completo()
		"pintura":
			return "De fábrica" if _indice_cor < 0 else paleta.nomes[_indice_cor]
		"preparacao":
			return preparacoes[_indice_prep].nome
		_:
			var opcoes := garagem.pecas_compativeis(linha)
			if opcoes.is_empty():
				return "—"
			var i := _indice_peca(linha, opcoes)
			return "De fábrica" if i < 0 else opcoes[i].nome


func _atualizar() -> void:
	var modelo := garagem.modelo_atual()
	for i in LINHAS.size():
		var linha: String = LINHAS[i]
		var sel := i == _linha
		var vazia := not linha in ["carro", "pintura", "preparacao"] \
			and garagem.pecas_compativeis(linha).is_empty()
		_valores[i].text = ("◀  %s  ▶" if sel and not vazia else "%s") % _valor(linha)
		var cor := COR_SELECIONADA if sel else (COR_APAGADA if vazia else COR_NORMAL)
		_valores[i].modulate = cor
		_titulos[i].modulate = cor
	_amostra.color = modelo.cor if _indice_cor < 0 else paleta.cores[_indice_cor]
	var linha_atual: String = LINHAS[_linha]
	var detalhe := ""
	match linha_atual:
		"carro", "pintura":
			detalhe = "%s\n%d cv · %d kg · %d km/h · tração %s" % [modelo.descricao, roundi(modelo.potencia),
				roundi(modelo.massa), roundi(modelo.velocidade_maxima), modelo.nome_tracao()]
		"preparacao":
			detalhe = preparacoes[_indice_prep].descricao
		_:
			var n := garagem.pecas_compativeis(linha_atual).size()
			detalhe = "%d opções para o %s, além da de fábrica. Só muda a aparência." % [n, modelo.nome_completo()]
	_descricao.text = detalhe


func _nome_linha(linha: String) -> String:
	return NOMES_LINHAS.get(linha, PecaVisual.NOMES_CATEGORIAS.get(linha, linha))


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
