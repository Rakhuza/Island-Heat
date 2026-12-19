extends Node
## Teste do baú e da doca (docs/carretas.md, etapa 3), no jogo inteiro e
## dirigindo: o baú espera na vaga dele, alinhado com a baia de embarque; o
## Harlan Grizzly o engata, abre as portas e dá ré até a doca; os paletes entram
## uma fileira por vez, da frente para trás, até as 22 t; com ele encostado, as
## portas não fecham (não há espaço) e, saindo, fecham sozinhas; ele volta de ré
## com as portas fechadas e a doca não carrega; solto do cavalo na outra baia,
## descarrega; saindo pela metade, fica com o que passou, também no save.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/bau.tscn

const GRIZZLY := preload("res://veiculos/dados/modelos/harlan_grizzly.tres")


## Anda reto, para a frente ou de ré, mantendo a carreta na linha (um ponto e
## um sentido no plano).
class PilotoDoca extends ControladorPiloto:
	enum Modo { PARADO, FRENTE, RE }
	var modo := Modo.PARADO
	var km_h := 6.0
	var linha := Vector3.ZERO
	var rumo := Vector3.RIGHT
	var carreta: Carreta
	var mexer := false
	var engatar := false

	func preencher(comando: ComandoPiloto, carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.rampas = mexer
		comando.engatar = engatar
		var v := carro.velocidade_kmh()
		if modo == Modo.PARADO:
			comando.freio_de_mao = true
			return
		if modo == Modo.FRENTE:
			var d := linha + rumo * ((carro.global_position - linha).dot(rumo) + 12.0)
			var local := carro.global_transform.affine_inverse() * d
			comando.direcao = clampf(atan2(local.x, -local.z) * 2.5, -1.0, 1.0)
			comando.acelerar = 0.5 if v < km_h else 0.0
			return
		# De ré: o desvio e o ângulo da carreta pedem uma dobra, e a direção a faz.
		var direita := rumo.cross(Vector3.UP)
		var fim := carreta.global_transform * Vector3(0, 0, carreta.modelo.eixos[1])
		var desvio := (fim - linha).dot(direita)
		var angulo := (-carreta.global_basis.z).signed_angle_to(rumo, Vector3.UP)
		var dobra := (-carro.global_basis.z).signed_angle_to(-carreta.global_basis.z, Vector3.UP)
		var pedida := clampf(1.6 * angulo + 0.14 * desvio, -0.35, 0.35)
		comando.direcao = clampf((dobra - pedida) * 4.0, -1.0, 1.0)
		comando.frear = 0.45 if absf(v) < km_h else 0.0


var _main: Node
var _piloto: PilotoDoca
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
		print("BAU OK (%s)" % "; ".join(_medidas))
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
	_piloto = PilotoDoca.new()
	_piloto.rumo = _patio.global_basis.x
	_main.carro.definir_controlador(_piloto)
	await _quadros(60)


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _rodar() -> void:
	await _abrir()
	var carro: Carro = _main.carro
	var b: Carreta = _main.carretas[2]
	_conferir(b.modelo.id() == "bau" and b.rodas_no_chao == 6 and b.velocidade_kmh() < 0.5 and b.global_basis.y.y > 0.999, "o baú espera na vaga, parado sobre os pés")
	_conferir(b.peso_carga == 0.0 and not b.portas_abertas and not b.na_doca, "vazio, fechado e longe da doca")
	_conferir(_visiveis(b) == 0, "sem paletes")
	var porta := b.find_child("porta_d", true, false) as Node3D

	# O centro de massa: vazia, pela metade (na frente) e cheia.
	var m := b.modelo
	_conferir(absf(m.lugar_da_fileira(0) - 0.1275) < 0.02 and absf(m.centro_da_carga(22000.0).z - 5.7) < 0.01, "os paletes ficam onde o modelo os mostra")
	_conferir(absf(m.centro_da_carga(2000.0).z - m.lugar_da_fileira(0)) < 0.01, "com uma fileira, o peso fica na frente")

	# Engata, abre as portas na vaga e dá ré até a doca.
	carro.trocar_modelo(GRIZZLY)
	_por_na_frente(carro, b)
	await _quadros(120)
	_piloto.carreta = b
	_piloto.engatar = true
	await _quadros(3)
	_piloto.engatar = false
	_conferir(carro.carreta == b and _avisos[-1].contains("K abre as portas"), "o Grizzly engata o baú (%s)" % _avisos[-1])
	await _apertar()
	await _quadros(120 * 3)
	_conferir(b.portas_livres() and absf(porta.rotation.y) > deg_to_rad(90.0), "K abre as portas")
	await _re_ate(b, PatioCargas.Baia.EMBARQUE, "no embarque")
	_conferir(b.na_doca and b.portas_abertas, "a doca vê o baú encostado, com as portas abertas")
	_conferir(_avisos.any(func(a: String) -> bool: return a.begins_with("Na doca: carregando")), "e avisa que carrega")
	await _quadros(120 * 4)
	var meio := b.peso_carga
	_conferir(meio >= 4000.0 and meio <= 14000.0 and fmod(meio, 2000.0) == 0.0, "os paletes entram uma fileira por vez (%.0f kg)" % meio)
	_conferir(not b.paletes_parados(), "deslizando do armazém para o lugar")
	await _quadros(120 * 18)
	_conferir(is_equal_approx(b.peso_carga, 22000.0) and is_equal_approx(b.mass, 29000.0) and b.paletes_parados() and _visiveis(b) == 11, "até as 11 fileiras (%.0f kg, %d visíveis)" % [b.peso_carga, _visiveis(b)])
	_conferir(b.descrever_carga() == "22,0 t de carga geral" and _avisos[-1].begins_with("Baú cheio"), "e avisa que encheu (%s)" % _avisos[-1])
	_conferir(_salvo().get("material", "") == "carga_geral" and is_equal_approx(float(_salvo().get("peso_carga", 0.0)), 22000.0), "a carga está no save")

	# Encostado, as portas não têm espaço; saindo, fecham sozinhas.
	await _apertar()
	_conferir(b.portas_abertas and _avisos[-1].begins_with("Avance"), "encostado, as portas não fecham (%s)" % _avisos[-1])
	await _frente(b, 14.0)
	_conferir(not b.portas_abertas and _avisos.any(func(a: String) -> bool: return a == "As portas do baú fecharam."), "saindo, as portas fecham sozinhas")
	await _quadros(120 * 3)
	_conferir(is_zero_approx(porta.rotation.y) and _visiveis(b) == 0, "e, fechadas, ninguém desenha os paletes")
	_conferir(not b.na_doca and b.peso_carga == 22000.0, "sem perder carga")

	# De portas fechadas, a doca não mexe na carga e as portas não abrem.
	await _re_ate(b, PatioCargas.Baia.EMBARQUE, "de portas fechadas")
	_conferir(_avisos[-1].begins_with("Encostou com as portas fechadas"), "encostado de portas fechadas, avisa (%s)" % _avisos[-1])
	await _apertar()
	_conferir(not b.portas_abertas and _avisos[-1].begins_with("Avance"), "e elas não abrem contra a doca")

	# Desembarque: solto do cavalo, com as portas abertas.
	b.desengatar()
	_por_na_doca(b, PatioCargas.Baia.DESEMBARQUE, 4.0)
	await _quadros(60)
	_conferir(b.usar_portas() == "Portas do baú abertas.", "a 4 m da doca, as portas abrem")
	await _quadros(120 * 3)
	_por_na_doca(b, PatioCargas.Baia.DESEMBARQUE, 0.15)
	await _quadros(120 * 5)
	_conferir(b.trator == null and b.na_doca and b.peso_carga < 22000.0 and b.peso_carga > 8000.0, "no desembarque, descarrega mesmo sem cavalo (%.0f kg)" % b.peso_carga)
	var restante := b.peso_carga

	# Saindo pela metade, fica com o que não passou, e o save também.
	_por_na_doca(b, PatioCargas.Baia.DESEMBARQUE, 6.0)
	await _quadros(120 * 3)
	restante = b.peso_carga
	_conferir(b.paletes_parados() and _visiveis(b) == int(restante / 2000.0), "fora da doca, só os paletes que ficaram (%d)" % _visiveis(b))
	_conferir(b.global_basis.y.y > 0.999, "e, solto com os paletes na frente, não tomba sobre os pés")
	_conferir(is_equal_approx(float(_salvo().get("peso_carga", 0.0)), restante), "o save fica com o que sobrou")
	_main.queue_free()
	await _quadros(4)
	await _abrir()
	b = _main.carretas[2]
	_conferir(is_equal_approx(b.peso_carga, restante) and b.material_carga == "carga_geral", "ao reabrir, a carga continua (%.0f kg)" % b.peso_carga)
	_conferir(b.portas_abertas, "encostado na doca, com as portas abertas, como estava")
	await _quadros(120 * 22)
	_conferir(b.peso_carga == 0.0 and b.material_carga == "" and is_equal_approx(b.mass, 7000.0) and _visiveis(b) == 0, "e termina de esvaziar (%.0f kg)" % b.peso_carga)
	_conferir(_avisos[-1].begins_with("Baú vazio"), "e avisa (%s)" % _avisos[-1])

	# O graneleiro não usa a doca, nem torto o baú.
	var g: Carreta = _main.carretas[1]
	_por_na_doca(g, PatioCargas.Baia.EMBARQUE, 0.15)
	await _quadros(120 * 3)
	_conferir(g.peso_carga == 0.0 and not g.na_doca, "o graneleiro não carrega paletes")
	_por_na_doca(b, PatioCargas.Baia.DESEMBARQUE, 0.3, 14.0)
	await _quadros(30)
	_conferir(not b.na_doca, "torto, o baú não encosta")

	# A opção do engate assistido também vale para a doca.
	_por_na_doca(b, PatioCargas.Baia.DESEMBARQUE, 1.2, 9.0)
	await _quadros(30)
	_conferir(not b.na_doca, "no realista, a 1,2 m e 9 graus não encosta")
	Carreta.engate_assistido = true
	await _quadros(5)
	_conferir(b.na_doca, "no assistido, encosta")
	Carreta.engate_assistido = false


func _salvo() -> Dictionary:
	return Salvamento.ler("carretas").get("lista", [])[2]


func _visiveis(b: Carreta) -> int:
	var n := 0
	for i in b.modelo.fileiras:
		n += 1 if (b.find_child("paletes_%d" % (i + 1), true, false) as Node3D).visible else 0
	return n


func _por_na_frente(carro: Carro, b: Carreta) -> void:
	var t := Transform3D(b.global_basis, b.pino_rei() - b.global_basis * GRIZZLY.quinta_roda)
	t.origin.y = _patio.global_position.y + 0.85
	carro.teleportar(t)


## Põe a carreta solta com a traseira a `falta` m da doca, virada `graus`.
func _por_na_doca(c: Carreta, baia: PatioCargas.Baia, falta: float, graus := 0.0) -> void:
	var base := _patio.global_basis * Basis(Vector3.UP, deg_to_rad(-90.0 + graus))
	var tras := _patio.doca(baia) + _patio.global_basis.x * falta
	var p := tras - base * Vector3(0, 0, c.modelo.traseira)
	p.y = _patio.global_position.y + 1.32
	c.teleportar(Transform3D(base, p))


## Dá ré na linha da baia até encostar.
func _re_ate(b: Carreta, baia: PatioCargas.Baia, onde: String) -> void:
	_piloto.linha = _patio.doca(baia)
	_piloto.modo = PilotoDoca.Modo.RE
	var falta := INF
	var parado := 0
	for i in 120 * 60:
		await get_tree().physics_frame
		falta = (b.global_transform * Vector3(0, 0, b.modelo.traseira) - _patio.doca(baia)).dot(_patio.global_basis.x)
		_piloto.km_h = 6.0 if falta > 4.0 else 2.5
		parado = parado + 1 if falta < 0.4 else 0
		if parado > 30:
			break
	_piloto.modo = PilotoDoca.Modo.PARADO
	await _quadros(120)
	var d := _patio.global_basis.inverse() * (b.global_transform * Vector3(0, 0, b.modelo.traseira) - _patio.doca(baia))
	_medidas.append("%s: a %.2f m da doca, %.2f m de lado" % [onde, d.x, d.z])
	_conferir(d.x < 0.6 and absf(d.z) < 0.5 and b.global_basis.y.y > 0.99, "chega de ré %s (a %.2f m, %.2f m de lado, dobrado %.0f graus)" % [onde, d.x, d.z, b.angulo_articulacao()])


func _frente(b: Carreta, metros: float) -> void:
	var de := b.global_position
	_piloto.modo = PilotoDoca.Modo.FRENTE
	_piloto.km_h = 11.0
	for i in 120 * 40:
		await get_tree().physics_frame
		if b.global_position.distance_to(de) > metros:
			break
	_piloto.modo = PilotoDoca.Modo.PARADO
	await _quadros(120 * 3)


func _apertar() -> void:
	_piloto.mexer = true
	await _quadros(3)
	_piloto.mexer = false
	await _quadros(2)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
