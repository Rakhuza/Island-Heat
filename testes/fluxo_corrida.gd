extends Node
## Teste do fluxo da prova sem dirigir: teleporta o carro para fora da
## garagem (larga), para o meio da rota de terra (detecta a rota) e para o
## mirante (chega). Depois confere o painel, a volta à garagem, a troca de
## preparação, o horário do encontro no posto e o desafio do Dimas.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/fluxo_corrida.tscn

var main: Node
var _quadro := 0
var _falhas: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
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
			_conferir(main.rivais.is_empty(), "sem rival antes do desafio")
			Relogio.definir(15.0)
			carro.teleportar(Transform3D(Basis(), tr.marcador("posto_trevo") + Vector3(0, 1.2, 2)))
		120:
			var posto: PontoEncontro = main.encontros[0]
			_conferir(posto.carros_estacionados() == 0, "posto vazio às 15h")
			_conferir(not posto.pode_interagir(), "não dá para falar com ninguém às 15h")
			Relogio.definir(20.0)
		140:
			var posto: PontoEncontro = main.encontros[0]
			_conferir(posto.carros_estacionados() == 2, "Dimas e um figurante no posto às 20h")
			_conferir(posto.pode_interagir(), "dá para falar com o Dimas às 20h")
			main.interagir()
			_conferir(main.rivais.size() == 1, "o desafio põe o Dimas na prova")
			_conferir((Salvamento.ler("progresso").get("rivais", []) as Array).has("dimas"), "o desafio fica salvo")
			_conferir(posto.carros_estacionados() == 1, "o Dimas sai do posto")
		170:
			_conferir(carro.global_position.distance_to(tr.transform_largada().origin) < 3.0, "volta à garagem depois do desafio")
			_conferir(corrida.estado == GerenciadorCorrida.Estado.AGUARDANDO, "aguardando a largada com o rival")
			_conferir((main.rival as Carro).global_position.distance_to(tr.transform_largada(1).origin) < 3.0, "rival na vaga ao lado")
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
