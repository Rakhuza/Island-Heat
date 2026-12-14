extends Node
## Teste do nitro, na física: o carro com o kit esportivo acelera mais na reta
## da largada do que sem ele, gasta a garrafa, mostra a chama, não liga numa
## prova legal (nitro_bloqueado) e enche ao voltar à garagem. A recarga
## dirigindo bem (RecargaNitro) é conferida com um segundo carro: vácuo atrás
## dele andando, quase-batida (passa raspando e sai) e batida (encosta: não
## conta).
## Uso: godot --headless --path . --fixed-fps 120 res://testes/nitro.tscn

const MONTAGEM := preload("res://testes/dados/sabia_nitro.tres")
const SABIA := preload("res://veiculos/dados/modelos/vetra_sabia.tres")
const CENA_CARRO := preload("res://veiculos/carro/carro.tscn")
## Quadros acelerando em cada medida (4 s a 120 fps: até 50 km/h é a largada,
## em que o pneu limita com ou sem nitro).
const QUADROS_MEDIDA := 480


## Piloto do teste: acelera reto, com ou sem nitro.
class PilotoTeste extends ControladorPiloto:
	var acelerar := 0.0
	var nitro := false

	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.acelerar = acelerar
		comando.nitro = nitro


var main: Node
var _piloto := PilotoTeste.new()
var _outro: Carro
var _recarga := RecargaNitro.new()
var _quadro := 0
var _etapa := 0
var _inicio := 0
var _v_sem := 0.0
var _v_com := 0.0
var _viu_chama := false
var _falhas: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	main = load("res://main.tscn").instantiate()
	main.com_rival = false
	main.com_veiculos_mundo = false
	add_child(main)


func _physics_process(_delta: float) -> void:
	_quadro += 1
	if _quadro < 10:
		return
	var carro: Carro = main.carro
	var tr: Trecho = main.trecho
	var visual := carro.get_node("Visual") as CarroVisual
	match _etapa:
		0:
			carro.trocar_modelo(SABIA)
			carro.montar(MONTAGEM)
			carro.definir_controlador(_piloto)
			_conferir(carro.tem_nitro(), "com o kit, o carro tem nitro")
			_largar(carro, tr, false)
		1:
			if _quadro - _inicio >= QUADROS_MEDIDA:
				_v_sem = carro.velocidade_kmh()
				_conferir(is_equal_approx(carro.nitro_carga, 1.0), "sem apertar, a garrafa não gasta")
				_largar(carro, tr, true)
		2:
			_viu_chama = _viu_chama or (carro.nitro_ligado and visual.get_node("ChamaNitro").visible)
			if _quadro - _inicio >= QUADROS_MEDIDA:
				_v_com = carro.velocidade_kmh()
				_conferir(_v_com > _v_sem + 5.0, "com nitro acelera mais (%.1f contra %.1f km/h)" % [_v_com, _v_sem])
				_conferir(carro.nitro_carga < 0.8, "o nitro gasta a garrafa (%.2f)" % carro.nitro_carga)
				_conferir(_viu_chama, "chama no escape com o nitro ligado")
				carro.nitro_bloqueado = true
				_largar(carro, tr, true)
		3:
			if _quadro - _inicio >= 120:
				_conferir(not carro.nitro_ligado and is_equal_approx(carro.nitro_carga, 1.0), "nitro bloqueado não liga")
				carro.nitro_bloqueado = false
				carro.nitro_carga = 0.3
				_piloto.acelerar = 0.0
				_piloto.nitro = false
				main.voltar_garagem(false)
				_etapa = 4
				_inicio = _quadro
		4:
			if _quadro - _inicio >= 20:
				_conferir(is_equal_approx(carro.nitro_carga, 1.0), "a garrafa enche na garagem")
				_outro = CENA_CARRO.instantiate()
				_outro.modelo = SABIA
				main.add_child(_outro)
				_outro.global_transform = _a_frente(carro, Vector3(0, 0, -8.0))
				_etapa = 5
				_inicio = _quadro
		5:
			if _quadro - _inicio >= 30:
				var space := carro.get_world_3d().direct_space_state
				var frente := -carro.global_transform.basis.z
				_outro.linear_velocity = frente * 15.0
				_conferir(_recarga._no_vacuo(carro, space), "atrás de um carro andando: vácuo")
				# Raspando ao lado, com diferença de velocidade.
				_outro.teleportar(_a_frente(carro, Vector3(SABIA.tamanho_carroceria.x + 0.6, 0, 0)))
				_etapa = 6
				_inicio = _quadro
		6:
			if _quadro - _inicio >= 3:
				var space := carro.get_world_3d().direct_space_state
				_outro.linear_velocity = -carro.global_transform.basis.z * 15.0
				_conferir(is_zero_approx(_recarga._quase_batidas(carro, space)), "enquanto está ao lado, ainda não conta")
				_outro.teleportar(_a_frente(carro, Vector3(0, 0, -40.0)))
				_etapa = 7
				_inicio = _quadro
		7:
			if _quadro - _inicio >= 3:
				var space := carro.get_world_3d().direct_space_state
				_conferir(is_equal_approx(_recarga._quase_batidas(carro, space), RecargaNitro.POR_QUASE_BATIDA), "passou raspando: quase-batida")
				_outro.teleportar(_a_frente(carro, Vector3(SABIA.tamanho_carroceria.x * 0.9, 0, 0)))
				_etapa = 8
				_inicio = _quadro
		8:
			if _quadro - _inicio >= 2:
				var space := carro.get_world_3d().direct_space_state
				_outro.linear_velocity = -carro.global_transform.basis.z * 15.0
				_recarga._quase_batidas(carro, space)
				_outro.teleportar(_a_frente(carro, Vector3(0, 0, -40.0)))
				_etapa = 9
				_inicio = _quadro
		9:
			if _quadro - _inicio >= 3:
				var space := carro.get_world_3d().direct_space_state
				_conferir(is_zero_approx(_recarga._quase_batidas(carro, space)), "encostou: não é quase-batida")
				_terminar()


## Volta à vaga da largada, parado, e acelera (com ou sem nitro).
func _largar(carro: Carro, tr: Trecho, com_nitro: bool) -> void:
	carro.teleportar(tr.transform_largada())
	carro.encher_nitro()
	_piloto.acelerar = 1.0
	_piloto.nitro = com_nitro
	_etapa += 1
	_inicio = _quadro + 5


## Transform a partir do carro (x para a direita, z negativo para a frente).
func _a_frente(carro: Carro, local: Vector3) -> Transform3D:
	return Transform3D(carro.global_transform.basis, carro.global_transform * local)


func _terminar() -> void:
	if _falhas.is_empty():
		print("NITRO OK (4 s acelerando: %.1f km/h sem nitro, %.1f com)" % [_v_sem, _v_com])
		get_tree().quit()
	else:
		for f in _falhas:
			print("FALHA: ", f)
		get_tree().quit(1)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
