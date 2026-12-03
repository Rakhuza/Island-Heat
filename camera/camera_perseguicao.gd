class_name CameraPerseguicao
extends Camera3D
## Câmera que segue um carro. Modo 0: atrás do carro, afastando e abrindo o
## campo de visão com a velocidade. Modo 1: de dentro do carro.
## Com vitrine ligada (menu da garagem), gira devagar em volta do carro parado.

const MODOS := 2

## Carro seguido.
var alvo: Carro
var modo := 0
## Gira em volta do carro, para mostrá-lo (menu da garagem).
var vitrine := false
## Distância e altura da câmera na vitrine, e velocidade do giro (rad/s).
const DISTANCIA_VITRINE := 6.2
const ALTURA_VITRINE := 1.7
const GIRO_VITRINE := 0.3
## Quanto a mira se desloca para a direita na vitrine, em metros.
const DESVIO_VITRINE := 2.2

var _angulo_vitrine := 0.6


func _ready() -> void:
	fov = 70.0
	far = 3000.0


## Coloca a câmera atrás do alvo de uma vez, sem suavizar.
func posicionar_atras() -> void:
	if alvo == null:
		return
	global_position = alvo.global_position + Vector3(-8, 3, 0)
	look_at(alvo.global_position)


func alternar_modo() -> void:
	modo = (modo + 1) % MODOS


func _process(delta: float) -> void:
	if alvo == null:
		return
	var base := alvo.global_transform.basis
	var frente := -base.z
	frente.y = 0
	if frente.length() < 0.1:
		frente = Vector3.FORWARD
	frente = frente.normalized()
	var olhar: Vector3
	if vitrine:
		_angulo_vitrine += delta * GIRO_VITRINE
		var lado := frente.rotated(Vector3.UP, _angulo_vitrine)
		var pos := alvo.global_position + lado * DISTANCIA_VITRINE + Vector3.UP * ALTURA_VITRINE
		global_position = global_position.lerp(pos, clampf(delta * 4.0, 0.0, 1.0))
		# Mira um pouco à direita do carro, para ele ficar à esquerda do menu.
		var direita := (alvo.global_position - global_position).cross(Vector3.UP).normalized()
		olhar = alvo.global_position + Vector3.UP * 0.3 + direita * DESVIO_VITRINE
		fov = lerpf(fov, 55.0, delta * 3.0)
	elif modo == 0:
		var vel := alvo.linear_velocity.length()
		var distancia := 6.5 + clampf(vel / 30.0, 0.0, 1.5)
		var alvo_pos := alvo.global_position - frente * distancia + Vector3.UP * 2.4
		olhar = alvo.global_position + frente * 4.0 + Vector3.UP * 0.8
		global_position = global_position.lerp(alvo_pos, clampf(delta * 6.0, 0.0, 1.0))
		fov = lerpf(fov, 70.0 + clampf(vel * 0.35, 0.0, 15.0), delta * 3.0)
	else:
		global_position = alvo.global_transform * Vector3(0, 0.75, -0.6)
		olhar = alvo.global_transform * Vector3(0, 0.6, -20)
	if not global_position.is_equal_approx(olhar):
		look_at(olhar, Vector3.UP)
