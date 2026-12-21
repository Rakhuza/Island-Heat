extends Node
## Cria as ações de entrada em código, para teclado e controle.
## Assim o project.godot fica simples e os comandos ficam num lugar só.

func _ready() -> void:
	_acao("acelerar", [KEY_W, KEY_UP], [], [[JOY_AXIS_TRIGGER_RIGHT, 1.0]])
	_acao("frear", [KEY_S, KEY_DOWN], [], [[JOY_AXIS_TRIGGER_LEFT, 1.0]])
	_acao("esquerda", [KEY_A, KEY_LEFT], [], [[JOY_AXIS_LEFT_X, -1.0]])
	_acao("direita", [KEY_D, KEY_RIGHT], [], [[JOY_AXIS_LEFT_X, 1.0]])
	_acao("freio_de_mao", [KEY_SPACE], [JOY_BUTTON_A], [])
	_acao("nitro", [KEY_SHIFT], [JOY_BUTTON_X], [])
	_acao("reposicionar", [KEY_R], [JOY_BUTTON_Y], [])
	_acao("voltar_garagem", [KEY_G], [JOY_BUTTON_BACK], [])
	# Comandos exclusivos da câmera livre; os eixos de direção movem a câmera.
	_acao("camera_avancar", [KEY_W, KEY_UP], [], [[JOY_AXIS_LEFT_Y, -1.0]])
	_acao("camera_recuar", [KEY_S, KEY_DOWN], [], [[JOY_AXIS_LEFT_Y, 1.0]])
	_acao("camera_subir", [KEY_SPACE], [], [[JOY_AXIS_TRIGGER_RIGHT, 1.0]])
	_acao("camera_descer", [KEY_SHIFT], [], [[JOY_AXIS_TRIGGER_LEFT, 1.0]])
	_acao("camera_olhar_esquerda", [], [], [[JOY_AXIS_RIGHT_X, -1.0]])
	_acao("camera_olhar_direita", [], [], [[JOY_AXIS_RIGHT_X, 1.0]])
	_acao("camera_olhar_cima", [], [], [[JOY_AXIS_RIGHT_Y, -1.0]])
	_acao("camera_olhar_baixo", [], [], [[JOY_AXIS_RIGHT_Y, 1.0]])
	_acao("farois", [KEY_L], [JOY_BUTTON_DPAD_UP], [])
	_acao("giroflex", [KEY_J], [JOY_BUTTON_LEFT_STICK], [])
	_acao("camera", [KEY_C], [JOY_BUTTON_RIGHT_SHOULDER], [])
	_acao("interagir", [KEY_E], [JOY_BUTTON_B], [])
	_acao("esperar", [KEY_H], [JOY_BUTTON_LEFT_SHOULDER], [])
	_acao("menu_garagem", [KEY_M], [JOY_BUTTON_START], [])
	# R3: o direcional para baixo abre o mapa.
	_acao("engatar", [KEY_T], [JOY_BUTTON_RIGHT_STICK], [])
	_acao("rampas", [KEY_K], [JOY_BUTTON_DPAD_RIGHT], [])
	_acao("trocar_veiculo", [KEY_F], [JOY_BUTTON_DPAD_LEFT], [])
	_acao("mapa", [KEY_TAB], [JOY_BUTTON_DPAD_DOWN], [])
	# Só com o mapa grande aberto (o jogo fica pausado).
	_acao("mapa_aproximar", [KEY_E, KEY_EQUAL, KEY_KP_ADD], [JOY_BUTTON_RIGHT_SHOULDER], [])
	_acao("mapa_afastar", [KEY_Q, KEY_MINUS, KEY_KP_SUBTRACT], [JOY_BUTTON_LEFT_SHOULDER], [])


func _acao(nome: String, teclas: Array, botoes: Array, eixos: Array) -> void:
	if not InputMap.has_action(nome):
		InputMap.add_action(nome, 0.2)
	for k in teclas:
		var ev := InputEventKey.new()
		ev.physical_keycode = k
		InputMap.action_add_event(nome, ev)
	for b in botoes:
		var evb := InputEventJoypadButton.new()
		evb.button_index = b
		InputMap.action_add_event(nome, evb)
	for e in eixos:
		var eva := InputEventJoypadMotion.new()
		eva.axis = e[0]
		eva.axis_value = e[1]
		InputMap.action_add_event(nome, eva)
