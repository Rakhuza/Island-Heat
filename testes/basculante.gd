extends Node3D
## Teste do implemento basculante (docs/caminhoes.md), com o Imbuia Jatobá:
## vazio, o caminhão tem a massa da ficha; cheio, soma a carga, acelera menos e
## freia mais longe; a caçamba só se mexe parada, sobe e desce no tempo dela e
## ergue o centro de massa; no plano, cheio e erguido, fica de pé; num terreno
## inclinado de lado em que fica de pé com ela deitada, tomba com ela erguida;
## ao trocar de modelo, o implemento é o do modelo novo. O modelo 3D acompanha.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/basculante.tscn

const JATOBA := preload("res://veiculos/dados/modelos/imbuia_jatoba.tres")
const SABIA := preload("res://veiculos/dados/modelos/vetra_sabia.tres")
## Inclinação lateral do terreno torto, em graus.
const INCLINACAO := 20.0


class PilotoTeste extends ControladorPiloto:
	var acelerar := 0.0
	var frear := 0.0
	var mexer := false
	var mao := false

	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.acelerar = acelerar
		comando.frear = frear
		comando.rampas = mexer
		comando.freio_de_mao = mao


var _falhas: Array[String] = []
var _medidas: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	_chao(Vector3.ZERO, 0.0)
	_chao(Vector3(200, 0, 0), INCLINACAO)
	_rodar()


func _chao(posicao: Vector3, graus: float) -> void:
	var chao := StaticBody3D.new()
	chao.set_meta("piso", Pisos.ASFALTO)
	var forma := CollisionShape3D.new()
	var caixa := BoxShape3D.new()
	caixa.size = Vector3(120, 1, 2000)
	forma.shape = caixa
	forma.position = Vector3(0, -0.5, 0)
	chao.add_child(forma)
	chao.rotation_degrees = Vector3(0, 0, graus)
	chao.position = posicao
	add_child(chao)


func _caminhao(posicao: Vector3, graus := 0.0) -> Carro:
	var c := (load("res://veiculos/carro/carro.tscn") as PackedScene).instantiate() as Carro
	c.modelo = JATOBA
	c.transform = Transform3D(Basis(Vector3.BACK, deg_to_rad(graus)), posicao + Basis(Vector3.BACK, deg_to_rad(graus)) * Vector3(0, 0.95, 0))
	add_child(c)
	c.definir_controlador(PilotoTeste.new())
	return c


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _apertar(c: Carro) -> void:
	(c.controlador as PilotoTeste).mexer = true
	await _quadros(2)
	(c.controlador as PilotoTeste).mexer = false


func _rodar() -> void:
	var vazio := _caminhao(Vector3(-20, 0, 500))
	var cheio := _caminhao(Vector3(0, 0, 500))
	await _quadros(2)
	var b := cheio.implemento as Basculante
	_conferir(b != null, "o Jatobá tem a caçamba basculante")
	b.carregar(99999.0, "terra")
	await _quadros(240)
	_conferir(is_equal_approx(vazio.mass, JATOBA.massa), "vazio, a massa da ficha (%.0f kg)" % vazio.mass)
	_conferir(is_equal_approx(cheio.mass, JATOBA.massa + 13000.0), "cheio, soma a carga máxima (%.0f kg)" % cheio.mass)
	_conferir(cheio.rodas_no_chao == 4 and cheio.linear_velocity.length() < 0.05, "cheio e parado, assenta nas rodas")
	_conferir(cheio.global_position.y < vazio.global_position.y - 0.02, "cheio, a suspensão abaixa")
	_medidas.append("altura %.2f/%.2f m" % [vazio.global_position.y, cheio.global_position.y])

	# Subir a caçamba, parado.
	var antes := cheio.center_of_mass
	var estavel := cheio.estabilidade()
	await _apertar(cheio)
	await _quadros(int(120 * 3.5))
	_conferir(b.angulo > 15.0 and b.angulo < 35.0, "na metade do tempo, a caçamba está no meio (%.0f°)" % b.angulo)
	await _quadros(int(120 * 4.0))
	_conferir(is_equal_approx(b.angulo, 48.0), "a caçamba sobe inteira (%.0f°)" % b.angulo)
	_conferir(cheio.center_of_mass.y > antes.y + 0.5, "erguida, o centro de massa sobe (%.2f → %.2f m)" % [antes.y, cheio.center_of_mass.y])
	_conferir(cheio.estabilidade() < estavel * 0.8, "erguida, fica menos estável (%.2f → %.2f)" % [estavel, cheio.estabilidade()])
	_medidas.append("estabilidade %.2f deitada, %.2f erguida" % [estavel, cheio.estabilidade()])
	_conferir(cheio.global_basis.y.dot(Vector3.UP) > 0.99 and cheio.rodas_no_chao == 4, "no plano, cheio e erguido, fica de pé")
	var visual := cheio.get_node("Visual") as Node3D
	var cacamba := visual.find_child("cacamba", true, false) as Node3D
	_conferir(absf(rad_to_deg(cacamba.rotation.x) - 48.0) < 1.0, "a caçamba do modelo 3D acompanha")
	var pistao := visual.find_child("pistao", true, false) as Node3D
	_conferir(pistao.transform.basis.y.length() > 2.0, "o pistão estica (%.1f m)" % pistao.transform.basis.y.length())
	await _apertar(cheio)
	await _quadros(int(120 * 7.3))
	_conferir(is_zero_approx(b.angulo) and cheio.center_of_mass.is_equal_approx(antes), "a caçamba desce e tudo volta ao lugar")

	# Vazio e cheio, acelerar e frear.
	for c: Carro in [vazio, cheio]:
		(c.controlador as PilotoTeste).acelerar = 1.0
	await _quadros(120 * 12)
	var vv := vazio.velocidade_kmh()
	var vc := cheio.velocidade_kmh()
	_conferir(vc < vv - 8.0, "cheio, acelera menos (%.0f contra %.0f km/h em 12 s)" % [vc, vv])
	await _apertar(cheio)
	_conferir(not b.subindo and is_zero_approx(b.angulo), "andando, a caçamba não se mexe")
	var parada: Array[float] = []
	for c: Carro in [vazio, cheio]:
		while c.velocidade_kmh() < 60.0 and c.global_position.z > -900.0:
			await get_tree().physics_frame
		(c.controlador as PilotoTeste).acelerar = 0.0
		(c.controlador as PilotoTeste).frear = 1.0
		var de := c.global_position
		while c.velocidade_kmh() > 1.0:
			await get_tree().physics_frame
		parada.append(de.distance_to(c.global_position))
		(c.controlador as PilotoTeste).frear = 0.0
		(c.controlador as PilotoTeste).mao = true
	_conferir(parada[1] > parada[0] * 1.3, "cheio, freia mais longe (%.0f contra %.0f m)" % [parada[1], parada[0]])
	_medidas.append("em 12 s, %.0f km/h vazio e %.0f cheio; para em %.0f e %.0f m" % [vv, vc, parada[0], parada[1]])

	# Terreno torto: de pé com a caçamba deitada, tomba com ela erguida.
	var torto := _caminhao(Vector3(200, 0, 0), INCLINACAO)
	# Sem freio de mão, que solta a aderência de trás e o deixaria escorregar.
	await _quadros(2)
	torto.implemento.carregar(13000.0, "pedra")
	await _quadros(120 * 4)
	var limite := cos(deg_to_rad(INCLINACAO + 12.0))
	_conferir(torto.global_basis.y.dot(Vector3.UP) > limite, "no terreno torto, com a caçamba deitada, fica de pé")
	await _apertar(torto)
	await _quadros(120 * 12)
	_conferir(torto.global_basis.y.dot(Vector3.UP) < 0.6, "no terreno torto, com a caçamba erguida, tomba (%.2f)" % torto.global_basis.y.dot(Vector3.UP))

	vazio.trocar_modelo(SABIA)
	_conferir(vazio.implemento == null and is_equal_approx(vazio.mass, SABIA.massa), "trocando por um carro, a caçamba vai embora")
	_terminar()


func _terminar() -> void:
	if _falhas.is_empty():
		print("BASCULANTE OK (%s)" % "; ".join(_medidas))
		get_tree().quit()
	else:
		for f in _falhas:
			print("FALHA: ", f)
		print("medidas: ", "; ".join(_medidas))
		get_tree().quit(1)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
