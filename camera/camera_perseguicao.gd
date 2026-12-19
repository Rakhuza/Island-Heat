class_name CameraPerseguicao
extends Camera3D
## Câmera que segue um carro. Modo 0: atrás do carro, afastando e abrindo o
## campo de visão com a velocidade (e mais um pouco com o nitro ligado). Modos seguintes: interna, frontal, capô e livre.
## Com vitrine ligada (menu da garagem), gira devagar em volta do carro parado.
## Num caminhão (ModeloCarro.eh_caminhao()), a câmera se afasta e sobe na
## medida do que ele passa de um carro (_folga()): a traseira longa e a
## cabine alta não tapam a vista; a interna vai na altura do motorista. Com
## carreta engatada, afasta mais.

enum Modo { PERSEGUICAO, INTERNA, FRONTAL, CAPO, LIVRE }
const MODOS := 5
const NOMES := ["Perseguição", "Interna", "Frontal", "Capô", "Livre"]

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
## Quanto o campo de visão abre com o nitro ligado, em graus.
const ABERTURA_NITRO := 8.0
## Até onde vai a traseira e o teto de um carro, no corpo, em metros: o que o
## caminhão passa disso afasta e sobe a câmera.
const TRASEIRA_CARRO := 2.2
const TETO_CARRO := 0.9
## Quanto do comprimento da carreta engatada afasta a câmera (o resto fica no
## campo de visão).
const FOLGA_CARRETA := 0.55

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


# Arrastar com o botão direito permite olhar sem prender o cursor nos menus.
func _unhandled_input(event: InputEvent) -> void:
	if modo == Modo.LIVRE and not vitrine and event is InputEventMouseMotion:
		if Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
			rotation.y -= event.relative.x * 0.003
			rotation.x = clampf(rotation.x - event.relative.y * 0.003, -1.5, 1.5)


func _process(delta: float) -> void:
	if alvo == null:
		return
	# A câmera livre mantém a posição no mundo, independente do movimento do carro.
	if modo == Modo.LIVRE and not vitrine:
		var giro := Input.get_vector("camera_olhar_esquerda", "camera_olhar_direita", "camera_olhar_cima", "camera_olhar_baixo")
		rotation.y -= giro.x * delta * 2.0
		rotation.x = clampf(rotation.x - giro.y * delta * 2.0, -1.5, 1.5)
		var movimento := Input.get_vector("esquerda", "direita", "camera_avancar", "camera_recuar")
		var deslocamento := global_basis * Vector3(movimento.x, 0, movimento.y)
		deslocamento += Vector3.UP * Input.get_axis("camera_descer", "camera_subir")
		global_position += deslocamento.limit_length() * 12.0 * delta
		fov = 70.0
		return
	var base := alvo.global_transform.basis
	var frente := -base.z
	var folga := _folga()
	frente.y = 0
	if frente.length() < 0.1:
		frente = Vector3.FORWARD
	frente = frente.normalized()
	var olhar: Vector3
	if vitrine:
		_angulo_vitrine += delta * GIRO_VITRINE
		var lado := frente.rotated(Vector3.UP, _angulo_vitrine)
		var pos := alvo.global_position + lado * (DISTANCIA_VITRINE + folga.x * 1.6) + Vector3.UP * (ALTURA_VITRINE + folga.y)
		global_position = global_position.lerp(pos, clampf(delta * 4.0, 0.0, 1.0))
		# Mira um pouco à direita do carro, para ele ficar à esquerda do menu.
		var direita := (alvo.global_position - global_position).cross(Vector3.UP).normalized()
		olhar = alvo.global_position + Vector3.UP * 0.3 + direita * DESVIO_VITRINE
		fov = lerpf(fov, 55.0, delta * 3.0)
	elif modo == 0:
		var vel := alvo.linear_velocity.length()
		var distancia := 6.5 + clampf(vel / 30.0, 0.0, 1.5) + folga.x
		var alvo_pos := alvo.global_position - frente * distancia + Vector3.UP * (2.4 + folga.y)
		olhar = alvo.global_position + frente * 4.0 + Vector3.UP * (0.8 + folga.y)
		global_position = global_position.lerp(alvo_pos, clampf(delta * 6.0, 0.0, 1.0))
		# Com o nitro ligado, o campo de visão abre um pouco mais.
		var extra_nitro := ABERTURA_NITRO if alvo.nitro_ligado else 0.0
		fov = lerpf(fov, 70.0 + clampf(vel * 0.35, 0.0, 15.0) + extra_nitro, delta * 3.0)
	elif modo == Modo.FRONTAL:
		# Fica à frente do carro e olha para sua dianteira.
		global_position = alvo.global_position + frente * (6.0 + folga.x) + Vector3.UP * (1.6 + folga.y)
		olhar = alvo.global_position + Vector3.UP * 0.5
		fov = 60.0
	elif modo == Modo.CAPO:
		# Usa a borda dianteira da cabine para ficar junto ao para-brisa de cada modelo.
		var modelo := alvo.modelo
		var z := modelo.posicao_cabine.z - modelo.tamanho_cabine.z * 0.5 - 0.15
		var altura := modelo.posicao_carroceria.y + modelo.tamanho_carroceria.y * 0.5 + 0.3
		global_position = alvo.global_transform * Vector3(0, altura, z)
		olhar = alvo.global_transform * Vector3(0, altura, z - 20.0)
		fov = 75.0
	elif alvo.modelo != null and alvo.modelo.eh_caminhao():
		# Interna do caminhão: na altura do motorista, no meio da cabine.
		fov = 70.0
		var cab := alvo.modelo
		var y := cab.posicao_cabine.y + 0.05
		global_position = alvo.global_transform * Vector3(0, y, cab.posicao_cabine.z - cab.tamanho_cabine.z * 0.25)
		olhar = alvo.global_transform * Vector3(0, y - 0.15, -20)
	else:
		fov = 70.0
		global_position = alvo.global_transform * Vector3(0, 0.75, -0.6)
		olhar = alvo.global_transform * Vector3(0, 0.6, -20)
	if not global_position.is_equal_approx(olhar):
		look_at(olhar, Vector3.UP)


## Quanto o veículo seguido passa de um carro: x = traseira a mais (afasta a
## câmera), y = teto a mais (sobe a câmera). Zero nos carros.
func _folga() -> Vector2:
	var m := alvo.modelo
	if m == null or not m.eh_caminhao():
		return Vector2.ZERO
	var traseira := m.posicao_carroceria.z + m.tamanho_carroceria.z * 0.5
	if alvo.carreta != null:
		# Com carreta, a traseira é a dela (a partir da quinta roda).
		traseira = maxf(traseira, m.quinta_roda.z + alvo.carreta.comprimento_do_conjunto() * FOLGA_CARRETA)
	var teto := maxf(m.posicao_cabine.y + m.tamanho_cabine.y * 0.5, m.posicao_carroceria.y + m.tamanho_carroceria.y * 0.5)
	return Vector2(maxf(traseira - TRASEIRA_CARRO, 0.0), maxf(teto - TETO_CARRO, 0.0))
