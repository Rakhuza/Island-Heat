class_name RodaVeiculo
extends RefCounted
## Uma roda: suspensão por raycast e pneu, a mesma física para todo veículo. O
## Carro tem quatro; a carreta (docs/caminhoes.md) terá as dela, sem tração.
## A cada quadro de física, o veículo preenche um Quadro (o que vale para todas
## as suas rodas) e chama simular() em cada roda, na ordem. A roda lança o raio
## até o chão e aplica no corpo a mola e o amortecedor, a força longitudinal
## (motor, autoblocante, freio, freio de mão, rolamento e freio motor) e a
## lateral, limitadas juntas pelo círculo de atrito do pneu. Na largada, a roda
## motriz que recebe força demais patina; com controle de largada, não.
## Sobre um corpo que se move (a cegonha), a roda mede o deslizamento em
## relação a ele e devolve a ele as forças que faz: o carro anda junto com a
## carreta e pesa sobre ela.
## Num veículo parado (Quadro.parado), o pneu também se agarra ao ponto do chão
## em que está: sem isso, só responde à velocidade, e uma força pequena e
## constante (o peso, com o corpo um pouco inclinado) o faz andar devagar.
##
## Contrato:
##   recebe   posicao (no corpo, frente = -Z), raio, dianteira (esterça e não
##            tem freio de mão) e, a cada quadro, o Quadro, a força do motor e a
##            de freio desta roda e o que a outra roda do eixo deixou de passar
##            ao chão no quadro anterior (autoblocante)
##   faz      aplica as forças no Quadro.corpo
##   oferece  no_chao, em_carreta, distancia, piso, giro, excesso_motor, derrapando, patinando

## Resistência ao rolamento da roda no chão, em N por m/s.
const ROLAMENTO := 1.5
## Altura acima do chão em que a força longitudinal dos pneus é aplicada: a do
## centro de massa (≈ 0,2 m), para acelerar e frear não passarem peso de um
## eixo para o outro. Mais alto, o carro afunda a frente ao acelerar e a
## tração traseira perde força; mais baixo (no chão, como num carro de
## verdade), os carros potentes ficam instáveis nas freadas e saídas de curva.
const ALTURA_FORCA_LONGITUDINAL := 0.2
## Altura acima do chão da força lateral, padrão: um pouco acima da
## longitudinal, para o veículo não capotar à toa nas curvas. Cada modelo
## diz a sua (ModeloCarro/ModeloCarreta.altura_forca_lateral, no Quadro): os
## caminhões, mais baixa, inclinam mais e tombam numa curva rápida demais.
const ALTURA_FORCA_LATERAL := 0.4
## Na largada, a roda motriz patina quando o motor pede mais que esta fração
## acima do que o pneu passa ao chão...
const TOLERANCIA_PATINAR := 0.05
## ...e, patinando, perde esta fração da aderência.
const PERDA_PATINANDO := 0.12
## Força do freio de mão na roda, em fração do peso do veículo.
const FREIO_DE_MAO := 0.5
## Teto da força da mola, em pesos do veículo.
const MOLA_MAXIMA := 2.5
## Quanto do deslizamento lateral a roda tenta anular em um quadro.
const CORRECAO_LATERAL := 0.85
## Acima deste deslizamento lateral (m/s), a roda no limite conta como derrapando.
const DESLIZE_DERRAPANDO := 2.0
const GRAVIDADE := 9.8
## Parado, a força que puxa a roda de volta ao ponto em que agarrou: aceleração
## (m/s²) por metro de distância. Mais longe que a folga (m), agarra de novo.
const AGARRE_PARADO := 20.0
const FOLGA_PARADO := 0.1


## O que vale para todas as rodas de um veículo num quadro de física.
class Quadro:
	var corpo: RigidBody3D
	var espaco: PhysicsDirectSpaceState3D
	var delta := 0.0
	## Eixos do corpo no mundo.
	var up := Vector3.UP
	var frente := Vector3.FORWARD
	## Acerto: suspensão, aderência, autoblocante, controle de largada.
	var preparacao: Preparacao
	## Massa do veículo (teto da mola e freio de mão) e a parte de cada roda.
	var massa := 0.0
	var massa_roda := 0.0
	## Ângulo das rodas dianteiras, em graus (positivo = direita).
	var angulo_direcao := 0.0
	## Freio de mão puxado (só nas rodas traseiras).
	var freio_de_mao := false
	## Saindo parado: a roda motriz com força demais patina.
	var largando := false
	## Força máxima do freio motor em cada roda (0 = acelerando, dando ré ou
	## sem motor).
	var freio_motor := 0.0
	## Altura acima do chão onde a força lateral dos pneus é aplicada.
	var altura_forca_lateral := ALTURA_FORCA_LATERAL
	## Parado e freado: as rodas se agarram ao ponto do chão em que estão.
	var parado := false
	## A mola empurra na direção do chão, não na do corpo: inclinado uma fração de
	## grau pela carga, um corpo pesado ganhava um empurrão para a frente ou para
	## trás, e parado ia andando.
	var mola_pelo_chao := false


var posicao := Vector3.ZERO
var raio := 0.33
## Roda da frente: esterça e não tem freio de mão.
var dianteira := false
## Rigidez a mais da mola desta roda, em N/m (a suspensão a ar do cavalo com a
## carreta carregada). O amortecedor acompanha.
var reforco_mola := 0.0

## A roda tocou o chão no último quadro.
var no_chao := false
## Distância do ponto de fixação até o chão (o curso inteiro, no ar).
var distancia := 0.0
## O chão dela é uma carreta (o piso ou a rampa).
var em_carreta := false
## Piso sob a roda (Pisos), no último quadro em que tocou o chão.
var piso := Pisos.ASFALTO
## Ângulo de giro acumulado, em radianos.
var giro := 0.0
## Força do motor que a roda não conseguiu passar ao chão (patinou), para o
## autoblocante mandar para a outra roda do eixo no quadro seguinte.
var excesso_motor := 0.0
## A roda está no limite do pneu, deslizando de lado.
var derrapando := false
## A roda motriz patinou na largada (sem controle de largada).
var patinando := false

## O ponto do chão em que a roda parada se agarrou (INF = nenhum).
var _agarrada := Vector3.INF


func _init(nova_posicao := Vector3.ZERO, novo_raio := 0.33, eh_dianteira := false) -> void:
	posicao = nova_posicao
	raio = novo_raio
	dianteira = eh_dianteira


## Um quadro de física da roda. forca_motor e forca_freio são as desta roda
## (0 = nada); excesso_vizinha, o excesso_motor da outra roda do eixo no quadro
## anterior.
func simular(q: Quadro, forca_motor: float, forca_freio: float, excesso_vizinha: float) -> void:
	var p := q.preparacao
	var corpo := q.corpo
	var up := q.up
	var delta := q.delta
	derrapando = false
	patinando = false
	var comprimento := p.curso_suspensao + raio
	var origem := corpo.global_transform * posicao
	var consulta := PhysicsRayQueryParameters3D.create(origem, origem - up * comprimento, 1)
	consulta.exclude = [corpo.get_rid()]
	var hit := q.espaco.intersect_ray(consulta)
	if hit.is_empty():
		no_chao = false
		distancia = comprimento
		excesso_motor = 0.0
		_agarrada = Vector3.INF
		em_carreta = false
		return
	var ponto: Vector3 = hit["position"]
	var dist := origem.distance_to(ponto)
	no_chao = true
	distancia = dist

	piso = Pisos.ASFALTO
	var chao: Object = hit["collider"]
	var corpo_chao := chao as RigidBody3D
	em_carreta = corpo_chao is Carreta
	if chao != null:
		# Terrenos grandes (TerrenoIlha) dizem o piso de cada ponto.
		if chao.has_method("piso_em"):
			piso = str(chao.call("piso_em", ponto))
		elif chao.has_meta("piso"):
			piso = str(chao.get_meta("piso"))

	# Mola e amortecedor
	var compressao := comprimento - dist
	var offset := ponto - corpo.global_position
	var vel_ponto := corpo.linear_velocity + corpo.angular_velocity.cross(offset)
	if corpo_chao != null:
		# Chão que se move: o que conta é a velocidade em relação a ele.
		vel_ponto -= corpo_chao.linear_velocity + corpo_chao.angular_velocity.cross(ponto - corpo_chao.global_position)
	var vel_mola := vel_ponto.dot(up)
	var rigidez := p.rigidez_mola + reforco_mola
	var amortecimento := p.amortecimento
	if reforco_mola > 0.0:
		amortecimento *= sqrt(rigidez / p.rigidez_mola)
	var f_mola := rigidez * compressao - amortecimento * vel_mola
	f_mola = clampf(f_mola, 0.0, q.massa * GRAVIDADE * MOLA_MAXIMA)
	var empurra := (hit["normal"] as Vector3 if q.mola_pelo_chao else up) * f_mola
	corpo.apply_force(empurra, offset)
	if corpo_chao != null:
		corpo_chao.apply_force(-empurra, ponto - corpo_chao.global_position)

	# Direção da roda
	var frente_roda := q.frente
	if dianteira:
		frente_roda = q.frente.rotated(up, -deg_to_rad(q.angulo_direcao))
	var lado := frente_roda.cross(up).normalized()
	var v_lat := vel_ponto.dot(lado)
	var v_long := vel_ponto.dot(frente_roda)

	# Aderência disponível nesta roda
	var freio_mao := q.freio_de_mao and not dianteira
	var mu := p.aderencia_no(piso) * (p.aderencia_frente if dianteira else p.aderencia_tras)
	if freio_mao and not q.parado:
		mu *= p.aderencia_freio_de_mao
	var limite := mu * f_mola

	# Força lateral: tenta anular o deslizamento lateral
	var f_lat := -v_lat * q.massa_roda / delta * CORRECAO_LATERAL

	# Força longitudinal: motor, freio, freio de mão e rolamento
	var f_long := 0.0
	var forca_motor_roda := forca_motor
	if q.largando and forca_motor_roda > 0.0:
		if p.controle_largada > 0.0:
			# Controle de largada: mais aderência com o giro certo e a força
			# segura no que o pneu passa ao chão.
			limite *= 1.0 + p.ganho_largada(piso)
			forca_motor_roda = minf(forca_motor_roda, sqrt(maxf(limite * limite - f_lat * f_lat, 0.0)))
		elif forca_motor_roda > sqrt(maxf(limite * limite - f_lat * f_lat, 0.0)) * (1.0 + TOLERANCIA_PATINAR):
			# Sem controle, a roda que recebe força demais patina.
			limite *= 1.0 - PERDA_PATINANDO
			patinando = true
	f_long += forca_motor_roda
	if p.travamento > 0.0:
		# Autoblocante: o que a outra roda do eixo patinou vem para esta.
		f_long += excesso_vizinha * p.travamento
		var folga := sqrt(maxf(limite * limite - f_lat * f_lat, 0.0))
		excesso_motor = signf(forca_motor_roda) * maxf(absf(forca_motor_roda) - folga, 0.0)
	if forca_freio > 0.0:
		f_long -= signf(v_long) * minf(forca_freio, absf(v_long) * q.massa_roda / delta)
	if freio_mao:
		f_long -= signf(v_long) * minf(q.massa * GRAVIDADE * FREIO_DE_MAO, absf(v_long) * q.massa_roda / delta)
	f_long -= v_long * ROLAMENTO
	if q.freio_motor > 0.0:
		f_long -= signf(v_long) * minf(q.freio_motor, absf(v_long) * q.massa_roda / delta)

	if q.parado and corpo_chao == null:
		var falta := _agarrada - ponto
		if not _agarrada.is_finite() or falta.length() > FOLGA_PARADO:
			_agarrada = ponto
		else:
			f_long += falta.dot(frente_roda) * AGARRE_PARADO * q.massa_roda
			f_lat += falta.dot(lado) * AGARRE_PARADO * q.massa_roda
	else:
		_agarrada = Vector3.INF

	# Círculo de atrito: a soma não passa do limite do pneu
	var f := Vector2(f_long, f_lat)
	if f.length() > limite:
		f = f.normalized() * limite
		if absf(v_lat) > DESLIZE_DERRAPANDO:
			derrapando = true

	# A força longitudinal vai na altura do centro de massa (ver
	# ALTURA_FORCA_LONGITUDINAL); a lateral, um pouco acima.
	corpo.apply_force(frente_roda * f.x, ponto + up * ALTURA_FORCA_LONGITUDINAL - corpo.global_position)
	corpo.apply_force(lado * f.y, ponto + up * q.altura_forca_lateral - corpo.global_position)
	if corpo_chao != null:
		corpo_chao.apply_force(-(frente_roda * f.x + lado * f.y), ponto - corpo_chao.global_position)

	giro += v_long / raio * delta
