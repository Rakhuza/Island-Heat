extends Node
## Teste do bitrem tanque (docs/carretas.md, etapa 8), no jogo inteiro e
## dirigindo: o Harlan Grizzly forma o bitrem de ré no terminal e vai até o braço
## de enchimento; com o meio dele no meio da pista, os quatro braços descem nas
## quatro bocas e os dois tanques enchem juntos, até as 38 t. No posto, com os
## engates da frente na linha azul, K liga as duas mangueiras; saindo com elas
## ligadas, são recolhidas; com só um ao alcance, liga só a dele. A via de serviço
## dá a volta inteira. O save guarda o conjunto e a carga. O da frente sozinho,
## com o Kabuto, enche com dois braços.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/bitrem_tanque.tscn

const GRIZZLY := preload("res://veiculos/dados/modelos/harlan_grizzly.tres")
const KABUTO := preload("res://veiculos/dados/modelos/tetsuyama_kabuto.tres")
## Pontos no pátio (X, Z): da vaga ao braço de enchimento.
const ATE_O_BRACO: Array[Vector2] = [Vector2(24, -67), Vector2(38, -66), Vector2(48, -60), Vector2(52, -49), Vector2(52, -8), Vector2(49, 5), Vector2(40, 12.5), Vector2(28, 14), Vector2(-60, 14)]
## O meio das quatro bocas de cima, no corpo da carreta da frente.
const MEIO_DAS_BOCAS := Vector3(0, 0.2, 6.01)


## Segue os pontos devagar até a parada mandar.
class PilotoPontos extends ControladorPiloto:
	var pontos: Array[Vector3] = []
	## O ponto que ficou para trás: no último trecho, segue a linha dele ao fim.
	var de := Vector3.INF
	var km_h := 10.0
	var mexer := false
	var engatar := false
	var re := false

	func preencher(comando: ComandoPiloto, carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.rampas = mexer
		comando.engatar = engatar
		var v := carro.velocidade_kmh()
		if re:
			# Ré reta e devagar (parado, o freio engata a ré).
			comando.frear = clampf((4.0 - absf(v)) * 0.4, 0.0, 1.0)
			return
		if pontos.is_empty():
			comando.frear = 0.6 if v > 1.5 else 0.0
			comando.freio_de_mao = v <= 1.5
			return
		var local := carro.global_transform.affine_inverse() * pontos[0]
		if pontos.size() > 1 and Vector2(local.x, local.z).length() < 6.0:
			de = pontos.pop_front()
			return
		if pontos.size() == 1 and de != Vector3.INF:
			var rumo := (pontos[0] - de).normalized()
			local = carro.global_transform.affine_inverse() * (de + rumo * ((carro.global_position - de).dot(rumo) + 12.0))
		comando.direcao = clampf(atan2(local.x, -local.z) * 2.5, -1.0, 1.0)
		if v < km_h:
			comando.acelerar = 0.5
		elif v > km_h + 3.0:
			comando.frear = 0.3


var _main: Node
var _piloto: PilotoPontos
var _patio: PatioCargas
var _falhas: Array[String] = []
var _medidas: Array[String] = []
var _avisos: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	Carreta.engate_assistido = false
	Eventos.aviso.connect(func(texto: String) -> void: _avisos.append(texto))
	await _rodar()
	if _falhas.is_empty():
		print("BITREM TANQUE OK (%s)" % "; ".join(_medidas))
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
	_patio = _main.trecho.patio_cargas
	_piloto = PilotoPontos.new()
	_main.carro.definir_controlador(_piloto)
	await _quadros(60)


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _rodar() -> void:
	# Um save de antes do bitrem tanque.
	Salvamento.gravar("carretas", {"lista": [{"modelo": "cegonha", "posicao": [-60.0, 1.32, 230.0], "angulo": 0.0, "rampas": 0}]})
	await _abrir()
	var carro: Carro = _main.carro
	var braco := _patio.braco
	var f := _carreta("bitrem_tanque_dianteira")
	var t := _carreta("bitrem_tanque_traseira")
	_conferir(f != null and t != null and f.rodas_no_chao == 4 and t.rodas_no_chao == 4, "o save antigo ganha os dois, parados sobre os pés")

	# Forma o bitrem de ré.
	carro.trocar_modelo(GRIZZLY)
	_por_na_frente(carro, f)
	await _quadros(120)
	await _engatar()
	_conferir(carro.carreta == f and f.segunda == null and _avisos[-1].contains("mangueira"), "T engata o da frente (%s)" % _avisos[-1])
	_piloto.re = true
	for i in 120 * 20:
		await get_tree().physics_frame
		var d := f.global_transform * f.modelo.quinta_roda - t.pino_rei()
		if Vector2(d.x, d.z).length() < 0.25:
			break
	_piloto.re = false
	await _quadros(120)
	await _engatar()
	_conferir(f.segunda == t, "de ré até o segundo, T forma o bitrem (%s)" % _avisos[-1])
	if f.segunda != t:
		return

	# Até o braço de enchimento; os dois enchem juntos.
	var pontos: Array[Vector3] = []
	for p in ATE_O_BRACO:
		pontos.append(_patio.global_transform * Vector3(p.x, 0.0, p.y))
	var dobra := await _ir(f, pontos, braco.global_position, MEIO_DAS_BOCAS, "embaixo do braço")
	_medidas.append("dobra até %.0f°" % dobra)
	_conferir(dobra < 75.0, "a volta cabe no pátio sem fazer o L (%.0f graus)" % dobra)
	await _quadros(120 * 6)
	_conferir(f.lona_livre() and t.lona_livre() and braco.descidos == 1.0 and braco._em_uso.count(true) == 4, "as tampas dos dois abrem e os quatro braços descem")
	_conferir(_pior_mira(braco, [f, t]) < 0.15, "cada cano dentro da boca dele (a %.2f m do meio)" % _pior_mira(braco, [f, t]))
	_conferir(f.peso_carga > 500.0 and t.peso_carga > 500.0, "e os dois enchem juntos (%.0f e %.0f kg)" % [f.peso_carga, t.peso_carga])
	await _quadros(120 * 18)
	_conferir(is_equal_approx(f.peso_carga, 17000.0) and is_equal_approx(t.peso_carga, 21000.0) and braco.descidos == 0.0, "até 17 e 21 t, e os braços sobem (%.0f e %.0f kg)" % [f.peso_carga, t.peso_carga])
	_conferir(_avisos[-1].begins_with("Bitrem cheio: 38,0 t de gasolina") and is_equal_approx(f.massa_do_conjunto(), 49000.0), "e avisa que o bitrem encheu (%s)" % _avisos[-1])
	await _apertar()
	_conferir(not f.bocas_abertas and not t.bocas_abertas and _avisos[-1].contains("linha azul"), "no pátio, as mangueiras não ligam (%s)" % _avisos[-1])

	# No posto: os engates do da frente na linha azul, e as duas mangueiras.
	await _por_na_avenida(carro, f, t)
	_conferir(carro.carreta == f and f.segunda == t, "chega à avenida com os dois")
	var posto: DescargaPosto = _main.trecho.descarga_posto
	var linha := posto.to_global(Vector3(0, 0, DescargaPosto.LINHA_BITREM))
	pontos = [Vector3(66, 0, -97), Vector3(78, 0, -97.5), Vector3(84.5, 0, -106), Vector3(82.5, 0, -118), Vector3(82.5, 0, -160)]
	dobra = await _ir(f, pontos, linha, f.modelo.engate_descarga, "na descarga")
	_conferir(f.no_descarregador and t.no_descarregador, "os engates dos dois ficam ao alcance")
	await _apertar()
	_conferir(f.bocas_abertas and t.bocas_abertas and _avisos[-1].begins_with("Ligando as duas mangueiras"), "K liga as duas (%s)" % _avisos[-1])
	await _quadros(120 * 6)
	for k in 2:
		var c: Carreta = [t, f][k]
		var s: DescargaPosto.Saida = posto._saidas[k]
		_conferir(s.mangueira.visible and s.mangueira.mesh != null and s.ligada == c, "a mangueira do tanque %s aparece" % ["de trás", "da frente"][k])
		if s.mangueira.mesh == null:
			return
		var caixa := s.mangueira.mesh.get_aabb().grow(0.02)
		var fim := s.mangueira.to_local(c.global_transform * c.modelo.engate_descarga)
		_conferir(caixa.has_point(fim) and caixa.has_point(Vector3(0, DescargaPosto.ALTURA_BOCA, 0)) and caixa.position.y > -0.03, "e vai da boca do posto ao engate, sem entrar no chão")
	_conferir(f.peso_carga < 14000.0 and t.peso_carga < 17000.0 and f.peso_carga > 8000.0, "e os dois esvaziam juntos (%.0f e %.0f kg)" % [f.peso_carga, t.peso_carga])

	# Sai com elas ligadas, dá a volta pela via de serviço e volta à avenida.
	_piloto.de = Vector3.INF
	_piloto.pontos = [Vector3(82.5, 0, -144)]
	await _quadros(120 * 5)
	_conferir(not f.bocas_abertas and not t.bocas_abertas and f.peso_carga > 6000.0 and not posto._saidas[0].mangueira.visible and not posto._saidas[1].mangueira.visible, "saindo com elas ligadas, são recolhidas")
	var sobrou := f.peso_carga + t.peso_carga
	pontos = []
	for i in range(3, Trecho.VIA_SERVICO.size()):
		pontos.append(Trecho.VIA_SERVICO[i])
	pontos.append(Vector3(30, 0, -98))
	pontos.append(Vector3(10, 0, -100))
	_piloto.pontos = pontos
	var maior := 0.0
	var caiu := false
	for i in 120 * 90:
		await get_tree().physics_frame
		maior = maxf(maior, f.articulacao_maxima())
		caiu = caiu or f.global_basis.y.y < 0.97 or t.global_basis.y.y < 0.97
		if carro.global_position.distance_to(Vector3(20, 0, -100)) < 8.0:
			break
	_piloto.pontos = []
	await _quadros(120 * 3)
	_medidas.append("volta pela via de serviço: dobra até %.0f°" % maior)
	_conferir(carro.global_position.distance_to(Vector3(20, 0, -100)) < 14.0 and not caiu and maior < 75.0, "a via de serviço volta à avenida (parou em %s, dobra %.0f graus)" % [carro.global_position, maior])

	# Reabre o jogo: o bitrem continua formado, com a gasolina que sobrou.
	f.desengatar()
	await _quadros(4)
	_main.queue_free()
	await _quadros(4)
	await _abrir()
	carro = _main.carro
	braco = _patio.braco
	posto = _main.trecho.descarga_posto
	f = _carreta("bitrem_tanque_dianteira")
	t = _carreta("bitrem_tanque_traseira")
	_conferir(f.segunda == t and absf(f.peso_carga + t.peso_carga - sobrou) < 2.0, "ao reabrir, o bitrem continua formado e com a carga (%.0f kg)" % (f.peso_carga + t.peso_carga))

	# 3 m à frente da linha, só a de trás alcança; na linha, esvazia o resto.
	t.desengatar()
	await _por_na_via(f, t, linha, 3.0)
	_conferir(not f.no_descarregador and t.no_descarregador and f.usar_bocas_do_conjunto().begins_with("Ligando só a mangueira do tanque de trás"), "passando da linha, só a de trás alcança")
	await _quadros(120 * 16)
	_conferir(t.peso_carga == 0.0 and f.peso_carga > 6000.0 and _avisos[-1] == "Tanque vazio. Pode sair.", "e só ela esvazia (%s)" % _avisos[-1])
	t.desengatar()
	await _por_na_via(f, t, linha, 0.0)
	f.usar_bocas_do_conjunto()
	await _quadros(120 * 16)
	_conferir(f.peso_carga == 0.0 and _avisos[-1] == "Bitrem vazio. Pode sair.", "na linha, o da frente esvazia também (%s)" % _avisos[-1])

	# O Kabuto com o da frente sozinho: os dois braços do meio.
	t.desengatar()
	t.teleportar(_patio.vaga("bitrem_tanque_traseira"))
	var base := _patio.global_basis * Basis(Vector3.UP, deg_to_rad(-90.0))
	f.teleportar(Transform3D(base, braco.global_position + Vector3(0, 1.32, 0) - base * Vector3(0, 0, f.modelo.carga_base.z)))
	carro.trocar_modelo(KABUTO)
	await _quadros(4)
	_por_na_frente(carro, f)
	await _quadros(60)
	f.engatar(carro, true)
	await _quadros(120 * 6)
	_conferir(braco._em_uso == ([false, true, true, false] as Array[bool]) and braco.descidos == 1.0 and f.peso_carga > 500.0, "sozinho, o da frente enche com os dois braços do meio (%.0f kg)" % f.peso_carga)
	await _quadros(120 * 16)
	_conferir(is_equal_approx(f.peso_carga, 17000.0) and _avisos[-1].begins_with("Tanque cheio: 17,0 t"), "até as 17 t (%s)" % _avisos[-1])


func _carreta(id: String) -> Carreta:
	for c: Carreta in _main.carretas:
		if c.modelo.id() == id:
			return c
	return null


## A maior distância, no plano, entre a ponta de um cano em uso e a boca dele.
func _pior_mira(braco: BracoEnchimento, tanques: Array[Carreta]) -> float:
	var pior := 0.0
	for i in braco._canos.size():
		if not braco._em_uso[i]:
			continue
		var ponta := braco._canos[i].global_transform * Vector3(0, -0.5, 0)
		var melhor := INF
		for t in tanques:
			for b in t.modelo.tampas:
				var boca := t.global_transform * b
				melhor = minf(melhor, Vector2(boca.x - ponta.x, boca.z - ponta.z).length() + (0.0 if ponta.y < boca.y + 0.02 else 1.0))
		pior = maxf(pior, melhor)
	return pior


func _por_na_frente(carro: Carro, t: Carreta) -> void:
	var b := t.global_basis.orthonormalized()
	var o := t.pino_rei() - b * carro.modelo.quinta_roda
	o.y = t.global_position.y - 0.47
	carro.teleportar(Transform3D(b, o))


## Os dois soltos do cavalo na via de serviço, com os engates do da frente
## `passou` metros depois da linha azul.
func _por_na_via(f: Carreta, t: Carreta, linha: Vector3, passou: float) -> void:
	var p := Vector3(82.5, 1.42, linha.z - passou - f.modelo.engate_descarga.z)
	f.teleportar(Transform3D(Basis.IDENTITY, p))
	t.teleportar(Transform3D(Basis.IDENTITY, p + f.modelo.quinta_roda))
	await _quadros(30)
	t.engatar_na_carreta(f, true)
	await _quadros(60)


## O conjunto na avenida do trevo, vindo da cidade para leste.
func _por_na_avenida(carro: Carro, f: Carreta, t: Carreta) -> void:
	t.desengatar()
	f.desengatar()
	var base := Basis(Vector3.UP, deg_to_rad(-90.0))
	f.teleportar(Transform3D(base, Vector3(40, 1.4, -98)))
	t.teleportar(Transform3D(base, Vector3(40, 1.4, -98) + base * f.modelo.quinta_roda))
	carro.teleportar(Transform3D(base, Vector3(40, 0.95, -98) - base * Vector3(GRIZZLY.quinta_roda.x, 0, GRIZZLY.quinta_roda.z)))
	_piloto.pontos = []
	await _quadros(10)
	t.engatar_na_carreta(f, true)
	f.engatar(carro, true)
	await _quadros(120 * 2)


func _engatar() -> void:
	_piloto.engatar = true
	await _quadros(3)
	_piloto.engatar = false
	await _quadros(2)


## Segue os pontos e para com o ponto `local` da carreta em `alvo`, medido ao
## longo do último trecho. Devolve a maior dobra.
func _ir(t: Carreta, pontos: Array[Vector3], alvo: Vector3, local: Vector3, onde: String) -> float:
	var rumo := (pontos[-1] - pontos[-2])
	rumo = Vector3(rumo.x, 0, rumo.z).normalized()
	_piloto.de = Vector3.INF
	_piloto.pontos = pontos.duplicate()
	var dobra := 0.0
	var chegou := false
	for i in 120 * 90:
		await get_tree().physics_frame
		dobra = maxf(dobra, t.articulacao_maxima())
		var falta := (alvo - t.global_transform * local).dot(rumo)
		if _piloto.pontos.size() == 1:
			_piloto.km_h = 6.0
			if falta < 0.7 and falta > -0.5:
				chegou = true
				break
	_piloto.km_h = 10.0
	_piloto.pontos = []
	await _quadros(120 * 2)
	var d := t.global_transform * local - alvo
	var ao_longo := d.dot(rumo)
	var de_lado := d.dot(rumo.cross(Vector3.UP))
	_medidas.append("%s: %.1f m ao longo, %.1f m de lado" % [onde, ao_longo, de_lado])
	_conferir(chegou and t.global_basis.y.y > 0.99, "chega %s dirigindo (%.1f m ao longo, %.1f m de lado; caminhão em %s)" % [onde, ao_longo, de_lado, _main.carro.global_position])
	return dobra


func _apertar() -> void:
	_piloto.mexer = true
	await _quadros(3)
	_piloto.mexer = false
	await _quadros(2)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
