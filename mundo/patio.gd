class_name Patio
extends Node3D
## Base dos pátios de trabalho (o de obras e o de cargas): as peças simples de
## que o cenário deles é feito. O chão fica em y = 0 do nó.
##
## Contrato: oferece luzes (para o ciclo do dia); quem herda monta o resto.

const COR_ACO := Color(0.42, 0.45, 0.48)
const COR_CONCRETO := Color(0.6, 0.59, 0.56)

var luzes: Array[Light3D] = []


## Blocos de concreto em volta de um terreno desse tamanho (X, Z), em três
## lados; a leste (+X) fica a entrada.
func _mureta(tamanho: Vector2) -> void:
	var mx := tamanho.x * 0.5
	var mz := tamanho.y * 0.5
	var x := -mx + 1.5
	while x < mx:
		for z: float in [-mz + 0.4, mz - 0.4]:
			_caixa(Vector3(x, 0.45, z), Vector3(2.8, 0.9, 0.6), COR_CONCRETO, true)
		x += 3.0
	var zz := -mz + 1.5
	while zz < mz:
		_caixa(Vector3(-mx + 0.4, 0.45, zz), Vector3(0.6, 0.9, 2.8), COR_CONCRETO, true)
		zz += 3.0


func _poste(p: Vector3) -> void:
	_caixa(p + Vector3(0, 4.0, 0), Vector3(0.25, 8, 0.25), Color(0.3, 0.3, 0.3), false)
	var luz := OmniLight3D.new()
	luz.position = p + Vector3(0, 7.8, 0)
	luz.light_color = Color(1.0, 0.85, 0.6)
	luz.light_energy = 3.0
	luz.omni_range = 26.0
	luzes.append(luz)
	add_child(luz)


## Uma caixa de uma cor, com colisão ou só para ver. Devolve o nó dela.
func _caixa(p: Vector3, tamanho: Vector3, cor: Color, colide: bool, piso := Pisos.ASFALTO) -> Node3D:
	var malha := MeshInstance3D.new()
	var caixa := BoxMesh.new()
	caixa.size = tamanho
	malha.mesh = caixa
	malha.material_override = _cor(cor)
	if not colide:
		malha.position = p
		add_child(malha)
		return malha
	var corpo := StaticBody3D.new()
	corpo.collision_layer = 1
	corpo.collision_mask = 0
	corpo.set_meta("piso", piso)
	corpo.position = p
	corpo.add_child(malha)
	var forma := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = tamanho
	forma.shape = s
	corpo.add_child(forma)
	add_child(corpo)
	return corpo


func _cor(cor: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.roughness = 0.9
	return m


## Letreiro: virado para +X ou -X (lado = 1 ou -1), ou para quem olha (0).
func _placa(p: Vector3, texto: String, cor: Color, tamanho: int, lado := 0.0) -> void:
	var l := Label3D.new()
	l.text = texto
	l.position = p
	l.font_size = tamanho
	l.pixel_size = 0.012 if lado != 0.0 else 0.02
	l.modulate = cor
	l.outline_size = 16
	if lado == 0.0:
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	else:
		l.rotation.y = lado * PI / 2.0
	add_child(l)
