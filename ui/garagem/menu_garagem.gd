class_name MenuGaragem
extends Control
## Menu da garagem: escolher o carro, a pintura e a preparação. Cada mudança
## vale na hora (o carro na frente da câmera já aparece trocado).
##
## Contrato:
##   recebe   abrir(garagem, paleta, preparacoes, indice_prep);
##   oferece  os sinais carro_escolhido(indice), pintura_escolhida(cor),
##            preparacao_escolhida(indice) e fechado.
## Não mexe no carro nem na garagem: quem escuta os sinais (main.gd) aplica, e
## o menu só lê a GaragemJogador para mostrar o estado.
## Cor transparente em pintura_escolhida = cor de fábrica.

signal carro_escolhido(indice: int)
signal pintura_escolhida(cor: Color)
signal preparacao_escolhida(indice: int)
signal fechado

enum Linha { CARRO, PINTURA, PREPARACAO }
const LINHAS := 3
const NOMES_LINHAS := ["Carro", "Pintura", "Preparação"]
const COR_SELECIONADA := Color(1.0, 0.85, 0.35)
const COR_NORMAL := Color(0.85, 0.85, 0.85)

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
	position = Vector2(1080, 170)
	var fundo := Panel.new()
	fundo.size = Vector2(500, 470)
	var estilo := StyleBoxFlat.new()
	estilo.bg_color = Color(0.05, 0.05, 0.07, 0.82)
	estilo.border_color = Color(1.0, 0.85, 0.35, 0.6)
	estilo.set_border_width_all(2)
	estilo.set_corner_radius_all(6)
	fundo.add_theme_stylebox_override("panel", estilo)
	add_child(fundo)
	_texto("GARAGEM", 30, Vector2(24, 16), COR_SELECIONADA)
	for i in LINHAS:
		var y := 80.0 + i * 52.0
		_titulos.append(_texto(NOMES_LINHAS[i], 22, Vector2(24, y), COR_NORMAL))
		_valores.append(_texto("", 22, Vector2(170, y), COR_NORMAL))
	_amostra = ColorRect.new()
	_amostra.size = Vector2(26, 26)
	_amostra.position = Vector2(440, 80.0 + Linha.PINTURA * 52.0 + 2)
	add_child(_amostra)
	_descricao = _texto("", 17, Vector2(24, 250), Color(0.8, 0.8, 0.8))
	_descricao.custom_minimum_size = Vector2(452, 0)
	_descricao.autowrap_mode = TextServer.AUTOWRAP_WORD
	var ajuda := _texto("↑↓ escolher   ←→ mudar   Enter ou Esc: sair\nControle: direcional, A ou B para sair", 15,
		Vector2(24, 410), Color(0.7, 0.7, 0.7))
	ajuda.custom_minimum_size = Vector2(452, 0)


func abrir(nova_garagem: GaragemJogador, nova_paleta: PaletaPintura, lista_prep: Array[Preparacao], indice_prep: int) -> void:
	garagem = nova_garagem
	paleta = nova_paleta
	preparacoes = lista_prep
	_indice_prep = indice_prep
	_linha = Linha.CARRO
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
		_linha = posmod(_linha - 1, LINHAS)
	elif event.is_action_pressed("ui_down"):
		_linha = posmod(_linha + 1, LINHAS)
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
	match _linha:
		Linha.CARRO:
			# Quem escuta escolhe o carro na garagem; depois o menu lê de volta.
			carro_escolhido.emit(posmod(garagem.indice + passo, garagem.modelos.size()))
			_sincronizar_cor()
		Linha.PINTURA:
			# -1 (fábrica), 0, 1, ... tamanho-1, e volta.
			_indice_cor = posmod(_indice_cor + 1 + passo, paleta.tamanho() + 1) - 1
			pintura_escolhida.emit(_cor_escolhida())
		Linha.PREPARACAO:
			_indice_prep = posmod(_indice_prep + passo, preparacoes.size())
			preparacao_escolhida.emit(_indice_prep)


func _cor_escolhida() -> Color:
	return Color(0, 0, 0, 0) if _indice_cor < 0 else paleta.cores[_indice_cor]


## Acerta o índice da cor com a pintura salva do carro em uso.
func _sincronizar_cor() -> void:
	var p := garagem.personalizacao_atual()
	_indice_cor = paleta.indice_de(p.cor_pintura) if p.tem_pintura() else -1


func _atualizar() -> void:
	var modelo := garagem.modelo_atual()
	var prep := preparacoes[_indice_prep]
	var nome_cor := "De fábrica" if _indice_cor < 0 else paleta.nomes[_indice_cor]
	var textos := [
		modelo.nome_completo(),
		nome_cor,
		prep.nome,
	]
	for i in LINHAS:
		var sel := i == _linha
		_valores[i].text = ("◀  %s  ▶" if sel else "%s") % textos[i]
		_valores[i].modulate = COR_SELECIONADA if sel else COR_NORMAL
		_titulos[i].modulate = COR_SELECIONADA if sel else COR_NORMAL
	_amostra.color = modelo.cor if _indice_cor < 0 else paleta.cores[_indice_cor]
	var detalhe := ""
	match _linha:
		Linha.CARRO, Linha.PINTURA:
			detalhe = "%s\n%d kg" % [modelo.descricao, int(modelo.massa)]
		Linha.PREPARACAO:
			detalhe = prep.descricao
	_descricao.text = detalhe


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
