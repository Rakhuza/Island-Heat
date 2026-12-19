class_name PorticoConteineres
extends Patio
## O terminal de contêineres do pátio de cargas (docs/carretas.md): o pórtico, a
## pilha ao lado da pista e o terreno em volta. Parado embaixo dele, virado para
## qualquer lado, com ou sem cavalo, o porta-contêiner recebe o contêiner que
## está na pilha há mais tempo ou, se já leva um, o devolve. O jogador chama com
## K (Carreta.usar_portico()). O carro do pórtico anda de lado (Z) e o quadro
## de garras desce pelos cabos, corrige a posição ao longo da pista e gira o
## pouco que a carreta estiver torta.
##
## A pista corre ao longo do eixo X e a origem é o meio dela, no chão, embaixo
## do pórtico; a pilha fica ao norte (-Z): COLUNAS de NIVEIS andares.
##
## Um contêiner está sempre em um lugar só: na pilha, na carreta ou na garra.
## No save, o da garra conta no lugar da pilha de onde saiu (ou para onde vai),
## e se a carreta sai do lugar no meio, ele volta para lá.
##
## Contrato:
##   recebe   terreno (antes de entrar na árvore) e carro (o do jogador)
##   oferece  luzes (do Patio), trabalhando, levando (o id na garra),
##            iniciais(), para_lista() e restaurar(lista) (o save)
##   emite    mudou (a pilha mudou: hora de gravar)
##   faz      põe e tira o contêiner (Carreta.definir_conteiner()) e diz às
##            carretas se estão embaixo dele (Carreta.no_portico)

signal mudou

## Até onde vai o terreno ao norte da pista.
const FUNDO := 18.0
## O meio do contêiner a até isto do meio da pista (ao longo e de lado), o
## ângulo com ela (graus) e a velocidade máxima (km/h).
const FOLGA_AO_LONGO := 1.5
const FOLGA_DE_LADO := 1.0
const ANGULO := 8.0
const VELOCIDADE := 2.0

## A pilha: o meio de cada coluna (Z) e quantos andares.
const COLUNAS: Array[float] = [-5.2, -8.1, -11.0]
const NIVEIS := 2
const NA_CARRETA := -1

## O pórtico: as pernas (X e Z), as vigas e a altura do quadro de garras (o
## fundo dele) em viagem, com o contêiner acima da pilha.
const PERNA_X := 3.4
const PERNAS_Z: Array[float] = [3.6, -13.2]
const ALTURA_VIGA := 10.0
const ALTO := 8.25
const REPOUSO := Vector3(0, ALTO, -2.6)
## Metros por segundo de lado e para cima, e quanto isso cai com carga.
const VELOCIDADE_LADO := 3.0
const VELOCIDADE_CABO := 2.6
const COM_CARGA := 0.75

const COR_ZARCAO := Color(0.63, 0.27, 0.2)
const COR_MARINHO := Color(0.16, 0.22, 0.31)
const COR_AMARELO := Color(0.95, 0.75, 0.1)
const COR_PISO := Color(0.36, 0.36, 0.355)

## IR até em cima do contêiner, DESCER, SUBIR com ele, LEVAR até em cima do
## destino, POR; SOLTAR sobe de garra vazia e VOLTAR vai para o repouso.
enum Passo { PARADO, IR, DESCER, SUBIR, LEVAR, POR, SOLTAR, VOLTAR }

## Largura (X) do terreno e onde ele começa ao sul da pista (Z).
var terreno := Vector2(90, 26)
var carro: Carro
var trabalhando := false
var levando := ""

## Os contêineres da pilha: lugar (coluna + andar × colunas) → {"id", "virado",
## "ordem", "no" (o corpo no mundo; null = está na garra)}.
var _pilha: Dictionary = {}
## Cresce a cada contêiner que chega: o de menor ordem é o próximo a sair.
var _ordem := 0
var _passo := Passo.PARADO
var _tempo := 0.0
var _duracao := 1.0
var _origem := 0
var _destino := 0
var _carreta: Carreta
## O fundo do quadro de garras e o giro dele em Y: no começo da viagem e agora.
var _de := REPOUSO
var _giro_de := 0.0
var _garra := REPOUSO
var _giro := 0.0
## As portas do contêiner na garra viradas para -X.
var _virado := false
var _avisou: Carreta

var _ponte: Node3D
var _talha: Node3D
var _quadro: Node3D
var _cabos: Array[MeshInstance3D] = []
var _na_garra: Node3D
var _sinal: StandardMaterial3D


func _ready() -> void:
	_montar_terreno()
	_montar_portico()
	_desenhar()


# ------------------------------------------------------------------ save

## A pilha de um jogo novo. Os de cima saem primeiro.
func iniciais() -> Array:
	return [
		{"id": "portomar", "lugar": 0, "virado": false, "ordem": 3},
		{"id": "maranta", "lugar": 1, "virado": false, "ordem": 4},
		{"id": "salinas", "lugar": 2, "virado": true, "ordem": 2},
		{"id": "alisios", "lugar": 3, "virado": false, "ordem": 1},
	]


func para_lista() -> Array:
	var lista: Array = []
	for lugar: int in _pilha:
		var c: Dictionary = _pilha[lugar]
		lista.append({"id": c["id"], "lugar": lugar, "virado": c["virado"], "ordem": c["ordem"]})
	return lista


func restaurar(lista: Array) -> void:
	for lugar: int in _pilha:
		if _pilha[lugar]["no"] != null:
			(_pilha[lugar]["no"] as Node).queue_free()
	_pilha.clear()
	for d: Variant in lista:
		if not d is Dictionary:
			continue
		var lugar := int(d.get("lugar", -1))
		if lugar < 0 or lugar >= COLUNAS.size() * NIVEIS or _pilha.has(lugar) or ModeloConteiner.buscar(str(d.get("id", ""))) == null:
			continue
		_empilhar(lugar, str(d["id"]), bool(d.get("virado", false)), int(d.get("ordem", 0)))
		_ordem = maxi(_ordem, int(d.get("ordem", 0)))


# ------------------------------------------------------------------ pilha

func _empilhar(lugar: int, id: String, virado: bool, ordem: int) -> void:
	var corpo := StaticBody3D.new()
	corpo.collision_layer = 1
	corpo.collision_mask = 0
	corpo.set_meta("piso", Pisos.ASFALTO)
	corpo.transform = Transform3D(_base(0.0, virado), _fundo_do_lugar(lugar))
	corpo.add_child(ModeloConteiner.buscar(id).visual())
	var forma := CollisionShape3D.new()
	forma.shape = ModeloConteiner.colisao()
	forma.position.y = ModeloConteiner.TAMANHO.y * 0.5
	corpo.add_child(forma)
	add_child(corpo)
	_pilha[lugar] = {"id": id, "virado": virado, "ordem": ordem, "no": corpo}


## O centro do fundo de um contêiner neste lugar.
func _fundo_do_lugar(lugar: int) -> Vector3:
	@warning_ignore("integer_division")
	return Vector3(0, ModeloConteiner.TAMANHO.y * (lugar / COLUNAS.size()), COLUNAS[lugar % COLUNAS.size()])


## Quantos há na coluna.
func _altura(coluna: int) -> int:
	var n := 0
	while n < NIVEIS and _pilha.has(coluna + n * COLUNAS.size()):
		n += 1
	return n


## O lugar do contêiner que sai agora: entre os de cima, o que chegou há mais
## tempo; -1 se a pilha está vazia.
func _proximo() -> int:
	var melhor := -1
	for coluna in COLUNAS.size():
		if _altura(coluna) == 0:
			continue
		var lugar := coluna + (_altura(coluna) - 1) * COLUNAS.size()
		if melhor < 0 or _pilha[lugar]["ordem"] < _pilha[melhor]["ordem"]:
			melhor = lugar
	return melhor


## Onde pôr o que chega: na coluna mais baixa e, entre iguais, em cima do que
## chegou por último, para não enterrar o próximo a sair; -1 se não cabe.
func _livre() -> int:
	var melhor := -1
	var nota := INF
	for coluna in COLUNAS.size():
		var n := _altura(coluna)
		if n >= NIVEIS:
			continue
		var ordem: int = _pilha[coluna + (n - 1) * COLUNAS.size()]["ordem"] if n > 0 else 0
		var esta := n * 1e6 - ordem
		if esta < nota:
			nota = esta
			melhor = coluna + n * COLUNAS.size()
	return melhor


# ------------------------------------------------------------------ trabalho

func _physics_process(delta: float) -> void:
	var c := _embaixo()
	_orientar(c)
	if _passo == Passo.PARADO:
		_comecar(c)
	else:
		if _depende_da_carreta() and (c != _carreta or c.velocidade_kmh() > Carreta.VELOCIDADE_MANOBRA):
			_desistir()
		_tempo = minf(_tempo + delta, _duracao)
		if _tempo >= _duracao:
			_chegar()
	trabalhando = _passo != Passo.PARADO
	_mover()
	_desenhar()


## O porta-contêiner parado embaixo do pórtico, ou null. Diz a cada carreta se
## é ela.
func _embaixo() -> Carreta:
	var achada: Carreta = null
	for no in get_tree().get_nodes_in_group(Carreta.GRUPO):
		var c := no as Carreta
		if c == null or not c.modelo.leva_conteiner:
			continue
		var d := to_local(c.global_transform * c.modelo.carga_base)
		c.no_portico = absf(d.x) < FOLGA_AO_LONGO and absf(d.z) < FOLGA_DE_LADO and absf(d.y) < 4.0 \
			and absf(rad_to_deg(_torta(c))) < ANGULO
		if c.no_portico:
			achada = c
		elif c != _carreta:
			c.pediu_portico = false
	return achada


## O giro (em Y) do eixo da carreta em relação à pista, para o lado mais perto.
func _torta(c: Carreta) -> float:
	var tras := global_basis.inverse() * c.global_basis.z
	if tras.x < 0.0:
		tras = -tras
	return atan2(-tras.z, tras.x)


## O sinal, e uma dica por parada.
func _orientar(c: Carreta) -> void:
	_sinal.emission = Color(0.1, 0.9, 0.2) if c != null else Color(0.9, 0.08, 0.05)
	if c == null:
		_avisou = null
	elif c != _avisou and c.velocidade_kmh() <= VELOCIDADE and not c.pediu_portico:
		_avisou = c
		if carro != null and carro.carreta == c:
			Eventos.aviso.emit("Embaixo do pórtico: K põe um contêiner." if c.conteiner == "" else "Embaixo do pórtico: K tira o contêiner da %s." % ModeloConteiner.buscar(c.conteiner).armador)


func _comecar(c: Carreta) -> void:
	if c == null or not c.pediu_portico or c.velocidade_kmh() > VELOCIDADE:
		return
	var lugar := _proximo() if c.conteiner == "" else _livre()
	if lugar < 0:
		c.pediu_portico = false
		Eventos.aviso.emit("Não há contêiner na pilha." if c.conteiner == "" else "A pilha está cheia.")
		return
	_avisou = c
	c.abrir_lona()
	if not c.lona_livre():
		return
	_carreta = c
	_origem = lugar if c.conteiner == "" else NA_CARRETA
	_destino = NA_CARRETA if c.conteiner == "" else lugar
	_viajar(Passo.IR)


## A carreta ainda precisa estar parada ali: antes de a garra pegar o contêiner
## dela, ou até pôr um nela.
func _depende_da_carreta() -> bool:
	match _passo:
		Passo.IR, Passo.DESCER:
			return true
		Passo.SUBIR, Passo.LEVAR, Passo.POR:
			return _destino == NA_CARRETA
	return false


func _desistir() -> void:
	if is_instance_valid(_carreta):
		_carreta.pediu_portico = false
	_carreta = null
	Eventos.aviso.emit("O pórtico parou: a carreta saiu do lugar.")
	if levando == "":
		_viajar(Passo.SOLTAR)
		return
	# O contêiner volta para o lugar dele na pilha.
	_destino = _origem
	_viajar(Passo.LEVAR if _passo == Passo.LEVAR else Passo.SUBIR)


func _viajar(passo: Passo) -> void:
	_passo = passo
	_de = _garra
	_giro_de = _giro
	_tempo = 0.0
	var falta := _alvo()[0] as Vector3 - _de
	var ritmo := COM_CARGA if levando != "" else 1.0
	_duracao = 0.5 + maxf(Vector2(falta.x, falta.z).length() / VELOCIDADE_LADO, absf(falta.y) / VELOCIDADE_CABO) / ritmo


## Para onde o quadro vai neste passo: [posição, giro].
func _alvo() -> Array:
	match _passo:
		Passo.IR:
			return _em_cima(_origem, true)
		Passo.DESCER:
			return _em_cima(_origem, false)
		Passo.LEVAR:
			return _em_cima(_destino, true)
		Passo.POR:
			return _em_cima(_destino, false)
		Passo.SUBIR, Passo.SOLTAR:
			return [Vector3(_de.x, ALTO, _de.z), _giro_de]
	return [REPOUSO, 0.0]


## O topo do contêiner neste lugar (ou o alto, por cima dele) e o giro dele.
func _em_cima(lugar: int, no_alto: bool) -> Array:
	var p := Vector3.ZERO
	var giro := 0.0
	if lugar != NA_CARRETA:
		p = _fundo_do_lugar(lugar) + Vector3.UP * ModeloConteiner.TAMANHO.y
	elif is_instance_valid(_carreta):
		p = to_local(_carreta.global_transform * (_carreta.modelo.carga_base + Vector3.UP * ModeloConteiner.TAMANHO.y))
		giro = _torta(_carreta)
	if no_alto:
		p.y = ALTO
	return [p, giro]


func _chegar() -> void:
	_mover()
	match _passo:
		Passo.IR:
			_viajar(Passo.DESCER)
		Passo.DESCER:
			_pegar()
			_viajar(Passo.SUBIR)
		Passo.SUBIR:
			_viajar(Passo.LEVAR)
		Passo.LEVAR:
			_viajar(Passo.POR)
		Passo.POR:
			_por()
			_viajar(Passo.SOLTAR)
		Passo.SOLTAR:
			_viajar(Passo.VOLTAR)
		_:
			_passo = Passo.PARADO


func _pegar() -> void:
	if _origem == NA_CARRETA:
		var c := _carreta
		levando = c.conteiner
		# As portas dele, no terminal: para onde aponta a traseira da carreta,
		# ou o contrário, se ele está virado nela.
		_virado = ((global_basis.inverse() * c.global_basis.z).x < 0.0) != c.conteiner_virado
		_ordem += 1
		_pilha[_destino] = {"id": levando, "virado": _virado, "ordem": _ordem, "no": null}
		mudou.emit()
		c.definir_conteiner("")
		c.pediu_portico = false
		_carreta = null
		Eventos.aviso.emit("Contêiner fora da carreta. Pode sair.")
	else:
		var item: Dictionary = _pilha[_origem]
		levando = item["id"]
		_virado = item["virado"]
		(item["no"] as Node).queue_free()
		item["no"] = null
	_na_garra = ModeloConteiner.buscar(levando).visual()
	_na_garra.position.y = -ModeloConteiner.TAMANHO.y
	_na_garra.rotation.y = PI * 0.5 + (PI if _virado else 0.0)
	_quadro.add_child(_na_garra)


func _por() -> void:
	var id := levando
	levando = ""
	_na_garra.queue_free()
	_na_garra = null
	if _destino == NA_CARRETA:
		var c := _carreta
		_pilha.erase(_origem)
		c.definir_conteiner(id, ((global_basis.inverse() * c.global_basis.z).x < 0.0) != _virado)
		c.fechar_lona()
		c.pediu_portico = false
		_carreta = null
		Eventos.aviso.emit("Na carreta: %s. As travas fecharam, pode sair." % c.descrever_carga())
	else:
		_empilhar(_destino, id, _virado, _pilha[_destino]["ordem"])
	mudou.emit()


# ------------------------------------------------------------------ movimento

func _mover() -> void:
	if _passo == Passo.PARADO:
		return
	var t := smoothstep(0.0, 1.0, _tempo / _duracao)
	var alvo := _alvo()
	_garra = _de.lerp(alvo[0], t)
	_giro = lerpf(_giro_de, alvo[1], t)


func _desenhar() -> void:
	_ponte.position.z = _garra.z
	_talha.position = Vector3(_garra.x, ALTURA_VIGA + 0.95, _garra.z)
	_quadro.position = _garra
	_quadro.rotation.y = _giro
	# Os quatro cabos, da talha ao quadro.
	for i in _cabos.size():
		var canto := Vector3(1.9 if i % 2 == 0 else -1.9, 0, 0.55 if i < 2 else -0.55)
		var cima := _talha.position + canto
		var baixo := _garra + Basis(Vector3.UP, _giro) * canto + Vector3.UP * 0.4
		var eixo := cima - baixo
		var cabo := _cabos[i]
		cabo.position = (cima + baixo) * 0.5
		cabo.basis = Basis(Quaternion(Vector3.UP, eixo.normalized())) * Basis.from_scale(Vector3(1, eixo.length(), 1))


## O giro de um contêiner da pilha: o comprimento ao longo da pista, com as
## portas para +X ou, virado, para -X.
static func _base(giro: float, virado: bool) -> Basis:
	return Basis(Vector3.UP, giro + PI * 0.5 + (PI if virado else 0.0))


# ------------------------------------------------------------------ cenário

## O piso, a mureta ao norte e a oeste, as faixas da pista e os lugares da pilha.
func _montar_terreno() -> void:
	var mx := terreno.x * 0.5
	var meio := (terreno.y - FUNDO) * 0.5
	_caixa(Vector3(0, -0.5, meio), Vector3(terreno.x, 1.0, terreno.y + FUNDO), COR_PISO, true)
	var x := -mx + 1.5
	while x < mx:
		_caixa(Vector3(x, 0.45, -FUNDO + 0.4), Vector3(2.8, 0.9, 0.6), COR_CONCRETO, true)
		x += 3.0
	var z := -FUNDO + 1.5
	while z < terreno.y:
		_caixa(Vector3(-mx + 0.4, 0.45, z), Vector3(0.6, 0.9, 2.8), COR_CONCRETO, true)
		z += 3.0
	for dz: float in [-1.75, 1.75]:
		_caixa(Vector3(0, 0.012, dz), Vector3(26.0, 0.02, 0.16), Color(0.95, 0.85, 0.3), false)
	# O meio da carreta, e os cantos do contêiner na pista.
	_caixa(Vector3(0, 0.014, 0), Vector3(0.5, 0.02, 3.4), COR_ZARCAO, false)
	for coluna: float in COLUNAS:
		for dx: float in [-6.2, 6.2]:
			_caixa(Vector3(dx, 0.012, coluna), Vector3(0.12, 0.02, 2.6), Color(0.9, 0.9, 0.86), false)
		for dz: float in [-1.3, 1.3]:
			_caixa(Vector3(0, 0.012, coluna + dz), Vector3(12.5, 0.02, 0.1), Color(0.9, 0.9, 0.86), false)
	_placa(Vector3(mx - 3.0, 8.0, 6.0), "TERMINAL DE CONTÊINERES", Color(1, 0.75, 0.35), 90)
	for p: Vector3 in [Vector3(26, 0, -12), Vector3(-26, 0, -12), Vector3(-26, 0, 14)]:
		_poste(p)


## Quatro pernas, as vigas em que a ponte corre, a cabine e a garra.
func _montar_portico() -> void:
	for z: float in PERNAS_Z:
		for lado: float in [-1.0, 1.0]:
			_caixa(Vector3(lado * PERNA_X, 5.1, z), Vector3(0.5, 9.0, 0.5), COR_ZARCAO, true)
			_caixa(Vector3(lado * PERNA_X, 0.9, z), Vector3(0.62, 1.0, 0.62), COR_AMARELO, false)
			# Escora entre a perna e a travessa de cima.
			var escora := _caixa(Vector3(lado * (PERNA_X - 0.85), 8.5, z), Vector3(0.2, 2.3, 0.2), COR_ZARCAO, false)
			escora.rotation.z = -lado * 0.8
		# O truque de rodas no trilho, e a travessa no alto.
		_caixa(Vector3(0, 0.42, z), Vector3(PERNA_X * 2.0 + 2.2, 0.5, 0.6), COR_MARINHO, true)
		for dx: float in [-4.0, -2.8, 2.8, 4.0]:
			var roda := _cilindro(Vector3(dx, 0.26, z), 0.26, 0.18, COR_ACO, 14)
			roda.rotation.x = PI * 0.5
		_caixa(Vector3(0, 0.02, z), Vector3(16.0, 0.05, 0.16), COR_ACO, false)
		_caixa(Vector3(0, 9.35, z), Vector3(PERNA_X * 2.0, 0.45, 0.45), COR_ZARCAO, false)
	var z0 := PERNAS_Z[0] + 1.4
	var z1 := PERNAS_Z[1] - 0.8
	for lado: float in [-1.0, 1.0]:
		_caixa(Vector3(lado * PERNA_X, ALTURA_VIGA, (z0 + z1) * 0.5), Vector3(0.55, 0.85, z0 - z1), COR_ZARCAO, false)
		_caixa(Vector3(lado * PERNA_X, ALTURA_VIGA + 0.46, (z0 + z1) * 0.5), Vector3(0.14, 0.08, z0 - z1), COR_ACO, false)
		_letreiro(Vector3(lado * (PERNA_X + 0.285), ALTURA_VIGA, (z0 + z1) * 0.5), "PORTOMAR", 72, lado * PI * 0.5)
	for z: float in [z0, z1]:
		_caixa(Vector3(0, ALTURA_VIGA, z), Vector3(PERNA_X * 2.0 + 0.5, 0.6, 0.3), COR_ZARCAO, false)
	# A cabine, numa ponta da viga, e a escada na perna.
	_caixa(Vector3(PERNA_X, 8.75, 3.1), Vector3(1.3, 1.5, 1.5), Color(0.86, 0.85, 0.8), false)
	_caixa(Vector3(PERNA_X, 8.85, 3.06), Vector3(1.34, 0.8, 1.54), Color(0.1, 0.17, 0.2), false)
	for dx: float in [-0.22, 0.22]:
		_caixa(Vector3(PERNA_X + dx, 4.6, 4.05), Vector3(0.05, 8.2, 0.05), COR_AMARELO, false)
	var y := 0.7
	while y < 8.6:
		_caixa(Vector3(PERNA_X, y, 4.05), Vector3(0.44, 0.04, 0.04), COR_AMARELO, false)
		y += 0.35
	# O sinal: verde quando a carreta está no lugar.
	for dx: float in [-1.0, 1.0]:
		var caixa := _caixa(Vector3(dx * (PERNA_X + 0.3), 3.2, PERNAS_Z[0]), Vector3(0.12, 0.36, 0.36), COR_ACO, false) as MeshInstance3D
		if _sinal == null:
			_sinal = caixa.material_override as StandardMaterial3D
			_sinal.emission_enabled = true
			_sinal.emission_energy_multiplier = 1.5
		caixa.material_override = _sinal

	_ponte = Node3D.new()
	add_child(_ponte)
	for dz: float in [-0.95, 0.95]:
		_em(_ponte, _caixa(Vector3(0, ALTURA_VIGA + 0.66, dz), Vector3(PERNA_X * 2.0 + 0.5, 0.34, 0.3), COR_MARINHO, false))
	_talha = Node3D.new()
	add_child(_talha)
	_em(_talha, _caixa(Vector3(0, 0.3, 0), Vector3(4.2, 0.6, 1.9), COR_AMARELO, false))
	for dx: float in [-1.3, 1.3]:
		var tambor := _cilindro(Vector3(dx, 0.75, 0), 0.32, 1.5, COR_ACO, 16)
		tambor.rotation.x = PI * 0.5
		_em(_talha, tambor)
	_montar_quadro()
	for i in 4:
		_cabos.append(_cilindro(Vector3.ZERO, 0.028, 1.0, Color(0.1, 0.1, 0.1), 6))
	var luz := OmniLight3D.new()
	luz.position = Vector3(0, 9.0, 1.8)
	luz.light_color = Color(1.0, 0.93, 0.8)
	luz.light_energy = 3.0
	luz.omni_range = 18.0
	luzes.append(luz)
	add_child(luz)


## O quadro de garras: a viga ao longo do contêiner, as cabeceiras e, em cada
## canto, a trava e a aba que o guia. O fundo dele é y = 0.
func _montar_quadro() -> void:
	_quadro = Node3D.new()
	add_child(_quadro)
	var t := ModeloConteiner.TAMANHO
	for dz: float in [-0.5, 0.5]:
		_em(_quadro, _caixa(Vector3(0, 0.26, dz), Vector3(t.z - 0.3, 0.26, 0.2), COR_AMARELO, false))
	_em(_quadro, _caixa(Vector3(0, 0.34, 0), Vector3(4.4, 0.3, 1.3), COR_AMARELO, false))
	for lx: float in [-1.0, 1.0]:
		_em(_quadro, _caixa(Vector3(lx * (t.z * 0.5 - 0.1), 0.2, 0), Vector3(0.24, 0.3, t.x - 0.02), COR_AMARELO, false))
		for lz: float in [-1.0, 1.0]:
			_em(_quadro, _caixa(Vector3(lx * (t.z * 0.5 - 0.09), 0.03, lz * (t.x * 0.5 - 0.08)), Vector3(0.18, 0.06, 0.16), COR_ACO, false))
			_em(_quadro, _caixa(Vector3(lx * (t.z * 0.5 + 0.035), 0.0, lz * (t.x * 0.5 - 0.2)), Vector3(0.04, 0.5, 0.3), COR_MARINHO, false))


## Pendura uma peça do Patio em outro nó.
func _em(pai: Node3D, no: Node3D) -> void:
	remove_child(no)
	pai.add_child(no)
