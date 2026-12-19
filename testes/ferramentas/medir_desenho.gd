extends Node
## Conta o que o jogo manda desenhar (triângulos e chamadas de desenho), para
## comparar antes e depois de mexer nos modelos. Não mede quadros por segundo:
## isso só numa máquina com placa de vídeo, com o medidor da Godot.
## Primeiro, cada veículo pedido (VeiculoSimples) sozinho na tela, a várias
## distâncias da câmera; depois, o trecho da garagem com todos os caminhões do
## mundo trocados pelos pedidos (o pior caso), visto da parada de caminhões e
## do alto; por fim, o passeio pela ilha, com o tráfego de sempre (as mesmas
## sementes; o da ilha só tem carros).
## Uso: godot --path . --fixed-fps 30 res://testes/ferramentas/medir_desenho.tscn
## [-- modelos=<id>,<id>… sem_ilha] (com janela; sem placa de vídeo, xvfb-run
## com o renderizador de compatibilidade serve).

const DISTANCIAS: Array[float] = [8.0, 30.0, 60.0, 100.0, 300.0]
const SEMENTES: Array[int] = [11, 22, 33]


func _ready() -> void:
	Salvamento.modo_teste()
	var ids := PackedStringArray(["harlan_grizzly", "eisenhardt_amboss", "tetsuyama_kabuto", "imbuia_jatoba", "imbuia_angico"])
	var com_ilha := true
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("modelos="):
			ids = arg.substr(8).split(",", false)
		elif arg == "sem_ilha":
			com_ilha = false
	await _medir_modelos(ids)
	await _medir_trecho(ids)
	if com_ilha:
		for semente in SEMENTES:
			await _medir_ilha(semente)
	get_tree().quit()


func _medir_modelos(ids: PackedStringArray) -> void:
	var palco := Node3D.new()
	add_child(palco)
	var camera := Camera3D.new()
	camera.fov = 70.0
	camera.far = 1000.0
	palco.add_child(camera)
	camera.current = true
	print("modelo: distância = triângulos / chamadas de desenho; caixa de colisão")
	for id in ids:
		var v := VeiculoSimples.new()
		palco.add_child(v)
		v.montar(load("res://veiculos/dados/modelos/%s.tres" % id) as ModeloCarro, Color.ORANGE)
		v.posicionar(Vector3.ZERO, Vector3(0.6, 0, 0.8), 0.0)
		var linha := PackedStringArray()
		for d in DISTANCIAS:
			camera.position = Vector3(0, 2.0, d)
			camera.look_at(Vector3(0, 1.2, 0))
			var r := await _contar(4)
			linha.append("%d m = %d / %d" % [int(d), int(r.x), int(r.y)])
		print("%s: %s; %.2f x %.2f m" % [id, ", ".join(linha), v.largura, v.comprimento])
		v.free()
	palco.free()


func _medir_trecho(ids: PackedStringArray) -> void:
	var main: Node = load("res://main.tscn").instantiate()
	main.com_rival = false
	main.semente_mundo = 1
	add_child(main)
	await _contar(10)
	var vagas: Dictionary = main.trecho.vagas_parada()
	var n := 0
	for v: Carro in main.mundo.veiculos:
		var m := v.modelo
		if m.eh_caminhao():
			m = load("res://veiculos/dados/modelos/%s.tres" % ids[n % ids.size()]) as ModeloCarro
			n += 1
		else:
			m = load("res://veiculos/dados/modelos/vetra_sabia.tres") as ModeloCarro
		v.trocar_modelo(m, v.personalizacao)
	main.camera.process_mode = Node.PROCESS_MODE_DISABLED
	var centro: Vector3 = (vagas["caminhoes"][0] as Transform3D).origin
	for vista: Array in [["parada", Vector3(14, 3, 14)], ["alto", Vector3(60, 45, 60)]]:
		main.camera.global_position = centro + (vista[1] as Vector3)
		main.camera.look_at(centro + Vector3.UP, Vector3.UP)
		var r := await _contar(20)
		print("trecho, %s, %d caminhões: %d triângulos, %d chamadas; sombras: %d triângulos" % [vista[0], n, int(r.x), int(r.y), int(r.z)])
	main.free()
	await get_tree().process_frame


func _medir_ilha(semente: int) -> void:
	var passeio: Node = load("res://passeio_ilha.tscn").instantiate()
	passeio.semente_trafego = semente
	add_child(passeio)
	if not passeio.esta_pronto:
		await passeio.pronto
	await _contar(60)
	var r := await _contar(60)
	var contagem := {}
	for v: VeiculoSimples in passeio.trafego.veiculos:
		if v.modelo.eh_caminhao():
			contagem[v.modelo.id()] = int(contagem.get(v.modelo.id(), 0)) + 1
	print("ilha, semente %d: %d triângulos, %d chamadas; sombras: %d triângulos; caminhões no tráfego: %s" % [
		semente, int(r.x), int(r.y), int(r.z), contagem])
	passeio.free()
	await get_tree().process_frame


## Média, em `quadros` quadros, de triângulos e chamadas na tela e de
## triângulos nas sombras.
func _contar(quadros: int) -> Vector3:
	var vp := get_viewport()
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var soma := Vector3.ZERO
	for i in quadros:
		await RenderingServer.frame_post_draw
		soma += Vector3(
			vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME),
			vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME),
			vp.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME))
	return soma / quadros
