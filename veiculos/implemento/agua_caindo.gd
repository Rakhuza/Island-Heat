class_name AguaCaindo
## Água saindo (da barra do caminhão-pipa ou da bica da caixa d'água): gotas
## claras, meio transparentes e esticadas na direção em que caem. Quem usa
## liga e desliga com emitting.


## Partículas que saem de uma caixa de meio tamanho `area`, por `tempo`
## segundos, na `direcao`, com `velocidade` m/s.
static func criar(area: Vector3, tempo: float, direcao: Vector3, velocidade: float) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.emitting = false
	p.amount = 260
	p.lifetime = tempo
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = area
	p.direction = direcao
	p.spread = 14.0
	p.gravity = Vector3(0, -9.8, 0)
	p.initial_velocity_min = velocidade * 0.7
	p.initial_velocity_max = velocidade
	p.scale_amount_min = 0.6
	p.scale_amount_max = 1.3
	p.particle_flag_align_y = true
	# Uma cápsula fina (vista de qualquer lado), em pé na direção em que anda.
	var gota := CapsuleMesh.new()
	gota.radius = 0.014
	gota.height = 0.16
	gota.radial_segments = 4
	gota.rings = 1
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(0.86, 0.92, 0.97, 0.55)
	gota.material = m
	p.mesh = gota
	return p
