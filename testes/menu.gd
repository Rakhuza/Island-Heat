extends Node
## Teste do menu inicial e do showroom: o menu mostra o carro do jogador e os
## cinco botões, que levam a cenas que existem, e o do engate alterna entre
## realista e assistido (no save, seção "opcoes"); o showroom passa por todos os
## carros (cada um com o seu modelo 3D, assentado na plataforma), pula de
## marca, abre os faróis escamoteáveis à noite e devolve a hora do jogo ao sair.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/menu.tscn

var _falhas: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	_rodar.call_deferred()


func _rodar() -> void:
	var hora_antes := Relogio.hora
	var menu: MenuInicial = load("res://ui/menus/menu_inicial.tscn").instantiate()
	add_child(menu)
	await _quadros(5)
	_conferir(menu.botoes.size() == 5, "cinco botões no menu")
	_conferir(menu.botoes[0].text == "Iniciar" and menu.botoes[1].text == "Showroom" and menu.botoes[2].text == "Ilha (prévia)", "Iniciar, Showroom e Ilha")
	_conferir(menu.botoes[0].has_focus(), "Iniciar começa escolhido")
	_conferir(menu.botoes[3].text == "Engate: realista", "o engate começa realista")
	menu.alternar_engate()
	_conferir(menu.botoes[3].text == "Engate: assistido" and Salvamento.ler("opcoes").get("engate_assistido", false) == true,
		"o botão passa para o engate assistido e grava")
	menu.alternar_engate()
	_conferir(menu.botoes[3].text == "Engate: realista", "e volta ao realista")
	_conferir(ResourceLoader.exists(MenuInicial.CENA_JOGO) and ResourceLoader.exists(MenuInicial.CENA_SHOWROOM) and ResourceLoader.exists(MenuInicial.CENA_ILHA), "cenas do menu existem")
	_conferir(menu.palco.carro != null and menu.palco.carro.modelo.id() == "vetra_sabia", "carro do jogador no palco")
	_conferir(Relogio.pausado, "relógio parado no menu")
	menu.queue_free()
	await _quadros(2)
	_conferir(not Relogio.pausado and absf(Relogio.hora - hora_antes) < 0.01, "relógio volta ao sair do menu")

	var sala: Showroom = load("res://ui/showroom/showroom.tscn").instantiate()
	add_child(sala)
	await _quadros(5)
	var total := sala.modelos.size()
	var esperado := ModeloCarro.carregar_todos().size()
	_conferir(total == esperado and total >= 24, "todos os %d carros no showroom (%d)" % [esperado, total])
	var marcas_vistas := {}
	var agrupado := true
	for i in total:
		var marca := sala.modelos[i].marca
		if i > 0 and marca != sala.modelos[i - 1].marca and marcas_vistas.has(marca):
			agrupado = false
		marcas_vistas[marca] = true
		if i > 0 and marca == sala.modelos[i - 1].marca and sala.modelos[i].ano < sala.modelos[i - 1].ano:
			agrupado = false
	_conferir(agrupado, "showroom agrupado por marca, do mais antigo ao mais novo")
	_conferir(sala.marcas.size() == marcas_vistas.size(), "%d marcas no showroom" % marcas_vistas.size())
	var vistos := {}
	for i in total:
		var carro := sala.palco.carro
		vistos[carro.modelo.id()] = true
		_conferir(carro.get_node_or_null("Visual/Modelo") != null, "%s com modelo 3D" % carro.modelo.id())
		_conferir(sala._nome.text == carro.modelo.nome, "painel mostra o %s" % carro.modelo.nome)
		_conferir(carro.modelo.ano >= 1950 and carro.modelo.ano <= 2000 and sala._marca.text.ends_with(str(carro.modelo.ano)),
			"%s com ano (%d) no painel" % [carro.modelo.id(), carro.modelo.ano])
		await _tecla("ui_right")
	_conferir(vistos.size() == total, "passou por todos os carros")
	_conferir(sala.indice == 0, "volta ao primeiro depois do último")
	for _i in 240:
		await get_tree().physics_frame
	var carro := sala.palco.carro
	_conferir(carro.rodas_no_chao == 4 and carro.linear_velocity.length() < 0.3, "carro assentado na plataforma")

	await _tecla("ui_down")
	_conferir(sala.modelos[sala.indice].marca == sala.marcas[1] and sala.indice == sala._inicio_marca[1], "↓ pula para o primeiro carro da marca seguinte")
	await _tecla("ui_up")
	_conferir(sala.indice == 0, "↑ volta à primeira marca")
	await _tecla("ui_up")
	_conferir(sala.indice == sala._inicio_marca[sala.marcas.size() - 1], "↑ na primeira marca vai para a última")
	await _tecla("ui_down")
	_conferir(sala.indice == 0, "↑ volta à primeira marca")

	for i in total:
		if sala.modelos[i].id() == "kaizen_hayate":
			sala.mostrar(i)
	await _quadros(3)
	sala.alternar_noite()
	for _i in 90:
		await get_tree().process_frame
	var visual: CarroVisual = sala.palco.carro.get_node("Visual")
	_conferir(visual.farois_acesos(), "noite acende os faróis")
	_conferir(visual._escamoteaveis.size() == 2 and visual._escamoteaveis[0].rotation.x > 1.0, "escamoteáveis abertos à noite")
	sala.queue_free()
	await _quadros(2)
	_conferir(not Relogio.pausado and absf(Relogio.hora - hora_antes) < 0.01, "relógio volta ao sair do showroom")

	if _falhas.is_empty():
		print("MENU OK")
		get_tree().quit(0)
	else:
		for f in _falhas:
			print("MENU FALHA: ", f)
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
