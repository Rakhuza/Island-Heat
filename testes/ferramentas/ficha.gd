extends Node
## Ferramenta: mede a ficha de todos os carros numa pista reta e plana.
## Todos aceleram lado a lado; depois freiam. Imprime 0–100 km/h, 60–120 km/h
## (retomada, onde a potência aparece), 400 m, a velocidade máxima alcançada e
## a distância de frenagem de 100 a 0 km/h. -1 = não chegou.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/ferramentas/ficha.tscn -- prep=0 piso=asfalto

const CENA_CARRO := preload("res://veiculos/carro/carro.tscn")
const TEMPO_ACELERANDO := 45.0
const LIMITE := 70.0


class Reto extends ControladorPiloto:
	var frear := false
	var largou := false

	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		if not largou:
			return
		if frear:
			comando.frear = 1.0
		else:
			comando.acelerar = 1.0


var carros: Array[Carro] = []
var medidas: Array[Dictionary] = []
var t := 0.0
var _freando := false


func _ready() -> void:
	var prep := 0
	var piso := Pisos.ASFALTO
	for a in OS.get_cmdline_user_args():
		if a.begins_with("prep="):
			prep = int(a.substr(5))
		elif a.begins_with("piso="):
			piso = a.substr(5)
	var preparacao: Preparacao = Preparacao.carregar_todas()[prep]

	var chao := StaticBody3D.new()
	chao.set_meta("piso", piso)
	var forma := CollisionShape3D.new()
	var caixa := BoxShape3D.new()
	caixa.size = Vector3(400, 1, 12000)
	forma.shape = caixa
	chao.add_child(forma)
	chao.position = Vector3(0, -0.5, -5900)
	add_child(chao)

	var modelos := ModeloCarro.carregar_todos()
	for i in modelos.size():
		var c: Carro = CENA_CARRO.instantiate()
		c.modelo = modelos[i]
		c.aplicar_preparacao(preparacao)
		add_child(c)
		c.global_position = Vector3((i - modelos.size() / 2.0) * 12.0, 1.0, 0)
		c.definir_controlador(Reto.new())
		carros.append(c)
		medidas.append({"t60": -1.0, "t120": -1.0, "t100": -1.0, "t400": -1.0, "vmax": 0.0, "freio_ini": Vector3.ZERO, "freio": -1.0})
	print("Preparação: %s   piso: %s" % [preparacao.nome, piso])


func _physics_process(delta: float) -> void:
	t += delta
	if t < 1.0:
		return # deixa a suspensão assentar
	if t - delta < 1.0:
		for c in carros:
			(c.controlador as Reto).largou = true
	var tt := t - 1.0
	var todos_parados := _freando
	for i in carros.size():
		var c := carros[i]
		var m := medidas[i]
		var v := c.velocidade_kmh()
		if not _freando:
			if m["t60"] < 0.0 and v >= 60.0:
				m["t60"] = tt
			if m["t120"] < 0.0 and v >= 120.0:
				m["t120"] = tt
			if m["t100"] < 0.0 and v >= 100.0:
				m["t100"] = tt
			if m["t400"] < 0.0 and -c.global_position.z >= 400.0:
				m["t400"] = tt
			m["vmax"] = maxf(m["vmax"], v)
		else:
			if m["freio"] < 0.0:
				if v <= 100.0 and m["freio_ini"] == Vector3.ZERO:
					m["freio_ini"] = c.global_position
				if v < 1.0 and m["freio_ini"] != Vector3.ZERO:
					m["freio"] = c.global_position.distance_to(m["freio_ini"])
				else:
					todos_parados = false
	if not _freando and tt >= TEMPO_ACELERANDO:
		_freando = true
		for c in carros:
			(c.controlador as Reto).frear = true
	if (_freando and todos_parados) or tt > LIMITE:
		_imprimir()
		get_tree().quit()


func _imprimir() -> void:
	print("FICHA %-22s %4s %6s %8s %8s %7s %9s %7s" % ["carro", "cv", "kg", "0-100", "60-120", "400 m", "máx", "100-0"])
	for i in carros.size():
		var mo := carros[i].modelo
		var m := medidas[i]
		var retomada: float = m["t120"] - m["t60"] if m["t120"] > 0.0 else -1.0
		print("FICHA %-22s %4d %6d %7.2fs %7.2fs %6.2fs %4.0f km/h %5.1f m" % [mo.nome_completo(), roundi(mo.potencia),
			roundi(mo.massa), m["t100"], retomada, m["t400"], m["vmax"], m["freio"]])
