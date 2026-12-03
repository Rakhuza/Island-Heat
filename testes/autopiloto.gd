extends Node
## Teste automático: um ControladorIA dirige o carro pela rota escolhida e o
## tempo da corrida é registrado. É o teste de regressão da física.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/autopiloto.tscn -- rota=asfalto prep=0

const LIMITE_S := 300.0

var main: Node
var rota := "asfalto"
var prep := 0
var t := 0.0
var _log_t := 0.0
var _iniciado := false
var _max_lat := 0.0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("rota="):
			rota = a.substr(5)
		elif a.begins_with("prep="):
			prep = int(a.substr(5))
	main = load("res://main.tscn").instantiate()
	add_child(main)


## Linha de corrida: da garagem até o início da rota, a rota e o mirante.
func _montar_caminho(tr: Trecho) -> PackedVector3Array:
	var caminho := PackedVector3Array()
	if rota == "asfalto":
		for x in range(0, 90, 4):
			caminho.append(Vector3(x, 0, 0))
		caminho.append_array(tr.pontos_asfalto)
	else:
		caminho.append(Vector3(2, 0, 0))
		caminho.append(Vector3(3, 0, 8))
		for z in range(16, 150, 4):
			caminho.append(Vector3(0, 0, z))
		caminho.append_array(tr.pontos_terra)
	caminho.append(Trecho.MIRANTE)
	return caminho


func _physics_process(delta: float) -> void:
	var carro: Carro = main.carro
	var corrida: GerenciadorCorrida = main.corrida
	if not _iniciado:
		_iniciado = true
		main.escolher_preparacao(prep)
		var ia := ControladorIA.new()
		ia.caminho = _montar_caminho(main.trecho)
		carro.definir_controlador(ia)
		return
	t += delta
	var pos := carro.global_position
	var lat := absf(carro.linear_velocity.dot(carro.global_transform.basis.x))
	_max_lat = maxf(_max_lat, lat)
	_log_t += delta
	if _log_t >= 5.0:
		_log_t = 0.0
		print("t=%5.1f pos=(%6.1f,%5.1f,%6.1f) %5.1f km/h marcha=%d piso=%s rodas=%d estado=%d" % [t, pos.x, pos.y, pos.z, carro.velocidade_kmh(), carro.marcha, carro.piso_atual, carro.rodas_no_chao, corrida.estado])
	if corrida.estado == GerenciadorCorrida.Estado.TERMINADA:
		print("RESULTADO rota=%s prep=%s tempo=%.2f rota_detectada=%s max_lat=%.1f" % [rota, carro.preparacao.nome, corrida.tempo, corrida.rota, _max_lat])
		get_tree().quit()
	if t > LIMITE_S:
		print("TIMEOUT pos=", pos)
		get_tree().quit(1)
