extends Node
## Teste da largada, na física, com o Castellani Rocca (potente: patina) na
## reta da garagem, que é de asfalto: sem controle de largada, a roda patina e
## o carro sai mais devagar; com o controle e o giro baixo (o do asfalto), sai
## mais rápido do que com o giro alto (o da terra), e nos dois casos sem patinar.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/largada.tscn

const ROCCA := preload("res://veiculos/dados/modelos/castellani_rocca.tres")
## Quadros acelerando em cada largada (2 s a 120 fps).
const QUADROS_MEDIDA := 240


## Piloto do teste: acelera reto.
class PilotoTeste extends ControladorPiloto:
	var acelerar := 0.0

	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.acelerar = acelerar


var main: Node
var _piloto := PilotoTeste.new()
var _quadro := 0
var _inicio := 0
## Montagens a testar, em ordem, e a velocidade de cada uma depois de 2 s.
var _montagens: Array[Montagem] = []
var _velocidades: Array[float] = []
var _patinou: Array[bool] = []
var _falhas: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	main = load("res://main.tscn").instantiate()
	main.com_rival = false
	main.com_veiculos_mundo = false
	add_child(main)
	_montagens.append(Montagem.new())
	for giro: float in [-0.5, 1.0]:
		var m := Montagem.new()
		m.instalar(PecaDesempenho.todas()["controle_largada_competicao"], MarcaPeca.todas()["dustbowl"])
		m.ajustes = {"giro_largada": giro}
		_montagens.append(m)


func _physics_process(_delta: float) -> void:
	_quadro += 1
	if _quadro < 10:
		return
	var carro: Carro = main.carro
	if _quadro == 10:
		carro.trocar_modelo(ROCCA)
		carro.definir_controlador(_piloto)
		_largar(carro)
		return
	if _quadro < _inicio:
		return
	_patinou[-1] = _patinou[-1] or carro.patinando
	if _quadro - _inicio < QUADROS_MEDIDA:
		return
	_velocidades.append(carro.velocidade_kmh())
	if _velocidades.size() < _montagens.size():
		_largar(carro)
		return
	var sem := _velocidades[0]
	var giro_baixo := _velocidades[1]
	var giro_alto := _velocidades[2]
	_conferir(_patinou[0], "sem controle, o Rocca patina na largada")
	_conferir(not _patinou[1] and not _patinou[2], "com controle, não patina")
	_conferir(giro_baixo > giro_alto and giro_alto > sem,
		"giro baixo > giro alto > sem controle (%.1f, %.1f, %.1f km/h)" % [giro_baixo, giro_alto, sem])
	if _falhas.is_empty():
		print("LARGADA OK (2 s: %.1f km/h sem controle, %.1f com giro alto, %.1f com giro baixo)" % [sem, giro_alto, giro_baixo])
		get_tree().quit()
	else:
		for f in _falhas:
			print("FALHA: ", f)
		get_tree().quit(1)


## Volta à vaga, parado, com a próxima montagem, e acelera.
func _largar(carro: Carro) -> void:
	_piloto.acelerar = 0.0
	carro.montar(_montagens[_velocidades.size()])
	carro.teleportar(main.trecho.transform_largada())
	_patinou.append(false)
	_inicio = _quadro + 30
	# Acelera só depois de parar na vaga (a largada começa parada).
	get_tree().create_timer(0.2, true, true).timeout.connect(func() -> void: _piloto.acelerar = 1.0)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
