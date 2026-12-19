extends Node
## Teste da prancha rebaixada (docs/carretas.md, etapa 7), no jogo inteiro e
## dirigindo: num save antigo ela espera no pátio de obras; com o Harlan Grizzly
## engatado, o Imbuia Jatobá carregado de areia abre as rampas com K (sem erguer
## a caçamba), sobe até o assoalho baixo e trava com F; o Grizzly puxa os dois,
## o Jatobá vai junto, e ele desce de ré. Também: subindo com ela solta do
## cavalo; todo caminhão do catálogo acha vaga no engate assistido, com as rodas
## no piso; a cegonha continua só para carros; e o save guarda quem está em cima.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/prancha.tscn

const GRIZZLY := preload("res://veiculos/dados/modelos/harlan_grizzly.tres")
const JATOBA := preload("res://veiculos/dados/modelos/imbuia_jatoba.tres")
const AREIA := 13000.0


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
			comando.acelerar = clampf((velocidade - v) * 0.5, 0.0, 1.0) # na rampa, o pé no fundo
			if v > velocidade + 4.0:
				comando.acelerar = 0.0
				comando.frear = 0.6
		else:
			comando.direcao = clampf(-atan2(local.x, local.z) * 3.0, -1.0, 1.0)
			comando.frear = clampf((velocidade - v) * 0.5, 0.0, 1.0)


var _main: Node
var _frota: FrotaJogador
var _carro: Carro
var _p: Carreta
var _piloto := PilotoAlvo.new()
var _falhas: Array[String] = []
var _medidas: Array[String] = []
var _avisos: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	Carreta.engate_assistido = false
	Eventos.aviso.connect(func(texto: String) -> void: _avisos.append(texto))
	await _rodar()
	if _falhas.is_empty():
		print("PRANCHA OK (%s)" % "; ".join(_medidas))
	else:
		for f in _falhas:
			print("FALHA: ", f)
		print("medidas: ", "; ".join(_medidas))
	get_tree().quit(0 if _falhas.is_empty() else 1)


func _abrir() -> void:
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	_main.com_rival = false
	_main.com_veiculos_mundo = false
	add_child(_main)
	_frota = _main.frota
	_carro = _main.carro
	_p = _main.carretas[6]
	_carro.definir_controlador(_piloto)
	await _quadros(60)


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _apertar(qual: String) -> void:
	_piloto.set(qual, true)
	await _quadros(3)
	_piloto.set(qual, false)
	await _quadros(2)


## Vai até o ponto e para; mede no caminho a maior inclinação da prancha.
func _ir(ponto: Vector3, km_h: float, de_re := false) -> float:
	var deitou := 0.0
	_piloto.ir(ponto, km_h, de_re)
	for i in 120 * 60:
		await get_tree().physics_frame
		deitou = maxf(deitou, rad_to_deg(_p.global_basis.y.angle_to(Vector3.UP)))
		if _piloto.chegou and absf(_carro.velocidade_kmh()) < 0.3:
			return deitou
	_falhas.append("não chegou a %s (parou em %s)" % [ponto, _carro.global_position])
	return deitou


func _no_lugar(z: float) -> Vector3:
	return _p.global_transform * Vector3(0, 0, z)


func _rodar() -> void:
	Salvamento.gravar("carretas", {"lista": [{"modelo": "cegonha", "posicao": [-60.0, 1.32, 230.0], "angulo": 0.0, "rampas": 0}]})
	await _abrir()
	_conferir(_p.modelo.id() == "prancha" and _p.rodas_no_chao == 6 and _p.velocidade_kmh() < 0.5 and _p.global_basis.y.y > 0.999, "a prancha espera no pátio de obras, parada sobre os pés")
	_conferir(_p.rampas == ModeloCarreta.Rampas.RECOLHIDAS, "com as rampas em pé")
	var vazia := _p.estabilidade()

	# O Jatobá com areia, atrás dela; o Grizzly engatado na frente.
	_carro.trocar_modelo(JATOBA)
	_main.garagem.escolher(_main.garagem.indice_de(JATOBA.id()))
	_carro.montar(_main.garagem.montagem_atual())
	_carro.implemento.carregar(AREIA, "areia")
	_carro.teleportar(_atras(9.0))
	var cavalo := _frota.adicionar(GRIZZLY, _cavalo_sob_o_pino())
	await _quadros(240)
	_p.engatar(cavalo, false)
	await _quadros(60)
	var peso := _carro.mass
	_conferir(peso > 21000.0, "o Jatobá com 13 t de areia pesa %.0f kg" % peso)
	await _apertar("rampas")
	_conferir(_p.rampas == ModeloCarreta.Rampas.BAIXO and _carro.implemento.recolhido() and _avisos[-1] == "Rampas abertas.", "K abre as rampas da prancha, e a caçamba não sobe (%s)" % _avisos[-1])
	await _quadros(240)
	var deitou := await _ir(_no_lugar(6.0), 9.0)
	_medidas.append("engatada, a prancha inclina até %.1f° com o Jatobá subindo" % deitou)
	_conferir(deitou < 6.0, "ele sobe sem a prancha empinar (%.1f graus)" % deitou)
	await _quadros(120)
	var local := _p.global_transform.affine_inverse() * _carro.global_transform
	_conferir(Carreta.embaixo_de(_carro) == _p and _carro.rodas_no_chao == 4, "para em cima dela, com as rodas no piso")
	_conferir(local.origin.z < 6.8 and absf(local.origin.x) < 0.3 and absf(rad_to_deg(local.basis.get_euler().x)) < 6.0, "no assoalho baixo (%.1f m do pino-rei, %.1f graus)" % [local.origin.z, rad_to_deg(local.basis.get_euler().x)])

	# F trava o caminhão e passa para o cavalo.
	await _apertar("trocar")
	_conferir(_carro.modelo == GRIZZLY and _p.trator == _carro and _p.carga.size() == 1, "F trava o Jatobá e põe o jogador no Grizzly (%s)" % _avisos[-1])
	_conferir(_avisos.any(func(a: String) -> bool: return a.contains("travado na prancha")), "e o aviso fala da prancha")
	if _p.carga.is_empty():
		return
	var preso := _p.carga[0]["carro"] as Carro
	await _quadros(30)
	_conferir(absf(_p.mass - 9000.0 - peso) < 1.0, "a prancha soma o caminhão com a areia (%.0f kg)" % _p.mass)
	_medidas.append("estabilidade: %.2f vazia, %.2f com %.1f t em cima" % [vazia, _p.estabilidade(), peso / 1000.0])
	await _apertar("rampas")
	_conferir(_p.rampas == ModeloCarreta.Rampas.RECOLHIDAS, "K fecha as rampas")
	await _quadros(240)

	# Puxa uns 40 m para a rua, e para.
	var lugar := _p.local_da_carga(preso).origin
	var rumo := -_carro.global_basis.z
	await _ir(_carro.global_position + rumo * 40.0, 25.0)
	await _quadros(120)
	_conferir((_p.global_transform.affine_inverse() * preso.global_position).distance_to(lugar) < 0.1 and _p.global_basis.y.y > 0.99, "o Jatobá vai junto, no mesmo lugar")

	# Desce de ré, com a areia.
	await _apertar("trocar")
	_conferir(_carro.modelo == GRIZZLY and _avisos[-1].contains("Abra as rampas"), "com as rampas em pé, ninguém sai (%s)" % _avisos[-1])
	await _apertar("rampas")
	await _quadros(240)
	await _apertar("trocar")
	_conferir(_carro.modelo == JATOBA and _p.carga.is_empty() and is_equal_approx(_p.mass, 9000.0) and is_equal_approx(_carro.mass, peso), "F volta ao Jatobá, com a areia")
	await _quadros(60)
	deitou = await _ir(_no_lugar(_p.modelo.traseira + 9.0), 6.0, true)
	_conferir(Carreta.embaixo_de(_carro) == null and _carro.global_basis.y.y > 0.99, "e ele desce de ré")

	# Solta do cavalo: ela se apoia nas rampas.
	_p.desengatar()
	_carro.teleportar(_atras(9.0)) # alinhado de novo
	await _quadros(240)
	var antes := _p.global_position
	deitou = await _ir(_no_lugar(6.0), 9.0)
	_medidas.append("solta, até %.1f°" % deitou)
	_conferir(deitou < 10.0 and _p.global_position.distance_to(antes) < 0.5, "solta do cavalo também dá para subir (inclinou %.1f graus, andou %.2f m)" % [deitou, _p.global_position.distance_to(antes)])
	await _quadros(120)
	_conferir(Carreta.embaixo_de(_carro) == _p and _p.global_basis.y.y > 0.995, "e ela fica nivelada com ele em cima")
	await _ir(_no_lugar(_p.modelo.traseira + 9.0), 6.0, true)

	# Os outros caminhões e um carro sobem e descem, com ela engatada.
	_p.engatar(_frota.veiculos[0], false)
	for id: String in ["imbuia_peroba", "imbuia_angico", "norrvik_alg", "tetsuyama_kame", "vetra_sabia"]:
		_carro.trocar_modelo(load("res://veiculos/dados/modelos/%s.tres" % id) as ModeloCarro)
		_carro.teleportar(_atras(9.0))
		await _quadros(120)
		await _ir(_no_lugar(6.2), 9.0)
		await _quadros(60)
		var z := (_p.global_transform.affine_inverse() * _carro.global_position).z
		_conferir(Carreta.embaixo_de(_carro) == _p and _carro.rodas_no_chao == 4 and z < 7.0, "%s sobe até o assoalho (%.1f m)" % [id, z])
		await _ir(_no_lugar(_p.modelo.traseira + 9.0), 6.0, true)
		_conferir(Carreta.embaixo_de(_carro) == null, "%s desce de ré" % id)
	_p.desengatar()
	_carro.trocar_modelo(JATOBA)
	_frota.devolver_implemento(_carro)
	_carro.teleportar(_atras(9.0))
	await _quadros(240)

	# Assistido: todo caminhão tem vaga, com as rodas no piso.
	var maior := 0.0
	for m: ModeloCarro in ModeloCarro.carregar_todos():
		var vaga: Variant = _p.vaga_livre(m, ModeloCarreta.Andar.BAIXO, 0.8)
		if vaga == null:
			_falhas.append("%s não acha vaga na prancha" % m.id())
			continue
		var v := vaga as Transform3D
		for z: float in [-m.eixo_dianteiro, m.eixo_traseiro]:
			var pe := v * Vector3(0, -0.8, z)
			_conferir(absf(pe.y - _p.modelo.altura_do_piso(ModeloCarreta.Andar.BAIXO, pe.z)) < 0.03, "%s: rodas no piso (%.2f m em z %.2f)" % [m.id(), pe.y, pe.z])
		maior = maxf(maior, (v * Vector3(0, 0, Carreta.corpo_do_modelo(m).y)).z)
	_conferir(maior < _p.modelo.traseira, "o mais comprido cabe com as rampas fechadas (até %.1f m)" % maior)
	Carreta.engate_assistido = true
	_p.engatar(_frota.veiculos[0], false)
	await _quadros(60)
	# A troca vem de fora da física do carro: o salto do Jatobá até a vaga não
	# pode virar movimento e arremessar o conjunto.
	_frota.trocar()
	var arranque := 0.0
	for i in 30:
		await get_tree().physics_frame
		arranque = maxf(arranque, _p.linear_velocity.length())
	_conferir(arranque < 2.0, "travar o caminhão não arremessa a prancha (%.1f m/s)" % arranque)
	_conferir(_carro.modelo == GRIZZLY and _p.carga.size() == 1, "no assistido, F atrás dela põe o Jatobá em cima (%s)" % _avisos[-1])
	Carreta.engate_assistido = false

	# Na cegonha, caminhão não trava.
	var cegonha: Carreta = _main.carretas[0]
	if _p.carga.size() == 1:
		var em_cima := _p.carga[0]["carro"] as Carro
		_conferir(not FrotaJogador._aceita(cegonha, em_cima) and FrotaJogador._aceita(_p, em_cima), "a cegonha continua só para carros")

	# Reabre: o Jatobá continua em cima, com a areia.
	_frota.gravar()
	_piloto = PilotoAlvo.new()
	_main.queue_free()
	await _quadros(4)
	await _abrir()
	await _quadros(120)
	var c := _p.carga[0]["carro"] as Carro if _p.carga.size() == 1 else null
	_conferir(c != null and c.modelo == JATOBA and absf(_p.mass - 9000.0 - peso) < 1.0, "ao reabrir, o Jatobá continua em cima, com a areia (%.0f kg)" % _p.mass)


## O cavalo alinhado com a prancha, com a quinta roda sob o pino-rei.
func _cavalo_sob_o_pino() -> Transform3D:
	var base := _p.global_basis.orthonormalized()
	var origem := _p.pino_rei() - base * GRIZZLY.quinta_roda
	origem.y = _p.global_position.y - 0.3
	return Transform3D(base, origem)


## Um veículo atrás dela, virado para ela.
func _atras(distancia: float) -> Transform3D:
	var ponto := _no_lugar(_p.modelo.traseira + distancia)
	ponto.y = _p.global_position.y - 0.2
	return Transform3D(_p.global_basis.orthonormalized(), ponto)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
