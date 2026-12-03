class_name CameraPerseguicao
extends Camera3D
## Câmera que segue um carro. Modo 0: atrás do carro, afastando e abrindo o
## campo de visão com a velocidade. Modo 1: de dentro do carro.

const MODOS := 2

## Carro seguido.
var alvo: Carro
var modo := 0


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
	if modo == 0:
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
