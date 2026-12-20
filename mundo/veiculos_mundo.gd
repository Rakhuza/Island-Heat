class_name VeiculosMundo
extends Node
## Os veículos que não são do jogador: estacionados (caminhões, carros) e
## carretas, com a carga dos outros. O modelo de cada um sai do catálogo na
## proporção da frequência (Frequencia), com uma pintura da paleta. Não vão para
## o save: o mundo os põe de novo a cada sessão. O jogador pode engatar uma
## carreta dessas, mas não dirige os carros dos outros.
##
## Um bitrem conta como uma carreta só: sorteia-se a da frente, e o par dela
## (ModeloCarreta.par) vem engatado atrás; só um cavalo 6x4 o puxa.
##
## Contrato: recebe modelos (o catálogo), modelos_carreta (o das carretas) e,
## opcionalmente, paleta e semente; oferece sortear(filtro), sortear_carreta(),
## sortear_cavalo(modelo da carreta), estacionar(modelo, destino),
## estacionar_carreta(modelo, destino, carros, com_par), carregar_carreta(carreta),
## retirar_carreta(carreta), so_dos_outros(carreta), veiculos e carretas.

const CENA_CARRO := preload("res://veiculos/carro/carro.tscn")
const PALETA := preload("res://veiculos/dados/paletas/pintura.tres")
## Quanto tempo (s) os veículos em cima de uma carreta assentam antes de travar.
const TEMPO_ASSENTAR := 1.5
## Altura (m) acima do piso de onde eles descem ao assentar.
const ALTURA_SOLTAR := 0.9
## Quantas carretas do mundo estão vazias, e quantas vão cheias; as outras levam
## uma parte da carga.
const PARTE_VAZIA := 0.3
const PARTE_CHEIA := 0.5
## Carros na cegonha dos outros.
const CARROS_NA_CEGONHA := 3

var modelos: Array[ModeloCarro] = []
var modelos_carreta: Array[ModeloCarreta] = []
var paleta: PaletaPintura = PALETA
var rng := RandomNumberGenerator.new()
var veiculos: Array[Carro] = []
var carretas: Array[Carreta] = []

var _criados := 0


func _init() -> void:
	rng.randomize()


## Sorteia um modelo do catálogo: "carro", "caminhao", "rigido" (caminhão sem
## quinta roda), "cavalo" (com ela), "cavalo_6x4" ou "" (qualquer um).
func sortear(filtro := "") -> ModeloCarro:
	var lista: Array[ModeloCarro] = []
	for m in modelos:
		var serve := true
		match filtro:
			"carro":
				serve = not m.eh_caminhao()
			"caminhao":
				serve = m.eh_caminhao()
			"rigido":
				serve = m.eh_caminhao() and not m.tem_quinta_roda()
			"cavalo":
				serve = m.tem_quinta_roda()
			"cavalo_6x4":
				serve = m.tem_quinta_roda() and m.eh_6x4()
		if serve:
			lista.append(m)
	return Frequencia.sortear(lista, rng) as ModeloCarro


func sortear_carreta() -> ModeloCarreta:
	return Frequencia.sortear(modelos_carreta, rng) as ModeloCarreta


## Um cavalo que puxa esta carreta: um bitrem pede um 6x4.
func sortear_cavalo(modelo: ModeloCarreta) -> ModeloCarro:
	return sortear("cavalo_6x4" if modelo.par != null else "cavalo")


## Uma pintura da paleta, sorteada.
func pintura() -> Personalizacao:
	var p := Personalizacao.new()
	if paleta != null and paleta.tamanho() > 0:
		p.cor_pintura = paleta.cores[rng.randi_range(0, paleta.tamanho() - 1)]
	return p


## Um veículo parado, com o freio de mão puxado.
func estacionar(modelo: ModeloCarro, destino: Transform3D) -> Carro:
	var v := CENA_CARRO.instantiate() as Carro
	_criados += 1
	v.name = "Mundo_%s_%d" % [modelo.id(), _criados]
	v.modelo = modelo
	v.personalizacao = pintura()
	v.nome_piloto = ""
	add_child(v)
	v.global_transform = destino
	v.teleportar(destino)
	v.definir_controlador(ControladorEstacionado.new())
	veiculos.append(v)
	return v


## Uma carreta parada sobre os pés, vazia; com `com_par`, o par dela vem engatado
## atrás. Na cegonha, até `carros` carros dos outros, sorteados.
func estacionar_carreta(modelo: ModeloCarreta, destino: Transform3D, carros := 0, com_par := false) -> Carreta:
	var c := _criar_carreta(modelo, destino)
	if com_par and modelo.par != null:
		var tras := _criar_carreta(modelo.par, destino * Transform3D(Basis.IDENTITY, modelo.quinta_roda))
		tras.engatar_na_carreta(c, true)
	if carros > 0:
		_por_carros(c, destino, carros)
	return c


func _criar_carreta(modelo: ModeloCarreta, destino: Transform3D) -> Carreta:
	var c := Carreta.criar(modelo)
	_criados += 1
	c.name = "Mundo_%s_%d" % [modelo.id(), _criados]
	add_child(c)
	c.teleportar(destino)
	carretas.append(c)
	return c


## Põe a carga dos outros numa carreta vazia recém-posta em `destino`, com o par:
## carros na cegonha, um caminhão ou carro na prancha, um contêiner, ou o que ela
## leva a granel, em paletes ou em feixes; às vezes, nada. `parte`, de 0 a 1,
## escolhe quanto (menos que 0 = sorteia). Devolve se algum veículo vai assentar
## nela antes de travar.
func carregar_carreta(c: Carreta, destino: Transform3D, parte := -1.0) -> bool:
	if parte < 0.0:
		var r := rng.randf()
		parte = 0.0 if r < PARTE_VAZIA else (1.0 if r < PARTE_VAZIA + PARTE_CHEIA else rng.randf_range(0.3, 0.8))
	if parte <= 0.0:
		return false
	if c.modelo.leva_caminhoes:
		return _por_na_prancha(c, destino)
	if c.modelo.tem_rampas:
		return _por_carros(c, destino, maxi(roundi(CARROS_NA_CEGONHA * parte), 1))
	if c.modelo.leva_conteiner:
		var ids := ModeloConteiner.ids()
		c.definir_conteiner(ids[rng.randi_range(0, ids.size() - 1)])
		return false
	for u in c.unidades():
		var m := u.modelo
		# Paletes e feixes vão inteiros.
		var unidades := m.fileiras if m.fileiras > 0 else m.feixes
		var quanto := parte if unidades <= 0 else maxf(roundf(parte * unidades), 1.0) / unidades
		u.definir_peso_carga(m.carga_maxima * quanto)
	return false


## Os carros descem no andar, um atrás do outro nos dois andares, assentam e
## travam. Devolve se pôs algum.
func _por_carros(c: Carreta, destino: Transform3D, carros: int) -> bool:
	var modelo := c.modelo
	var proximo := {ModeloCarreta.Andar.BAIXO: modelo.andar_baixo.y + Carreta.FOLGA_CARGA,
		ModeloCarreta.Andar.CIMA: modelo.andar_cima.y + Carreta.FOLGA_CARGA}
	var soltos: Array[Carro] = []
	for i in carros:
		var m := sortear("carro")
		if m == null:
			break
		var andar := ModeloCarreta.Andar.BAIXO if i % 2 == 0 or not modelo.tem_andar_de_cima else ModeloCarreta.Andar.CIMA
		var piso := modelo.piso_do_andar(andar)
		var corpo := Carreta.corpo_do_modelo(m)
		var z: float = proximo[andar]
		if z + corpo.y - corpo.x > piso.z:
			continue
		proximo[andar] = z + corpo.y - corpo.x + Carreta.FOLGA_CARGA
		var local := Transform3D(Basis.IDENTITY, Vector3(0, piso.x + ALTURA_SOLTAR, z - corpo.x))
		soltos.append(estacionar(m, destino * local))
	_travar_depois(c, soltos)
	return not soltos.is_empty()


## Na prancha vai um caminhão ou, se não couber, um carro.
func _por_na_prancha(c: Carreta, destino: Transform3D) -> bool:
	for filtro: String in ["rigido", "rigido", "carro"]:
		var m := sortear(filtro)
		if m == null:
			continue
		var vaga: Variant = c.vaga_livre(m, ModeloCarreta.Andar.BAIXO, ALTURA_SOLTAR)
		if vaga != null:
			_travar_depois(c, [estacionar(m, destino * (vaga as Transform3D))])
			return true
	return false


func _travar_depois(c: Carreta, soltos: Array[Carro]) -> void:
	if soltos.is_empty():
		return
	await get_tree().create_timer(TEMPO_ASSENTAR, true, true).timeout
	for v in soltos:
		if is_instance_valid(v) and is_instance_valid(c) and not v.is_queued_for_deletion() and not c.is_queued_for_deletion():
			c.carregar(v, c.global_transform.affine_inverse() * v.global_transform)


## Nada do jogador no conjunto: nem uma carreta dele engatada atrás, nem um
## veículo dele em cima.
func so_dos_outros(c: Carreta) -> bool:
	for u in c.unidades():
		if not u in carretas:
			return false
		for item in u.carga:
			if not item["carro"] in veiculos:
				return false
	return true


## Tira do mundo uma carreta dos outros, com o par e os veículos em cima delas.
func retirar_carreta(c: Carreta) -> void:
	var lista := c.unidades()
	c.desengatar()
	for i in range(lista.size() - 1, -1, -1):
		var u := lista[i]
		u.desengatar()
		for item: Dictionary in u.carga.duplicate():
			var v := item["carro"] as Carro
			if is_instance_valid(v):
				veiculos.erase(v)
				v.queue_free()
		carretas.erase(u)
		u.queue_free()
