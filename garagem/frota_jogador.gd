class_name FrotaJogador
extends Node
## Os veículos do jogador que ficaram no mundo: estacionados onde ele os
## deixou (com o freio de mão e, num cavalo, a carreta engatada) ou travados
## na cegonha ou na prancha como carga. O jogador dirige um de cada vez: trocar() passa para
## o veículo seu mais perto, e o que ele deixa fica estacionado ou, se estiver
## em cima de uma carreta, travado nela. Cada modelo é um carro só: a
## aparência e as peças são as da garagem (GaragemJogador), e o carro em uso
## da garagem passa a ser o veículo que o jogador dirige.
##
## A troca não recria o carro do jogador (a câmera, o HUD e a corrida seguem
## presos a ele): os dois veículos trocam de modelo e de lugar.
##
## Na cegonha só vão carros; na prancha (ModeloCarreta.leva_caminhoes), também
## caminhões, com a carga que tiverem na caçamba.
##
## Engate assistido (Carreta.engate_assistido): parado perto da carreta com as
## rampas abertas, o veículo vai direto para a primeira vaga livre do andar
## aberto; e, ao entrar num carro travado, ele desce sozinho e fica atrás da
## carreta. No realista, sobe e desce dirigindo.
##
## Persiste na seção "frota" do Salvamento:
##     {"estacionados": [{"modelo": id, "posicao": [x, y, z], "angulo": rad, "carreta": índice ou -1}],
##      "carga": [{"modelo": id, "carreta": índice, "local": [12 números do Transform3D no corpo]}],
##      "implementos": {id do modelo: Implemento.para_dicionario()}}
## (o índice é o da carreta em `carretas`, na ordem do save das carretas; os
## implementos são a carga ou a caçamba de cada caminhão, esteja ele com o
## jogador, estacionado ou na garagem).
##
## Contrato:
##   recebe   garagem, carro (o do jogador), carretas (as do mundo, já postas)
##   oferece  veiculos, trocar(), adicionar(modelo, destino), recolher(id),
##            carregar(), gravar(), guardar_implemento(carro) e
##            devolver_implemento(carro) (antes e depois de trocar o modelo)
##   emite    trocou (o jogador passou para outro veículo) e despejou (um
##            caminhão estacionado ainda soltando a carga, como Carro.despejou)

signal trocou
signal despejou(material: String, kg: float, ponto: Vector3)

const SECAO := "frota"
const CENA_CARRO := preload("res://veiculos/carro/carro.tscn")
## Até onde (m, entre as origens) o jogador alcança um veículo estacionado.
const RAIO_TROCA := 10.0
## Velocidade máxima para trocar de veículo, em km/h.
const VELOCIDADE_TROCA := 3.0

var garagem: GaragemJogador
var carro: Carro
var carretas: Array[Carreta] = []
## Os veículos do jogador fora dele: estacionados ou travados numa carreta.
var veiculos: Array[Carro] = []
## Estado do implemento de cada caminhão do jogador (id do modelo -> dados).
var implementos: Dictionary = {}

var _implemento_visto: Dictionary = {}
var _avisado_em: Carreta
var _dica := 0.0


## Põe um veículo do jogador estacionado no mundo (com a aparência e as peças
## da garagem). Se o modelo já está no mundo, devolve o que já existe.
func adicionar(modelo: ModeloCarro, destino: Transform3D) -> Carro:
	for v in veiculos:
		if v.modelo.id() == modelo.id():
			return v
	var v := CENA_CARRO.instantiate() as Carro
	v.name = "Estacionado_" + modelo.id()
	v.modelo = modelo
	v.personalizacao = garagem.personalizacao_de(modelo.id())
	v.montagem = garagem.montagem_de(modelo.id())
	v.nome_piloto = "Você"
	add_child(v)
	v.global_transform = destino
	v.teleportar(destino)
	v.definir_controlador(ControladorEstacionado.new())
	devolver_implemento(v)
	v.despejou.connect(despejou.emit)
	veiculos.append(v)
	return v


## Tira do mundo o veículo do modelo (volta para a garagem): desengata a
## carreta e solta da cegonha, se for o caso.
func recolher(id: String) -> void:
	for v in veiculos.duplicate():
		if v.modelo.id() != id:
			continue
		var c := _carreta_da_carga(v)
		if c != null:
			c.descarregar(v)
		if v.carreta != null:
			v.carreta.desengatar()
		guardar_implemento(v)
		veiculos.erase(v)
		v.queue_free()
	gravar()


# ------------------------------------------------------------------ troca

## Troca de veículo, parado. Devolve o que impediu (vazio = trocou); o
## motivo também vai para o jogador como aviso.
func trocar() -> String:
	var motivo := _trocar()
	if motivo != "":
		Eventos.aviso.emit(motivo)
	return motivo


func _trocar() -> String:
	var a := carro
	if absf(a.velocidade_kmh()) > VELOCIDADE_TROCA:
		return "Pare para trocar de veículo."
	if a.implemento != null and a.implemento.ocupado():
		return "Espere os braços terminarem para trocar de veículo."
	# Para onde vai o veículo que o jogador deixa.
	var destino_carga: Carreta = null
	var local_carga := Transform3D()
	var embaixo := Carreta.embaixo_de(a)
	var perto := Carreta.mais_proxima(a.global_position, Carreta.RAIO_RAMPAS)
	if embaixo != null and _aceita(embaixo, a):
		destino_carga = embaixo
		local_carga = embaixo.global_transform.affine_inverse() * a.global_transform
	elif Carreta.engate_assistido and perto != null and perto.trator != a and _aceita(perto, a) and perto.andar_aberto() >= 0:
		var vaga: Variant = perto.vaga_livre(a.modelo, perto.andar_aberto(), _altura_repouso(a))
		if vaga == null:
			return "Não cabe mais nenhum carro nesse andar da cegonha." if perto.modelo.tem_andar_de_cima else "Não cabe na %s." % _nome(perto)
		destino_carga = perto
		local_carga = vaga as Transform3D

	# Para qual veículo o jogador vai.
	var alvo: Carro = null
	if destino_carga != null:
		if destino_carga.engatada() and destino_carga.trator in veiculos:
			alvo = destino_carga.trator
		else:
			alvo = _mais_proximo_estacionado(a)
		if alvo == null:
			return "Não há outro veículo seu por perto para dirigir."
	else:
		var c := a.carreta if a.carreta != null else perto
		var da_carga: Carro = null
		var de_outro := false
		if c != null and c.andar_aberto() >= 0:
			da_carga = c.carro_mais_atras(c.andar_aberto())
			if da_carga != null and not da_carga in veiculos:
				# O carro mais atrás não é do jogador: os outros não saem antes.
				da_carga = null
				de_outro = true
		var estacionado := _mais_proximo_estacionado(a)
		if da_carga != null and (a.carreta == c or estacionado == null):
			alvo = da_carga
		else:
			alvo = estacionado
		if alvo == null:
			if de_outro:
				return "O veículo mais atrás nessa %s não é seu." % _nome(c)
			if c != null and not c.carga.is_empty() and c.andar_aberto() < 0:
				return "Abra as rampas (K) para tirar um veículo da %s." % _nome(c)
			return "Não há outro veículo seu por perto."
	_executar(a, alvo, destino_carga, local_carga)
	return ""


## Este veículo pode subir e travar nesta carreta.
static func _aceita(c: Carreta, v: Carro) -> bool:
	return c.modelo.tem_rampas and v.carreta == null and (c.modelo.leva_caminhoes or not v.modelo.eh_caminhao())


static func _nome(c: Carreta) -> String:
	return c.modelo.nome.to_lower()


## O jogador (a) passa para o veículo b; b fica com o que o jogador deixou,
## estacionado no lugar dele ou travado na carreta destino_carga.
func _executar(a: Carro, b: Carro, destino_carga: Carreta, local_carga: Transform3D) -> void:
	var modelo_a := a.modelo
	var lugar_a := a.global_transform
	var carreta_a := a.carreta
	var modelo_b := b.modelo
	var lugar_b := b.global_transform
	var carreta_b := b.carreta
	var carga_b := _carreta_da_carga(b)
	if carreta_a != null:
		carreta_a.desengatar()
	if carreta_b != null:
		carreta_b.desengatar()
	if carga_b != null:
		carga_b.descarregar(b)
		if Carreta.engate_assistido:
			lugar_b = _atras_da_carreta(carga_b)

	guardar_implemento(a)
	guardar_implemento(b)

	# O jogador assume o veículo b (a garagem passa a usá-lo).
	garagem.escolher(garagem.indice_de(modelo_b.id()))
	a.trocar_modelo(modelo_b, garagem.personalizacao_atual())
	a.montar(garagem.montagem_atual())
	devolver_implemento(a)
	a.global_transform = lugar_b
	a.teleportar(lugar_b)

	# O veículo b fica com o que o jogador deixou.
	b.trocar_modelo(modelo_a, garagem.personalizacao_de(modelo_a.id()))
	b.montar(garagem.montagem_de(modelo_a.id()))
	devolver_implemento(b)
	b.name = "Estacionado_" + modelo_a.id()
	if destino_carga != null:
		b.global_transform = destino_carga.global_transform * local_carga
		b.teleportar(b.global_transform)
		destino_carga.carregar(b, local_carga)
	else:
		b.global_transform = lugar_a
		b.teleportar(lugar_a)
	if carreta_a != null:
		carreta_a.engatar(b, false)
	if carreta_b != null:
		carreta_b.engatar(a, false)
	if destino_carga != null:
		Eventos.aviso.emit("%s travado na %s. Você está no %s." % [modelo_a.nome_completo(), _nome(destino_carga), modelo_b.nome_completo()])
	elif carga_b != null:
		Eventos.aviso.emit("%s solto da %s. Você está nele." % [modelo_b.nome_completo(), _nome(carga_b)])
	else:
		Eventos.aviso.emit("Você está no %s. O %s ficou estacionado." % [modelo_b.nome_completo(), modelo_a.nome_completo()])
	trocou.emit()
	gravar()


func _mais_proximo_estacionado(a: Carro) -> Carro:
	var melhor: Carro = null
	var menor := RAIO_TROCA
	for v in veiculos:
		if v.freeze:
			continue # travado numa carreta
		var d := v.global_position.distance_to(a.global_position)
		if d < menor:
			menor = d
			melhor = v
	return melhor


func _carreta_da_carga(v: Carro) -> Carreta:
	for c in carretas:
		for item in c.carga:
			if item["carro"] == v:
				return c
	return null


## Altura da origem do carro sobre o chão, parado (a suspensão assentada).
func _altura_repouso(v: Carro) -> float:
	var q := PhysicsRayQueryParameters3D.create(v.global_position, v.global_position + Vector3.DOWN * 3.0)
	q.exclude = [v.get_rid()]
	var r := v.get_world_3d().direct_space_state.intersect_ray(q)
	return v.global_position.y - (r["position"] as Vector3).y if not r.is_empty() else 0.6


## Lugar no chão atrás da carreta, de frente para a rua (para quem desce no
## engate assistido).
func _atras_da_carreta(c: Carreta) -> Transform3D:
	var ponto := c.global_transform * Vector3(0, 0, c.modelo.traseira + 6.0)
	var q := PhysicsRayQueryParameters3D.create(ponto + Vector3.UP * 5.0, ponto + Vector3.DOWN * 20.0)
	q.exclude = [c.get_rid()]
	var r := c.get_world_3d().direct_space_state.intersect_ray(q)
	if not r.is_empty():
		ponto.y = (r["position"] as Vector3).y + 1.0
	var tras := c.global_basis.z
	tras.y = 0.0
	return Transform3D(Basis.looking_at(tras.normalized(), Vector3.UP), ponto)


# ------------------------------------------------------------------ dica

func _physics_process(delta: float) -> void:
	_dica -= delta
	if _dica > 0.0 or carro == null:
		return
	_dica = 0.5
	_gravar_implemento_mudado()
	if not carro.controlador is ControladorJogador:
		return
	var embaixo := Carreta.embaixo_de(carro)
	if embaixo == null or not _aceita(embaixo, carro):
		_avisado_em = null
		return
	if embaixo != _avisado_em and absf(carro.velocidade_kmh()) < VELOCIDADE_TROCA:
		_avisado_em = embaixo
		Eventos.aviso.emit("Em cima da %s. F trava o %s aqui e passa para o caminhão que a puxa." % [_nome(embaixo), "caminhão" if carro.modelo.eh_caminhao() else "carro"])


# ------------------------------------------------------------------ save

## Carregou, despejou ou mexeu a caçamba e já parou: grava.
func _gravar_implemento_mudado() -> void:
	if carro.implemento == null or not carro.implemento.parado():
		return
	var agora := carro.implemento.para_dicionario()
	if agora == _implemento_visto and agora != implementos.get(carro.modelo.id(), {}):
		gravar()
	_implemento_visto = agora


## Guarda a carga do caminhão antes de ele trocar de modelo ou sair do mundo.
func guardar_implemento(v: Carro) -> void:
	if v.implemento != null and v.modelo != null:
		implementos[v.modelo.id()] = v.implemento.para_dicionario()


## Devolve ao caminhão a carga que o modelo dele tinha.
func devolver_implemento(v: Carro) -> void:
	if v.implemento != null and implementos.has(v.modelo.id()):
		v.implemento.restaurar(implementos[v.modelo.id()])
		v.contar_implemento()


func gravar() -> void:
	guardar_implemento(carro)
	for v in veiculos:
		guardar_implemento(v)
	var estacionados: Array = []
	var carga: Array = []
	for v in veiculos:
		var c := _carreta_da_carga(v)
		if c != null:
			var t := c.local_da_carga(v)
			var b := t.basis
			carga.append({"modelo": v.modelo.id(), "carreta": carretas.find(c),
				"local": [b.x.x, b.x.y, b.x.z, b.y.x, b.y.y, b.y.z, b.z.x, b.z.y, b.z.z, t.origin.x, t.origin.y, t.origin.z]})
		else:
			var p := v.global_position
			var frente := -v.global_basis.z
			estacionados.append({"modelo": v.modelo.id(), "posicao": [p.x, p.y, p.z],
				"angulo": atan2(-frente.x, -frente.z), "carreta": carretas.find(v.carreta) if v.carreta != null else -1})
	Salvamento.gravar(SECAO, {"estacionados": estacionados, "carga": carga, "implementos": implementos})


## Põe no mundo o que o save tem (depois das carretas). O modelo em uso na
## garagem não aparece fora dela.
func carregar() -> void:
	var dados := Salvamento.ler(SECAO)
	var em_uso := garagem.modelo_atual().id()
	var salvos: Variant = dados.get("implementos", {})
	if salvos is Dictionary:
		for id: String in salvos:
			if salvos[id] is Dictionary:
				implementos[id] = salvos[id]
	devolver_implemento(carro)
	for d: Variant in dados.get("estacionados", []):
		if not d is Dictionary:
			continue
		var modelo := garagem.modelo_de(str(d.get("modelo", "")))
		if modelo == null or modelo.id() == em_uso:
			continue
		var p: Array = d.get("posicao", [0.0, 0.0, 0.0])
		var v := adicionar(modelo, Transform3D(Basis(Vector3.UP, float(d.get("angulo", 0.0))), Vector3(float(p[0]), float(p[1]), float(p[2]))))
		var i := int(d.get("carreta", -1))
		if i >= 0 and i < carretas.size() and not carretas[i].engatada():
			carretas[i].engatar(v, false)
	for d: Variant in dados.get("carga", []):
		if not d is Dictionary:
			continue
		var modelo := garagem.modelo_de(str(d.get("modelo", "")))
		var i := int(d.get("carreta", -1))
		var n: Array = d.get("local", [])
		if modelo == null or modelo.id() == em_uso or i < 0 or i >= carretas.size() or n.size() != 12:
			continue
		var local := Transform3D(Basis(Vector3(n[0], n[1], n[2]), Vector3(n[3], n[4], n[5]), Vector3(n[6], n[7], n[8])),
			Vector3(n[9], n[10], n[11]))
		var v := adicionar(modelo, carretas[i].global_transform * local)
		carretas[i].carregar(v, local)
