class_name TrafegoIlha
extends Node
## O tráfego da ilha: carros dos outros (sorteados do catálogo pela
## frequência, com pintura sorteada) rodando pelas vias em volta do jogador,
## cada um com um ControladorRota. Em cada cruzamento o motorista escolhe
## para onde seguir (de preferência a mesma via, ou a mais reta), na mão
## certa, com a velocidade do tipo de via.
##
## Os carros nascem entre RAIO_NASCER_MIN e RAIO_NASCER_MAX do alvo (o carro
## do jogador), fora da vista da câmera, e ficam concentrados em volta dele. Quem se afasta mais que RAIO_SUMIR, chega a um beco sem
## saída, cai, capota, fica parado tempo demais ou não sai de um aperto nem
## dando ré volta a nascer perto do alvo, como um carro novo, num lugar livre.
##
## Contrato: recebe rede (RedeVias), mundo (VeiculosMundo), alvo (Node3D),
## quantidade e filtro ("carro", "" etc.); iniciar() põe os carros;
## oferece veiculos, reciclados (quantos já voltaram a nascer) e motivos.

## Velocidade de cruzeiro (km/h) de cada tipo de via.
const VELOCIDADE := {
	"rodovia": 100.0, "tabuleiro": 100.0, "ligacao": 60.0, "avenida": 65.0, "rua": 45.0,
	"estrada_antiga": 70.0, "paralelepipedo": 35.0, "terra": 40.0,
}
## Velocidade (km/h) dentro de um cruzamento.
const VELOCIDADE_CRUZAMENTO := 30.0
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
## Quantos carros, no máximo, voltam a nascer por quadro (o resto espera).
const RECICLAR_POR_QUADRO := 2

var rede: RedeVias
var mundo: VeiculosMundo
var alvo: Node3D
var quantidade := 24
var filtro := "carro"
var veiculos: Array[Carro] = []
var reciclados := 0
## Quantos voltaram a nascer por motivo: "fim" (beco sem saída), "longe",
## "caiu" e "preso".
var motivos := {"fim": 0, "longe": 0, "caiu": 0, "preso": 0}

## Por carro: {"ultimo": Vector2i (último passo na rota), "beco": bool,
## "parado": s, "altura": o ponto mais baixo da rota (abaixo dele, caiu)}.
var _estado: Dictionary = {}


func iniciar() -> void:
	for k in quantidade:
		var lugar := _lugar_livre(null, RAIO_NASCER_INICIO)
		if lugar.is_empty():
			continue
		var t: Transform3D = lugar["transform"]
		t.origin += Vector3.UP * ALTURA_ENTRADA
		var v := mundo.estacionar(mundo.sortear(filtro), t)
		var piloto := ControladorRota.new()
		v.definir_controlador(piloto)
		veiculos.append(v)
		_comecar(v, lugar)


func _physics_process(delta: float) -> void:
	if rede == null or alvo == null:
		return
	var a_reciclar := 0
	for v in veiculos:
		var piloto := v.controlador as ControladorRota
		var estado: Dictionary = _estado[v]
		estado["parado"] = float(estado["parado"]) + delta if absf(v.velocidade_kmh()) < 2.0 else 0.0
		if not bool(estado["beco"]) and piloto.restante(v) < ROTA_A_FRENTE_M:
			_seguir(v, piloto, estado)
		var longe := Vector2(v.global_position.x - alvo.global_position.x,
				v.global_position.z - alvo.global_position.z).length() > RAIO_SUMIR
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
	var passo: Vector2i = lugar["passo"]
	var f := rede.faixa(passo)
	var piloto := v.controlador as ControladorRota
	piloto.iniciar_rota(f, _limites(f.size(), _velocidade(passo)), int(lugar["indice"]))
	piloto.espera = 0.3
	_estado[v] = {"ultimo": passo, "beco": false, "parado": 0.0, "altura": _mais_baixo(f)}
	var estado: Dictionary = _estado[v]
	while not bool(estado["beco"]) and piloto.restante(v) < ROTA_A_FRENTE_M:
		_seguir(v, piloto, estado)


## Escolhe o próximo passo no cruzamento do fim da rota e o acrescenta, com a
## curva que atravessa o cruzamento.
func _seguir(v: Carro, piloto: ControladorRota, estado: Dictionary) -> void:
	var ultimo: Vector2i = estado["ultimo"]
	var opcoes := rede.saidas(ultimo)
	if opcoes.is_empty():
		estado["beco"] = true
		return
	var proximo := _escolher(ultimo, opcoes)
	var curva := rede.ligacao(ultimo, proximo)
	var f := rede.faixa(proximo)
	if f.size() < 2:
		estado["beco"] = true
		return
	var cruzamento := minf(VELOCIDADE_CRUZAMENTO, _velocidade(proximo))
	piloto.estender(curva, _limites(curva.size(), cruzamento))
	piloto.estender(f, _limites(f.size(), _velocidade(proximo)))
	estado["ultimo"] = proximo
	estado["altura"] = minf(float(estado["altura"]), _mais_baixo(f))


## Prefere a mesma via e a saída mais reta; evita voltar quase pelo mesmo caminho.
func _escolher(de: Vector2i, opcoes: Array[Vector2i]) -> Vector2i:
	var pesos := PackedFloat32Array()
	var soma := 0.0
	var tipo_de := rede.tipo(de.x)
	for o in opcoes:
		var angulo := rede.virada(de, o)
		var peso := 1.0 + 1.5 * maxf(cos(angulo), 0.0)
		if rede.tipo(o.x) == tipo_de:
			peso += 1.5
		if angulo > deg_to_rad(150.0):
			peso *= 0.05
		pesos.append(peso)
		soma += peso
	var sorteio := mundo.rng.randf() * soma
	for k in opcoes.size():
		sorteio -= pesos[k]
		if sorteio <= 0.0:
			return opcoes[k]
	return opcoes[opcoes.size() - 1]


## Volta a nascer perto do alvo, como um carro novo, se achar um lugar livre.
func _reciclar(v: Carro) -> bool:
	var lugar := _lugar_livre(v)
	if lugar.is_empty():
		return false
	var t: Transform3D = lugar["transform"]
	t.origin += Vector3.UP * ALTURA_ENTRADA
	v.trocar_modelo(mundo.sortear(filtro), mundo.pintura())
	v.montar(Montagem.new())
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


func _velocidade(passo: Vector2i) -> float:
	return float(VELOCIDADE.get(rede.tipo(passo.x), 45.0))


static func _mais_baixo(f: PackedVector3Array) -> float:
	var y := INF
	for p in f:
		y = minf(y, p.y)
	return y


static func _limites(n: int, kmh: float) -> PackedFloat32Array:
	var lista := PackedFloat32Array()
	lista.resize(n)
	lista.fill(kmh)
	return lista
