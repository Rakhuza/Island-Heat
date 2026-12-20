class_name Trecho
extends Node3D
## Monta o primeiro trecho jogável em blocos simples (graybox):
## canto sudeste da capital, Rodovia da serra em viaduto, Estrada antiga (asfalto),
## Atalho de terra e o mirante no meio da serra.
## Tudo é gerado em código para ser fácil de ajustar: mude os pontos das rotas abaixo.
##
## Contrato: oferece estradas com piso, transform_largada() e marcadores nomeados
## (marcador("mirante")), transform_patio_carreta(), carretas_iniciais(), vagas_parada() (a parada
## de caminhões ao lado do posto) e faixas_rodovia() (o tráfego). Não sabe nada de corrida: largada, chegada e
## checkpoints são montados pelo GerenciadorCorrida a partir desses marcadores.

const GARAGEM := Vector3(0, 0, 0)
const MIRANTE := Vector3(900, 55, -260)
const RODOVIA_X := 150.0
const RODOVIA_ALTURA := 8.0
const RODOVIA_COMPRIMENTO := 900.0
## Posto ao lado do trevo, onde acontece o encontro.
const POSTO := Vector3(100, 0, -121)
## Onde a cegonha fica estacionada: na ponta oeste da rua ao norte da
## garagem, virada para leste (fora das rotas das corridas).
const PATIO_CARRETA := Vector3(-85, 0, -60)
## Parada de caminhões a oeste do posto, ao sul da avenida do trevo.
const PARADA_CAMINHOES := Vector3(60, 0, -124)
## Via de serviço dos caminhões: sai da avenida do trevo entre a parada e o
## posto, passa pela descarga de combustível e contorna a parada por trás, de
## volta à avenida. De mão única, para o norte na descarga.
const VIA_SERVICO := [
	Vector3(82.5, 0, -104), Vector3(82.5, 0, -124), Vector3(82.5, 0, -144),
	Vector3(78.7, 0, -153.2), Vector3(69.5, 0, -157), Vector3(58, 0, -157),
	Vector3(46, 0, -157), Vector3(36.8, 0, -153.2), Vector3(33, 0, -144),
	Vector3(33, 0, -124), Vector3(33, 0, -104),
]
## As bocas dos tanques do posto, na beira do pátio dele, à direita da via.
const DESCARGA_POSTO := Vector3(87.2, 0.075, -125)
## Pátio de obras, no fim das ruas a oeste da garagem (a entrada, a leste,
## encosta na ponta delas).
const PATIO_OBRAS := Vector3(-162, 0.07, 90)
## Pátio de cargas, a noroeste da garagem: a entrada, a leste, encosta na
## ponta da rua z = -60 e na da rua de acesso dele (z = -100), que não passa
## pela cegonha.
const PATIO_CARGAS := Vector3(-165, 0.07, -97)
## Afastamento (m) das faixas do tráfego do eixo da rodovia.
const FAIXA_RODOVIA := 4.0

## Alça do trevo: sai do fim da avenida, sobe ao lado da rodovia (longe o bastante
## para não bater no tabuleiro) e entra na pista oeste já na altura dela.
const ALCA_TREVO := [
	Vector3(112, 0, -100), Vector3(124, 0.1, -106), Vector3(130, 0.8, -128),
	Vector3(132, 3.0, -165), Vector3(132, 6.0, -200), Vector3(132.5, 8.3, -232),
	Vector3(134, 8.57, -252), Vector3(140, 8.57, -272), Vector3(146, 8.57, -292),
	Vector3(148, 8.57, -312),
]
## Trecho do guarda-corpo oeste da rodovia aberto para a alça (z mínimo, z máximo).
const ABERTURA_TREVO := Vector2(-320, -255)

## Estrada antiga da serra (asfalto). Começa no fim da rua do bairro.
const ROTA_ASFALTO := [
	Vector3(90, 0, 0), Vector3(150, 0, 0), Vector3(200, 0, 0), Vector3(250, 1, -15),
	Vector3(290, 3, -50), Vector3(285, 5, -100), Vector3(310, 8, -140), Vector3(360, 10, -150),
	Vector3(400, 12, -120), Vector3(440, 14, -90), Vector3(490, 17, -100), Vector3(520, 20, -140),
	Vector3(510, 23, -185), Vector3(540, 27, -220), Vector3(590, 30, -215), Vector3(630, 33, -180),
	Vector3(680, 36, -170), Vector3(720, 39, -192), Vector3(762, 41, -200), Vector3(780, 43, -225),
	Vector3(758, 45, -248), Vector3(748, 46, -272), Vector3(780, 48, -292), Vector3(822, 50, -282),
	Vector3(852, 53, -262), Vector3(878, 55, -260),
]

## Atalho de terra. Começa no fim da avenida que desce do bairro.
const ROTA_TERRA := [
	Vector3(0, 0, 150), Vector3(8, 0, 190), Vector3(45, 0, 215), Vector3(100, 0, 222),
	Vector3(150, 0, 225), Vector3(200, 1, 220), Vector3(250, 3, 200), Vector3(295, 6, 170),
	Vector3(340, 8, 150), Vector3(390, 11, 155), Vector3(440, 15, 130), Vector3(490, 19, 105),
	Vector3(545, 23, 95), Vector3(600, 27, 80), Vector3(650, 31, 55), Vector3(690, 35, 20),
	Vector3(700, 39, -25), Vector3(740, 43, -55), Vector3(790, 46, -75), Vector3(835, 49, -105),
	Vector3(870, 51, -150), Vector3(890, 53, -190), Vector3(900, 55, -215), Vector3(900, 55, -238),
]

const COR_ASFALTO := Color(0.26, 0.26, 0.28)
const COR_TERRA := Color(0.62, 0.45, 0.28)
const COR_RODOVIA := Color(0.24, 0.24, 0.25)
const COR_GRAMA := Color(0.3, 0.5, 0.2)

var pontos_asfalto := PackedVector3Array()
var pontos_terra := PackedVector3Array()
## Posições nomeadas do trecho, usadas por eventos de corrida e encontros.
var marcadores: Dictionary = {}
## Luz do sol e ambiente, para o ciclo de dia e noite.
## Onde os basculantes carregam e despejam.
var patio_obras: PatioObras
## Onde as carretas carregam e descarregam.
var patio_cargas: PatioCargas
## Onde o tanque esvazia.
var descarga_posto: DescargaPosto
var sol: DirectionalLight3D
var ambiente: Environment
## Luzes que acendem à noite (postes, cobertura do posto).
var luzes_noturnas: Array[Light3D] = []
var _pontos_estrada := PackedVector3Array() # todos os pontos de estrada, para o terreno
var _ruido := FastNoiseLite.new()
var _textura_ruido: NoiseTexture2D


func _ready() -> void:
	_ruido.seed = 7
	_ruido.frequency = 0.004
	_textura_ruido = NoiseTexture2D.new()
	var n := FastNoiseLite.new()
	n.frequency = 0.05
	_textura_ruido.noise = n
	_textura_ruido.seamless = true
	_textura_ruido.width = 256
	_textura_ruido.height = 256
	var rampa := Gradient.new()
	rampa.set_color(0, Color(0.8, 0.8, 0.8))
	rampa.set_color(1, Color(1.0, 1.0, 1.0))
	_textura_ruido.color_ramp = rampa

	_ambiente()
	_bairro()
	pontos_asfalto = _estrada(ROTA_ASFALTO, 7.5, Pisos.ASFALTO, COR_ASFALTO, 0.05)
	pontos_terra = _estrada(ROTA_TERRA, 8.0, Pisos.TERRA, COR_TERRA, 0.04)
	_trevo()
	_posto()
	_parada()
	_via_servico()
	_patio_obras()
	_patio_cargas()
	_viaduto()
	_mirante()
	_terreno()
	_placas()
	_marcadores()


# ------------------------------------------------------------ materiais

func _material(cor: Color, escala_textura := 0.08, aspereza := 0.9) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.albedo_texture = _textura_ruido
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3.ONE * escala_textura
	m.roughness = aspereza
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


func _corpo_estatico(nome: String, piso: String) -> StaticBody3D:
	var c := StaticBody3D.new()
	c.name = nome
	c.collision_layer = 1
	c.collision_mask = 0
	c.set_meta("piso", piso)
	add_child(c)
	return c


func _caixa(pos: Vector3, tamanho: Vector3, cor: Color, piso := Pisos.ASFALTO, colide := true) -> StaticBody3D:
	var c := _corpo_estatico("Caixa", piso)
	c.position = pos
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = tamanho
	m.mesh = b
	m.material_override = _material(cor, 0.15)
	c.add_child(m)
	if colide:
		var col := CollisionShape3D.new()
		var s := BoxShape3D.new()
		s.size = tamanho
		col.shape = s
		c.add_child(col)
	return c


# ------------------------------------------------------------ ambiente

func _ambiente() -> void:
	var env := Environment.new()
	var ceu := Sky.new()
	var mat_ceu := ProceduralSkyMaterial.new()
	mat_ceu.sky_top_color = Color(0.16, 0.2, 0.42)
	mat_ceu.sky_horizon_color = Color(0.95, 0.55, 0.32)
	mat_ceu.ground_horizon_color = Color(0.6, 0.4, 0.3)
	mat_ceu.ground_bottom_color = Color(0.12, 0.1, 0.1)
	mat_ceu.sun_angle_max = 20.0
	ceu.sky_material = mat_ceu
	env.background_mode = Environment.BG_SKY
	env.sky = ceu
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 1.1
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = true
	env.fog_enabled = true
	env.fog_light_color = Color(0.75, 0.62, 0.58)
	env.fog_density = 0.0005
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	ambiente = env

	sol = DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-32, -60, 0)
	sol.light_color = Color(1.0, 0.7, 0.45)
	sol.light_energy = 1.4
	sol.shadow_enabled = true
	sol.directional_shadow_max_distance = 250.0
	add_child(sol)


# ------------------------------------------------------------ bairro

func _bairro() -> void:
	# Ruas leste-oeste e norte-sul do canto sudeste da capital.
	# A garagem fica no fim da rua z = 0, que segue para leste até a Estrada antiga.
	var ruas := [
		[Vector3(-8, 0, 0), Vector3(90, 0, 0), 10.0],      # rua da garagem
		[Vector3(-120, 0, -60), Vector3(90, 0, -60), 10.0],
		[Vector3(-120, 0, 60), Vector3(90, 0, 60), 10.0],
		[Vector3(-120, 0, 120), Vector3(60, 0, 120), 10.0],
		[Vector3(-60, 0, -100), Vector3(-60, 0, 150), 10.0],
		[Vector3(60, 0, -100), Vector3(60, 0, 120), 10.0],
		[Vector3(90, 0, -60), Vector3(90, 0, 60), 10.0],
		[Vector3(-121, 0, -100), Vector3(-55, 0, -100), 10.0], # acesso ao pátio de cargas
	]
	for i in ruas.size():
		var r: Array = ruas[i]
		_estrada([r[0], r[1]], float(r[2]), Pisos.ASFALTO, COR_ASFALTO, 0.05 + i * 0.003, false)
	# Avenida que desce até o Atalho de terra (mais larga).
	_estrada([Vector3(0, 0, -100), Vector3(0, 0, 150)], 13.0, Pisos.ASFALTO, Color(0.2, 0.2, 0.21), 0.06, false)

	# Prédios nos quarteirões
	var rng := RandomNumberGenerator.new()
	rng.seed = 42
	var xs := [-120.0, -60.0, 0.0, 60.0, 90.0]
	var zs := [-100.0, -60.0, 0.0, 60.0, 120.0]
	for ix in xs.size() - 1:
		for iz in zs.size() - 1:
			var x0: float = xs[ix] + 9.0
			var x1: float = xs[ix + 1] - 9.0
			var z0: float = zs[iz] + 9.0
			var z1: float = zs[iz + 1] - 9.0
			if x1 - x0 < 6.0 or z1 - z0 < 6.0:
				continue
			var qtd := rng.randi_range(1, 3)
			for k in qtd:
				var w := minf(rng.randf_range(10, 22), x1 - x0)
				var d := minf(rng.randf_range(10, 22), z1 - z0)
				var h := rng.randf_range(6, 30)
				var cx := rng.randf_range(x0 + w / 2, x1 - w / 2)
				var cz := rng.randf_range(z0 + d / 2, z1 - d / 2)
				var tom := rng.randf_range(0.35, 0.7)
				_caixa(Vector3(cx, h / 2, cz), Vector3(w, h, d), Color(tom, tom * 0.95, tom * 0.9))

	# Garagem do jogador
	_caixa(Vector3(-20, 3.5, 0), Vector3(14, 7, 16), Color(0.55, 0.5, 0.42))
	_caixa(Vector3(-13.6, 6.0, 0), Vector3(1.2, 2.0, 12), Color(0.9, 0.75, 0.2))

	# Postes de luz
	for x in [-40.0, 20.0, 80.0]:
		for z in [-60.0, 0.0, 60.0]:
			_poste(Vector3(x, 0, z + 7))
	for z in [30.0, 90.0, 140.0]:
		_poste(Vector3(8, 0, z))


func _poste(pos: Vector3) -> void:
	_caixa(pos + Vector3(0, 3.5, 0), Vector3(0.25, 7, 0.25), Color(0.3, 0.3, 0.3), Pisos.ASFALTO, false)
	var luz := OmniLight3D.new()
	luz.position = pos + Vector3(0, 6.8, 0)
	luz.light_color = Color(1.0, 0.75, 0.45)
	luz.light_energy = 2.5
	luz.omni_range = 18.0
	luzes_noturnas.append(luz)
	add_child(luz)


# ------------------------------------------------------------ estradas

## Gera uma faixa de estrada ao longo de pontos suavizados.
## Devolve os pontos assados (baked) do centro da estrada.
func _estrada(pontos: Array, largura: float, piso: String, cor: Color, elevacao: float, suavizar := true) -> PackedVector3Array:
	var centro := PackedVector3Array()
	if suavizar and pontos.size() > 2:
		var curva := Curve3D.new()
		curva.bake_interval = 2.0
		for i in pontos.size():
			var p: Vector3 = pontos[i]
			var ant: Vector3 = pontos[maxi(i - 1, 0)]
			var prox: Vector3 = pontos[mini(i + 1, pontos.size() - 1)]
			var tan := (prox - ant) * 0.22
			if i == 0 or i == pontos.size() - 1:
				tan = Vector3.ZERO
			curva.add_point(p, -tan, tan)
		centro = curva.get_baked_points()
	else:
		var a: Vector3 = pontos[0]
		var b: Vector3 = pontos[1]
		var passos := maxi(int(a.distance_to(b) / 4.0), 1)
		for i in passos + 1:
			centro.append(a.lerp(b, float(i) / passos))

	var verts := PackedVector3Array()
	var normais := PackedVector3Array()
	var faces := PackedVector3Array()
	var esq := PackedVector3Array()
	var dir := PackedVector3Array()
	for j in centro.size():
		var a2 := centro[maxi(j - 1, 0)]
		var b2 := centro[mini(j + 1, centro.size() - 1)]
		var f := b2 - a2
		f.y = 0
		f = f.normalized()
		var lado := f.cross(Vector3.UP).normalized()
		var c := centro[j] + Vector3.UP * elevacao
		esq.append(c - lado * largura * 0.5)
		dir.append(c + lado * largura * 0.5)

	for j in centro.size() - 1:
		var tri := [esq[j], esq[j + 1], dir[j], dir[j], esq[j + 1], dir[j + 1]]
		for v in tri:
			verts.append(v)
			normais.append(Vector3.UP)
			faces.append(v)
		# saias laterais (só visual), escondem a borda sobre o terreno
		for borda in [esq, dir]:
			var p0: Vector3 = borda[j]
			var p1: Vector3 = borda[j + 1]
			var q0 := p0 - Vector3.UP * 1.5
			var q1 := p1 - Vector3.UP * 1.5
			var n := (p1 - p0).cross(Vector3.UP).normalized()
			for v in [p0, p1, q0, q0, p1, q1]:
				verts.append(v)
				normais.append(n)

	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normais
	var malha := ArrayMesh.new()
	malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)

	var corpo := _corpo_estatico("Estrada_" + piso, piso)
	var mi := MeshInstance3D.new()
	mi.mesh = malha
	mi.material_override = _material(cor, 0.12, 0.95 if piso == Pisos.TERRA else 0.8)
	corpo.add_child(mi)
	var col := CollisionShape3D.new()
	var forma := ConcavePolygonShape3D.new()
	forma.backface_collision = true
	forma.set_faces(faces)
	col.shape = forma
	corpo.add_child(col)

	_pontos_estrada.append_array(centro)
	return centro


# ------------------------------------------------------------ rodovia

func _viaduto() -> void:
	# Rodovia da serra em viaduto: as ruas comuns passam por baixo, sem acesso.
	var comprimento := RODOVIA_COMPRIMENTO
	var tabuleiro := _caixa(Vector3(RODOVIA_X, RODOVIA_ALTURA, 0), Vector3(18, 1.2, comprimento), COR_RODOVIA)
	tabuleiro.set_meta("piso", Pisos.ASFALTO)
	var cor_guarda := Color(0.6, 0.6, 0.6)
	var z0 := -comprimento / 2
	var z1 := comprimento / 2
	# Leste: inteiro. Oeste: aberto onde a alça do trevo entra.
	_guarda_corpo(RODOVIA_X + 8.6, z0, z1, cor_guarda)
	_guarda_corpo(RODOVIA_X - 8.6, z0, ABERTURA_TREVO.x, cor_guarda)
	_guarda_corpo(RODOVIA_X - 8.6, ABERTURA_TREVO.y, z1, cor_guarda)
	# Barreiras no fim da rodovia (o resto dela ainda não existe).
	for zf in [z0 + 1.0, z1 - 1.0]:
		_caixa(Vector3(RODOVIA_X, RODOVIA_ALTURA + 1.2, zf), Vector3(18, 1.2, 1.0), Color(0.85, 0.75, 0.2))
	var z := -comprimento / 2 + 15
	while z < comprimento / 2:
		var livre := true
		for p in _pontos_estrada:
			if absf(p.x - RODOVIA_X) < 14.0 and absf(p.z - z) < 12.0:
				livre = false
				break
		if livre:
			for lado2 in [-5.0, 5.0]:
				_caixa(Vector3(RODOVIA_X + lado2, RODOVIA_ALTURA / 2 - 0.6, z), Vector3(2.2, RODOVIA_ALTURA - 0.6, 2.2), Color(0.5, 0.5, 0.52))
		z += 30.0


func _guarda_corpo(x: float, z_ini: float, z_fim: float, cor: Color) -> void:
	_caixa(Vector3(x, RODOVIA_ALTURA + 1.1, (z_ini + z_fim) / 2), Vector3(0.6, 1.0, z_fim - z_ini), cor)


# ------------------------------------------------------------ trevo e posto

## Avenida que sai da avenida principal para leste e a alça que sobe até a
## rodovia. Pelas regras de vias da ilha, só avenidas têm acesso às rodovias.
func _trevo() -> void:
	_estrada([Vector3(0, 0, -100), Vector3(118, 0, -100)], 13.0, Pisos.ASFALTO, Color(0.2, 0.2, 0.21), 0.065, false)
	_estrada(ALCA_TREVO, 9.0, Pisos.ASFALTO, COR_RODOVIA, 0.05)


## Posto de combustível ao lado do trevo: pátio, cobertura, bombas e loja.
func _posto() -> void:
	var p := POSTO
	_caixa(p + Vector3(0, -0.425, 0.25), Vector3(34, 1.0, 28.5), Color(0.31, 0.31, 0.32))
	# Cobertura sobre as bombas, com luzes
	_caixa(p + Vector3(0, 5.2, -4), Vector3(22, 0.7, 12), Color(0.92, 0.92, 0.9), Pisos.ASFALTO, false)
	_caixa(p + Vector3(0, 4.75, -4), Vector3(22.2, 0.3, 12.2), Color(0.8, 0.12, 0.1), Pisos.ASFALTO, false)
	for dx in [-9.0, 9.0]:
		for dz in [-8.5, 0.5]:
			_caixa(p + Vector3(dx, 2.4, dz), Vector3(0.6, 4.8, 0.6), Color(0.85, 0.85, 0.85))
	for dx in [-5.0, 5.0]:
		_caixa(p + Vector3(dx, 0.75, -4), Vector3(1.0, 1.5, 0.6), Color(0.8, 0.15, 0.12))
		var luz := OmniLight3D.new()
		luz.position = p + Vector3(dx, 4.4, -4)
		luz.light_color = Color(0.95, 0.97, 1.0)
		luz.light_energy = 3.0
		luz.omni_range = 16.0
		luzes_noturnas.append(luz)
		add_child(luz)
	# Loja de conveniência no fundo
	_caixa(p + Vector3(0, 3.0, -18.5), Vector3(24, 6, 8), Color(0.75, 0.7, 0.6))
	_caixa(p + Vector3(0, 6.3, -14.3), Vector3(24, 0.6, 0.4), Color(0.85, 0.2, 0.15), Pisos.ASFALTO, false)


## Parada de caminhões: um pátio de asfalto a oeste do posto, onde ficam uma
## carreta e caminhões estacionados (postos pelo VeiculosMundo).
func _parada() -> void:
	var p := PARADA_CAMINHOES
	_caixa(p + Vector3(0, -0.425, 0), Vector3(44, 1.0, 30), Color(0.29, 0.29, 0.3))
	for x in [-14.0, 0.0, 14.0]:
		_caixa(p + Vector3(x, 0.08, -1.0), Vector3(0.15, 0.02, 26.0), Color(0.86, 0.86, 0.83), Pisos.ASFALTO, false)


## A via de serviço e a descarga de combustível do posto, ao lado dela.
func _via_servico() -> void:
	_estrada(VIA_SERVICO, 7.5, Pisos.ASFALTO, COR_ASFALTO, 0.1)
	descarga_posto = DescargaPosto.new()
	descarga_posto.name = "DescargaPosto"
	descarga_posto.position = DESCARGA_POSTO
	add_child(descarga_posto)
	luzes_noturnas.append_array(descarga_posto.luzes)


func _patio_obras() -> void:
	patio_obras = PatioObras.new()
	patio_obras.name = "PatioObras"
	patio_obras.position = PATIO_OBRAS
	add_child(patio_obras)
	luzes_noturnas.append_array(patio_obras.luzes)


func _patio_cargas() -> void:
	patio_cargas = PatioCargas.new()
	patio_cargas.name = "PatioCargas"
	patio_cargas.position = PATIO_CARGAS
	add_child(patio_cargas)
	luzes_noturnas.append_array(patio_cargas.luzes)


# ------------------------------------------------------------ mirante

func _mirante() -> void:
	var tam := 44.0
	_caixa(MIRANTE + Vector3(0, -1.0 + 0.05, 0), Vector3(tam, 2.0, tam), Color(0.3, 0.3, 0.31))
	# guarda-corpo nos lados que não têm estrada
	_caixa(MIRANTE + Vector3(0, 0.6, -tam / 2), Vector3(tam, 1.1, 0.5), Color(0.75, 0.72, 0.65))
	_caixa(MIRANTE + Vector3(tam / 2, 0.6, 0), Vector3(0.5, 1.1, tam), Color(0.75, 0.72, 0.65))
	var marco := _caixa(MIRANTE + Vector3(12, 2.5, -12), Vector3(1.0, 5.0, 1.0), Color(0.85, 0.5, 0.7))
	marco.name = "MarcoMirante"


func _placas() -> void:
	_placa(MIRANTE + Vector3(12, 6.5, -12), "MIRANTE", Color(1, 0.75, 0.9))
	_placa(Vector3(96, 4, -7), "ESTRADA ANTIGA →", Color(1, 0.8, 0.85))
	_placa(Vector3(8, 4, 150), "ATALHO DE TERRA ↓", Color(0.75, 1, 0.5))
	_placa(Vector3(-10, 8.5, 0), "GARAGEM", Color(1, 0.9, 0.4))
	_placa(Vector3(RODOVIA_X, RODOVIA_ALTURA + 4, -30), "RODOVIA DA SERRA", Color(0.85, 0.85, 0.9))
	_placa(POSTO + Vector3(0, 8.5, -4), "POSTO DO TREVO", Color(1, 0.6, 0.5))
	_placa(Vector3(120, 5, -96), "RODOVIA ↑", Color(0.85, 0.85, 0.9))


func _placa(pos: Vector3, texto: String, cor: Color) -> void:
	var l := Label3D.new()
	l.text = texto
	l.position = pos
	l.font_size = 96
	l.pixel_size = 0.02
	l.modulate = cor
	l.outline_size = 16
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	add_child(l)


# ------------------------------------------------------------ terreno

func _altura_base(x: float, z: float) -> float:
	# Planalto plano no bairro; a serra sobe para leste, com morros de ruído.
	var serra := clampf((x - 170.0) / 750.0, 0.0, 1.0)
	var morro := _ruido.get_noise_2d(x, z) * 30.0 * clampf((x - 170.0) / 150.0, 0.0, 1.0)
	return serra * 48.0 + morro - 1.0


func _terreno() -> void:
	var passo := 8.0
	var x_min := -220.0
	var x_max := 1060.0
	var z_min := -460.0
	var z_max := 420.0
	var nx := int((x_max - x_min) / passo) + 1
	var nz := int((z_max - z_min) / passo) + 1

	# Índice espacial dos pontos de estrada para achar o mais próximo rápido.
	var celula := 40.0
	var grade := {}
	for i in _pontos_estrada.size():
		var p := _pontos_estrada[i]
		var chave := Vector2i(floori(p.x / celula), floori(p.z / celula))
		if not grade.has(chave):
			grade[chave] = PackedInt32Array()
		var lista: PackedInt32Array = grade[chave]
		lista.append(i)
		grade[chave] = lista

	var alturas := PackedFloat32Array()
	alturas.resize(nx * nz)
	for iz in nz:
		for ix in nx:
			var x := x_min + ix * passo
			var z := z_min + iz * passo
			var base := _altura_base(x, z)
			var cx := floori(x / celula)
			var cz := floori(z / celula)
			var melhor := 1e9
			var h_estrada := 0.0
			for dx in range(-2, 3):
				for dz in range(-2, 3):
					var k := Vector2i(cx + dx, cz + dz)
					if not grade.has(k):
						continue
					var lista2: PackedInt32Array = grade[k]
					for idx in lista2:
						var q := _pontos_estrada[idx]
						var d2 := (q.x - x) * (q.x - x) + (q.z - z) * (q.z - z)
						if d2 < melhor:
							melhor = d2
							h_estrada = q.y
			var h := base
			if melhor < 1e8:
				var d := sqrt(melhor)
				# Rente à pista perto da estrada, para o carro poder sair e voltar.
				var t := smoothstep(10.0, 70.0, d)
				h = lerpf(h_estrada - 0.12, base, t)
			# Bairro e planalto: chão plano logo abaixo das ruas.
			# (menos em volta da alça do trevo, onde o chão sobe com ela)
			if x < 135.0 and z < 205.0 and not (x > 116.0 and z < -104.0):
				h = -0.1
			alturas[iz * nx + ix] = h

	var verts := PackedVector3Array()
	var normais := PackedVector3Array()
	var cores := PackedColorArray()
	var indices := PackedInt32Array()
	for iz in nz:
		for ix in nx:
			var h := alturas[iz * nx + ix]
			verts.append(Vector3(x_min + ix * passo, h, z_min + iz * passo))
			var hl := alturas[iz * nx + maxi(ix - 1, 0)]
			var hr := alturas[iz * nx + mini(ix + 1, nx - 1)]
			var hd := alturas[maxi(iz - 1, 0) * nx + ix]
			var hu := alturas[mini(iz + 1, nz - 1) * nx + ix]
			var n := Vector3(hl - hr, 2.0 * passo, hd - hu).normalized()
			normais.append(n)
			var rocha := clampf((1.0 - n.y) * 4.0, 0.0, 1.0)
			cores.append(COR_GRAMA.lerp(Color(0.38, 0.35, 0.3), rocha))
	var faces := PackedVector3Array()
	for iz in nz - 1:
		for ix in nx - 1:
			var a := iz * nx + ix
			var b := a + 1
			var c := a + nx
			var d := c + 1
			for idx in [a, b, c, b, d, c]:
				indices.append(idx)
				faces.append(verts[idx])

	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normais
	arrays[Mesh.ARRAY_COLOR] = cores
	arrays[Mesh.ARRAY_INDEX] = indices
	var malha := ArrayMesh.new()
	malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)

	var corpo := _corpo_estatico("Terreno", Pisos.GRAMA)
	var mi := MeshInstance3D.new()
	mi.mesh = malha
	var mat := _material(Color.WHITE, 0.05, 1.0)
	mat.vertex_color_use_as_albedo = true
	mi.material_override = mat
	corpo.add_child(mi)
	var col := CollisionShape3D.new()
	var forma := ConcavePolygonShape3D.new()
	forma.backface_collision = true
	forma.set_faces(faces)
	col.shape = forma
	corpo.add_child(col)

	# Mar ao longe, abaixo de tudo
	var mar := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(6000, 6000)
	mar.mesh = plano
	mar.position = Vector3(400, -6, 0)
	var mat_mar := StandardMaterial3D.new()
	mat_mar.albedo_color = Color(0.15, 0.3, 0.45)
	mat_mar.roughness = 0.2
	mar.material_override = mat_mar
	add_child(mar)


# ------------------------------------------------------------ marcadores

func _marcadores() -> void:
	marcadores = {
		"garagem": GARAGEM,
		"mirante": MIRANTE,
		"meio_estrada_antiga": pontos_asfalto[int(pontos_asfalto.size() * 0.5)],
		"meio_atalho_terra": pontos_terra[int(pontos_terra.size() * 0.5)],
		"posto_trevo": POSTO,
		"patio_carreta": PATIO_CARRETA,
		"patio_cargas": PATIO_CARGAS,
		"parada_caminhoes": PARADA_CAMINHOES,
		"trevo": ALCA_TREVO[1],
	}


## Posição de um marcador pelo nome.
func marcador(nome: String) -> Vector3:
	if not marcadores.has(nome):
		push_error("Trecho: marcador desconhecido '%s'." % nome)
		return Vector3.ZERO
	return marcadores[nome]


## Transform de largada na garagem, virado para leste (rua que leva à Estrada antiga).
## Vaga 0 é a do jogador; as outras ficam ao lado, na avenida, 4 m ao sul cada.
func transform_largada(vaga := 0) -> Transform3D:
	var t := Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0)), GARAGEM + Vector3(-4, 1.2, 4.0 * vaga))
	return t


## Transform da carreta estacionada no pátio: o pino-rei à altura da quinta
## roda (1,30 m), a frente para leste.
func transform_patio_carreta() -> Transform3D:
	return Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0)), PATIO_CARRETA + Vector3(0, 1.32, 0))


## Onde cada carreta começa num jogo novo (id do modelo → lugar do pino-rei).
func carretas_iniciais() -> Dictionary:
	return {
		"cegonha": transform_patio_carreta(),
		"graneleiro": patio_cargas.vaga("graneleiro"),
		"bau": patio_cargas.vaga("bau"),
		"tanque": patio_cargas.vaga("tanque"),
		"florestal": patio_cargas.vaga("florestal"),
		"porta_conteiner": patio_cargas.vaga("porta_conteiner"),
		"prancha": patio_obras.vaga_prancha(),
		"bitrem_graneleiro_dianteira": patio_cargas.vaga("bitrem_graneleiro_dianteira"),
		"bitrem_graneleiro_traseira": patio_cargas.vaga("bitrem_graneleiro_traseira"),
		"bitrem_tanque_dianteira": patio_cargas.vaga("bitrem_tanque_dianteira"),
		"bitrem_tanque_traseira": patio_cargas.vaga("bitrem_tanque_traseira"),
		"bitrem_bau_dianteira": patio_cargas.vaga("bitrem_bau_dianteira"),
		"bitrem_bau_traseira": patio_cargas.vaga("bitrem_bau_traseira"),
		"bitrem_florestal_dianteira": patio_cargas.vaga("bitrem_florestal_dianteira"),
		"bitrem_florestal_traseira": patio_cargas.vaga("bitrem_florestal_traseira"),
	}


## Vagas da parada de caminhões, viradas para leste: "carretas" (duas, o
## pino-rei à altura da quinta roda) e "caminhoes" (dois).
func vagas_parada() -> Dictionary:
	var base := Basis(Vector3.UP, deg_to_rad(-90.0))
	var p := PARADA_CAMINHOES
	return {
		"carretas": [Transform3D(base, p + Vector3(13.0, 1.32, 7.0)), Transform3D(base, p + Vector3(13.0, 1.32, 0.0))],
		"caminhoes": [Transform3D(base, p + Vector3(-12.0, 1.2, -7.0)), Transform3D(base, p + Vector3(6.0, 1.2, -7.0))],
	}


## As duas faixas do tráfego na rodovia, de barreira a barreira: a oeste,
## para o norte (-Z, a mão da alça do trevo); a leste, para o sul.
func faixas_rodovia() -> Array[PackedVector3Array]:
	var topo := RODOVIA_ALTURA + 0.6
	var ponta := RODOVIA_COMPRIMENTO / 2 - 12.0
	var norte := PackedVector3Array()
	var sul := PackedVector3Array()
	var z := ponta
	while z >= -ponta:
		norte.append(Vector3(RODOVIA_X - FAIXA_RODOVIA, topo, z))
		sul.append(Vector3(RODOVIA_X + FAIXA_RODOVIA, topo, -z))
		z -= 20.0
	return [norte, sul]


## Linha de corrida da garagem até o mirante pela rota indicada ("asfalto" ou
## "terra"), para a IA. A vaga desloca o começo da linha para a faixa ao lado,
## para os carros não se fecharem na largada.
func linha_de_corrida(rota: String, vaga := 0) -> PackedVector3Array:
	var faixa := 3.0 if vaga > 0 else 0.0
	var linha := PackedVector3Array()
	if rota == "asfalto":
		for x in range(0, 90, 4):
			# Na faixa ao lado até x = 40, depois converge para o centro.
			var z := faixa * clampf((56.0 - x) / 16.0, 0.0, 1.0)
			linha.append(Vector3(x, 0, z))
		linha.append_array(pontos_asfalto)
	else:
		linha.append(Vector3(2, 0, 0) + Vector3(faixa, 0, 4.0 * vaga))
		linha.append(Vector3(3, 0, 8) + Vector3(faixa, 0, 4.0 * vaga))
		for z in range(16, 150, 4):
			var x := faixa * clampf((130.0 - z) / 20.0, 0.0, 1.0)
			linha.append(Vector3(x, 0, z))
		linha.append_array(pontos_terra)
	linha.append(MIRANTE)
	return linha
