extends Node
## Teste da batida no tráfego comum da ilha: o carro do jogador, lançado na
## traseira e depois na lateral de um carro do tráfego, sente a massa dele (não
## para como numa parede) e o empurra; o carro batido perde o controle,
## desliza (e gira, na batida de lado) e depois volta para a faixa ou fica
## como destroço, sem atravessar o chão.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/trafego_batida.tscn

## Quanto (m/s) o jogador chega mais rápido que o carro da frente.
const A_MAIS_MS := 14.0
## Velocidade (m/s) do jogador na batida de lado.
const LADO_MS := 14.0

## Pé no acelerador, volante reto: o câmbio sobe as marchas sozinho e o
## carro chega à batida sem o freio motor de uma marcha curta.
class Acelerando extends ControladorPiloto:
	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.acelerar = 1.0


## Pé no freio, depois da batida (para não ficar empurrando o carro batido).
class Freando extends ControladorPiloto:
	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.frear = 1.0


var passeio: Node
var falhas := 0


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	passeio = load("res://passeio_ilha.tscn").instantiate()
	passeio.semente_trafego = 11
	add_child(passeio)
	await passeio.pronto
	var carro: Carro = passeio.carro
	await _esperar(1.0)
	await _traseira(carro)
	await _lateral(carro)
	var trafego: TrafegoComum = passeio.trafego
	print("batidas: %d, retomadas: %d" % [trafego.batidas, trafego.retomadas])
	if falhas == 0:
		print("TRAFEGO BATIDA OK")
	get_tree().quit(0 if falhas == 0 else 1)


## Na traseira, alinhado na faixa.
func _traseira(carro: Carro) -> void:
	var i := _escolher(8.0)
	_conferir(i >= 0, "carro do tráfego andando numa reta para bater")
	if i < 0:
		return
	var trafego: TrafegoComum = passeio.trafego
	var v := trafego.veiculos[i]
	var vel_antes := trafego.velocidade_de(i) / 3.6
	var frente := (-v.global_basis.z * Vector3(1, 0, 1)).normalized()
	var inicio := vel_antes + A_MAIS_MS
	await _lancar(carro, v.global_position - frente * (v.comprimento + 9.0), frente, frente * inicio)
	var resultado := await _acompanhar(carro, v, frente, 3.0)
	print("traseira (%s): %.1f -> jogador %.1f m/s, carro batido de %.1f a %.1f m/s, modo %s" % [v.modelo.id(), inicio,
			resultado["jogador"], vel_antes, resultado["maior_vel"], VeiculoSimples.Modo.keys()[v.modo]])
	_conferir(bool(resultado["solto_antes"]), "o carro ganha massa antes de o jogador encostar")
	_conferir(bool(resultado["bateu"]), "o carro perde o controle com a batida")
	_conferir(float(resultado["maior_vel"]) > vel_antes + 3.0, "o carro é empurrado (%.1f para %.1f m/s)" % [vel_antes, resultado["maior_vel"]])
	_conferir(float(resultado["jogador"]) > inicio * 0.2 and float(resultado["jogador"]) < inicio * 0.95,
			"o jogador perde velocidade sem parar como numa parede (%.1f de %.1f m/s)" % [resultado["jogador"], inicio])
	await _depois(v, i)


## De lado, no meio do carro, a 90°.
func _lateral(carro: Carro) -> void:
	var i := _escolher(5.0)
	_conferir(i >= 0, "outro carro do tráfego para bater de lado")
	if i < 0:
		return
	var trafego: TrafegoComum = passeio.trafego
	var v := trafego.veiculos[i]
	var frente := (-v.global_basis.z * Vector3(1, 0, 1)).normalized()
	var lado := frente.cross(Vector3.UP).normalized()
	var vel := trafego.velocidade_de(i) / 3.6
	# Mira onde o carro vai estar quando o jogador chegar.
	var chegada := (v.largura * 0.5 + 8.0) / LADO_MS
	var ponto := v.global_position + frente * vel * chegada
	await _lancar(carro, ponto - lado * (v.largura * 0.5 + 8.0) + frente * 0.6, lado, lado * LADO_MS)
	var resultado := await _acompanhar(carro, v, lado, 3.0)
	print("lateral (%s): giro máximo %.2f rad/s, empurrado de lado %.1f m/s, modo %s" % [v.modelo.id(),
			resultado["maior_giro"], resultado["maior_lado"], VeiculoSimples.Modo.keys()[v.modo]])
	_conferir(bool(resultado["bateu"]), "a batida de lado tira o controle")
	_conferir(float(resultado["maior_lado"]) > 3.0, "o carro é jogado de lado (%.1f m/s)" % resultado["maior_lado"])
	_conferir(float(resultado["maior_giro"]) > 0.4, "o carro gira com a batida fora do centro (%.2f rad/s)" % resultado["maior_giro"])
	await _depois(v, i)


## Depois da batida: volta para a faixa ou vira destroço, no chão.
func _depois(v: VeiculoSimples, i: int) -> void:
	var trafego: TrafegoComum = passeio.trafego
	var antes := v.global_position
	await _esperar(8.0)
	var modo := v.modo
	print("  8 s depois: %s, a %.1f m de onde estava" % [VeiculoSimples.Modo.keys()[modo], v.global_position.distance_to(antes)])
	_conferir(modo != VeiculoSimples.Modo.BATIDO, "o carro batido para de deslizar (retoma ou vira destroço)")
	_conferir(v.global_basis.y.y > 0.5 or modo == VeiculoSimples.Modo.DESTROCO, "o carro não fica de lado andando")
	_conferir(is_finite(v.global_position.length()) and v.global_position.y > antes.y - 3.0, "o carro não atravessa o chão")
	if modo == VeiculoSimples.Modo.CONDUZIDO or modo == VeiculoSimples.Modo.SOLTO:
		_conferir(trafego.velocidade_de(i) > 5.0 or v.global_position.distance_to(antes) > 5.0, "quem retomou volta a andar")


## Um carro do tráfego conduzido, a até 250 m, a mais de `min_ms`, numa reta
## (para a batida ser a mesma toda vez).
func _escolher(min_ms: float) -> int:
	var trafego: TrafegoComum = passeio.trafego
	var melhor := -1
	var melhor_d := INF
	for i in trafego.veiculos.size():
		var v := trafego.veiculos[i]
		if v.modo != VeiculoSimples.Modo.CONDUZIDO or trafego.velocidade_de(i) / 3.6 < min_ms:
			continue
		var d := v.global_position.distance_to(passeio.carro.global_position)
		if d < 250.0 and d < melhor_d and _reta_a_frente(trafego, i):
			melhor = i
			melhor_d = d
	return melhor


## A pista de `de` até `ate` sem degraus (o carro do jogador, lançado, não
## pode tropeçar antes da batida).
func _pista_lisa(de: Vector3, ate: Vector3) -> bool:
	var espaco := get_viewport().world_3d.direct_space_state
	var anterior := NAN
	var passos := int(de.distance_to(ate))
	for k in passos + 1:
		var p := de.lerp(ate, float(k) / maxf(passos, 1))
		var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 4.0, p + Vector3.DOWN * 4.0, 1)
		var r := espaco.intersect_ray(q)
		if r.is_empty():
			return false
		var y: float = (r["position"] as Vector3).y
		if not is_nan(anterior) and absf(y - anterior) > 0.08:
			return false
		anterior = y
	return true


func _reta_a_frente(trafego: TrafegoComum, i: int) -> bool:
	var piloto: ControladorRota = trafego._estado[i]["piloto"]
	var frente := (-trafego.veiculos[i].global_basis.z * Vector3(1, 0, 1)).normalized()
	var p := trafego.veiculos[i].global_position
	for k in range(piloto.indice, mini(piloto.indice + 4, piloto.faixa.size())):
		var d := piloto.faixa[k] - p
		d.y = 0.0
		if d.length() > 1.0 and d.normalized().dot(frente) < 0.97:
			return false
	# Lisa de trás (de onde o jogador vem) até bem à frente, e de lado.
	var lado := frente.cross(Vector3.UP)
	return _pista_lisa(p - frente * 16.0, p + frente * 25.0) and _pista_lisa(p - lado * 9.0 + frente * 6.0, p + lado * 3.0 + frente * 6.0)


func _lancar(carro: Carro, onde: Vector3, olhando: Vector3, velocidade: Vector3) -> void:
	carro.definir_controlador(Acelerando.new())
	carro.teleportar(Transform3D(Basis.looking_at(olhando, Vector3.UP), onde + Vector3.UP * 0.6))
	await get_tree().physics_frame
	await get_tree().physics_frame
	carro.linear_velocity = velocidade
	carro.angular_velocity = Vector3.ZERO


func _acompanhar(carro: Carro, v: VeiculoSimples, direcao: Vector3, tempo: float) -> Dictionary:
	var r := {"solto_antes": false, "bateu": false, "maior_vel": 0.0, "maior_giro": 0.0, "maior_lado": 0.0, "jogador": 0.0}
	var t := 0.0
	var encostou := false
	var depois_batida := -1.0
	var lado := direcao.cross(Vector3.UP).normalized()
	var frente_v := (-v.global_basis.z * Vector3(1, 0, 1)).normalized()
	while t < tempo:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		var dist := carro.global_position.distance_to(v.global_position)
		if not encostou and dist < v.comprimento * 0.5 + 2.6:
			encostou = true
			r["solto_antes"] = v.modo != VeiculoSimples.Modo.CONDUZIDO
		if v.modo == VeiculoSimples.Modo.BATIDO:
			r["bateu"] = true
			if depois_batida < 0.0:
				depois_batida = t
		r["maior_vel"] = maxf(float(r["maior_vel"]), v.linear_velocity.dot(frente_v))
		r["maior_giro"] = maxf(float(r["maior_giro"]), absf(v.angular_velocity.y))
		r["maior_lado"] = maxf(float(r["maior_lado"]), v.linear_velocity.dot(direcao) if direcao != frente_v else 0.0)
		if depois_batida >= 0.0 and t - depois_batida < 0.5:
			r["jogador"] = carro.linear_velocity.dot(direcao)
		elif depois_batida >= 0.0 and not carro.controlador is Freando:
			carro.definir_controlador(Freando.new())
	return r


func _esperar(segundos: float) -> void:
	var t := 0.0
	while t < segundos:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _conferir(ok: bool, o_que: String) -> void:
	if ok:
		print("ok     ", o_que)
	else:
		print("FALHA  ", o_que)
		falhas += 1
