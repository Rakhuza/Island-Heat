class_name ViasIlha
extends Node3D
## As vias da ilha como malhas (graybox): pista com a largura do seu tipo,
## faixas pintadas, meio-fio e calçada nas ruas e avenidas e uma saia que desce até o
## terreno nas outras. Montadas a partir de assets/terreno/vias.json, gerado
## por ferramentas/mapa/gerar_relevo.py (o eixo de cada via, de cruzamento a
## cruzamento, com a altura da pista). O terreno fica um pouco abaixo da
## pista, para não furá-la.
##
## A ilha é dividida em blocos de TAMANHO_BLOCO_M: cada bloco tem uma malha
## (cores por vértice, um só material) e um StaticBody3D por piso, com o
## metadado "piso" que o carro lê. As faixas param no raio de cada
## cruzamento, onde as pistas se sobrepõem; o meio-fio e a calçada param só
## do lado por onde chega outra via (_calcular_cortes).
##
## Contrato: montar(terreno) cria tudo com as coordenadas do TerrenoIlha já
## carregado. quantidade, comprimento_total_m, via(i) e meio_da_via(tipo)
## para quem precisa de um lugar numa via (testes, largadas, IA no futuro).

const ARQUIVO := "res://assets/terreno/vias.json"
const TAMANHO_BLOCO_M := 512.0
## Distância em que a malha de um bloco some (o centro dele até a câmera).
const ALCANCE_M := 3500.0

## A saia desce da borda da pista até abaixo do terreno.
const SAIA_LARGURA_M := 1.5
const SAIA_QUEDA_M := 1.0
const MEIO_FIO_ALTURA_M := 0.15
const MEIO_FIO_LARGURA_M := 0.3
const MEIO_FIO_QUEDA_M := 0.6
## A calçada fica atrás do meio-fio, na altura dele, com a largura do estilo da via.
const CALCADA_QUEDA_M := 0.6
const FAIXA_LARGURA_M := 0.15
const FAIXA_ACIMA_M := 0.02
## Cruzamentos: uma via "segue reto" se outra sai do mesmo ponto a mais de
## 150° dela; a direção de saída é medida a SAIDA_MEDIDA_M da ponta; o corte
## do meio-fio numa esquina muito fechada é limitado a CORTE_MAX_M.
const COS_SEGUE_RETO := -0.866
const SAIDA_MEDIDA_M := 8.0
const CORTE_MAX_M := 25.0
## Placa dos cruzamentos: lados do polígono e quanto fica abaixo da pista.
const LADOS_PLACA := 16
const PLACA_ABAIXO_M := 0.01
## Além do raio do cruzamento, a distância em que a pista passa do plano dele
## para a própria seção (igual a PLANO_TRANSICAO_M do gerar_relevo.py).
const PLANO_TRANSICAO_M := 14.0
## Ângulo máximo de uma emenda antes de o canto ser limitado (1/cos).
const QUINA_MAX := 2.0

const COR_ASFALTO := Color(0.2, 0.2, 0.21)
const COR_RODOVIA := Color(0.17, 0.17, 0.18)
const COR_TERRA := Color(0.5, 0.37, 0.24)
const COR_PARALELEPIPEDO := Color(0.42, 0.38, 0.35)
const COR_SAIA := Color(0.45, 0.4, 0.31)
const COR_MEIO_FIO := Color(0.62, 0.62, 0.6)
const COR_CALCADA := Color(0.55, 0.54, 0.51)
const COR_BRANCA := Color(0.86, 0.86, 0.83)
const COR_AMARELA := Color(0.86, 0.66, 0.16)

## Aparência de cada tipo de via. acima: quanto a pista fica acima do eixo
## (num cruzamento, a via mais importante cobre a outra). faixas: [deslocamento
## do eixo (m, + à direita), cor, traço (m), intervalo (m)]; traço 0 é contínua.
const ESTILOS := {
	"rodovia": {"cor": COR_RODOVIA, "acima": 0.06, "meio_fio": false, "faixas": [
		[-3.6, COR_BRANCA, 0.0, 0.0], [3.6, COR_BRANCA, 0.0, 0.0], [0.0, COR_BRANCA, 4.0, 8.0]]},
	"ligacao": {"cor": COR_RODOVIA, "acima": 0.05, "meio_fio": false, "faixas": [
		[-3.3, COR_BRANCA, 0.0, 0.0], [3.3, COR_BRANCA, 0.0, 0.0]]},
	"avenida": {"cor": COR_ASFALTO, "acima": 0.04, "meio_fio": true, "calcada": 3.0, "faixas": [
		[-0.15, COR_AMARELA, 0.0, 0.0], [0.15, COR_AMARELA, 0.0, 0.0],
		[-3.5, COR_BRANCA, 3.0, 6.0], [3.5, COR_BRANCA, 3.0, 6.0]]},
	"estrada_antiga": {"cor": COR_ASFALTO, "acima": 0.03, "meio_fio": false, "faixas": [
		[0.0, COR_AMARELA, 3.0, 6.0], [-3.7, COR_BRANCA, 0.0, 0.0], [3.7, COR_BRANCA, 0.0, 0.0]]},
	"rua": {"cor": COR_ASFALTO, "acima": 0.02, "meio_fio": true, "calcada": 2.5, "faixas": []},
	"paralelepipedo": {"cor": COR_PARALELEPIPEDO, "acima": 0.01, "meio_fio": false, "faixas": []},
	"terra": {"cor": COR_TERRA, "acima": 0.0, "meio_fio": false, "faixas": []},
}

## Malha e colisão de um bloco da ilha, preenchidas enquanto as vias são montadas.
class Bloco:
	var vertices := PackedVector3Array()
	var normais := PackedVector3Array()
	var cores := PackedColorArray()
	var faces := {} ## piso -> Faces

class Faces:
	var lista := PackedVector3Array()


var comprimento_total_m := 0.0
## Cada via: {"tipo", "largura", "piso", "pontos" (PackedVector3Array, topo da
## pista no eixo), "distancias" (PackedFloat32Array, acumuladas), "comprimento",
## "laterais" (para a direita, esticados nas quinas), "cruzamento" ([raio no
## início, raio no fim])}.
var _vias: Array[Dictionary] = []
## Vector2i -> Bloco.
var _blocos := {}


var quantidade: int:
	get:
		return _vias.size()


func montar(terreno: TerrenoIlha) -> void:
	var texto := FileAccess.get_file_as_string(ARQUIVO)
	var dados: Variant = JSON.parse_string(texto)
	if not dados is Dictionary:
		push_warning("ViasIlha: sem %s; a ilha fica sem vias." % ARQUIVO)
		return
	var tipos: Dictionary = dados.get("tipos", {})
	for v: Dictionary in dados.get("vias", []):
		var tipo := str(v["tipo"])
		if not ESTILOS.has(tipo) or not tipos.has(tipo):
			continue
		var via := _ler_via(terreno, v, tipo, tipos[tipo])
		if via.is_empty():
			continue
		via["cruzamento"] = [float(v["cruzamento"][0]), float(v["cruzamento"][1])]
		via["planos"] = _ler_planos(terreno, v.get("planos", [null, null]))
		_vias.append(via)
		comprimento_total_m += float(via["comprimento"])
	_calcular_cortes()
	for via in _vias:
		_construir(via, via["cruzamento"])
	_criar_blocos()


## A via i (ver _vias).
func via(i: int) -> Dictionary:
	return _vias[i]


## Ponto no meio da via mais longa do tipo, no topo da pista, olhando ao longo
## dela (o carro anda para o seu -Z). Transform3D() se não houver via do tipo.
func meio_da_via(tipo: String) -> Transform3D:
	var melhor: Dictionary = {}
	for v in _vias:
		if v["tipo"] == tipo and (melhor.is_empty() or float(v["comprimento"]) > float(melhor["comprimento"])):
			melhor = v
	if melhor.is_empty():
		return Transform3D()
	var s := float(melhor["comprimento"]) / 2.0
	var a := _amostra(melhor, s)
	var b := _amostra(melhor, minf(s + 2.0, float(melhor["comprimento"])))
	var rumo := Vector3(b.x - a.x, 0.0, b.z - a.z)
	if rumo.length() < 0.01:
		rumo = Vector3.FORWARD
	return Transform3D(Basis.looking_at(rumo.normalized(), Vector3.UP), a)


## Altura do topo da pista no ponto da via mais próximo de p (no plano), se
## houver uma via a menos de raio metros; senão, NAN. Percorre todas as vias:
## para chamadas ocasionais (largadas, testes), não a cada quadro.
func altura_em(p: Vector3, raio := 10.0) -> float:
	var melhor := raio
	var altura := NAN
	var q := Vector2(p.x, p.z)
	for v in _vias:
		var pontos: PackedVector3Array = v["pontos"]
		for i in pontos.size() - 1:
			var a := Vector2(pontos[i].x, pontos[i].z)
			var b := Vector2(pontos[i + 1].x, pontos[i + 1].z)
			var ab := b - a
			var t := clampf((q - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
			var d := q.distance_to(a + ab * t)
			if d < melhor:
				melhor = d
				altura = lerpf(pontos[i].y, pontos[i + 1].y, t)
	return altura


func _ler_via(terreno: TerrenoIlha, v: Dictionary, tipo: String, info: Dictionary) -> Dictionary:
	var acima := float(ESTILOS[tipo]["acima"])
	var pontos := PackedVector3Array()
	for p: Array in v["pontos"]:
		var m := terreno.pixel_para_mundo(Vector2(float(p[0]), float(p[1])))
		var novo := Vector3(m.x, float(p[2]) + acima, m.z)
		if pontos.is_empty() or Vector2(novo.x - pontos[-1].x, novo.z - pontos[-1].z).length() > 0.05:
			pontos.append(novo)
	if pontos.size() < 2:
		return {}
	var distancias := PackedFloat32Array([0.0])
	for i in range(1, pontos.size()):
		distancias.append(distancias[-1] + Vector2(pontos[i].x - pontos[i - 1].x, pontos[i].z - pontos[i - 1].z).length())
	return {"tipo": tipo, "largura": float(info["largura_m"]), "piso": str(info["piso"]),
			"pontos": pontos, "distancias": distancias, "comprimento": distancias[-1],
			"laterais": _laterais(pontos)}


## Plano de cada ponta da via que dá num cruzamento (ou null): centro no
## mundo (altura no y) e a rampa em x e z (m por m).
func _ler_planos(terreno: TerrenoIlha, planos: Array) -> Array:
	var lista := []
	for p: Variant in planos:
		if p is Array and (p as Array).size() == 5:
			var c := terreno.pixel_para_mundo(Vector2(float(p[0]), float(p[1])))
			lista.append({"centro": Vector3(c.x, float(p[2]), c.z), "rampa": Vector2(float(p[3]), float(p[4]))})
		else:
			lista.append(null)
	return lista


## Quanto subir o vértice v (feito a partir do ponto do eixo e) para a pista
## ficar no plano do cruzamento perto de cada ponta: dentro do raio, a seção
## acompanha a rampa do plano em vez de ficar horizontal, e passa aos poucos
## para a horizontal até PLANO_TRANSICAO_M além dele. O eixo já vem no plano.
func _ajuste_plano(via: Dictionary, e: Vector3, v: Vector3) -> float:
	# Como no gerar_relevo.py: dentro do raio de um cruzamento vale só o plano
	# dele; fora, os pesos das duas pontas são divididos.
	var planos: Array = via["planos"]
	var soma_peso := 0.0
	var soma := 0.0
	var mais_fundo := INF
	var no_raio := 0.0
	for k in planos.size():
		if planos[k] == null:
			continue
		var plano: Dictionary = planos[k]
		var c: Vector3 = plano["centro"]
		var r := float((via["cruzamento"] as Array)[k])
		var d := Vector2(v.x - c.x, v.z - c.z).length()
		var rampa: Vector2 = plano["rampa"]
		var ajuste := (v.x - e.x) * rampa.x + (v.z - e.z) * rampa.y
		if d - r < mais_fundo:
			mais_fundo = d - r
			no_raio = ajuste
		if d >= r + PLANO_TRANSICAO_M:
			continue
		var w := 1.0 - smoothstep(0.0, 1.0, (d - r) / PLANO_TRANSICAO_M)
		soma_peso += w
		soma += w * ajuste
	if mais_fundo <= 0.0:
		return no_raio
	return soma / maxf(soma_peso, 1.0)


## Vetor para a direita de cada ponto, já esticado na emenda (quina) para a
## pista manter a largura nas curvas.
func _laterais(pontos: PackedVector3Array) -> PackedVector3Array:
	var n := pontos.size()
	var laterais := PackedVector3Array()
	laterais.resize(n)
	for i in n:
		var antes := _rumo(pontos[maxi(i - 1, 0)], pontos[mini(i, n - 1)]) if i > 0 else Vector3.ZERO
		var depois := _rumo(pontos[i], pontos[i + 1]) if i < n - 1 else Vector3.ZERO
		var t := (antes + depois)
		if t.length() < 0.001:
			t = depois if depois != Vector3.ZERO else antes
		t = t.normalized()
		var lado := Vector3(-t.z, 0.0, t.x)
		var ref := depois if depois != Vector3.ZERO else antes
		var cosseno := absf(t.dot(ref))
		laterais[i] = lado * minf(1.0 / maxf(cosseno, 0.001), QUINA_MAX)
	return laterais


func _rumo(a: Vector3, b: Vector3) -> Vector3:
	var d := Vector3(b.x - a.x, 0.0, b.z - a.z)
	return d.normalized() if d.length() > 0.0001 else Vector3.ZERO


## Em cada cruzamento, até onde o meio-fio e a calçada de cada lado de cada
## via param ("cortes": [[esquerda, direita] no início, [esquerda, direita] no
## fim], em metros da ponta). Um lado só é cortado se outra via chega ao
## cruzamento por ele, e só a boca dela: num T, a via que segue reto mantém
## a calçada contínua do lado sem a rua, e do outro lado vai até o meio-fio
## da rua que chega (fica com a esquina); a rua que chega para onde começa a
## calçada da via principal.
func _calcular_cortes() -> void:
	var bracos := {}
	for i in _vias.size():
		var via := _vias[i]
		for ponta in 2:
			if float((via["cruzamento"] as Array)[ponta]) <= 0.0:
				continue
			var p := _ponta(via, ponta)
			var chave := Vector2i(roundi(p.x * 10.0), roundi(p.z * 10.0))
			if not bracos.has(chave):
				bracos[chave] = []
			(bracos[chave] as Array).append([i, ponta, _saida(via, ponta)])
	for via in _vias:
		via["cortes"] = [[0.0, 0.0], [0.0, 0.0]]
	for chave: Vector2i in bracos:
		var lista: Array = bracos[chave]
		for b: Array in lista:
			var via := _vias[int(b[0])]
			var ponta := int(b[1])
			var saida: Vector3 = b[2]
			var direita := _lateral(via, 0.0 if ponta == 0 else float(via["comprimento"])).normalized()
			var segue_reto := false
			for o: Array in lista:
				if o != b and saida.dot(o[2]) < COS_SEGUE_RETO:
					segue_reto = true
			for o: Array in lista:
				if o == b:
					continue
				var d: Vector3 = o[2]
				var cosseno := saida.dot(d)
				if cosseno < COS_SEGUE_RETO or cosseno > 0.97:
					continue
				var outra := _vias[int(o[0])]
				var estilo_outra: Dictionary = ESTILOS[outra["tipo"]]
				var boca := float(outra["largura"]) / 2.0
				if estilo_outra["meio_fio"]:
					boca += MEIO_FIO_LARGURA_M
					if not segue_reto:
						boca += float(estilo_outra.get("calcada", 0.0))
				var seno := sqrt(maxf(1.0 - cosseno * cosseno, 0.0))
				# A calçada vai do meio-fio (meia largura) até a borda de fora;
				# num ângulo agudo, é a borda de fora que encosta antes na outra
				# via (num obtuso, a de dentro). O corte é onde nenhum ponto da
				# largura dela fica dentro da boca da outra via.
				var estilo: Dictionary = ESTILOS[via["tipo"]]
				var dentro := float(via["largura"]) / 2.0
				var fora := dentro + MEIO_FIO_LARGURA_M + float(estilo.get("calcada", 0.0)) + MEIO_FIO_LARGURA_M
				var y := fora if cosseno > 0.0 else dentro
				var corte := clampf((boca + y * cosseno) / maxf(seno, 0.35) + 0.2, 0.0, CORTE_MAX_M)
				var lado := 1 if d.dot(direita) > 0.0 else 0
				var cortes: Array = via["cortes"]
				cortes[ponta][lado] = maxf(float(cortes[ponta][lado]), corte)


## Ponto da ponta (0 início, 1 fim) da via.
func _ponta(via: Dictionary, ponta: int) -> Vector3:
	var pontos: PackedVector3Array = via["pontos"]
	return pontos[0] if ponta == 0 else pontos[-1]


## Direção (horizontal) em que a via sai do cruzamento na ponta dada.
func _saida(via: Dictionary, ponta: int) -> Vector3:
	var comp := float(via["comprimento"])
	var dist := minf(SAIDA_MEDIDA_M, comp)
	var a := _ponta(via, ponta)
	var b := _amostra(via, dist if ponta == 0 else comp - dist)
	return _rumo(a, b)


## Pista, saias ou meio-fio e faixas de uma via. As pontas que dão num
## cruzamento ficam sem faixas até o raio do cruzamento; o meio-fio e a
## calçada param só do lado por onde chega outra via (ver _calcular_cortes).
func _construir(via: Dictionary, cruzamento: Array) -> void:
	var estilo: Dictionary = ESTILOS[via["tipo"]]
	var meia := float(via["largura"]) / 2.0
	var comp := float(via["comprimento"])
	var cor: Color = estilo["cor"]
	var piso := str(via["piso"])
	var r_ini := float(cruzamento[0])
	var r_fim := float(cruzamento[1])
	var tem_meio := r_ini + r_fim < comp - 1.0
	var a := r_ini if tem_meio else 0.0
	var b := comp - r_fim if tem_meio else 0.0

	_tira(via, 0.0, comp, [Vector2(-meia, 0.0), Vector2(meia, 0.0)], [cor], piso)
	# Placa redonda nas pontas que dão num cruzamento, para fechar os cantos entre as vias.
	if r_ini > 0.0:
		_placa((via["pontos"] as PackedVector3Array)[0], r_ini, cor, piso, via["planos"][0])
	if r_fim > 0.0:
		_placa((via["pontos"] as PackedVector3Array)[-1], r_fim, cor, piso, via["planos"][1])
	var saia_cor := cor if piso == Pisos.TERRA else COR_SAIA
	var cortes: Array = via.get("cortes", [[r_ini, r_ini], [r_fim, r_fim]])
	for lado in [-1.0, 1.0]:
		var saia := [Vector2(lado * meia, 0.0), Vector2(lado * (meia + SAIA_LARGURA_M), -SAIA_QUEDA_M)]
		if lado < 0.0:
			saia.reverse()
		var k := 1 if lado > 0.0 else 0
		var mf_a := float(cortes[0][k])
		var mf_b := comp - float(cortes[1][k])
		if estilo["meio_fio"] and mf_b - mf_a > 1.0:
			var borda := meia + MEIO_FIO_LARGURA_M
			var meio_fio := [Vector2(lado * meia, 0.0), Vector2(lado * meia, MEIO_FIO_ALTURA_M),
					Vector2(lado * borda, MEIO_FIO_ALTURA_M)]
			var fim := borda + float(estilo.get("calcada", 0.0))
			var calcada := [Vector2(lado * borda, MEIO_FIO_ALTURA_M), Vector2(lado * fim, MEIO_FIO_ALTURA_M),
					Vector2(lado * (fim + MEIO_FIO_LARGURA_M), -CALCADA_QUEDA_M)]
			if lado < 0.0:
				meio_fio.reverse()
				calcada.reverse()
			_tira(via, mf_a, mf_b, meio_fio, [COR_MEIO_FIO], piso)
			_tira(via, mf_a, mf_b, calcada, [COR_CALCADA], piso)
			_tira(via, 0.0, mf_a, saia, [saia_cor], piso)
			_tira(via, mf_b, comp, saia, [saia_cor], piso)
		else:
			_tira(via, 0.0, comp, saia, [saia_cor], piso)
	if not tem_meio:
		return
	for f: Array in estilo["faixas"]:
		var x := float(f[0])
		var perfil := [Vector2(x - FAIXA_LARGURA_M / 2.0, FAIXA_ACIMA_M), Vector2(x + FAIXA_LARGURA_M / 2.0, FAIXA_ACIMA_M)]
		var traco := float(f[2])
		if traco <= 0.0:
			_tira(via, a, b, perfil, [f[1]], "")
			continue
		var s := a + float(f[3]) / 2.0
		while s < b:
			_tira(via, s, minf(s + traco, b), perfil, [f[1]], "")
			s += traco + float(f[3])


## Uma tira ao longo da via, de s0 a s1 (metros), com a seção dada por
## `perfil` (pontos [lateral, altura] da esquerda para a direita). Com piso, as
## faces também entram na colisão daquele piso.
func _tira(via: Dictionary, s0: float, s1: float, perfil: Array, cor: Array, piso: String) -> void:
	if s1 - s0 < 0.05:
		return
	var centros := PackedVector3Array()
	var lados := PackedVector3Array()
	var pontos: PackedVector3Array = via["pontos"]
	var laterais: PackedVector3Array = via["laterais"]
	var dist: PackedFloat32Array = via["distancias"]
	var i := dist.bsearch(s0, true)
	# Ponto em s0, os pontos da via entre s0 e s1, e o ponto em s1.
	centros.append(_amostra(via, s0))
	lados.append(_lateral(via, s0))
	while i < pontos.size() and dist[i] < s1:
		if dist[i] > s0 + 0.01:
			centros.append(pontos[i])
			lados.append(laterais[i])
		i += 1
	centros.append(_amostra(via, s1))
	lados.append(_lateral(via, s1))
	var c: Color = cor[0]
	for k in centros.size() - 1:
		var bloco := _bloco(centros[k])
		var faces: Faces = null
		if piso != "":
			if not bloco.faces.has(piso):
				bloco.faces[piso] = Faces.new()
			faces = bloco.faces[piso]
		for j in perfil.size() - 1:
			var p0: Vector2 = perfil[j]
			var p1: Vector2 = perfil[j + 1]
			var a0 := centros[k] + lados[k] * p0.x + Vector3.UP * p0.y
			var a1 := centros[k] + lados[k] * p1.x + Vector3.UP * p1.y
			var b0 := centros[k + 1] + lados[k + 1] * p0.x + Vector3.UP * p0.y
			var b1 := centros[k + 1] + lados[k + 1] * p1.x + Vector3.UP * p1.y
			a0.y += _ajuste_plano(via, centros[k], a0)
			a1.y += _ajuste_plano(via, centros[k], a1)
			b0.y += _ajuste_plano(via, centros[k + 1], b0)
			b1.y += _ajuste_plano(via, centros[k + 1], b1)
			var normal := (b0 - a0).cross(a1 - a0).normalized()
			if normal.y < 0.0:
				normal = -normal
			if normal == Vector3.ZERO:
				normal = Vector3.UP
			var tri := PackedVector3Array([a0, b0, a1, a1, b0, b1])
			bloco.vertices.append_array(tri)
			for t in 6:
				bloco.normais.append(normal)
				bloco.cores.append(c)
			if faces != null:
				faces.lista.append_array(tri)


## Disco de raio r no ponto, um pouco abaixo da pista (as vias que chegam ao
## cruzamento ficam por cima dele), com colisão. Com o plano do cruzamento,
## o disco acompanha a rampa dele em vez de ficar horizontal (horizontal, a
## borda do lado da descida ficava acima da pista, como um degrau).
func _placa(centro: Vector3, r: float, cor: Color, piso: String, plano: Variant = null) -> void:
	var bloco := _bloco(centro)
	if not bloco.faces.has(piso):
		bloco.faces[piso] = Faces.new()
	var faces: Faces = bloco.faces[piso]
	var c := centro + Vector3.DOWN * PLACA_ABAIXO_M
	for k in LADOS_PLACA:
		var a0 := TAU * k / LADOS_PLACA
		var a1 := TAU * (k + 1) / LADOS_PLACA
		var p0 := c + Vector3(cos(a0), 0.0, sin(a0)) * r
		var p1 := c + Vector3(cos(a1), 0.0, sin(a1)) * r
		var normal := Vector3.UP
		if plano is Dictionary:
			var rampa: Vector2 = (plano as Dictionary)["rampa"]
			p0.y += (p0.x - c.x) * rampa.x + (p0.z - c.z) * rampa.y
			p1.y += (p1.x - c.x) * rampa.x + (p1.z - c.z) * rampa.y
			normal = Vector3(-rampa.x, 1.0, -rampa.y).normalized()
		var tri := PackedVector3Array([c, p0, p1])
		bloco.vertices.append_array(tri)
		for t in 3:
			bloco.normais.append(normal)
			bloco.cores.append(cor)
		faces.lista.append_array(tri)


## Ponto no eixo da via a s metros do início (topo da pista).
func ponto_em(via_: Dictionary, s: float) -> Vector3:
	return _amostra(via_, s)


## Vetor para a direita da via a s metros do início (horizontal).
func direita_em(via_: Dictionary, s: float) -> Vector3:
	return _lateral(via_, s).normalized()


func _amostra(via: Dictionary, s: float) -> Vector3:
	var dist: PackedFloat32Array = via["distancias"]
	var pontos: PackedVector3Array = via["pontos"]
	var i := clampi(dist.bsearch(s, true), 1, pontos.size() - 1)
	var t := clampf((s - dist[i - 1]) / maxf(dist[i] - dist[i - 1], 0.0001), 0.0, 1.0)
	return pontos[i - 1].lerp(pontos[i], t)


func _lateral(via: Dictionary, s: float) -> Vector3:
	var dist: PackedFloat32Array = via["distancias"]
	var laterais: PackedVector3Array = via["laterais"]
	var i := clampi(dist.bsearch(s, true), 1, laterais.size() - 1)
	var t := clampf((s - dist[i - 1]) / maxf(dist[i] - dist[i - 1], 0.0001), 0.0, 1.0)
	return laterais[i - 1].lerp(laterais[i], t)


func _bloco(p: Vector3) -> Bloco:
	var chave := Vector2i(floori(p.x / TAMANHO_BLOCO_M), floori(p.z / TAMANHO_BLOCO_M))
	if not _blocos.has(chave):
		_blocos[chave] = Bloco.new()
	return _blocos[chave]


func _criar_blocos() -> void:
	var material := StandardMaterial3D.new()
	material.vertex_color_use_as_albedo = true
	material.roughness = 0.9
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	for chave: Vector2i in _blocos:
		var bloco: Bloco = _blocos[chave]
		# A malha fica em volta do centro do bloco, para o alcance contar dali.
		var centro := Vector3((chave.x + 0.5) * TAMANHO_BLOCO_M, 0.0, (chave.y + 0.5) * TAMANHO_BLOCO_M)
		var locais := PackedVector3Array()
		locais.resize(bloco.vertices.size())
		for i in bloco.vertices.size():
			locais[i] = bloco.vertices[i] - centro
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = locais
		arrays[Mesh.ARRAY_NORMAL] = bloco.normais
		arrays[Mesh.ARRAY_COLOR] = bloco.cores
		var malha := ArrayMesh.new()
		malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		malha.surface_set_material(0, material)
		var instancia := MeshInstance3D.new()
		instancia.name = "Vias_%d_%d" % [chave.x, chave.y]
		instancia.mesh = malha
		instancia.position = centro
		instancia.visibility_range_end = ALCANCE_M
		instancia.visibility_range_end_margin = 200.0
		add_child(instancia)
		for piso: String in bloco.faces:
			var corpo := StaticBody3D.new()
			corpo.name = "Pista_%d_%d_%s" % [chave.x, chave.y, piso]
			corpo.set_meta("piso", piso)
			var forma := CollisionShape3D.new()
			var concava := ConcavePolygonShape3D.new()
			concava.backface_collision = true
			concava.set_faces((bloco.faces[piso] as Faces).lista)
			forma.shape = concava
			corpo.add_child(forma)
			add_child(corpo)
	_blocos.clear()
