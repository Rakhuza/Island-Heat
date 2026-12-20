extends Node
## Teste do bitrem baú (docs/carretas.md, etapa 8), no jogo inteiro e dirigindo:
## o Harlan Grizzly forma o bitrem de ré no terminal, dá a volta pela pista da
## moega, endireita na linha do embarque, abre as portas e encosta o conjunto de
## ré; a passagem entre os baús abre, os paletes enchem primeiro o da frente, por
## dentro do de trás, e depois o de trás, até as 38 t. No desembarque,
## esvazia primeiro o de trás.
## Torto, a passagem não abre; com carga só no de trás, o da frente não enche; o
## da frente sozinho não usa a doca, e o de trás sozinho usa. O save guarda o
## conjunto, a carga e as portas, e o baú salvo na vaga antiga vai para a nova.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/bitrem_bau.tscn

const GRIZZLY := preload("res://veiculos/dados/modelos/harlan_grizzly.tres")
const KABUTO := preload("res://veiculos/dados/modelos/tetsuyama_kabuto.tres")
## Pontos no pátio (X, Z): do terminal, pela moega, à linha do embarque.
const ATE_A_LINHA: Array[Vector2] = [Vector2(30, -74), Vector2(42, -72), Vector2(51, -65), Vector2(55, -54), Vector2(55, -12), Vector2(51, -2), Vector2(42, 2), Vector2(30, 2), Vector2(-12, 2), Vector2(-22, 5), Vector2(-28, 14), Vector2(-28, 25), Vector2(-22, 34), Vector2(-12, 35.5), Vector2(-3, 34.5), Vector2(60, 33)]


class PilotoBitrem extends ControladorPiloto:
	enum Modo { PARADO, PONTOS, LINHA, RE_RETA, RE }
	var modo := Modo.PARADO
	var pontos: Array[Vector3] = []
	var km_h := 10.0
	## A linha da doca e o sentido dela (para longe da doca).
	var linha := Vector3.ZERO
	var rumo := Vector3.RIGHT
	var frente: Carreta
	var mexer := false
	var engatar := false

	func preencher(comando: ComandoPiloto, carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.rampas = mexer
		comando.engatar = engatar
		var v := carro.velocidade_kmh()
		match modo:
			Modo.PARADO:
				comando.frear = 0.6 if absf(v) > 1.5 and v > 0.0 else 0.0
				comando.freio_de_mao = v <= 1.5
			Modo.RE_RETA:
				comando.frear = clampf((4.0 - absf(v)) * 0.4, 0.0, 1.0)
			Modo.PONTOS, Modo.LINHA:
				var alvo := linha + rumo * ((carro.global_position - linha).dot(rumo) + 12.0)
				if modo == Modo.PONTOS:
					alvo = pontos[0]
					var d := alvo - carro.global_position
					if Vector2(d.x, d.z).length() < 6.0:
						pontos.pop_front()
						if pontos.size() == 1:
							modo = Modo.LINHA
				var local := carro.global_transform.affine_inverse() * alvo
				comando.direcao = clampf(atan2(local.x, -local.z) * 2.5, -1.0, 1.0)
				comando.acelerar = 0.5 if v < km_h else 0.0
				comando.frear = 0.3 if v > km_h + 3.0 else 0.0
			Modo.RE:
				comando.direcao = _direcao_de_re(carro)
				comando.frear = 0.45 if absf(v) < km_h else 0.0

	## De ré, as duas carretas se guiam como uma: o desvio e o ângulo da de trás
	## pedem uma dobra entre o cavalo e a da frente, e a direção a faz.
	func _direcao_de_re(carro: Carro) -> float:
		var tras := frente.ultima()
		var fim := tras.global_transform * Vector3(0, 0, tras.modelo.apoio_das_rodas())
		var desvio := (fim - linha).dot(rumo.cross(Vector3.UP))
		var angulo := (-tras.global_basis.z).signed_angle_to(rumo, Vector3.UP)
		var dobra := (-carro.global_basis.z).signed_angle_to(-frente.global_basis.z, Vector3.UP)
		var pedida := clampf(2.0 * angulo - 0.2 * desvio, -0.35, 0.35)
		return clampf((dobra - pedida) * 6.0, -1.0, 1.0)


var _main: Node
var _piloto: PilotoBitrem
var _patio: PatioCargas
var _falhas: Array[String] = []
var _medidas: Array[String] = []
var _avisos: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	Eventos.aviso.connect(func(texto: String) -> void: _avisos.append(texto))
	await _rodar()
	if _falhas.is_empty():
		print("BITREM BAU OK (%s)" % "; ".join(_medidas))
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
	Carreta.engate_assistido = false
	_patio = _main.trecho.patio_cargas
	_piloto = PilotoBitrem.new()
	_piloto.rumo = _patio.global_basis.x
	_main.carro.definir_controlador(_piloto)
	await _quadros(60)


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _rodar() -> void:
	# Um save de antes: o baú na vaga antiga, com carga.
	await _abrir()
	var antiga := _patio.global_transform * (PatioCargas.VAGAS_ANTIGAS["bau"] as Vector3)
	_main.queue_free()
	await _quadros(4)
	Salvamento.gravar("carretas", {"lista": [{"modelo": "bau", "posicao": [antiga.x, antiga.y, antiga.z], "angulo": -PI / 2.0, "rampas": 0, "peso_carga": 6000.0, "material": "carga_geral"}]})
	await _abrir()
	var carro: Carro = _main.carro
	var bau := _carreta("bau")
	_conferir(bau.global_position.distance_to(_patio.vaga("bau").origin) < 0.3 and bau.peso_carga == 6000.0, "o baú salvo na vaga antiga vai para a nova, com a carga")
	var f := _carreta("bitrem_bau_dianteira")
	var t := _carreta("bitrem_bau_traseira")
	_conferir(f != null and t != null and f.rodas_no_chao == 4 and t.rodas_no_chao == 4 and f.global_basis.y.y > 0.999, "o save antigo ganha os dois, parados sobre os pés")
	_piloto.frente = f

	# Forma o bitrem de ré.
	carro.trocar_modelo(GRIZZLY)
	_por_na_frente(carro, f)
	await _quadros(120)
	await _engatar()
	_conferir(carro.carreta == f and _avisos[-1].contains("engate o baú de trás"), "T engata o da frente (%s)" % _avisos[-1])
	await _apertar()
	_conferir(_avisos[-1].begins_with("O baú da frente não encosta"), "sozinho, K explica que a doca pede o de trás (%s)" % _avisos[-1])
	_piloto.modo = PilotoBitrem.Modo.RE_RETA
	for i in 120 * 20:
		await get_tree().physics_frame
		var d := f.global_transform * f.modelo.quinta_roda - t.pino_rei()
		if Vector2(d.x, d.z).length() < 0.25:
			break
	_piloto.modo = PilotoBitrem.Modo.PARADO
	await _quadros(120)
	await _engatar()
	_conferir(f.segunda == t, "de ré até o segundo, T forma o bitrem (%s)" % _avisos[-1])
	if f.segunda != t:
		return

	# Até a linha do embarque, dirigindo, e endireita nela.
	_piloto.linha = _patio.doca(PatioCargas.Baia.EMBARQUE)
	for p in ATE_A_LINHA:
		_piloto.pontos.append(_patio.global_transform * Vector3(p.x, 0.0, p.y))
	_piloto.modo = PilotoBitrem.Modo.PONTOS
	var dobra := 0.0
	var caiu := false
	for i in 120 * 120:
		await get_tree().physics_frame
		dobra = maxf(dobra, f.articulacao_maxima())
		caiu = caiu or f.global_basis.y.y < 0.97 or t.global_basis.y.y < 0.97
		if _piloto.modo == PilotoBitrem.Modo.LINHA and _no_patio(carro).x > 13.0:
			break
	_piloto.modo = PilotoBitrem.Modo.PARADO
	await _quadros(120 * 2)
	_medidas.append("volta até a doca: dobra até %.0f°; na linha, %.1f° e a %.2f m dela" % [dobra, f.articulacao_maxima(), _no_patio(t).z - 33.0])
	# Parado, o conjunto fica como parou (não se endireita mais sozinho): a ré
	# termina de endireitar.
	_conferir(_no_patio(carro).x > 12.0 and not caiu and dobra < 75.0 and f.articulacao_maxima() < 7.0, "dá a volta e endireita na linha (em %s, dobra de até %.0f e agora %.1f graus)" % [_no_patio(carro), dobra, f.articulacao_maxima()])

	# Abre as portas e encosta de ré, com a tolerância do realista.
	await _apertar()
	_conferir(t.portas_abertas and not t.passagem_aberta, "K abre as portas do de trás; a passagem espera a doca")
	await _quadros(120 * 3)
	await _re_ate(f, PatioCargas.Baia.EMBARQUE, "no embarque")
	await _quadros(120 * 3)
	_conferir(t.na_doca and t.passagem_livre(), "na doca, a passagem abre")
	var ponte := f.find_child("ponte", true, false) as Node3D
	var ponta := t.global_transform.affine_inverse() * (ponte.global_transform * Vector3(0, 1.1, 0))
	_conferir(absf(ponta.y - 0.22) < 0.08 and ponta.z > -0.55 and ponta.z < -0.35, "a chapa desce até a soleira do de trás (%s)" % ponta)
	await _quadros(120 * 4)
	_conferir(f.peso_carga > 3000.0 and t.peso_carga == 0.0 and _visiveis(f) > 0, "enche primeiro o da frente (%.0f e %.0f kg)" % [f.peso_carga, t.peso_carga])
	_conferir(not f.paletes_parados(), "os paletes dele atravessam o de trás")
	await _quadros(120 * 22)
	_conferir(is_equal_approx(f.peso_carga, 17000.0) and is_equal_approx(t.peso_carga, 21000.0) and _visiveis(f) == 5 and _visiveis(t) == 6, "até 17 e 21 t (%.0f e %.0f kg)" % [f.peso_carga, t.peso_carga])
	_conferir(_avisos[-1].begins_with("Bitrem cheio: 38,0 t de carga geral") and is_equal_approx(f.massa_do_conjunto(), 49000.0), "e avisa que encheu (%s)" % _avisos[-1])

	# Sai: a passagem e as portas fecham.
	_piloto.modo = PilotoBitrem.Modo.LINHA
	_piloto.km_h = 11.0
	for i in 120 * 40:
		await get_tree().physics_frame
		if _no_patio(carro).x > 13.0:
			break
	_piloto.modo = PilotoBitrem.Modo.PARADO
	await _quadros(120 * 3)
	_conferir(not t.portas_abertas and not t.passagem_aberta and _visiveis(f) + _visiveis(t) == 0 and is_zero_approx(ponte.rotation.x), "saindo, as portas e a passagem fecham")

	# No desembarque, com a tolerância do assistido, saindo um pouco torto.
	Carreta.engate_assistido = true
	await _por_na_linha(carro, f, t, PatioCargas.Baia.DESEMBARQUE, 24.0, 4.0, -4.0)
	await _apertar()
	await _quadros(120 * 3)
	await _re_ate(f, PatioCargas.Baia.DESEMBARQUE, "no desembarque")
	await _quadros(120 * 10)
	_conferir(t.peso_carga < 15000.0 and f.peso_carga == 17000.0, "no desembarque, esvazia primeiro o de trás (%.0f e %.0f kg)" % [f.peso_carga, t.peso_carga])
	await _quadros(120 * 5)

	# Solto do cavalo na doca e reaberto, continua de onde parou.
	f.desengatar()
	await _quadros(4)
	var sobrou := f.peso_carga + t.peso_carga
	_main.queue_free()
	await _quadros(4)
	await _abrir()
	carro = _main.carro
	f = _carreta("bitrem_bau_dianteira")
	t = _carreta("bitrem_bau_traseira")
	_piloto.frente = f
	Carreta.engate_assistido = true
	_conferir(f.segunda == t and t.portas_abertas and absf(f.peso_carga + t.peso_carga - sobrou) < 1.0, "ao reabrir, o bitrem continua formado na doca, com a carga (%.0f kg)" % sobrou)
	await _quadros(120 * 24)
	_conferir(f.massa_do_conjunto() == 11000.0 and _avisos[-1].begins_with("Bitrem vazio"), "e termina de esvaziar, sem cavalo (%s)" % _avisos[-1])

	Carreta.engate_assistido = false
	# Dobrado, a passagem não abre. Com carga só no de trás, o da frente não enche.
	await _na_doca(f, t, PatioCargas.Baia.EMBARQUE, 9.0)
	_conferir(t.na_doca and not t.passagem_aberta and f.peso_carga + t.peso_carga == 0.0 and _avisos[-1].begins_with("O bitrem está dobrado"), "dobrado, não carrega (%s)" % _avisos[-1])
	t.definir_peso_carga(3500.0, "carga_geral")
	await _na_doca(f, t, PatioCargas.Baia.EMBARQUE, 0.0)
	await _quadros(120 * 16)
	_conferir(f.peso_carga == 0.0 and t.peso_carga == 21000.0 and _avisos[-1].contains("fecham a passagem"), "com paletes no de trás, o da frente não enche (%s)" % _avisos[-1])

	# O de trás sozinho usa a doca; com a carga toda na frente, não tomba.
	t.desengatar()
	_por_na_doca(t, PatioCargas.Baia.DESEMBARQUE, 0.15)
	t.portas_abertas = true
	await _quadros(120 * 9)
	var resto := t.peso_carga
	_por_na_doca(t, PatioCargas.Baia.DESEMBARQUE, 6.0)
	await _quadros(60)
	_conferir(resto < 12000.0 and resto > 0.0, "o de trás sozinho descarrega (%.0f kg)" % resto)
	for c: Carreta in [f, t]:
		c.definir_peso_carga(c.modelo.carga_maxima / c.modelo.fileiras * 2.0, "carga_geral")
	await _quadros(120 * 4)
	_conferir(f.global_basis.y.y > 0.999 and t.global_basis.y.y > 0.999 and f.velocidade_kmh() < 0.5, "soltos com duas fileiras na frente, não tombam sobre os pés (%.4f e %.4f)" % [f.global_basis.y.y, t.global_basis.y.y])


func _carreta(id: String) -> Carreta:
	for c: Carreta in _main.carretas:
		if c.modelo.id() == id:
			return c
	return null


func _no_patio(no: Node3D) -> Vector3:
	return _patio.global_transform.affine_inverse() * no.global_position


func _visiveis(b: Carreta) -> int:
	var n := 0
	for i in b.modelo.fileiras:
		n += 1 if (b.find_child("paletes_%d" % (i + 1), true, false) as Node3D).visible else 0
	return n


func _por_na_frente(carro: Carro, b: Carreta) -> void:
	var t := Transform3D(b.global_basis, b.pino_rei() - b.global_basis * carro.modelo.quinta_roda)
	t.origin.y = _patio.global_position.y + 0.85
	carro.teleportar(t)


## Põe a carreta solta com a traseira a `falta` m da doca.
func _por_na_doca(c: Carreta, baia: PatioCargas.Baia, falta: float) -> void:
	var base := _patio.global_basis * Basis(Vector3.UP, deg_to_rad(-90.0))
	var p := _patio.doca(baia) + _patio.global_basis.x * falta - base * Vector3(0, 0, c.modelo.traseira)
	p.y = _patio.global_position.y + 1.32
	c.teleportar(Transform3D(base, p))


## O bitrem solto do cavalo, encostado na doca de portas abertas, com a da frente
## virada `graus`.
func _na_doca(f: Carreta, t: Carreta, baia: PatioCargas.Baia, graus: float) -> void:
	t.desengatar()
	_por_na_doca(t, baia, 0.15)
	var base := t.global_basis * Basis(Vector3.UP, deg_to_rad(graus))
	f.teleportar(Transform3D(base, t.global_position - base * f.modelo.quinta_roda))
	t.portas_abertas = true
	await _quadros(30)
	t.engatar_na_carreta(f, false)
	await _quadros(120 * 5)


## O conjunto engatado na linha da baia, com a traseira a `falta` m da doca, a da
## frente virada `a` graus e o cavalo, mais `b`.
func _por_na_linha(carro: Carro, f: Carreta, t: Carreta, baia: PatioCargas.Baia, falta: float, a: float, b: float) -> void:
	t.desengatar()
	f.desengatar()
	_por_na_doca(t, baia, falta)
	var base := _patio.global_basis * Basis(Vector3.UP, deg_to_rad(-90.0 + a))
	var tras := _patio.global_basis * Basis(Vector3.UP, deg_to_rad(-90.0))
	var pino := _patio.doca(baia) + _patio.global_basis.x * falta - tras * Vector3(0, 0, t.modelo.traseira)
	pino.y = _patio.global_position.y + 1.32
	var pino_f := pino - base * f.modelo.quinta_roda
	f.teleportar(Transform3D(base, pino_f))
	var bc := base * Basis(Vector3.UP, deg_to_rad(b))
	var o := pino_f - bc * carro.modelo.quinta_roda
	o.y = _patio.global_position.y + 0.85
	carro.teleportar(Transform3D(bc, o))
	await _quadros(20)
	t.engatar_na_carreta(f, false)
	f.engatar(carro, false)
	await _quadros(120)


## Dá ré na linha da baia até encostar.
func _re_ate(f: Carreta, baia: PatioCargas.Baia, onde: String) -> void:
	var t := f.ultima()
	_piloto.linha = _patio.doca(baia)
	_piloto.modo = PilotoBitrem.Modo.RE
	var falta := INF
	var parado := 0
	var dobra := 0.0
	for i in 120 * 60:
		await get_tree().physics_frame
		falta = (t.global_transform * Vector3(0, 0, t.modelo.traseira) - _patio.doca(baia)).dot(_patio.global_basis.x)
		dobra = maxf(dobra, f.articulacao_maxima())
		_piloto.km_h = 6.0 if falta > 4.0 else 2.5
		parado = parado + 1 if falta < 0.4 else 0
		if parado > 30:
			break
	_piloto.modo = PilotoBitrem.Modo.PARADO
	await _quadros(120)
	var d := _patio.global_basis.inverse() * (t.global_transform * Vector3(0, 0, t.modelo.traseira) - _patio.doca(baia))
	_medidas.append("%s: a %.2f m da doca, %.2f m de lado, dobra de até %.1f° e no fim %.1f° entre as duas" % [onde, d.x, d.z, dobra, t.angulo_articulacao()])
	var folga := PatioCargas.FOLGA_DOCA[1 if Carreta.engate_assistido else 0]
	_conferir(t.na_doca and absf(d.z) < folga.y and t.angulo_articulacao() < 5.0 and t.global_basis.y.y > 0.99, "chega de ré %s (a %.2f m, %.2f m de lado, %.1f graus entre as duas)" % [onde, d.x, d.z, t.angulo_articulacao()])


func _engatar() -> void:
	_piloto.engatar = true
	await _quadros(3)
	_piloto.engatar = false
	await _quadros(2)


func _apertar() -> void:
	_piloto.mexer = true
	await _quadros(3)
	_piloto.mexer = false
	await _quadros(2)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
