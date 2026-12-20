extends Node
## Teste do bitrem graneleiro (docs/carretas.md, etapa 8), no jogo inteiro e
## dirigindo: um save de antes dele ganha as duas carretas no terminal; o Harlan
## Grizzly engata a da frente, dá ré até a de trás e T forma o bitrem; ele dá a
## volta, para com o meio do conjunto embaixo da tulha, e as duas enchem juntas
## até as 38 t, só com as bicas que estão em cima de uma caixa; na moega, K abre
## as duas bocas e esvazia tudo. O save guarda o conjunto e a carga. Um cavalo
## 4x2 não puxa as duas, mas leva a da frente sozinha, e a tulha a enche.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/bitrem.tscn

const GRIZZLY := preload("res://veiculos/dados/modelos/harlan_grizzly.tres")
const KABUTO := preload("res://veiculos/dados/modelos/tetsuyama_kabuto.tres")
## Pontos no pátio (X, Z): da vaga à tulha e da tulha à moega.
const ATE_A_TULHA: Array[Vector2] = [Vector2(24, -60), Vector2(38, -59), Vector2(48, -54), Vector2(52, -46), Vector2(48, -37), Vector2(38, -32.5), Vector2(24, -32), Vector2(-60, -32)]
const ATE_A_MOEGA: Array[Vector2] = [Vector2(-26, -32), Vector2(-36, -27), Vector2(-40, -16), Vector2(-36, -4), Vector2(-25, 1.5), Vector2(-12, 2), Vector2(70, 2)]
## O meio do conjunto, no corpo da carreta da frente: o das caixas e o das bocas.
const MEIO_DAS_CAIXAS := Vector3(0, 0.26, 6.2)
const MEIO_DAS_BOCAS := Vector3(0, -0.4, 6.225)

## Segue os pontos devagar até a parada mandar.
class PilotoPatio extends ControladorPiloto:
	var pontos: Array[Vector3] = []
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
		print("BITREM OK (%s)" % "; ".join(_medidas))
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
	# Um save de antes do bitrem.
	Salvamento.gravar("carretas", {"lista": [{"modelo": "cegonha", "posicao": [-60.0, 1.32, 230.0], "angulo": 0.0, "rampas": 0}]})
	await _abrir()
	var carro: Carro = _main.carro
	var patio: PatioCargas = _main.trecho.patio_cargas
	var f: Carreta = _carreta("bitrem_graneleiro_dianteira")
	var t: Carreta = _carreta("bitrem_graneleiro_traseira")
	_conferir(f != null and t != null and f.rodas_no_chao == 4 and t.rodas_no_chao == 4, "o save antigo ganha as duas, paradas sobre os pés")

	# Engata a da frente, dá ré até a de trás e T forma o bitrem.
	carro.trocar_modelo(GRIZZLY)
	_por_na_frente(carro, f, patio)
	await _quadros(120)
	await _apertar_engate()
	_conferir(carro.carreta == f and f.segunda == null, "T engata a da frente")
	_piloto.re = true
	for i in 120 * 20:
		await get_tree().physics_frame
		var d := f.global_transform * f.modelo.quinta_roda - t.pino_rei()
		if Vector2(d.x, d.z).length() < 0.25:
			break
	_piloto.re = false
	await _quadros(120)
	await _apertar_engate()
	_conferir(f.segunda == t, "de ré até a segunda, T forma o bitrem (%s)" % _avisos[-1])
	if f.segunda != t:
		return

	# A volta até a tulha; as duas enchem juntas.
	await _ir(patio, f, ATE_A_TULHA, patio.tulha, MEIO_DAS_CAIXAS, "embaixo da tulha")
	_medidas.append("maior dobra até a tulha: %.0f°" % _max_dobra)
	_max_dobra = 0.0
	await _quadros(120 * 4)
	_conferir(f.peso_carga > 500.0 and t.peso_carga > 500.0, "parado na tulha, as duas enchem juntas (%.0f e %.0f kg)" % [f.peso_carga, t.peso_carga])
	var abertas := patio._caindo.filter(func(p: CPUParticles3D) -> bool: return p.emitting).size()
	_conferir(abertas >= 2 and abertas < 4, "só as bicas em cima das caixas despejam (%d de 4)" % abertas)
	await _quadros(120 * 14)
	_conferir(is_equal_approx(f.peso_carga, 17000.0) and is_equal_approx(t.peso_carga, 21000.0) and patio.carregando == "", "até 17 e 21 t (%.0f e %.0f kg)" % [f.peso_carga, t.peso_carga])
	_conferir(f.descrever_carga_do_conjunto() == "38,0 t de soja" and is_equal_approx(f.massa_do_conjunto(), 49000.0), "38 t de soja, 49 t com as carretas (%s)" % f.descrever_carga_do_conjunto())
	_conferir(_avisos.any(func(a: String) -> bool: return a.begins_with("Bitrem cheio")), "o aviso fala do bitrem cheio")
	await _apertar()
	_conferir(not f.bocas_abertas and not t.bocas_abertas and _avisos[-1].contains("moega"), "fora da moega, as bocas não abrem")

	# A volta até a moega; K abre as duas bocas.
	await _ir(patio, f, ATE_A_MOEGA, patio.moega, MEIO_DAS_BOCAS, "na moega")
	_medidas.append("maior dobra na volta, cheio: %.0f°" % _max_dobra)
	_conferir(_max_dobra < 75.0, "a volta cabe no pátio sem fazer o L (%.0f graus)" % _max_dobra)
	_conferir(f.no_descarregador and t.no_descarregador, "as duas bocas param em cima da grade")
	await _apertar()
	_conferir(f.bocas_abertas and t.bocas_abertas and _avisos[-1].begins_with("Descarregando 38,0 t"), "K abre as duas (%s)" % _avisos[-1])
	await _quadros(120 * 3)
	await _apertar()
	_conferir(not f.bocas_abertas and not t.bocas_abertas and f.peso_carga > 8000.0 and t.peso_carga > 8000.0, "K de novo fecha as duas")

	# Reabre o jogo: as duas continuam engatadas uma na outra, com a soja.
	var sobrou := f.peso_carga + t.peso_carga
	f.desengatar()
	await _quadros(4)
	_main.queue_free()
	await _quadros(4)
	await _abrir()
	carro = _main.carro
	patio = _main.trecho.patio_cargas
	f = _carreta("bitrem_graneleiro_dianteira")
	t = _carreta("bitrem_graneleiro_traseira")
	_conferir(f.segunda == t and absf(f.peso_carga + t.peso_carga - sobrou) < 2.0, "ao reabrir, o bitrem continua formado e com a carga (%.0f kg)" % (f.peso_carga + t.peso_carga))

	# Um 4x2 não puxa as duas; o Grizzly esvazia o resto.
	carro.trocar_modelo(KABUTO)
	_por_na_frente(carro, f, patio)
	await _quadros(120)
	await _apertar_engate()
	_conferir(carro.carreta == null and _avisos[-1] == Carreta.AVISO_6X4, "um 4x2 não puxa o bitrem (%s)" % _avisos[-1])
	carro.trocar_modelo(GRIZZLY)
	_por_na_frente(carro, f, patio)
	await _quadros(120)
	await _apertar_engate()
	await _quadros(60)
	await _apertar()
	await _quadros(120 * 15)
	_conferir(carro.carreta == f and f.peso_carga == 0.0 and t.peso_carga == 0.0 and not f.bocas_abertas, "o Grizzly o engata e esvazia o resto")
	await _apertar()
	_conferir(_avisos[-1] == "O bitrem está vazio.", "vazio, K diz isso (%s)" % _avisos[-1])
	await _apertar_engate()
	_conferir(f.segunda == null and carro.carreta == f, "T solta a de trás")
	await _quadros(60)
	t.teleportar(patio.vaga("bitrem_graneleiro_traseira"))
	f.desengatar()

	# O Kabuto leva a da frente sozinha, e a tulha a enche.
	var b := Basis(Vector3.UP, deg_to_rad(90.0))
	f.teleportar(Transform3D(b, patio.tulha + Vector3(0, 1.32, 0) - b * Vector3(0, 0, f.modelo.carga_base.z)))
	carro.trocar_modelo(KABUTO)
	_por_na_frente(carro, f, patio)
	await _quadros(60)
	await _apertar_engate()
	await _quadros(120 * 18)
	_conferir(carro.carreta == f and is_equal_approx(f.peso_carga, 17000.0), "o Kabuto leva a da frente sozinha, e ela enche (%.0f kg)" % f.peso_carga)
	_piloto.pontos = [patio.global_transform * Vector3(-60, 0, -32)]
	await _quadros(120 * 5)
	_conferir(f.global_basis.y.y > 0.99 and carro.velocidade_kmh() > 5.0, "e anda com ela cheia")


func _carreta(id: String) -> Carreta:
	for c: Carreta in _main.carretas:
		if c.modelo.id() == id:
			return c
	return null


## O cavalo na frente da carreta, com a quinta roda embaixo do pino-rei.
func _por_na_frente(carro: Carro, c: Carreta, patio: PatioCargas) -> void:
	var b := Basis(Vector3.UP, c.global_rotation.y)
	var o := c.pino_rei() - b * carro.modelo.quinta_roda
	o.y = patio.global_position.y + 0.85
	carro.teleportar(Transform3D(b, o))


func _apertar_engate() -> void:
	_piloto.engatar = true
	await _quadros(3)
	_piloto.engatar = false
	await _quadros(2)


## Segue os pontos e para com o ponto `local` da carreta no lugar `alvo`.
func _ir(patio: PatioCargas, g: Carreta, pontos: Array[Vector2], alvo: Vector3, local: Vector3, onde: String) -> void:
	_piloto.pontos.clear()
	for p in pontos:
		_piloto.pontos.append(patio.global_transform * Vector3(p.x, 0.0, p.y))
	var chegou := false
	for i in 120 * 90:
		await get_tree().physics_frame
		_max_dobra = maxf(_max_dobra, g.articulacao_maxima())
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
