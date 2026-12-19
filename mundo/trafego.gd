class_name Trafego
extends Node
## O tráfego numa malha de faixas: veículos (sorteados do catálogo pela
## frequência, com pintura sorteada) andando cada um na sua faixa, com um
## ControladorTrafego. Quem chega ao fim da faixa, cai, capota ou fica parado
## tempo demais volta ao começo dela, como um veículo novo, assim que o começo
## estiver livre.
##
## Os primeiros `com_carreta` de cada faixa são cavalos com uma carreta
## engatada (sorteada de `carretas`, a cegonha levando `carga` carros dos
## outros), a `velocidade_carreta`; ao voltar ao começo, a carreta vai junto.
##
## Contrato: recebe faixas (cada uma, pontos na ordem em que se anda), mundo
## (o VeiculosMundo que sorteia e cria os veículos), filtro (o tipo de
## veículo: "caminhao", "carro" ou ""), por_faixa, velocidade, com_carreta,
## carretas, carga e velocidade_carreta; iniciar() põe os veículos espaçados
## nas faixas; oferece veiculos.

## Raio (m) que precisa estar livre no começo da faixa para alguém entrar.
const RAIO_LIVRE := 12.0
## Parado (abaixo de 2 km/h) por este tempo (s), o veículo volta ao começo.
const TEMPO_PRESO := 25.0
## Altura (m) acima da faixa onde o veículo aparece.
const ALTURA_ENTRADA := 1.2

var faixas: Array[PackedVector3Array] = []
var mundo: VeiculosMundo
var filtro := "caminhao"
var por_faixa := 3
var velocidade := 70.0
var com_carreta := 1
var carretas: Array[ModeloCarreta] = []
var carga := 2
var velocidade_carreta := 60.0
var veiculos: Array[Carro] = []

var _faixa_de: Dictionary = {}
var _parado: Dictionary = {}


func iniciar() -> void:
	for f in faixas:
		var total := _comprimento(f)
		for k in por_faixa:
			var s := total * (float(k) + 0.25) / float(por_faixa)
			var t := _na_faixa(f, s)
			var puxa := k < com_carreta and not carretas.is_empty()
			var v := mundo.estacionar(mundo.sortear("cavalo" if puxa else filtro), t["transform"])
			var piloto := ControladorTrafego.new()
			piloto.faixa = f
			piloto.velocidade = velocidade
			piloto.reiniciar(int(t["indice"]))
			v.definir_controlador(piloto)
			if puxa and v.modelo.tem_quinta_roda():
				var c := mundo.estacionar_carreta(Frequencia.sortear(carretas, mundo.rng) as ModeloCarreta, _pino(v, t["transform"]), carga)
				c.engatar(v, true)
				piloto.velocidade = velocidade_carreta
				# Espera a carga assentar e travar antes de sair.
				piloto.espera = VeiculosMundo.TEMPO_ASSENTAR + 0.5
			veiculos.append(v)
			_faixa_de[v] = f
			_parado[v] = 0.0


func _physics_process(delta: float) -> void:
	for v in veiculos:
		var piloto := v.controlador as ControladorTrafego
		var f: PackedVector3Array = _faixa_de[v]
		_parado[v] = float(_parado[v]) + delta if absf(v.velocidade_kmh()) < 2.0 else 0.0
		var caiu := v.global_position.y < f[0].y - 6.0 or v.global_basis.y.dot(Vector3.UP) < 0.3
		if piloto.chegou or caiu or float(_parado[v]) > TEMPO_PRESO:
			_reciclar(v, f)


## Volta ao começo da faixa como um veículo novo, se o começo estiver livre
## (com carreta, ela vem junto, atrás, e o conjunto entra mais adiante).
func _reciclar(v: Carro, f: PackedVector3Array) -> void:
	var c := v.carreta
	var entrada := 0.0
	if c != null:
		entrada = v.modelo.quinta_roda.z + c.comprimento_do_conjunto() + 6.0
	var dados := _na_faixa(f, entrada)
	var t: Transform3D = dados["transform"]
	var livre := _livre(v, t.origin)
	if c != null:
		livre = livre and _livre(v, t * Vector3(0, 0, entrada * 0.5))
	if not livre:
		return
	if c != null:
		c.desengatar()
		v.trocar_modelo(mundo.sortear("cavalo"), mundo.pintura())
	else:
		v.trocar_modelo(mundo.sortear(filtro), mundo.pintura())
	v.montar(Montagem.new())
	v.global_transform = t
	v.teleportar(t)
	if c != null and v.modelo.tem_quinta_roda():
		c.teleportar(_pino(v, t))
		c.engatar(v, true)
	var piloto := v.controlador as ControladorTrafego
	piloto.reiniciar(int(dados["indice"]))
	piloto.espera = 0.5
	_parado[v] = 0.0


func _livre(v: Carro, ponto: Vector3) -> bool:
	var esfera := SphereShape3D.new()
	esfera.radius = RAIO_LIVRE
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = esfera
	q.transform = Transform3D(Basis.IDENTITY, ponto)
	var excluir: Array[RID] = [v.get_rid()]
	if v.carreta != null:
		for item in v.carreta.carga:
			excluir.append((item["carro"] as Carro).get_rid())
	q.exclude = excluir
	q.collision_mask = 2 # só os carros
	return v.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


## Transform do pino-rei de uma carreta atrás do cavalo em `t`, na altura da
## quinta roda.
func _pino(v: Carro, t: Transform3D) -> Transform3D:
	var pino := t * v.modelo.quinta_roda
	pino.y = t.origin.y - ALTURA_ENTRADA + Carreta.ALTURA_PINO
	return Transform3D(t.basis, pino)


## Transform (na faixa, virado para o próximo ponto) e o índice do ponto
## seguinte, a `s` metros do começo.
func _na_faixa(f: PackedVector3Array, s: float) -> Dictionary:
	var resto := s
	for i in range(1, f.size()):
		var trecho := f[i].distance_to(f[i - 1])
		if resto <= trecho or i == f.size() - 1:
			var p := f[i - 1].lerp(f[i], clampf(resto / maxf(trecho, 0.001), 0.0, 1.0))
			var rumo := f[i] - f[i - 1]
			rumo.y = 0.0
			return {"transform": Transform3D(Basis.looking_at(rumo.normalized(), Vector3.UP), p + Vector3.UP * ALTURA_ENTRADA),
				"indice": i}
		resto -= trecho
	return {"transform": Transform3D(Basis.IDENTITY, f[0]), "indice": 1}


func _comprimento(f: PackedVector3Array) -> float:
	var total := 0.0
	for i in range(1, f.size()):
		total += f[i].distance_to(f[i - 1])
	return total
