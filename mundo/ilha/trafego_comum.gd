class_name TrafegoComum
extends Node
## O tráfego comum da ilha: muitos carros que só andam pelas vias, com uma
## simulação básica que custa quase nada. Cada um é um VeiculoSimples (o
## modelo 3D e uma caixa de colisão, sem física de carro) que segue a sua
## rota na RedeVias: acelera e freia até a velocidade que o motorista
## planejaria (limite da via e curvas, ControladorRota.planejar()) e segura a
## distância de quem está à frente na mesma faixa (outro carro do tráfego, um
## corredor ou o jogador). O jogador bate nele como num obstáculo que anda.
##
## Os carros nascem entre RAIO_NASCER_MIN e RAIO_NASCER_MAX do alvo, fora da
## vista da câmera; quem passa de RAIO_SUMIR, chega a um beco sem saída ou
## fica parado tempo demais volta a nascer perto do alvo. Voltar a nascer só
## muda o lugar (o modelo e a pintura ficam), para não carregar nada no meio
## do jogo.
##
## Contrato: recebe rede, mundo (VeiculosMundo: sorteio do modelo e da
## pintura), alvo e quantidade; outros (os corpos que também contam como
## obstáculo, como os corredores); iniciar() põe os carros; oferece
## veiculos, velocidade_de(i), reciclados.

const ROTA_A_FRENTE_M := 160.0
const RAIO_NASCER_MIN := 90.0
const RAIO_NASCER_INICIO := 30.0
const RAIO_NASCER_MAX := 380.0
const RAIO_SUMIR := 520.0
## Quem volta a nascer não aparece à vista da câmera a menos disto (m).
const RAIO_SEM_VER := 300.0
## Distância mínima (m) de outro veículo onde alguém nasce.
const RAIO_LIVRE := 14.0
## Parado por este tempo (s), volta a nascer (um engarrafamento que travou).
const TEMPO_PRESO := 30.0
## Aceleração e freada (m/s²); a freada forte é para quem aparece à frente.
const ACEL := 2.2
const FREIO := 3.5
const FREIO_FORTE := 8.0
## Até onde (m) ele olha à frente na faixa, a largura (m, para cada lado) do
## que conta como "na faixa" e a folga (m) que deixa para quem está parado.
const OLHAR_M := 50.0
const MEIA_FAIXA := 1.8
const FOLGA_M := 4.0
## Planejar a velocidade, estender a rota e ver se precisa voltar a nascer:
## um grupo de carros por quadro, cada um a cada QUADROS_PLANO quadros. Olhar
## à frente: a cada QUADROS_FRENTE quadros.
const QUADROS_PLANO := 8
const QUADROS_FRENTE := 4
## Quantos voltam a nascer, no máximo, por quadro.
const RECICLAR_POR_QUADRO := 1

var rede: RedeVias
var mundo: VeiculosMundo
var alvo: Node3D
var quantidade := 40
## Corpos que também contam como obstáculo à frente (os corredores).
var outros: Array[Node3D] = []
var veiculos: Array[VeiculoSimples] = []
var reciclados := 0

## Por carro (mesmo índice de veiculos): {"piloto", "rota" (estado do
## NavegadorRede), "chao" (ponto na rota), "frente", "v" (m/s), "plano" (m/s),
## "livre" (m/s), "parado" (s)}.
var _estado: Array[Dictionary] = []
var _navegador: NavegadorRede
var _quadro := 0
var _farois := false
var _tempo_farois := 0.0


func iniciar() -> void:
	_navegador = NavegadorRede.new(rede, mundo.rng)
	_farois = _farois_acesos()
	for k in quantidade:
		var lugar := _lugar_livre(RAIO_NASCER_INICIO, false)
		if lugar.is_empty():
			continue
		var v := VeiculoSimples.new()
		v.name = "Comum%d" % k
		add_child(v)
		v.montar(mundo.sortear("carro"), mundo.pintura().cor_pintura)
		veiculos.append(v)
		_estado.append({})
		_comecar(veiculos.size() - 1, lugar)


## Velocidade (km/h) do carro i.
func velocidade_de(i: int) -> float:
	return float(_estado[i]["v"]) * 3.6


func _physics_process(delta: float) -> void:
	if rede == null or alvo == null:
		return
	_quadro += 1
	_tempo_farois -= delta
	if _tempo_farois <= 0.0:
		_tempo_farois = 2.0
		_farois = _farois_acesos()
	var a_reciclar := 0
	for i in veiculos.size():
		var c := veiculos[i]
		var e := _estado[i]
		var piloto: ControladorRota = e["piloto"]
		var chao: Vector3 = e["chao"]
		var vel := float(e["v"])
		if (i + _quadro) % QUADROS_PLANO == 0:
			e["plano"] = piloto.planejar(chao, vel * 3.6) / 3.6
			_navegador.garantir(piloto, chao, e["rota"], ROTA_A_FRENTE_M)
			var longe := _no_plano(chao, alvo.global_position) > RAIO_SUMIR
			var preso := float(e["parado"]) > TEMPO_PRESO
			if (longe or preso or piloto.chegou) and a_reciclar < RECICLAR_POR_QUADRO:
				if _reciclar(i):
					a_reciclar += 1
					continue
		if (i + _quadro) % QUADROS_FRENTE == 0:
			e["livre"] = _livre_a_frente(i)
		var alvo_ms := minf(float(e["plano"]), float(e["livre"]))
		var freando := false
		if vel < alvo_ms:
			vel = minf(vel + ACEL * delta, alvo_ms)
		else:
			var freio := FREIO_FORTE if vel - alvo_ms > 4.0 else FREIO
			vel = maxf(vel - freio * delta, alvo_ms)
			freando = vel - alvo_ms > 0.3 or alvo_ms < 0.5
		e["v"] = vel
		e["parado"] = float(e["parado"]) + delta if vel < 0.5 else 0.0
		var anda := vel * delta
		chao = piloto.avancar_sem_fisica(chao, anda)
		e["chao"] = chao
		var mira := piloto.faixa[clampi(piloto.indice, 0, piloto.faixa.size() - 1)] - chao
		var frente: Vector3 = e["frente"]
		if mira.length_squared() > 0.25:
			frente = frente.lerp(mira.normalized(), minf(delta * 8.0, 1.0)).normalized()
			e["frente"] = frente
		c.posicionar(chao, frente, anda)
		c.luzes(_farois, freando)


## Põe o carro i na rota a partir de um lugar de RedeVias.ponto_aleatorio().
func _comecar(i: int, lugar: Dictionary) -> void:
	var piloto := ControladorRota.new()
	var rota := _navegador.comecar(piloto, lugar, ROTA_A_FRENTE_M)
	var t: Transform3D = lugar["transform"]
	var chao := t.origin
	var frente := -t.basis.z
	var plano := piloto.planejar(chao, 0.0) / 3.6
	_estado[i] = {"piloto": piloto, "rota": rota, "chao": chao, "frente": frente,
			"v": plano * 0.8, "plano": plano, "livre": INF, "parado": 0.0}
	veiculos[i].posicionar(chao, frente, 0.0)
	veiculos[i].reset_physics_interpolation()


## A velocidade (m/s) que dá para ter com quem está à frente na faixa: a dele
## mais o que dá para frear até a folga.
func _livre_a_frente(i: int) -> float:
	var e := _estado[i]
	var p: Vector3 = e["chao"]
	var f: Vector3 = e["frente"]
	var frente := Vector3(f.x, 0.0, f.z).normalized()
	var melhor := INF
	var meu_meio := veiculos[i].comprimento * 0.5
	for k in veiculos.size():
		if k == i:
			continue
		var outro: Vector3 = _estado[k]["chao"]
		var lim := _limite_atras(p, frente, outro, meu_meio + veiculos[k].comprimento * 0.5, float(_estado[k]["v"]), _estado[k]["frente"])
		melhor = minf(melhor, lim)
	for corpo in outros:
		melhor = minf(melhor, _limite_corpo(p, frente, corpo, meu_meio + 2.2))
	if alvo is RigidBody3D:
		melhor = minf(melhor, _limite_corpo(p, frente, alvo, meu_meio + 2.2))
	return melhor


func _limite_corpo(p: Vector3, frente: Vector3, corpo: Node3D, meio: float) -> float:
	var vel := 0.0
	var dir := -corpo.global_basis.z
	if corpo is RigidBody3D:
		vel = (corpo as RigidBody3D).linear_velocity.dot(frente)
	return _limite_atras(p, frente, corpo.global_position, meio, vel, dir)


func _limite_atras(p: Vector3, frente: Vector3, outro: Vector3, meio: float, vel_outro: float, dir_outro: Vector3) -> float:
	var rel := outro - p
	if absf(rel.y) > 4.0:
		return INF
	var adiante := rel.x * frente.x + rel.z * frente.z
	if adiante <= 0.0 or adiante > OLHAR_M:
		return INF
	var lado := absf(rel.x * frente.z - rel.z * frente.x)
	if lado > MEIA_FAIXA:
		return INF
	# Só conta a velocidade de quem vai para o mesmo lado.
	var v_outro := maxf(vel_outro, 0.0) if Vector3(dir_outro.x, 0.0, dir_outro.z).dot(frente) > 0.5 else 0.0
	var vao := adiante - meio - FOLGA_M
	if vao <= 0.0:
		return 0.0
	return v_outro + sqrt(2.0 * FREIO * vao)


## Volta a nascer perto do alvo (mesmo modelo e pintura), se achar um lugar.
func _reciclar(i: int) -> bool:
	var lugar := _lugar_livre(RAIO_NASCER_MIN, true)
	if lugar.is_empty():
		return false
	_comecar(i, lugar)
	reciclados += 1
	return true


func _lugar_livre(raio_min: float, fora_da_vista: bool) -> Dictionary:
	var camera := get_viewport().get_camera_3d() if fora_da_vista else null
	for tentativa in 12:
		var lugar := rede.ponto_aleatorio(mundo.rng, alvo.global_position, raio_min, RAIO_NASCER_MAX)
		if lugar.is_empty():
			return {}
		var t: Transform3D = lugar["transform"]
		if camera != null and t.origin.distance_to(camera.global_position) < RAIO_SEM_VER \
				and camera.is_position_in_frustum(t.origin + Vector3.UP):
			continue
		if _livre(t.origin):
			return lugar
	return {}


func _livre(ponto: Vector3) -> bool:
	for e in _estado:
		if not e.is_empty() and (e["chao"] as Vector3).distance_to(ponto) < RAIO_LIVRE:
			return false
	for corpo in outros:
		if corpo.global_position.distance_to(ponto) < RAIO_LIVRE:
			return false
	return alvo.global_position.distance_to(ponto) > RAIO_LIVRE


func _farois_acesos() -> bool:
	return Relogio.esta_entre(CarroVisual.HORA_ACENDER, CarroVisual.HORA_APAGAR)


static func _no_plano(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()
