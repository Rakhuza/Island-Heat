class_name NavegadorRede
extends RefCounted
## Monta e estende as rotas de quem anda pela RedeVias: põe a rota num
## ControladorRota a partir de um lugar e, ao fim dela, escolhe para onde
## seguir no cruzamento (de preferência a mesma via e a saída mais reta) e
## acrescenta a curva do cruzamento e a faixa seguinte, com o limite de cada
## tipo de via. Usado pelo tráfego comum e pelos corredores.
##
## Contrato: rede, rng, ritmo (multiplica as velocidades); comecar(piloto,
## lugar, a_frente) devolve o estado da rota ({"ultimo", "beco", "altura"});
## seguir(piloto, estado) acrescenta um trecho; garantir(piloto, posicao,
## estado, a_frente) estende até ter `a_frente` metros pela frente.

## Velocidade de cruzeiro (km/h) de cada tipo de via.
const VELOCIDADE := {
	"rodovia": 100.0, "tabuleiro": 100.0, "ligacao": 60.0, "avenida": 65.0, "rua": 45.0,
	"estrada_antiga": 70.0, "paralelepipedo": 35.0, "terra": 40.0,
}
## Velocidade (km/h) dentro de um cruzamento.
const VELOCIDADE_CRUZAMENTO := 30.0

var rede: RedeVias
var rng: RandomNumberGenerator
var ritmo := 1.0


func _init(nova_rede: RedeVias, novo_rng: RandomNumberGenerator, novo_ritmo := 1.0) -> void:
	rede = nova_rede
	rng = novo_rng
	ritmo = novo_ritmo


## Põe a rota a partir de um lugar de RedeVias.ponto_aleatorio().
func comecar(piloto: ControladorRota, lugar: Dictionary, a_frente: float) -> Dictionary:
	var passo: Vector2i = lugar["passo"]
	var f := rede.faixa(passo)
	piloto.iniciar_rota(f, _limites(f.size(), velocidade(passo)), int(lugar["indice"]))
	var estado := {"ultimo": passo, "beco": false, "altura": mais_baixo(f)}
	var t: Transform3D = lugar["transform"]
	garantir(piloto, t.origin, estado, a_frente)
	return estado


## Estende a rota até ela ter `a_frente` metros à frente de `posicao`.
func garantir(piloto: ControladorRota, posicao: Vector3, estado: Dictionary, a_frente: float) -> void:
	while not bool(estado["beco"]) and piloto.restante_de(posicao, a_frente) < a_frente:
		seguir(piloto, estado)


## Escolhe o próximo passo no cruzamento do fim da rota e o acrescenta, com a
## curva que atravessa o cruzamento. Sem saída, marca "beco".
func seguir(piloto: ControladorRota, estado: Dictionary) -> void:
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
	var cruzamento := minf(VELOCIDADE_CRUZAMENTO * ritmo, velocidade(proximo))
	piloto.estender(curva, _limites(curva.size(), cruzamento))
	piloto.estender(f, _limites(f.size(), velocidade(proximo)))
	estado["ultimo"] = proximo
	estado["altura"] = minf(float(estado["altura"]), mais_baixo(f))


func velocidade(passo: Vector2i) -> float:
	return float(VELOCIDADE.get(rede.tipo(passo.x), 45.0)) * ritmo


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
	var sorteio := rng.randf() * soma
	for k in opcoes.size():
		sorteio -= pesos[k]
		if sorteio <= 0.0:
			return opcoes[k]
	return opcoes[opcoes.size() - 1]


static func mais_baixo(f: PackedVector3Array) -> float:
	var y := INF
	for p in f:
		y = minf(y, p.y)
	return y


static func _limites(n: int, kmh: float) -> PackedFloat32Array:
	var lista := PackedFloat32Array()
	lista.resize(n)
	lista.fill(kmh)
	return lista
