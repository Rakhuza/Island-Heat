extends Node
## Teste da garagem: abre o menu, troca de carro, de pintura, de peças de
## estilo e de peças de desempenho pelas teclas do menu e confere que o carro do
## jogador muda de verdade (massa, colisão, modelo 3D, cor, peças montadas no
## lugar certo, potência), que a peça de desempenho só entra com Enter, que a
## que sai vai para o estoque, que o ajuste de altura muda o carro dentro da
## faixa de fábrica, que o menu rola, que tudo fica salvo e que o carro assenta
## no chão.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/garagem.tscn

var main: Node
var _falhas: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	main = load("res://main.tscn").instantiate()
	main.com_rival = false
	main.com_veiculos_mundo = false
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

	# Peças no Kaizen: Aerofólio, Aros, Faróis e Lanternas, a primeira opção de cada.
	await _tecla("ui_down")
	await _tecla("ui_down")  # Aerofólio
	await _tecla("ui_right") # Asa GT
	_conferir(carro.get_node_or_null("Visual/Modelo/kaizen_hayate_asa_gt") != null, "aerofólio montado")
	await _tecla("ui_down")  # Aros
	await _tecla("ui_right") # Colmeia Bronze
	var aros := carro.get_node("Visual").find_children("colmeia_bronze", "", true, false)
	_conferir(aros.size() == 4, "um aro em cada roda (%d)" % aros.size())
	var roda_esq := carro.get_node("Visual").find_child("roda_de", true, false) as Node3D
	var aro_esq := roda_esq.get_child(roda_esq.get_child_count() - 1) as Node3D
	_conferir(aro_esq != null and aro_esq.position.x < 0.0 and absf(aro_esq.rotation_degrees.y) > 179.0, "aro da esquerda virado para fora")
	await _tecla("ui_down")  # Faróis
	await _tecla("ui_right") # Bifocal
	visual = carro.get_node("Visual")
	var lente := visual.find_child("lente_e", true, false)
	_conferir(lente != null and lente.get_parent().name == "escamoteavel_e", "lente dentro da tampa escamoteável")
	await _tecla("ui_down")  # Lanternas
	await _tecla("ui_right") # Degraus
	visual = carro.get_node("Visual")
	var lanternas := visual.find_children("lanternas", "MeshInstance3D", true, false)
	_conferir(lanternas.size() == 1, "uma só malha de lanternas (%d)" % lanternas.size())
	_conferir(lanternas.size() == 1 and (lanternas[0] as MeshInstance3D).material_override == visual._luz_freio, "luz de freio nas lanternas novas")
	_conferir(visual.find_child("acabamento", true, false) != null, "acabamento das lanternas novas")
	var pecas_salvas: Dictionary = (((Salvamento.ler("garagem").get("carros", {}) as Dictionary).get("kaizen_hayate", {})) as Dictionary).get("pecas", {})
	_conferir(pecas_salvas.size() == 4, "quatro peças salvas no Kaizen (%d)" % pecas_salvas.size())
	for _i in 5:
		await _tecla("ui_up")  # volta à linha Carro

	await _tecla("ui_left")  # volta ao Montana
	_conferir(carro.get_node("Visual").find_children("colmeia_bronze", "", true, false).is_empty(), "peças do Kaizen não vão para o Montana")
	_conferir(_cor(carro).is_equal_approx(branco), "o Montana lembra a pintura")

	# Peças de desempenho no Montana: a linha do escape.
	var linha_escape := menu.linhas.find("escape")
	for _i in linha_escape:
		await _tecla("ui_down")
	var potencia_antes := carro.preparacao_final.potencia_rodas
	await _tecla("ui_right") # escolhe o abafador da Paralela, sem instalar
	_conferir(is_equal_approx(carro.preparacao_final.potencia_rodas, potencia_antes), "a seta só escolhe a peça de desempenho")
	await _tecla("ui_accept") # instala
	_conferir(menu.visible, "Enter na peça de desempenho não fecha o menu")
	_conferir(carro.montagem != null and carro.montagem.peca("escape") != null and carro.montagem.marca("escape").id() == "paralela", "escape da Paralela instalado")
	_conferir(carro.preparacao_final.potencia_rodas > potencia_antes, "escape aumenta a potência")
	await _tecla("ui_right") # o mesmo abafador, da Fúria
	await _tecla("ui_accept")
	var garagem: GaragemJogador = main.garagem
	_conferir(carro.montagem.marca("escape").id() == "furia", "escape da Fúria no lugar")
	_conferir(garagem.estoque.size() == 1 and garagem.no_estoque("escape_rua", "paralela"), "o escape que saiu foi para o estoque")
	await _tecla("ui_left") # volta ao da Paralela, que está no estoque
	await _tecla("ui_accept")
	_conferir(carro.montagem.marca("escape").id() == "paralela", "instala do estoque")
	_conferir(garagem.estoque.size() == 1 and garagem.no_estoque("escape_rua", "furia"), "o estoque troca uma peça pela outra")
	var desempenho_salvo: Dictionary = (((Salvamento.ler("garagem").get("carros", {}) as Dictionary).get("montana_tropeiro", {})) as Dictionary).get("desempenho", {})
	_conferir(((desempenho_salvo.get("pecas", {}) as Dictionary).get("escape", {}) as Dictionary).get("marca", "") == "paralela", "montagem salva")
	_conferir((Salvamento.ler("garagem").get("estoque", []) as Array).size() == 1, "estoque salvo")
	# Ajuste de altura: sem peça de suspensão, só a faixa de fábrica.
	var linha_altura := menu.linhas.find("ajuste:altura")
	for _i in linha_altura - linha_escape:
		await _tecla("ui_down")
	var curso_antes := carro.preparacao_final.curso_suspensao
	await _tecla("ui_left")
	await _tecla("ui_left") # já no limite: não passa da faixa de fábrica
	_conferir(is_equal_approx(float(carro.montagem.ajustes.get("altura", 0.0)), -Ajustes.AMPLITUDES[0]), "altura limitada à faixa de fábrica")
	_conferir(carro.preparacao_final.curso_suspensao < curso_antes, "ajuste de altura baixa o carro na hora")
	var ajustes_salvos: Dictionary = (((((Salvamento.ler("garagem").get("carros", {}) as Dictionary).get("montana_tropeiro", {})) as Dictionary).get("desempenho", {})) as Dictionary).get("ajustes", {})
	_conferir(ajustes_salvos.has("altura"), "ajuste salvo")
	for _i in menu.linhas.size() - 1 - linha_altura:
		await _tecla("ui_down") # até a última linha
	_conferir(menu._primeira > 0 and menu._primeira + MenuGaragem.VISIVEIS == menu.linhas.size(), "o menu rola até a última linha")
	await _tecla("ui_down") # volta ao topo (Carro)
	_conferir(menu._linha == 0 and menu._primeira == 0, "da última linha volta à primeira")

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
	_conferir(outra.montagem_atual().peca("escape") != null and outra.montagem_atual().marca("escape").id() == "paralela", "save carrega a montagem")
	_conferir(outra.estoque.size() == 1 and outra.no_estoque("escape_rua", "furia"), "save carrega o estoque")
	_conferir(is_equal_approx(float(outra.montagem_atual().ajustes.get("altura", 0.0)), -Ajustes.AMPLITUDES[0]), "save carrega os ajustes")
	outra.escolher(2)
	_conferir(outra.personalizacao_atual().peca("aros") == "colmeia_bronze", "save carrega as peças")
	_conferir(outra.montagem_atual().esta_vazia(), "cada carro tem a sua montagem")

	# Catálogo: todo modelo tem ao menos duas peças próprias de aerofólio, faróis e lanternas.
	var catalogo := PecaVisual.carregar_todas()
	for m: ModeloCarro in ModeloCarro.carregar_todos():
		for cat: String in ["aerofolio", "farois", "lanternas"]:
			var proprias := 0
			for p: PecaVisual in catalogo[cat]:
				if not p.carros.is_empty() and p.serve_em(m):
					proprias += 1
			_conferir(proprias >= 2, "%s tem duas peças de %s (%d)" % [m.id(), cat, proprias])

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
