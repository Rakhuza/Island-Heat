extends Node
## Teste do tanque, do braço de enchimento e da descarga no posto
## (docs/carretas.md, etapa 4), no jogo inteiro e dirigindo: o Harlan Grizzly
## engata o tanque na vaga, dá a volta e para embaixo do braço; as tampas abrem,
## os braços descem e só então a gasolina entra, até as 25 t; saindo, as tampas
## fecham. Longe do posto a mangueira não liga. Ele entra na via de serviço,
## para na descarga, liga a mangueira e esvazia; saindo com ela ligada, ela é
## recolhida; e a via dá a volta inteira até a avenida. Também virado para o
## outro lado, com a carga no save e com a descarga do lado errado.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/tanque.tscn

const GRIZZLY := preload("res://veiculos/dados/modelos/harlan_grizzly.tres")
## Pontos no pátio (X, Z): da vaga ao braço de enchimento.
const ATE_O_BRACO: Array[Vector2] = [Vector2(36, 40), Vector2(43, 33), Vector2(44, 23), Vector2(37, 16), Vector2(25, 14), Vector2(-60, 14)]


## Segue os pontos devagar até a parada mandar.
class PilotoPontos extends ControladorPiloto:
	var pontos: Array[Vector3] = []
	## O ponto que ficou para trás: no último trecho, segue a linha dele ao fim.
	var de := Vector3.INF
	var km_h := 10.0
	var mexer := false
	var engatar := false

	func preencher(comando: ComandoPiloto, carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.rampas = mexer
		comando.engatar = engatar
		var v := carro.velocidade_kmh()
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
		print("TANQUE OK (%s)" % "; ".join(_medidas))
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
	await _abrir()
	var carro: Carro = _main.carro
	var t: Carreta = _main.carretas[3]
	var braco := _patio.braco
	var tampa := t.find_child("tampa_1", true, false) as Node3D
	_conferir(t.modelo.id() == "tanque" and t.rodas_no_chao == 6 and t.velocidade_kmh() < 0.5 and t.global_basis.y.y > 0.999, "o tanque espera na vaga, parado sobre os pés")
	_conferir(t.peso_carga == 0.0 and is_zero_approx(tampa.rotation.z), "vazio, com as tampas fechadas")

	# Engata e vai dirigindo até o braço de enchimento.
	carro.trocar_modelo(GRIZZLY)
	_por_na_frente(carro, t)
	await _quadros(120)
	_piloto.engatar = true
	await _quadros(3)
	_piloto.engatar = false
	_conferir(carro.carreta == t and _avisos[-1].contains("mangueira"), "o Grizzly engata o tanque (%s)" % _avisos[-1])
	var pontos: Array[Vector3] = []
	for p in ATE_O_BRACO:
		pontos.append(_patio.global_transform * Vector3(p.x, 0.0, p.y))
	var dobra := await _ir(t, pontos, braco.global_position, t.modelo.carga_base, "embaixo do braço")
	_conferir(dobra < 75.0, "a volta cabe no pátio sem fazer o L (%.0f graus)" % dobra)
	await _quadros(30)
	_conferir(_avisos[-1].begins_with("Abrindo as tampas") and t.peso_carga == 0.0, "parado, abre as tampas antes de encher (%s)" % _avisos[-1])
	await _quadros(120 * 2)
	_conferir(tampa.rotation.z < deg_to_rad(-100.0) and t.lona_livre(), "as tampas abrem")
	await _quadros(120 * 4)
	_conferir(braco.descidos == 1.0 and braco.carregando and t.peso_carga > 500.0 and t.peso_carga < 12000.0, "os braços descem e a gasolina entra aos poucos (%.0f kg)" % t.peso_carga)
	_conferir(_pior_mira(braco, t) < 0.15, "cada cano dentro da boca dele (a %.2f m do meio)" % _pior_mira(braco, t))
	await _quadros(120 * 17)
	_conferir(is_equal_approx(t.peso_carga, 25000.0) and is_equal_approx(t.mass, 32500.0) and not braco.carregando and braco.descidos == 0.0, "até as 25 t, e os braços sobem")
	_conferir(t.descrever_carga() == "25,0 t de gasolina" and _avisos[-1].begins_with("Tanque cheio"), "e avisa que encheu (%s)" % _avisos[-1])
	_conferir(_salvo().get("material", "") == "gasolina" and is_equal_approx(float(_salvo().get("peso_carga", 0.0)), 25000.0), "a carga está no save")

	# Longe do posto, a mangueira não liga; andando, as tampas fecham.
	await _apertar()
	_conferir(not t.bocas_abertas and _avisos[-1].contains("descarga de um posto"), "no pátio, a mangueira não liga")
	_piloto.pontos = [_patio.global_transform * Vector3(-60, 0, 14)]
	await _quadros(120 * 5)
	_piloto.pontos = []
	await _quadros(120 * 3)
	_conferir(is_zero_approx(tampa.rotation.z) and t.peso_carga == 25000.0, "andando, as tampas fecham, sem perder carga")

	# No posto: da avenida para a via de serviço, até a descarga.
	var via: Array = Trecho.VIA_SERVICO
	_por_na_avenida(carro, t)
	await _quadros(120 * 2)
	_conferir(carro.carreta == t, "chega à avenida com o tanque")
	pontos = [Vector3(66, 0, -97), Vector3(78, 0, -97.5), Vector3(84.5, 0, -106), Vector3(82.5, 0, -118), Vector3(82.5, 0, -160)]
	await _ir(t, pontos, _main.trecho.descarga_posto.global_position, t.modelo.engate_descarga, "na descarga")
	_conferir(t.no_descarregador, "os engates ficam ao alcance da mangueira")
	await _apertar()
	_conferir(t.bocas_abertas and _avisos[-1].begins_with("Ligando a mangueira"), "K liga a mangueira (%s)" % _avisos[-1])
	_conferir(t.peso_carga == 25000.0, "e nada desce antes de ela chegar")
	await _quadros(120 * 6)
	var mangueira := _mangueira()
	_conferir(t.mangueira_ligada() == 1.0 and mangueira.visible and mangueira.mesh != null, "a mangueira aparece")
	if mangueira.mesh == null:
		return
	var fim := _main.trecho.descarga_posto.to_local(t.global_transform * t.modelo.engate_descarga) as Vector3
	var caixa := mangueira.mesh.get_aabb().grow(0.02)
	_conferir(caixa.has_point(fim) and caixa.has_point(Vector3(0, DescargaPosto.ALTURA_BOCA, 0)) and caixa.position.y > -0.03, "da boca do posto ao engate, sem entrar no chão")
	_conferir(t.peso_carga > 14000.0 and t.peso_carga < 22000.0, "e a gasolina desce aos poucos (%.0f kg)" % t.peso_carga)

	# Sai com ela ligada: é recolhida, e o resto fica, também no save.
	pontos = [Vector3(82.5, 0, -144)]
	_piloto.de = Vector3.INF
	_piloto.pontos = pontos
	await _quadros(120 * 4)
	_conferir(not t.bocas_abertas and _avisos.any(func(a: String) -> bool: return a.begins_with("A mangueira foi recolhida")) and t.peso_carga > 12000.0, "saindo com ela ligada, é recolhida")
	var restante := t.peso_carga
	_conferir(absf(float(_salvo().get("peso_carga", 0.0)) - restante) < 1.0, "e o save fica com o que sobrou (%.0f kg)" % restante)
	_conferir(not mangueira.visible, "a mangueira some")

	# A via dá a volta na parada de caminhões e volta à avenida.
	pontos = []
	for i in range(3, via.size()):
		pontos.append(via[i])
	pontos.append(Vector3(30, 0, -98))
	pontos.append(Vector3(10, 0, -100))
	_piloto.pontos = pontos
	var maior := 0.0
	var caiu := false
	for i in 120 * 90:
		await get_tree().physics_frame
		maior = maxf(maior, t.angulo_articulacao())
		caiu = caiu or t.global_basis.y.y < 0.97
		if carro.global_position.distance_to(Vector3(20, 0, -100)) < 8.0:
			break
	_piloto.pontos = []
	await _quadros(120 * 3)
	_medidas.append("volta pela via de serviço: dobra até %.0f°" % maior)
	_conferir(carro.global_position.distance_to(Vector3(20, 0, -100)) < 14.0 and not caiu and maior < 75.0, "a via de serviço volta à avenida (parou em %s, dobra %.0f graus)" % [carro.global_position, maior])

	# Reabre o jogo, com o tanque solto: a gasolina que sobrou está lá.
	t.desengatar()
	_main.queue_free()
	await _quadros(4)
	await _abrir()
	t = _main.carretas[3]
	_conferir(absf(t.peso_carga - restante) < 1.0 and t.material_carga == "gasolina", "ao reabrir, a carga continua (%.0f kg)" % t.peso_carga)

	# Solto na via, do lado errado (para o sul) não alcança; do certo, esvazia.
	_por_na_via(t, 180.0)
	await _quadros(30)
	_conferir(not t.no_descarregador and t.usar_bocas().contains("lado direito"), "com o lado errado para a descarga, a mangueira não liga")
	_por_na_via(t, 0.0)
	await _quadros(30)
	_conferir(t.usar_bocas().begins_with("Ligando"), "com o lado certo, liga")
	await _quadros(120 * 20)
	_conferir(t.peso_carga == 0.0 and t.material_carga == "" and not t.bocas_abertas and is_equal_approx(t.mass, 7500.0), "até esvaziar (%.0f kg)" % t.peso_carga)
	_conferir(_avisos[-1] == "Tanque vazio. Pode sair." and not _mangueira().visible, "avisa e recolhe a mangueira")
	_conferir(t.usar_bocas() == "O tanque está vazio.", "vazio, não liga de novo")

	# Embaixo do braço virado para leste, e torto.
	carro = _main.carro
	braco = _patio.braco
	carro.trocar_modelo(GRIZZLY)
	_por_no_braco(t, -90.0)
	_por_na_frente(carro, t)
	await _quadros(60)
	t.engatar(carro, true)
	await _quadros(120 * 6)
	_conferir(t.peso_carga > 500.0 and _pior_mira(braco, t) < 0.15, "virado para leste também enche, cada cano na sua boca (%.0f kg)" % t.peso_carga)
	_piloto.pontos = [_patio.global_transform * Vector3(60, 0, 14)]
	await _quadros(120 * 5)
	_conferir(braco.descidos == 0.0 and t.peso_carga < 20000.0 and absf(float(_salvo().get("peso_carga", 0.0)) - t.peso_carga) < 1.0, "saindo pela metade, os braços sobem e o save fica com o que entrou")


func _salvo() -> Dictionary:
	return Salvamento.ler("carretas").get("lista", [])[3]


func _mangueira() -> MeshInstance3D:
	return _main.trecho.descarga_posto.get_child(0) as MeshInstance3D


## A maior distância, no plano, entre a ponta de um cano e a boca dele.
func _pior_mira(braco: BracoEnchimento, t: Carreta) -> float:
	var pior := 0.0
	for cano in braco._canos:
		var ponta := cano.global_transform * Vector3(0, -0.5, 0)
		var melhor := INF
		for b in t.modelo.tampas:
			var boca := t.global_transform * b
			var d := Vector2(boca.x - ponta.x, boca.z - ponta.z).length() + (0.0 if ponta.y < boca.y + 0.02 else 1.0)
			melhor = minf(melhor, d)
		pior = maxf(pior, melhor)
	return pior


func _por_na_frente(carro: Carro, t: Carreta) -> void:
	var x := Transform3D(t.global_basis.orthonormalized(), t.pino_rei() - t.global_basis * GRIZZLY.quinta_roda)
	x.origin.y = t.global_position.y - 0.47
	carro.teleportar(x)


func _por_no_braco(t: Carreta, graus: float) -> void:
	var base := _patio.global_basis * Basis(Vector3.UP, deg_to_rad(graus))
	t.teleportar(Transform3D(base, _patio.braco.global_position + Vector3(0, 1.32, 0) - base * Vector3(0, 0, t.modelo.carga_base.z)))


## Solto na via de serviço, com os engates na linha da descarga.
func _por_na_via(t: Carreta, graus: float) -> void:
	var base := Basis(Vector3.UP, deg_to_rad(graus))
	var p := Vector3(82.5, 1.42, Trecho.DESCARGA_POSTO.z) - base * Vector3(0, 0, t.modelo.engate_descarga.z)
	t.teleportar(Transform3D(base, p))


## O conjunto na avenida do trevo, vindo da cidade para leste.
func _por_na_avenida(carro: Carro, t: Carreta) -> void:
	t.desengatar()
	var base := Basis(Vector3.UP, deg_to_rad(-90.0))
	t.teleportar(Transform3D(base, Vector3(40, 1.4, -98)))
	var x := Transform3D(base, Vector3(40, 0.95, -98) - base * Vector3(GRIZZLY.quinta_roda.x, 0, GRIZZLY.quinta_roda.z))
	carro.teleportar(x)
	_piloto.pontos = []
	await _quadros(10)
	t.engatar(carro, true)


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
		dobra = maxf(dobra, t.angulo_articulacao())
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
