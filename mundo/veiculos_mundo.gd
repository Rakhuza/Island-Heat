class_name VeiculosMundo
extends Node
## Os veículos que não são do jogador: estacionados (caminhões, carros) e
## carretas paradas, a cegonha levando carros dos outros. O modelo de cada um
## sai do catálogo na proporção da frequência (Frequencia), com uma pintura da
## paleta. Não vão para o save: o mundo os põe de novo a cada sessão. O
## jogador pode engatar uma carreta dessas, mas não dirige os carros dos
## outros.
##
## Contrato: recebe modelos (o catálogo) e, opcionalmente, paleta e semente;
## oferece estacionar(modelo, destino), estacionar_carreta(modelo, destino,
## carros), sortear(filtro), veiculos e carretas.

const CENA_CARRO := preload("res://veiculos/carro/carro.tscn")
const PALETA := preload("res://veiculos/dados/paletas/pintura.tres")
## Quanto tempo (s) os carros da cegonha assentam no andar antes de travar.
const TEMPO_ASSENTAR := 1.5
## Altura (m) acima do piso de onde os carros da cegonha descem ao assentar.
const ALTURA_SOLTAR := 0.9

var modelos: Array[ModeloCarro] = []
var paleta: PaletaPintura = PALETA
var rng := RandomNumberGenerator.new()
var veiculos: Array[Carro] = []
var carretas: Array[Carreta] = []


func _init() -> void:
	rng.randomize()


## Sorteia um modelo do catálogo: "carro", "caminhao", "cavalo" (caminhão
## com quinta roda) ou "" (qualquer um).
func sortear(filtro := "") -> ModeloCarro:
	var lista: Array[ModeloCarro] = []
	for m in modelos:
		var serve := true
		match filtro:
			"carro":
				serve = not m.eh_caminhao()
			"caminhao":
				serve = m.eh_caminhao()
			"cavalo":
				serve = m.tem_quinta_roda()
		if serve:
			lista.append(m)
	return Frequencia.sortear(lista, rng) as ModeloCarro


## Uma pintura da paleta, sorteada.
func pintura() -> Personalizacao:
	var p := Personalizacao.new()
	if paleta != null and paleta.tamanho() > 0:
		p.cor_pintura = paleta.cores[rng.randi_range(0, paleta.tamanho() - 1)]
	return p


## Um veículo parado, com o freio de mão puxado.
func estacionar(modelo: ModeloCarro, destino: Transform3D) -> Carro:
	var v := CENA_CARRO.instantiate() as Carro
	v.name = "Mundo_%s_%d" % [modelo.id(), veiculos.size()]
	v.modelo = modelo
	v.personalizacao = pintura()
	v.nome_piloto = ""
	add_child(v)
	v.global_transform = destino
	v.teleportar(destino)
	v.definir_controlador(ControladorEstacionado.new())
	veiculos.append(v)
	return v


## Uma carreta parada sobre os pés. Na cegonha, até `carros` carros dos
## outros, sorteados, um atrás do outro nos dois andares: descem no andar,
## assentam e travam.
func estacionar_carreta(modelo: ModeloCarreta, destino: Transform3D, carros := 0) -> Carreta:
	var c := Carreta.criar(modelo)
	c.name = "Mundo_%s_%d" % [modelo.id(), carretas.size()]
	add_child(c)
	c.teleportar(destino)
	carretas.append(c)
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
	if not soltos.is_empty():
		_travar_depois(c, soltos)
	return c


func _travar_depois(c: Carreta, soltos: Array[Carro]) -> void:
	await get_tree().create_timer(TEMPO_ASSENTAR, true, true).timeout
	for v in soltos:
		if is_instance_valid(v) and is_instance_valid(c):
			c.carregar(v, c.global_transform.affine_inverse() * v.global_transform)
