extends Node
## Teste da florestal e das gruas de toras (docs/carretas.md, etapa 5), no jogo
## inteiro e dirigindo: o Harlan Grizzly engata a florestal na vaga e para ao
## lado da grua do depósito; as cintas soltam e ela põe os oito feixes um a um,
## primeiro a camada de baixo; ele anda, as cintas prendem, e para na grua da
## serraria, que tira tudo. Também: saindo no meio, a grua desiste e a carreta
## fica com os feixes que entraram, também no save; carregando sem cavalo e
## virada para o outro lado; e o centro de massa, que sobe com a carga.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/florestal.tscn

const GRIZZLY := preload("res://veiculos/dados/modelos/harlan_grizzly.tres")
const FEIXE := 3125.0
## Pontos no pátio (X, Z): da vaga à grua do depósito.
const ATE_A_GRUA: Array[Vector2] = [Vector2(44, -41), Vector2(54, -36), Vector2(57, -26), Vector2(53, -16), Vector2(44, -12), Vector2(-60, -12)]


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
		print("FLORESTAL OK (%s)" % "; ".join(_medidas))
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
	var f: Carreta = _main.carretas[4]
	var m := f.modelo
	var poe := _patio.gruas[0]
	var tira := _patio.gruas[1]
	_conferir(m.id() == "florestal" and f.rodas_no_chao == 6 and f.velocidade_kmh() < 0.5 and f.global_basis.y.y > 0.999, "a florestal espera na vaga, parada sobre os pés")
	_conferir(f.peso_carga == 0.0 and _visiveis(f, "feixe_", 8) == 0 and _visiveis(f, "cinta_", 4) == 0, "vazia, sem feixes nem cintas")

	# Os feixes do .glb ficam onde a ficha diz, e o peso sobe com eles.
	var longe := 0.0
	for i in m.feixes:
		var no := f.find_child("feixe_%d" % (i + 1), true, false) as Node3D
		longe = maxf(longe, f.to_local(no.global_position).distance_to(m.lugar_do_feixe(i)))
	_conferir(longe < 0.02, "cada feixe no lugar da ficha (%.3f m)" % longe)
	_conferir(m.centro_da_carga(FEIXE).z < 2.0 and absf(m.centro_da_carga(25000.0).z - 5.86) < 0.01, "com um feixe o peso fica na frente; cheia, no meio")
	_conferir(m.centro_da_carga(25000.0).y > m.centro_da_carga(12500.0).y + 0.4, "a camada de cima sobe o centro de massa")

	# Engata e vai dirigindo até a grua do depósito.
	carro.trocar_modelo(GRIZZLY)
	_por_na_frente(carro, f)
	await _quadros(120)
	_piloto.engatar = true
	await _quadros(3)
	_piloto.engatar = false
	_conferir(carro.carreta == f, "o Grizzly engata a florestal")
	var vazia := f.estabilidade()
	var pontos: Array[Vector3] = []
	for p in ATE_A_GRUA:
		pontos.append(_patio.global_transform * Vector3(p.x, 0.0, p.y))
	var dobra := await _ir(f, pontos, poe.global_position, m.carga_base, "na grua do depósito")
	_conferir(dobra < 75.0, "a volta cabe sem fazer o L (%.0f graus)" % dobra)
	_conferir(_avisos.any(func(a: String) -> bool: return a.begins_with("A grua vai pôr as toras")), "parado, a grua avisa que vai carregar")

	# Um feixe por vez, e o peso só entra quando a garra solta.
	var antes := f.peso_carga
	var saltos := 0
	var erro := 0.0
	var mais_baixo := INF
	for i in 120 * 40:
		await get_tree().physics_frame
		if f.peso_carga != antes:
			saltos += 1
			if not is_equal_approx(f.peso_carga - antes, FEIXE):
				saltos = 99
			erro = maxf(erro, poe._fundo.distance_to(poe.to_local(f.global_transform * m.lugar_do_feixe(saltos - 1))))
			antes = f.peso_carga
		if poe.levando and absf(poe._fundo.z) < 1.0 and poe._tempo < poe._duracao * 0.7:
			mais_baixo = minf(mais_baixo, poe._fundo.y)
		if f.peso_carga >= m.carga_maxima and not poe.trabalhando:
			break
	_conferir(saltos == 8 and is_equal_approx(f.peso_carga, 25000.0) and is_equal_approx(f.mass, 31500.0), "oito feixes de 3.125 kg, um por vez (%d, %.0f kg)" % [saltos, f.peso_carga])
	_conferir(erro < 0.08, "cada um solto no lugar dele (a %.2f m)" % erro)
	_conferir(_visiveis(f, "feixe_", 8) == 8 and _visiveis(f, "cinta_", 4) == 0, "os oito aparecem, com as cintas ainda soltas")
	await _quadros(60)
	_conferir(f.descrever_carga() == "25,0 t de toras" and _avisos[-1].begins_with("Florestal cheia"), "e avisa que encheu (%s)" % _avisos[-1])
	_conferir(_salvo().get("material", "") == "toras" and is_equal_approx(float(_salvo().get("peso_carga", 0.0)), 25000.0), "a carga está no save")
	_medidas.append("estabilidade: %.2f vazia, %.2f cheia" % [vazia, f.estabilidade()])
	_conferir(f.estabilidade() < vazia - 0.1, "cheia, tomba mais fácil (%.2f, contra %.2f)" % [f.estabilidade(), vazia])

	# Anda até a serraria: as cintas prendem; lá, a grua tira tudo.
	pontos = [_patio.global_transform * Vector3(10, 0, -12), _patio.global_transform * Vector3(-70, 0, -12)]
	await _ir(f, pontos, tira.global_position, m.carga_base, "na grua da serraria")
	_conferir(_avisos.any(func(a: String) -> bool: return a.begins_with("A grua vai tirar")), "na serraria, a outra grua avisa que vai descarregar")
	_conferir(f.global_basis.y.y > 0.99, "sem tombar")
	await _quadros(120 * 8)
	var meio := f.peso_carga
	_conferir(meio < 25000.0 and meio > 9000.0 and is_zero_approx(fmod(meio, FEIXE)) and f.feixes_postos() == _visiveis(f, "feixe_", 8), "tira um feixe por vez, os de cima primeiro (%.0f kg)" % meio)
	await _quadros(120 * 26)
	_conferir(f.peso_carga == 0.0 and f.material_carga == "" and is_equal_approx(f.mass, 6500.0) and not tira.trabalhando, "até esvaziar (%.0f kg)" % f.peso_carga)
	_conferir(_avisos[-1].begins_with("Florestal vazia"), "e avisa (%s)" % _avisos[-1])

	# Sem cavalo e virada para leste, na grua do depósito; sai no meio.
	f.desengatar()
	_por_na_grua(f, poe, -90.0)
	carro.teleportar(Transform3D(_patio.global_basis, _patio.global_transform * Vector3(30, 0.9, 5)))
	await _quadros(120 * 11)
	var postos := f.feixes_postos()
	_conferir(f.trator == null and postos >= 2 and postos < 8, "solta e virada para o outro lado, também carrega (%d feixes)" % postos)
	while not (poe.levando and poe._passo == GruaToras.Passo.LEVANDO):
		await get_tree().physics_frame
	postos = f.feixes_postos()
	_por_na_grua(f, poe, -90.0, 9.0)
	await _quadros(10)
	_conferir(poe._passo == GruaToras.Passo.DESISTINDO and poe.levando, "saindo com um feixe no ar, a grua desiste")
	await _quadros(120 * 4)
	_conferir(not poe.trabalhando and not poe.levando and poe._fundo.distance_to(GruaToras.MESA) < 0.01, "e volta para a mesa")
	_conferir(f.feixes_postos() == postos and is_equal_approx(float(_salvo().get("peso_carga", 0.0)), postos * FEIXE), "a carreta fica com os feixes que entraram, também no save (%d)" % f.feixes_postos())
	_conferir(f.global_basis.y.y > 0.999, "solta, com o peso na frente, não tomba sobre os pés")

	# Reabre o jogo; e as cintas prendem só as baias cheias.
	_main.queue_free()
	await _quadros(4)
	await _abrir()
	f = _main.carretas[4]
	_conferir(f.feixes_postos() == postos and f.material_carga == "toras", "ao reabrir, os feixes continuam (%d)" % f.feixes_postos())
	_por_na_grua(f, _patio.gruas[0], -90.0, 12.0)
	f.definir_peso_carga(FEIXE * 6.0, "toras")
	f._lona_aberta = false # como depois de andar: ao reabrir, a grua já tinha soltado as cintas
	await _quadros(120 * 2)
	_conferir(_visiveis(f, "feixe_", 8) == 6 and _visiveis(f, "cinta_", 4) == 2, "com seis feixes, as cintas prendem as duas baias cheias (%d e %d)" % [_visiveis(f, "feixe_", 8), _visiveis(f, "cinta_", 4)])

	# Torta, ou outra carreta, a grua não trabalha.
	_por_na_grua(f, _patio.gruas[1], -90.0 + 15.0)
	var g: Carreta = _main.carretas[1]
	_por_na_grua(g, _patio.gruas[0], -90.0)
	await _quadros(120 * 3)
	_conferir(not _patio.gruas[0].trabalhando and not _patio.gruas[1].trabalhando, "torta, ou com outra carreta, a grua não trabalha")


func _salvo() -> Dictionary:
	return Salvamento.ler("carretas").get("lista", [])[4]


func _visiveis(f: Carreta, prefixo: String, quantos: int) -> int:
	var n := 0
	for i in quantos:
		n += 1 if (f.find_child("%s%d" % [prefixo, i + 1], true, false) as Node3D).visible else 0
	return n


## Solta, com o meio da carga a `falta` m do meio da grua.
func _por_na_grua(c: Carreta, grua: GruaToras, graus: float, falta := 0.0) -> void:
	var base := _patio.global_basis * Basis(Vector3.UP, deg_to_rad(graus))
	var p := grua.global_position + _patio.global_basis.x * falta - base * Vector3(0, 0, c.modelo.carga_base.z)
	p.y = _patio.global_position.y + 1.32
	c.teleportar(Transform3D(base, p))


func _por_na_frente(carro: Carro, f: Carreta) -> void:
	var x := Transform3D(f.global_basis.orthonormalized(), f.pino_rei() - f.global_basis * GRIZZLY.quinta_roda)
	x.origin.y = f.global_position.y - 0.47
	carro.teleportar(x)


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
	_medidas.append("%s: %.1f m ao longo, %.1f m de lado, %.0f° torta" % [onde, ao_longo, de_lado, rad_to_deg((-t.global_basis.z).angle_to(rumo))])
	_conferir(chegou and t.global_basis.y.y > 0.99, "chega %s dirigindo (%.1f m ao longo, %.1f m de lado; caminhão em %s)" % [onde, ao_longo, de_lado, _main.carro.global_position])
	return dobra


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
