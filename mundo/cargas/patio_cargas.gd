class_name PatioCargas
extends Patio
## O pátio de cargas (docs/carretas.md), onde as carretas carregam e
## descarregam. Por enquanto, os grãos: a tulha, uma caixa comprida com quatro
## bicas sobre a pista do norte, que enche o graneleiro de soja de ponta a
## ponta sem ele andar; e a moega, a grade no chão da pista do meio, coberta,
## em que ele abre as bocas do fundo. As duas pistas correm ao longo do eixo X
## e se atravessam nos dois sentidos. A entrada fica a leste (+X).
##
## Contrato:
##   recebe   carro (o do jogador; só a carreta dele carrega)
##   oferece  luzes (do Patio, para o ciclo do dia), tulha e moega (o meio de
##            cada uma no chão, no mundo), carregando e vaga(id) (onde a
##            carreta começa num jogo novo)
##   faz      enche a carreta embaixo da tulha e diz às carretas se as bocas
##            delas estão na moega (Carreta.sobre_moega)

## Tamanho do terreno (X, Z), em metros.
const TAMANHO := Vector2(90, 96)
const MATERIAL := "soja"
const TULHA := Vector3(-2, 0, -32)
const MOEGA := Vector3(2, 0, 2)
## Onde cada carreta começa: o pino-rei, com a frente para leste.
const VAGAS := {"graneleiro": Vector3(18, 1.32, 25)}

## As bicas ao longo da tulha: os montes do graneleiro.glb caem embaixo delas.
const BICAS := [-4.15, -1.35, 1.45, 4.25]
const ALTURA_BICA := 4.35
## O meio da carga a até isto do meio da tulha (ao longo e de lado) carrega.
const FOLGA_AO_LONGO := 1.6
const FOLGA_DE_LADO := 1.0
## Meio tamanho da grade da moega (X, Z): as bocas têm de ficar em cima dela.
const MEIA_MOEGA := Vector2(3.4, 1.3)
## Só carrega parado (km/h). A lona enrola antes.
const VELOCIDADE := 2.0
## Segundos para encher uma carreta vazia.
const SEGUNDOS_CHEIA := 15.0

const COR_PISO := Color(0.34, 0.34, 0.335)
const COR_ZINCO := Color(0.68, 0.71, 0.73)
const COR_VERDE := Color(0.16, 0.36, 0.22)
const COR_AMARELO := Color(0.95, 0.75, 0.1)

var carro: Carro
## Material que está caindo agora ("" = nenhum).
var carregando := ""
## O meio da tulha e o da moega, no chão, no mundo.
var tulha := Vector3.ZERO
var moega := Vector3.ZERO

var _caindo: Array[CPUParticles3D] = []
var _aberta: Carreta
var _dentro := false


func _ready() -> void:
	tulha = global_transform * TULHA
	moega = global_transform * MOEGA
	_caixa(Vector3(0, -0.5, 0), Vector3(TAMANHO.x, 1.0, TAMANHO.y), COR_PISO, true)
	_mureta(TAMANHO)
	_montar_tulha()
	_montar_silos()
	_montar_moega()
	_vagas()
	_placa(Vector3(TAMANHO.x * 0.5 - 3.0, 8.0, 18), "PÁTIO DE CARGAS", Color(1, 0.75, 0.35), 110)
	for p: Vector3 in [Vector3(30, 0, -16), Vector3(30, 0, 14), Vector3(-32, 0, -16), Vector3(-32, 0, 30)]:
		_poste(p)


## Onde a carreta começa: o pino-rei na altura da quinta roda, virada para leste.
func vaga(id: String) -> Transform3D:
	return global_transform * Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0)), VAGAS[id])


# ------------------------------------------------------------------ carga

func _physics_process(delta: float) -> void:
	for no in get_tree().get_nodes_in_group(Carreta.GRUPO):
		var c := no as Carreta
		if c != null and c.modelo.tem_bocas():
			c.sobre_moega = _na_moega(c)
	var antes := carregando
	carregando = ""
	if carro != null and not carro.freeze:
		_avisar_entrada()
		if carro.carreta != null:
			for c in carro.carreta.unidades():
				if _embaixo_da_tulha(c):
					carregando = _carregar(c, delta)
					break
	if carregando != antes:
		for p in _caindo:
			p.emitting = carregando != ""


## Todas as bocas da carreta em cima da grade.
func _na_moega(c: Carreta) -> bool:
	for z in c.modelo.bocas:
		var d := global_basis.inverse() * (c.global_transform * Vector3(0, c.modelo.altura_bocas, z) - moega)
		if absf(d.x) > MEIA_MOEGA.x or absf(d.z) > MEIA_MOEGA.y or absf(d.y) > 2.5:
			return false
	return true


func _embaixo_da_tulha(c: Carreta) -> bool:
	if not MATERIAL in c.modelo.materiais:
		return false
	var d := global_basis.inverse() * (c.global_transform * c.modelo.carga_base - tulha)
	return absf(d.x) < FOLGA_AO_LONGO and absf(d.z) < FOLGA_DE_LADO and absf(d.y) < 4.0


## Enrola a lona e enche um pouco a carreta. Devolve o material que cai.
func _carregar(c: Carreta, delta: float) -> String:
	if c.velocidade_kmh() > VELOCIDADE or c.bocas_abertas:
		_aberta = null
		return ""
	if c.peso_carga >= c.modelo.carga_maxima or not c.aceita(MATERIAL):
		return ""
	if _aberta != c:
		_aberta = c
		c.abrir_lona()
		Eventos.aviso.emit("Enrolando a lona para carregar %s. Dá para sair antes de encher." % MaterialCarga.buscar(MATERIAL).nome)
	if not c.lona_livre():
		return ""
	if not c.encher(c.modelo.carga_maxima / SEGUNDOS_CHEIA * delta, MATERIAL):
		Eventos.aviso.emit("Carreta cheia: %s. A lona fecha quando você andar." % c.descrever_carga())
	return MATERIAL


func _avisar_entrada() -> void:
	var p := global_transform.affine_inverse() * carro.global_position
	var dentro := absf(p.x) < TAMANHO.x * 0.5 and absf(p.z) < TAMANHO.y * 0.5 and absf(p.y) < 6.0
	if dentro and not _dentro:
		if carro.carreta != null and MATERIAL in carro.carreta.modelo.materiais:
			Eventos.aviso.emit("Pátio de cargas: pare embaixo da tulha para carregar soja; na moega, K abre as bocas do fundo.")
		elif carro.modelo.tem_quinta_roda() and carro.carreta == null:
			Eventos.aviso.emit("Pátio de cargas: o graneleiro espera aqui um cavalo mecânico, se ninguém o levou.")
	_dentro = dentro


# ------------------------------------------------------------------ cenário

## A tulha: seis pés, a caixa comprida e as quatro bicas.
func _montar_tulha() -> void:
	var p := TULHA
	for dx: float in [-7.0, 0.0, 7.0]:
		for dz: float in [-2.7, 2.7]:
			_caixa(p + Vector3(dx, 2.6, dz), Vector3(0.35, 5.2, 0.35), COR_ACO, true)
			_caixa(p + Vector3(dx, 0.5, dz), Vector3(0.7, 1.0, 0.7), COR_AMARELO, true)
	for dz: float in [-2.7, 2.7]:
		_caixa(p + Vector3(0, 5.05, dz), Vector3(14.6, 0.35, 0.3), COR_ACO, false)
	_caixa(p + Vector3(0, 7.2, 0), Vector3(14.4, 2.8, 5.0), COR_ZINCO, true)
	_caixa(p + Vector3(0, 7.2, 0), Vector3(14.46, 0.8, 5.06), COR_VERDE, false)
	_caixa(p + Vector3(0, 8.75, 0), Vector3(14.8, 0.3, 5.4), COR_ACO, false)
	for dx: float in BICAS:
		_tronco(p + Vector3(dx, 5.3, 0), 1.9, 0.42, 1.2, 4, COR_ZINCO).rotation.y = PI / 4.0
		_caixa(p + Vector3(dx, ALTURA_BICA + 0.18, 0), Vector3(0.55, 0.36, 0.55), Color(0.2, 0.2, 0.22), false)
		var caindo := MaterialCaindo.criar(Vector3(0.2, 0.03, 0.2), 0.55)
		caindo.color = MaterialCarga.buscar(MATERIAL).cor
		caindo.position = p + Vector3(dx, ALTURA_BICA, 0)
		add_child(caindo)
		_caindo.append(caindo)
	for dz: float in [-1.0, 1.0]:
		_letreiro(p + Vector3(0, 7.2, dz * 2.56), "SOJA", 120, 0.0 if dz > 0.0 else PI)
	_faixas(p, 22.0)
	# onde fica o meio da carreta
	_caixa(p + Vector3(0, 0.014, 0), Vector3(0.5, 0.02, 3.4), MaterialCarga.buscar(MATERIAL).cor, false)


## Três silos de zinco ao norte da tulha, ligados a ela e ao elevador da moega
## por uma passarela no alto.
func _montar_silos() -> void:
	var z := TULHA.z - 9.3
	for dx: float in [-11.0, 0.0, 11.0]:
		var p := Vector3(TULHA.x + dx, 0, z)
		_tronco(p + Vector3(0, 5.2, 0), 4.6, 4.6, 10.4, 28, COR_ZINCO)
		for k in 9:
			_tronco(p + Vector3(0, 0.7 + k * 1.15, 0), 4.66, 4.66, 0.14, 28, COR_ACO)
		_tronco(p + Vector3(0, 11.3, 0), 0.6, 4.85, 1.9, 28, COR_ACO)
		_tronco(p + Vector3(0, 12.4, 0), 0.6, 0.6, 0.4, 12, COR_VERDE)
		_colisao_cilindro(p + Vector3(0, 5.2, 0), 4.6, 10.4)
	_caixa(Vector3(TULHA.x, 13.0, z), Vector3(26.0, 0.8, 1.3), COR_VERDE, false)
	# descida dos silos para a tulha
	_caixa(Vector3(TULHA.x, 10.9, TULHA.z), Vector3(0.9, 4.4, 0.9), COR_ACO, false)
	_caixa(Vector3(TULHA.x, 13.0, (z + TULHA.z) * 0.5), Vector3(1.1, 0.8, TULHA.z - z), COR_VERDE, false)


## A moega: a grade no chão, a cobertura sobre a pista e o elevador de canecas,
## que leva os grãos para os silos.
func _montar_moega() -> void:
	var p := MOEGA
	var m := MEIA_MOEGA
	_caixa(p + Vector3(0, 0.006, 0), Vector3(m.x * 2.0 + 0.6, 0.02, m.y * 2.0 + 0.6), COR_AMARELO, false)
	_caixa(p + Vector3(0, 0.012, 0), Vector3(m.x * 2.0, 0.02, m.y * 2.0), Color(0.05, 0.05, 0.05), false)
	var x := -m.x + 0.12
	while x < m.x:
		_caixa(p + Vector3(x, 0.022, 0), Vector3(0.07, 0.02, m.y * 2.0), COR_ACO, false)
		x += 0.24
	for dx: float in [-6.0, 6.0]:
		for dz: float in [-4.2, 4.2]:
			_caixa(p + Vector3(dx, 2.8, dz), Vector3(0.35, 5.6, 0.35), COR_ACO, true)
			_caixa(p + Vector3(dx, 0.5, dz), Vector3(0.7, 1.0, 0.7), COR_AMARELO, true)
		_caixa(p + Vector3(dx, 5.55, 0), Vector3(0.3, 0.35, 8.8), COR_ACO, false)
	# telhado de duas águas
	for lado: float in [-1.0, 1.0]:
		var agua := _caixa(p + Vector3(0, 6.45, lado * 2.35), Vector3(13.6, 0.14, 5.0), COR_ZINCO, false)
		agua.rotation.x = lado * 0.28
	_letreiro(p + Vector3(6.25, 5.55, 0), "MOEGA", 90, PI / 2.0)
	_letreiro(p + Vector3(-6.25, 5.55, 0), "MOEGA", 90, -PI / 2.0)
	_faixas(p, 22.0)
	var torre := p + Vector3(0, 0, -6.4)
	_caixa(torre + Vector3(0, 6.9, 0), Vector3(1.2, 13.8, 1.2), COR_VERDE, true)
	_caixa(torre + Vector3(0, 13.9, 0), Vector3(1.7, 1.3, 1.7), COR_ACO, false)
	_caixa(torre + Vector3(0, 0.4, 2.2), Vector3(1.0, 0.8, 3.6), COR_ACO, true)
	# passarela do elevador à tulha
	var fim := TULHA.z - 9.3
	_caixa(Vector3(torre.x, 13.0, (torre.z + fim) * 0.5), Vector3(1.1, 0.8, torre.z - fim), COR_VERDE, false)
	_caixa(Vector3(torre.x, 6.3, -18.0), Vector3(0.4, 12.6, 0.4), COR_ACO, true)


## As vagas das carretas, pintadas no chão.
func _vagas() -> void:
	for id: String in VAGAS:
		var pino: Vector3 = VAGAS[id]
		for dz: float in [-2.0, 2.0]:
			_caixa(Vector3(pino.x - 5.5, 0.012, pino.z + dz), Vector3(14.5, 0.02, 0.15), Color(0.9, 0.9, 0.86), false)
		_caixa(Vector3(pino.x - 12.8, 0.012, pino.z), Vector3(0.15, 0.02, 4.15), Color(0.9, 0.9, 0.86), false)


## As faixas amarelas que guiam o caminhão numa pista.
func _faixas(p: Vector3, comprimento: float) -> void:
	for dz: float in [-1.75, 1.75]:
		_caixa(p + Vector3(0, 0.012, dz), Vector3(comprimento, 0.02, 0.16), Color(0.95, 0.85, 0.3), false)


func _tronco(p: Vector3, raio_topo: float, raio_base: float, altura: float, lados: int, cor: Color) -> MeshInstance3D:
	var no := MeshInstance3D.new()
	var malha := CylinderMesh.new()
	malha.top_radius = raio_topo
	malha.bottom_radius = raio_base
	malha.height = altura
	malha.radial_segments = lados
	malha.rings = 1
	no.mesh = malha
	no.position = p
	no.material_override = _cor(cor)
	add_child(no)
	return no


func _colisao_cilindro(p: Vector3, raio: float, altura: float) -> void:
	var corpo := StaticBody3D.new()
	corpo.collision_layer = 1
	corpo.collision_mask = 0
	corpo.position = p
	var forma := CollisionShape3D.new()
	var cilindro := CylinderShape3D.new()
	cilindro.radius = raio
	cilindro.height = altura
	forma.shape = cilindro
	corpo.add_child(forma)
	add_child(corpo)


func _letreiro(p: Vector3, texto: String, tamanho: int, giro: float) -> void:
	var l := Label3D.new()
	l.text = texto
	l.position = p
	l.rotation.y = giro
	l.font_size = tamanho
	l.pixel_size = 0.012
	l.outline_size = 14
	l.double_sided = false
	add_child(l)
