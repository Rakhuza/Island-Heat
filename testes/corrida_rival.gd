extends Node
## Teste da prova com rival: o piloto automático dirige o carro do jogador
## (rota e preparação escolhidas) e o rival corre com a sua IA. Confere que
## os dois chegam, que a colocação bate com os tempos e imprime o placar.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/corrida_rival.tscn -- rota=terra prep=1 ritmo=1.0 [ritmo_rival=0.8]

const LIMITE_S := 240.0

var main: Node
var rota := "terra"
var prep := 1
var ritmo := 1.0
var ritmo_rival := -1.0 # -1 = o do piloto
var t := 0.0
var _iniciado := false
var _resultado: Dictionary = {}


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("rota="):
			rota = a.substr(5)
		elif a.begins_with("prep="):
			prep = int(a.substr(5))
		elif a.begins_with("ritmo="):
			ritmo = float(a.substr(6))
		elif a.begins_with("ritmo_rival="):
			ritmo_rival = float(a.substr(12))
	Salvamento.modo_teste() # não mexe no save do jogador
	main = load("res://main.tscn").instantiate()
	main.forcar_rivais = true # sem precisar falar com o Dimas no posto
	add_child(main)


func _physics_process(delta: float) -> void:
	var corrida: GerenciadorCorrida = main.corrida
	if not _iniciado:
		_iniciado = true
		main.escolher_preparacao(prep)
		var ia := ControladorIA.new()
		ia.caminho = (main.trecho as Trecho).linha_de_corrida(rota)
		ia.ritmo = ritmo
		(main.carro as Carro).definir_controlador(ia)
		if ritmo_rival > 0.0:
			((main.rival as Carro).controlador as ControladorIA).ritmo = ritmo_rival
		corrida.terminou.connect(func(r: Dictionary) -> void: _resultado = r)
		return
	t += delta
	var lista := corrida.classificacao()
	var todos := lista.all(func(c: Dictionary) -> bool: return float(c["tempo"]) >= 0.0)
	if todos and not _resultado.is_empty():
		var ok: bool = int(_resultado["participantes"]) == 2 and float(lista[0]["tempo"]) <= float(lista[1]["tempo"])
		for i in lista.size():
			print("PLACAR %dº %s %.2f" % [i + 1, lista[i]["nome"], lista[i]["tempo"]])
		print("POSICAO_JOGADOR %d" % int(_resultado["posicao"]))
		print("RIVAL OK" if ok else "RIVAL FALHA")
		get_tree().quit(0 if ok else 1)
	elif t > LIMITE_S:
		for c in lista:
			print("PLACAR %s %.2f" % [c["nome"], c["tempo"]])
		var rival: Carro = main.rival
		print("RIVAL FALHA: tempo esgotado; rival em ", rival.global_position)
		get_tree().quit(1)
