class_name EstiloMenu
extends RefCounted
## Aparência comum do menu inicial e do showroom: textos, botões e painéis,
## nas cores do menu da garagem.

const COR_DESTAQUE := Color(1.0, 0.85, 0.35)
const COR_FUNDO := Color(0.05, 0.05, 0.07, 0.82)


static func texto(conteudo: String, tamanho: int, pos: Vector2, cor := Color.WHITE) -> Label:
	var l := Label.new()
	l.text = conteudo
	l.position = pos
	l.add_theme_font_size_override("font_size", tamanho)
	l.add_theme_color_override("font_color", cor)
	l.add_theme_constant_override("outline_size", 4)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	return l


static func botao(conteudo: String, pos: Vector2, largura := 320.0) -> Button:
	var b := Button.new()
	b.text = conteudo
	b.position = pos
	b.custom_minimum_size = Vector2(largura, 60)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.add_theme_font_size_override("font_size", 28)
	b.add_theme_color_override("font_color", Color(0.85, 0.85, 0.85))
	b.add_theme_color_override("font_hover_color", COR_DESTAQUE)
	b.add_theme_color_override("font_focus_color", COR_DESTAQUE)
	b.add_theme_color_override("font_pressed_color", Color.WHITE)
	b.add_theme_stylebox_override("normal", caixa(Color(0.05, 0.05, 0.07, 0.6), Color(1, 1, 1, 0.12)))
	b.add_theme_stylebox_override("hover", caixa(Color(0.1, 0.08, 0.04, 0.85), COR_DESTAQUE))
	b.add_theme_stylebox_override("focus", caixa(Color(0.1, 0.08, 0.04, 0.85), COR_DESTAQUE))
	b.add_theme_stylebox_override("pressed", caixa(Color(0.3, 0.22, 0.05, 0.9), COR_DESTAQUE))
	# Passar o mouse também escolhe, para teclado e mouse não discordarem.
	b.mouse_entered.connect(b.grab_focus)
	return b


static func caixa(fundo: Color, borda: Color) -> StyleBoxFlat:
	var e := StyleBoxFlat.new()
	e.bg_color = fundo
	e.border_color = borda
	e.set_border_width_all(2)
	e.set_corner_radius_all(6)
	e.content_margin_left = 22
	e.content_margin_right = 22
	return e


static func painel(pos: Vector2, tamanho: Vector2) -> Panel:
	var p := Panel.new()
	p.position = pos
	p.size = tamanho
	var e := caixa(COR_FUNDO, Color(COR_DESTAQUE, 0.6))
	p.add_theme_stylebox_override("panel", e)
	return p
