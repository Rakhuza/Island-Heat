class_name TrafegoComum
extends Node
## O tráfego comum da ilha: muitos carros que só andam pelas vias, com uma
## simulação básica que custa quase nada. Cada um é um VeiculoSimples (o
## modelo 3D e uma caixa de colisão, sem física de carro) que segue a sua
## rota na RedeVias: acelera e freia até a velocidade que o motorista
## planejaria (limite da via e curvas, ControladorRota.planejar()) e segura a
## distância de quem está à frente na mesma faixa (outro carro do tráfego, um
## corredor ou o jogador).
##
## Batidas: o carro anda congelado (sem custo na física) e só ganha massa
## (VeiculoSimples, modo SOLTO) quando um corpo que pode bater nele (o
## jogador, um corredor ou outro carro do tráfego que está deslizando) chega
## perto o bastante para encostar em ACORDAR_S. Solto, ele segue a rota pelo
## motorista; batido, desliza; assentado, volta para a faixa se ficou perto
## dela e no rumo certo, ou vira destroço, que só volta a nascer fora da vista.
## Quem ficou solto sem ninguém perto por TEMPO_ADORMECER s congela de novo.
##
## Os carros nascem entre RAIO_NASCER_MIN e RAIO_NASCER_MAX do alvo, fora da
## vista da câmera; quem passa de RAIO_SUMIR, chega a um beco sem saída ou
## fica parado tempo demais volta a nascer perto do alvo. Voltar a nascer só
## muda o lugar (o modelo e a pintura ficam), para não carregar nada no meio
## do jogo.
##
## Para não comparar cada carro com todos, uma grade de CELULA_M diz quem
## está perto de quem; e quem está a mais de RAIO_MEIO_PASSO anda em quadros
## alternados.
##
## Anda no _process (uma vez por quadro de tela).
##
## Contrato: recebe rede, mundo (VeiculosMundo: sorteio do modelo e da
## pintura), alvo e quantidade; outros (os corpos que também contam como
## obstáculo e podem bater, como os corredores); iniciar() põe os carros;
## oferece veiculos, velocidade_de(i), reciclados, batidas (quantos perderam
## o controle) e retomadas (quantos voltaram para a faixa depois).

const ROTA_A_FRENTE_M := 160.0
const RAIO_NASCER_MIN := 80.0
const RAIO_NASCER_INICIO := 30.0
const RAIO_NASCER_MAX := 480.0
const RAIO_SUMIR := 620.0
## Quem volta a nascer não aparece à vista da câmera a menos disto (m).
const RAIO_SEM_VER := 320.0
## Além disto (m) do alvo, o carro anda em quadros alternados (com o dobro do
## passo): de longe não se vê a diferença, e o custo cai pela metade.
const RAIO_MEIO_PASSO := 220.0
## Lado (m) das células da grade que diz quem está perto de quem (para olhar à
## frente sem comparar cada carro com todos os outros).
const CELULA_M := 50.0
## Além disto (m) da câmera, as rodas não giram (não se vê, e cada roda
## mexida custa).
const RAIO_RODAS := 90.0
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
## Um carro ganha massa quando alguém que pode bater nele chegaria a encostar
## em ACORDAR_S s (no ritmo em que se aproximam), com MARGEM_ACORDAR m de folga.
const ACORDAR_S := 0.4
const MARGEM_ACORDAR := 2.5
## Solto sem ninguém por perto por este tempo (s), e perto do ponto da rota,
## congela de novo.
const TEMPO_ADORMECER := 1.0
const PERTO_DA_ROTA := 0.4
## Assentado depois da batida: volta para a faixa se ficou a menos disto (m)
## dela, com o rumo a menos de RUMO_RETOMAR (cosseno) do dela, e se ainda não
## tentou TENTATIVAS vezes (batendo de novo no caminho).
const RETOMAR_M := 8.0
const RUMO_RETOMAR := 0.3
const TENTATIVAS := 2
## Um destroço volta a nascer depois disto (s), se estiver fora da vista.
const TEMPO_DESTROCO := 12.0
## Quem desliza mais rápido que isto (m/s) acorda os carros em que pode bater.
const DESLIZANDO_MS := 1.5

var rede: RedeVias
var mundo: VeiculosMundo
var alvo: Node3D
var quantidade := 120
## Corpos que também contam como obstáculo à frente (os corredores).
var outros: Array[Node3D] = []
var veiculos: Array[VeiculoSimples] = []
var reciclados := 0
var batidas := 0
var retomadas := 0

## Por carro (mesmo índice de veiculos): {"piloto", "rota" (estado do
## NavegadorRede), "chao" (ponto na rota; batido, onde ele está), "frente",
## "v" (m/s), "plano" (m/s), "livre" (m/s), "parado" (s), "sossego" (s solto
## sem ninguém perto), "perigo" (alguém perto neste quadro)}.
var _estado: Array[Dictionary] = []
var _navegador: NavegadorRede
var _quadro := 0
var _farois := false
## Grade: Vector2i(célula) -> Array dos índices dos carros nela.
var _grade := {}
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


## Move no ritmo da tela (não da física, que roda a 120 Hz): o movimento
## fica liso a qualquer taxa de quadros e custa a metade a 60 fps.
func _process(delta: float) -> void:
	if rede == null or alvo == null:
		return
	_quadro += 1
	_tempo_farois -= delta
	if _tempo_farois <= 0.0:
		_tempo_farois = 2.0
		_farois = _farois_acesos()
	var a_reciclar := 0
	if _quadro % QUADROS_FRENTE == 0:
		_montar_grade()
	var alvo_pos := alvo.global_position
	var camera := get_viewport().get_camera_3d()
	var camera_pos := camera.global_position if camera != null else alvo_pos
	_acordar_perto()
	for i in veiculos.size():
		var c := veiculos[i]
		var e := _estado[i]
		var piloto: ControladorRota = e["piloto"]
		var chao: Vector3 = e["chao"]
		var vel := float(e["v"])
		if c.modo == VeiculoSimples.Modo.BATIDO or c.modo == VeiculoSimples.Modo.DESTROCO:
			if _depois_da_batida(i, delta, camera) and a_reciclar < RECICLAR_POR_QUADRO:
				if _reciclar(i):
					a_reciclar += 1
			continue
		# Longe, anda só nos quadros da sua vez, com o dobro do passo.
		var passo := delta
		if c.modo == VeiculoSimples.Modo.CONDUZIDO and _no_plano(chao, alvo_pos) > RAIO_MEIO_PASSO:
			if (i + _quadro) % 2 != 0:
				continue
			passo = delta * 2.0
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
			vel = minf(vel + ACEL * passo, alvo_ms)
		else:
			var freio := FREIO_FORTE if vel - alvo_ms > 4.0 else FREIO
			vel = maxf(vel - freio * passo, alvo_ms)
			freando = vel - alvo_ms > 0.3 or alvo_ms < 0.5
		e["v"] = vel
		e["parado"] = float(e["parado"]) + passo if vel < 0.5 else 0.0
		var anda := vel * passo
		chao = piloto.avancar_sem_fisica(chao, anda)
		e["chao"] = chao
		var mira := piloto.faixa[clampi(piloto.indice, 0, piloto.faixa.size() - 1)] - chao
		var frente: Vector3 = e["frente"]
		if mira.length_squared() > 0.25:
			frente = frente.lerp(mira.normalized(), minf(passo * 8.0, 1.0)).normalized()
			e["frente"] = frente
		if c.modo == VeiculoSimples.Modo.SOLTO:
			c.conduzir(chao, frente, vel)
			c.girar_rodas(anda)
			if _adormecer(i, passo):
				c.congelar(false)
				c.posicionar(chao, frente, 0.0)
		else:
			c.posicionar(chao, frente, anda if _no_plano(chao, camera_pos) < RAIO_RODAS else 0.0)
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
			"v": plano * 0.8, "plano": plano, "livre": INF, "parado": 0.0,
			"sossego": 0.0, "perigo": false}
	veiculos[i].congelar(false)
	veiculos[i].posicionar(chao, frente, 0.0)
	veiculos[i].reset_physics_interpolation()


## Dá massa aos carros em que alguém pode bater logo: o jogador, os
## corredores com física e os carros do tráfego que estão deslizando.
func _acordar_perto() -> void:
	for e in _estado:
		if not e.is_empty():
			e["perigo"] = false
	var agentes: Array[RigidBody3D] = []
	if alvo is RigidBody3D:
		agentes.append(alvo as RigidBody3D)
	for corpo in outros:
		if corpo is RigidBody3D and not (corpo as RigidBody3D).freeze:
			agentes.append(corpo as RigidBody3D)
	for v in veiculos:
		if v.modo == VeiculoSimples.Modo.BATIDO and v.linear_velocity.length() > DESLIZANDO_MS:
			agentes.append(v)
	for agente in agentes:
		var p := agente.global_position
		var meio := _meio_comprimento(agente)
		var celula := _celula(p)
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				for k: int in _grade.get(celula + Vector2i(dx, dz), []):
					if veiculos[k] == agente:
						continue
					_talvez_acordar(k, agente, p, meio)


func _talvez_acordar(k: int, agente: RigidBody3D, p: Vector3, meio_agente: float) -> void:
	var c := veiculos[k]
	var e := _estado[k]
	var minha := c.global_position
	var rel := minha - p
	if absf(rel.y) > 4.0:
		return
	var minha_vel := c.linear_velocity if c.modo != VeiculoSimples.Modo.CONDUZIDO \
			else Vector3(e["frente"]) * float(e["v"])
	var rel_plano := Vector3(rel.x, 0.0, rel.z)
	var dist := rel_plano.length()
	var fechando := 0.0
	if dist > 0.01:
		fechando = maxf((agente.linear_velocity - minha_vel).dot(rel_plano / dist), 0.0)
	var raio := meio_agente + c.comprimento * 0.5 + MARGEM_ACORDAR + fechando * ACORDAR_S
	if dist > raio:
		return
	e["perigo"] = true
	if c.modo == VeiculoSimples.Modo.CONDUZIDO:
		c.soltar(minha_vel)
		e["sossego"] = 0.0
	elif c.modo == VeiculoSimples.Modo.DESTROCO:
		c.soltar(Vector3.ZERO, true)


## Solto sem ninguém perto há TEMPO_ADORMECER s e no ponto da rota: congela.
func _adormecer(i: int, passo: float) -> bool:
	var e := _estado[i]
	if bool(e["perigo"]):
		e["sossego"] = 0.0
		return false
	e["sossego"] = float(e["sossego"]) + passo
	var longe := _no_plano(veiculos[i].global_position, e["chao"])
	return float(e["sossego"]) > TEMPO_ADORMECER and longe < PERTO_DA_ROTA


## Batido ou destroço: os outros veem onde ele está; assentado, volta para a
## faixa ou vira destroço. Devolve se deve voltar a nascer.
func _depois_da_batida(i: int, delta: float, camera: Camera3D) -> bool:
	var c := veiculos[i]
	var e := _estado[i]
	var piloto: ControladorRota = e["piloto"]
	var pos := c.global_position
	var frente_corpo := -c.global_basis.z
	e["chao"] = pos
	e["frente"] = Vector3(frente_corpo.x, 0.0, frente_corpo.z).normalized()
	e["v"] = 0.0
	if c.modo == VeiculoSimples.Modo.BATIDO:
		if not bool(e.get("contado", false)):
			e["contado"] = true
			batidas += 1
		c.luzes(_farois, true)
		_acompanhar_rota(i, pos)
		if c.assentado():
			_navegador.garantir(piloto, pos, e["rota"], ROTA_A_FRENTE_M)
			_acompanhar_rota(i, pos)
			var na_rota := piloto.avancar_sem_fisica(pos, 0.0)
			var mira := piloto.faixa[clampi(piloto.indice, 0, piloto.faixa.size() - 1)] - na_rota
			var rumo := Vector3(mira.x, 0.0, mira.z).normalized()
			if _no_plano(pos, na_rota) < RETOMAR_M and absf(pos.y - na_rota.y) < 1.5 \
					and rumo.dot(e["frente"]) > RUMO_RETOMAR and c.global_basis.y.y > 0.9 \
					and int(e.get("tentativas", 0)) < TENTATIVAS:
				# Volta para a faixa: solto, o motorista o leva até ela.
				c.soltar(Vector3.ZERO)
				e["chao"] = na_rota
				e["frente"] = rumo
				e["sossego"] = 0.0
				e["parado"] = 0.0
				e["contado"] = false
				e["tentativas"] = int(e.get("tentativas", 0)) + 1
				retomadas += 1
			else:
				c.congelar(true)
				e["parado"] = 0.0
		return false
	# Destroço: volta a nascer depois de um tempo, sem ninguém ver.
	e["parado"] = float(e["parado"]) + delta
	var longe := _no_plano(pos, alvo.global_position) > RAIO_SUMIR
	var visto := camera != null and pos.distance_to(camera.global_position) < RAIO_SEM_VER \
			and camera.is_position_in_frustum(pos + Vector3.UP)
	return longe or (float(e["parado"]) > TEMPO_DESTROCO and not visto)


## Enquanto o carro batido desliza, o ponto mirado da rota vai junto (para
## ele saber onde fica a faixa quando parar).
func _acompanhar_rota(i: int, pos: Vector3) -> void:
	var piloto: ControladorRota = _estado[i]["piloto"]
	while piloto.indice < piloto.faixa.size() - 1:
		var a := piloto.faixa[piloto.indice - 1]
		var b := piloto.faixa[piloto.indice]
		if (pos - b).dot(b - a) <= 0.0:
			break
		piloto.indice += 1


static func _meio_comprimento(corpo: Node3D) -> float:
	if corpo is VeiculoSimples:
		return (corpo as VeiculoSimples).comprimento * 0.5
	if corpo is Carro and (corpo as Carro).modelo != null and (corpo as Carro).modelo.comprimento_inercia > 0.0:
		return (corpo as Carro).modelo.comprimento_inercia * 0.5
	return 2.2


## A velocidade (m/s) que dá para ter com quem está à frente na faixa: a dele
## mais o que dá para frear até a folga.
func _livre_a_frente(i: int) -> float:
	var e := _estado[i]
	var p: Vector3 = e["chao"]
	var f: Vector3 = e["frente"]
	var frente := Vector3(f.x, 0.0, f.z).normalized()
	var melhor := INF
	var meu_meio := veiculos[i].comprimento * 0.5
	var celula := _celula(p)
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			for k: int in _grade.get(celula + Vector2i(dx, dz), []):
				if k == i:
					continue
				melhor = minf(melhor, _limite_de(i, k, p, frente, meu_meio))
	for corpo in outros:
		melhor = minf(melhor, _limite_corpo(p, frente, corpo, meu_meio + 2.2))
	if alvo is RigidBody3D:
		melhor = minf(melhor, _limite_corpo(p, frente, alvo, meu_meio + 2.2))
	return melhor


func _limite_de(i: int, k: int, p: Vector3, frente: Vector3, meu_meio: float) -> float:
	var outro: Vector3 = _estado[k]["chao"]
	return _limite_atras(p, frente, outro, meu_meio + veiculos[k].comprimento * 0.5, float(_estado[k]["v"]), _estado[k]["frente"])


func _montar_grade() -> void:
	_grade.clear()
	for k in _estado.size():
		if _estado[k].is_empty():
			continue
		var c := _celula(_estado[k]["chao"])
		if not _grade.has(c):
			_grade[c] = []
		(_grade[c] as Array).append(k)


static func _celula(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / CELULA_M), floori(p.z / CELULA_M))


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
