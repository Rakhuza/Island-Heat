extends Node
## Teste automático: um ControladorIA dirige o carro pela rota escolhida e o
## tempo da corrida é registrado. É o teste de regressão da física.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/autopiloto.tscn -- rota=asfalto [modelo=kaizen_hayate] [montagem=res://testes/dados/sabia_terra.tres] [aerofolio=kaizen_hayate_asa_gt] [aros=rali_branco] [carreta=cegonha [carga=4]] [carreta=bitrem_dianteira segunda=bitrem_traseira cheia=1]
## Sem modelo, usa o carro da garagem (o Vetra Sabiá, no save de teste). Sem
## montagem, o carro corre como sai de fábrica. aerofolio e aros põem peças de
## estilo que contam na física (pressão e arrasto; peso das rodas).
## carreta engata a carreta no caminhão (que larga 9 m à frente da vaga, para
## ela caber fora da garagem), com `carga` carros sorteados (semente fixa)
## travados nela; segunda engata outra atrás (bitrem) e cheia põe a carga a
## granel no máximo. As carretas de caixas ficam em testes/dados/carretas/. O
## teste falha se uma carreta tombar, fizer o L (mais de 100°) ou se soltar.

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
var carreta_id := ""
var segunda_id := ""
var cheia := false
var carga := 0
var _carreta: Carreta
var _segunda: Carreta
var _espera := 0
var _max_articulacao := 0.0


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
		elif a.begins_with("carreta="):
			carreta_id = a.substr(8)
		elif a.begins_with("segunda="):
			segunda_id = a.substr(8)
		elif a.begins_with("cheia="):
			cheia = a.substr(6) != "0"
		elif a.begins_with("carga="):
			carga = int(a.substr(6))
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
		if carreta_id != "":
			_montar_carreta(carro)
			return
		_largar(carro)
		return
	if _espera > 0:
		_espera -= 1
		if _espera == 0:
			_carreta.engatar(carro, true)
			if _segunda != null:
				_segunda.engatar_na_carreta(_carreta, true)
			_largar(carro)
		return
	if _carreta != null:
		_max_articulacao = maxf(_max_articulacao, _carreta.articulacao_maxima())
		if OS.has_environment("DEPURAR") and Engine.get_physics_frames() % 15 == 0:
			var ia := carro.controlador as ControladorIA
			print("  %5.1f (%6.1f,%6.1f) %5.1f km/h alvo %5.1f art %4.0f° acel %.2f freio %.2f dir %.2f estab %.2f/%.2f rodas %d/%d" % [t, carro.global_position.x, carro.global_position.z, carro.velocidade_kmh(), ia.velocidade_alvo, _carreta.articulacao_maxima(), carro.comando.acelerar, carro.comando.frear, carro.comando.direcao, carro.estabilidade(), _carreta.estabilidade_do_conjunto(), carro.rodas_no_chao, _carreta.rodas_no_chao])
		var de_pe := 1.0
		for u in _carreta.unidades():
			de_pe = minf(de_pe, u.global_basis.y.y)
		if de_pe < 0.7 or _max_articulacao > 100.0 or not _carreta.engatada():
			print("TOMBOU carreta: articulação %.0f°, de pé %.2f, engatada %s, em %s" % [_max_articulacao, de_pe, _carreta.engatada(), _carreta.global_position])
			get_tree().quit(1)
			return
	_passo(carro, corrida, delta)


## O caminhão 9 m à frente da vaga e a carreta atrás dele, sobre os pés,
## com a carga; engata depois que a carga assenta e trava.
func _montar_carreta(carro: Carro) -> void:
	var t := Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0)), Vector3(9.0, 1.2, 0.0))
	carro.global_transform = t
	carro.teleportar(t)
	var mundo := VeiculosMundo.new()
	mundo.modelos = ModeloCarro.carregar_todos()
	mundo.rng.seed = 11
	main.add_child(mundo)
	var pino := t * carro.modelo.quinta_roda
	pino.y = 1.32
	_carreta = mundo.estacionar_carreta(_modelo_carreta(carreta_id), Transform3D(t.basis, pino), carga)
	if segunda_id != "":
		pino += t.basis * _carreta.modelo.quinta_roda
		_segunda = mundo.estacionar_carreta(_modelo_carreta(segunda_id), Transform3D(t.basis, pino))
	if cheia:
		for u: Carreta in mundo.carretas:
			if u.modelo.leva_conteiner:
				u.definir_conteiner("portomar") # o mais pesado
			else:
				u.definir_peso_carga(u.modelo.carga_maxima)
	_espera = 240


## Uma carreta do jogo ou, se não houver, uma de caixas dos testes.
func _modelo_carreta(id: String) -> ModeloCarreta:
	var caminho := "res://veiculos/dados/carretas/%s.tres" % id
	return load(caminho if ResourceLoader.exists(caminho) else "res://testes/dados/carretas/%s.tres" % id)


func _largar(carro: Carro) -> void:
	var ia := ControladorIA.new()
	ia.caminho = (main.trecho as Trecho).linha_de_corrida(rota)
	carro.definir_controlador(ia)


func _passo(carro: Carro, corrida: GerenciadorCorrida, delta: float) -> void:
	t += delta
	var pos := carro.global_position
	var lat := absf(carro.linear_velocity.dot(carro.global_transform.basis.x))
	_max_lat = maxf(_max_lat, lat)
	_log_t += delta
	if _log_t >= 5.0:
		_log_t = 0.0
		print("t=%5.1f pos=(%6.1f,%5.1f,%6.1f) %5.1f km/h alvo=%5.1f marcha=%d piso=%s rodas=%d estado=%d" % [t, pos.x, pos.y, pos.z, carro.velocidade_kmh(), (carro.controlador as ControladorIA).velocidade_alvo, carro.marcha, carro.piso_atual, carro.rodas_no_chao, corrida.estado])
	if corrida.estado == GerenciadorCorrida.Estado.TERMINADA:
		print("RESULTADO carro=%s montagem=%s aerofolio=%s rota=%s tempo=%.2f rota_detectada=%s max_lat=%.1f%s" % [carro.modelo.id(), montagem.get_file().get_basename() if montagem != "" else "fabrica", aerofolio if aerofolio != "" else "-", rota, corrida.tempo, corrida.rota, _max_lat,
			" carreta=%s carga=%d peso=%.0f articulacao_max=%.0f" % [carreta_id + ("+" + segunda_id if segunda_id != "" else ""), _carreta.carga.size(), _carreta.massa_do_conjunto(), _max_articulacao] if _carreta != null else ""])
		get_tree().quit()
	if t > LIMITE_S:
		print("TIMEOUT pos=", pos)
		get_tree().quit(1)
