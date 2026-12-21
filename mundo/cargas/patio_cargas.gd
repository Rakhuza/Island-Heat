class_name PatioCargas
extends Patio
## O pátio de cargas (docs/carretas.md), onde as carretas carregam e
## descarregam. Os grãos: a tulha, uma caixa comprida com quatro bicas sobre a
## pista do norte, que enche o graneleiro de soja de ponta a ponta sem ele
## andar; e a moega, a grade no chão da pista do meio, coberta, em que ele abre
## as bocas do fundo. O bitrem carrega e descarrega as duas carretas de uma vez,
## com o meio dele no meio da tulha e da moega. As duas pistas correm ao longo
## do eixo X e se atravessam nos dois sentidos. A carga geral: o armazém, a oeste, com
## duas baias na doca, uma de embarque e outra de desembarque, em que o baú
## encosta de ré com as portas abertas; os paletes entram ou saem uma fileira
## por vez, e a carreta pode ficar lá sem o cavalo. No bitrem baú, os da carreta
## da frente atravessam a de trás: ela enche primeiro e esvazia por último. O
## combustível: o braço de
## enchimento (BracoEnchimento), na pista ao sul da moega, que enche o tanque.
## As toras: na pista entre a tulha e a moega, a grua que carrega a florestal e
## a que a descarrega (GruaToras). Os contêineres: o terminal, colado ao norte,
## em que o pórtico (PorticoConteineres) os passa da pilha para a carreta.
## A entrada fica a leste (+X).
##
## Contrato:
##   recebe   carro (o do jogador; só a carreta dele carrega)
##   oferece  luzes (do Patio, para o ciclo do dia), tulha e moega (o meio de
##            cada uma no chão, no mundo), braco, gruas, portico, doca(baia)
##            (onde a traseira do baú encosta), carregando e vaga(id) (onde a
##            carreta começa num jogo novo)
##   faz      enche a carreta embaixo da tulha, passa os paletes na doca e diz
##            às carretas se as bocas delas estão na moega
##            (Carreta.no_descarregador) e se encostaram na doca (Carreta.na_doca)

## Tamanho do terreno (X, Z), em metros.
const TAMANHO := Vector2(90, 96)
const MATERIAL := "soja"
const TULHA := Vector3(-2, 0, -32)
const MOEGA := Vector3(2, 0, 2)
## Onde cada carreta começa: o pino-rei, com a frente para leste.
const VAGAS := {"graneleiro": Vector3(18, 1.32, 25), "bau": Vector3(36, 1.32, 33), "tanque": Vector3(27, 1.32, 41), "florestal": Vector3(32, 1.32, -42), "porta_conteiner": Vector3(22, 1.32, -53),
	"bitrem_graneleiro_dianteira": Vector3(-8, 1.32, -60), "bitrem_graneleiro_traseira": Vector3(-19, 1.32, -60),
	"bitrem_tanque_dianteira": Vector3(-2, 1.32, -67), "bitrem_tanque_traseira": Vector3(-13, 1.32, -67),
	"bitrem_bau_dianteira": Vector3(4, 1.32, -74), "bitrem_bau_traseira": Vector3(-7, 1.32, -74),
	"bitrem_florestal_dianteira": Vector3(-20, 1.32, -53), "bitrem_florestal_traseira": Vector3(-31, 1.32, -53)}
## Onde ficavam as vagas que mudaram: uma carreta salva nelas vai para a nova. A
## do baú tomava a reta do bitrem até a doca.
const VAGAS_ANTIGAS := {"bau": Vector3(4, 1.32, 33)}
## O meio do braço de enchimento do tanque.
const BRACO := Vector3(-8, 0, 14)
## O meio da pista em cada grua de toras: a que carrega e a que descarrega.
const GRUAS: Array[Vector3] = [Vector3(13, 0, -12), Vector3(-15, 0, -12)]
## O terminal de contêineres: o meio da pista embaixo do pórtico. O terreno dele
## vai da beira norte do pátio a PorticoConteineres.FUNDO.
const PORTICO := Vector3(0, 0, -82)

## As bicas ao longo da tulha: os montes do graneleiro.glb caem embaixo delas.
const BICAS := [-4.15, -1.35, 1.45, 4.25]
const ALTURA_BICA := 4.35
## O meio da carga a até isto do meio da tulha (ao longo e de lado) carrega.
const FOLGA_AO_LONGO := 1.6
const FOLGA_DE_LADO := 1.0
## Meio tamanho da grade da moega (X, Z): as bocas têm de ficar em cima dela, e
## as do bitrem ficam a 6,45 m uma da outra.
const MEIA_MOEGA := Vector2(4.2, 1.3)
## Só carrega parado (km/h). A lona enrola antes.
const VELOCIDADE := 2.0
## Segundos para encher uma carreta vazia.
const SEGUNDOS_CHEIA := 15.0

## As baias da doca: o ponto do chão em que a traseira encosta, no para-choque
## de borracha. A carreta fica virada para leste.
enum Baia { EMBARQUE, DESEMBARQUE }
const DOCAS := {Baia.EMBARQUE: Vector3(-34, 0, 33), Baia.DESEMBARQUE: Vector3(-34, 0, 41)}
const NOMES_DOCA := {Baia.EMBARQUE: "EMBARQUE", Baia.DESEMBARQUE: "DESEMBARQUE"}
const CARGA_DOCA := "carga_geral"
## O que falta para encostar, o desvio de lado (m) e de ângulo (graus) que a
## doca aceita; a segunda conta é a do engate assistido.
const FOLGA_DOCA: Array[Vector3] = [Vector3(0.7, 0.5, 6.0), Vector3(1.5, 0.9, 12.0)]
## Altura do piso da doca: a do assoalho do baú.
const ALTURA_DOCA := 1.48
## Segundos para passar uma fileira de paletes.
const SEGUNDOS_FILEIRA := 1.5
## Até onde a chapa niveladora desce para o assoalho mais baixo de um caminhão
## (graus) e a parte dela que fica para fora da doca, que a conta usa (m).
const NIVELADORA_MAXIMA := 30.0
const COMPRIMENTO_NIVELADORA := 1.2

const COR_PISO := Color(0.34, 0.34, 0.335)
const COR_ZINCO := Color(0.68, 0.71, 0.73)
const COR_VERDE := Color(0.16, 0.36, 0.22)
const COR_AMARELO := Color(0.95, 0.75, 0.1)
const COR_AZUL := Color(0.16, 0.28, 0.52)
const COR_PAREDE := Color(0.8, 0.79, 0.74)
const COR_BORRACHA := Color(0.06, 0.06, 0.065)

var carro: Carro
## Material que está caindo agora ("" = nenhum).
var carregando := ""
## O meio da tulha e o da moega, no chão, no mundo.
var tulha := Vector3.ZERO
var moega := Vector3.ZERO
var braco: BracoEnchimento
## A que carrega e a que descarrega, nessa ordem.
var gruas: Array[GruaToras] = []
var portico: PorticoConteineres

var _caindo: Array[CPUParticles3D] = []
## As carretas com a lona enrolada embaixo da tulha, e se o jogador já ouviu que
## encheram.
var _abertas: Array[Carreta] = []
var _avisou_cheia := false
var _dentro := false
## Por baia: a carreta encostada, o que o jogador já ouviu sobre ela, o tempo da
## fileira que está passando, a niveladora (a chapa que vai até o assoalho) e o
## sinal (verde = encostou direito).
var _encostada := {Baia.EMBARQUE: null, Baia.DESEMBARQUE: null}
var _dito := {Baia.EMBARQUE: "", Baia.DESEMBARQUE: ""}
var _tempo := {Baia.EMBARQUE: 0.0, Baia.DESEMBARQUE: 0.0}
var _niveladoras: Dictionary = {}
var _sinais: Dictionary = {}
## Quanto cada niveladora desce (graus), até o assoalho mais baixo de um caminhão.
var _inclinacao := {Baia.EMBARQUE: 0.0, Baia.DESEMBARQUE: 0.0}


func _ready() -> void:
	tulha = global_transform * TULHA
	moega = global_transform * MOEGA
	_caixa(Vector3(0, -0.5, 0), Vector3(TAMANHO.x, 1.0, TAMANHO.y), COR_PISO, true)
	# Ao norte, os blocos ficam só atrás dos silos: o resto abre para o terminal.
	_mureta(TAMANHO, Vector2(-21.0, 15.0))
	_montar_tulha()
	_montar_silos()
	_montar_moega()
	_montar_armazem()
	braco = BracoEnchimento.new()
	braco.name = "BracoEnchimento"
	braco.position = BRACO
	add_child(braco)
	luzes.append_array(braco.luzes)
	for i in GRUAS.size():
		var grua := GruaToras.new()
		grua.name = "Grua%d" % (i + 1)
		grua.poe = i == 0
		grua.position = GRUAS[i]
		add_child(grua)
		luzes.append_array(grua.luzes)
		gruas.append(grua)
	portico = PorticoConteineres.new()
	portico.name = "PorticoConteineres"
	portico.position = PORTICO
	portico.terreno = Vector2(TAMANHO.x, -TAMANHO.y * 0.5 - PORTICO.z)
	add_child(portico)
	luzes.append_array(portico.luzes)
	_vagas()
	_placa(Vector3(TAMANHO.x * 0.5 - 3.0, 8.0, 18), "PÁTIO DE CARGAS", Color(1, 0.75, 0.35), 110)
	for p: Vector3 in [Vector3(30, 0, -16), Vector3(30, 0, 19), Vector3(-32, 0, -16), Vector3(-32, 0, 24)]:
		_poste(p)


## Onde a carreta começa: o pino-rei na altura da quinta roda, virada para leste.
func vaga(id: String) -> Transform3D:
	return global_transform * Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0)), VAGAS[id])


## Este ponto (o pino-rei de uma carreta salva) é a vaga antiga dela.
func na_vaga_antiga(id: String, ponto: Vector3) -> bool:
	if not VAGAS_ANTIGAS.has(id):
		return false
	var d := global_transform * (VAGAS_ANTIGAS[id] as Vector3) - ponto
	return Vector2(d.x, d.z).length() < 0.3


## Onde a traseira da carreta encosta na baia, no chão, no mundo.
func doca(baia: Baia) -> Vector3:
	return global_transform * (DOCAS[baia] as Vector3)


# ------------------------------------------------------------------ carga

func _physics_process(delta: float) -> void:
	braco.carro = carro
	portico.carro = carro
	_usar_doca(delta)
	for no in get_tree().get_nodes_in_group(Carreta.GRUPO):
		var c := no as Carreta
		if c != null and c.modelo.tem_bocas():
			c.no_descarregador = _na_moega(c)
	var enchendo: Array[Carreta] = []
	if carro != null and not carro.freeze:
		_avisar_entrada()
		if carro.carreta != null:
			enchendo = _encher(_embaixo_da_tulha(carro.carreta), delta)
	carregando = MATERIAL if not enchendo.is_empty() else ""
	for i in _caindo.size():
		var cai := enchendo.any(func(c: Carreta) -> bool: return _sob_a_bica(c, i))
		if _caindo[i].emitting != cai:
			_caindo[i].emitting = cai


## Todas as bocas da carreta em cima da grade.
func _na_moega(c: Carreta) -> bool:
	for z in c.modelo.bocas:
		var d := global_basis.inverse() * (c.global_transform * Vector3(0, c.modelo.altura_bocas, z) - moega)
		if absf(d.x) > MEIA_MOEGA.x or absf(d.z) > MEIA_MOEGA.y or absf(d.y) > 2.5:
			return false
	return true


## As carretas do conjunto que a tulha enche onde ele está: as duas do bitrem,
## com o meio dele no meio dela, ou a que estiver com o meio da carga lá.
func _embaixo_da_tulha(primeira: Carreta) -> Array[Carreta]:
	var graneleiras: Array[Carreta] = []
	for c in primeira.unidades():
		if MATERIAL in c.modelo.materiais:
			graneleiras.append(c)
	if graneleiras.size() > 1:
		var a := graneleiras[0]
		var b := graneleiras[-1]
		var meio := (a.global_transform * Vector3(0, a.modelo.carga_base.y, a.modelo.caixa_carga.x) + b.global_transform * Vector3(0, b.modelo.carga_base.y, b.modelo.caixa_carga.y)) * 0.5
		if _na_tulha(meio) and graneleiras.all(func(c: Carreta) -> bool: return absf(_ate_a_tulha(c.global_transform * c.modelo.carga_base).z) < FOLGA_DE_LADO):
			return graneleiras
	return graneleiras.filter(func(c: Carreta) -> bool: return _na_tulha(c.global_transform * c.modelo.carga_base))


func _ate_a_tulha(ponto: Vector3) -> Vector3:
	return global_basis.inverse() * (ponto - tulha)


func _na_tulha(ponto: Vector3) -> bool:
	var d := _ate_a_tulha(ponto)
	return absf(d.x) < FOLGA_AO_LONGO and absf(d.z) < FOLGA_DE_LADO and absf(d.y) < 4.0


## A bica `i` fica em cima da caixa desta carreta.
func _sob_a_bica(c: Carreta, i: int) -> bool:
	var caixa := c.modelo.caixa_carga
	if caixa.x == caixa.y:
		return true
	var z := (c.global_transform.affine_inverse() * (global_transform * (TULHA + Vector3(BICAS[i], 0, 0)))).z
	return z > caixa.x + 0.2 and z < caixa.y - 0.2


## Enrola as lonas e enche um pouco as carretas paradas. Devolve as que estão
## recebendo.
func _encher(embaixo: Array[Carreta], delta: float) -> Array[Carreta]:
	var enchendo: Array[Carreta] = []
	_abertas = _abertas.filter(func(c: Carreta) -> bool: return is_instance_valid(c) and c in embaixo and c.velocidade_kmh() <= VELOCIDADE and not c.bocas_abertas)
	if _abertas.is_empty():
		_avisou_cheia = false
	for c in embaixo:
		if c.velocidade_kmh() > VELOCIDADE or c.bocas_abertas or c.peso_carga >= c.modelo.carga_maxima or not c.aceita(MATERIAL):
			continue
		if not c in _abertas:
			if _abertas.is_empty():
				Eventos.aviso.emit("Enrolando a lona para carregar %s. Dá para sair antes de encher." % MaterialCarga.buscar(MATERIAL).nome)
			_abertas.append(c)
			c.abrir_lona()
		if c.lona_livre():
			c.encher(c.modelo.carga_maxima / SEGUNDOS_CHEIA * delta, MATERIAL)
			enchendo.append(c)
	if not enchendo.is_empty() and not _avisou_cheia and embaixo.all(func(c: Carreta) -> bool: return c.peso_carga >= c.modelo.carga_maxima):
		_avisou_cheia = true
		if carro.carreta.unidades().size() == 1:
			Eventos.aviso.emit("Carreta cheia: %s. A lona fecha quando você andar." % carro.carreta.descrever_carga())
		elif embaixo.size() > 1:
			Eventos.aviso.emit("Bitrem cheio: %s. As lonas fecham quando você andar." % carro.carreta.descrever_carga_do_conjunto())
		else:
			Eventos.aviso.emit("Carreta %s cheia: %s. Pare com o meio da outra embaixo da tulha." % ["da frente" if embaixo[0] == carro.carreta else "de trás", embaixo[0].descrever_carga()])
	return enchendo


## Em cada baia, passa os paletes da carreta que encostou (com ou sem cavalo)
## ou do caminhão com baú (BauCaminhao) do jogador.
func _usar_doca(delta: float) -> void:
	var antes := _encostada.duplicate()
	for baia: Baia in DOCAS:
		_encostada[baia] = null
	for no in get_tree().get_nodes_in_group(Carreta.GRUPO):
		var c := no as Carreta
		if c == null or not c.modelo.tem_portas():
			continue
		c.na_doca = false
		for baia: Baia in DOCAS:
			if _encostou(c, baia):
				c.na_doca = true
				_encostada[baia] = c
	var bau := _bau_do_carro()
	if bau != null:
		bau.na_doca = false
		for baia: Baia in DOCAS:
			if _encostou_ponto(_traseira(carro), carro.global_basis.z, baia):
				bau.na_doca = true
				_encostada[baia] = carro
	for baia: Baia in DOCAS:
		var no: Node3D = _encostada[baia]
		if no != antes[baia]:
			_dito[baia] = ""
			_tempo[baia] = 0.0
			(_sinais[baia] as StandardMaterial3D).emission = Color(0.1, 0.9, 0.2) if no != null else Color(0.9, 0.08, 0.05)
		var pronta := false
		var descer := 0.0
		if no is Carreta:
			pronta = (no as Carreta).portas_livres()
		elif no is Carro:
			pronta = ((no as Carro).implemento as BauCaminhao).portas_livres()
			# O assoalho do caminhão fica abaixo da doca: a chapa desce até ele.
			var piso := global_transform.affine_inverse() * (no.global_transform * Vector3(0, (((no as Carro).implemento as BauCaminhao).dados as ModeloBauCaminhao).piso, 0))
			descer = rad_to_deg(atan2(maxf(ALTURA_DOCA - piso.y, 0.0), COMPRIMENTO_NIVELADORA))
		# A chapa corre sobre o piso da doca até entrar meio metro no baú.
		var sai := 0.0
		if pronta:
			sai = clampf(_ate_a_doca_ponto(_traseira(no), baia).x, 0.0, 1.5) + 0.5
		_inclinacao[baia] = move_toward(float(_inclinacao[baia]), minf(descer, NIVELADORA_MAXIMA) if pronta else 0.0, delta * 20.0)
		var chapa := _niveladoras[baia] as Node3D
		chapa.position.x = move_toward(chapa.position.x, (DOCAS[baia] as Vector3).x - 0.95 + sai, delta * 2.0)
		# Desce em volta da borda da doca: só a parte para fora dela inclina.
		var fora := maxf(chapa.position.x + 0.85 - (DOCAS[baia] as Vector3).x, 0.0)
		var a := deg_to_rad(float(_inclinacao[baia]))
		chapa.rotation.z = -a
		chapa.position.y = ALTURA_DOCA + 0.03 - tan(a) * fora * 0.5
		if no is Carreta:
			_passar_paletes(no as Carreta, baia, delta)
		elif no is Carro:
			_passar_paletes_caminhao(no as Carro, baia, delta)


## O baú do caminhão do jogador, se ele tem um.
func _bau_do_carro() -> BauCaminhao:
	if carro == null or carro.freeze:
		return null
	return carro.implemento as BauCaminhao


## Onde termina, atrás, a carreta ou o baú do caminhão, no mundo.
func _traseira(no: Node3D) -> Vector3:
	if no is Carreta:
		return no.global_transform * Vector3(0, 0, (no as Carreta).modelo.traseira)
	var bau := (no as Carro).implemento as BauCaminhao
	return no.global_transform * Vector3(0, 0, (bau.dados as ModeloBauCaminhao).traseira)


## Da doca à traseira da carreta, no pátio: quanto falta (X) e o desvio (Z).
func _ate_a_doca(c: Carreta, baia: Baia) -> Vector3:
	return _ate_a_doca_ponto(_traseira(c), baia)


func _ate_a_doca_ponto(traseira: Vector3, baia: Baia) -> Vector3:
	return global_transform.affine_inverse() * traseira - (DOCAS[baia] as Vector3)


func _encostou(c: Carreta, baia: Baia) -> bool:
	return _encostou_ponto(_traseira(c), c.global_basis.z, baia)


## A traseira (no mundo), com a parte de trás virada para `tras`, encostou.
func _encostou_ponto(traseira: Vector3, tras_mundo: Vector3, baia: Baia) -> bool:
	var folga := FOLGA_DOCA[1 if Carreta.engate_assistido else 0]
	var d := _ate_a_doca_ponto(traseira, baia)
	if d.x < -0.6 or d.x > folga.x or absf(d.z) > folga.y or absf(d.y) > 2.5:
		return false
	var tras := global_basis.inverse() * tras_mundo
	return tras.x < 0.0 and absf(rad_to_deg(atan2(tras.z, -tras.x))) < folga.z


func _passar_paletes(c: Carreta, baia: Baia, delta: float) -> void:
	if c.velocidade_kmh() > VELOCIDADE:
		_tempo[baia] = 0.0
		return
	if not c.portas_abertas:
		_dizer(baia, "Encostou com as portas fechadas. Avance uns 2 m, pare e aperte K para abrir.")
		return
	if not c.portas_livres():
		return
	# No bitrem, c é a de trás; a da frente só se alcança pela passagem.
	var frente: Carreta = c.dianteira if c.divide_passagem() else null
	if frente != null and not c.reta_com_a_frente():
		_dizer(baia, "O bitrem está dobrado, e a passagem entre os baús só abre com ele reto. Avance, endireite e encoste de novo.")
		return
	if frente != null and not c.passagem_livre():
		return
	var entra := baia == Baia.EMBARQUE
	var alvo := _da_vez(c, frente, entra)
	if alvo == null:
		if c.paletes_parados() and (frente == null or frente.paletes_parados()):
			_dizer_que_acabou(baia, c, frente, entra)
		return
	if _tempo[baia] <= 0.0:
		_dizer(baia, "Na doca: carregando os paletes. Dá para sair antes de encher." if entra else "Na doca: descarregando %s." % (frente if frente != null else c).descrever_carga_do_conjunto())
	_tempo[baia] += delta
	if _tempo[baia] >= SEGUNDOS_FILEIRA:
		_tempo[baia] = 0.001
		var fileira := alvo.modelo.carga_maxima / alvo.modelo.fileiras
		alvo.definir_peso_carga(alvo.peso_carga + (fileira if entra else -fileira), CARGA_DOCA)


## O mesmo para o caminhão com baú: uma fileira a cada SEGUNDOS_FILEIRA.
func _passar_paletes_caminhao(c: Carro, baia: Baia, delta: float) -> void:
	var bau := c.implemento as BauCaminhao
	if absf(c.velocidade_kmh()) > VELOCIDADE:
		_tempo[baia] = 0.0
		return
	if not bau.portas_abertas:
		_dizer(baia, "Encostou com as portas fechadas. Avance uns 2 m, pare e aperte K para abrir.")
		return
	if not bau.portas_livres():
		return
	var entra := baia == Baia.EMBARQUE
	var cheio := bau.carga >= (bau.dados as ModeloBauCaminhao).carga_maxima - 0.5
	if (entra and cheio) or (not entra and bau.carga <= 0.0):
		if _dito[baia] == "" or str(_dito[baia]).begins_with("Na doca"):
			if _dito[baia] == "":
				_dizer(baia, "O baú já está cheio. Para descarregar, encoste na baia de desembarque." if entra else "O baú está vazio. Para carregar, encoste na baia de embarque.")
			else:
				_dizer(baia, "Baú cheio: %s. Pode sair; as portas fecham andando." % bau.descrever_carga() if entra else "Baú vazio. Pode sair; as portas fecham andando.")
		return
	if _tempo[baia] <= 0.0:
		_dizer(baia, "Na doca: carregando os paletes. Dá para sair antes de encher." if entra else "Na doca: descarregando %s." % bau.descrever_carga())
	_tempo[baia] += delta
	if _tempo[baia] >= SEGUNDOS_FILEIRA:
		_tempo[baia] = 0.001
		var kg := bau.peso_da_fileira()
		bau.carregar(bau.carga + (kg if entra else -kg), CARGA_DOCA)


## A carreta que recebe ou entrega a próxima fileira (null = acabou). Com uma
## fileira na de trás, ninguém passa por ela: enche primeiro a da frente, e
## esvazia primeiro a de trás.
func _da_vez(c: Carreta, frente: Carreta, entra: bool) -> Carreta:
	if entra:
		if frente != null and c.peso_carga <= 0.0 and frente.peso_carga < frente.modelo.carga_maxima:
			return frente
		return c if c.peso_carga < c.modelo.carga_maxima else null
	if c.peso_carga > 0.0:
		return c
	return frente if frente != null and frente.peso_carga > 0.0 else null


func _dizer_que_acabou(baia: Baia, c: Carreta, frente: Carreta, entra: bool) -> void:
	var qual := "baú" if frente == null else "bitrem"
	if _dito[baia] == "":
		_dizer(baia, "O %s já está cheio. Para descarregar, encoste na baia de desembarque." % qual if entra else "O %s está vazio. Para carregar, encoste na baia de embarque." % qual)
		return
	if str(_dito[baia]).begins_with("O %s" % qual) or str(_dito[baia]).begins_with(qual.capitalize()):
		return
	if not entra:
		_dizer(baia, "%s vazio. Pode sair; as portas fecham andando." % qual.capitalize())
	elif frente == null:
		_dizer(baia, "Baú cheio: %s. Pode sair; as portas fecham andando." % c.descrever_carga())
	elif frente.peso_carga < frente.modelo.carga_maxima:
		_dizer(baia, "Bitrem com %s: os paletes do baú de trás fecham a passagem, e o da frente não encheu. Descarregue o de trás primeiro." % frente.descrever_carga_do_conjunto())
	else:
		_dizer(baia, "Bitrem cheio: %s. Pode sair; as portas fecham andando." % frente.descrever_carga_do_conjunto())


## Avisa uma vez só por encostada (a mesma frase não repete).
func _dizer(baia: Baia, texto: String) -> void:
	if _dito[baia] == texto:
		return
	_dito[baia] = texto
	Eventos.aviso.emit(texto)


func _avisar_entrada() -> void:
	var p := global_transform.affine_inverse() * carro.global_position
	var norte := PORTICO.z - PorticoConteineres.FUNDO
	var dentro := absf(p.x) < TAMANHO.x * 0.5 and p.z < TAMANHO.y * 0.5 and p.z > norte and absf(p.y) < 6.0
	if dentro and not _dentro:
		if carro.implemento is BauCaminhao:
			Eventos.aviso.emit("Pátio de cargas: pare, abra as portas do baú com K e encoste de ré na doca do armazém.")
		elif carro.carreta != null and carro.carreta.unidades().size() > 1 and MATERIAL in carro.carreta.modelo.materiais:
			Eventos.aviso.emit("Pátio de cargas: pare com o meio do bitrem embaixo da tulha para carregar soja; na moega, K abre as bocas das duas.")
		elif carro.carreta != null and MATERIAL in carro.carreta.modelo.materiais:
			Eventos.aviso.emit("Pátio de cargas: pare embaixo da tulha para carregar soja; na moega, K abre as bocas do fundo.")
		elif carro.carreta != null and carro.carreta.ultima().divide_passagem():
			Eventos.aviso.emit("Pátio de cargas: pare, abra as portas do baú de trás com K e encoste o bitrem de ré, reto, na doca do armazém.")
		elif carro.carreta != null and carro.carreta.unidades().size() == 1 and carro.carreta.modelo.tem_passagem and not carro.carreta.modelo.tem_portas():
			Eventos.aviso.emit("Pátio de cargas: o baú da frente só usa a doca com o de trás engatado. Ele espera no terminal, ao norte, se ninguém o levou.")
		elif carro.carreta != null and carro.carreta.ultima().modelo.tem_portas():
			Eventos.aviso.emit("Pátio de cargas: pare, abra as portas do baú com K e encoste de ré na doca do armazém.")
		elif carro.carreta != null and carro.carreta.unidades().size() > 1 and carro.carreta.modelo.tem_mangueira():
			Eventos.aviso.emit("Pátio de cargas: pare com o meio do bitrem embaixo dos braços de enchimento para carregar gasolina. Ela é entregue no Posto do Trevo.")
		elif carro.carreta != null and carro.carreta.modelo.tem_mangueira():
			Eventos.aviso.emit("Pátio de cargas: pare embaixo do braço de enchimento para carregar gasolina. Ela é entregue no Posto do Trevo.")
		elif carro.carreta != null and carro.carreta.modelo.feixes > 0 and carro.carreta.unidades().size() > 1:
			Eventos.aviso.emit("Pátio de cargas: pare com o meio do bitrem ao lado da grua do depósito para carregar toras; a da serraria descarrega.")
		elif carro.carreta != null and carro.carreta.modelo.feixes > 0:
			Eventos.aviso.emit("Pátio de cargas: pare ao lado da grua do depósito para carregar toras; a da serraria descarrega.")
		elif carro.carreta != null and carro.carreta.modelo.leva_conteiner:
			Eventos.aviso.emit("Pátio de cargas: o terminal de contêineres fica ao norte. Pare embaixo do pórtico e aperte K.")
		elif carro.modelo.tem_quinta_roda() and carro.carreta == null:
			Eventos.aviso.emit("Pátio de cargas: as carretas esperam aqui um cavalo mecânico, se ninguém as levou.")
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


## O armazém: o piso na altura do assoalho do baú, uma abertura por baia, a
## marquise, os para-choques de borracha, o sinal e as faixas até a doca.
func _montar_armazem() -> void:
	var x := (DOCAS[Baia.EMBARQUE] as Vector3).x - 0.13
	var fundo := x - 10.0
	var z0 := (DOCAS[Baia.EMBARQUE] as Vector3).z - 4.6
	var z1 := (DOCAS[Baia.DESEMBARQUE] as Vector3).z + 4.6
	var zm := (z0 + z1) * 0.5
	var alto := 7.2
	_caixa(Vector3((x + fundo) * 0.5, ALTURA_DOCA * 0.5, zm), Vector3(10.0, ALTURA_DOCA, z1 - z0), COR_CONCRETO, true)
	# Paredes do fundo e dos lados, telhado e platibanda.
	var h := alto - ALTURA_DOCA
	var y := ALTURA_DOCA + h * 0.5
	_caixa(Vector3(fundo + 0.1, y, zm), Vector3(0.2, h, z1 - z0), COR_PAREDE, true)
	for z: float in [z0 + 0.1, z1 - 0.1]:
		_caixa(Vector3((x + fundo) * 0.5, y, z), Vector3(9.6, h, 0.2), COR_PAREDE, true)
	_caixa(Vector3((x + fundo) * 0.5, alto + 0.1, zm), Vector3(10.4, 0.2, z1 - z0 + 0.4), COR_ZINCO, true)
	# Frente: pilares entre as aberturas (3 m de largura por 3 m de altura) e a verga.
	var meia := 1.5
	var topo := ALTURA_DOCA + 3.0
	var borda := z0
	for baia: Baia in DOCAS:
		var z := (DOCAS[baia] as Vector3).z
		_caixa(Vector3(x - 0.1, (ALTURA_DOCA + topo) * 0.5, (borda + z - meia) * 0.5), Vector3(0.2, 3.0, z - meia - borda), COR_PAREDE, true)
		borda = z + meia
	_caixa(Vector3(x - 0.1, (ALTURA_DOCA + topo) * 0.5, (borda + z1) * 0.5), Vector3(0.2, 3.0, z1 - borda), COR_PAREDE, true)
	_caixa(Vector3(x - 0.1, (topo + alto) * 0.5, zm), Vector3(0.2, alto - topo, z1 - z0), COR_PAREDE, true)
	_caixa(Vector3(x + 0.02, alto - 0.35, zm), Vector3(0.1, 0.7, z1 - z0 + 0.4), COR_AZUL, false)
	_caixa(Vector3(x + 1.1, 5.0, zm), Vector3(2.4, 0.16, z1 - z0), COR_AZUL, false)
	_caixa(Vector3(x + 2.3, 5.02, zm), Vector3(0.1, 0.62, z1 - z0), COR_AZUL, false)
	_letreiro(Vector3(x + 0.09, 5.95, zm), "TRANSILHA CARGAS", 84, PI / 2.0)
	for baia: Baia in DOCAS:
		_montar_baia(baia, x, meia, topo)
	# Paletes esperando lá dentro, os mesmos do baú.
	var bau := (load("res://assets/modelos/carretas/bau.glb") as PackedScene).instantiate()
	var fila := 1
	for z: float in [z0 + 1.8, zm, z1 - 1.8]:
		for k in 3:
			var de := bau.find_child("paletes_%d" % fila, true, false) as Node3D
			fila += 1
			if de == null:
				continue
			var no := de.duplicate() as Node3D
			# No modelo, a fileira fica no lugar dela no baú: centra na origem.
			var caixa := (no as MeshInstance3D).get_aabb()
			var c := caixa.get_center()
			no.position = Vector3(fundo + 1.6 + k * 1.3, ALTURA_DOCA, z) - Basis(Vector3.UP, PI / 2.0) * Vector3(c.x, caixa.position.y, c.z)
			no.rotation.y = PI / 2.0
			add_child(no)
	bau.free()
	var luz := OmniLight3D.new()
	luz.position = Vector3((x + fundo) * 0.5, 6.0, zm)
	luz.light_color = Color(1.0, 0.92, 0.78)
	luz.light_energy = 1.6
	luz.omni_range = 11.0
	add_child(luz)


func _montar_baia(baia: Baia, x: float, meia: float, topo: float) -> void:
	var p := DOCAS[baia] as Vector3
	# Moldura da abertura e os dois para-choques em que o baú encosta.
	for lado: float in [-1.0, 1.0]:
		_caixa(Vector3(x + 0.03, (ALTURA_DOCA + topo) * 0.5, p.z + lado * (meia + 0.12)), Vector3(0.1, 3.0, 0.24), COR_BORRACHA, false)
		_caixa(Vector3(x + 0.065, ALTURA_DOCA - 0.22, p.z + lado * 0.88), Vector3(0.13, 0.4, 0.34), COR_BORRACHA, true)
		# Balizas, para entrar reto.
		_caixa(Vector3(x + 1.9, 0.45, p.z + lado * 1.95), Vector3(3.4, 0.16, 0.16), COR_AMARELO, false)
		for dx: float in [0.5, 1.9, 3.3]:
			_caixa(Vector3(x + dx, 0.22, p.z + lado * 1.95), Vector3(0.12, 0.44, 0.12), COR_AMARELO, false)
	_caixa(Vector3(x + 0.03, topo + 0.12, p.z), Vector3(0.1, 0.24, meia * 2.0 + 0.48), COR_BORRACHA, false)
	_letreiro(Vector3(x + 2.36, 5.02, p.z), NOMES_DOCA[baia], 52, PI / 2.0)
	_niveladoras[baia] = _caixa(Vector3(p.x - 0.95, ALTURA_DOCA + 0.03, p.z), Vector3(1.7, 0.03, 1.9), COR_ACO, false)
	var sinal := _caixa(Vector3(x + 0.1, 3.4, p.z - meia - 0.55), Vector3(0.16, 0.3, 0.3), COR_BORRACHA, false) as MeshInstance3D
	var m := sinal.material_override as StandardMaterial3D
	m.emission_enabled = true
	m.emission = Color(0.9, 0.08, 0.05)
	m.emission_energy_multiplier = 1.5
	_sinais[baia] = m
	for dz: float in [-1.75, 1.75]:
		_caixa(Vector3(p.x + 13.0, 0.012, p.z + dz), Vector3(19.0, 0.02, 0.16), Color(0.95, 0.85, 0.3), false)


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
