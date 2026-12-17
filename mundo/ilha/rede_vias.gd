class_name RedeVias
extends RefCounted
## A rede de navegação das vias da ilha, para quem dirige sem o jogador (o
## tráfego): os cruzamentos viram nós e cada via (e cada tabuleiro de
## viaduto) vira uma aresta entre dois nós. Montada a partir do ViasIlha e do
## ViadutosIlha já carregados.
##
## Mão de direção: a rodovia tem uma linha por sentido. Uma aresta de rodovia
## (ou tabuleiro) com outra paralela ao lado só se anda no sentido que deixa
## a outra à esquerda (mão inglesa não; aqui é mão direita). As outras vias
## são de mão dupla, e cada sentido anda à direita do eixo.
##
## Faixa: os pontos por onde um carro anda numa aresta, num sentido, já
## deslocados para a direita do eixo e cortados no raio dos cruzamentos.
## Entre uma faixa e a seguinte, uma curva (Bézier) atravessa o cruzamento.
##
## Contrato: montar(vias, viadutos); oferece quantidade_arestas,
## tipo(aresta), comprimento(aresta), sentidos(aresta), faixa(aresta,
## sentido), ligacao(de, para), saidas(aresta, sentido),
## arestas_perto(centro, raio) e ponto_aleatorio(rng, centro, raio_min,
## raio_max). Um "passo" é
## Vector2i(aresta, sentido), sentido 1 (do início ao fim da via) ou -1.

## Pontas a menos que isto (m, no plano) e a menos de DESNIVEL_NO_M de
## altura são o mesmo cruzamento.
const DISTANCIA_NO_M := 7.0
const DESNIVEL_NO_M := 2.0
## Deslocamento (m) da faixa para a direita do eixo, por tipo de via. Na
## rodovia de mão única é a faixa da direita das duas.
const DESLOCAMENTO := {
	"rodovia": 2.7, "ligacao": 2.5, "avenida": 2.2, "rua": 2.2,
	"estrada_antiga": 2.0, "paralelepipedo": 1.7, "terra": 1.7, "tabuleiro": 2.7,
}
## Na rodovia de mão dupla (sem a outra linha ao lado), a faixa fica aqui.
const DESLOCAMENTO_MAO_DUPLA := 2.7
## Até onde (m) procurar a outra linha da rodovia (na serra as duas se
## afastam bastante), e quão paralela (cosseno) ela precisa ser.
const ALCANCE_PAR_M := 120.0
const COS_PARALELO := 0.8
## O corte de cada ponta não passa desta fração do comprimento.
const CORTE_MAX := 0.35
## Corte mínimo (m) numa ponta que dá num cruzamento sem raio (tabuleiros).
const CORTE_MIN_M := 3.0
## Espaçamento (m) dos pontos da curva de ligação.
const PASSO_LIGACAO_M := 2.5
## Lado (m) das células da grade que diz quais arestas passam em cada lugar.
const CELULA_M := 100.0
## Pequena subida (m) dos pontos sobre a pista.
const ACIMA_M := 0.0

## Cada aresta: {"tipo", "pontos" (PackedVector3Array, eixo), "laterais"
## (para a direita), "raios" ([início, fim]), "nos" ([início, fim]),
## "mao" (0 dupla, 1 só do início ao fim, -1 só do fim ao início),
## "comprimento"}.
var _arestas: Array[Dictionary] = []
## Cada nó: {"pos": Vector3, "pontas": Array[Vector2i(aresta, ponta 0/1)]}.
var _nos: Array[Dictionary] = []
## Faixas já calculadas: Vector2i(aresta, sentido) -> PackedVector3Array.
var _faixas := {}
var _comprimento_total := 0.0
## Grade: Vector2i(célula) -> Array das arestas que passam nela.
var _grade := {}
var _perto_chave := Vector3i(-999999, -999999, -1)
var _perto := PackedInt32Array()


var quantidade_arestas: int:
	get:
		return _arestas.size()

var quantidade_nos: int:
	get:
		return _nos.size()


func montar(vias: ViasIlha, viadutos: ViadutosIlha) -> void:
	for i in vias.quantidade:
		var v := vias.via(i)
		var raios: Array = v["cruzamento"]
		_arestas.append({"tipo": str(v["tipo"]), "pontos": v["pontos"], "laterais": v["laterais"],
				"raios": [float(raios[0]), float(raios[1])], "mao": 0, "comprimento": float(v["comprimento"])})
	if viadutos != null:
		for i in viadutos.quantidade:
			var p := viadutos.pontas(i)
			var rumo := Vector3(p[1].x - p[0].x, 0.0, p[1].z - p[0].z).normalized()
			var lado := Vector3(-rumo.z, 0.0, rumo.x)
			_arestas.append({"tipo": "tabuleiro", "pontos": p, "laterais": PackedVector3Array([lado, lado]),
					"raios": [0.0, 0.0], "mao": 0, "comprimento": Vector2(p[1].x - p[0].x, p[1].z - p[0].z).length()})
	for a in _arestas:
		_comprimento_total += float(a["comprimento"])
	_ligar_nos()
	_definir_maos()
	_montar_grade()


func tipo(aresta: int) -> String:
	return _arestas[aresta]["tipo"]


func comprimento(aresta: int) -> float:
	return _arestas[aresta]["comprimento"]


## Os sentidos em que se pode andar na aresta (1, -1 ou os dois).
func sentidos(aresta: int) -> Array[int]:
	var mao := int(_arestas[aresta]["mao"])
	if mao == 0:
		return [1, -1]
	return [mao]


## Nó em que se chega andando na aresta no sentido dado.
func no_final(passo: Vector2i) -> int:
	return (_arestas[passo.x]["nos"] as Array)[1 if passo.y > 0 else 0]


## Pontos da faixa do passo (aresta, sentido), na ordem em que se anda.
func faixa(passo: Vector2i) -> PackedVector3Array:
	if _faixas.has(passo):
		return _faixas[passo]
	var a := _arestas[passo.x]
	var pontos: PackedVector3Array = a["pontos"]
	var laterais: PackedVector3Array = a["laterais"]
	var desloc := float(DESLOCAMENTO.get(a["tipo"], 2.0))
	if a["tipo"] == "rodovia" and int(a["mao"]) == 0:
		desloc = DESLOCAMENTO_MAO_DUPLA
	var lista := PackedVector3Array()
	var n := pontos.size()
	for k in n:
		var i := k if passo.y > 0 else n - 1 - k
		# A direita de quem anda ao contrário é a esquerda da via.
		lista.append(pontos[i] + laterais[i] * desloc * float(passo.y) + Vector3.UP * ACIMA_M)
	var raios: Array = a["raios"]
	var nos: Array = a["nos"]
	var corte_ini := _corte(float(raios[0 if passo.y > 0 else 1]), int(nos[0 if passo.y > 0 else 1]))
	var corte_fim := _corte(float(raios[1 if passo.y > 0 else 0]), int(nos[1 if passo.y > 0 else 0]))
	var total := _comprimento(lista)
	corte_ini = minf(corte_ini, total * CORTE_MAX)
	corte_fim = minf(corte_fim, total * CORTE_MAX)
	var resultado := _recortar(lista, corte_ini, total - corte_fim)
	_faixas[passo] = resultado
	return resultado


## Pontos que atravessam o cruzamento do fim da faixa `de` ao começo da
## faixa `para` (sem as pontas, que já estão nas faixas).
func ligacao(de: Vector2i, para: Vector2i) -> PackedVector3Array:
	var f1 := faixa(de)
	var f2 := faixa(para)
	var resultado := PackedVector3Array()
	if f1.size() < 2 or f2.size() < 2:
		return resultado
	var p0 := f1[f1.size() - 1]
	var p3 := f2[0]
	var d0 := _rumo(f1[f1.size() - 2], p0)
	var d3 := _rumo(f2[0], f2[1])
	var dist := Vector2(p3.x - p0.x, p3.z - p0.z).length()
	if dist < PASSO_LIGACAO_M:
		return resultado
	var p1 := p0 + d0 * dist * 0.4
	var p2 := p3 - d3 * dist * 0.4
	var passos := maxi(int(ceil(dist * 1.2 / PASSO_LIGACAO_M)), 2)
	for k in range(1, passos):
		var t := float(k) / float(passos)
		var u := 1.0 - t
		resultado.append(p0 * u * u * u + p1 * 3.0 * u * u * t + p2 * 3.0 * u * t * t + p3 * t * t * t)
	return resultado


## Para onde se pode seguir ao fim do passo: os passos que saem do nó em que
## ele chega, sem voltar pela mesma aresta. Vazio num beco sem saída.
func saidas(passo: Vector2i) -> Array[Vector2i]:
	var lista: Array[Vector2i] = []
	var no := no_final(passo)
	if no < 0:
		return lista
	for ponta: Vector2i in _nos[no]["pontas"]:
		if ponta.x == passo.x:
			continue
		# Sai pela ponta 0 andando no sentido 1, pela ponta 1 no sentido -1.
		var sentido := 1 if ponta.y == 0 else -1
		if sentido in sentidos(ponta.x):
			lista.append(Vector2i(ponta.x, sentido))
	return lista


## Ângulo (rad, 0 = reto) da virada do passo `de` para o passo `para`.
func virada(de: Vector2i, para: Vector2i) -> float:
	var f1 := faixa(de)
	var f2 := faixa(para)
	if f1.size() < 2 or f2.size() < 2:
		return 0.0
	var d0 := _rumo(f1[f1.size() - 2], f1[f1.size() - 1])
	var d1 := _rumo(f2[0], f2[1])
	return acos(clampf(d0.dot(d1), -1.0, 1.0))


## Um lugar numa faixa, sorteado pelo comprimento, entre raio_min e raio_max
## (m, no plano) de centro: {"passo": Vector2i, "indice": ponto seguinte da
## faixa, "transform": no ponto, olhando ao longo dela}. Vazio se não achou.
func ponto_aleatorio(rng: RandomNumberGenerator, centro: Vector3, raio_min: float, raio_max: float,
		tentativas := 200) -> Dictionary:
	var perto := arestas_perto(centro, raio_max)
	if perto.is_empty():
		return {}
	for t in tentativas:
		# Sorteio pelo comprimento entre as arestas por perto.
		var aresta := perto[rng.randi_range(0, perto.size() - 1)]
		if rng.randf() * 400.0 > float(_arestas[aresta]["comprimento"]) and rng.randf() > 0.2:
			continue
		var ss := sentidos(aresta)
		var passo := Vector2i(aresta, ss[rng.randi_range(0, ss.size() - 1)])
		var f := faixa(passo)
		if f.size() < 2:
			continue
		var i := rng.randi_range(1, f.size() - 1)
		var p := f[i - 1].lerp(f[i], rng.randf())
		var d := Vector2(p.x - centro.x, p.z - centro.z).length()
		if d < raio_min or d > raio_max:
			continue
		var rumo := _rumo(f[i - 1], f[i])
		if rumo == Vector3.ZERO:
			continue
		return {"passo": passo, "indice": i, "transform": Transform3D(Basis.looking_at(rumo, Vector3.UP), p)}
	return {}


## As arestas que passam a até `raio` (m, aproximado pela grade) de centro.
func arestas_perto(centro: Vector3, raio: float) -> PackedInt32Array:
	# Quem nasce em volta do jogador pergunta muitas vezes do mesmo lugar:
	# guarda a última resposta enquanto ele não muda de célula.
	var chave := Vector3i(floori(centro.x / CELULA_M), floori(centro.z / CELULA_M), int(raio))
	if chave == _perto_chave:
		return _perto
	var vistas := {}
	var c0 := Vector2i(floori((centro.x - raio) / CELULA_M), floori((centro.z - raio) / CELULA_M))
	var c1 := Vector2i(floori((centro.x + raio) / CELULA_M), floori((centro.z + raio) / CELULA_M))
	for cx in range(c0.x, c1.x + 1):
		for cz in range(c0.y, c1.y + 1):
			for a: int in _grade.get(Vector2i(cx, cz), []):
				vistas[a] = true
	_perto_chave = chave
	_perto = PackedInt32Array(vistas.keys())
	return _perto


## Arestas de rodovia (com tabuleiros) cuja mão não combina com a da vizinha
## da mesma linha: um carro chegaria pela mão certa e teria que entrar na
## contramão. Para o teste.
func maos_desencontradas() -> int:
	var conta := 0
	for i in _arestas.size():
		var a := _arestas[i]
		if not a["tipo"] in ["rodovia", "tabuleiro"] or int(a["mao"]) == 0:
			continue
		var passo := Vector2i(i, int(a["mao"]))
		var segue := false
		var tem_rodovia := false
		for s in _todas_as_pontas(no_final(passo)):
			if s.x == i or not _arestas[s.x]["tipo"] in ["rodovia", "tabuleiro"]:
				continue
			tem_rodovia = true
			var sentido := 1 if s.y == 0 else -1
			if sentido in sentidos(s.x):
				segue = true
		if tem_rodovia and not segue:
			conta += 1
	return conta


func _montar_grade() -> void:
	for i in _arestas.size():
		var pontos: PackedVector3Array = _arestas[i]["pontos"]
		var celulas := {}
		for k in pontos.size():
			var a := pontos[k]
			var b := pontos[mini(k + 1, pontos.size() - 1)]
			# Amostra o segmento a cada meia célula, para não pular nenhuma.
			var passos := maxi(int(ceil(Vector2(b.x - a.x, b.z - a.z).length() / (CELULA_M * 0.5))), 1)
			for j in passos + 1:
				var p := a.lerp(b, float(j) / float(passos))
				celulas[Vector2i(floori(p.x / CELULA_M), floori(p.z / CELULA_M))] = true
		for c: Vector2i in celulas:
			if not _grade.has(c):
				_grade[c] = []
			(_grade[c] as Array).append(i)


func _todas_as_pontas(no: int) -> Array:
	return _nos[no]["pontas"] if no >= 0 else []


## Junta as pontas próximas num nó (grade de células para não comparar tudo
## com tudo).
func _ligar_nos() -> void:
	var grade := {}
	for i in _arestas.size():
		var pontos: PackedVector3Array = _arestas[i]["pontos"]
		var nos := [-1, -1]
		for ponta in 2:
			var p := pontos[0] if ponta == 0 else pontos[pontos.size() - 1]
			var celula := Vector2i(floori(p.x / DISTANCIA_NO_M), floori(p.z / DISTANCIA_NO_M))
			var achado := -1
			for dx in range(-1, 2):
				for dz in range(-1, 2):
					for n: int in grade.get(celula + Vector2i(dx, dz), []):
						var c: Vector3 = _nos[n]["pos"]
						if Vector2(c.x - p.x, c.z - p.z).length() < DISTANCIA_NO_M and absf(c.y - p.y) < DESNIVEL_NO_M:
							achado = n
			if achado < 0:
				achado = _nos.size()
				_nos.append({"pos": p, "pontas": []})
				if not grade.has(celula):
					grade[celula] = []
				grade[celula].append(achado)
			(_nos[achado]["pontas"] as Array).append(Vector2i(i, ponta))
			nos[ponta] = achado
		_arestas[i]["nos"] = nos


## Mão de cada aresta da rodovia: procura a outra linha, paralela, ao lado do
## meio dela; a aresta só vai no sentido que deixa a outra à esquerda.
func _definir_maos() -> void:
	var celula_m := ALCANCE_PAR_M
	var grade := {}
	var segmentos: Array[Array] = [] # [aresta, a, b]
	for i in _arestas.size():
		if not _arestas[i]["tipo"] in ["rodovia", "tabuleiro"]:
			continue
		var pontos: PackedVector3Array = _arestas[i]["pontos"]
		for k in pontos.size() - 1:
			var idx := segmentos.size()
			segmentos.append([i, pontos[k], pontos[k + 1]])
			var m: Vector3 = (pontos[k] + pontos[k + 1]) * 0.5
			var celula := Vector2i(floori(m.x / celula_m), floori(m.z / celula_m))
			if not grade.has(celula):
				grade[celula] = []
			grade[celula].append(idx)
	for i in _arestas.size():
		if not _arestas[i]["tipo"] in ["rodovia", "tabuleiro"]:
			continue
		var pontos: PackedVector3Array = _arestas[i]["pontos"]
		var votos := 0.0
		# Vota em alguns pontos ao longo da aresta (a outra linha pode se afastar num trecho).
		var amostras := mini(pontos.size() - 1, 5)
		for s in amostras:
			var k := int(float(s) * float(pontos.size() - 1) / float(amostras))
			var a := pontos[k]
			var b := pontos[k + 1]
			var m := (a + b) * 0.5
			var d := _rumo(a, b)
			if d == Vector3.ZERO:
				continue
			var direita := Vector3(-d.z, 0.0, d.x)
			var celula := Vector2i(floori(m.x / celula_m), floori(m.z / celula_m))
			var melhor := ALCANCE_PAR_M
			var lado := 0.0
			for dx in range(-1, 2):
				for dz in range(-1, 2):
					for idx: int in grade.get(celula + Vector2i(dx, dz), []):
						var seg: Array = segmentos[idx]
						if int(seg[0]) == i:
							continue
						var sa: Vector3 = seg[1]
						var sb: Vector3 = seg[2]
						var sd := _rumo(sa, sb)
						if absf(sd.dot(d)) < COS_PARALELO:
							continue
						var q := _mais_perto(m, sa, sb)
						var off := Vector3(q.x - m.x, 0.0, q.z - m.z)
						var dist := off.length()
						# A outra linha fica ao lado, não à frente: mede de lado.
						if dist < melhor and dist > 4.0 and absf(off.dot(d)) < dist * 0.6:
							melhor = dist
							lado = signf(off.dot(direita))
			votos += -lado # outra à esquerda (lado < 0): segue no sentido 1
		if votos > 0.0:
			_arestas[i]["mao"] = 1
		elif votos < 0.0:
			_arestas[i]["mao"] = -1


func _corte(raio: float, no: int) -> float:
	if no < 0 or (_nos[no]["pontas"] as Array).size() < 2:
		return 0.0
	return maxf(raio, CORTE_MIN_M)


static func _recortar(f: PackedVector3Array, de: float, ate: float) -> PackedVector3Array:
	var resultado := PackedVector3Array()
	if ate <= de:
		return resultado
	var andado := 0.0
	for i in range(1, f.size()):
		var a := f[i - 1]
		var b := f[i]
		var trecho := Vector2(b.x - a.x, b.z - a.z).length()
		var ini := andado
		var fim := andado + trecho
		if fim >= de and resultado.is_empty():
			resultado.append(a.lerp(b, clampf((de - ini) / maxf(trecho, 0.0001), 0.0, 1.0)))
		if fim > de and fim < ate:
			resultado.append(b)
		if fim >= ate:
			resultado.append(a.lerp(b, clampf((ate - ini) / maxf(trecho, 0.0001), 0.0, 1.0)))
			break
		andado = fim
	return resultado


static func _comprimento(f: PackedVector3Array) -> float:
	var total := 0.0
	for i in range(1, f.size()):
		total += Vector2(f[i].x - f[i - 1].x, f[i].z - f[i - 1].z).length()
	return total


static func _rumo(a: Vector3, b: Vector3) -> Vector3:
	var d := Vector3(b.x - a.x, 0.0, b.z - a.z)
	return d.normalized() if d.length() > 0.0001 else Vector3.ZERO


static func _mais_perto(p: Vector3, a: Vector3, b: Vector3) -> Vector3:
	var ab := Vector3(b.x - a.x, 0.0, b.z - a.z)
	var t := clampf(Vector3(p.x - a.x, 0.0, p.z - a.z).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
	return a.lerp(b, t)
