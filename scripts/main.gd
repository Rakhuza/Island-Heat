extends Node3D
## Cena principal do protótipo: monta o trecho, o carro, a câmera e o HUD,
## e controla o sprint da garagem até o mirante.

enum Estado { GARAGEM, CORRENDO, CHEGOU }

const PREPARACOES := [
	preload("res://preparacoes/asfalto.tres"),
	preload("res://preparacoes/terra.tres"),
]
const NOMES_ROTA := {"asfalto": "Estrada antiga (asfalto)", "terra": "Atalho de terra", "": "—"}

var trecho: Trecho
var carro: Carro
var camera: Camera3D
var estado := Estado.GARAGEM
var indice_prep := 0
var tempo := 0.0
var rota := ""
var recordes := {} # "rota|preparação" -> segundos
var _ultimo_seguro := Transform3D()
var _timer_seguro := 0.0
var _camera_modo := 0
var _mensagem := ""
var _mensagem_t := 0.0
var _capotado_t := 0.0

var _hud_vel: Label
var _hud_info: Label
var _hud_tempo: Label
var _hud_msg: Label
var _hud_resultado: Label
var _painel_resultado: PanelContainer


func _ready() -> void:
	trecho = Trecho.new()
	trecho.name = "Trecho"
	add_child(trecho)
	trecho.entrou_area.connect(_on_entrou)
	trecho.saiu_area.connect(_on_saiu)

	carro = Carro.new()
	carro.name = "Carro"
	carro.aplicar_preparacao(PREPARACOES[indice_prep])
	add_child(carro)
	carro.global_transform = trecho.transform_largada()
	_ultimo_seguro = trecho.transform_largada()

	camera = Camera3D.new()
	camera.fov = 70.0
	camera.far = 3000.0
	add_child(camera)
	camera.global_position = carro.global_position + Vector3(-8, 3, 0)
	camera.look_at(carro.global_position)

	_montar_hud()
	_avisar("Escolha a preparação com T e saia da garagem. A corrida começa ao sair.")


func _physics_process(delta: float) -> void:
	if estado == Estado.CORRENDO:
		tempo += delta

	# Guarda a última posição segura (na estrada, de pé) para o botão R.
	_timer_seguro += delta
	var de_pe := carro.global_transform.basis.y.dot(Vector3.UP) > 0.8
	if _timer_seguro > 1.0 and carro.rodas_no_chao >= 3 and de_pe and carro.piso_atual != "grama":
		_timer_seguro = 0.0
		_ultimo_seguro = carro.global_transform

	# Capotou e ficou parado: volta sozinho.
	if not de_pe and absf(carro.velocidade_kmh()) < 5.0:
		_capotado_t += delta
		if _capotado_t > 2.0:
			_reposicionar()
	else:
		_capotado_t = 0.0
	if carro.global_position.y < -30.0:
		_reposicionar()


func _process(delta: float) -> void:
	_atualizar_camera(delta)
	_atualizar_hud(delta)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("trocar_preparacao"):
		if estado == Estado.GARAGEM and absf(carro.velocidade_kmh()) < 5.0:
			indice_prep = (indice_prep + 1) % PREPARACOES.size()
			var p: Preparacao = PREPARACOES[indice_prep]
			carro.aplicar_preparacao(p)
			_avisar("Preparação: %s. %s" % [p.nome, p.descricao])
		else:
			_avisar("Só dá para trocar a preparação parado na garagem (G para voltar).")
	elif event.is_action_pressed("reposicionar"):
		_reposicionar()
	elif event.is_action_pressed("voltar_garagem"):
		_voltar_garagem()
	elif event.is_action_pressed("camera"):
		_camera_modo = (_camera_modo + 1) % 2


# ------------------------------------------------------------ corrida

func _on_entrou(nome: String, corpo: Node3D) -> void:
	if corpo != carro:
		return
	match nome:
		"rota_asfalto":
			if estado == Estado.CORRENDO:
				rota = "asfalto"
		"rota_terra":
			if estado == Estado.CORRENDO:
				rota = "terra"
		"chegada":
			if estado == Estado.CORRENDO:
				_chegou()
		"garagem":
			if estado == Estado.CHEGOU:
				estado = Estado.GARAGEM
				_painel_resultado.visible = false


func _on_saiu(nome: String, corpo: Node3D) -> void:
	if corpo != carro:
		return
	if nome == "garagem" and estado == Estado.GARAGEM:
		estado = Estado.CORRENDO
		tempo = 0.0
		rota = ""
		_avisar("Valendo! Escolha: Estrada antiga (siga em frente) ou Atalho de terra (avenida ao sul).")


func _chegou() -> void:
	estado = Estado.CHEGOU
	var p: Preparacao = PREPARACOES[indice_prep]
	var chave := "%s|%s" % [rota, p.nome]
	var novo := false
	if not recordes.has(chave) or tempo < float(recordes[chave]):
		recordes[chave] = tempo
		novo = true
	var texto := "CHEGADA NO MIRANTE\n\n"
	texto += "Rota: %s\nPreparação: %s\nTempo: %s%s\n\n" % [NOMES_ROTA.get(rota, rota), p.nome, _fmt(tempo), "  (recorde!)" if novo else ""]
	texto += "Melhores tempos\n"
	for r in ["asfalto", "terra"]:
		for prep in PREPARACOES:
			var k := "%s|%s" % [r, prep.nome]
			var t := _fmt(float(recordes[k])) if recordes.has(k) else "—"
			texto += "  %-26s %-8s %s\n" % [NOMES_ROTA[r], prep.nome, t]
	texto += "\nG: voltar à garagem e tentar outra combinação"
	_hud_resultado.text = texto
	_painel_resultado.visible = true
	_painel_resultado.reset_size()
	await get_tree().process_frame
	var tela := get_viewport().get_visible_rect().size
	_painel_resultado.position = (tela - _painel_resultado.size) * 0.5


func _voltar_garagem() -> void:
	carro.teleportar(trecho.transform_largada())
	_ultimo_seguro = trecho.transform_largada()
	estado = Estado.GARAGEM
	tempo = 0.0
	rota = ""
	_painel_resultado.visible = false
	_avisar("Na garagem. T troca a preparação.")


func _reposicionar() -> void:
	_capotado_t = 0.0
	var t := _ultimo_seguro
	t.origin += Vector3.UP * 1.0
	carro.teleportar(t)


# ------------------------------------------------------------ câmera

func _atualizar_camera(delta: float) -> void:
	var base := carro.global_transform.basis
	var frente := -base.z
	frente.y = 0
	if frente.length() < 0.1:
		frente = Vector3.FORWARD
	frente = frente.normalized()
	var alvo_pos: Vector3
	var olhar: Vector3
	if _camera_modo == 0:
		var vel := carro.linear_velocity.length()
		var distancia := 6.5 + clampf(vel / 30.0, 0.0, 1.5)
		alvo_pos = carro.global_position - frente * distancia + Vector3.UP * 2.4
		olhar = carro.global_position + frente * 4.0 + Vector3.UP * 0.8
		camera.global_position = camera.global_position.lerp(alvo_pos, clampf(delta * 6.0, 0.0, 1.0))
		camera.fov = lerpf(camera.fov, 70.0 + clampf(vel * 0.35, 0.0, 15.0), delta * 3.0)
	else:
		alvo_pos = carro.global_transform * Vector3(0, 0.75, -0.6)
		olhar = carro.global_transform * Vector3(0, 0.6, -20)
		camera.global_position = alvo_pos
	if not camera.global_position.is_equal_approx(olhar):
		camera.look_at(olhar, Vector3.UP)


# ------------------------------------------------------------ HUD

func _montar_hud() -> void:
	var camada := CanvasLayer.new()
	add_child(camada)

	_hud_vel = _label(camada, 56, Vector2(30, 760))
	_hud_info = _label(camada, 20, Vector2(30, 690))
	_hud_tempo = _label(camada, 40, Vector2(1300, 30))
	_hud_msg = _label(camada, 22, Vector2(30, 30))
	_hud_msg.custom_minimum_size = Vector2(1100, 0)
	_hud_msg.autowrap_mode = TextServer.AUTOWRAP_WORD
	var ajuda := _label(camada, 15, Vector2(960, 805))
	ajuda.text = "W/S ou setas: acelerar/frear/ré   A/D: direção   Espaço: freio de mão\nT: trocar preparação (na garagem)   R: reposicionar   G: garagem   C: câmera\nControle: RT/LT, analógico, A, X, Y, Back, RB"
	ajuda.modulate = Color(1, 1, 1, 0.75)

	_painel_resultado = PanelContainer.new()
	_painel_resultado.custom_minimum_size = Vector2(660, 0)
	var estilo := StyleBoxFlat.new()
	estilo.bg_color = Color(0.05, 0.05, 0.08, 0.88)
	estilo.set_corner_radius_all(10)
	estilo.content_margin_left = 24
	estilo.content_margin_right = 24
	estilo.content_margin_top = 18
	estilo.content_margin_bottom = 18
	_painel_resultado.add_theme_stylebox_override("panel", estilo)
	_hud_resultado = Label.new()
	_hud_resultado.add_theme_font_size_override("font_size", 20)
	var mono := SystemFont.new()
	mono.font_names = PackedStringArray(["DejaVu Sans Mono", "Consolas", "Menlo", "monospace"])
	_hud_resultado.add_theme_font_override("font", mono)
	_painel_resultado.add_child(_hud_resultado)
	_painel_resultado.visible = false
	camada.add_child(_painel_resultado)



func _label(pai: Node, tamanho: int, pos: Vector2) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", tamanho)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 6)
	pai.add_child(l)
	return l


func _atualizar_hud(delta: float) -> void:
	var p: Preparacao = PREPARACOES[indice_prep]
	var marcha_txt := "R" if carro.marcha < 0 else "%dª" % carro.marcha
	_hud_vel.text = "%d km/h   %s" % [int(absf(carro.velocidade_kmh())), marcha_txt]
	var piso_txt: String = {"asfalto": "Asfalto", "terra": "Terra", "grama": "Grama / fora da estrada", "paralelepipedo": "Paralelepípedo"}.get(carro.piso_atual, carro.piso_atual)
	_hud_info.text = "Preparação: %s\nPiso: %s%s" % [p.nome, piso_txt, "   (derrapando)" if carro.derrapando else ""]
	match estado:
		Estado.GARAGEM:
			_hud_tempo.text = "Na garagem"
		Estado.CORRENDO:
			_hud_tempo.text = _fmt(tempo)
		Estado.CHEGOU:
			_hud_tempo.text = _fmt(tempo)
	if _mensagem_t > 0.0:
		_mensagem_t -= delta
		_hud_msg.text = _mensagem
	else:
		_hud_msg.text = ""


func _avisar(texto: String) -> void:
	_mensagem = texto
	_mensagem_t = 6.0


func _fmt(s: float) -> String:
	var m := int(s) / 60
	var r := fmod(s, 60.0)
	return "%d:%05.2f" % [m, r]
