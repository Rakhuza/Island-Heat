class_name VeiculoSimples
extends AnimatableBody3D
## Um carro do tráfego comum: só o modelo 3D, pintado, com uma caixa de
## colisão, movido por quem o controla (sem rodas simuladas, suspensão, pneus
## nem motor). Custa quase nada: o jogador bate nele como num obstáculo que
## anda, e ele não é empurrado. As rodas giram pela distância andada; à noite,
## acendem as lentes dos faróis e as lanternas (sem luz de verdade, que custa
## caro). A partir de DISTANCIA_LONGE da câmera, vira uma malha só (duas
## chamadas de desenho em vez de umas 37).
##
## Contrato: montar(modelo, cor); posicionar(no_chao, frente, metros) põe o
## carro com as rodas no ponto `no_chao`, olhando para `frente` (com a rampa),
## e gira as rodas pelos metros andados; luzes(farois, freio). Oferece modelo,
## comprimento e largura.

## As rodas do modelo; as duas últimas só existem nos caminhões 6x4.
const RODAS := ["roda_de", "roda_dd", "roda_te", "roda_td", "roda_te2", "roda_td2"]
## A partir desta distância (m) da câmera, o modelo completo (umas 37
## superfícies, cada uma uma chamada de desenho) dá lugar à versão de longe:
## uma malha só, com duas superfícies (a pintura e o resto, com a cor média de
## cada material nos vértices). Quem troca é a própria Godot (visibility range).
const DISTANCIA_LONGE := 70.0
const MATERIAIS_FAROL := ["farol", "neblina", "assinatura_clara"]

## Medidas do modelo 3D (chão e caixa) por id do modelo, calculadas uma vez.
static var _medidas := {}
## Malha de longe por id do modelo, e a cor média de cada material.
static var _longe := {}
static var _cores := {}
static var _material_resto: StandardMaterial3D

var modelo: ModeloCarro
var comprimento := 4.0
var largura := 1.7

var _rodas: Array[Node3D] = []
var _giro_base: Array[Basis] = []
var _angulo := 0.0
var _lentes: Array[StandardMaterial3D] = []
var _lanterna: StandardMaterial3D
var _raio := 0.33
var _farois := false
var _freio := false


func _init() -> void:
	collision_layer = 2 # como os carros: o jogador bate nele
	collision_mask = 0 # ele não reage a nada
	sync_to_physics = true


func montar(m: ModeloCarro, cor: Color) -> void:
	modelo = m
	_raio = m.raio_roda
	var visual := m.cena_modelo.instantiate() as Node3D
	visual.name = "Modelo"
	add_child(visual)
	var med := _medir(m, visual)
	var longe := _malha_longe(m, visual)
	CarroVisual.pintar_modelo(visual, cor)
	# A origem do VeiculoSimples fica no chão, entre as rodas.
	visual.position = Vector3(0, -float(med["chao"]), 0)
	for no in visual.find_children("*", "GeometryInstance3D", true, false):
		(no as GeometryInstance3D).visibility_range_end = DISTANCIA_LONGE
	var malha_longe := MeshInstance3D.new()
	malha_longe.name = "Longe"
	malha_longe.mesh = longe
	malha_longe.position = visual.position
	malha_longe.visibility_range_begin = DISTANCIA_LONGE
	var pintura := StandardMaterial3D.new()
	pintura.albedo_color = cor
	pintura.roughness = 0.5
	malha_longe.set_surface_override_material(0, pintura)
	malha_longe.set_surface_override_material(1, _resto())
	add_child(malha_longe)
	var caixa: AABB = med["caixa"]
	comprimento = caixa.size.z
	largura = caixa.size.x
	var forma := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(caixa.size.x, maxf(caixa.size.y - 0.25, 0.5), caixa.size.z)
	forma.shape = box
	forma.position = caixa.get_center() - Vector3(0, float(med["chao"]) - 0.125, 0)
	add_child(forma)
	for nome: String in RODAS:
		var roda := visual.find_child(nome, true, false) as Node3D
		if roda != null:
			_rodas.append(roda)
			_giro_base.append(roda.basis)
	_preparar_luzes(visual)


## Põe as rodas no chão em `no_chao`, olhando para `frente`, e gira as rodas.
func posicionar(no_chao: Vector3, frente: Vector3, metros: float) -> void:
	var base := global_basis
	if frente.length_squared() > 0.0001:
		base = Basis.looking_at(frente.normalized(), Vector3.UP)
	global_transform = Transform3D(base, no_chao)
	if metros != 0.0:
		_angulo = fmod(_angulo - metros / _raio, TAU)
		var giro := Basis(Vector3.RIGHT, _angulo)
		for i in _rodas.size():
			_rodas[i].basis = _giro_base[i] * giro


func luzes(farois: bool, freio: bool) -> void:
	if farois == _farois and freio == _freio:
		return
	if farois != _farois:
		for l in _lentes:
			l.emission_enabled = farois
	_farois = farois
	_freio = freio
	if _lanterna != null:
		_lanterna.emission_energy_multiplier = 4.0 if freio else (0.6 if farois else 0.0)


func _preparar_luzes(raiz: Node) -> void:
	for no in raiz.find_children("*", "MeshInstance3D", true, false):
		var malha := no as MeshInstance3D
		for i in malha.get_surface_override_material_count():
			var material := malha.get_active_material(i) as StandardMaterial3D
			if material != null and (material.resource_name in MATERIAIS_FAROL or material.resource_name.begins_with("lente_")):
				var lente := material.duplicate() as StandardMaterial3D
				lente.emission_enabled = false
				malha.set_surface_override_material(i, lente)
				_lentes.append(lente)
	var lanternas := raiz.find_child("lanternas", true, false) as MeshInstance3D
	if lanternas != null:
		var base := lanternas.get_active_material(0) as StandardMaterial3D
		_lanterna = base.duplicate() if base != null else StandardMaterial3D.new()
		_lanterna.emission_enabled = true
		_lanterna.emission = Color(1, 0.12, 0.08)
		_lanterna.emission_energy_multiplier = 0.0
		lanternas.material_override = _lanterna


## A versão de longe do modelo: todas as superfícies numa malha só, com a
## pintura na superfície 0 e o resto (cor média de cada material nos
## vértices) na 1. Feita uma vez por modelo.
static func _malha_longe(m: ModeloCarro, visual: Node3D) -> ArrayMesh:
	if _longe.has(m.id()):
		return _longe[m.id()]
	var pintura := SurfaceTool.new()
	pintura.begin(Mesh.PRIMITIVE_TRIANGLES)
	var resto := SurfaceTool.new()
	resto.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tem := [false, false]
	for no in visual.find_children("*", "MeshInstance3D", true, false):
		var mi := no as MeshInstance3D
		if mi.mesh == null or not mi.visible:
			continue
		var t := _no_modelo(mi, visual)
		for sup in mi.mesh.get_surface_count():
			if mi.mesh.surface_get_primitive_type(sup) != Mesh.PRIMITIVE_TRIANGLES:
				continue
			var mat := mi.get_active_material(sup)
			var e_pintura := mat != null and mat.resource_name == CarroVisual.MATERIAL_PINTURA
			var destino := pintura if e_pintura else resto
			tem[0 if e_pintura else 1] = true
			var cor := Color.WHITE if e_pintura else _cor_media(mat)
			var arrays := mi.mesh.surface_get_arrays(sup)
			var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var normais: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
			var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
			if indices.is_empty():
				indices.resize(vertices.size())
				for k in vertices.size():
					indices[k] = k
			for k in indices:
				destino.set_color(cor)
				if not normais.is_empty():
					destino.set_normal((t.basis * normais[k]).normalized())
				destino.add_vertex(t * vertices[k])
	var malha := ArrayMesh.new()
	# Sempre as duas superfícies, na mesma ordem (um triângulo vazio se faltar).
	for k in 2:
		var st: SurfaceTool = pintura if k == 0 else resto
		if not tem[k]:
			for v in 3:
				st.set_color(Color.BLACK)
				st.add_vertex(Vector3.ZERO)
		st.index()
		st.commit(malha)
	_longe[m.id()] = malha
	return malha


## Cor média de um material: a cor dele vezes a média da textura, se houver.
static func _cor_media(mat: Material) -> Color:
	var base := mat as BaseMaterial3D
	if base == null:
		return Color(0.3, 0.3, 0.3)
	if _cores.has(base):
		return _cores[base]
	var cor := base.albedo_color
	if base.albedo_texture != null:
		var img := base.albedo_texture.get_image()
		if img != null:
			if img.is_compressed():
				img.decompress()
			img.resize(1, 1, Image.INTERPOLATE_BILINEAR)
			cor *= img.get_pixel(0, 0)
	if base.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
		cor = cor.darkened(0.5) # vidros: escuros e opacos de longe
	cor.a = 1.0
	_cores[base] = cor
	return cor


static func _resto() -> StandardMaterial3D:
	if _material_resto == null:
		_material_resto = StandardMaterial3D.new()
		_material_resto.vertex_color_use_as_albedo = true
		_material_resto.roughness = 0.6
	return _material_resto


## Chão (altura da base das rodas, no espaço do modelo) e caixa do modelo.
static func _medir(m: ModeloCarro, visual: Node3D) -> Dictionary:
	if _medidas.has(m.id()):
		return _medidas[m.id()]
	var caixa := AABB()
	var primeira := true
	for no in visual.find_children("*", "MeshInstance3D", true, false):
		var mi := no as MeshInstance3D
		if mi.mesh == null:
			continue
		var a := _no_modelo(mi, visual) * mi.mesh.get_aabb()
		caixa = a if primeira else caixa.merge(a)
		primeira = false
	var chao := caixa.position.y
	var roda := visual.find_child(RODAS[0], true, false) as Node3D
	if roda != null:
		chao = _no_modelo(roda, visual).origin.y - m.raio_roda
	var med := {"chao": chao, "caixa": caixa}
	_medidas[m.id()] = med
	return med


static func _no_modelo(no: Node3D, raiz: Node3D) -> Transform3D:
	var t := Transform3D.IDENTITY
	var n: Node = no
	while n != null and n != raiz:
		if n is Node3D:
			t = (n as Node3D).transform * t
		n = n.get_parent()
	return t
