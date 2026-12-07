extends Node3D
## Teste da RodaVeiculo fora do Carro (docs/caminhoes.md, etapa 2): um corpo de
## 8 t com seis rodas sem motor, como será a carreta, num chão de asfalto. Ele
## assenta nas seis rodas, rola solto perdendo pouca velocidade e, com freio
## nas seis, para numa distância de caminhão.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/roda.tscn

const MASSA := 8000.0
## Três eixos atrás, como um semirreboque (frente = -Z).
const POSICOES := [
	Vector3(-1.0, -0.3, 1.5), Vector3(1.0, -0.3, 1.5),
	Vector3(-1.0, -0.3, 2.9), Vector3(1.0, -0.3, 2.9),
	Vector3(-1.0, -0.3, -2.9), Vector3(1.0, -0.3, -2.9),
]
const VELOCIDADE := 15.0 # m/s (54 km/h)
## Força de freio de cada roda: 0,5 g do corpo dividido nas seis.
const FREIO_RODA := MASSA * 9.8 * 0.5 / 6.0

var _corpo := RigidBody3D.new()
var _rodas: Array[RodaVeiculo] = []
var _quadro := RodaVeiculo.Quadro.new()
var _preparacao := Preparacao.new()
var _n := 0
var _freando := false
var _inicio_freio := Vector3.ZERO
var _v_solto := 0.0
var _falhas: Array[String] = []


func _ready() -> void:
	var chao := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	var caixa := BoxShape3D.new()
	caixa.size = Vector3(40, 1, 600)
	forma.shape = caixa
	chao.add_child(forma)
	chao.position = Vector3(0, -0.5, -250)
	chao.set_meta("piso", Pisos.ASFALTO)
	add_child(chao)

	_preparacao.curso_suspensao = 0.3
	_preparacao.rigidez_mola = 160000.0
	_preparacao.amortecimento = 16000.0
	_corpo.mass = MASSA
	_corpo.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	_corpo.center_of_mass = Vector3(0, -0.2, 0)
	_corpo.can_sleep = false
	_corpo.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	_corpo.linear_damp = 0.0
	var forma_corpo := CollisionShape3D.new()
	var caixa_corpo := BoxShape3D.new()
	caixa_corpo.size = Vector3(2.4, 1.0, 8.0)
	forma_corpo.shape = caixa_corpo
	forma_corpo.position = Vector3(0, 0.4, 0)
	_corpo.add_child(forma_corpo)
	_corpo.position = Vector3(0, 0.9, 0)
	add_child(_corpo)
	for posicao: Vector3 in POSICOES:
		_rodas.append(RodaVeiculo.new(posicao, 0.5, false))


func _physics_process(delta: float) -> void:
	_n += 1
	var q := _quadro
	q.corpo = _corpo
	q.espaco = get_world_3d().direct_space_state
	q.delta = delta
	q.up = _corpo.global_transform.basis.y
	q.frente = -_corpo.global_transform.basis.z
	q.preparacao = _preparacao
	q.massa = MASSA
	q.massa_roda = MASSA / _rodas.size()
	for i in _rodas.size():
		_rodas[i].simular(q, 0.0, FREIO_RODA if _freando else 0.0, 0.0)

	if _n == 240:
		var no_chao := 0
		for roda in _rodas:
			no_chao += 1 if roda.no_chao else 0
		_conferir(no_chao == 6, "assenta nas seis rodas (%d no chão)" % no_chao)
		var dist := _rodas[0].distancia
		_conferir(dist > 0.4 and dist < 0.8, "a mola segura as 8 t (%.2f m do ponto ao chão, curso 0,3 + raio 0,5)" % dist)
		_corpo.linear_velocity = Vector3(0, 0, -VELOCIDADE)
	elif _n == 360:
		_v_solto = _corpo.linear_velocity.length()
		_conferir(_v_solto > VELOCIDADE * 0.97, "rola solto perdendo pouco (%.1f m/s depois de 1 s)" % _v_solto)
		_conferir(_rodas[0].giro > 1.0, "as rodas giram rolando")
		_freando = true
		_inicio_freio = _corpo.global_position
	elif _freando and _corpo.linear_velocity.length() < 0.1:
		var parada := _corpo.global_position.distance_to(_inicio_freio)
		# A 0,5 g, de 15 m/s: v² / (2 a) ≈ 23 m.
		_conferir(parada > 18.0 and parada < 30.0, "freando nas seis rodas, para em %.1f m" % parada)
		_terminar(parada)
	elif _n > 1200:
		_falhas.append("não parou")
		_terminar(0.0)


func _terminar(parada: float) -> void:
	if _falhas.is_empty():
		print("RODA OK (solto: %.2f m/s depois de 1 s; freando: parou em %.1f m)" % [_v_solto, parada])
		get_tree().quit()
	else:
		for f in _falhas:
			print("FALHA: ", f)
		get_tree().quit(1)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
