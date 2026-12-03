extends Node
## Teste do fluxo da prova sem dirigir: teleporta o carro para fora da
## garagem (larga), para o meio da rota de terra (detecta a rota) e para o
## mirante (chega). Depois confere o painel, a volta à garagem e a troca de
## preparação.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/fluxo_corrida.tscn

var main: Node
var _quadro := 0
var _falhas: Array[String] = []


func _ready() -> void:
	main = load("res://main.tscn").instantiate()
	add_child(main)


func _physics_process(_delta: float) -> void:
	_quadro += 1
	var corrida: GerenciadorCorrida = main.corrida
	var carro: Carro = main.carro
	var tr: Trecho = main.trecho
	match _quadro:
		10:
			_conferir(corrida.estado == GerenciadorCorrida.Estado.AGUARDANDO, "começa aguardando")
			carro.teleportar(Transform3D(Basis(), tr.marcador("garagem") + Vector3(0, 1.2, 40)))
		30:
			_conferir(corrida.estado == GerenciadorCorrida.Estado.CORRENDO, "larga ao sair da garagem")
			carro.teleportar(Transform3D(Basis(), tr.marcador("meio_atalho_terra") + Vector3.UP * 1.2))
		50:
			_conferir(corrida.rota == "terra", "detecta a rota de terra")
			carro.teleportar(Transform3D(Basis(), tr.marcador("mirante") + Vector3.UP * 1.2))
		70:
			_conferir(corrida.estado == GerenciadorCorrida.Estado.TERMINADA, "termina no mirante")
			_conferir(main.painel.visible, "mostra o painel de resultado")
			_conferir(main.recordes.melhor(corrida.evento.id, "terra", carro.preparacao.nome) > 0.0, "registra o tempo")
			main.voltar_garagem()
		90:
			_conferir(corrida.estado == GerenciadorCorrida.Estado.AGUARDANDO, "volta a aguardar na garagem")
			_conferir(not main.painel.visible, "esconde o painel")
			var antes: String = carro.preparacao.nome
			var ev := InputEventAction.new()
			ev.action = "trocar_preparacao"
			ev.pressed = true
			get_viewport().push_input(ev)
			_conferir(carro.preparacao.nome != antes, "troca a preparação parado na garagem")
			if _falhas.is_empty():
				print("FLUXO OK")
				get_tree().quit()
			else:
				for f in _falhas:
					print("FALHA: ", f)
				get_tree().quit(1)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
