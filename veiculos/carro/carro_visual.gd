class_name CarroVisual
extends Node3D
## Aparência do carro (graybox por enquanto). Fica como filho do Carro e só
## lê o estado dele: posição e giro das rodas, direção e freio.
## Trocar o graybox por um modelo 3D é trocar este script, sem tocar na física.

const COR_PINTURA := Color(0.85, 0.32, 0.1)

var _carro: Carro
var _pivos: Array[Node3D] = []  # pivô de esterço de cada roda
var _giros: Array[Node3D] = []  # nó que gira com a roda
var _luz_freio: StandardMaterial3D


func _ready() -> void:
	_carro = get_parent() as Carro
	if _carro == null:
		push_error("CarroVisual precisa ser filho de um Carro.")
		return
	_montar()


func _process(_delta: float) -> void:
	if _carro == null:
		return
	for i in 4:
		var local: Vector3 = Carro.POSICOES[i]
		var pivo := _pivos[i]
		pivo.position = local - Vector3.UP * (_carro.distancia_rodas[i] - Carro.RAIO_RODA)
		if i < 2:
			pivo.rotation.y = -deg_to_rad(_carro.angulo_direcao)
		_giros[i].rotation.x = -_carro.giro_rodas[i]
	_luz_freio.emission_energy_multiplier = 4.0 if _carro.freando else 0.6


func _montar() -> void:
	var pintura := StandardMaterial3D.new()
	pintura.albedo_color = COR_PINTURA
	pintura.metallic = 0.4
	pintura.roughness = 0.35
	_caixa(Vector3(1.75, 0.5, 4.1), Vector3(0, 0.05, 0), pintura)
	var vidro := StandardMaterial3D.new()
	vidro.albedo_color = Color(0.08, 0.1, 0.14)
	vidro.roughness = 0.1
	vidro.metallic = 0.6
	_caixa(Vector3(1.45, 0.45, 1.9), Vector3(0, 0.5, 0.25), vidro)

	var farol := StandardMaterial3D.new()
	farol.albedo_color = Color(1, 0.95, 0.8)
	farol.emission_enabled = true
	farol.emission = Color(1, 0.95, 0.8)
	farol.emission_energy_multiplier = 3.0
	_caixa(Vector3(0.35, 0.12, 0.05), Vector3(-0.6, 0.1, -2.06), farol)
	_caixa(Vector3(0.35, 0.12, 0.05), Vector3(0.6, 0.1, -2.06), farol)
	_luz_freio = StandardMaterial3D.new()
	_luz_freio.albedo_color = Color(0.5, 0.02, 0.02)
	_luz_freio.emission_enabled = true
	_luz_freio.emission = Color(1, 0.05, 0.05)
	_luz_freio.emission_energy_multiplier = 0.6
	_caixa(Vector3(0.4, 0.12, 0.05), Vector3(-0.6, 0.12, 2.06), _luz_freio)
	_caixa(Vector3(0.4, 0.12, 0.05), Vector3(0.6, 0.12, 2.06), _luz_freio)

	for lado: float in [-0.6, 0.6]:
		var luz := SpotLight3D.new()
		luz.position = Vector3(lado, 0.1, -2.1)
		luz.spot_range = 60.0
		luz.spot_angle = 28.0
		luz.light_energy = 6.0
		luz.light_color = Color(1, 0.95, 0.85)
		luz.rotation_degrees = Vector3(-4, 0, 0)
		add_child(luz)

	var borracha := StandardMaterial3D.new()
	borracha.albedo_color = Color(0.06, 0.06, 0.06)
	var aro := StandardMaterial3D.new()
	aro.albedo_color = Color(0.75, 0.75, 0.78)
	aro.metallic = 0.8
	for i in 4:
		var pivo := Node3D.new()
		pivo.position = Carro.POSICOES[i]
		add_child(pivo)
		var giro := Node3D.new()
		pivo.add_child(giro)
		var pneu := MeshInstance3D.new()
		var cil := CylinderMesh.new()
		cil.top_radius = Carro.RAIO_RODA
		cil.bottom_radius = Carro.RAIO_RODA
		cil.height = 0.26
		pneu.mesh = cil
		pneu.material_override = borracha
		pneu.rotation_degrees = Vector3(0, 0, 90)
		giro.add_child(pneu)
		var raio := MeshInstance3D.new()
		var bx := BoxMesh.new()
		bx.size = Vector3(0.27, 0.5, 0.08)
		raio.mesh = bx
		raio.material_override = aro
		giro.add_child(raio)
		_pivos.append(pivo)
		_giros.append(giro)


func _caixa(tamanho: Vector3, pos: Vector3, mat: Material) -> void:
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = tamanho
	m.mesh = b
	m.position = pos
	m.material_override = mat
	add_child(m)
