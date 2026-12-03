class_name PainelResultado
extends PanelContainer
## Painel de chegada: tempo da prova e tabela de melhores tempos por rota e preparação.

var _texto: Label


func _ready() -> void:
	custom_minimum_size = Vector2(660, 0)
	var estilo := StyleBoxFlat.new()
	estilo.bg_color = Color(0.05, 0.05, 0.08, 0.88)
	estilo.set_corner_radius_all(10)
	estilo.content_margin_left = 24
	estilo.content_margin_right = 24
	estilo.content_margin_top = 18
	estilo.content_margin_bottom = 18
	add_theme_stylebox_override("panel", estilo)
	_texto = Label.new()
	_texto.add_theme_font_size_override("font_size", 20)
	var mono := SystemFont.new()
	mono.font_names = PackedStringArray(["DejaVu Sans Mono", "Consolas", "Menlo", "monospace"])
	_texto.add_theme_font_override("font", mono)
	add_child(_texto)
	visible = false


func mostrar(resultado: Dictionary, novo_recorde: bool, evento: EventoCorrida, preparacoes: Array[Preparacao], recordes: Recordes) -> void:
	var texto := "%s\n\n" % evento.titulo_chegada
	texto += "Rota: %s\nPreparação: %s\nTempo: %s%s\n\n" % [
		evento.nome_da_rota(resultado["rota"]), resultado["preparacao"],
		Formato.tempo(resultado["tempo"]), "  (recorde!)" if novo_recorde else ""]
	var participantes := int(resultado.get("participantes", 1))
	if participantes > 1:
		texto += "Posição: %dº de %d\n" % [int(resultado["posicao"]), participantes]
		for i in (resultado["classificacao"] as Array).size():
			var c: Dictionary = resultado["classificacao"][i]
			var t := float(c["tempo"])
			var quando := Formato.tempo(t) if t >= 0.0 else "ainda correndo"
			texto += "  %dº  %-12s %s\n" % [i + 1, c["nome"], quando]
		texto += "\n"
	texto += "Melhores tempos\n"
	for r in evento.rotas:
		for p in preparacoes:
			var melhor := recordes.melhor(evento.id, r.id, p.nome)
			var t := Formato.tempo(melhor) if melhor >= 0.0 else "—"
			texto += "  %-26s %-8s %s\n" % [r.nome, p.nome, t]
	texto += "\nG: voltar à garagem e tentar outra combinação"
	_texto.text = texto
	visible = true
	reset_size()
	await get_tree().process_frame
	var tela := get_viewport().get_visible_rect().size
	position = (tela - size) * 0.5


func esconder() -> void:
	visible = false
