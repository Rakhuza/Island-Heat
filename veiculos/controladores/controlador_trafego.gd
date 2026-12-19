class_name ControladorTrafego
extends ControladorPiloto
## Motorista do tráfego: segue uma faixa (pontos no mundo, na ordem em que se
## anda), na velocidade de cruzeiro, freando para quem está à frente e para o
## fim da faixa, onde para e marca `chegou`. Olha à frente com uma caixa da
## largura de um carro, na altura dos para-choques.
##
## Com carreta engatada, deixa mais espaço e freia mais cedo (o conjunto
## pesa o dobro e a carreta freia com força fixa).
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
## Com carreta: a folga e os km/h por metro livre mudam nestas proporções.
const FOLGA_COM_CARRETA := 1.6
const KMH_COM_CARRETA := 0.65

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
	var kmh_por_metro := KMH_POR_METRO * (KMH_COM_CARRETA if com_carreta else 1.0)
	var folga := FOLGA * (FOLGA_COM_CARRETA if com_carreta else 1.0)
	var desejada := minf(velocidade, maxf(ate_fim - 4.0, 0.0) * kmh_por_metro)
	var livre := espaco_a_frente(carro)
	desejada = minf(desejada, maxf(livre - folga, 0.0) * kmh_por_metro)
	if desejada < 1.0 and v < 2.0:
		comando.freio_de_mao = true
	elif v < desejada:
		comando.acelerar = clampf((desejada - v) / 15.0, 0.2, 1.0)
	elif v > desejada + 3.0:
		comando.frear = clampf((v - desejada) / 20.0, 0.1, 1.0)


## Metros até o fim da faixa (em linha reta, no plano).
func _ate_o_fim(carro: Carro) -> float:
	return _no_plano(carro.global_position, faixa[faixa.size() - 1])


## Metros livres à frente do para-choque (INF se não há nada até o alcance).
func espaco_a_frente(carro: Carro) -> float:
	var m := carro.modelo
	var frente := -carro.global_basis.z
	var bico := minf(m.posicao_carroceria.z - m.tamanho_carroceria.z * 0.5, m.posicao_cabine.z - m.tamanho_cabine.z * 0.5)
	var caixa := BoxShape3D.new()
	caixa.size = Vector3(1.6, 0.8, 0.4)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = caixa
	q.transform = Transform3D(carro.global_basis, carro.global_transform * Vector3(0, 0.1, bico - 0.4))
	q.motion = frente * ALCANCE
	var excluir: Array[RID] = [carro.get_rid()]
	if carro.carreta != null:
		for u in carro.carreta.unidades():
			excluir.append(u.get_rid())
	q.exclude = excluir
	q.collision_mask = mascara_frente
	var r := carro.get_world_3d().direct_space_state.cast_motion(q)
	if r.is_empty() or r[0] >= 1.0:
		return INF
	return r[0] * ALCANCE


static func _no_plano(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()
