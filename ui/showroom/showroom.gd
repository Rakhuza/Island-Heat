class_name Showroom
extends Node
## Showroom: todos os carros do jogo, de fábrica, um de cada vez no palco,
## agrupados por marca (as marcas na ordem da garagem, pelo primeiro carro de
## cada uma; dentro da marca, do mais antigo ao mais novo), com marca, ano, ficha (potência, massa, velocidade máxima, tração), barras que
## comparam o carro com os outros, alimentação, pneu de fábrica e descrição.
##
## Controles: ←→ troca de carro, ↑↓ pula de marca, N alterna dia e noite (abre
## os faróis escamoteáveis), arrastar com o mouse gira a câmera, a roda
## aproxima, Esc volta ao menu. Os botões na tela fazem o mesmo.
##
## Contrato: só lê os ModeloCarro (ModeloCarro.carregar_todos()); não grava
## nada. Voltar troca para CENA_MENU.

const CENA_MENU := "res://ui/menus/menu_inicial.tscn"
const POS_PAINEL := Vector2(1060, 90)
const TAMANHO_PAINEL := Vector2(490, 650)
## Barras da ficha: chave em ModeloCarro.notas() e nome na tela.
const BARRAS := [
	["aceleracao", "Potência/peso"],
	["velocidade", "Velocidade"],
	["curvas", "Curvas"],
	["freios", "Freios"],
	["terra", "Terra"],
]
const Y_BARRAS := 330.0
const LARGURA_BARRA := 250.0
## Radianos de giro da câmera por pixel arrastado.
const GIRO_POR_PIXEL := 0.008

var palco: PalcoVitrine
var modelos: Array[ModeloCarro] = []
var indice := 0
## Nomes das marcas, na ordem em que aparecem, e o índice do primeiro carro de
## cada uma em modelos.
var marcas: Array[String] = []
var _inicio_marca: Array[int] = []

var _marca: Label
var _nome: Label
var _contador: Label
var _ficha: Label
var _descricao: Label
var _amostra: ColorRect
## Preenchimento de cada barra, na ordem de BARRAS.
var _barras: Array[ColorRect] = []
## Menor e maior nota de cada barra entre todos os modelos.
var _faixas := {}
var _botao_noite: Button
var _arrastando := false


func _ready() -> void:
	modelos = agrupar_por_marca(ModeloCarro.carregar_todos())
	for i in modelos.size():
		if i == 0 or modelos[i].marca != modelos[i - 1].marca:
			marcas.append(modelos[i].marca)
			_inicio_marca.append(i)
	palco = PalcoVitrine.new()
	palco.name = "Palco"
	# Mira à direita do carro: ele fica à esquerda, longe do painel.
	palco.desvio_mira = 2.0
	add_child(palco)

	var tela := CanvasLayer.new()
	add_child(tela)
	tela.add_child(EstiloMenu.texto("SHOWROOM", 44, Vector2(60, 40), EstiloMenu.COR_DESTAQUE))
	tela.add_child(EstiloMenu.texto("←→ carro   ↑↓ marca   N: dia/noite   arraste para girar, roda para aproximar   Esc: voltar",
		16, Vector2(62, 102), Color(0.7, 0.7, 0.75)))

	var p := POS_PAINEL
	tela.add_child(EstiloMenu.painel(p, TAMANHO_PAINEL))
	_marca = EstiloMenu.texto("", 22, p + Vector2(26, 22), EstiloMenu.COR_DESTAQUE)
	_nome = EstiloMenu.texto("", 44, p + Vector2(24, 52), Color.WHITE)
	_contador = EstiloMenu.texto("", 18, p + Vector2(26, 118), Color(0.65, 0.65, 0.7))
	_ficha = EstiloMenu.texto("", 18, p + Vector2(26, 154), Color(0.88, 0.88, 0.88))
	_ficha.add_theme_constant_override("line_spacing", 4)
	_amostra = ColorRect.new()
	_amostra.size = Vector2(22, 22)
	_amostra.position = p + Vector2(TAMANHO_PAINEL.x - 50, 280)
	_montar_barras(tela, p)
	_descricao = EstiloMenu.texto("", 18, p + Vector2(26, Y_BARRAS + BARRAS.size() * 26.0 + 16.0), Color(0.8, 0.8, 0.82))
	_descricao.custom_minimum_size = Vector2(TAMANHO_PAINEL.x - 52, 0)
	_descricao.autowrap_mode = TextServer.AUTOWRAP_WORD
	for c: Control in [_marca, _nome, _contador, _ficha, _amostra, _descricao]:
		tela.add_child(c)

	var y := p.y + TAMANHO_PAINEL.y + 20.0
	var anterior := EstiloMenu.botao("◀", Vector2(p.x, y), 70)
	anterior.pressed.connect(func() -> void: mudar(-1))
	var proximo := EstiloMenu.botao("▶", Vector2(p.x + 80, y), 70)
	proximo.pressed.connect(func() -> void: mudar(1))
	_botao_noite = EstiloMenu.botao("Noite", Vector2(p.x + 160, y), 150)
	_botao_noite.pressed.connect(alternar_noite)
	var voltar := EstiloMenu.botao("Voltar", Vector2(p.x + 320, y), 170)
	voltar.pressed.connect(voltar_ao_menu)
	for b: Button in [anterior, proximo, _botao_noite, voltar]:
		# As setas são do showroom, não da navegação entre botões.
		b.focus_mode = Control.FOCUS_NONE
		b.mouse_entered.disconnect(b.grab_focus)
		b.alignment = HORIZONTAL_ALIGNMENT_CENTER
		tela.add_child(b)

	mostrar(0)


func mostrar(novo_indice: int) -> void:
	indice = posmod(novo_indice, modelos.size())
	var m := modelos[indice]
	palco.mostrar(m)
	_marca.text = m.marca.to_upper() if m.ano <= 0 else "%s · %d" % [m.marca.to_upper(), m.ano]
	_nome.text = m.nome
	var n_marca := indice_marca(indice)
	var inicio := _inicio_marca[n_marca]
	var fim := _inicio_marca[n_marca + 1] if n_marca + 1 < marcas.size() else modelos.size()
	_contador.text = "Carro %d de %d da marca   ·   marca %d de %d" % [
		indice - inicio + 1, fim - inicio, n_marca + 1, marcas.size()]
	_ficha.text = "Potência: %d cv     Massa: %d kg\nVelocidade máxima: %d km/h\nTração: %s     Alimentação: %s\nPneu de fábrica: %s     Potencial: %d\nCor de fábrica:" % [
		roundi(m.potencia), roundi(m.massa), roundi(m.velocidade_maxima), m.nome_tracao(),
		m.nome_alimentacao(), m.nome_pneu(), m.potencial]
	var notas := m.notas()
	for i in BARRAS.size():
		var chave: String = BARRAS[i][0]
		var faixa: Vector2 = _faixas[chave]
		var t := 1.0 if faixa.y <= faixa.x else inverse_lerp(faixa.x, faixa.y, float(notas[chave]))
		_barras[i].size.x = LARGURA_BARRA * lerpf(0.08, 1.0, t)
	_amostra.color = m.cor
	_descricao.text = m.descricao


## As barras comparam o carro com todos os outros: a ponta esquerda é o pior
## modelo naquela nota e a direita, o melhor.
func _montar_barras(tela: CanvasLayer, p: Vector2) -> void:
	for chave: String in BARRAS.map(func(b: Array) -> String: return b[0]):
		var faixa := Vector2(INF, -INF)
		for m in modelos:
			var n := float(m.notas()[chave])
			faixa = Vector2(minf(faixa.x, n), maxf(faixa.y, n))
		_faixas[chave] = faixa
	for i in BARRAS.size():
		var y := p.y + Y_BARRAS + i * 26.0
		tela.add_child(EstiloMenu.texto(BARRAS[i][1], 16, Vector2(p.x + 26, y - 4), Color(0.75, 0.75, 0.8)))
		var fundo := ColorRect.new()
		fundo.color = Color(1, 1, 1, 0.12)
		fundo.position = Vector2(p.x + 190, y + 4)
		fundo.size = Vector2(LARGURA_BARRA, 10)
		tela.add_child(fundo)
		var barra := ColorRect.new()
		barra.color = EstiloMenu.COR_DESTAQUE
		barra.position = fundo.position
		barra.size = Vector2(0, 10)
		tela.add_child(barra)
		_barras.append(barra)


func mudar(passo: int) -> void:
	mostrar(indice + passo)


## Vai para o primeiro carro da marca seguinte (ou anterior).
func mudar_marca(passo: int) -> void:
	mostrar(_inicio_marca[posmod(indice_marca(indice) + passo, marcas.size())])


## Posição em marcas da marca do carro no índice i de modelos.
func indice_marca(i: int) -> int:
	var n := 0
	while n + 1 < _inicio_marca.size() and _inicio_marca[n + 1] <= i:
		n += 1
	return n


## Reordena a lista para que cada marca fique junta. As marcas seguem a ordem
## do primeiro carro de cada uma na lista recebida (a da garagem, por
## ModeloCarro.ordem); dentro da marca, do mais antigo ao mais novo e, no mesmo
## ano, na ordem recebida.
static func agrupar_por_marca(lista: Array[ModeloCarro]) -> Array[ModeloCarro]:
	var por_marca := {}
	for m in lista:
		if not por_marca.has(m.marca):
			por_marca[m.marca] = [] as Array[ModeloCarro]
		(por_marca[m.marca] as Array[ModeloCarro]).append(m)
	var saida: Array[ModeloCarro] = []
	for marca: String in por_marca:
		var grupo: Array[ModeloCarro] = por_marca[marca]
		var posicao := {}
		for i in grupo.size():
			posicao[grupo[i]] = i
		grupo.sort_custom(func(a: ModeloCarro, b: ModeloCarro) -> bool:
			return a.ano < b.ano if a.ano != b.ano else int(posicao[a]) < int(posicao[b]))
		saida.append_array(grupo)
	return saida


func alternar_noite() -> void:
	palco.definir_noite(not palco.noite)
	_botao_noite.text = "Dia" if palco.noite else "Noite"


func voltar_ao_menu() -> void:
	get_tree().change_scene_to_file(CENA_MENU)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_right"):
		mudar(1)
	elif event.is_action_pressed("ui_left"):
		mudar(-1)
	elif event.is_action_pressed("ui_down"):
		mudar_marca(1)
	elif event.is_action_pressed("ui_up"):
		mudar_marca(-1)
	elif event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_N:
		alternar_noite()
	elif event.is_action_pressed("ui_cancel"):
		voltar_ao_menu()
	elif event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_LEFT:
			_arrastando = mb.pressed
		elif mb.pressed and mb.button_index == MOUSE_BUTTON_WHEEL_UP:
			palco.aproximar(0.92)
		elif mb.pressed and mb.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			palco.aproximar(1.08)
		else:
			return
	elif event is InputEventMouseMotion and _arrastando:
		palco.girar(-(event as InputEventMouseMotion).relative.x * GIRO_POR_PIXEL)
	else:
		return
	get_viewport().set_input_as_handled()
