extends Node
## Teste da carreta cegonha (docs/caminhoes.md, etapa 5). Parada no pátio,
## fica sobre os pés e as rodas. Engate realista: o Norrvik Älg dá ré até a
## quinta roda ficar sob o pino-rei e engata; puxa a carreta (que segue sem
## se soltar) e freia; desengata parado e sai, e a carreta fica. Engate
## assistido: parado perto, torto, engata e a carreta se alinha. Carros na
## cegonha: com as rampas no andar de baixo, um Sabiá sobe pela rampa
## traseira e anda até a frente do andar de baixo; com as rampas no andar de
## cima, sobe pela rampa e pela seção basculante até o andar de cima.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/carreta.tscn

const SABIA := preload("res://veiculos/dados/modelos/vetra_sabia.tres")
const ALG := preload("res://veiculos/dados/modelos/norrvik_alg.tres")
## Limite de cada fase, em quadros (120 por segundo).
const LIMITE_FASE := 120 * 40
## Altura (no referencial da carreta) do piso de cada andar.
const PISO_BAIXO := -0.25
const PISO_CIMA := 1.35


## Piloto do teste: vai até um ponto, para a frente ou de ré, sem passar de
## uma velocidade, e freia ao chegar.
class PilotoAlvo extends ControladorPiloto:
	var alvo := Vector3.ZERO
	var andando := false
	var re := false
	var velocidade := 8.0
	var engatar := false
	var rampas := false
	var chegou := false
	## Distância (no plano) em que conta como chegou.
	var tolerancia := 0.5

	## Sai rumo ao ponto.
	func ir(ponto: Vector3, km_h: float, de_re := false, chegada := 0.5) -> void:
		alvo = ponto
		velocidade = km_h
		re = de_re
		tolerancia = chegada
		chegou = false
		andando = true

	func preencher(comando: ComandoPiloto, carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.engatar = engatar
		comando.rampas = rampas
		if not andando:
			comando.freio_de_mao = true
			return
		var local := carro.global_transform.affine_inverse() * alvo
		var plano := Vector2(local.x, local.z).length()
		var v := absf(carro.velocidade_kmh())
		# Para a frente: o alvo tem de estar à frente (z < 0); de ré, atrás.
		var falta := -local.z if not re else local.z
		if falta < tolerancia or plano < tolerancia:
			chegou = true
			andando = false
			comando.freio_de_mao = true
			return
		if not re:
			comando.direcao = clampf(atan2(local.x, -local.z) * 3.0, -1.0, 1.0)
			comando.acelerar = 0.5 if v < velocidade else 0.0
		else:
			# De ré, o volante para o lado do alvo leva a traseira para o outro.
			comando.direcao = clampf(-atan2(local.x, local.z) * 3.0, -1.0, 1.0)
			comando.frear = 0.5 if v < velocidade else 0.0
		if v > velocidade + 4.0:
			comando.acelerar = 0.0
			comando.frear = 0.0 if re else 0.6


var main: Node
var carreta: Carreta
var _piloto := PilotoAlvo.new()
var _quadro := 0
var _fase := 0
var _inicio_fase := 0
var _falhas: Array[String] = []
var _medidas: Array[String] = []
var _max_vel := 0.0
var _max_folga := 0.0
var _pos_parada := Vector3.ZERO


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	Carreta.engate_assistido = false
	main = load("res://main.tscn").instantiate()
	main.com_rival = false
	main.com_veiculos_mundo = false
	add_child(main)


func _physics_process(_delta: float) -> void:
	_quadro += 1
	if _quadro < 10:
		return
	var carro: Carro = main.carro
	var t := _quadro - _inicio_fase
	if _fase > 0 and t > LIMITE_FASE:
		_conferir(false, "a fase %d não terminou (carro em %s, carreta em %s)" % [_fase, carro.global_position, carreta.global_position])
		_terminar()
		return
	match _fase:
		0:
			_conferir(main.carretas.size() == 15 and main.carretas[0].modelo.id() == "cegonha", "o jogo põe a cegonha no pátio (e as outras no pátio de cargas)")
			carreta = main.carretas[0]
			carro.definir_controlador(_piloto)
			_proxima()
		1: # Parada no pátio: assenta sobre os pés e as rodas.
			if t == 240:
				_conferir(carreta.rodas_no_chao == 6, "as seis rodas da carreta no chão (%d)" % carreta.rodas_no_chao)
				var altura := carreta.pino_rei().y - _chao(carreta.pino_rei())
				_conferir(absf(altura - 1.30) < 0.15, "parada, o pino-rei fica na altura da quinta roda (%.2f m)" % altura)
				_conferir(carreta.velocidade_kmh() < 0.5, "e não sai do lugar (%.2f km/h)" % carreta.velocidade_kmh())
				_medidas.append("pino-rei a %.2f m" % altura)
				_pos_parada = carreta.global_position
				# O Älg, alinhado, com a quinta roda 4 m à frente do pino-rei.
				carro.trocar_modelo(ALG)
				carro.teleportar(_frente_da_carreta(4.0))
				_proxima()
		2: # Engate realista: dá ré até a quinta roda ficar sob o pino-rei.
			if t == 120:
				var r := Carreta.procurar_engate(carro, false)
				_conferir(r["carreta"] == carreta and str(r["motivo"]).begins_with("Dê ré"), "longe, pede para dar ré (%s)" % r["motivo"])
				_piloto.ir(carreta.pino_rei() - _frente_carreta() * 0.1 + (carro.global_position - (carro.global_transform * ALG.quinta_roda)), 3.0, true, 0.1)
			elif t > 120 and _piloto.chegou and carro.velocidade_kmh() < 0.5:
				var r := Carreta.procurar_engate(carro, false)
				_conferir(str(r["motivo"]) == "", "com a quinta roda sob o pino-rei, pode engatar (%s)" % r["motivo"])
				_piloto.engatar = true
				_proxima()
		3:
			if t == 2:
				_piloto.engatar = false
				_conferir(carreta.engatada() and carro.carreta == carreta, "engatou pelo comando (T)")
			elif t == 60:
				# Puxa a carreta para a frente, até 30 km/h.
				_piloto.ir(carro.global_position + _frente(carro) * 120.0, 30.0, false, 2.0)
			elif t > 60:
				_max_vel = maxf(_max_vel, carro.velocidade_kmh())
				var quinta := carro.global_transform * ALG.quinta_roda
				_max_folga = maxf(_max_folga, quinta.distance_to(carreta.pino_rei()))
				if _piloto.chegou or t > 60 + 120 * 15:
					_piloto.andando = false
					_conferir(_max_vel > 25.0, "puxando a cegonha, passa de 25 km/h (%.0f)" % _max_vel)
					_conferir(_max_folga < 0.15, "o pino-rei não se solta da quinta roda (%.2f m)" % _max_folga)
					_conferir(carreta.rodas_no_chao == 6, "a carreta anda sobre as seis rodas")
					_conferir(carreta.global_basis.y.dot(Vector3.UP) > 0.97, "e de pé")
					_medidas.append("puxou a %.0f km/h, folga %.3f m" % [_max_vel, _max_folga])
					_proxima()
		4: # Freia parado e desengata; o Älg sai e a carreta fica.
			if carro.velocidade_kmh() < 0.3 and carreta.velocidade_kmh() < 0.3 and t > 60:
				_piloto.engatar = true
				_proxima()
		5:
			if t == 2:
				_piloto.engatar = false
				_conferir(not carreta.engatada() and carro.carreta == null, "desengatou parado")
				_pos_parada = carreta.global_position
				_piloto.ir(carro.global_position + _frente(carro) * 15.0, 10.0)
			elif _piloto.chegou and t > 240:
				var altura := carreta.pino_rei().y - _chao(carreta.pino_rei())
				_conferir(absf(altura - 1.30) < 0.2, "solta, a frente fica nos pés (%.2f m)" % altura)
				_conferir(carreta.global_position.distance_to(_pos_parada) < 0.3,
					"e a carreta fica onde foi deixada (%.2f m)" % carreta.global_position.distance_to(_pos_parada))
				# Assistido: parado 1,5 m à frente e 0,8 m ao lado, torto 20 graus.
				var t_alvo := _frente_da_carreta(1.5)
				t_alvo.origin += t_alvo.basis.x * 0.8
				t_alvo.basis = t_alvo.basis.rotated(Vector3.UP, deg_to_rad(20.0))
				carro.teleportar(t_alvo)
				_proxima()
		6:
			if t == 180:
				var r := Carreta.procurar_engate(carro, false)
				_conferir(str(r["motivo"]) != "", "no realista, torto e longe não engata")
				Carreta.engate_assistido = true
				r = Carreta.procurar_engate(carro)
				_conferir(r["carreta"] == carreta and str(r["motivo"]) == "", "no assistido, engata (%s)" % r["motivo"])
				_piloto.engatar = true
			elif t == 182:
				_piloto.engatar = false
				_conferir(carreta.engatada(), "engatou no assistido")
				var angulo := rad_to_deg(_frente(carro).angle_to(_frente_carreta()))
				_conferir(angulo < 2.0, "e a carreta se alinhou com o cavalo (%.1f graus)" % angulo)
			elif t == 300:
				_conferir(carreta.engatada() and (carro.global_transform * ALG.quinta_roda).distance_to(carreta.pino_rei()) < 0.15,
					"assentou engatada")
				_piloto.engatar = true
			elif t == 302:
				_piloto.engatar = false
				Carreta.engate_assistido = false
				_conferir(not carreta.engatada(), "desengatou de novo")
				carro.teleportar(_frente_da_carreta(12.0))
				_proxima()
		7: # Rampas: só perto e parado; o Sabiá sobe para o andar de baixo.
			if t == 120:
				_piloto.rampas = true
			elif t == 122:
				_piloto.rampas = false
				_conferir(carreta.rampas == ModeloCarreta.Rampas.CIMA, "K perto da carreta abre as rampas (para o andar de cima)")
			elif t == 124:
				_piloto.rampas = true
			elif t == 126:
				_piloto.rampas = false
				_conferir(carreta.rampas == ModeloCarreta.Rampas.BAIXO, "K de novo: rampas para o andar de baixo")
				carro.trocar_modelo(SABIA)
				carro.teleportar(_atras_da_carreta(8.0))
			elif t == 126 + 300:
				_subir(carro)
				_proxima()
		8:
			if _piloto.chegou and carro.velocidade_kmh() < 0.5:
				_conferir_andar(carro, PISO_BAIXO, "baixo")
				carro.teleportar(_atras_da_carreta(8.0))
				carreta.definir_rampas(ModeloCarreta.Rampas.CIMA)
				_proxima()
		9:
			if t == 300:
				_subir(carro)
				_proxima()
		10:
			if _piloto.chegou and carro.velocidade_kmh() < 0.5:
				_conferir_andar(carro, PISO_CIMA, "cima")
				_terminar()


## Sobe na cegonha pela traseira até 3 m do pino-rei, devagar.
func _subir(_carro: Carro) -> void:
	_piloto.ir(carreta.global_transform * Vector3(0, 0, 3.0), 10.0)


func _conferir_andar(carro: Carro, piso: float, nome: String) -> void:
	var local := carreta.global_transform.affine_inverse() * carro.global_position
	var embaixo := _colisor_embaixo(carro.global_position)
	_conferir(embaixo == carreta, "o Sabiá parou em cima da carreta, no andar de %s" % nome)
	_conferir(local.z < 5.0, "e andou até a frente do andar (%.1f m do pino-rei)" % local.z)
	_conferir(local.y > piso and local.y < piso + 1.2, "na altura do andar de %s (%.2f m)" % [nome, local.y])
	_conferir(carro.rodas_no_chao == 4, "com as quatro rodas no piso")
	_medidas.append("andar de %s a %.1f m do pino-rei" % [nome, local.z])


func _frente(corpo: Node3D) -> Vector3:
	var f := -corpo.global_basis.z
	f.y = 0.0
	return f.normalized()


func _frente_carreta() -> Vector3:
	return _frente(carreta)


## Transform do cavalo alinhado com a carreta, com a quinta roda a tantos
## metros à frente do pino-rei.
func _frente_da_carreta(distancia: float) -> Transform3D:
	var base := Basis.looking_at(_frente_carreta(), Vector3.UP)
	var pino := carreta.pino_rei() + _frente_carreta() * distancia
	var origem := pino - base * ALG.quinta_roda
	origem.y = _chao(pino) + 1.2
	return Transform3D(base, origem)


## Transform de um carro atrás da carreta, virado para ela.
func _atras_da_carreta(distancia: float) -> Transform3D:
	var base := Basis.looking_at(_frente_carreta(), Vector3.UP)
	var ponto := carreta.global_transform * Vector3(0, 0, carreta.modelo.traseira + 3.0 + distancia)
	ponto.y = _chao(ponto) + 1.2
	return Transform3D(base, ponto)


## Altura do chão do cenário (sem a carreta) sob o ponto.
func _chao(ponto: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(ponto + Vector3.UP * 5.0, ponto + Vector3.DOWN * 20.0)
	q.exclude = [carreta.get_rid(), main.carro.get_rid()]
	var r := get_viewport().get_world_3d().direct_space_state.intersect_ray(q)
	return (r["position"] as Vector3).y if not r.is_empty() else 0.0


func _colisor_embaixo(ponto: Vector3) -> Object:
	var q := PhysicsRayQueryParameters3D.create(ponto, ponto + Vector3.DOWN * 3.0)
	q.exclude = [main.carro.get_rid()]
	var r := get_viewport().get_world_3d().direct_space_state.intersect_ray(q)
	return r.get("collider")


func _proxima() -> void:
	if OS.has_environment("DEPURAR"):
		print("fase %d -> %d no quadro %d (carro %s, carreta %s)" % [_fase, _fase + 1, _quadro, main.carro.global_position, carreta.global_position if carreta else Vector3.ZERO])
	_fase += 1
	_inicio_fase = _quadro


func _terminar() -> void:
	if _falhas.is_empty():
		print("CARRETA OK (%s)" % ", ".join(_medidas))
		get_tree().quit()
	else:
		for f in _falhas:
			print("FALHA: ", f)
		get_tree().quit(1)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
