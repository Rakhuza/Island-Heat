extends Node
## Teste automático: dirige o carro pela rota escolhida e registra o tempo.
## Uso: godot --path . res://testes/autopiloto.tscn -- rota=asfalto prep=0

var main: Node
var rota := "asfalto"
var prep := 0
var caminho := PackedVector3Array()
var t := 0.0
var _log_t := 0.0
var _iniciado := false
var _max_lat := 0.0
var _resets := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("rota="):
			rota = a.substr(5)
		elif a.begins_with("prep="):
			prep = int(a.substr(5))
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)


func _montar_caminho() -> void:
	var tr: Trecho = main.trecho
	if rota == "asfalto":
		for x in range(0, 90, 4):
			caminho.append(Vector3(x, 0, 0))
		caminho.append_array(tr.pontos_asfalto)
		caminho.append(Trecho.MIRANTE)
	else:
		caminho.append(Vector3(2, 0, 0))
		caminho.append(Vector3(3, 0, 8))
		for z in range(16, 150, 4):
			caminho.append(Vector3(0, 0, z))
		caminho.append_array(tr.pontos_terra)
		caminho.append(Trecho.MIRANTE)


func _physics_process(delta: float) -> void:
	if not _iniciado:
		_iniciado = true
		main.indice_prep = prep
		main.carro.aplicar_preparacao(main.PREPARACOES[prep])
		_montar_caminho()
		return
	t += delta
	var carro: Carro = main.carro
	var pos := carro.global_position
	# ponto mais próximo
	var melhor := 0
	var md := 1e9
	for i in caminho.size():
		var d := Vector2(caminho[i].x - pos.x, caminho[i].z - pos.z).length_squared()
		if d < md:
			md = d
			melhor = i
	var vel := carro.linear_velocity.length()
	var olhar := 8.0 + vel * 0.5
	var alvo := caminho[caminho.size() - 1]
	var acum := 0.0
	for i in range(melhor, caminho.size() - 1):
		acum += caminho[i].distance_to(caminho[i + 1])
		if acum > olhar:
			alvo = caminho[i + 1]
			break
	var frente := -carro.global_transform.basis.z
	frente.y = 0
	var para := alvo - pos
	para.y = 0
	var ang := rad_to_deg(frente.normalized().signed_angle_to(para.normalized(), Vector3.UP))
	# signed_angle_to com eixo UP: positivo = à esquerda
	var dir := clampf(-ang / 20.0, -1.0, 1.0)
	# velocidade-alvo pela curvatura à frente
	var curva := 0.0
	var a0 := melhor
	var a1 := mini(melhor + 12, caminho.size() - 1)
	var a2 := mini(melhor + 30, caminho.size() - 1)
	if a2 > a1 and a1 > a0:
		var d1 := caminho[a1] - caminho[a0]
		var d2 := caminho[a2] - caminho[a1]
		d1.y = 0
		d2.y = 0
		if d1.length() > 0.1 and d2.length() > 0.1:
			curva = rad_to_deg(d1.angle_to(d2))
	# Velocidade de curva cresce com a raiz da aderência disponível (como um piloto faria).
	var mu := carro.preparacao.aderencia_no(carro.piso_atual)
	var v_curva := 52.0 * sqrt(mu / 1.3)
	var v_alvo := lerpf(165.0, v_curva, clampf(curva / 70.0, 0.0, 1.0))
	var kmh := carro.velocidade_kmh()
	_soltar()
	if dir > 0:
		Input.action_press("direita", dir)
	elif dir < 0:
		Input.action_press("esquerda", -dir)
	if kmh < v_alvo:
		Input.action_press("acelerar", 1.0)
	elif kmh > v_alvo + 8:
		Input.action_press("frear", clampf((kmh - v_alvo) / 30.0, 0.2, 1.0))

	var lat := absf(carro.linear_velocity.dot(carro.global_transform.basis.x))
	_max_lat = maxf(_max_lat, lat)
	_log_t += delta
	if _log_t >= 5.0:
		_log_t = 0.0
		print("t=%5.1f pos=(%6.1f,%5.1f,%6.1f) %5.1f km/h marcha=%d piso=%s rodas=%d estado=%d" % [t, pos.x, pos.y, pos.z, kmh, carro.marcha, carro.piso_atual, carro.rodas_no_chao, main.estado])
	if main.estado == 2:
		print("RESULTADO rota=%s prep=%s tempo=%.2f rota_detectada=%s max_lat=%.1f" % [rota, main.PREPARACOES[prep].nome, main.tempo, main.rota, _max_lat])
		get_tree().quit()
	if t > 300.0:
		print("TIMEOUT pos=", pos)
		get_tree().quit()


func _soltar() -> void:
	for a in ["direita", "esquerda", "acelerar", "frear"]:
		Input.action_release(a)
