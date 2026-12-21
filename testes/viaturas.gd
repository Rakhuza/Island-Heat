extends Node3D
## Teste das viaturas (docs/caminhoes.md, sexta leva), no jogo inteiro:
## - giroflex: J liga e desliga só nos veículos que o têm (a ambulância Montana
##   Vaqueano e o Eisenhardt Löschtrog); ligado, as duas fases acendem uma de
##   cada vez; continua ligado ao remontar o visual e desliga ao trocar por um
##   carro sem giroflex;
## - canhão do Löschtrog: começa vazio e não liga; enche na caixa d'água do
##   pátio de obras, como o pipa; andando, K liga o jato, que aparece saindo do
##   bico e molha o chão bem à frente do caminhão; ele fica mais leve; K desliga;
##   vazio, desliga sozinho.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/viaturas.tscn


class PilotoTeste extends ControladorPiloto:
	var acelerar := 0.0
	var frear := 0.0
	var mexer := false

	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.acelerar = acelerar
		comando.frear = frear
		comando.rampas = mexer


var _main: Node
var _piloto: PilotoTeste
var _falhas: Array[String] = []
var _medidas: Array[String] = []
var _avisos: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	Eventos.aviso.connect(func(texto: String) -> void: _avisos.append(texto))
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	_main.com_rival = false
	_main.com_veiculos_mundo = false
	add_child(_main)
	_piloto = PilotoTeste.new()
	_main.carro.definir_controlador(_piloto)
	await _quadros(30)
	_giroflex()
	await _canhao()
	if _falhas.is_empty():
		print("VIATURAS OK (%s)" % "; ".join(_medidas))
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


func _escolher(id: String) -> void:
	_main._on_carro_escolhido(_main.garagem.indice_de(id))
	_main.carro.definir_controlador(_piloto)


func _giroflex() -> void:
	var visual := _main.carro.get_node("Visual") as CarroVisual
	var tecla := InputEventAction.new()
	tecla.action = "giroflex"
	tecla.pressed = true

	_escolher("vetra_sabia")
	_conferir(not visual.tem_giroflex(), "o Sabiá não tem giroflex")
	_main._unhandled_input(tecla)
	_conferir(not visual.giroflex_ligado, "J não liga um giroflex que não existe")

	for id: String in ["montana_vaqueano", "eisenhardt_loschtrog"]:
		_escolher(id)
		_conferir(visual.tem_giroflex(), "%s tem giroflex" % id)
		_conferir(not visual._giroflex[0].is_empty() and not visual._giroflex[1].is_empty(), "%s: duas fases" % id)
		visual._process(0.1)
		_conferir(_brilho(visual, 0) == 0.0 and _brilho(visual, 1) == 0.0, "%s: apagado de saída" % id)
		_main._unhandled_input(tecla)
		_conferir(visual.giroflex_ligado and _avisos.back() == "Giroflex ligado", "%s: J liga" % id)
		var fases := {}
		for i in 12:
			visual._process(0.1)
			var f := visual.fase_giroflex()
			fases[f] = true
			_conferir(_brilho(visual, f) > 0.0 and _brilho(visual, 1 - f) == 0.0, "%s: uma fase por vez" % id)
		_conferir(fases.has(0) and fases.has(1), "%s: alterna as fases" % id)
		visual._remontar()
		_conferir(visual.giroflex_ligado, "%s: remontar mantém ligado" % id)
		_main._unhandled_input(tecla)
		visual._process(0.1)
		_conferir(not visual.giroflex_ligado and _brilho(visual, 0) == 0.0 and _brilho(visual, 1) == 0.0, "%s: J desliga" % id)

	_main._unhandled_input(tecla)
	_escolher("vetra_sabia")
	_conferir(not visual.giroflex_ligado, "trocar por um carro sem giroflex desliga")


func _brilho(visual: CarroVisual, fase: int) -> float:
	var maior := 0.0
	for mat: StandardMaterial3D in visual._giroflex[fase]:
		maior = maxf(maior, mat.emission_energy_multiplier)
	return maior


## Põe o caminhão no pátio, apontando para oeste, com o ponto `no_corpo` (a
## boca do tanque) a `desvio` (no pátio) da bica da água.
func _por(no_corpo: Vector3, desvio := Vector3.ZERO) -> void:
	var carro: Carro = _main.carro
	var bica: Vector3 = _main.trecho.patio_obras.bicas[Pipa.MATERIAL]
	var base := Basis(Vector3.UP, PI / 2.0)
	carro.teleportar(Transform3D(base, bica + desvio - base * Vector3(no_corpo.x, 0, no_corpo.z) + Vector3(0, 0.9, 0)))
	await _quadros(120)


func _canhao() -> void:
	var carro: Carro = _main.carro
	var patio: PatioObras = _main.trecho.patio_obras
	_escolher("eisenhardt_loschtrog")
	var c := carro.implemento as CanhaoAgua
	var m := carro.modelo.implemento as ModeloCanhao
	_conferir(c != null and c.carga == 0.0, "o Löschtrog começa vazio")
	await _apertar()
	_conferir(not c.aspergindo and _avisos.back().contains("vazio"), "vazio, o canhão não liga")

	await _por(m.boca)
	_conferir(c.carga > 0.0 and patio.carregando == Pipa.MATERIAL, "embaixo da bica, enche (%.0f kg)" % c.carga)
	_conferir(carro.global_basis.y.y > 0.99 and carro.rodas_no_chao == 4, "o caminhão cabe embaixo da caixa d'água")
	await _quadros(120 * 15)
	_conferir(is_equal_approx(c.carga, 4000.0) and patio.carregando == "", "o tanque enche (%.0f kg)" % c.carga)
	_conferir(_avisos.any(func(a: String) -> bool: return a.contains("K liga o canhão")), "o aviso fala do canhão")
	_conferir(is_equal_approx(carro.mass, carro.modelo.massa + 4000.0), "o caminhão pesa mais (%.0f kg)" % carro.mass)
	_medidas.append("estabilidade %.2f cheio" % carro.estabilidade())

	# Andando, K liga o jato: ele sai do bico e molha o chão à frente.
	await _por(m.boca, Vector3(40, 0, 6))
	_piloto.acelerar = 0.3
	await _quadros(120)
	await _apertar()
	_conferir(c.aspergindo and _avisos.back().contains("Canhão ligado"), "andando, K liga o canhão")
	await _quadros(120 * 5)
	var visual := carro.get_node("Visual") as CarroVisual
	_conferir(visual._caindo != null and visual._caindo.emitting, "o jato aparece")
	_conferir(visual._caindo != null and visual._caindo.position.is_equal_approx(m.bico), "o jato sai do bico")
	var saiu := 4000.0 - c.carga
	_medidas.append("%.0f kg em 5 s, a %.0f km/h" % [saiu, carro.velocidade_kmh()])
	_conferir(saiu > 140.0 and saiu < 200.0, "sai uns 33 kg por segundo (%.0f kg em 5 s)" % saiu)
	_conferir(is_equal_approx(carro.mass, carro.modelo.massa + c.carga), "fica mais leve")
	var rastro: RastroMolhado = _main.rastro
	_conferir(rastro._trechos.size() >= 3, "o chão fica molhado (%d trechos)" % rastro._trechos.size())
	var a_frente := -(carro.global_basis.inverse() * (rastro._ultimo - carro.global_position)).z
	_medidas.append("a água cai %.1f m à frente" % a_frente)
	_conferir(a_frente > 13.0 and a_frente < 22.0, "a água cai à frente do caminhão (%.1f m)" % a_frente)
	_conferir(absf(rastro._ultimo.y - carro.global_position.y) < 2.0, "a água cai no chão")
	_conferir(_main.montes.montes.is_empty(), "a água não vira monte")
	await _apertar()
	_conferir(not c.aspergindo and _avisos.back() == "Canhão desligado.", "K desliga o canhão")
	_piloto.acelerar = 0.0
	_piloto.frear = 1.0
	await _quadros(120 * 3)
	_piloto.frear = 0.0

	# Parado, esvazia até o fim e o canhão desliga sozinho.
	c.carregar(100.0, Pipa.MATERIAL)
	await _apertar()
	await _quadros(120 * 4)
	_conferir(c.carga == 0.0 and not c.aspergindo, "vazio, o canhão desliga sozinho")
	_conferir(is_equal_approx(carro.mass, carro.modelo.massa), "vazio, volta ao peso de fábrica")


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
