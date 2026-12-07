extends Node
## Teste dos carros como carga na cegonha (docs/caminhoes.md, etapa 6). Com o
## Norrvik Älg estacionado e engatado na cegonha: o Sabiá sobe ao andar de
## baixo, F trava o carro (vira carga, congelado, a massa soma na carreta) e
## põe o jogador no Älg; o Älg puxa a cegonha e o carro vai junto, no mesmo
## lugar; parado, com as rampas abertas, F passa para o carro travado mais
## atrás, que desce de ré. No engate assistido: parado atrás da cegonha, F
## põe o carro na vaga livre do andar de cima, e de volta, F o tira e deixa
## atrás da carreta. O save guarda o veículo estacionado e a carga, e a
## garagem recolhe o carro que estava no mundo. As rampas não abrem o andar de
## cima com um carro travado embaixo da seção; com ela abaixada, o segundo
## carro do andar de cima vai para ela, inclinado, e sobe com ela.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/carga.tscn

const SABIA := preload("res://veiculos/dados/modelos/vetra_sabia.tres")
const ALG := preload("res://veiculos/dados/modelos/norrvik_alg.tres")
const SERIEMA := preload("res://veiculos/dados/modelos/vetra_seriema.tres")
const HAYATE := preload("res://veiculos/dados/modelos/kaizen_hayate.tres")
const LIMITE_FASE := 120 * 40


## Piloto do teste: vai até um ponto, para a frente ou de ré, devagar, e
## aperta os botões que o teste pedir.
class PilotoAlvo extends ControladorPiloto:
	var alvo := Vector3.ZERO
	var andando := false
	var re := false
	var velocidade := 8.0
	var tolerancia := 0.5
	var chegou := false
	var trocar := false
	var rampas := false

	func ir(ponto: Vector3, km_h: float, de_re := false, chegada := 0.5) -> void:
		alvo = ponto
		velocidade = km_h
		re = de_re
		tolerancia = chegada
		chegou = false
		andando = true

	func preencher(comando: ComandoPiloto, carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.trocar = trocar
		comando.rampas = rampas
		if not andando:
			comando.freio_de_mao = true
			return
		var local := carro.global_transform.affine_inverse() * alvo
		var v := absf(carro.velocidade_kmh())
		var falta := -local.z if not re else local.z
		if falta < tolerancia:
			chegou = true
			andando = false
			comando.freio_de_mao = true
			return
		if not re:
			comando.direcao = clampf(atan2(local.x, -local.z) * 3.0, -1.0, 1.0)
			comando.acelerar = 0.5 if v < velocidade else 0.0
			if v > velocidade + 4.0:
				comando.acelerar = 0.0
				comando.frear = 0.6
		else:
			comando.direcao = clampf(-atan2(local.x, local.z) * 3.0, -1.0, 1.0)
			comando.frear = 0.5 if v < velocidade else 0.0


var main: Node
var carreta: Carreta
var frota: FrotaJogador
var _piloto := PilotoAlvo.new()
var _quadro := 0
var _fase := 0
var _inicio := 0
var _falhas: Array[String] = []
var _medidas: Array[String] = []
var _carga: Carro
var _local_travado := Transform3D()
var _desvio := 0.0
var _max_vel := 0.0
var _estab_vazia := 0.0


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	Carreta.engate_assistido = false
	if OS.has_environment("DEPURAR"):
		Eventos.aviso.connect(func(texto: String) -> void: print("aviso: ", texto))
	_montar()


func _montar() -> void:
	main = load("res://main.tscn").instantiate()
	main.com_rival = false
	main.com_veiculos_mundo = false
	add_child(main)


func _physics_process(_delta: float) -> void:
	_quadro += 1
	if _fase == 5 and main == null and _quadro - _inicio == 10:
		_montar() # o jogo de novo, do save
	if _quadro < 10 or main == null or not is_instance_valid(main) or not main.is_inside_tree():
		return
	var carro: Carro = main.carro
	var t := _quadro - _inicio
	if _fase > 0 and t > LIMITE_FASE:
		_conferir(false, "a fase %d não terminou (carro em %s)" % [_fase, carro.global_position])
		_terminar()
		return
	match _fase:
		0:
			carreta = main.carretas[0]
			frota = main.frota
			_conferir(carro.modelo == SABIA, "o jogador começa no Sabiá")
			_conferir(frota.veiculos.is_empty(), "sem veículos fora da garagem no começo")
			carro.definir_controlador(_piloto)
			# O Älg estacionado, com a quinta roda sob o pino-rei.
			var alg := frota.adicionar(ALG, _cavalo_sob_o_pino())
			_conferir(alg.controlador is ControladorEstacionado, "o Älg estacionado fica com o freio de mão")
			carreta.definir_rampas(ModeloCarreta.Rampas.BAIXO, true)
			carro.teleportar(_atras_da_carreta(8.0))
			_proxima()
		1:
			if t == 240:
				_estab_vazia = carreta.estabilidade()
				var alg := frota.veiculos[0]
				carreta.engatar(alg, false)
				_conferir(carreta.trator == alg, "a cegonha engata no Älg estacionado")
				_piloto.ir(carreta.global_transform * Vector3(0, 0, 3.5), 8.0)
			elif t > 240 and _piloto.chegou and absf(carro.velocidade_kmh()) < 0.3:
				_conferir(Carreta.embaixo_de(carro) == carreta, "o Sabiá subiu no andar de baixo")
				_apertar_trocar()
				_proxima()
		2:
			if t == 3:
				_piloto.trocar = false
				_conferir(carro.modelo == ALG and main.garagem.modelo_atual() == ALG, "F põe o jogador no Älg (e a garagem passa a usá-lo)")
				_conferir(carreta.carga.size() == 1, "o Sabiá ficou travado na cegonha")
				_carga = carreta.carga[0]["carro"] if not carreta.carga.is_empty() else null
				_conferir(_carga != null and _carga.modelo == SABIA and _carga.freeze, "travado, o Sabiá fica congelado")
				if _carga == null:
					_terminar()
					return
				_conferir(carreta.trator == carro, "a cegonha passa a ser puxada pelo jogador")
				_conferir(is_equal_approx(carreta.mass, carreta.modelo.massa + _carga.mass),
					"a massa do Sabiá soma na carreta (%.0f kg)" % carreta.mass)
				_local_travado = carreta.local_da_carga(_carga)
				_medidas.append("cegonha com o Sabiá: %.0f kg" % carreta.mass)
			elif t == 60:
				_piloto.rampas = true
			elif t == 62:
				_piloto.rampas = false
				_conferir(carreta.rampas == ModeloCarreta.Rampas.RECOLHIDAS, "K recolhe as rampas")
			elif t == 240:
				_piloto.ir(carro.global_position + _frente(carro) * 70.0, 30.0, false, 2.0)
			elif t > 240:
				_max_vel = maxf(_max_vel, carro.velocidade_kmh())
				var agora := carreta.global_transform.affine_inverse() * _carga.global_transform
				_desvio = maxf(_desvio, agora.origin.distance_to(_local_travado.origin))
				if _piloto.chegou and absf(carro.velocidade_kmh()) < 0.3 and carreta.velocidade_kmh() < 0.3:
					_conferir(_max_vel > 25.0, "puxa a cegonha carregada (%.0f km/h)" % _max_vel)
					_conferir(_desvio < 0.1, "o carro travado vai junto, no mesmo lugar (desvio %.3f m)" % _desvio)
					_medidas.append("carga a %.0f km/h, desvio %.3f m" % [_max_vel, _desvio])
					_proxima()
		3: # Abre as rampas para o andar de baixo e passa para o Sabiá.
			if t == 2:
				_piloto.rampas = true
			elif t == 4:
				_piloto.rampas = false
			elif t == 6:
				_piloto.rampas = true
			elif t == 8:
				_piloto.rampas = false
				_conferir(carreta.rampas == ModeloCarreta.Rampas.BAIXO, "K duas vezes: rampas para o andar de baixo")
			elif t == 200:
				_apertar_trocar()
			elif t == 203:
				_piloto.trocar = false
				_conferir(carro.modelo == SABIA and not carro.freeze, "F do caminhão passa para o carro travado mais atrás")
				_conferir(carreta.carga.is_empty() and is_equal_approx(carreta.mass, carreta.modelo.massa), "a cegonha fica vazia")
				_conferir(carreta.engatada() and carreta.trator.modelo == ALG and carreta.trator.controlador is ControladorEstacionado,
					"o Älg fica estacionado com a cegonha engatada")
				_conferir(Carreta.embaixo_de(carro) == carreta, "o Sabiá continua em cima da cegonha")
			elif t == 300:
				_piloto.ir(carreta.global_transform * Vector3(0, 0, carreta.modelo.traseira + 7.0), 6.0, true, 0.5)
			elif t > 300 and _piloto.chegou and absf(carro.velocidade_kmh()) < 0.3:
				_conferir(Carreta.embaixo_de(carro) == null, "o Sabiá desceu da cegonha de ré")
				Carreta.engate_assistido = true
				carreta.definir_rampas(ModeloCarreta.Rampas.CIMA, true)
				_proxima()
		4: # Assistido: F atrás da cegonha põe o carro no andar de cima.
			if t == 120:
				_apertar_trocar()
			elif t == 123:
				_piloto.trocar = false
				_conferir(carro.modelo == ALG and carreta.carga.size() == 1, "no assistido, F põe o Sabiá na cegonha e o jogador no Älg")
				if carreta.carga.size() == 1:
					var local := carreta.local_da_carga(carreta.carga[0]["carro"])
					var corpo := Carreta.corpo_do_modelo(SABIA)
					var frente := local.origin.z + corpo.x
					_conferir(local.origin.y > carreta.modelo.andar_cima.x and local.origin.y < carreta.modelo.andar_cima.x + 1.0,
						"no andar de cima (%.2f m)" % local.origin.y)
					_conferir(absf(frente - (carreta.modelo.andar_cima.y + Carreta.FOLGA_CARGA)) < 0.01,
						"na primeira vaga, lá na frente (%.2f m do pino-rei)" % frente)
					_medidas.append("vaga do assistido a %.2f m do pino-rei" % frente)
			elif t == 240:
				_apertar_trocar()
			elif t == 243:
				_piloto.trocar = false
				_conferir(carro.modelo == SABIA and carreta.carga.is_empty(), "no assistido, F tira o Sabiá da cegonha")
			elif t == 480:
				var atras := carreta.global_transform.affine_inverse() * carro.global_position
				_conferir(Carreta.embaixo_de(carro) == null and atras.z > carreta.modelo.traseira and carro.rodas_no_chao == 4,
					"e o deixa no chão atrás da carreta (%.1f m do pino-rei)" % atras.z)
				_apertar_trocar()
			elif t == 483:
				_piloto.trocar = false
				_conferir(carreta.carga.size() == 1 and carro.modelo == ALG, "e põe de novo")
				# Fecha o jogo com o Sabiá na cegonha e o jogador no Älg.
				frota.gravar()
				main.queue_free()
				main = null
				_proxima()
		5: # O jogo de novo, do save.
			if t == 300:
				carreta = main.carretas[0]
				frota = main.frota
				_conferir(carro.modelo == ALG, "de volta, o jogador está no Älg (o último que dirigiu)")
				_conferir(carreta.carga.size() == 1 and (carreta.carga[0]["carro"] as Carro).modelo == SABIA,
					"e o Sabiá continua travado na cegonha")
				_conferir(is_equal_approx(carreta.mass, carreta.modelo.massa + (carreta.carga[0]["carro"] as Carro).mass),
					"com a massa somada")
				# Escolher o Sabiá na garagem tira ele da cegonha.
				main._on_carro_escolhido(main.garagem.indice_de(SABIA.id()))
				_conferir(carro.modelo == SABIA and carreta.carga.is_empty() and frota.veiculos.is_empty(),
					"escolhido na garagem, o Sabiá sai da cegonha (é um carro só)")
				# Um carro travado no fim do andar de baixo impede abrir o andar de cima.
				var v := frota.adicionar(SERIEMA, carreta.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 0.4, 11.0)))
				carreta.definir_rampas(ModeloCarreta.Rampas.RECOLHIDAS, true)
				carreta.carregar(v, Transform3D(Basis.IDENTITY, Vector3(0, 0.4, 11.0)))
				var motivo := carreta.proximas_rampas()
				_conferir(motivo != "" and carreta.rampas == ModeloCarreta.Rampas.RECOLHIDAS,
					"com um carro sob a seção, o andar de cima não abre (%s)" % motivo)
				carreta.descarregar(v)
				# Com a seção abaixada, o segundo carro do andar de cima vai para ela.
				carreta.definir_rampas(ModeloCarreta.Rampas.CIMA, true)
				var primeira: Variant = carreta.vaga_livre(SABIA, ModeloCarreta.Andar.CIMA, 0.6)
				carreta.carregar(v, primeira as Transform3D)
				var segunda: Variant = carreta.vaga_livre(SABIA, ModeloCarreta.Andar.CIMA, 0.6)
				_conferir(segunda != null and (segunda as Transform3D).origin.z > carreta.modelo.inicio_secao
					and absf((segunda as Transform3D).basis.get_euler().x) > deg_to_rad(10.0),
					"com a seção abaixada, o segundo carro de cima vai para ela, inclinado")
				var w := frota.adicionar(HAYATE, carreta.global_transform * (segunda as Transform3D))
				carreta.carregar(w, segunda as Transform3D)
				_conferir(carreta.carga[1]["pivo"] == Carreta.PIVO_SECAO, "e fica preso à seção")
				_conferir(carreta.vaga_livre(SABIA, ModeloCarreta.Andar.CIMA, 0.6) == null, "dois carros do tamanho do Sabiá enchem o andar de cima")
				carreta.definir_rampas(ModeloCarreta.Rampas.RECOLHIDAS, true)
				var nivelado := carreta.local_da_carga(w)
				var estab := carreta.estabilidade()
				_conferir(estab < _estab_vazia * 0.85, "com dois carros em cima, a cegonha fica menos estável (%.2f, vazia %.2f)" % [estab, _estab_vazia])
				_medidas.append("estabilidade da cegonha: vazia %.2f, dois carros em cima %.2f" % [_estab_vazia, estab])
				_conferir(absf(nivelado.origin.y - (carreta.modelo.andar_cima.x + 0.6)) < 0.05 and nivelado.basis.get_euler().length() < 0.01,
					"ao recolher as rampas, a seção sobe com ele (%.2f m)" % nivelado.origin.y)
				var vaga: Variant = carreta.vaga_livre(SABIA, ModeloCarreta.Andar.BAIXO, 0.6)
				_conferir(vaga != null and (vaga as Transform3D).origin.z < 11.0 - 4.0, "e ainda cabe um carro na frente dele")
				_terminar()


func _apertar_trocar() -> void:
	_piloto.trocar = true


## O cavalo alinhado com a carreta, com a quinta roda sob o pino-rei.
func _cavalo_sob_o_pino() -> Transform3D:
	var frente := _frente(carreta)
	var base := Basis.looking_at(frente, Vector3.UP)
	var origem := carreta.pino_rei() - base * ALG.quinta_roda
	origem.y = _chao(carreta.pino_rei()) + 1.2
	return Transform3D(base, origem)


func _atras_da_carreta(distancia: float) -> Transform3D:
	var base := Basis.looking_at(_frente(carreta), Vector3.UP)
	var ponto := carreta.global_transform * Vector3(0, 0, carreta.modelo.traseira + 3.0 + distancia)
	ponto.y = _chao(ponto) + 1.2
	return Transform3D(base, ponto)


func _frente(corpo: Node3D) -> Vector3:
	var f := -corpo.global_basis.z
	f.y = 0.0
	return f.normalized()


func _chao(ponto: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(ponto + Vector3.UP * 5.0, ponto + Vector3.DOWN * 20.0)
	q.exclude = [carreta.get_rid(), main.carro.get_rid()]
	var r := get_viewport().get_world_3d().direct_space_state.intersect_ray(q)
	return (r["position"] as Vector3).y if not r.is_empty() else 0.0


func _proxima() -> void:
	if OS.has_environment("DEPURAR"):
		print("fase %d -> %d no quadro %d" % [_fase, _fase + 1, _quadro])
	_fase += 1
	_inicio = _quadro


func _terminar() -> void:
	if _falhas.is_empty():
		print("CARGA OK (%s)" % ", ".join(_medidas))
		get_tree().quit()
	else:
		for f in _falhas:
			print("FALHA: ", f)
		get_tree().quit(1)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
