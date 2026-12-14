class_name MapaIlha
extends CanvasLayer
## Mapa grande da ilha: abre por cima do jogo (que fica pausado) com a ilha
## inteira, os nomes das regiões e dos lugares, a legenda das vias e o carro
## do jogador (seta piscando, apontada para onde ele vai). Dá para aproximar
## (roda do mouse, Q/E, LB/RB), mover o mapa (WASD, setas, analógico ou
## arrastando com o mouse) e voltar ao carro (Espaço, A). Fecha com a mesma
## tecla que abre (Tab, ↓ no direcional) ou com Esc.
##
## Usa o mesmo desenho do mini mapa (assets/terreno/gps_ilha.png) e os nomes
## de gps_ilha.json, os dois gerados por ferramentas/mapa/gerar_gps.py. Só lê
## o carro.
##
## Contrato: configurar(textura, retangulo, nomes) e carro; abrir() e
## fechar() (aberto diz o estado); sinal fechado. ponto_na_tela(uv) e
## uv_do_carro() para os testes.

signal fechado

const ZOOM_MAX := 2.5            ## pixels da tela por pixel do mapa
const PASSO_ZOOM := 1.15
const VELOCIDADE_PAN := 900.0    ## pixels da tela por segundo
const VELOCIDADE_ZOOM := 1.8     ## por segundo, segurando a tecla
const MARGEM := 40.0
const COR_FUNDO := Color(0.086, 0.141, 0.204)
const COR_SETA := Color(0.35, 0.8, 1.0)
const COR_CONTORNO := Color(0.02, 0.03, 0.05)
const COR_REGIAO := Color(1.0, 1.0, 1.0, 0.55)
const COR_LUGAR := Color(1.0, 0.86, 0.55)
const AJUDA := "Roda, Q/E: zoom   WASD, setas ou arrastar: mover   Espaço: voltar ao carro   Tab ou Esc: fechar"

var carro: Node3D
var aberto := false

var _textura: Texture2D
var _retangulo := Rect2()
var _nomes: Array = []
var _legenda: Array = []
## Centro da vista em UV do mapa e zoom (pixels da tela por pixel do mapa).
var _centro := Vector2(0.5, 0.5)
var _zoom := 0.3
var _zoom_inteiro := 0.3
var _arrastando := false
var _tempo := 0.0
var _tela: Control
var _pausa_antes := false


func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	var fundo := ColorRect.new()
	fundo.color = COR_FUNDO
	fundo.set_anchors_preset(Control.PRESET_FULL_RECT)
	fundo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fundo)
	_tela = Control.new()
	_tela.set_anchors_preset(Control.PRESET_FULL_RECT)
	_tela.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tela.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_tela.draw.connect(_desenhar)
	add_child(_tela)


## textura cobre o retângulo do mundo (posição = canto noroeste em X e Z,
## tamanho em metros); nomes: o conteúdo de gps_ilha.json.
func configurar(textura: Texture2D, retangulo: Rect2, nomes: Dictionary) -> void:
	_textura = textura
	_retangulo = retangulo
	_nomes = nomes.get("lugares", [])
	_legenda = nomes.get("legenda", [])


func abrir() -> void:
	if aberto or _textura == null:
		return
	aberto = true
	visible = true
	_pausa_antes = get_tree().paused
	get_tree().paused = true
	# Abre com a ilha inteira na tela, centrada, e o carro marcado.
	var area := _tela.size - Vector2(MARGEM, MARGEM) * 2.0
	_zoom_inteiro = minf(area.x / _textura.get_width(), area.y / _textura.get_height())
	_zoom = _zoom_inteiro
	_centro = Vector2(0.5, 0.5)
	_tela.queue_redraw()


func fechar() -> void:
	if not aberto:
		return
	aberto = false
	visible = false
	_arrastando = false
	get_tree().paused = _pausa_antes
	fechado.emit()


## Posição do carro no mapa (UV de 0 a 1).
func uv_do_carro() -> Vector2:
	if carro == null or _retangulo.size == Vector2.ZERO:
		return Vector2(-1, -1)
	var p := carro.global_position
	return (Vector2(p.x, p.z) - _retangulo.position) / _retangulo.size


## Onde um ponto do mapa (UV) aparece na tela, com o zoom e o centro atuais.
func ponto_na_tela(uv: Vector2) -> Vector2:
	var tamanho := Vector2(_textura.get_size()) * _zoom
	return _tela.size / 2.0 + (uv - _centro) * tamanho


func _unhandled_input(event: InputEvent) -> void:
	if not aberto:
		return
	if event.is_action_pressed("mapa") or event.is_action_pressed("ui_cancel"):
		fechar()
	elif event.is_action_pressed("freio_de_mao"):
		_centro = uv_do_carro()
		_zoom = maxf(_zoom, 1.0)
	elif event is InputEventMouseButton:
		var b := event as InputEventMouseButton
		if b.button_index == MOUSE_BUTTON_WHEEL_UP and b.pressed:
			_zoom_em(PASSO_ZOOM, b.position)
		elif b.button_index == MOUSE_BUTTON_WHEEL_DOWN and b.pressed:
			_zoom_em(1.0 / PASSO_ZOOM, b.position)
		elif b.button_index == MOUSE_BUTTON_LEFT:
			_arrastando = b.pressed
	elif event is InputEventMouseMotion and _arrastando:
		_centro -= (event as InputEventMouseMotion).relative / (Vector2(_textura.get_size()) * _zoom)
		_limitar()
	else:
		return
	get_viewport().set_input_as_handled()
	_tela.queue_redraw()


func _process(delta: float) -> void:
	if not aberto:
		return
	_tempo += delta
	var mover := Input.get_vector("esquerda", "direita", "camera_avancar", "camera_recuar")
	if mover != Vector2.ZERO:
		_centro += mover * VELOCIDADE_PAN * delta / (Vector2(_textura.get_size()) * _zoom)
		_limitar()
	var zoom := Input.get_axis("mapa_afastar", "mapa_aproximar")
	if zoom != 0.0:
		_zoom_em(pow(VELOCIDADE_ZOOM, zoom * delta), _tela.size / 2.0)
	_tela.queue_redraw()


## Muda o zoom mantendo parado o ponto do mapa que está em `na_tela`.
func _zoom_em(fator: float, na_tela: Vector2) -> void:
	var tamanho := Vector2(_textura.get_size())
	var antes := _centro + (na_tela - _tela.size / 2.0) / (tamanho * _zoom)
	_zoom = clampf(_zoom * fator, _zoom_inteiro * 0.8, ZOOM_MAX)
	_centro = antes - (na_tela - _tela.size / 2.0) / (tamanho * _zoom)
	_limitar()


func _limitar() -> void:
	_centro = _centro.clamp(Vector2.ZERO, Vector2.ONE)


func _desenhar() -> void:
	if _textura == null:
		return
	var tamanho := Vector2(_textura.get_size()) * _zoom
	_tela.draw_texture_rect(_textura, Rect2(ponto_na_tela(Vector2.ZERO), tamanho), false)
	var fonte := _tela.get_theme_default_font()
	# Regiões em letras grandes e claras; lugares com um ponto e o nome.
	for n: Dictionary in _nomes:
		var p := ponto_na_tela(Vector2(n["uv"][0], n["uv"][1]))
		var regiao: bool = n["tipo"] == "regiao"
		var tamanho_letra := 26 if regiao else 17
		var texto := str(n["nome"]).to_upper() if regiao else str(n["nome"])
		var largura := fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho_letra).x
		if regiao:
			_texto(fonte, p - Vector2(largura / 2.0, -tamanho_letra * 0.35), texto, tamanho_letra, COR_REGIAO)
		else:
			_tela.draw_circle(p, 6.0, COR_CONTORNO)
			_tela.draw_circle(p, 4.0, COR_LUGAR)
			var dx := -10.0 - largura if n.get("lado", "direita") == "esquerda" else 10.0
			_texto(fonte, p + Vector2(dx, tamanho_letra * 0.35), texto, tamanho_letra, COR_LUGAR)
	_desenhar_carro()
	_desenhar_legenda(fonte)
	# Faixas escuras atrás do título e da ajuda, para lerem bem sobre o mapa.
	_tela.draw_rect(Rect2(0, 0, _tela.size.x, 76.0), Color(0.02, 0.03, 0.05, 0.75))
	_tela.draw_rect(Rect2(0, _tela.size.y - 42.0, _tela.size.x, 42.0), Color(0.02, 0.03, 0.05, 0.75))
	_texto(fonte, Vector2(MARGEM, _tela.size.y - 15.0), AJUDA, 16, Color(1, 1, 1, 0.8))
	_texto(fonte, Vector2(MARGEM, 50.0), "MAPA DA ILHA", 30, Color.WHITE)


func _desenhar_carro() -> void:
	if carro == null:
		return
	var p := ponto_na_tela(uv_do_carro())
	var frente := -carro.global_basis.z
	var rumo := atan2(frente.x, -frente.z)
	# Círculo que pulsa em volta da seta, para achar o carro de longe.
	var pulso := fmod(_tempo, 1.2) / 1.2
	_tela.draw_arc(p, 14.0 + pulso * 26.0, 0.0, TAU, 40, Color(COR_SETA, 1.0 - pulso), 3.0)
	var forma := [Vector2(0, -16), Vector2(11, 12), Vector2(0, 5), Vector2(-11, 12)]
	var seta := PackedVector2Array()
	var contorno := PackedVector2Array()
	for v: Vector2 in forma:
		seta.append(p + v.rotated(rumo))
		contorno.append(p + (v * 1.3).rotated(rumo))
	_tela.draw_colored_polygon(contorno, COR_CONTORNO)
	_tela.draw_colored_polygon(seta, COR_SETA)


func _desenhar_legenda(fonte: Font) -> void:
	if _legenda.is_empty():
		return
	var linha := 24.0
	var caixa := Rect2(_tela.size.x - MARGEM - 190.0, _tela.size.y - MARGEM - 20.0 - linha * (_legenda.size() + 1),
			190.0, linha * (_legenda.size() + 1) + 10.0)
	_tela.draw_rect(caixa, Color(0.03, 0.04, 0.06, 0.8))
	var y := caixa.position.y + linha
	for item: Dictionary in _legenda:
		var cor := Color(str(item["cor"]))
		_tela.draw_line(Vector2(caixa.position.x + 14.0, y - 5.0), Vector2(caixa.position.x + 44.0, y - 5.0), cor, 6.0)
		_texto(fonte, Vector2(caixa.position.x + 56.0, y), str(item["nome"]), 16, Color.WHITE)
		y += linha
	_tela.draw_circle(Vector2(caixa.position.x + 29.0, y - 5.0), 5.0, COR_LUGAR)
	_texto(fonte, Vector2(caixa.position.x + 56.0, y), "Lugar", 16, Color.WHITE)


func _texto(fonte: Font, pos: Vector2, texto: String, tamanho: int, cor: Color) -> void:
	_tela.draw_string_outline(fonte, pos, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho, 5, COR_CONTORNO)
	_tela.draw_string(fonte, pos, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho, cor)
