extends Node
## Teste do porta-contêiner e do pórtico (docs/carretas.md, etapa 6), no jogo
## inteiro e dirigindo: um save antigo ganha a carreta na vaga e a pilha do
## terminal; o Harlan Grizzly a engata e para embaixo do pórtico; K abre as
## travas e ele põe o contêiner que espera há mais tempo; ele dá a volta, para
## virado para o outro lado e K o devolve à pilha. Também: longe do pórtico K só
## avisa; saindo no meio, o contêiner volta para a pilha e o save nunca perde
## nem repete um; sem cavalo e torta; e a ordem em que os quatro saem.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/conteiner.tscn

const GRIZZLY := preload("res://veiculos/dados/modelos/harlan_grizzly.tres")
const TODOS := ["alisios", "maranta", "portomar", "salinas"]
## Pontos no pátio (X, Z): da vaga ao pórtico, para oeste, e dele de volta pelo
## fundo do pátio, para leste.
const ATE_O_PORTICO: Array[Vector2] = [Vector2(44, -52), Vector2(54, -57), Vector2(57, -67), Vector2(53, -77), Vector2(44, -82), Vector2(-60, -82)]


## Segue os pontos devagar até a parada mandar.
class PilotoPontos extends ControladorPiloto:
	var pontos: Array[Vector3] = []
	## O ponto que ficou para trás: no último trecho, segue a linha dele ao fim.
	var de := Vector3.INF
	var km_h := 10.0
	var mexer := false
	var engatar := false

	func preencher(comando: ComandoPiloto, carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.rampas = mexer
		comando.engatar = engatar
		var v := carro.velocidade_kmh()
		if pontos.is_empty():
			comando.frear = 0.6 if v > 1.5 else 0.0
			comando.freio_de_mao = v <= 1.5
			return
		var local := carro.global_transform.affine_inverse() * pontos[0]
		if pontos.size() > 1 and Vector2(local.x, local.z).length() < 6.0:
			de = pontos.pop_front()
			return
		if pontos.size() == 1 and de != Vector3.INF:
			var rumo := (pontos[0] - de).normalized()
			local = carro.global_transform.affine_inverse() * (de + rumo * ((carro.global_position - de).dot(rumo) + 12.0))
		comando.direcao = clampf(atan2(local.x, -local.z) * 2.5, -1.0, 1.0)
		if v < km_h:
			comando.acelerar = 0.5
		elif v > km_h + 3.0:
			comando.frear = 0.3


var _main: Node
var _piloto: PilotoPontos
var _patio: PatioCargas
var _portico: PorticoConteineres
var _falhas: Array[String] = []
var _medidas: Array[String] = []
var _avisos: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	Carreta.engate_assistido = false
	Eventos.aviso.connect(func(texto: String) -> void: _avisos.append(texto))
	await _rodar()
	if _falhas.is_empty():
		print("CONTEINER OK (%s)" % "; ".join(_medidas))
	else:
		for f in _falhas:
			print("FALHA: ", f)
		print("medidas: ", "; ".join(_medidas))
	get_tree().quit(0 if _falhas.is_empty() else 1)


func _abrir() -> void:
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	_main.com_rival = false
	_main.com_veiculos_mundo = false
	add_child(_main)
	_patio = _main.trecho.patio_cargas
	_portico = _patio.portico
	_piloto = PilotoPontos.new()
	_main.carro.definir_controlador(_piloto)
	await _quadros(60)


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


## Até a condição valer, ou 60 segundos.
func _esperar(pronto: Callable) -> void:
	for i in 120 * 60:
		if pronto.call():
			return
		await get_tree().physics_frame


func _engatar() -> void:
	await _quadros(120)
	_piloto.engatar = true
	await _quadros(3)
	_piloto.engatar = false


func _apertar() -> void:
	_piloto.mexer = true
	await _quadros(3)
	_piloto.mexer = false
	await _quadros(2)


func _rodar() -> void:
	# Um save de antes do terminal, só com a cegonha.
	Salvamento.gravar("carretas", {"lista": [{"modelo": "cegonha", "posicao": [-60.0, 1.32, 230.0], "angulo": 0.0, "rampas": 0}]})
	await _abrir()
	var carro: Carro = _main.carro
	var c: Carreta = _main.carretas[5]
	var m := c.modelo
	_conferir(m.id() == "porta_conteiner" and c.rodas_no_chao == 6 and c.velocidade_kmh() < 0.5 and c.global_basis.y.y > 0.999, "o porta-contêiner espera na vaga, parado sobre os pés")
	_conferir(c.conteiner == "" and c.descrever_carga() == "" and is_equal_approx(c.mass, 5500.0), "vazio")
	_conferir(_portico.para_lista().size() == 4 and _tudo() == TODOS, "e a pilha do terminal tem os quatro contêineres")
	var trava := c.find_child("trava_3", true, false) as Node3D
	_conferir(absf(trava.position.x + 1.138) < 0.01 and absf(trava.position.y - 0.13) < 0.01 and absf(trava.position.z - 11.672) < 0.01 and is_zero_approx(trava.rotation.y), "as travas ficam no lugar das cantoneiras, fechadas")

	# Engata; longe do pórtico, K só avisa.
	carro.trocar_modelo(GRIZZLY)
	_por_na_frente(carro, c)
	await _engatar()
	_conferir(carro.carreta == c and _avisos[-1].contains("K chama o pórtico"), "o Grizzly engata o porta-contêiner (%s)" % _avisos[-1])
	await _apertar()
	_conferir(not c.pediu_portico and _avisos[-1].begins_with("Pare com a carreta embaixo do pórtico"), "longe do pórtico, K diz onde parar")
	var vazia := c.estabilidade()

	# Dirigindo até o pórtico: só trabalha quando o jogador pede.
	var pontos: Array[Vector3] = []
	for p in ATE_O_PORTICO:
		pontos.append(_patio.global_transform * Vector3(p.x, 0.0, p.y))
	var dobra := await _ir(c, pontos, _portico.global_position, m.carga_base, "na ida")
	_conferir(dobra < 75.0, "a volta cabe sem fazer o L (%.0f graus)" % dobra)
	_medidas.append("maior dobra: %.0f°" % dobra)
	_conferir(_avisos[-1] == "Embaixo do pórtico: K põe um contêiner.", "parado, o jogo ensina o K (%s)" % _avisos[-1])
	await _quadros(120)
	_conferir(not _portico.trabalhando, "e o pórtico espera o pedido")
	await _apertar()
	_conferir(c.pediu_portico and _avisos[-1].begins_with("O pórtico vai pôr"), "K o chama")
	await _apertar()
	_conferir(_avisos[-1].begins_with("O pórtico já está trabalhando"), "de novo, só pede para esperar")
	await _quadros(120)
	_conferir(c.conteiner == "" and is_equal_approx(c.mass, 5500.0), "nada pesa antes de o contêiner assentar")
	var abriu := false
	var repetiu := false
	var baixo := INF
	var t := 0.0
	while c.conteiner == "" and t < 40.0:
		await get_tree().physics_frame
		t += 1.0 / 120.0
		abriu = abriu or trava.rotation.y > 1.5
		repetiu = repetiu or _tudo() != TODOS
		# No caminho, por cima da pilha e da cabine.
		if _portico._passo == PorticoConteineres.Passo.LEVAR:
			baixo = minf(baixo, _portico._garra.y - ModeloConteiner.TAMANHO.y)
	_medidas.append("põe em %.0f s" % (t + 1.0))
	_conferir(abriu, "as travas abrem antes")
	_conferir(baixo > 5.5, "ele passa por cima da pilha (%.2f m)" % baixo)
	_conferir(c.conteiner == "alisios" and is_equal_approx(c.mass, 24000.0) and c.descrever_carga() == "contêiner da Alísios, 18,5 t", "põe o que espera há mais tempo, com o peso dele (%s, %.0f kg)" % [c.conteiner, c.mass])
	_conferir(_avisos[-1].begins_with("Na carreta: contêiner da Alísios"), "e avisa (%s)" % _avisos[-1])
	_conferir(not repetiu and _tudo() == TODOS and _salvo().get("conteiner", "") == "alisios" and _no_save_da_pilha() == 3, "em nenhum momento o save perde ou repete um contêiner")
	var v := c.get_node("VisualConteiner") as Node3D
	_conferir(v.position.distance_to(m.carga_base) < 0.001 and (v.find_child("armador_2", true, false) as Node3D).visible and not (v.find_child("armador_1", true, false) as Node3D).visible, "aparece em cima das travas, com a marca certa")
	await _quadros(180)
	_conferir(is_zero_approx(trava.rotation.y) and c.lona_livre() == false, "as travas fecham")
	_medidas.append("estabilidade: %.2f vazia, %.2f com 18,5 t" % [vazia, c.estabilidade()])
	_conferir(c.estabilidade() < vazia - 0.1 and c.global_basis.y.y > 0.999, "carregado, tomba mais fácil")

	# Anda com ele e volta, virado para leste; K devolve.
	await _esperar(func() -> bool: return not _portico.trabalhando)
	pontos = [_patio.global_transform * Vector3(-12, 0, -82), _patio.global_transform * Vector3(-50, 0, -82)]
	await _ir(c, pontos, _portico.global_position - _patio.global_basis.x * 18.0, m.carga_base, "saindo")
	_conferir(c.conteiner == "alisios" and not c.no_portico and c.global_basis.y.y > 0.999, "anda com o contêiner preso")
	await _apertar()
	_conferir(not c.pediu_portico, "fora do pórtico, K não o chama")
	c.desengatar()
	_por_no_portico(c, -90.0, -20.0)
	await get_tree().physics_frame
	_por_na_frente(carro, c)
	await _engatar()
	_conferir(carro.carreta == c, "engata de novo, virado para leste")
	pontos = [_patio.global_transform * Vector3(0, 0, -82), _patio.global_transform * Vector3(70, 0, -82)]
	await _ir(c, pontos, _portico.global_position, m.carga_base, "na volta")
	_conferir(_avisos[-1] == "Embaixo do pórtico: K tira o contêiner da Alísios.", "virado para o outro lado, o K tira (%s)" % _avisos[-1])
	await _apertar()
	t = 0.0
	repetiu = false
	while (c.conteiner != "" or _portico.trabalhando) and t < 50.0:
		await get_tree().physics_frame
		t += 1.0 / 120.0
		repetiu = repetiu or _tudo() != TODOS
	_medidas.append("tira em %.0f s" % t)
	_conferir(c.conteiner == "" and is_equal_approx(c.mass, 5500.0) and _portico.para_lista().size() == 4 and not repetiu, "o contêiner volta para a pilha, e a carreta fica vazia")
	_conferir(c.get_node_or_null("VisualConteiner") == null and _portico._pilha.values().all(func(i: Dictionary) -> bool: return i["no"] != null), "e aparece lá")

	# Solta e torta: também põe, alinhado com ela. Saindo no meio, desiste.
	c.desengatar()
	carro.teleportar(Transform3D(_patio.global_basis, _patio.global_transform * Vector3(0, 0.9, -66)))
	_por_no_portico(c, 90.0 + 6.0, 1.2)
	await _quadros(60)
	await _apertar()
	_conferir(c.pediu_portico and c.trator == null, "a pé do pórtico, K de um caminhão parado ao lado serve")
	await _esperar(func() -> bool: return _portico._passo == PorticoConteineres.Passo.POR)
	await _quadros(90)
	_conferir(absf(rad_to_deg(_portico._giro) - 6.0) < 0.6 and absf(_portico._garra.x) > 0.9, "a garra gira e corre até a carreta torta (%.1f graus, %.2f m)" % [rad_to_deg(_portico._giro), _portico._garra.x])
	var na_garra := _portico.levando
	_por_no_portico(c, 90.0, 30.0)
	await _quadros(10)
	_conferir(_avisos[-1].begins_with("O pórtico parou") and _portico.levando == na_garra and not c.pediu_portico, "saindo com um no ar, o pórtico desiste")
	await _esperar(func() -> bool: return not _portico.trabalhando)
	_conferir(c.conteiner == "" and _portico.levando == "" and _tudo() == TODOS and _portico.para_lista().size() == 4, "e o devolve à pilha")
	_por_no_portico(c, 90.0, 0.0)
	await _quadros(60)
	await _apertar()
	await _esperar(func() -> bool: return c.conteiner != "")
	_conferir(c.conteiner == na_garra and c.global_basis.y.y > 0.999, "de volta ao lugar, põe o mesmo, e a carreta solta não tomba sobre os pés")
	await _quadros(60)
	_por_no_portico(c, 90.0 + 12.0, 0.0)
	await _quadros(60)
	_conferir(not c.no_portico, "torta demais, não conta")

	# Reabre: o da carreta e os da pilha continuam.
	var levava := c.conteiner
	var virado := c.conteiner_virado
	var pilha := _portico.para_lista()
	_main.queue_free()
	await _quadros(4)
	await _abrir()
	c = _main.carretas[5]
	_conferir(c.conteiner == levava and c.conteiner_virado == virado and c.peso_carga == ModeloConteiner.buscar(levava).peso, "ao reabrir, a carreta continua com o dela")
	_conferir(_mesma_pilha(pilha, _portico.para_lista()) and _tudo() == TODOS, "e a pilha, com os dela")

	# Os quatro saem, cada um na sua vez, sem ninguém ficar enterrado.
	c.definir_conteiner("")
	_portico.restaurar(_portico.iniciais())
	var saidos: Dictionary = {}
	for i in 8:
		var lugar := _portico._proximo()
		var item: Dictionary = _portico._pilha[lugar]
		(item["no"] as Node).queue_free()
		_portico._pilha.erase(lugar)
		saidos[item["id"]] = int(saidos.get(item["id"], 0)) + 1
		_portico._ordem += 1
		_portico._empilhar(_portico._livre(), item["id"], false, _portico._ordem)
	_conferir(saidos.size() == 4, "em oito viagens, os quatro saem (%s)" % [saidos])


## Todos os contêineres que o jogo conta, na pilha e nas carretas.
func _tudo() -> Array:
	var ids: Array = _portico.para_lista().map(func(d: Dictionary) -> String: return d["id"])
	for k: Carreta in _main.carretas:
		if k.conteiner != "":
			ids.append(k.conteiner)
	ids.sort()
	return ids


func _no_save_da_pilha() -> int:
	return (Salvamento.ler("conteineres").get("pilha", []) as Array).size()


func _mesma_pilha(a: Array, b: Array) -> bool:
	var chave := func(l: Array) -> Array:
		var r := l.map(func(d: Dictionary) -> String: return "%s %d %s" % [d["id"], d["lugar"], d["virado"]])
		r.sort()
		return r
	return chave.call(a) == chave.call(b)


## Solta, com o meio da carga a `falta` m do meio do pórtico.
func _por_no_portico(c: Carreta, graus: float, falta: float) -> void:
	var base := _patio.global_basis * Basis(Vector3.UP, deg_to_rad(graus))
	var p := _portico.global_position + _patio.global_basis.x * falta - base * Vector3(0, 0, c.modelo.carga_base.z)
	p.y = _patio.global_position.y + 1.32
	c.teleportar(Transform3D(base, p))


func _salvo() -> Dictionary:
	return Salvamento.ler("carretas").get("lista", [])[5]


func _por_na_frente(carro: Carro, f: Carreta) -> void:
	var x := Transform3D(f.global_basis.orthonormalized(), f.pino_rei() - f.global_basis * GRIZZLY.quinta_roda)
	x.origin.y = f.global_position.y - 0.47
	carro.teleportar(x)


## Segue os pontos e para com o ponto `local` da carreta em `alvo`, medido ao
## longo do último trecho. Devolve a maior dobra.
func _ir(t: Carreta, pontos: Array[Vector3], alvo: Vector3, local: Vector3, onde: String) -> float:
	var rumo := (pontos[-1] - pontos[-2])
	rumo = Vector3(rumo.x, 0, rumo.z).normalized()
	_piloto.de = Vector3.INF
	_piloto.pontos = pontos.duplicate()
	var dobra := 0.0
	var chegou := false
	for i in 120 * 90:
		await get_tree().physics_frame
		dobra = maxf(dobra, t.angulo_articulacao())
		var falta := (alvo - t.global_transform * local).dot(rumo)
		if _piloto.pontos.size() == 1:
			_piloto.km_h = 6.0
			if falta < 0.7 and falta > -0.5:
				chegou = true
				break
	_piloto.km_h = 10.0
	_piloto.pontos = []
	await _quadros(120 * 2)
	var d := t.global_transform * local - alvo
	var ao_longo := d.dot(rumo)
	var de_lado := d.dot(rumo.cross(Vector3.UP))
	_medidas.append("%s: %.1f m ao longo, %.1f m de lado, %.0f° torta" % [onde, ao_longo, de_lado, rad_to_deg((-t.global_basis.z).angle_to(rumo))])
	_conferir(chegou and t.global_basis.y.y > 0.99, "chega %s dirigindo (%.1f m ao longo, %.1f m de lado; caminhão em %s)" % [onde, ao_longo, de_lado, _main.carro.global_position])
	return dobra


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
