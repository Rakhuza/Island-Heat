extends Node3D
## Teste de peso das carretas (docs/carretas.md, etapa 1), com caixas no lugar
## dos modelos (testes/dados/carretas/): os quatro cavalos com uma carreta de
## 33,5 t e o Grizzly com um bitrem de 49 t, lado a lado num chão plano. Cada
## conjunto engata, arranca, freia de 60 km/h, faz a volta com o volante
## meio virado e sai numa subida de 8%. Confere se o pino-rei fica na quinta roda,
## se o conjunto anda reto, sem tremer, e se não dobra nem tomba. Confere
## também as regras do bitrem: só um cavalo 6x4 o puxa, T engata e solta a
## segunda carreta, e o conjunto parado se move junto.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/peso.tscn

const PASTA := "res://testes/dados/carretas/%s.tres"
const MODELOS := "res://veiculos/dados/modelos/%s.tres"
## Cavalo e as carretas, da frente para trás.
const CONJUNTOS := [
	["norrvik_alg", ["simples_33t"]],
	["eisenhardt_amboss", ["simples_33t"]],
	["tetsuyama_kabuto", ["simples_33t"]],
	["harlan_grizzly", ["simples_33t"]],
	["harlan_grizzly", ["bitrem_dianteira", "bitrem_traseira"]],
]
const DISTANCIA_PISTAS := 120.0
const SUBIDA := 0.08
## Fim de cada fase, em segundos (a freada acaba quando o conjunto para).
const ENGATA := 4.0
const ARRANCA := 7.0
const FIM_RETA := 47.0
const LIMITE_FREADA := 80.0
const VOLTA := 25.0
const LADEIRA := 20.0
const VOLANTE_DA_VOLTA := 0.4


## Segura uma pista reta (x fixo) e uma velocidade, ou o volante preso.
class PilotoReto extends ControladorPiloto:
	var x := 0.0
	var alvo := 0.0 # km/h (0 = parado)
	var freio := 0.0
	var volante := 0.0 # diferente de 0 = volante preso
	var engatar := false

	func preencher(comando: ComandoPiloto, carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.engatar = engatar
		var frente := -carro.global_basis.z
		var rumo := atan2(frente.x, -frente.z)
		comando.direcao = volante if volante != 0.0 else clampf((x - carro.global_position.x) * 0.03 - rumo * 2.0, -1.0, 1.0)
		if freio > 0.0:
			comando.frear = freio if carro.velocidade_kmh() > 1.5 else 0.0
			comando.freio_de_mao = carro.velocidade_kmh() <= 1.5
		elif alvo <= 0.0:
			comando.freio_de_mao = true
		elif carro.velocidade_kmh() < alvo:
			comando.acelerar = 1.0


class Conjunto:
	var nome := ""
	var carro: Carro
	var carretas: Array[Carreta] = []
	var piloto := PilotoReto.new()
	var massa := 0.0
	var afunda := 0.0
	var v_reta := 0.0
	var t60 := -1.0
	var folga := 0.0
	var desvio := 0.0
	var tremor := 0.0
	var amostras := 0
	var giro_antes := 0.0
	var freada_em := Vector3.ZERO
	var freada := -1.0
	var dobra_freada := 0.0
	var dobra_volta := 0.0
	var de_pe := 1.0
	var ladeira := 0.0

	func medir() -> void:
		var puxador: RigidBody3D = carro
		var quinta := carro.modelo.quinta_roda
		for c in carretas:
			folga = maxf(folga, (puxador.global_transform * quinta).distance_to(c.pino_rei()))
			de_pe = minf(de_pe, c.global_basis.y.y)
			puxador = c
			quinta = c.modelo.quinta_roda
		de_pe = minf(de_pe, carro.global_basis.y.y)


var _conjuntos: Array[Conjunto] = []
var _t := 0.0
var _fase := 0
var _inicio := 0.0
var _falhas: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste()
	Carreta.engate_assistido = false
	var chao := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	forma.shape = WorldBoundaryShape3D.new()
	chao.add_child(forma)
	chao.set_meta("piso", Pisos.ASFALTO)
	add_child(chao)
	for i in CONJUNTOS.size():
		_conjuntos.append(_montar(CONJUNTOS[i][0], CONJUNTOS[i][1], i * DISTANCIA_PISTAS))


## O cavalo e as carretas cheias, alinhados e soltos, cada uma nos seus pés.
func _montar(id: String, ids: Array, x: float) -> Conjunto:
	var c := Conjunto.new()
	c.nome = "%s com %s" % [id, "bitrem" if ids.size() > 1 else "33 t"]
	c.carro = (load("res://veiculos/carro/carro.tscn") as PackedScene).instantiate()
	c.carro.modelo = load(MODELOS % id)
	add_child(c.carro)
	c.piloto.x = x
	c.carro.definir_controlador(c.piloto)
	var t := Transform3D(Basis.IDENTITY, Vector3(x, 1.0, 0.0))
	c.carro.global_transform = t
	c.carro.teleportar(t)
	var pino := t * c.carro.modelo.quinta_roda
	for nome: String in ids:
		pino.y = Carreta.ALTURA_PINO
		var carreta := Carreta.criar(load(PASTA % nome))
		add_child(carreta)
		carreta.teleportar(Transform3D(Basis.IDENTITY, pino))
		carreta.definir_peso_carga(carreta.modelo.carga_maxima)
		c.carretas.append(carreta)
		pino += carreta.modelo.quinta_roda
	return c


func _physics_process(delta: float) -> void:
	_t += delta
	var t := _t - _inicio
	match _fase:
		0:
			if _t > ENGATA:
				_engatar_tudo()
				_proxima()
		1: # Assentam engatados; depois arrancam reto, com tudo.
			if t > ARRANCA - ENGATA:
				for c in _conjuntos:
					c.afunda = c.carro.distancia_rodas[2] - c.afunda
					c.piloto.alvo = 300.0
				_proxima()
		2:
			for c in _conjuntos:
				c.medir()
				c.desvio = maxf(c.desvio, absf(c.carro.global_position.x - c.piloto.x))
				# Tremor: quanto a guinada muda de um quadro para o outro (rad/s).
				var giro := c.carro.angular_velocity.y
				if t > 1.0:
					c.tremor += absf(giro - c.giro_antes)
					c.amostras += 1
				c.giro_antes = giro
				if c.t60 < 0.0 and c.carro.velocidade_kmh() >= 60.0:
					c.t60 = t
			if t > FIM_RETA - ARRANCA:
				for c in _conjuntos:
					c.v_reta = c.carro.velocidade_kmh()
					c.piloto.alvo = 60.0
				_proxima()
		3: # Cada um freia ao chegar a 60 km/h.
			var parados := 0
			for c in _conjuntos:
				c.medir()
				var v := c.carro.velocidade_kmh()
				if c.piloto.freio == 0.0 and v <= 60.5 and v > 55.0:
					c.piloto.freio = 1.0
					c.freada_em = c.carro.global_position
				if c.piloto.freio > 0.0:
					c.dobra_freada = maxf(c.dobra_freada, c.carretas[0].articulacao_maxima())
					if v < 0.8 and c.freada < 0.0:
						c.freada = c.freada_em.distance_to(c.carro.global_position)
					parados += 1 if v < 0.8 else 0
			if parados == _conjuntos.size() or t > LIMITE_FREADA:
				for c in _conjuntos:
					c.piloto.freio = 0.0
					c.piloto.volante = VOLANTE_DA_VOLTA
					c.piloto.alvo = 15.0
				_proxima()
		4: # A volta, a 15 km/h.
			for c in _conjuntos:
				c.medir()
				c.dobra_volta = maxf(c.dobra_volta, c.carretas[0].articulacao_maxima())
			if t > VOLTA:
				for c in _conjuntos:
					c.piloto.volante = 0.0
					c.piloto.alvo = 0.0
					c.carro.linear_velocity = Vector3.ZERO
				_realinhar()
				_proxima()
		5: # A gravidade inclinada faz do chão plano uma subida.
			if t > 3.0:
				PhysicsServer3D.area_set_param(get_world_3d().space, PhysicsServer3D.AREA_PARAM_GRAVITY_VECTOR,
					Vector3(0, -1, SUBIDA).normalized())
				for c in _conjuntos:
					c.piloto.alvo = 300.0
				_proxima()
		6:
			for c in _conjuntos:
				c.medir()
			if t > LADEIRA:
				for c in _conjuntos:
					c.ladeira = c.carro.velocidade_kmh()
					c.piloto.alvo = 0.0
					c.carro.linear_velocity = Vector3.ZERO
				PhysicsServer3D.area_set_param(get_world_3d().space, PhysicsServer3D.AREA_PARAM_GRAVITY_VECTOR, Vector3.DOWN)
				_conferir_medidas()
				_realinhar()
				_proxima()
		_:
			_regras(_fase - 7, roundi(t / delta))


func _engatar_tudo() -> void:
	for c in _conjuntos:
		c.afunda = c.carro.distancia_rodas[2]
		c.massa = c.carro.mass
		c.carretas[0].engatar(c.carro, true)
		if c.carretas.size() > 1:
			c.carretas[1].engatar_na_carreta(c.carretas[0], true)
		c.massa += c.carretas[0].massa_do_conjunto()


## Todos de novo no começo da pista, retos e engatados.
func _realinhar() -> void:
	for c in _conjuntos:
		var t := Transform3D(Basis.IDENTITY, Vector3(c.piloto.x, c.carro.global_position.y, 0.0))
		c.carro.global_transform = t
		c.carro.teleportar(t)
		for k in range(c.carretas.size() - 1, 0, -1):
			c.carretas[k].desengatar()
		c.carretas[0].desengatar()
		c.carretas[0].engatar(c.carro, true)
		if c.carretas.size() > 1:
			c.carretas[1].engatar_na_carreta(c.carretas[0], true)


func _proxima() -> void:
	_fase += 1
	_inicio = _t


func _conferir_medidas() -> void:
	for c in _conjuntos:
		print("%s: %.1f t; traseira abaixa %.2f m; 60 km/h em %.1f s; %.0f km/h em 40 s; para de 60 em %.1f m; folga %.3f m; desvio %.2f m; tremor %.3f rad/s; dobra freando %.1f°, na volta %.0f°; de pé %.3f; subida de 8%%: %.0f km/h" % [
			c.nome, c.massa / 1000.0, -c.afunda, c.t60, c.v_reta, c.freada, c.folga, c.desvio, c.tremor / maxi(c.amostras, 1), c.dobra_freada, c.dobra_volta, c.de_pe, c.ladeira])
		_conferir(c.folga < 0.05, "%s: o pino-rei fica na quinta roda (%.3f m)" % [c.nome, c.folga])
		_conferir(-c.afunda < 0.12, "%s: a suspensão segura a traseira do cavalo (%.2f m)" % [c.nome, -c.afunda])
		_conferir(c.t60 > 0.0 and c.t60 < 25.0, "%s: chega a 60 km/h em menos de 25 s (%.1f)" % [c.nome, c.t60])
		_conferir(c.desvio < 0.5 and c.tremor / maxi(c.amostras, 1) < 0.1, "%s: anda reto, sem tremer (%.2f m, %.3f rad/s)" % [c.nome, c.desvio, c.tremor / maxi(c.amostras, 1)])
		_conferir(c.freada > 35.0 and c.freada < 70.0, "%s: carregado, para de 60 km/h em 35 a 70 m (%.1f)" % [c.nome, c.freada])
		_conferir(c.dobra_freada < 5.0, "%s: freando reto, não dobra (%.1f°)" % [c.nome, c.dobra_freada])
		_conferir(c.dobra_volta > 8.0 and c.dobra_volta < 90.0, "%s: faz a volta sem o L (%.0f°)" % [c.nome, c.dobra_volta])
		_conferir(c.de_pe > 0.98, "%s: fica de pé (%.3f)" % [c.nome, c.de_pe])
		_conferir(c.ladeira > 20.0, "%s: sai do lugar e sobe 8%% a mais de 20 km/h (%.0f)" % [c.nome, c.ladeira])


## O engate do bitrem, com o Grizzly, e um cavalo 4x2 tentando. Cada passo
## dura um segundo; `quadro` conta dentro dele.
func _regras(passo: int, quadro: int) -> void:
	var b := _conjuntos[4]
	var alg := _conjuntos[0].carro
	var frente := b.carretas[0]
	var tras := b.carretas[1]
	# Aperta T no começo dos passos 1, 2, 3 e 5.
	b.piloto.engatar = passo in [1, 2, 3, 5] and quadro < 5
	if passo == 4:
		b.piloto.alvo = 8.0 if b.carro.global_position.z > -6.0 else 0.0
	if quadro < (120 if passo != 4 else 840):
		return
	match passo:
		0:
			_conferir(frente.ultima() == tras and tras.cavalo_do_conjunto() == b.carro, "o bitrem é um conjunto só")
			var peso := frente.mass + tras.mass
			_conferir(absf(frente.massa_do_conjunto() - peso) < 1.0 and peso > 48000.0, "com 49 t nas duas (%.0f kg)" % peso)
		1:
			_conferir(not tras.engatada() and b.carro.carreta == frente, "T solta a segunda e fica com a primeira")
		2:
			_conferir(tras.dianteira == frente, "T com a segunda logo atrás a engata de novo")
		3:
			_conferir(not tras.engatada() and frente.engatada(), "e solta outra vez")
		4:
			_conferir(frente.pino_rei().distance_to(tras.pino_rei()) > 10.0, "a segunda fica onde foi solta")
		5:
			_conferir(b.carro.carreta == null and not frente.engatada(), "longe da segunda, T solta a primeira")
			# Sem cavalo, o conjunto montado fica parado e se move junto.
			tras.engatar_na_carreta(frente, true)
			b.carro.teleportar(Transform3D(Basis.IDENTITY, Vector3(b.piloto.x + 40.0, 0.9, 0.0)))
			frente.teleportar(Transform3D(Basis(Vector3.UP, 0.5), Vector3(b.piloto.x, Carreta.ALTURA_PINO, 30.0)))
		6:
			var quinta := frente.global_transform * frente.modelo.quinta_roda
			_conferir(quinta.distance_to(tras.pino_rei()) < 0.05 and tras.angulo_articulacao() < 2.0, "teleportada, a primeira leva a segunda")
			_conferir(frente.velocidade_kmh() < 0.5 and tras.velocidade_kmh() < 0.5, "e o conjunto solto fica freado")
			# Um 4x2 na frente do conjunto.
			_conjuntos[0].carretas[0].desengatar()
			var t := frente.global_transform
			t.origin -= t.basis * alg.modelo.quinta_roda
			alg.teleportar(t)
			_conjuntos[0].piloto.alvo = 0.0
		7:
			var r := Carreta.procurar_engate(alg, true)
			_conferir(r["carreta"] == frente and r["motivo"] == Carreta.AVISO_6X4, "um 4x2 não engata o bitrem (%s)" % r["motivo"])
			tras.desengatar()
			r = Carreta.procurar_engate(alg, true)
			_conferir(r["carreta"] == frente and r["motivo"] == "", "mas engata a primeira sozinha (%s)" % r["motivo"])
			frente.engatar(alg, true)
			r = Carreta.procurar_segunda(frente, true)
			_conferir(r["carreta"] == tras and r["motivo"] == Carreta.AVISO_6X4, "e não a segunda atrás dela (%s)" % r["motivo"])
			frente.definir_peso_carga(0.0)
			_conferir(is_equal_approx(frente.mass, frente.modelo.massa), "vazia, volta ao peso da ficha")
			_conferir(is_equal_approx(frente.freio_maximo(), frente.mass * 9.8 * Carreta.LIMITE_FREIO), "e freia com menos força, para não travar")
			_terminar()
			return
	_proxima()


func _terminar() -> void:
	set_physics_process(false)
	if _falhas.is_empty():
		print("PESO OK")
		get_tree().quit()
	else:
		for f in _falhas:
			print("FALHA: ", f)
		get_tree().quit(1)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
