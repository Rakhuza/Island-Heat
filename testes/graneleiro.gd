extends Node
## Teste do graneleiro e do pátio de cargas (docs/carretas.md, etapa 2), no
## jogo inteiro e dirigindo: um save de antes dele ganha o graneleiro no pátio;
## o Harlan Grizzly o engata, dá a volta e para embaixo da tulha; a lona
## enrola e ele enche de soja até as 26 t; andando, a lona fecha; as bocas do
## fundo não abrem fora da moega; ele dá a volta pelo fundo do pátio, para na
## moega, abre as bocas e esvazia; saindo com elas abertas, elas fecham. A
## carga fica no save.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/graneleiro.tscn

const GRIZZLY := preload("res://veiculos/dados/modelos/harlan_grizzly.tres")
## Pontos no pátio (X, Z): da vaga à tulha e da tulha à moega.
const ATE_A_TULHA: Array[Vector2] = [Vector2(27, 24), Vector2(36, 12), Vector2(38, -6), Vector2(34, -22), Vector2(24, -30), Vector2(12, -32), Vector2(-60, -32)]
const ATE_A_MOEGA: Array[Vector2] = [Vector2(-26, -32), Vector2(-36, -26), Vector2(-39, -15), Vector2(-35, -4), Vector2(-25, 1.5), Vector2(-12, 2), Vector2(60, 2)]


## Segue os pontos devagar até a parada mandar.
class PilotoPatio extends ControladorPiloto:
	var pontos: Array[Vector3] = []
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
			pontos.remove_at(0)
			return
		# Numa reta (o último ponto, longe), mira a linha, não o ponto.
		comando.direcao = clampf(atan2(local.x, -local.z) * 2.5, -1.0, 1.0)
		if v < km_h:
			comando.acelerar = 0.5
		elif v > km_h + 3.0:
			comando.frear = 0.3


var _main: Node
var _piloto: PilotoPatio
var _falhas: Array[String] = []
var _medidas: Array[String] = []
var _avisos: Array[String] = []
var _max_dobra := 0.0


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	Carreta.engate_assistido = false
	Eventos.aviso.connect(func(texto: String) -> void: _avisos.append(texto))
	await _rodar()
	if _falhas.is_empty():
		print("GRANELEIRO OK (%s)" % "; ".join(_medidas))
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
	_piloto = PilotoPatio.new()
	_main.carro.definir_controlador(_piloto)
	await _quadros(60)


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _rodar() -> void:
	# Um save de antes do graneleiro, com a cegonha noutro lugar.
	Salvamento.gravar("carretas", {"lista": [{"modelo": "cegonha", "posicao": [-60.0, 1.32, 230.0], "angulo": 0.0, "rampas": 0}]})
	await _abrir()
	var carro: Carro = _main.carro
	var patio: PatioCargas = _main.trecho.patio_cargas
	var g: Carreta = _main.carretas[1]
	_conferir(_main.carretas.size() == 15 and g.modelo.id() == "graneleiro" and _main.carretas[0].global_position.z > 100.0, "o save antigo fica como estava e ganha o graneleiro")
	_conferir(g.rodas_no_chao == 6 and g.velocidade_kmh() < 0.5 and g.global_basis.y.y > 0.999, "ele espera na vaga, parado sobre os pés")
	_conferir(g.peso_carga == 0.0 and g.descrever_carga() == "", "vazio")

	# Engata e vai dirigindo até a tulha.
	carro.trocar_modelo(GRIZZLY)
	var t := Transform3D(g.global_basis, g.pino_rei() - g.global_basis * GRIZZLY.quinta_roda)
	t.origin.y = patio.global_position.y + 0.85
	carro.teleportar(t)
	await _quadros(120)
	_piloto.engatar = true
	await _quadros(3)
	_piloto.engatar = false
	_conferir(carro.carreta == g, "o Grizzly engata o graneleiro")
	await _ir(patio, g, ATE_A_TULHA, patio.tulha, g.modelo.carga_base, "embaixo da tulha")
	await _quadros(60)
	_conferir(_avisos.any(func(a: String) -> bool: return a.begins_with("Enrolando a lona")), "parado na tulha, a lona enrola")
	await _quadros(120 * 4)
	_conferir(g.peso_carga > 1000.0 and g.peso_carga < 10000.0 and patio.carregando == "soja", "e enche aos poucos (%.0f kg)" % g.peso_carga)
	await _quadros(120 * 14)
	_conferir(is_equal_approx(g.peso_carga, 26000.0) and patio.carregando == "", "até as 26 t (%.0f kg), e as bicas fecham" % g.peso_carga)
	_conferir(g.descrever_carga() == "26,0 t de soja" and is_equal_approx(g.mass, 33500.0), "de soja, com 33,5 t no total")
	var lona := g.find_child("lona", true, false) as Node3D
	var rolo := g.find_child("lona_enrolada", true, false) as Node3D
	var graos := g.find_child("carga", true, false) as Node3D
	_conferir(rolo.visible and not lona.visible and graos.visible and graos.position.y > 1.4, "a lona fica enrolada e os grãos aparecem em cima (%.2f m)" % graos.position.y)
	var salvo: Array = Salvamento.ler("carretas").get("lista", [])
	_conferir(salvo[1].get("material", "") == "soja" and is_equal_approx(float(salvo[1].get("peso_carga", 0.0)), 26000.0), "a carga está no save")

	# Fora da moega, as bocas não abrem.
	await _apertar()
	_conferir(not g.bocas_abertas and _avisos[-1].contains("moega"), "fora da moega, as bocas não abrem")

	# Dá a volta pelo fundo do pátio até a moega.
	await _ir(patio, g, ATE_A_MOEGA, patio.moega, Vector3(0, 0, 4.625), "na moega")
	_conferir(lona.visible and not rolo.visible, "andando, a lona fechou")
	_conferir(_max_dobra < 75.0, "a volta cabe no pátio sem fazer o L (%.0f graus)" % _max_dobra)
	_medidas.append("maior dobra na volta: %.0f°" % _max_dobra)
	_conferir(g.peso_carga == 26000.0, "sem perder carga")
	await _quadros(60)
	_conferir(g.no_descarregador, "as bocas param em cima da grade")
	await _apertar()
	_conferir(g.bocas_abertas, "K abre as bocas (%s)" % _avisos[-1])
	await _quadros(120 * 5)
	var restante := g.peso_carga
	_conferir(restante > 14000.0 and restante < 20000.0, "a carga escoa aos poucos (%.0f kg)" % restante)

	# Sai com elas abertas: fecham.
	_piloto.pontos = [patio.global_transform * Vector3(60, 0, 2)]
	await _quadros(120 * 3)
	_piloto.pontos = []
	await _quadros(120 * 2)
	_conferir(not g.bocas_abertas and g.peso_carga > 12000.0, "saindo com as bocas abertas, elas fecham")
	var sobrou := g.peso_carga

	# Reabre o jogo: a soja que sobrou está lá.
	g.desengatar()
	_main.queue_free()
	await _quadros(4)
	await _abrir()
	g = _main.carretas[1]
	_conferir(absf(g.peso_carga - sobrou) < 1.0 and g.material_carga == "soja", "ao reabrir, a carga continua (%.0f kg)" % g.peso_carga)
	patio = _main.trecho.patio_cargas
	var b := g.global_basis.orthonormalized()
	g.teleportar(Transform3D(b, patio.moega + Vector3(0, 1.32, 0) - b * Vector3(0, 0, 4.625)))
	await _quadros(60)
	_conferir(g.usar_bocas().begins_with("Descarregando"), "na moega, descarrega o resto")
	await _quadros(120 * 14)
	_conferir(g.peso_carga == 0.0 and g.material_carga == "" and not g.bocas_abertas and is_equal_approx(g.mass, 7500.0), "até esvaziar, e as bocas fecham")
	_conferir(not (g.find_child("carga", true, false) as Node3D).visible, "os grãos somem")

	# Sai da tulha pela metade: o save fica com o que entrou.
	carro = _main.carro
	carro.trocar_modelo(GRIZZLY)
	g.teleportar(Transform3D(b, patio.tulha + Vector3(0, 1.32, 0) - b * Vector3(0, 0, g.modelo.carga_base.z)))
	var atras := Transform3D(b, g.global_position - b * GRIZZLY.quinta_roda)
	atras.origin.y = patio.global_position.y + 0.85
	carro.teleportar(atras)
	await _quadros(60)
	g.engatar(carro, true)
	await _quadros(120 * 7)
	_piloto.pontos = [patio.global_transform * Vector3(70, 0, -32)]
	await _quadros(120 * 6)
	salvo = Salvamento.ler("carretas").get("lista", [])
	_conferir(g.peso_carga > 3000.0 and g.peso_carga < 23000.0 and absf(float(salvo[1].get("peso_carga", 0.0)) - g.peso_carga) < 1.0,
		"saindo da tulha pela metade, a carga vai para o save (%.0f kg, salvo %.0f)" % [g.peso_carga, float(salvo[1].get("peso_carga", 0.0))])


## Segue os pontos e para com o ponto `local` da carreta no lugar `alvo`.
func _ir(patio: PatioCargas, g: Carreta, pontos: Array[Vector2], alvo: Vector3, local: Vector3, onde: String) -> void:
	_piloto.pontos.clear()
	for p in pontos:
		_piloto.pontos.append(patio.global_transform * Vector3(p.x, 0.0, p.y))
	var chegou := false
	for i in 120 * 90:
		await get_tree().physics_frame
		_max_dobra = maxf(_max_dobra, g.angulo_articulacao())
		var d := patio.global_basis.inverse() * (g.global_transform * local - alvo)
		if _piloto.pontos.size() == 1:
			_piloto.km_h = 6.0
			# Só para no sentido em que entra na pista, já perto do meio.
			if absf(d.z) < 2.0 and absf(d.x) < 0.5:
				chegou = true
				break
	_piloto.km_h = 10.0
	_piloto.pontos.clear()
	await _quadros(120 * 2)
	var d := patio.global_basis.inverse() * (g.global_transform * local - alvo)
	_medidas.append("%s: %.1f m ao longo, %.1f m de lado" % [onde, d.x, d.z])
	_conferir(chegou and g.global_basis.y.y > 0.99, "chega %s dirigindo (a %.1f m ao longo e %.1f m de lado; caminhão em %s)" % [onde, d.x, d.z, patio.to_local(_main.carro.global_position)])


func _apertar() -> void:
	_piloto.mexer = true
	await _quadros(3)
	_piloto.mexer = false
	await _quadros(2)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
