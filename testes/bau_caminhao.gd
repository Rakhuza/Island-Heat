extends Node3D
## Teste do baú de caminhão (docs/caminhoes.md, quinta leva), com o Tetsuyama
## Raichō e o Harlan Caribou, um depois do outro, no jogo inteiro: K abre as portas parado e com espaço atrás, e não
## andando; ele dá ré dirigindo até a doca de embarque, a chapa niveladora
## desce até o assoalho dele, e as duas fileiras entram, 3 t; o centro de
## massa vai para a frente com uma fileira só; as portas fecham sozinhas
## andando; encostado de portas fechadas, a doca avisa; no desembarque, os
## paletes saem; a carga fica com o caminhão pela garagem. As portas, os
## paletes e a hélice da máquina de frio aparecem no modelo.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/bau_caminhao.tscn


## Anda reto, para a frente ou de ré, na linha de um ponto e um sentido.
class PilotoReto extends ControladorPiloto:
	enum Modo { PARADO, FRENTE, RE }
	var modo := Modo.PARADO
	var km_h := 6.0
	var linha := Vector3.ZERO
	var rumo := Vector3.RIGHT
	var mexer := false

	func preencher(comando: ComandoPiloto, carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.rampas = mexer
		var v := absf(carro.velocidade_kmh())
		if modo == Modo.PARADO:
			comando.freio_de_mao = true
			return
		var sinal := 1.0 if modo == Modo.FRENTE else -1.0
		var d := linha + rumo * ((carro.global_position - linha).dot(rumo) + sinal * 8.0)
		var local := carro.global_transform.affine_inverse() * d
		var desvio := atan2(local.x, -local.z * sinal)
		comando.direcao = clampf(desvio * 2.0 * sinal, -1.0, 1.0)
		if modo == Modo.FRENTE:
			comando.acelerar = 0.5 if v < km_h else 0.0
		else:
			comando.frear = 0.4 if v < km_h else 0.0


var _main: Node
var _piloto: PilotoReto
var _patio: PatioCargas
var _falhas: Array[String] = []
var _medidas: Array[String] = []
var _avisos: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	Eventos.aviso.connect(func(texto: String) -> void: _avisos.append(texto))
	await _rodar()
	if _falhas.is_empty():
		print("BAU CAMINHAO OK (%s)" % "; ".join(_medidas))
	else:
		for f in _falhas:
			print("FALHA: ", f)
		print("medidas: ", "; ".join(_medidas))
	get_tree().quit(0 if _falhas.is_empty() else 1)


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _apertar() -> void:
	_piloto.mexer = true
	await _quadros(2)
	_piloto.mexer = false


## Põe o caminhão na linha da baia, de traseira para a doca, a `folga` metros dela.
func _por(baia: PatioCargas.Baia, folga: float) -> void:
	var carro: Carro = _main.carro
	var m := carro.modelo.implemento as ModeloBauCaminhao
	var base := _patio.global_basis * Basis(Vector3.UP, deg_to_rad(-90.0))
	carro.teleportar(Transform3D(base, _patio.doca(baia) + Vector3.UP * 0.62 - base * Vector3(0, 0, m.traseira + folga)))
	await _quadros(120)


## Da doca à traseira do baú, no pátio.
func _ate_a_doca(baia: PatioCargas.Baia) -> Vector3:
	var carro: Carro = _main.carro
	var m := carro.modelo.implemento as ModeloBauCaminhao
	return _patio.global_basis.inverse() * (carro.global_transform * Vector3(0, 0, m.traseira) - _patio.doca(baia))


func _re_ate(baia: PatioCargas.Baia) -> void:
	_piloto.linha = _patio.doca(baia)
	_piloto.rumo = _patio.global_basis.x
	_piloto.modo = PilotoReto.Modo.RE
	var parado := 0
	for i in 120 * 30:
		await get_tree().physics_frame
		var falta := _ate_a_doca(baia).x
		_piloto.km_h = 5.0 if falta > 3.0 else 2.0
		parado = parado + 1 if falta < 0.4 and absf(_main.carro.velocidade_kmh()) < 0.5 else 0
		if parado > 30:
			break
	_piloto.modo = PilotoReto.Modo.PARADO
	await _quadros(60)


func _rodar() -> void:
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	_main.com_rival = false
	_main.com_veiculos_mundo = false
	add_child(_main)
	_piloto = PilotoReto.new()
	_main.carro.definir_controlador(_piloto)
	await _quadros(30)
	_patio = _main.trecho.patio_cargas
	for id: String in ["tetsuyama_raicho", "harlan_caribou"]:
		var antes := _falhas.size()
		await _rodar_modelo(id)
		for i in range(antes, _falhas.size()):
			_falhas[i] = "%s: %s" % [id, _falhas[i]]


func _rodar_modelo(id: String) -> void:
	var carro: Carro = _main.carro
	_piloto.modo = PilotoReto.Modo.PARADO
	_main._on_carro_escolhido(_main.garagem.indice_de(id))
	await _quadros(4)
	var bau := carro.implemento as BauCaminhao
	var m := carro.modelo.implemento as ModeloBauCaminhao
	_conferir(bau != null and bau.carga == 0.0 and not bau.portas_abertas, "começa vazio e de portas fechadas")
	var visual := carro.get_node("Visual") as CarroVisual
	_conferir(visual._paletes != null and visual._ventoinha != null, "o modelo tem as portas, os paletes e a hélice")

	# Longe da doca, K abre as portas; andando, não mexe.
	await _por(PatioCargas.Baia.EMBARQUE, 6.0)
	_piloto.modo = PilotoReto.Modo.FRENTE
	_piloto.linha = carro.global_position
	_piloto.rumo = -carro.global_basis.z
	_piloto.km_h = 10.0
	await _quadros(120 * 2)
	await _apertar()
	_conferir(not bau.portas_abertas and _avisos.back().contains("Pare"), "andando, as portas não abrem")
	_piloto.modo = PilotoReto.Modo.PARADO
	await _por(PatioCargas.Baia.EMBARQUE, 6.0)
	var giro := visual._ventoinha.transform.basis
	await _apertar()
	await _quadros(int(120 * (CargaPaletes.DURACAO_PORTAS + 0.3)))
	_conferir(bau.portas_livres(), "parado, K abre as portas (%s)" % _avisos.back())
	var porta := carro.find_child("porta_d", true, false) as Node3D
	_conferir(porta != null and absf(porta.rotation.y) > deg_to_rad(90.0), "a porta gira até a lateral")
	_conferir(not visual._ventoinha.transform.basis.is_equal_approx(giro), "a hélice da máquina de frio gira")

	# Ré até a doca: a chapa desce e os paletes entram.
	await _re_ate(PatioCargas.Baia.EMBARQUE)
	var d := _ate_a_doca(PatioCargas.Baia.EMBARQUE)
	_medidas.append("%s de ré a %.2f m da doca e %.2f m de lado" % [id, d.x, d.z])
	_conferir(bau.na_doca, "chega de ré e encosta (a %.2f m, %.2f m de lado)" % [d.x, d.z])
	await _quadros(120)
	var inclinacao: float = _patio._inclinacao[PatioCargas.Baia.EMBARQUE]
	var piso := _patio.global_transform.affine_inverse() * (carro.global_transform * Vector3(0, m.piso, 0))
	var esperada := rad_to_deg(atan2(PatioCargas.ALTURA_DOCA - piso.y, PatioCargas.COMPRIMENTO_NIVELADORA))
	_medidas.append("chapa a %.0f graus" % inclinacao)
	_conferir(inclinacao > 5.0 and absf(inclinacao - esperada) < 2.0, "a chapa niveladora desce até o assoalho (%.0f graus, esperado %.0f)" % [inclinacao, esperada])
	_conferir(bau.carga > 0.0, "os paletes começam a entrar (%.0f kg)" % bau.carga)
	_conferir(is_equal_approx(bau.carga, bau.peso_da_fileira()), "uma fileira de cada vez (%.0f kg)" % bau.carga)
	var com_uma := carro.center_of_mass
	await _quadros(int(120 * (PatioCargas.SEGUNDOS_FILEIRA * m.fileiras + 1.0)))
	_conferir(is_equal_approx(bau.carga, m.carga_maxima), "todas as fileiras entram (%.0f kg)" % bau.carga)
	_conferir(is_equal_approx(carro.mass, carro.modelo.massa + m.carga_maxima), "o caminhão pesa mais")
	_conferir(com_uma.z < carro.center_of_mass.z - 0.2, "com uma fileira, o peso fica na frente")
	_conferir(_avisos.any(func(a: String) -> bool: return a.contains("Baú cheio")), "a doca avisa que encheu")

	# Saindo para a frente, as portas fecham sozinhas.
	_piloto.linha = carro.global_position
	_piloto.rumo = -carro.global_basis.z
	_piloto.modo = PilotoReto.Modo.FRENTE
	_piloto.km_h = 14.0
	await _quadros(120 * 5)
	_piloto.modo = PilotoReto.Modo.PARADO
	await _quadros(120)
	_conferir(not bau.portas_abertas and not bau.na_doca, "andando, as portas fecham sozinhas")

	# A carga segue o caminhão pela garagem.
	_main._on_carro_escolhido(0)
	_main._on_carro_escolhido(_main.garagem.indice_de(id))
	bau = carro.implemento as BauCaminhao
	_conferir(is_equal_approx(bau.carga, m.carga_maxima), "a garagem guarda a carga")

	# Encostado de portas fechadas, a doca avisa; abertas, descarrega.
	await _por(PatioCargas.Baia.DESEMBARQUE, 0.05)
	await _quadros(60)
	_conferir(bau.na_doca and _avisos.back().contains("portas fechadas"), "de portas fechadas, a doca avisa (%s)" % _avisos.back())
	await _por(PatioCargas.Baia.DESEMBARQUE, 4.0)
	await _apertar()
	await _quadros(int(120 * (CargaPaletes.DURACAO_PORTAS + 0.3)))
	await _re_ate(PatioCargas.Baia.DESEMBARQUE)
	await _quadros(int(120 * (PatioCargas.SEGUNDOS_FILEIRA * m.fileiras + 1.0)))
	_conferir(bau.carga == 0.0, "no desembarque, os paletes saem (%.0f kg)" % bau.carga)
	_conferir(is_equal_approx(carro.mass, carro.modelo.massa), "vazio, volta ao peso de fábrica")
	_conferir(carro.global_basis.y.y > 0.99, "o caminhão fica de pé")


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
