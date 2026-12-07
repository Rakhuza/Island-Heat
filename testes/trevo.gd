extends Node
## Teste do trevo: a IA sai da garagem, sobe a avenida, pega a alça e entra na
## rodovia. Confere que o carro chega à pista da rodovia sem ficar preso.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/trevo.tscn

const LIMITE_S := 60.0

var main: Node
var t := 0.0
var _iniciado := false


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	main = load("res://main.tscn").instantiate()
	main.com_rival = false
	main.com_veiculos_mundo = false
	add_child(main)


func _physics_process(delta: float) -> void:
	var carro: Carro = main.carro
	if not _iniciado:
		_iniciado = true
		var linha := PackedVector3Array([Vector3(2, 0, 0), Vector3(3, 0, -8)])
		for z in range(-16, -100, -4):
			linha.append(Vector3(0, 0, z))
		for x in range(4, 112, 4):
			linha.append(Vector3(x, 0, -100))
		for p: Vector3 in Trecho.ALCA_TREVO:
			linha.append(p)
		for z in range(-330, -440, -10):
			linha.append(Vector3(147, 8.6, z))
		var ia := ControladorIA.new()
		ia.caminho = linha
		carro.definir_controlador(ia)
		return
	t += delta
	var pos := carro.global_position
	if pos.z < -400.0:
		var na_pista := pos.y > Trecho.RODOVIA_ALTURA and absf(pos.x - Trecho.RODOVIA_X) < 9.0
		print("TREVO OK %.1f s" % t if na_pista else "TREVO FALHA: fora da pista em %s" % pos)
		get_tree().quit(0 if na_pista else 1)
	elif t > LIMITE_S:
		print("TREVO FALHA: preso em ", pos)
		get_tree().quit(1)
