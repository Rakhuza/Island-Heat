class_name ControladorIA
extends ControladorPiloto
## Piloto automático: segue uma linha de corrida e ajusta a velocidade pelas
## curvas e lombadas à frente, pela aderência do piso e pela velocidade máxima
## do carro. Freia antes das curvas contando a distância até elas. Serve para
## os testes de tempo e é a base dos rivais.

## Pontos da linha de corrida, em ordem.
var caminho := PackedVector3Array()
## Velocidade máxima que a IA busca nas retas, em km/h. 0 = a do carro.
var velocidade_reta := 0.0
## Fração da aderência que a IA usa nas curvas (aceleração lateral = uso ×
## aderência × g).
var uso_aderencia := 0.75
## Multiplica todas as velocidades-alvo: 1,0 é o piloto automático dos testes;
## valores menores deixam o rival mais lento e previsível.
var ritmo := 1.0

## Liga o nitro nas retas (só faz efeito se o carro tiver nitro).
var usa_nitro := true

## Velocidade que a IA buscou no último quadro, em km/h (para testes e depuração).
var velocidade_alvo := 0.0

## Fração da aderência que a IA conta usar para frear antes de uma curva.
const FATOR_FRENAGEM := 0.5
## A IA só liga o nitro faltando ao menos isto para a velocidade-alvo, em km/h.
const FOLGA_NITRO := 25.0
## Distância para cada lado usada para medir o raio da linha num ponto, em m.
const MEIA_BASE_RAIO := 12.0
## Numa lombada, a IA aceita ficar até este tanto mais leve (v² ≤ fator × g × raio).
const FATOR_CRISTA := 1.2
const GRAVIDADE := 9.8

## Raio horizontal e raio de crista (lombada) da linha em cada ponto, em m.
## INF = reta ou baixada. Calculados quando o caminho muda.
## Aderência que a IA conta ter: segue a do piso, mas na grama cai devagar,
## para uma roda fora da pista ao cortar uma curva não virar uma freada brusca.
var _mu := -1.0
## Tempo (s) para a aderência esperada cair até a do piso novo.
const TEMPO_QUEDA_ADERENCIA := 1.5

var _raios := PackedFloat32Array()
var _cristas := PackedFloat32Array()


func preencher(comando: ComandoPiloto, carro: Carro, delta: float) -> void:
	comando.zerar()
	if caminho.size() < 2:
		return
	var pos := carro.global_position

	# Ponto mais próximo da linha
	var melhor := 0
	var md := 1e9
	for i in caminho.size():
		var d := Vector2(caminho[i].x - pos.x, caminho[i].z - pos.z).length_squared()
		if d < md:
			md = d
			melhor = i

	# Ponto de mira, mais longe quanto maior a velocidade
	var vel := carro.linear_velocity.length()
	var olhar := 8.0 + vel * 0.5
	var alvo := caminho[caminho.size() - 1]
	var acum := 0.0
	for i in range(melhor, caminho.size() - 1):
		acum += caminho[i].distance_to(caminho[i + 1])
		if acum > olhar:
			alvo = caminho[i + 1]
			break
	var frente := -carro.global_transform.basis.z
	frente.y = 0
	var para := alvo - pos
	para.y = 0
	# signed_angle_to com eixo UP: positivo = à esquerda
	var ang := rad_to_deg(frente.normalized().signed_angle_to(para.normalized(), Vector3.UP))
	var dir := clampf(-ang / 20.0, -1.0, 1.0)

	# Velocidade-alvo: a menor entre a deste ponto e a de cada ponto à frente,
	# descontada a distância que dá para frear até lá.
	if _raios.size() != caminho.size():
		_medir_caminho()
	var mu_piso := carro.preparacao_final.aderencia_no(carro.piso_atual)
	if _mu < 0.0 or mu_piso > _mu or carro.piso_atual != Pisos.GRAMA:
		_mu = mu_piso
	else:
		_mu = move_toward(_mu, mu_piso, (_mu - mu_piso) * delta / TEMPO_QUEDA_ADERENCIA + 0.05 * delta)
	var mu := _mu
	var v_reta := (velocidade_reta if velocidade_reta > 0.0 else carro.preparacao_final.velocidade_maxima) * ritmo / 3.6
	var desaceleracao := mu * GRAVIDADE * FATOR_FRENAGEM
	var pressao := carro.preparacao_final.pressao_dianteira + carro.preparacao_final.pressao_traseira
	var alcance := vel * vel / (2.0 * desaceleracao) + 20.0
	var v_alvo := v_reta
	var dist := 0.0
	var j := melhor
	while j < caminho.size() - 1 and dist <= alcance:
		var v_ponto := minf(v_reta, ritmo * _velocidade_de_curva(uso_aderencia * mu, _raios[j], pressao, carro.mass))
		v_ponto = minf(v_ponto, ritmo * sqrt(FATOR_CRISTA * GRAVIDADE * _cristas[j]))
		v_alvo = minf(v_alvo, sqrt(v_ponto * v_ponto + 2.0 * desaceleracao * dist))
		dist += caminho[j].distance_to(caminho[j + 1])
		j += 1
	v_alvo *= 3.6
	velocidade_alvo = v_alvo
	var kmh := carro.velocidade_kmh()

	comando.direcao = dir
	if kmh < v_alvo:
		comando.acelerar = 1.0
		# Nitro só nas retas de verdade (nenhuma curva no alcance da freada) e
		# quando ainda falta bastante para a velocidade-alvo.
		comando.nitro = usa_nitro and v_alvo >= v_reta * 3.6 * 0.98 and kmh < v_alvo - FOLGA_NITRO and absf(dir) < 0.2
	elif kmh > v_alvo + 8:
		comando.frear = clampf((kmh - v_alvo) / 30.0, 0.2, 1.0)


## Velocidade máxima numa curva de raio r com o atrito mu. Com pressão
## aerodinâmica, o apoio cresce com o quadrado da velocidade:
## v² = mu·g·r / (1 − mu·k·r/m), onde k é a pressão total (N por (m/s)²).
func _velocidade_de_curva(mu: float, r: float, k: float, massa: float) -> float:
	if k <= 0.0:
		return sqrt(mu * GRAVIDADE * r)
	var folga := 1.0 - mu * k * r / maxf(massa, 1.0)
	if folga <= 0.05:
		return INF
	return sqrt(mu * GRAVIDADE * r / folga)


## Mede, para cada ponto do caminho, o raio da curva (no plano) e o da crista
## (no perfil), usando os pontos a MEIA_BASE_RAIO metros para cada lado.
func _medir_caminho() -> void:
	var n := caminho.size()
	_raios.resize(n)
	_cristas.resize(n)
	for i in n:
		var a := _ponto_a_distancia(i, -1)
		var b := _ponto_a_distancia(i, 1)
		_raios[i] = INF
		_cristas[i] = INF
		if a == i or b == i:
			continue
		var pa := Vector2(caminho[a].x, caminho[a].z)
		var pi := Vector2(caminho[i].x, caminho[i].z)
		var pb := Vector2(caminho[b].x, caminho[b].z)
		var dois_area := absf((pi - pa).cross(pb - pa))
		if dois_area > 0.01:
			_raios[i] = pa.distance_to(pi) * pi.distance_to(pb) * pb.distance_to(pa) / (2.0 * dois_area)
		var da := pa.distance_to(pi)
		var db := pi.distance_to(pb)
		if da > 0.1 and db > 0.1:
			var rampa_antes := (caminho[i].y - caminho[a].y) / da
			var rampa_depois := (caminho[b].y - caminho[i].y) / db
			var curvatura := (rampa_antes - rampa_depois) / ((da + db) * 0.5)
			if curvatura > 0.0001:
				_cristas[i] = 1.0 / curvatura


## Índice do ponto a pelo menos MEIA_BASE_RAIO metros de i, andando no sentido dado.
func _ponto_a_distancia(i: int, sentido: int) -> int:
	var k := i
	var d := 0.0
	while d < MEIA_BASE_RAIO:
		var proximo := k + sentido
		if proximo < 0 or proximo >= caminho.size():
			break
		d += caminho[k].distance_to(caminho[proximo])
		k = proximo
	return k
