class_name Ilha
extends Node3D
## A ilha inteira (fase 4), em graybox: o TerrenoIlha (Terrain3D, com o relevo
## e os pisos gerados a partir do mapa), as vias como malhas (ViasIlha), os
## viadutos da rodovia, as construções (PrediosIlha), os postes (PostesIlha),
## o mar, o céu e o sol.
## Sem sinalização ainda.
##
## Contrato, o mesmo do Trecho onde faz sentido: sol, ambiente e
## luzes_noturnas para o CicloDiaNoite, transform_largada() e marcador().
## O terreno oferece piso_em() para o carro. Não sabe nada de corrida.

## Largada do passeio: pixel das imagens do relevo (numa rua da capital,
## perto da serra) e o rumo do carro no mapa (x para leste, y para o sul).
const LARGADA_PX := Vector2(1244, 905)
const LARGADA_RUMO := Vector2(0.07, 1.0)
## Nível do mar e tamanho do plano de água, em metros.
const NIVEL_MAR := 0.0
const MAPA_GPS := "res://assets/terreno/gps_ilha.png"
const NOMES_GPS := "res://assets/terreno/gps_ilha.json"
const TAMANHO_MAR := 40000.0

var terreno: TerrenoIlha
var vias: ViasIlha
var viadutos: ViadutosIlha
var predios: PrediosIlha
var postes: PostesIlha
var sol: DirectionalLight3D
var ambiente: Environment
var luzes_noturnas: Array[Light3D] = []
var marcadores: Dictionary = {}


func _ready() -> void:
	_ambiente()
	terreno = TerrenoIlha.new()
	terreno.name = "Terreno"
	add_child(terreno)
	vias = ViasIlha.new()
	vias.name = "Vias"
	add_child(vias)
	vias.montar(terreno)
	viadutos = ViadutosIlha.new()
	viadutos.name = "Viadutos"
	add_child(viadutos)
	viadutos.montar(terreno)
	predios = PrediosIlha.new()
	predios.name = "Predios"
	add_child(predios)
	predios.montar(terreno)
	postes = PostesIlha.new()
	postes.name = "Postes"
	add_child(postes)
	postes.montar(vias)
	_mar()
	marcadores["largada"] = _no_chao(terreno.pixel_para_mundo(LARGADA_PX))


## Mapa do GPS: "textura" (assets/terreno/gps_ilha.png), "retangulo" (o
## retângulo do mundo que ela cobre: posição = canto noroeste em X e Z,
## tamanho em metros) e "nomes" (gps_ilha.json: regiões, lugares e legenda).
func mapa_gps() -> Dictionary:
	var textura: Texture2D = load(MAPA_GPS)
	var canto := terreno.pixel_para_mundo(Vector2.ZERO)
	var tamanho := Vector2(terreno.tamanho_px) * terreno.metros_por_pixel
	var nomes: Variant = JSON.parse_string(FileAccess.get_file_as_string(NOMES_GPS))
	return {"textura": textura, "retangulo": Rect2(Vector2(canto.x, canto.z), tamanho),
			"nomes": nomes if nomes is Dictionary else {}}


func transform_largada(vaga := 0) -> Transform3D:
	var rumo := Vector3(LARGADA_RUMO.x, 0.0, LARGADA_RUMO.y).normalized()
	# O carro anda para o seu -Z.
	var base := Basis.looking_at(rumo, Vector3.UP)
	var lado := base.x * 4.0 * vaga
	var origem := _no_chao(marcadores["largada"] + lado)
	return Transform3D(base, origem + Vector3.UP * 1.2)


func marcador(nome: String) -> Vector3:
	if not marcadores.has(nome):
		push_error("Ilha: marcador desconhecido '%s'." % nome)
		return Vector3.ZERO
	return marcadores[nome]


## O ponto na pista, se houver uma via ali, ou no terreno.
func _no_chao(p: Vector3) -> Vector3:
	var na_via := vias.altura_em(p)
	return Vector3(p.x, terreno.altura_em(p) if is_nan(na_via) else na_via, p.z)


func _mar() -> void:
	var agua := MeshInstance3D.new()
	agua.name = "Mar"
	var plano := PlaneMesh.new()
	plano.size = Vector2.ONE * TAMANHO_MAR
	agua.mesh = plano
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.16, 0.36, 0.5, 0.82)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.roughness = 0.08
	m.metallic = 0.1
	agua.material_override = m
	agua.position.y = NIVEL_MAR
	agua.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(agua)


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
	# Mais fraca que a do trecho: a ilha é vista de longe.
	env.fog_density = 0.00012
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	ambiente = env

	sol = DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-32, -60, 0)
	sol.light_color = Color(1.0, 0.7, 0.45)
	sol.light_energy = 1.4
	sol.shadow_enabled = true
	sol.directional_shadow_max_distance = 400.0
	add_child(sol)
