class_name ControladorRota
extends ControladorTrafego
## Motorista do tráfego numa rota que cresce enquanto ele anda: quem monta a
## rota (o TrafegoIlha) acrescenta pontos com estender() antes de ele chegar
## ao fim. Além do que o ControladorTrafego faz (seguir a faixa, frear para
## quem está à frente), respeita o limite de cada trecho e freia antes das
## curvas, pelo raio delas: numa rua de cidade as esquinas são de 90°. Preso
## (acelerando sem sair do lugar), dá uma ré curta e tenta de novo.
##
## Contrato: além do ControladorTrafego, estender(pontos, limites) (limite em
## km/h de cada ponto novo), iniciar_rota(pontos, limites, indice),
## restante(carro, limite) e restante_de(posicao, limite) (metros até o fim
## da rota), planejar(posicao, kmh)
## (a velocidade para ali) e avancar_sem_fisica(posicao, metros), para quem
## move o carro sem física. `velocidade` passa a ser
## calculada a cada quadro; o teto é o limite do trecho.

## Aceleração lateral (m/s²) que o motorista aceita numa curva (padrão).
const ACEL_LATERAL := 3.2
## Desaceleração (m/s²) com que ele planeja chegar à velocidade da curva.
const DESACEL := 3.0
## Quanto (m) além da distância de frenagem ele olha.
const OLHAR_CURVAS := 40.0
## Raio (m) abaixo do qual a velocidade não cai mais (manobra a passo).
const RAIO_MIN := 4.0
## Velocidade (km/h) mínima numa curva.
const KMH_MIN_CURVA := 12.0
## Pontos já passados que ficam na rota (para o índice não sair dela).
const MANTER_ATRAS := 2
## Acelerando e parado por este tempo (s), ele se acha preso (numa mureta,
## num meio-fio, noutro carro de lado) e dá ré por TEMPO_RE s, virando ao
## contrário, antes de tentar de novo.
const TEMPO_TRAVADO := 2.0
const TEMPO_RE := 2.5

## Limite (km/h) de cada ponto da faixa.
var limites := PackedFloat32Array()
## Aceleração lateral (m/s²) deste motorista (um corredor aceita mais).
var acel_lateral := ACEL_LATERAL
## Quantas vezes ele deu ré para sair de um aperto desde que a rota começou.
var manobras := 0

var _travado := 0.0
var _re := 0.0


func _init() -> void:
	# Na ilha a pista sobe, desce e tem meio-fio: à frente, só os carros contam.
	mascara_frente = 2


func iniciar_rota(pontos: PackedVector3Array, novos_limites: PackedFloat32Array, inicio := 1) -> void:
	_travado = 0.0
	_re = 0.0
	manobras = 0
	faixa = pontos.duplicate()
	limites = novos_limites.duplicate()
	reiniciar(inicio)


## Acrescenta pontos ao fim da rota e descarta os que ficaram para trás.
func estender(pontos: PackedVector3Array, novos_limites: PackedFloat32Array) -> void:
	var corte := maxi(indice - MANTER_ATRAS, 0)
	if corte > 0:
		faixa = faixa.slice(corte)
		limites = limites.slice(corte)
		indice -= corte
	faixa.append_array(pontos)
	limites.append_array(novos_limites)
	chegou = false


## Metros (no plano) do carro até o fim da rota; para de contar ao passar de
## `limite` (quem só quer saber se falta pouco não percorre a rota inteira).
func restante(carro: Carro, limite := INF) -> float:
	return restante_de(carro.global_position, limite)


## O mesmo, a partir de uma posição (para quem anda pela rota sem um Carro).
func restante_de(posicao: Vector3, limite := INF) -> float:
	if faixa.size() < 2:
		return 0.0
	var i := clampi(indice, 1, faixa.size() - 1)
	var total := _no_plano(posicao, faixa[i])
	for k in range(i + 1, faixa.size()):
		if total > limite:
			break
		total += _no_plano(faixa[k - 1], faixa[k])
	return total


## A rota pode dar a volta no quarteirão: mede pelo caminho, não em linha reta.
## Só importa quando falta pouco (o ControladorTrafego freia nos últimos metros).
func _ate_o_fim(carro: Carro) -> float:
	return restante(carro, 80.0)


## Anda `distancia` metros pela rota a partir de `posicao`, sem física (para
## quem está longe da câmera), e devolve o ponto na rota. Chegando ao fim,
## marca chegou.
func avancar_sem_fisica(posicao: Vector3, distancia: float) -> Vector3:
	if faixa.size() < 2:
		chegou = true
		return posicao
	indice = clampi(indice, 1, faixa.size() - 1)
	var p := _na_rota(posicao)
	var falta := distancia
	while falta > 0.0:
		var alvo := faixa[indice]
		var ate := p.distance_to(alvo)
		if ate > falta:
			return p + (alvo - p) / ate * falta
		falta -= ate
		p = alvo
		if indice >= faixa.size() - 1:
			chegou = true
			return p
		indice += 1
	return p


## Ponto da rota (no trecho que leva ao ponto mirado) mais perto de `posicao`.
func _na_rota(posicao: Vector3) -> Vector3:
	var a := faixa[indice - 1]
	var b := faixa[indice]
	var ab := b - a
	var t := clampf((posicao - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
	return a + ab * t


func preencher(comando: ComandoPiloto, carro: Carro, delta: float) -> void:
	velocidade = planejar(carro.global_position, carro.velocidade_kmh())
	super.preencher(comando, carro, delta)
	if _re > 0.0:
		_re -= delta
		var virar := comando.direcao
		comando.zerar()
		comando.frear = 0.8
		comando.direcao = -virar
		return
	if comando.acelerar > 0.3 and absf(carro.velocidade_kmh()) < 1.5:
		_travado += delta
		if _travado > TEMPO_TRAVADO:
			_travado = 0.0
			_re = TEMPO_RE
			manobras += 1
	else:
		_travado = 0.0


## A maior velocidade (km/h) com que ainda dá para frear a tempo para cada
## curva e cada limite à frente, para quem está em `posicao` a `kmh`.
func planejar(posicao: Vector3, kmh: float) -> float:
	if faixa.size() < 2:
		return 0.0
	var i0 := clampi(indice, 1, faixa.size() - 1)
	var teto := float(limites[i0]) if i0 < limites.size() else 50.0
	var v := maxf(kmh / 3.6, 0.0)
	var alcance := v * v / (2.0 * DESACEL) + OLHAR_CURVAS
	var dist := _no_plano(posicao, faixa[i0])
	var k := i0
	while k < faixa.size() - 1 and dist < alcance:
		var antes := faixa[k] - faixa[k - 1]
		var depois := faixa[k + 1] - faixa[k]
		antes.y = 0.0
		depois.y = 0.0
		var la := antes.length()
		var ld := depois.length()
		var limite_aqui := float(limites[k]) / 3.6 if k < limites.size() else teto / 3.6
		var permitido := limite_aqui
		if la > 0.01 and ld > 0.01:
			var angulo := acos(clampf(antes.dot(depois) / (la * ld), -1.0, 1.0))
			if angulo > 0.02:
				# Raio do arco que passa pela quina: corda / (2 sen(θ/2)).
				var corda := minf(la, ld)
				var raio := maxf(corda / (2.0 * sin(angulo * 0.5)), RAIO_MIN)
				permitido = minf(permitido, maxf(sqrt(acel_lateral * raio), KMH_MIN_CURVA / 3.6))
		teto = minf(teto, sqrt(permitido * permitido + 2.0 * DESACEL * dist) * 3.6)
		dist += ld
		k += 1
	return teto
