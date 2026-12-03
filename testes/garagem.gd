extends Node
## Teste da garagem: abre o menu, troca de carro e de pintura pelas teclas do
## menu e confere que o carro do jogador muda de verdade (massa, colisão,
## modelo 3D, cor), que a escolha fica salva e que o carro assenta no chão.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/garagem.tscn

var main: Node
var _falhas: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	main = load("res://main.tscn").instantiate()
	main.com_rival = false
	add_child(main)
	_rodar.call_deferred()


func _rodar() -> void:
	await _quadros(5)
	var carro: Carro = main.carro
	var menu: MenuGaragem = main.menu
	_conferir(carro.modelo.id() == "vetra_sabia", "começa no Vetra")

	main.abrir_garagem()
	_conferir(menu.visible, "menu abre na garagem")
	_conferir(not (carro.controlador is ControladorJogador), "ninguém dirige com o menu aberto")
	_conferir(main.camera.vitrine, "câmera em vitrine")

	await _tecla("ui_right") # Carro: Vetra -> Montana
	_conferir(carro.modelo.id() == "montana_tropeiro", "troca para o Montana")
	_conferir(is_equal_approx(carro.mass, 1380.0), "massa do Montana")
	_conferir(_colisoes(carro) == 2, "duas caixas de colisão depois da troca")
	_conferir(_modelos_3d(carro) == 1, "um só modelo 3D desenhado")
	_conferir(_cor(carro).is_equal_approx(carro.modelo.cor), "Montana com a cor de fábrica")

	await _tecla("ui_down")  # Pintura
	await _tecla("ui_right") # De fábrica -> primeira cor da paleta
	var branco: Color = main.PALETA.cores[0]
	_conferir(_cor(carro).is_equal_approx(branco), "pintura aplicada no modelo")
	var salvo := Salvamento.ler("garagem")
	_conferir(str(salvo.get("carro", "")) == "montana_tropeiro", "carro salvo")
	_conferir(((salvo.get("carros", {}) as Dictionary).get("montana_tropeiro", {}) as Dictionary).has("cor_pintura"), "pintura salva")

	await _tecla("ui_up")    # Carro
	await _tecla("ui_right") # Montana -> Kaizen
	_conferir(carro.modelo.id() == "kaizen_hayate", "troca para o Kaizen")
	_conferir(_cor(carro).is_equal_approx(carro.modelo.cor), "cada carro tem a sua pintura")
	var visual: CarroVisual = carro.get_node("Visual")
	_conferir(visual._escamoteaveis.size() == 2, "faróis escamoteáveis do Kaizen")
	await _tecla("ui_left")  # volta ao Montana
	_conferir(_cor(carro).is_equal_approx(branco), "o Montana lembra a pintura")

	await _tecla("ui_cancel")
	_conferir(not menu.visible, "menu fecha")
	_conferir(carro.controlador is ControladorJogador, "jogador volta a dirigir")
	_conferir(not main.camera.vitrine, "câmera volta ao normal")

	for _i in 240:
		await get_tree().physics_frame
	_conferir(carro.rodas_no_chao == 4 and carro.linear_velocity.length() < 0.5, "carro assentado na vaga")

	var outra := GaragemJogador.new()
	outra.carregar()
	_conferir(outra.modelo_atual().id() == "montana_tropeiro", "save carrega o carro")
	_conferir(main.PALETA.indice_de(outra.personalizacao_atual().cor_pintura) == 0, "save carrega a pintura")

	if _falhas.is_empty():
		print("GARAGEM OK")
		get_tree().quit(0)
	else:
		for f in _falhas:
			print("GARAGEM FALHA: ", f)
		get_tree().quit(1)


func _conferir(ok: bool, o_que: String) -> void:
	if not ok:
		_falhas.append(o_que)


func _tecla(acao: String) -> void:
	var ev := InputEventAction.new()
	ev.action = acao
	ev.pressed = true
	Input.parse_input_event(ev)
	await _quadros(2)
	var solta := InputEventAction.new()
	solta.action = acao
	solta.pressed = false
	Input.parse_input_event(solta)
	await _quadros(2)


func _quadros(n: int) -> void:
	for _i in n:
		await get_tree().process_frame


func _colisoes(carro: Carro) -> int:
	var n := 0
	for filho in carro.get_children():
		if filho is CollisionShape3D and not filho.is_queued_for_deletion():
			n += 1
	return n


func _modelos_3d(carro: Carro) -> int:
	var n := 0
	for filho in carro.get_node("Visual").get_children():
		if filho.name.begins_with("Modelo") and not filho.is_queued_for_deletion():
			n += 1
	return n


## Cor do material "pintura" no modelo 3D do carro.
func _cor(carro: Carro) -> Color:
	var modelo: Node = carro.get_node("Visual/Modelo")
	for no in modelo.find_children("*", "MeshInstance3D", true, false):
		var mi := no as MeshInstance3D
		for s in mi.get_surface_override_material_count():
			var mat := mi.get_active_material(s) as StandardMaterial3D
			if mat != null and mat.resource_name == CarroVisual.MATERIAL_PINTURA:
				return mat.albedo_color
	return Color(0, 0, 0, 0)
