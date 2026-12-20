extends Node
## Teste do bitrem florestal (docs/carretas.md, etapa 8), no jogo inteiro e
## dirigindo: o Harlan Grizzly forma o bitrem de ré no terminal e para com o meio
## dele ao lado da grua do depósito, que põe os oito feixes das duas carretas sem
## ele andar, primeiro os da frente, do comprimento de cada uma; na serraria, a
## outra esvazia primeiro a de trás. Saindo no meio, ficam os que entraram, também
## no save. A da frente sozinha, com o Kabuto, e a de trás, com o conjunto
## parado ao lado dela, também carregam.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/bitrem_florestal.tscn

const GRIZZLY := preload("res://veiculos/dados/modelos/harlan_grizzly.tres")
const KABUTO := preload("res://veiculos/dados/modelos/tetsuyama_kabuto.tres")
## Pontos no pátio (X, Z): da vaga à grua do depósito.
const ATE_A_GRUA: Array[Vector2] = [Vector2(-6, -53), Vector2(4, -57.5), Vector2(16, -60), Vector2(34, -60), Vector2(47, -56), Vector2(55, -46), Vector2(56, -28), Vector2(52, -17), Vector2(42, -12), Vector2(-60, -12)]
## O meio das cargas das duas, no corpo da carreta da frente.
const MEIO := Vector3(0, 0.22, 6.12)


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
		print("BITREM FLORESTAL OK (%s)" % "; ".join(_medidas))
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
	# Um save de antes do bitrem florestal.
	Salvamento.gravar("carretas", {"lista": [{"modelo": "cegonha", "posicao": [-60.0, 1.32, 230.0], "angulo": 0.0, "rampas": 0}]})
	await _abrir()
	var carro: Carro = _main.carro
	var f := _carreta("bitrem_florestal_dianteira")
	var t := _carreta("bitrem_florestal_traseira")
	var poe := _patio.gruas[0]
	var tira := _patio.gruas[1]
	_conferir(f != null and t != null and f.rodas_no_chao == 4 and t.rodas_no_chao == 4 and f.global_basis.y.y > 0.999, "o save antigo ganha as duas, paradas sobre os pés")
	for c: Carreta in [f, t]:
		var longe := 0.0
		for i in c.modelo.feixes:
			longe = maxf(longe, c.to_local((c.find_child("feixe_%d" % (i + 1), true, false) as Node3D).global_position).distance_to(c.modelo.lugar_do_feixe(i)))
		_conferir(longe < 0.02, "cada feixe no lugar da ficha, em %s (%.3f m)" % [c.modelo.id(), longe])

	# Forma o bitrem de ré.
	carro.trocar_modelo(GRIZZLY)
	_por_na_frente(carro, f)
	await _quadros(120)
	await _engatar()
	_conferir(carro.carreta == f and f.segunda == null, "T engata a da frente (%s)" % _avisos[-1])
	_piloto.re = true
	for i in 120 * 20:
		await get_tree().physics_frame
		var d := f.global_transform * f.modelo.quinta_roda - t.pino_rei()
		if Vector2(d.x, d.z).length() < 0.25:
			break
	_piloto.re = false
	await _quadros(120)
	await _engatar()
	_conferir(f.segunda == t, "de ré até a segunda, T forma o bitrem (%s)" % _avisos[-1])
	if f.segunda != t:
		return

	var vazio := f.estabilidade_do_conjunto()
	# Até a grua do depósito; ela enche as duas sem ele andar.
	var pontos: Array[Vector3] = []
	for p in ATE_A_GRUA:
		pontos.append(_patio.global_transform * Vector3(p.x, 0.0, p.y))
	var dobra := await _ir(f, pontos, poe.global_position, MEIO, "na grua do depósito")
	_medidas.append("dobra até %.0f°" % dobra)
	_conferir(dobra < 75.0, "a volta cabe sem fazer o L (%.0f graus)" % dobra)
	_conferir(poe._ao_lado() == ([f, t] as Array[Carreta]) and _avisos.any(func(a: String) -> bool: return a.begins_with("A grua vai pôr as toras")), "com o meio do bitrem ao lado, a grua atende as duas")
	var ordem: Array[Carreta] = []
	var erro := 0.0
	var comprido := 0.0
	var estica := 0.0
	var segundos := 0.0
	var antes := [0, 0]
	for i in 120 * 50:
		await get_tree().physics_frame
		segundos = i / 120.0
		for k in 2:
			var c: Carreta = [f, t][k]
			if c.feixes_postos() != antes[k]:
				antes[k] = c.feixes_postos()
				ordem.append(c)
				erro = maxf(erro, poe._fundo.distance_to(poe.to_local(c.global_transform * c.modelo.lugar_do_feixe(antes[k] - 1))))
		if poe.levando:
			# O feixe na garra é do comprimento da baia, e a lança o alcança.
			var malha := poe._feixe_garra.get_child(0) as MeshInstance3D
			comprido = maxf(comprido, absf(malha.get_aabb().size.z - (poe._carreta.modelo.passo_baia - 0.10)))
			var pulso := poe._fundo + Vector3.UP * GruaToras.PULSO_AO_FUNDO - GruaToras.BASE - Vector3.UP * GruaToras.ALTURA_OMBRO
			estica = maxf(estica, pulso.length())
		if ordem.size() == 8 and not poe.trabalhando:
			break
	_conferir(ordem == ([f, f, f, f, t, t, t, t] as Array[Carreta]), "um feixe por vez, primeiro os da frente (%d)" % ordem.size())
	_conferir(erro < 0.08, "cada um solto no lugar dele (a %.2f m)" % erro)
	_conferir(comprido < 0.12, "a garra leva o feixe do comprimento de cada uma (%.2f m de diferença)" % comprido)
	_conferir(estica < GruaToras.LANCA * 2.0, "a lança alcança todos (%.1f m)" % estica)
	_medidas.append("encheu em %.0f s, com a lança a até %.1f m" % [segundos, estica])
	await _quadros(60)
	_conferir(is_equal_approx(f.peso_carga, 17000.0) and is_equal_approx(t.peso_carga, 21000.0) and _avisos[-1].begins_with("Bitrem cheio: 38,0 t de toras"), "até 17 e 21 t, e avisa (%s)" % _avisos[-1])
	_conferir(_visiveis(f, "feixe_", 4) == 4 and _visiveis(t, "feixe_", 4) == 4 and _visiveis(f, "cinta_", 2) + _visiveis(t, "cinta_", 2) == 0, "os oito aparecem, com as cintas ainda soltas")
	_medidas.append("estabilidade: %.2f vazio, %.2f cheio" % [vazio, f.estabilidade_do_conjunto()])

	# Até a serraria, que esvazia primeiro a de trás; sai no meio.
	pontos = [_patio.global_transform * Vector3(10, 0, -12), _patio.global_transform * Vector3(-70, 0, -12)]
	await _ir(f, pontos, tira.global_position, MEIO, "na grua da serraria")
	_conferir(f.global_basis.y.y > 0.99 and t.global_basis.y.y > 0.99, "sem tombar")
	for i in 120 * 40:
		await get_tree().physics_frame
		if f.feixes_postos() == 2:
			break
	_conferir(t.feixes_postos() == 0 and f.feixes_postos() == 2, "esvazia primeiro a de trás (%d e %d feixes)" % [f.feixes_postos(), t.feixes_postos()])
	while not (tira._passo == GruaToras.Passo.BUSCANDO):
		await get_tree().physics_frame
	f.desengatar()
	_por_na_grua(f, t, tira, 6.0, MEIO)
	await _quadros(120 * 4)
	_conferir(not tira.trabalhando and f.feixes_postos() == 2, "saindo no meio, a grua desiste e os outros ficam (%d)" % f.feixes_postos())

	# Reabre o jogo: o bitrem continua formado, com os dois feixes.
	_main.queue_free()
	await _quadros(4)
	await _abrir()
	carro = _main.carro
	f = _carreta("bitrem_florestal_dianteira")
	t = _carreta("bitrem_florestal_traseira")
	poe = _patio.gruas[0]
	tira = _patio.gruas[1]
	_conferir(f.segunda == t and f.feixes_postos() == 2 and f.material_carga == "toras" and t.feixes_postos() == 0, "ao reabrir, o bitrem continua formado e com os feixes (%d)" % f.feixes_postos())

	# Solto do cavalo, com o meio da de trás ao lado da grua, só ela carrega.
	_por_na_grua(f, t, poe, 0.0, f.modelo.quinta_roda + t.modelo.carga_base)
	await _quadros(120 * 22)
	_conferir(t.feixes_postos() == 4 and f.feixes_postos() == 2 and _avisos[-1].begins_with("Carreta de trás cheia: 21,0 t"), "com a de trás ao lado, enche só ela (%d e %d; %s)" % [f.feixes_postos(), t.feixes_postos(), _avisos[-1]])

	# A da frente sozinha, com o Kabuto, na serraria.
	t.desengatar()
	t.teleportar(_patio.vaga("bitrem_florestal_traseira"))
	var base := _patio.global_basis * Basis(Vector3.UP, deg_to_rad(90.0))
	var p := tira.global_position - base * Vector3(0, 0, f.modelo.carga_base.z)
	p.y = _patio.global_position.y + 1.32
	f.teleportar(Transform3D(base, p))
	carro.trocar_modelo(KABUTO)
	await _quadros(4)
	_por_na_frente(carro, f)
	await _quadros(60)
	f.engatar(carro, true)
	await _quadros(120 * 14)
	_conferir(f.peso_carga == 0.0 and _avisos[-1] == "Florestal vazia. Pode sair.", "sozinha, a da frente descarrega (%s)" % _avisos[-1])


func _carreta(id: String) -> Carreta:
	for c: Carreta in _main.carretas:
		if c.modelo.id() == id:
			return c
	return null


func _visiveis(f: Carreta, prefixo: String, quantos: int) -> int:
	var n := 0
	for i in quantos:
		n += 1 if (f.find_child("%s%d" % [prefixo, i + 1], true, false) as Node3D).visible else 0
	return n


## O bitrem solto do cavalo, virado para leste, com o ponto `local` (no corpo da
## da frente) a `falta` m do meio da grua.
func _por_na_grua(f: Carreta, t: Carreta, grua: GruaToras, falta: float, local: Vector3) -> void:
	t.desengatar()
	var base := _patio.global_basis * Basis(Vector3.UP, deg_to_rad(-90.0))
	var p := grua.global_position + _patio.global_basis.x * falta - base * Vector3(0, 0, local.z)
	p.y = _patio.global_position.y + 1.32
	f.teleportar(Transform3D(base, p))
	t.teleportar(Transform3D(base, p + base * f.modelo.quinta_roda))
	await _quadros(30)
	t.engatar_na_carreta(f, true)


func _por_na_frente(carro: Carro, f: Carreta) -> void:
	var x := Transform3D(f.global_basis.orthonormalized(), f.pino_rei() - f.global_basis * carro.modelo.quinta_roda)
	x.origin.y = f.global_position.y - 0.47
	carro.teleportar(x)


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
	_medidas.append("%s: %.1f m ao longo, %.1f m de lado, %.0f° torta" % [onde, ao_longo, de_lado, rad_to_deg((-t.global_basis.z).angle_to(rumo))])
	_conferir(chegou and t.global_basis.y.y > 0.99, "chega %s dirigindo (%.1f m ao longo, %.1f m de lado; caminhão em %s)" % [onde, ao_longo, de_lado, _main.carro.global_position])
	return dobra


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
