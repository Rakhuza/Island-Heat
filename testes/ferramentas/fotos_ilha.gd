extends Node
## Tira fotos de alguns lugares da ilha (para conferir o visual das vias):
## o meio da via mais longa de cada tipo, visto de trás do carro, vistas
## do alto e o mapa grande aberto (mapa_inteiro e mapa_carro). As fotos vão para user://foto_ilha_<nome>.png.
## Uso: godot --path . res://testes/ferramentas/fotos_ilha.tscn [-- so=<nome>,<nome>…]
## [hora=<0 a 24>] (so= tira só as fotos cujo nome contém um dos trechos
## dados; hora= muda a hora do relógio, 15 por padrão, e entra no nome)
## (com janela; sem placa de vídeo, xvfb-run com o renderizador de
## compatibilidade serve).

const ESPERA_QUADROS := 40

var passeio: Node
var camera: Camera3D
var lugares := []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	var hora := 15.0
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("hora="):
			hora = float(arg.substr(5))
	Relogio.definir(hora)
	passeio = load("res://passeio_ilha.tscn").instantiate()
	add_child(passeio)
	await passeio.pronto
	var ilha: Ilha = passeio.ilha
	var vias := ilha.vias
	camera = Camera3D.new()
	camera.far = 9000.0
	add_child(camera)
	camera.current = true
	for tipo: String in ViasIlha.ESTILOS:
		var t := vias.meio_da_via(tipo)
		if t.origin != Vector3.ZERO:
			lugares.append([tipo, t, Vector3(0, 2.2, 7.5), Vector3(0, 1.0, -12)])
	var largada := ilha.transform_largada()
	lugares.append(["largada_alto", largada, Vector3(0, 60, 60), Vector3(0, 0, -40)])
	lugares.append(["capital_alto", largada, Vector3(-150, 400, 300), Vector3(0, 0, -300)])
	lugares.append(["capital_rua", largada, Vector3(0, 2.2, 7.5), Vector3(0, 3.0, -30)])
	# O cruzamento em T logo à frente da largada, visto de cima.
	var esquina := ilha.terreno.pixel_para_mundo(Vector2(1244, 893))
	esquina.y = ilha.vias.altura_em(esquina)
	lugares.append(["largada_esquina", Transform3D(Basis(), esquina), Vector3(0, 70, 0.5), Vector3.ZERO])
	var distrito := ilha.terreno.pixel_para_mundo(Vector2(1480, 560))
	distrito.y = ilha.terreno.altura_em(distrito)
	lugares.append(["distrito_alto", Transform3D(Basis(), distrito), Vector3(-200, 250, 250), Vector3.ZERO])
	# Cruzamentos perto da largada, vistos do alto.
	var achados := 0
	for i in vias.quantidade:
		var v := vias.via(i)
		var p0: Vector3 = (v["pontos"] as PackedVector3Array)[0]
		if v["tipo"] in ["avenida", "rua"] and p0.distance_to(largada.origin) < 900.0 and achados < 3:
			var tc := Transform3D(Basis(), p0)
			lugares.append(["cruzamento_%d" % achados, tc, Vector3(0, 35, 22), Vector3(0, 0, 0)])
			achados += 1
	if ilha.viadutos.quantidade > 10:
		var pp := ilha.viadutos.pontas(10)
		var rumo := Vector3(pp[1].x - pp[0].x, 0, pp[1].z - pp[0].z).normalized()
		var tv := Transform3D(Basis.looking_at(rumo, Vector3.UP), pp[0] - rumo * 40.0)
		lugares.append(["viaduto", tv, Vector3(20, 25, 50), Vector3(0, -10, -80)])
	var filtros := PackedStringArray()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("so="):
			filtros = arg.substr(3).split(",", false)
	for l: Array in lugares:
		if not filtros.is_empty() and not Array(filtros).any(func(f: String) -> bool: return str(l[0]).contains(f)):
			continue
		var t: Transform3D = l[1]
		var chao := t.origin
		passeio.carro.teleportar(Transform3D(t.basis, chao + Vector3.UP * 0.8))
		passeio.camera.process_mode = Node.PROCESS_MODE_DISABLED
		ilha.terreno.set_camera(camera)
		camera.global_position = t * (l[2] as Vector3)
		camera.look_at(t * (l[3] as Vector3), Vector3.UP)
		for i in ESPERA_QUADROS:
			await get_tree().process_frame
		var img := get_viewport().get_texture().get_image()
		var sufixo := "" if is_equal_approx(hora, 15.0) else "_%02dh" % int(hora)
		img.save_png("user://foto_ilha_%s%s.png" % [l[0], sufixo])
		print("foto: %s" % l[0])
	# O mapa grande, com a ilha inteira e aproximado no carro (Espaço).
	if filtros.is_empty() or Array(filtros).any(func(f: String) -> bool: return "mapa".contains(f)):
		passeio.carro.teleportar(largada)
		passeio.camera.process_mode = Node.PROCESS_MODE_INHERIT
		passeio.mapa.abrir()
		for nome in ["mapa_inteiro", "mapa_carro"]:
			if nome == "mapa_carro":
				var espaco := InputEventAction.new()
				espaco.action = "freio_de_mao"
				espaco.pressed = true
				Input.parse_input_event(espaco)
			for i in 20:
				await get_tree().process_frame
			get_viewport().get_texture().get_image().save_png("user://foto_ilha_%s.png" % nome)
			print("foto: %s" % nome)
		passeio.mapa.fechar()
	get_tree().quit()
