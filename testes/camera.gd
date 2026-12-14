extends Node
## Confere modos, enquadramento e isolamento dos comandos na câmera livre.
var main: Node
var falhas := 0


func _ready() -> void:
	Salvamento.modo_teste()
	main = load("res://main.tscn").instantiate()
	main.com_rival = false
	main.com_veiculos_mundo = false
	add_child(main)
	_rodar.call_deferred()


func _rodar() -> void:
	var camera: CameraPerseguicao = main.camera
	camera.set_process(false)
	var evento := InputEventAction.new()
	evento.action = "camera"
	evento.pressed = true
	for modo in range(1, CameraPerseguicao.MODOS):
		main._unhandled_input(evento)
		camera._process(0.1)
		_conferir(camera.modo == modo, "ciclo de modos")
		if modo == CameraPerseguicao.Modo.FRONTAL:
			var local := main.carro.to_local(camera.global_position) as Vector3
			_conferir(local.z < -4.0, "frontal à frente do carro")
			_conferir((-camera.global_basis.z).dot(main.carro.global_position - camera.global_position) > 0, "frontal olha o carro")
		if modo == CameraPerseguicao.Modo.CAPO:
			for modelo in ModeloCarro.carregar_todos():
				main.carro.modelo = modelo
				camera._process(0.1)
				var local := main.carro.to_local(camera.global_position) as Vector3
				_conferir(local.z < modelo.posicao_cabine.z - modelo.tamanho_cabine.z * 0.5, "capô à frente do vidro")
	_conferir(not (main.carro.controlador is ControladorJogador), "livre desliga direção")
	var pos := camera.global_position
	main.carro.position += Vector3(10, 0, 0)
	camera._process(0.1)
	_conferir(camera.global_position.is_equal_approx(pos), "livre independente do carro")
	Input.action_press("camera_subir")
	camera._process(0.1)
	Input.action_release("camera_subir")
	_conferir(camera.global_position.y > pos.y, "livre sobe")
	main.abrir_garagem()
	main._on_garagem_fechada()
	_conferir(not (main.carro.controlador is ControladorJogador), "garagem preserva livre")
	main._unhandled_input(evento)
	_conferir(camera.modo == 0 and main.carro.controlador is ControladorJogador, "volta à perseguição e direção")
	# Faróis manuais persistem após remontar o visual e ignoram mudanças de horário.
	var visual := main.carro.get_node("Visual") as CarroVisual
	var luzes := InputEventAction.new()
	luzes.action = "farois"
	luzes.pressed = true
	for modelo in ModeloCarro.carregar_todos():
		main.carro.trocar_modelo(modelo)
		var antes := visual.farois_acesos()
		main._unhandled_input(luzes)
		visual._process(1.0)
		_conferir(visual.farois_acesos() != antes, "botão inverte faróis")
		for luz in visual._farois:
			_conferir(luz.visible == not antes, "feixe acompanha botão")
		for lente in visual._lentes:
			_conferir(lente.emission_enabled == not antes, "lente acompanha botão")
		for tampa in visual._escamoteaveis:
			_conferir(is_equal_approx(tampa.rotation.x, deg_to_rad(80.0) if not antes else 0.0), "tampa acompanha botão")
		Relogio.adiantar(12.0)
		_conferir(visual.farois_acesos() != antes, "escolha manual ignora relógio")
		visual._remontar()
		_conferir(visual.farois_acesos() != antes, "remontagem preserva faróis")
		visual.farois_manuais = 0
		main.carro.freando = true
		visual._process(0.1)
		_conferir(visual._luz_freio.emission_energy_multiplier == 4.0, "freio acende com faróis apagados")
		main.carro.freando = false
		visual._process(0.1)
		_conferir(visual._luz_freio.emission_energy_multiplier == 0.0, "lanternas apagam com faróis")
		visual.farois_manuais = 0 if antes else 1
		main._unhandled_input(luzes)
		_conferir(visual.farois_acesos() == antes, "segundo toque restaura estado")
	if falhas == 0:
		print("CAMERA OK")
	get_tree().quit(falhas)


func _conferir(ok: bool, mensagem: String) -> void:
	if not ok:
		push_error(mensagem)
		falhas += 1
