extends Node
## Teste automático: um ControladorIA dirige o carro pela rota escolhida e o
## tempo da corrida é registrado. É o teste de regressão da física.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/autopiloto.tscn -- rota=asfalto prep=0 [modelo=kaizen_hayate]
## Sem modelo, usa o carro da garagem (o Vetra Sabiá, no save de teste).

const LIMITE_S := 300.0

var main: Node
var rota := "asfalto"
var prep := 0
var modelo := ""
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
		elif a.begins_with("modelo="):
			modelo = a.substr(7)
	Salvamento.modo_teste() # não mexe no save do jogador
	main = load("res://main.tscn").instantiate()
	main.com_rival = false # o teste mede só o carro do jogador
	add_child(main)


func _physics_process(delta: float) -> void:
	var carro: Carro = main.carro
	var corrida: GerenciadorCorrida = main.corrida
	if not _iniciado:
		_iniciado = true
		if modelo != "":
			carro.trocar_modelo(load("res://veiculos/dados/modelos/%s.tres" % modelo))
		main.escolher_preparacao(prep)
		var ia := ControladorIA.new()
		ia.caminho = (main.trecho as Trecho).linha_de_corrida(rota)
		carro.definir_controlador(ia)
		return
	t += delta
	var pos := carro.global_position
	var lat := absf(carro.linear_velocity.dot(carro.global_transform.basis.x))
	_max_lat = maxf(_max_lat, lat)
	_log_t += delta
	if _log_t >= 5.0:
		_log_t = 0.0
		print("t=%5.1f pos=(%6.1f,%5.1f,%6.1f) %5.1f km/h alvo=%5.1f marcha=%d piso=%s rodas=%d estado=%d" % [t, pos.x, pos.y, pos.z, carro.velocidade_kmh(), (carro.controlador as ControladorIA).velocidade_alvo, carro.marcha, carro.piso_atual, carro.rodas_no_chao, corrida.estado])
	if corrida.estado == GerenciadorCorrida.Estado.TERMINADA:
		print("RESULTADO carro=%s rota=%s prep=%s tempo=%.2f rota_detectada=%s max_lat=%.1f" % [carro.modelo.id(), rota, carro.preparacao.nome, corrida.tempo, corrida.rota, _max_lat])
		get_tree().quit()
	if t > LIMITE_S:
		print("TIMEOUT pos=", pos)
		get_tree().quit(1)
