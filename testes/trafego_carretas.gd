extends Node
## Teste de cada carreta no tráfego (docs/carretas.md, etapa 9): duas por vez, uma
## em cada faixa da rodovia, cheias, todas as do catálogo. O cavalo sai com ela,
## anda na faixa, de pé e alinhado, e para sem bater atrás de um carro parado; um
## bitrem vem com um 6x4. Solta a pista, ele segue; no fim da faixa, vem outra
## carreta no lugar, e a velha sai do mundo. Uma em que o jogador pôs algo dele
## não é trocada.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/trafego_carretas.tscn

const SABIA := preload("res://veiculos/dados/modelos/vetra_sabia.tres")

var _main: Node
var _mundo: VeiculosMundo
var _falhas: Array[String] = []
var _medidas: Array[String] = []


class Parado extends ControladorPiloto:
	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.freio_de_mao = true


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	_main.com_rival = false
	_main.com_veiculos_mundo = false
	add_child(_main)
	_main.carro.definir_controlador(Parado.new())
	_mundo = VeiculosMundo.new()
	_mundo.modelos = _main.garagem.modelos
	_mundo.rng.seed = 3
	add_child(_mundo)
	var todas := ModeloCarreta.carregar_todos()
	for i in range(0, todas.size(), 2):
		await _rodar(todas.slice(i, i + 2), todas)
	if _falhas.is_empty():
		print("TRAFEGO CARRETAS OK (%d carretas; %s)" % [todas.size(), "; ".join(_medidas)])
	else:
		for f in _falhas:
			print("FALHA: ", f)
		print("medidas: ", "; ".join(_medidas))
	get_tree().quit(0 if _falhas.is_empty() else 1)


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _rodar(par: Array, todas: Array[ModeloCarreta]) -> void:
	var trafegos: Array[Trafego] = []
	var obstaculos: Array[Carro] = []
	for k in par.size():
		_mundo.modelos_carreta = [par[k]]
		var t := Trafego.new()
		t.mundo = _mundo
		t.faixas = [_main.trecho.faixas_rodovia()[k]]
		t.por_faixa = 1
		t.com_carreta = 1
		t.carga = 1.0
		add_child(t)
		t.iniciar()
		trafegos.append(t)
	await _quadros(120 * 16)
	for k in par.size():
		var v := trafegos[k].veiculos[0]
		var c := v.carreta
		var id: String = par[k].id()
		_conferir(c != null and c.modelo == par[k] and _de_pe(v) and v.velocidade_kmh() > 40.0, "%s anda, de pé e alinhada (%.0f km/h, %s)" % [id, v.velocidade_kmh(), v.modelo.id()])
		if c == null:
			return
		_conferir((c.segunda != null) == (par[k].par != null) and (c.segunda == null or v.modelo.eh_6x4()), "%s: o bitrem vem inteiro, com um 6x4 (%s)" % [id, v.modelo.id()])
		for u in c.unidades():
			_conferir(u.peso_carga == u.modelo.carga_maxima or u.conteiner != "" or not u.carga.is_empty(), "%s leva carga" % u.modelo.id())
		# Um carro parado na faixa, 130 m à frente da origem do cavalo.
		var frente := -v.global_basis.z
		frente.y = 0.0
		var o := _mundo.estacionar(SABIA, Transform3D(Basis.looking_at(frente.normalized(), Vector3.UP), v.global_position + frente.normalized() * 130.0))
		obstaculos.append(o)
	await _quadros(60)
	var onde: Array = obstaculos.map(func(o: Carro) -> Vector3: return o.global_position)
	await _quadros(120 * 22)
	for k in par.size():
		var v := trafegos[k].veiculos[0]
		var vao := v.global_position.distance_to(obstaculos[k].global_position)
		_medidas.append("%s com %s, %.0f t, parou a %.0f m" % [par[k].id(), v.modelo.id(), (v.mass + v.carreta.massa_do_conjunto()) / 1000.0, vao])
		_conferir(absf(v.velocidade_kmh()) < 2.0 and _de_pe(v) and vao > 8.0 and vao < 32.0, "%s para atrás do carro (a %.1f m entre as origens, %.1f km/h)" % [par[k].id(), vao, v.velocidade_kmh()])
		_conferir(obstaculos[k].global_position.distance_to(onde[k]) < 0.3, "%s não empurra o carro parado" % par[k].id())
		_mundo.veiculos.erase(obstaculos[k])
		obstaculos[k].queue_free()
	await _quadros(120 * 4)
	# Perto do fim da faixa: volta ao começo com outra carreta.
	_mundo.modelos_carreta = todas
	var velhas: Array[Carreta] = []
	var minha: Carro = null
	for k in par.size():
		var v := trafegos[k].veiculos[0]
		_conferir(v.velocidade_kmh() > 3.0, "%s segue quando a pista fica livre" % par[k].id())
		velhas.append(v.carreta)
		if par[k].id() == "cegonha":
			# Um carro que não é dos outros, travado nela.
			minha = _main.carro
			_mundo.veiculos.erase(v.carreta.carga[0]["carro"])
		(v.controlador as ControladorTrafego).chegou = true
	var mais_lento := 0.0
	for i in 120 * 6:
		var t0 := Time.get_ticks_usec()
		await get_tree().physics_frame
		mais_lento = maxf(mais_lento, (Time.get_ticks_usec() - t0) / 1000.0)
	for k in par.size():
		var v := trafegos[k].veiculos[0]
		var f: PackedVector3Array = trafegos[k].faixas[0]
		var do_comeco := Vector2(v.global_position.x - f[0].x, v.global_position.z - f[0].z).length()
		if par[k].id() == "cegonha":
			_conferir(v.carreta == velhas[k] and minha != null, "com algo do jogador em cima, a carreta não é trocada")
		else:
			_conferir(not is_instance_valid(velhas[k]) and v.carreta != null, "%s sai do mundo, e vem outra" % par[k].id())
		_conferir(do_comeco < 140.0 and _de_pe(v), "de volta ao começo da faixa, de pé (%.0f m)" % do_comeco)
	_medidas.append("quadro mais lento na troca: %.0f ms" % mais_lento)
	for t in trafegos:
		var v := t.veiculos[0]
		_mundo.retirar_carreta(v.carreta)
		_mundo.veiculos.erase(v)
		v.queue_free()
		t.queue_free()
	for v in _mundo.veiculos:
		v.queue_free()
	_mundo.veiculos.clear()
	await _quadros(10)
	_conferir(_mundo.carretas.is_empty() and _mundo.veiculos.is_empty() and _mundo.get_child_count() == 0, "nada sobra no mundo (%d)" % _mundo.get_child_count())


func _de_pe(v: Carro) -> bool:
	if v.global_basis.y.y < 0.95 or v.carreta == null:
		return false
	for u in v.carreta.unidades():
		if u.global_basis.y.y < 0.95 or u.angulo_articulacao() > 12.0:
			return false
	return true


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
