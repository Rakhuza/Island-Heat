class_name CorredoresIlha
extends Node
## Os corredores da ilha: poucos carros esportivos dos outros (Carro de
## verdade, com a simulação completa e um ControladorRota) rodando pelas vias
## em volta do jogador, mais rápido que o tráfego comum (RITMO). Em cada
## cruzamento escolhem para onde seguir (NavegadorRede), na mão certa.
##
## Nascem entre RAIO_NASCER_MIN e RAIO_NASCER_MAX do alvo (o carro do
## jogador), fora da vista da câmera. Só os de perto (RAIO_FISICA) rodam com
## a física; os outros andam pela rota sem ela, congelados. Quem se afasta
## mais que RAIO_SUMIR, chega a um beco sem saída, cai, capota, fica parado
## tempo demais ou não sai de um aperto nem dando ré volta a nascer perto do
## alvo, num lugar livre, com o mesmo modelo (trocar de modelo no meio do jogo
## travava a tela).
##
## Contrato: recebe rede (RedeVias), mundo (VeiculosMundo), alvo (Node3D) e
## quantidade; iniciar() põe os carros; com_fisica diz quantos rodam com a
## física completa; oferece veiculos, reciclados e motivos.

## Quanto mais rápido que o tráfego comum eles andam (velocidades das vias e
## aceleração lateral nas curvas).
const RITMO := 1.35
## Potência mínima (cv) de um modelo para ser corredor.
const POTENCIA_MIN := 120.0
## A rota de cada carro sempre tem pelo menos isto (m) à frente.
const ROTA_A_FRENTE_M := 220.0
const RAIO_NASCER_MIN := 90.0
## Na largada, os primeiros podem nascer mais perto, para o jogador ver o tráfego logo.
const RAIO_NASCER_INICIO := 40.0
const RAIO_NASCER_MAX := 380.0
const RAIO_SUMIR := 520.0
## Quem volta a nascer não aparece à vista da câmera a menos disto (m): o
## carro não "brota" na frente do jogador.
const RAIO_SEM_VER := 300.0
## Raio (m) que precisa estar livre de carros onde alguém nasce.
const RAIO_LIVRE := 15.0
## Parado (abaixo de 2 km/h) por este tempo (s), o carro volta a nascer.
const TEMPO_PRESO := 20.0
## Altura (m) acima da faixa onde o carro aparece.
const ALTURA_ENTRADA := 1.0
## Depois de tantas rés sem conseguir passar, o carro volta a nascer.
const MANOBRAS_MAX := 3
## Só os carros a menos disto (m) do alvo rodam com a física completa
## (rodas, suspensão, pneus, quem está à frente). Os outros andam pela rota
## sem física, congelados como corpo cinemático, na velocidade que o
## motorista planejaria: a física de 40 carros a 120 Hz pesava demais. Para
## voltar à física, precisam chegar a RAIO_FISICA; para sair dela, passar de
## RAIO_FISICA + FOLGA_FISICA (sem ficar trocando na divisa).
const RAIO_FISICA := 110.0
const FOLGA_FISICA := 20.0
## Altura (m) do carro sem física acima da rota (a da suspensão em repouso).
const ALTURA_SEM_FISICA := 0.45
## Aceleração e freada (m/s²) de quem anda sem física.
const ACEL_SEM_FISICA := 2.5
const FREIO_SEM_FISICA := 4.0
## O que não precisa ser feito todo quadro (planejar a velocidade sem física,
## estender a rota) é feito a cada QUADROS_ESPACADOS quadros, um grupo de
## carros por quadro.
const QUADROS_ESPACADOS := 8
## Quantos carros, no máximo, voltam a nascer por quadro (o resto espera).
const RECICLAR_POR_QUADRO := 2

var rede: RedeVias
var mundo: VeiculosMundo
var alvo: Node3D
var quantidade := 4
var veiculos: Array[Carro] = []
var reciclados := 0
## Quantos carros estão com a física completa agora.
var com_fisica := 0
## Quantos voltaram a nascer por motivo: "fim" (beco sem saída), "longe",
## "caiu" e "preso".
var motivos := {"fim": 0, "longe": 0, "caiu": 0, "preso": 0}

## Por carro: {"ultimo": Vector2i (último passo na rota), "beco": bool,
## "parado": s, "altura": o ponto mais baixo da rota (abaixo dele, caiu)}.
var _estado: Dictionary = {}
var _quadro := 0
var _navegador: NavegadorRede


func iniciar() -> void:
	_navegador = NavegadorRede.new(rede, mundo.rng, RITMO)
	for k in quantidade:
		var lugar := _lugar_livre(null, RAIO_NASCER_INICIO)
		if lugar.is_empty():
			continue
		var t: Transform3D = lugar["transform"]
		t.origin += Vector3.UP * ALTURA_ENTRADA
		var v := mundo.estacionar(_sortear(), t)
		var piloto := ControladorRota.new()
		piloto.acel_lateral *= RITMO
		v.definir_controlador(piloto)
		veiculos.append(v)
		_comecar(v, lugar)


func _physics_process(delta: float) -> void:
	if rede == null or alvo == null:
		return
	var a_reciclar := 0
	com_fisica = 0
	_quadro += 1
	for n in veiculos.size():
		var v := veiculos[n]
		var na_vez := (n + _quadro) % QUADROS_ESPACADOS == 0
		var piloto := v.controlador as ControladorRota
		var estado: Dictionary = _estado[v]
		var distancia := Vector2(v.global_position.x - alvo.global_position.x,
				v.global_position.z - alvo.global_position.z).length()
		if v.freeze and distancia < RAIO_FISICA:
			_com_fisica(v, estado)
		elif not v.freeze and distancia > RAIO_FISICA + FOLGA_FISICA:
			_sem_fisica(v, estado)
		if v.freeze:
			_mover_sem_fisica(v, piloto, estado, delta, na_vez)
		else:
			com_fisica += 1
		var kmh := float(estado["v"]) * 3.6 if v.freeze else v.velocidade_kmh()
		estado["parado"] = float(estado["parado"]) + delta if absf(kmh) < 2.0 else 0.0
		if na_vez:
			_navegador.garantir(piloto, v.global_position, estado, ROTA_A_FRENTE_M)
		var longe := distancia > RAIO_SUMIR
		var caiu := v.global_position.y < float(estado["altura"]) - 15.0 or v.global_basis.y.dot(Vector3.UP) < 0.3 \
				or v.global_position.y < -5.0
		var preso := float(estado["parado"]) > TEMPO_PRESO or piloto.manobras >= MANOBRAS_MAX
		if (piloto.chegou or longe or caiu or preso) and a_reciclar < RECICLAR_POR_QUADRO:
			if _reciclar(v):
				a_reciclar += 1
				var motivo := "caiu" if caiu else "preso" if preso else "longe" if longe else "fim"
				motivos[motivo] = int(motivos[motivo]) + 1


## Põe o carro na rota a partir de um lugar de ponto_aleatorio().
func _comecar(v: Carro, lugar: Dictionary) -> void:
	var piloto := v.controlador as ControladorRota
	var estado := _navegador.comecar(piloto, lugar, ROTA_A_FRENTE_M)
	piloto.espera = 0.3
	estado["parado"] = 0.0
	estado["v"] = 0.0
	estado["acima"] = ALTURA_SEM_FISICA
	_estado[v] = estado
	# Longe do alvo, já nasce sem física, na rota (sem cair do alto).
	var distancia := Vector2(v.global_position.x - alvo.global_position.x,
			v.global_position.z - alvo.global_position.z).length()
	if distancia > RAIO_FISICA:
		v.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		v.freeze = true
		_mover_sem_fisica(v, piloto, estado, 0.0, true)
	elif v.freeze:
		v.freeze = false


## Passa a andar sem física: guarda a velocidade e a altura acima da rota.
func _sem_fisica(v: Carro, estado: Dictionary) -> void:
	var piloto := v.controlador as ControladorRota
	estado["v"] = maxf(v.velocidade_kmh(), 0.0) / 3.6
	var na_rota := piloto.avancar_sem_fisica(v.global_position, 0.0)
	estado["acima"] = clampf(v.global_position.y - na_rota.y, 0.2, 1.0)
	v.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	v.freeze = true


## Volta à física, com a velocidade que tinha.
func _com_fisica(v: Carro, estado: Dictionary) -> void:
	v.freeze = false
	v.linear_velocity = -v.global_basis.z * float(estado["v"])
	v.angular_velocity = Vector3.ZERO


## Anda pela rota na velocidade que o motorista planejaria, olhando ao longo dela.
func _mover_sem_fisica(v: Carro, piloto: ControladorRota, estado: Dictionary, delta: float, planejar: bool) -> void:
	var vel := float(estado["v"])
	if planejar or not estado.has("alvo_ms"):
		estado["alvo_ms"] = piloto.planejar(v.global_position, vel * 3.6) / 3.6
	var alvo_ms := float(estado["alvo_ms"])
	if vel < alvo_ms:
		vel = minf(vel + ACEL_SEM_FISICA * delta, alvo_ms)
	else:
		vel = maxf(vel - FREIO_SEM_FISICA * delta, alvo_ms)
	estado["v"] = vel
	var antes := piloto.avancar_sem_fisica(v.global_position, 0.0)
	var depois := piloto.avancar_sem_fisica(antes, vel * delta)
	# A frente olha para o ponto mirado (a direção do trecho, com a rampa).
	var mira := piloto.faixa[clampi(piloto.indice, 0, piloto.faixa.size() - 1)] - depois
	var base := v.global_basis
	if mira.length() > 0.5:
		base = Basis.looking_at(mira.normalized(), Vector3.UP)
	v.global_transform = Transform3D(base, depois + Vector3.UP * float(estado["acima"]))


## Volta a nascer perto do alvo (o mesmo carro), se achar um lugar livre.
func _reciclar(v: Carro) -> bool:
	var lugar := _lugar_livre(v)
	if lugar.is_empty():
		return false
	var t: Transform3D = lugar["transform"]
	t.origin += Vector3.UP * ALTURA_ENTRADA
	var longe := Vector2(t.origin.x - alvo.global_position.x, t.origin.z - alvo.global_position.z).length() > RAIO_FISICA
	if longe:
		# Sem física, o teleporte (que espera o próximo passo da física) não
		# roda: põe direto, e _comecar() o assenta na rota.
		v.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		v.freeze = true
		v.global_transform = t
	else:
		v.freeze = false
		v.global_transform = t
		v.teleportar(t)
	_comecar(v, lugar)
	reciclados += 1
	return true


func _lugar_livre(v: Carro, raio_min := RAIO_NASCER_MIN) -> Dictionary:
	# Na largada (v nulo) pode nascer à vista: a cena acabou de abrir.
	var camera := get_viewport().get_camera_3d() if v != null else null
	for tentativa in 12:
		var lugar := rede.ponto_aleatorio(mundo.rng, alvo.global_position, raio_min, RAIO_NASCER_MAX)
		if lugar.is_empty():
			return {}
		var t: Transform3D = lugar["transform"]
		if camera != null and t.origin.distance_to(camera.global_position) < RAIO_SEM_VER \
				and camera.is_position_in_frustum(t.origin + Vector3.UP):
			continue
		if _livre(v, t.origin):
			return lugar
	return {}


func _livre(v: Carro, ponto: Vector3) -> bool:
	var esfera := SphereShape3D.new()
	esfera.radius = RAIO_LIVRE
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = esfera
	q.transform = Transform3D(Basis.IDENTITY, ponto)
	if v != null:
		var excluir: Array[RID] = [v.get_rid()]
		q.exclude = excluir
	q.collision_mask = 2 # só os carros
	return get_viewport().get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


## Um esportivo do catálogo (pela frequência), sem caminhões.
func _sortear() -> ModeloCarro:
	var lista: Array = []
	for m in mundo.modelos:
		if not m.eh_caminhao() and m.potencia >= POTENCIA_MIN:
			lista.append(m)
	if lista.is_empty():
		return mundo.sortear("carro")
	return Frequencia.sortear(lista, mundo.rng) as ModeloCarro
