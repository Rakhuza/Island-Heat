extends Node
## Teste automático: um ControladorIA dirige o carro pela rota escolhida e o
## tempo da corrida é registrado. É o teste de regressão da física.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/autopiloto.tscn -- rota=asfalto [modelo=kaizen_hayate] [montagem=res://testes/dados/sabia_terra.tres] [aerofolio=kaizen_hayate_asa_gt] [aros=rali_branco]
## Sem modelo, usa o carro da garagem (o Vetra Sabiá, no save de teste). Sem
## montagem, o carro corre como sai de fábrica. aerofolio e aros põem peças de
## estilo que contam na física (pressão e arrasto; peso das rodas).

const LIMITE_S := 300.0

var main: Node
var rota := "asfalto"
var modelo := ""
var montagem := ""
var aerofolio := ""
var aros := ""
var t := 0.0
var _log_t := 0.0
var _iniciado := false
var _max_lat := 0.0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("rota="):
			rota = a.substr(5)
		elif a.begins_with("modelo="):
			modelo = a.substr(7)
		elif a.begins_with("montagem="):
			montagem = a.substr(9)
		elif a.begins_with("aerofolio="):
			aerofolio = a.substr(10)
		elif a.begins_with("aros="):
			aros = a.substr(5)
	Salvamento.modo_teste() # não mexe no save do jogador
	main = load("res://main.tscn").instantiate()
	main.com_rival = false
	main.com_veiculos_mundo = false # o teste mede só o carro do jogador
	add_child(main)


func _physics_process(delta: float) -> void:
	var carro: Carro = main.carro
	var corrida: GerenciadorCorrida = main.corrida
	if not _iniciado:
		_iniciado = true
		if modelo != "":
			carro.trocar_modelo(load("res://veiculos/dados/modelos/%s.tres" % modelo))
		if montagem != "":
			carro.montar(load(montagem))
		if aerofolio != "" or aros != "":
			var visual := Personalizacao.new()
			if aerofolio != "":
				visual.pecas["aerofolio"] = aerofolio
			if aros != "":
				visual.pecas["aros"] = aros
			carro.personalizar(visual)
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
		print("RESULTADO carro=%s montagem=%s aerofolio=%s rota=%s tempo=%.2f rota_detectada=%s max_lat=%.1f" % [carro.modelo.id(), montagem.get_file().get_basename() if montagem != "" else "fabrica", aerofolio if aerofolio != "" else "-", rota, corrida.tempo, corrida.rota, _max_lat])
		get_tree().quit()
	if t > LIMITE_S:
		print("TIMEOUT pos=", pos)
		get_tree().quit(1)
