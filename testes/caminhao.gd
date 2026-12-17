extends Node
## Teste da física de caminhão (docs/caminhoes.md, etapa 1): o tipo de veículo,
## o centro de massa e o freio motor de cada modelo, o número de marchas e o
## turbo de série. Nos dados: os carros de hoje continuam com os valores de
## sempre; o câmbio com outro número de marchas segue a curva do de referência;
## o turbo de série rende a ficha com a pressão cheia, e uma peça de turbo o
## substitui só quando rende mais. Na física: o carro usa o centro de massa do
## modelo; com mais freio motor, perde mais velocidade ao soltar o acelerador;
## o turbo de série enche aos poucos. No visual: os dois eixos de trás de um
## 6x4 (o Harlan Grizzly) ficam um à frente e um atrás do eixo da física e
## giram juntos.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/caminhao.tscn

const SABIA := preload("res://veiculos/dados/modelos/vetra_sabia.tres")
const GRIZZLY := preload("res://veiculos/dados/modelos/harlan_grizzly.tres")
## Quadros acelerando antes de soltar (2,5 s) e soltos até medir (1 s).
const QUADROS_ACELERANDO := 300
const QUADROS_SOLTO := 120
## Quadro, depois de começar a acelerar, em que a pressão do turbo é conferida
## (0,5 s, com o turbo de série de teste enchendo em 1 s).
const QUADRO_TURBO := 60


## Piloto do teste: acelera ou solta.
class PilotoTeste extends ControladorPiloto:
	var acelerar := 0.0

	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.acelerar = acelerar


var main: Node
var _piloto := PilotoTeste.new()
var _quadro := 0
var _inicio := 0
var _falhas: Array[String] = []
var _modelos: Array[ModeloCarro] = []
var _quedas: Array[float] = []
var _v_soltou := 0.0


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	_conferir_dados()
	main = load("res://main.tscn").instantiate()
	main.com_rival = false
	main.com_veiculos_mundo = false
	add_child(main)


## Um Sabiá com o turbo de série de teste: 20% a mais, enchendo em 1 s.
func _sabia_turbo() -> ModeloCarro:
	var m := SABIA.duplicate() as ModeloCarro
	m.turbo = 0.2
	m.atraso_turbo = 1.0
	return m


## Um Sabiá com centro de massa alto, freio motor de caminhão e 10 marchas.
func _sabia_caminhao() -> ModeloCarro:
	var m := SABIA.duplicate() as ModeloCarro
	m.tipo = ModeloCarro.Tipo.CAMINHAO
	m.centro_massa = Vector3(0, 0.3, 0)
	m.freio_motor = 0.3
	m.marchas = 10
	return m


func _acerto(modelo: ModeloCarro, montagem: Montagem = null) -> Preparacao:
	var m := montagem if montagem != null else Montagem.new()
	return m.preparacao_para(modelo).ajustada_para(modelo)


func _turbo(id_peca: String, id_marca: String) -> Montagem:
	var m := Montagem.new()
	m.instalar(PecaDesempenho.todas()[id_peca], MarcaPeca.todas()[id_marca])
	return m


func _conferir_dados() -> void:
	# Os carros não mudam (os caminhões têm os valores deles).
	for m in ModeloCarro.carregar_todos():
		if m.eh_caminhao():
			continue
		_conferir(m.centro_massa == ModeloCarro.CENTRO_MASSA_PADRAO, "%s: centro de massa de sempre" % m.id())
		_conferir(is_equal_approx(m.freio_motor, ModeloCarro.FREIO_MOTOR_PADRAO), "%s: freio motor de sempre" % m.id())
		_conferir(m.marchas == ModeloCarro.MARCHAS_PADRAO and _acerto(m).marchas.size() == ModeloCarro.MARCHAS_PADRAO,
			"%s: 5 marchas" % m.id())

	# Câmbio: com 5 marchas, as de referência; com 10, a mesma curva.
	_conferir(Preparacao.marchas_de_referencia(5) == PackedFloat32Array(Preparacao.MARCHAS_REFERENCIA),
		"5 marchas = as de referência")
	var dez := Preparacao.marchas_de_referencia(10)
	var crescem := true
	for i in range(1, dez.size()):
		crescem = crescem and dez[i] > dez[i - 1]
	_conferir(dez.size() == 10 and crescem and is_equal_approx(dez[9], Preparacao.VELOCIDADE_REFERENCIA),
		"10 marchas, crescendo até a velocidade de referência")
	var caminhao := _sabia_caminhao()
	var p_caminhao := _acerto(caminhao)
	_conferir(p_caminhao.marchas.size() == 10 and is_equal_approx(p_caminhao.marchas[9], _acerto(SABIA).marchas[4]),
		"o caminhão de teste tem 10 marchas, a última na velocidade da ficha")

	# Turbo de série: a ficha vale com a pressão cheia.
	var normal := _acerto(SABIA)
	var turbo := _sabia_turbo()
	var p := _acerto(turbo)
	_conferir(is_equal_approx(p.ganho_turbo, 0.2) and is_equal_approx(p.atraso_turbo, 1.0),
		"o turbo de série entra no acerto (%.2f, %.2f s)" % [p.ganho_turbo, p.atraso_turbo])
	_conferir(is_equal_approx(p.potencia_cheia(), normal.potencia_rodas),
		"com a pressão cheia, a potência é a da ficha (%.0f contra %.0f W)" % [p.potencia_cheia(), normal.potencia_rodas])
	_conferir(is_equal_approx(p.velocidade_final(), normal.velocidade_final()),
		"com a pressão cheia, a final é a da ficha")

	# Uma peça que rende menos não soma ao de série; uma que rende mais o substitui.
	var com_rua := _acerto(turbo, _turbo("sobrealimentacao_rua", "dustbowl"))
	_conferir(is_equal_approx(com_rua.ganho_turbo, 0.2) and is_equal_approx(com_rua.atraso_turbo, 1.0),
		"o turbo de rua (12%%) não soma ao de série de 20%% (%.2f)" % com_rua.ganho_turbo)
	var rovere := MarcaPeca.todas()["rovere"] as MarcaPeca
	var fator := rovere.rendimento * PecaDesempenho.FRACAO_SEM_ELETRONICA # sem ignição de competição
	var com_competicao := _acerto(turbo, _turbo("sobrealimentacao_competicao", "rovere"))
	_conferir(is_equal_approx(com_competicao.ganho_turbo, 0.4 * fator) and is_equal_approx(com_competicao.atraso_turbo, 2.0 / fator),
		"o turbo de competição substitui o de série (%.2f, %.2f s)" % [com_competicao.ganho_turbo, com_competicao.atraso_turbo])
	var turbinho := _sabia_turbo()
	turbinho.turbo = 0.05
	var com_compressor := _acerto(turbinho, _turbo("sobrealimentacao_compressor", "rovere"))
	_conferir(com_compressor.ganho_turbo > 0.05 and is_zero_approx(com_compressor.atraso_turbo),
		"um compressor que rende mais que o turbo de série entrega na hora")

	# Sem turbo de série, a peça soma como antes.
	var dustbowl := MarcaPeca.todas()["dustbowl"] as MarcaPeca
	var so_rua := _acerto(SABIA, _turbo("sobrealimentacao_rua", "dustbowl"))
	_conferir(is_equal_approx(so_rua.ganho_turbo, 0.12 * dustbowl.rendimento) and is_equal_approx(so_rua.atraso_turbo, 0.7 / dustbowl.rendimento),
		"sem turbo de série, o turbo de rua entra inteiro")


func _physics_process(_delta: float) -> void:
	_quadro += 1
	if _quadro < 10:
		return
	var carro: Carro = main.carro
	if _quadro == 10:
		var caminhao := _sabia_caminhao()
		carro.trocar_modelo(caminhao)
		_conferir(carro.center_of_mass == caminhao.centro_massa, "o carro usa o centro de massa do modelo")
		carro.trocar_modelo(SABIA)
		_conferir(carro.center_of_mass == ModeloCarro.CENTRO_MASSA_PADRAO, "e volta ao de sempre com um carro")
		_conferir_tandem(carro)
		carro.trocar_modelo(SABIA)
		_conferir(carro.inertia == Vector3.ZERO, "os carros continuam com a inércia das caixas de colisão")
		_modelos = [SABIA, caminhao, _sabia_turbo()]
		carro.definir_controlador(_piloto)
		_largar(carro)
		return
	var t := _quadro - _inicio
	if t == 0:
		_piloto.acelerar = 1.0
	elif t == QUADRO_TURBO and carro.modelo.turbo > 0.0:
		_conferir(carro.pressao_turbo > 0.3 and carro.pressao_turbo < 0.7,
			"o turbo de série enche aos poucos (%.2f em 0,5 s)" % carro.pressao_turbo)
	elif t == QUADROS_ACELERANDO:
		_v_soltou = carro.velocidade_kmh()
		_piloto.acelerar = 0.0
	elif t == QUADROS_ACELERANDO + QUADROS_SOLTO:
		_quedas.append(_v_soltou - carro.velocidade_kmh())
		if _quedas.size() < _modelos.size():
			_largar(carro)
			return
		_conferir(_quedas[1] > _quedas[0] * 2.0,
			"com freio motor de caminhão, perde mais velocidade solto (%.1f contra %.1f km/h em 1 s)" % [_quedas[1], _quedas[0]])
		_terminar()


## O 6x4: os eixos de trás do modelo em volta do eixo da física, girando juntos.
func _conferir_tandem(carro: Carro) -> void:
	carro.trocar_modelo(GRIZZLY)
	var visual := carro.get_node("Visual") as CarroVisual
	carro.giro_rodas[2] = 0.7
	visual._process(0.0)
	var i := carro.inertia
	_conferir(i.y > GRIZZLY.massa * 4.0, "o Grizzly usa a inércia do comprimento inteiro (%.0f kg·m²)" % i.y)
	var frente := visual.find_child("roda_te", true, false) as Node3D
	var tras := visual.find_child("roda_te2", true, false) as Node3D
	_conferir(frente != null and tras != null, "o Grizzly tem dois eixos atrás")
	if frente == null or tras == null:
		return
	var a := carro.to_local(frente.global_position)
	var b := carro.to_local(tras.global_position)
	_conferir(b.z - a.z > 1.1 and absf((a.z + b.z) * 0.5 - GRIZZLY.eixo_traseiro) < 0.02 and absf(a.y - b.y) < 0.001,
		"os dois eixos ficam em volta do eixo da física (%.2f e %.2f m)" % [a.z, b.z])
	_conferir(frente.global_basis.is_equal_approx(tras.global_basis) and absf(frente.global_basis.y.dot(carro.global_basis.y) - cos(0.7)) < 0.01,
		"as rodas dos dois eixos giram juntas")


## Volta à vaga, parado, com o próximo modelo.
func _largar(carro: Carro) -> void:
	_piloto.acelerar = 0.0
	carro.trocar_modelo(_modelos[_quedas.size()])
	carro.teleportar(main.trecho.transform_largada())
	_inicio = _quadro + 30


func _terminar() -> void:
	if _falhas.is_empty():
		print("CAMINHAO OK (solto 1 s: %.1f km/h de carro, %.1f com freio motor de caminhão)" % [_quedas[0], _quedas[1]])
		get_tree().quit()
	else:
		for f in _falhas:
			print("FALHA: ", f)
		get_tree().quit(1)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
