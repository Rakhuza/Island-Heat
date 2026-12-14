extends Node
## Teste do turbo, do compressor e da redução de peso, na física: a pressão do
## turbo esportivo enche aos poucos acelerando e cai ao soltar; a do compressor
## enche na hora; o carro com alívio de competição fica mais leve.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/turbo.tscn

const SABIA := preload("res://veiculos/dados/modelos/vetra_sabia.tres")
const TURBO := preload("res://testes/dados/sabia_turbo.tres")
const ALIVIO := preload("res://testes/dados/sabia_alivio.tres")


## Piloto do teste: acelera ou solta.
class PilotoTeste extends ControladorPiloto:
	var acelerar := 0.0

	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.acelerar = acelerar


var main: Node
var _piloto := PilotoTeste.new()
var _quadro := 0
var _falhas: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	main = load("res://main.tscn").instantiate()
	main.com_rival = false
	main.com_veiculos_mundo = false
	add_child(main)


func _physics_process(_delta: float) -> void:
	_quadro += 1
	var carro: Carro = main.carro
	match _quadro:
		10:
			carro.trocar_modelo(SABIA)
			carro.montar(TURBO)
			carro.definir_controlador(_piloto)
			_conferir(is_zero_approx(carro.pressao_turbo), "parado, o turbo está vazio")
			_piloto.acelerar = 1.0
		# 0,5 s acelerando (o turbo esportivo da Tengu enche em 1,2 s).
		70:
			_conferir(carro.pressao_turbo > 0.3 and carro.pressao_turbo < 0.6, "o turbo enche aos poucos (%.2f em 0,5 s)" % carro.pressao_turbo)
		250:
			_conferir(is_equal_approx(carro.pressao_turbo, 1.0), "acelerando mais de 1,2 s, o turbo fica cheio")
			_piloto.acelerar = 0.0
		310:
			_conferir(is_zero_approx(carro.pressao_turbo), "ao soltar, a pressão cai")
			var compressor := Montagem.new()
			compressor.instalar(PecaDesempenho.todas()["sobrealimentacao_compressor"], MarcaPeca.todas()["dustbowl"])
			carro.montar(compressor)
			_piloto.acelerar = 1.0
		312:
			_conferir(is_equal_approx(carro.pressao_turbo, 1.0), "o compressor entrega na hora")
			carro.montar(ALIVIO)
			_conferir(is_equal_approx(carro.mass, SABIA.massa * (1.0 - 0.12 * 1.06)), "alívio de competição: o carro fica mais leve (%.0f kg)" % carro.mass)
			carro.montar(null)
			_conferir(is_equal_approx(carro.mass, SABIA.massa), "de fábrica, a massa volta à do modelo")
			if _falhas.is_empty():
				print("TURBO OK")
				get_tree().quit()
			else:
				for f in _falhas:
					print("FALHA: ", f)
				get_tree().quit(1)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
