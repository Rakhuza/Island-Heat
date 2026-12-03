extends Node
## Teste do freio e da ré:
## 1) acelera, segura S até parar e continua segurando: a ré deve engatar ~1 s depois de parar.
## 2) solta S, aperta de novo parado: a ré deve engatar na hora.

var main: Node
var t := 0.0
var fase := 0
var t_parou := -1.0
var t_re := -1.0
var t_fase := 0.0

func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	main = load("res://main.tscn").instantiate()
	add_child(main)

func _physics_process(delta: float) -> void:
	t += delta
	t_fase += delta
	var c: Carro = main.carro
	var v := c.velocidade_kmh()
	match fase:
		0: # acelera por 4 s
			Input.action_press("acelerar")
			if t_fase > 4.0:
				Input.action_release("acelerar")
				print("velocidade antes de frear: %.1f km/h" % v)
				_fase(1)
		1: # segura S
			Input.action_press("frear")
			if t_parou < 0 and absf(v) < Carro.VELOCIDADE_PARADO:
				t_parou = t
			if t_re < 0 and c.em_re:
				t_re = t
			if t_parou > 0 and t_re < 0 and t - t_parou < 0.9 and v < -1.0:
				print("FALHA: andou de ré antes de 1 s")
			if t_re > 0 and t - t_re > 1.5:
				print("parou em %.2f s; ré engatou %.2f s depois de parar; velocidade de ré após 1,5 s: %.1f km/h" % [t_parou, t_re - t_parou, v])
				Input.action_release("frear")
				_fase(2)
		2: # solta, acelera um pouco para a frente e para de novo segurando W? Não: freia com freio de mão até parar
			Input.action_press("acelerar")
			if t_fase > 2.5:
				Input.action_release("acelerar")
				_fase(3)
		3: # freia até parar e SOLTA
			Input.action_press("frear")
			if absf(v) < Carro.VELOCIDADE_PARADO and not c.em_re:
				Input.action_release("frear")
				_fase(4)
			elif c.em_re:
				pass
		4: # espera 0,5 s solto, depois aperta S: ré deve engatar na hora
			if t_fase > 0.5:
				Input.action_press("frear")
				if c.em_re:
					print("ré engatou %.3f s depois de apertar S de novo (parado)" % (t_fase - 0.5))
					get_tree().quit()
			if t_fase > 3.0:
				print("FALHA: ré não engatou")
				get_tree().quit()

func _fase(n: int) -> void:
	fase = n
	t_fase = 0.0
