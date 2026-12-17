class_name MaterialCaindo
## O material a granel caindo (da bica do pátio ou da caçamba erguida): um
## punhado de cubinhos. Quem usa liga e desliga com emitting e escolhe color.


## Partículas que caem de uma caixa de meio tamanho `area`, por `tempo` segundos.
static func criar(area: Vector3, tempo: float) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.emitting = false
	p.amount = 170
	p.lifetime = tempo
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = area
	p.direction = Vector3.DOWN
	p.spread = 8.0
	p.gravity = Vector3(0, -9.8, 0)
	p.initial_velocity_min = 1.5
	p.initial_velocity_max = 2.5
	p.scale_amount_min = 0.6
	p.scale_amount_max = 1.6
	var cubo := BoxMesh.new()
	cubo.size = Vector3.ONE * 0.08
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 1.0
	cubo.material = m
	p.mesh = cubo
	return p
