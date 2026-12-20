class_name ControladorTrafego
extends ControladorPiloto
## Motorista do tráfego: segue uma faixa (pontos no mundo, na ordem em que se
## anda), na velocidade de cruzeiro, freando para quem está à frente e para o
## fim da faixa, onde para e marca `chegou`. Olha à frente com uma caixa da
## largura de um carro, na altura dos para-choques.
##
## Com carreta engatada, deixa mais espaço, olha mais longe e freia mais cedo,
## conforme a velocidade: um bitrem cheio precisa de quase 60 m para parar de
## 60 km/h.
##
## Contrato: recebe faixa (PackedVector3Array), velocidade (km/h) e espera
## (s parado antes de sair); oferece reiniciar(indice) e chegou; preenche o
## comando como qualquer piloto.

## Distância (m) do ponto que o motorista mira, à frente.
const OLHAR := 14.0
## Até onde (m) ele olha para ver quem está à frente.
const ALCANCE := 45.0
## Espaço livre (m) que ele deixa para quem está parado à frente.
const FOLGA := 8.0
## Quanto da velocidade (km/h) cada metro livre permite ao chegar perto.
const KMH_POR_METRO := 2.2
## Quantos km/h acima da velocidade desejada pedem o freio todo.
const KMH_FREIO_TODO := 20.0
const KMH_FREIO_TODO_COM_CARRETA := 8.0
## Com carreta: quanto a folga cresce, a desaceleração (m/s²) com que ele planeja
## parar, menos da metade da que o conjunto mais pesado consegue, e quanto a mais
## (m) ele olha além da distância dessa parada.
const FOLGA_COM_CARRETA := 1.6
const DESACEL_COM_CARRETA := 1.1
const OLHAR_COM_CARRETA := 15.0

var faixa := PackedVector3Array()
var velocidade := 70.0
var chegou := false
## Segundos parado (com o freio de mão) antes de sair.
var espera := 0.0
## Ponto da faixa que ele mira agora.
var indice := 1
## Camadas que ele vê à frente. Todas por padrão (as carretas ficam na camada
## do cenário); onde a pista sobe, desce ou tem meio-fio, vale ver só os
## carros (camada 2), senão a própria pista parece um obstáculo.
var mascara_frente := 0xFFFFFFFF


func reiniciar(inicio := 1) -> void:
	indice = clampi(inicio, 1, maxi(faixa.size() - 1, 1))
	chegou = false


func preencher(comando: ComandoPiloto, carro: Carro, delta: float) -> void:
	comando.zerar()
	espera -= delta
	if faixa.size() < 2 or espera > 0.0:
		comando.freio_de_mao = true
		return
	var pos := carro.global_position
	# Passa os pontos já alcançados e os que ficaram para trás (depois de um
	# teleporte, por exemplo).
	while indice < faixa.size() - 1 and (_no_plano(pos, faixa[indice]) < OLHAR \
			or (carro.global_transform.affine_inverse() * faixa[indice]).z > 0.0):
		indice += 1
	var v := carro.velocidade_kmh()
	var ate_fim := _ate_o_fim(carro)
	if indice == faixa.size() - 1 and ate_fim < 6.0:
		chegou = true
	if chegou:
		comando.freio_de_mao = true
		return
	var local := carro.global_transform.affine_inverse() * faixa[indice]
	comando.direcao = clampf(atan2(local.x, -local.z) * 2.0, -1.0, 1.0)
	var com_carreta := carro.carreta != null
	var folga := FOLGA * (FOLGA_COM_CARRETA if com_carreta else 1.0)
	var desejada := minf(velocidade, _para_parar_em(ate_fim - 4.0, com_carreta))
	desejada = minf(desejada, _para_parar_em(espaco_a_frente(carro) - folga, com_carreta))
	if desejada < 1.0 and v < 2.0:
		comando.freio_de_mao = true
	elif v < desejada:
		comando.acelerar = clampf((desejada - v) / 15.0, 0.2, 1.0)
	elif v > desejada + (1.0 if com_carreta else 3.0):
		comando.frear = clampf((v - desejada) / (KMH_FREIO_TODO_COM_CARRETA if com_carreta else KMH_FREIO_TODO), 0.1, 1.0)


## A velocidade (km/h) da qual ele ainda para, com calma, nestes metros.
static func _para_parar_em(metros: float, com_carreta: bool) -> float:
	var livres := maxf(metros, 0.0)
	return sqrt(2.0 * DESACEL_COM_CARRETA * livres) * 3.6 if com_carreta else livres * KMH_POR_METRO


## Para onde ele olha. Com carreta, na inclinação da faixa: o peso levanta o bico
## do cavalo, e a 100 m o olhar passaria por cima de um carro.
func _rumo(carro: Carro) -> Vector3:
	var frente := -carro.global_basis.z
	if carro.carreta == null or faixa.size() < 2:
		return frente
	var trecho := faixa[indice] - faixa[indice - 1]
	var plano := Vector2(trecho.x, trecho.z).length()
	frente.y = 0.0
	frente = frente.normalized()
	return (frente + Vector3.UP * (trecho.y / plano if plano > 0.1 else 0.0)).normalized()


## Até onde (m) ele olha: com carreta, o bastante para parar.
static func _alcance(carro: Carro) -> float:
	if carro.carreta == null:
		return ALCANCE
	var v := maxf(carro.velocidade_kmh(), 0.0) / 3.6
	return maxf(ALCANCE, v * v / (2.0 * DESACEL_COM_CARRETA) + FOLGA * FOLGA_COM_CARRETA + OLHAR_COM_CARRETA)


## Metros até o fim da faixa (em linha reta, no plano).
func _ate_o_fim(carro: Carro) -> float:
	return _no_plano(carro.global_position, faixa[faixa.size() - 1])


## Metros livres à frente do para-choque (INF se não há nada até o alcance).
func espaco_a_frente(carro: Carro) -> float:
	var m := carro.modelo
	var frente := _rumo(carro)
	var bico := minf(m.posicao_carroceria.z - m.tamanho_carroceria.z * 0.5, m.posicao_cabine.z - m.tamanho_cabine.z * 0.5)
	var caixa := BoxShape3D.new()
	caixa.size = Vector3(1.6, 0.8, 0.4)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = caixa
	q.transform = Transform3D(carro.global_basis, carro.global_transform * Vector3(0, 0.1, bico - 0.4))
	var alcance := _alcance(carro)
	q.motion = frente * alcance
	var excluir: Array[RID] = [carro.get_rid()]
	if carro.carreta != null:
		for u in carro.carreta.unidades():
			excluir.append(u.get_rid())
	q.exclude = excluir
	q.collision_mask = mascara_frente
	var r := carro.get_world_3d().direct_space_state.cast_motion(q)
	if r.is_empty() or r[0] >= 1.0:
		return INF
	return r[0] * alcance


static func _no_plano(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()
