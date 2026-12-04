class_name PalcoVitrine
extends Node3D
## Palco de exposição: piso escuro, plataforma iluminada, um carro de verdade
## (com suspensão, parado) e uma câmera que gira em volta dele. Usado pelo
## menu inicial e pelo showroom.
##
## Contrato:
##   recebe   mostrar(modelo, personalizacao), girar(radianos), aproximar(fator),
##            definir_noite(ligada);
##   oferece  carro (o Carro exposto) e noite.
## Enquanto o palco existe, o Relogio fica parado (de dia, ou à noite com
## definir_noite) para os faróis escamoteáveis obedecerem ao palco. Ao sair, a
## hora e a pausa voltam a ser as de antes.

const CENA_CARRO := preload("res://veiculos/carro/carro.tscn")
const RAIO_PLATAFORMA := 3.4
const ALTURA_PLATAFORMA := 0.05
## Altura de onde o carro desce ao entrar na plataforma.
const ALTURA_ENTRADA := 0.9
const DISTANCIA_MIN := 5.0
const DISTANCIA_MAX := 10.0
## Giro automático da câmera, em rad/s.
const GIRO_AUTOMATICO := 0.22
## Depois de girar com o mouse, quanto tempo até o giro automático voltar.
const PAUSA_GIRO := 3.0
const HORA_DIA := 13.0
const HORA_NOITE := 21.0

## Quanto a mira da câmera se desloca para a direita (metros); negativo põe o
## carro à direita da tela.
@export var desvio_mira := 0.0
@export var distancia := 6.4
@export var altura_camera := 1.6

var carro: Carro
var noite := false
var camera: Camera3D

var _sol: DirectionalLight3D
var _ambiente: Environment
var _angulo := 0.7
var _pausa := 0.0
var _hora_antes := 0.0
var _pausado_antes := false


func _ready() -> void:
	_hora_antes = Relogio.hora
	_pausado_antes = Relogio.pausado
	Relogio.pausado = true
	Relogio.definir(HORA_DIA)
	_montar_ambiente()
	_montar_piso()
	_montar_luzes()
	camera = Camera3D.new()
	camera.name = "Camera"
	camera.fov = 50.0
	camera.current = true
	add_child(camera)
	_posicionar_camera()


func _exit_tree() -> void:
	Relogio.definir(_hora_antes)
	Relogio.pausado = _pausado_antes


## Põe o modelo na plataforma. Sem personalização, mostra como sai de fábrica.
func mostrar(modelo: ModeloCarro, personalizacao: Personalizacao = null) -> void:
	var entrada := Transform3D(Basis.IDENTITY, Vector3(0, ALTURA_PLATAFORMA + ALTURA_ENTRADA, 0))
	if carro == null:
		carro = CENA_CARRO.instantiate()
		carro.name = "Carro"
		carro.modelo = modelo
		carro.personalizacao = personalizacao
		carro.nome_piloto = "Vitrine"
		carro.aplicar_preparacao(_preparacao(modelo))
		add_child(carro)
		carro.global_transform = entrada
		# Ninguém dirige: o controlador base só zera o comando.
		carro.definir_controlador(ControladorPiloto.new())
	else:
		carro.trocar_modelo(modelo, personalizacao)
		carro.aplicar_preparacao(_preparacao(modelo))
		carro.teleportar(entrada)


## Gira a câmera em volta do carro e pausa o giro automático por um tempo.
func girar(radianos: float) -> void:
	_angulo += radianos
	_pausa = PAUSA_GIRO


## Fator menor que 1 aproxima, maior afasta.
func aproximar(fator: float) -> void:
	distancia = clampf(distancia * fator, DISTANCIA_MIN, DISTANCIA_MAX)


## Noite abre os faróis escamoteáveis (o Relogio manda neles).
func definir_noite(ligada: bool) -> void:
	noite = ligada
	Relogio.definir(HORA_NOITE if ligada else HORA_DIA)
	# À noite o palco escurece, para os faróis aparecerem.
	_sol.light_energy = 0.12 if ligada else 0.9
	_ambiente.ambient_light_energy = 0.12 if ligada else 0.35


func _process(delta: float) -> void:
	if _pausa > 0.0:
		_pausa -= delta
	else:
		_angulo += GIRO_AUTOMATICO * delta
	_posicionar_camera()


func _posicionar_camera() -> void:
	if camera == null:
		return
	var centro := Vector3(0, 0.55, 0)
	if carro != null:
		centro = Vector3(carro.global_position.x, 0.55, carro.global_position.z)
	var pos := centro + Vector3(sin(_angulo), 0, cos(_angulo)) * distancia + Vector3.UP * (altura_camera - 0.55)
	camera.global_position = pos
	var direita := (centro - pos).cross(Vector3.UP).normalized()
	camera.look_at(centro + direita * desvio_mira, Vector3.UP)


func _preparacao(modelo: ModeloCarro) -> Preparacao:
	if modelo != null and modelo.preparacao_padrao != null:
		return modelo.preparacao_padrao
	return Preparacao.carregar_todas()[0]


func _montar_ambiente() -> void:
	var amb := Environment.new()
	amb.background_mode = Environment.BG_COLOR
	amb.background_color = Color(0.025, 0.03, 0.05)
	amb.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.ambient_light_color = Color(0.45, 0.5, 0.65)
	amb.ambient_light_energy = 0.35
	amb.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	amb.glow_enabled = true
	amb.glow_intensity = 0.6
	amb.glow_bloom = 0.05
	amb.fog_enabled = true
	amb.fog_light_color = Color(0.03, 0.035, 0.06)
	amb.fog_density = 0.035
	_ambiente = amb
	var we := WorldEnvironment.new()
	we.environment = amb
	add_child(we)


func _montar_piso() -> void:
	var piso_mat := StandardMaterial3D.new()
	piso_mat.albedo_color = Color(0.06, 0.065, 0.08)
	piso_mat.metallic = 0.35
	piso_mat.roughness = 0.22
	var piso := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(80, 80)
	piso.mesh = plano
	piso.material_override = piso_mat
	add_child(piso)

	var plat_mat := StandardMaterial3D.new()
	plat_mat.albedo_color = Color(0.16, 0.16, 0.18)
	plat_mat.metallic = 0.6
	plat_mat.roughness = 0.3
	var plataforma := MeshInstance3D.new()
	var disco := CylinderMesh.new()
	disco.top_radius = RAIO_PLATAFORMA
	disco.bottom_radius = RAIO_PLATAFORMA + 0.05
	disco.height = ALTURA_PLATAFORMA
	disco.radial_segments = 64
	plataforma.mesh = disco
	plataforma.material_override = plat_mat
	plataforma.position.y = ALTURA_PLATAFORMA * 0.5
	add_child(plataforma)

	# Aro de luz em volta da plataforma.
	var aro_mat := StandardMaterial3D.new()
	aro_mat.albedo_color = Color(1.0, 0.75, 0.3)
	aro_mat.emission_enabled = true
	aro_mat.emission = Color(1.0, 0.7, 0.25)
	aro_mat.emission_energy_multiplier = 1.1
	var aro := MeshInstance3D.new()
	var toro := TorusMesh.new()
	toro.inner_radius = RAIO_PLATAFORMA + 0.03
	toro.outer_radius = RAIO_PLATAFORMA + 0.07
	toro.rings = 64
	aro.mesh = toro
	aro.material_override = aro_mat
	aro.position.y = ALTURA_PLATAFORMA
	add_child(aro)

	var chao := StaticBody3D.new()
	chao.collision_layer = 1
	var forma := CollisionShape3D.new()
	forma.shape = WorldBoundaryShape3D.new()
	forma.position.y = ALTURA_PLATAFORMA
	chao.add_child(forma)
	add_child(chao)


func _montar_luzes() -> void:
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-55, 35, 0)
	sol.light_energy = 0.9
	sol.light_color = Color(1.0, 0.96, 0.9)
	sol.shadow_enabled = true
	add_child(sol)
	_sol = sol
	# Luz quente de um lado, fria do outro, e uma de cima.
	_luz(Vector3(-5, 3.5, 3), Color(1.0, 0.55, 0.25), 6.0)
	_luz(Vector3(5, 3.0, -3), Color(0.35, 0.55, 1.0), 5.0)
	_luz(Vector3(0, 6.0, 0), Color(1, 1, 1), 3.0)


func _luz(pos: Vector3, cor: Color, energia: float) -> void:
	var l := OmniLight3D.new()
	l.position = pos
	l.light_color = cor
	l.light_energy = energia
	l.omni_range = 14.0
	add_child(l)
