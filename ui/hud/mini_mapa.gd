class_name MiniMapa
extends Control
## Mini mapa estilo GPS: um círculo do mapa da ilha em volta do carro, girado
## para a frente do carro ficar para cima, com a seta do carro no meio e o N
## na borda apontando para o norte. O zoom abre com a velocidade.
##
## O desenho vem de uma textura que cobre um retângulo do mundo (no plano XZ;
## o mapa da ilha é assets/terreno/gps_ilha.png, gerado por
## ferramentas/mapa/gerar_gps.py). Só lê o carro.
##
## Contrato: configurar(textura, retangulo) e carro; sem configurar, fica
## invisível. uv_do_carro() e raio_m para os testes.

const SHADER := preload("res://ui/hud/mini_mapa.gdshader")
const DIAMETRO := 230.0
## Raio do círculo, em metros: parado e a partir de VEL_RAIO_MAX_KMH.
const RAIO_MIN_M := 220.0
const RAIO_MAX_M := 650.0
const VEL_RAIO_MAX_KMH := 160.0
## Quão rápido o zoom acompanha a velocidade (por segundo).
const SUAVIDADE_ZOOM := 1.5
const COR_SETA := Color(0.35, 0.8, 1.0)
const COR_CONTORNO := Color(0.02, 0.03, 0.05)

var carro: Node3D
var raio_m := RAIO_MIN_M

var _retangulo := Rect2()
var _material: ShaderMaterial
var _fundo: ColorRect
var _rumo := 0.0


func _ready() -> void:
	custom_minimum_size = Vector2(DIAMETRO, DIAMETRO)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fundo = ColorRect.new()
	_fundo.size = size
	_fundo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_material = ShaderMaterial.new()
	_material.shader = SHADER
	_fundo.material = _material
	_fundo.show_behind_parent = true
	add_child(_fundo)
	if _retangulo.size == Vector2.ZERO:
		visible = false


## textura cobre o retângulo do mundo (posição = canto noroeste em X e Z,
## tamanho em metros).
func configurar(textura: Texture2D, retangulo: Rect2) -> void:
	_retangulo = retangulo
	_material.set_shader_parameter("mapa", textura)
	visible = textura != null and retangulo.size != Vector2.ZERO


## Posição do carro no mapa (UV de 0 a 1).
func uv_do_carro() -> Vector2:
	if carro == null or _retangulo.size == Vector2.ZERO:
		return Vector2(-1, -1)
	var p := carro.global_position
	return (Vector2(p.x, p.z) - _retangulo.position) / _retangulo.size


func _process(delta: float) -> void:
	if not visible or carro == null:
		return
	var frente := -carro.global_basis.z
	if Vector2(frente.x, frente.z).length() > 0.1:
		_rumo = atan2(frente.x, -frente.z)
	var vel := 0.0
	if carro is RigidBody3D:
		vel = (carro as RigidBody3D).linear_velocity.length() * 3.6
	var alvo := lerpf(RAIO_MIN_M, RAIO_MAX_M, clampf(vel / VEL_RAIO_MAX_KMH, 0.0, 1.0))
	raio_m = lerpf(raio_m, alvo, clampf(SUAVIDADE_ZOOM * delta, 0.0, 1.0))
	_material.set_shader_parameter("centro", uv_do_carro())
	_material.set_shader_parameter("escala", Vector2(raio_m, raio_m) / _retangulo.size)
	_material.set_shader_parameter("angulo", _rumo)
	queue_redraw()


func _draw() -> void:
	var c := size / 2.0
	# Seta do carro, sempre para cima.
	var seta := PackedVector2Array([c + Vector2(0, -11), c + Vector2(8, 9), c + Vector2(0, 4), c + Vector2(-8, 9)])
	var contorno := PackedVector2Array([c + Vector2(0, -14), c + Vector2(10.5, 11.5), c + Vector2(0, 6.5), c + Vector2(-10.5, 11.5)])
	draw_colored_polygon(contorno, COR_CONTORNO)
	draw_colored_polygon(seta, COR_SETA)
	# N na borda, na direção do norte.
	var norte := Vector2(-sin(_rumo), -cos(_rumo))
	var pos_n := c + norte * (DIAMETRO / 2.0 - 13.0)
	draw_circle(pos_n, 10.0, COR_CONTORNO)
	var fonte := get_theme_default_font()
	var tamanho := 14
	var largura := fonte.get_string_size("N", HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho).x
	draw_string(fonte, pos_n + Vector2(-largura / 2.0, tamanho * 0.36), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho, Color(1.0, 0.45, 0.35))
