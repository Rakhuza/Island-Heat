class_name CarroVisual
extends Node3D
## Aparência do carro. Fica como filho do Carro e só lê o estado dele:
## posição e giro das rodas, direção e freio.
## Desenha o modelo 3D do ModeloCarro do carro (rodas na suspensão, cor da
## pintura, lanternas que acendem ao frear). Sem modelo, desenha um graybox.

## Nós das rodas no modelo 3D, na mesma ordem de Carro.POSICOES.
const RODAS_MODELO := ["roda_de", "roda_dd", "roda_te", "roda_td"]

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
	var dados := _carro.modelo if _carro.modelo else ModeloCarro.new()
	var modelo: Node3D = null
	if dados.cena:
		modelo = dados.cena.instantiate()
		modelo.name = "Modelo"
		modelo.position = Vector3(0, dados.altura_chao, 0)
		add_child(modelo)
		_pintar(modelo, dados.cor_pintura)
		_preparar_lanternas(modelo)
	else:
		_montar_graybox(dados.cor_pintura)

	var altura_farol := 0.04 if modelo else 0.1
	for lado: float in [-0.6, 0.6]:
		var luz := SpotLight3D.new()
		luz.position = Vector3(lado, altura_farol, -2.1)
		luz.spot_range = 60.0
		luz.spot_angle = 28.0
		luz.light_energy = 6.0
		luz.light_color = Color(1, 0.95, 0.85)
		luz.rotation_degrees = Vector3(-4, 0, 0)
		add_child(luz)

	for i in 4:
		var pivo := Node3D.new()
		pivo.position = Carro.POSICOES[i]
		add_child(pivo)
		var giro := Node3D.new()
		pivo.add_child(giro)
		_pivos.append(pivo)
		_giros.append(giro)
		var roda: Node3D = modelo.find_child(RODAS_MODELO[i], true, false) as Node3D if modelo else null
		if roda:
			# A roda passa a seguir a suspensão e a direção. O modelo pode pôr a
			# roda um pouco para dentro da posição da física (só no visual).
			var dx := roda.position.x - float(Carro.POSICOES[i].x)
			roda.get_parent().remove_child(roda)
			giro.add_child(roda)
			roda.transform = Transform3D(Basis.IDENTITY, Vector3(dx, 0, 0))
		else:
			_roda_graybox(giro)


## Troca a cor do material "pintura" do modelo.
func _pintar(modelo: Node3D, cor: Color) -> void:
	for no in modelo.find_children("*", "MeshInstance3D", true, false):
		var mi := no as MeshInstance3D
		for s in mi.mesh.get_surface_count():
			var mat := mi.mesh.surface_get_material(s) as StandardMaterial3D
			if mat and mat.resource_name == "pintura":
				var nova := mat.duplicate() as StandardMaterial3D
				nova.albedo_color = cor
				mi.set_surface_override_material(s, nova)


## A luz de freio usa a textura das lanternas do modelo, com brilho vermelho.
func _preparar_lanternas(modelo: Node3D) -> void:
	var lanternas := modelo.find_child("lanternas", true, false) as MeshInstance3D
	var base := lanternas.get_active_material(0) as StandardMaterial3D if lanternas else null
	_luz_freio = base.duplicate() as StandardMaterial3D if base else StandardMaterial3D.new()
	_luz_freio.emission_enabled = true
	_luz_freio.emission = Color(1, 0.12, 0.08)
	if lanternas:
		lanternas.material_override = _luz_freio


func _montar_graybox(cor: Color) -> void:
	var pintura := StandardMaterial3D.new()
	pintura.albedo_color = cor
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


func _roda_graybox(giro: Node3D) -> void:
	var borracha := StandardMaterial3D.new()
	borracha.albedo_color = Color(0.06, 0.06, 0.06)
	var aro := StandardMaterial3D.new()
	aro.albedo_color = Color(0.75, 0.75, 0.78)
	aro.metallic = 0.8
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


func _caixa(tamanho: Vector3, pos: Vector3, mat: Material) -> void:
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = tamanho
	m.mesh = b
	m.position = pos
	m.material_override = mat
	add_child(m)
