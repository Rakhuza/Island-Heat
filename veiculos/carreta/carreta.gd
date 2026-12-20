class_name Carreta
extends RigidBody3D
## Semirreboque (docs/caminhoes.md): um veículo próprio, sem motor, que fica
## onde foi deixado e engata na quinta roda de um cavalo mecânico. A física é a
## mesma das rodas do carro (RodaVeiculo), sem tração. Desengatada, a frente
## fica sobre os pés de apoio e as rodas ficam freadas; engatada, uma
## articulação liga o pino-rei à quinta roda (gira livre para os lados, pouco
## para cima e para baixo) e a carreta freia junto com o cavalo, com a força
## fixa da ficha (carregada, freia mais longe). O chão da carreta é cenário
## (camada 1): os carros sobem pelas rampas e andam nos dois andares, e o peso
## deles pesa sobre ela (RodaVeiculo devolve as forças ao chão que se move).
## Travado (carregar()), o carro vira carga: fica congelado, preso à carreta
## (o que está na seção basculante sobe e desce com ela), e soma a massa dele à
## dela. Descarregado, volta a ser um carro normal. A carga a granel é só um
## peso (definir_peso_carga()), que sobe o centro de massa conforme enche.
##
## Um ponto de carga enche com encher() e antes abre a lona, ou as tampas do
## tanque, ou solta as cintas das toras (abrir_lona()), que fecham sozinhas
## quando a carreta anda. As bocas do fundo, ou a mangueira do tanque
## (usar_bocas()), só abrem num ponto de descarga (no_descarregador, dito pela
## moega ou pelo posto) e fecham ao sair dele.
## O baú carrega de ré na doca (na_doca, dito pelo pátio), com as portas abertas
## (usar_portas()), que precisam de espaço atrás para girar e fecham sozinhas
## andando para a frente; quem mexe as portas e os paletes é a CargaPaletes.
## No bitrem baú, quem encosta é a de trás; com ela parada na doca, de portas
## abertas e reta com a da frente, a passagem entre as duas abre (passagem_aberta,
## na de trás) e os paletes da da frente atravessam a de trás.
## O porta-contêiner leva um ModeloConteiner inteiro (conteiner, o id dele), que
## só o pórtico do terminal põe e tira (definir_conteiner()): o jogador o pede
## com usar_portico(), parado embaixo dele (no_portico, dito pelo pórtico).
##
## Bitrem: a carreta com quinta roda atrás (ModeloCarreta.quinta_roda) puxa uma
## segunda, pela mesma articulação. O conjunto é freado pelo cavalo da frente,
## se move junto ao engatar ou teleportar, e só um cavalo 6x4 o puxa. De ré, a
## de trás endireita e fica firme com a da frente, e o conjunto se guia como uma
## carreta só.
##
## Contrato:
##   recebe   um ModeloCarreta (antes de entrar na cena)
##   oferece  engatar(cavalo, assistido), desengatar(), trator, rampas,
##            engatar_na_carreta(frente, assistido), dianteira, segunda,
##            procurar_segunda(frente) (estático), unidades(), ultima(),
##            cavalo_do_conjunto(), massa_do_conjunto(), freio_do_conjunto(),
##            peso_na_quinta_roda(), estabilidade_do_conjunto(),
##            articulacao_maxima(),
##            comprimento_do_conjunto(), peso_carga, material_carga,
##            definir_peso_carga(kg, material), aceita(material), encher(kg,
##            material), descrever_carga(), descrever_carga_do_conjunto(),
##            feixes_postos(), abrir_lona(), lona_livre(),
##            usar_bocas(), usar_bocas_do_conjunto(), bocas_abertas,
##            no_descarregador,
##            mangueira_ligada() (de 0 a 1), usar_portas(),
##            portas_abertas, portas_livres(), na_doca, paletes_parados(),
##            divide_passagem(), reta_com_a_frente(), passagem_aberta,
##            passagem_livre(),
##            conteiner, conteiner_virado, definir_conteiner(id, virado),
##            lugar_do_conteiner(), usar_portico(), no_portico, pediu_portico,
##            fechar_lona(),
##            proximas_rampas() (devolve o motivo de não poder, ou ""),
##            velocidade_kmh(), teleportar(), procurar_engate(cavalo) e
##            mais_proxima(posicao, raio), embaixo_de(carro) e
##            prancha_perto(carro) (estáticos),
##            carga, carregar(carro, local), descarregar(carro),
##            andar_aberto(), vaga_livre(modelo, andar, altura),
##            carro_mais_atras(andar), para_dicionario() e restaurar(dados)
##            (o save, seção "carretas"; a carga é salva por quem a põe)
##   emite    estado_mudou (engatou, desengatou, mudou as rampas ou a carga;
##            enchendo ou escoando, só no começo e no fim)

signal estado_mudou

const GRUPO := "carretas"
## Engate realista: o pino-rei a até esta distância da quinta roda (no plano),
## com o cavalo e a carreta alinhados até este ângulo e o cavalo quase parado.
const DISTANCIA_ENGATE := 0.5
const ANGULO_ENGATE := 30.0
## Engate assistido: basta parar perto; o jogo alinha a carreta.
const DISTANCIA_ASSISTIDO := 3.0
const ANGULO_ASSISTIDO := 45.0
## Diferença de altura que o engate aceita entre o pino-rei e a quinta roda.
const ALTURA_ENGATE := 0.4
## Até onde (m, da quinta roda ao pino-rei) o engate enxerga a carreta para
## orientar o jogador.
const RAIO_PROCURA := 8.0
## Altura do pino-rei sobre o chão de uma carreta parada nos pés (m).
const ALTURA_PINO := 1.32
## Velocidade máxima do cavalo para engatar, desengatar e mexer nas rampas, em km/h.
const VELOCIDADE_MANOBRA := 3.0
## Andando acima disto (km/h), as rampas recolhem sozinhas.
const VELOCIDADE_RECOLHE := 5.0
## Segundos para uma rampa ir de uma posição à outra.
const DURACAO_RAMPA := 1.5
## Folga da articulação para cima e para baixo e de lado (graus).
const FOLGA_ARFAGEM := 10.0
const FOLGA_ROLAGEM := 5.0
## Pés de apoio: rodinhas duras que seguram a frente parada.
const RAIO_PE := 0.08
const RIGIDEZ_PES := 600000.0
const AMORTECIMENTO_PES := 60000.0
## Com muito peso em cima, os pés endurecem para não afundar mais do que isto
## (m): senão, uma carreta curta e cheia ficava de nariz no chão.
const AFUNDA_PES := 0.08
## Quanto a carreta se inclina no prato da quinta roda até ele segurar tudo o
## que pode (graus; ver ModeloCarreta.apoio_lateral).
const INCLINA_NO_PRATO := 2.5
const PIVOS := ["rampa_traseira", "secao_superior"]
## Até onde (m) o carro alcança as rampas de uma carreta parada, e até onde o
## cavalo ganha a dica de engate.
const RAIO_RAMPAS := 20.0
const RAIO_DICA := 10.0
## Espaço entre os carros travados num andar, em metros.
const FOLGA_CARGA := 0.2
## Do meio da quinta roda ao fim do chassi de um cavalo, em metros.
const CHASSI_ATRAS_DA_QUINTA := 1.65
## Seção basculante do andar de cima (pivô onde a carga pode ficar).
const PIVO_SECAO := "secao_superior"
## Máscara de colisão de um carro solto (cenário e outros carros, como no Carro).
const MASCARA_CARRO := 1 | 2
## Solta, quanto do deslizamento os pneus e os pés tentam anular num quadro.
const CORRECAO_PARADA := 0.5
## Engatada, conta como parada com o cavalo abaixo desta velocidade (km/h).
const VELOCIDADE_PARADA := 1.0
## Válvula sensível à carga: o freio não passa desta fração do peso atual.
const LIMITE_FREIO := 0.55
## Fração da massa da segunda carreta que conta nas rodas da primeira, para
## segurá-la de lado (como Carro.MASSA_CARRETA_NAS_RODAS no cavalo).
const MASSA_SEGUNDA_NAS_RODAS := 0.5
## Segundos para a lona enrolar ou fechar e para as gavetas correrem.
const DURACAO_LONA := 1.4
const DURACAO_BOCAS := 0.5
## Segundos para ligar ou recolher a mangueira do tanque.
const DURACAO_MANGUEIRA := 2.0
## Para que lado (X) a lona enrola.
const X_LONA := -1.2
## Espaço atrás (m) para as portas do baú girarem, e a velocidade para a frente
## (km/h) em que elas fecham sozinhas.
const ESPACO_PORTAS := 1.45
const VELOCIDADE_FECHA_PORTAS := 8.0
## Até quantos graus o bitrem baú pode estar dobrado para a passagem abrir (a
## segunda conta é a do engate assistido).
const ANGULOS_PASSAGEM: Array[float] = [5.0, 10.0]
## De ré: quanto a dobra do bitrem fecha por metro (graus), a
## firmeza com que a de trás a segue (N·m por radiano, por kg dela) e o limite.
const FECHA_DE_RE := 2.0
const FIRMEZA_DE_RE := 90.0
const TORQUE_DE_RE := 14.0
## Solta, os pés seguram a frente mesmo com a carga toda nela: o centro de massa
## conta pelo menos isto atrás deles.
const ATRAS_DOS_PES := 0.3
const AVISO_6X4 := "Este conjunto pede um cavalo 6x4."

## Engate assistido (opção do jogador, em Salvamento "opcoes").
static var engate_assistido := false

@export var modelo: ModeloCarreta

## Cavalo engatado (null = desengatada, ou é a segunda de um bitrem).
var trator: Carro
## Bitrem: a carreta em que esta engata, e a que engata nesta (null = nenhuma).
var dianteira: Carreta
var segunda: Carreta
## Carga a granel, em kg, e o id do material ("" = vazia ou sem material).
var peso_carga := 0.0
var material_carga := ""
var bocas_abertas := false
## Está num ponto de descarga: as bocas em cima da moega (o pátio de cargas diz)
## ou o engate da mangueira ao lado das bocas do posto (a DescargaPosto diz).
var no_descarregador := false
var portas_abertas := false
## Encostada de ré numa doca (o pátio de cargas diz).
var na_doca := false
## A chapa e as portas entre esta, a de trás de um bitrem baú, e a da frente.
var passagem_aberta := false
## O contêiner que ela leva ("" = nenhum), e se as portas dele estão para a
## frente dela.
var conteiner := ""
var conteiner_virado := false
## Parada embaixo do pórtico, e o jogador o chamou (o PorticoConteineres diz o
## primeiro e apaga o segundo quando acaba ou desiste).
var no_portico := false
var pediu_portico := false
var rampas: ModeloCarreta.Rampas = ModeloCarreta.Rampas.RECOLHIDAS
var rodas: Array[RodaVeiculo] = []
var pes: Array[RodaVeiculo] = []
## Ângulo atual de cada pivô (graus), que anda até o da posição das rampas.
var angulos: Dictionary = {}
var rodas_no_chao := 0
## Carros travados: [{"carro": Carro, "pivo": nome do pivô ("" = parte fixa),
## "local": Transform3D no corpo, ou no pivô}].
var carga: Array[Dictionary] = []

var _junta: Generic6DOFJoint3D
var _prep_rodas := Preparacao.new()
var _prep_pes := Preparacao.new()
var _quadro := RodaVeiculo.Quadro.new()
## nome do pivô → {"base": Transform3D, "formas": [CollisionShape3D], "locais": [Transform3D]}
var _pivos_colisao: Dictionary = {}
## nome do pivô → [Node3D do modelo, Transform3D de repouso]
var _pivos_visuais: Dictionary = {}
var _rodas_visuais: Array[Node3D] = []
var _bases_rodas: Array[Vector3] = []
var _no_pes: Node3D
var _lona_aberta := false
## 0 = lona (ou tampas) fechada, 1 = aberta; 0 = bocas fechadas (ou mangueira
## guardada), 1 = abertas.
var _lona := 0.0
var _bocas := 0.0
## Nós do modelo que a carga mexe, e o lugar de repouso de cada um.
var _no_carga: Node3D
var _no_lona: Node3D
var _no_lona_enrolada: Node3D
var _nos_bocas: Array[Node3D] = []
var _repouso: Dictionary = {}
var _caindo: Array[CPUParticles3D] = []
var _paletes: CargaPaletes
## De ré: a dobra que a de trás segue (radianos).
var _de_re := false
var _dobra_de_re := 0.0
var _nos_tampas: Array[Node3D] = []
var _feixes: CargaFeixes
var _nos_travas: Array[Node3D] = []
var _no_conteiner: Node3D
var _forma_conteiner: CollisionShape3D
var _teleporte_pendente := false
var _teleporte_destino := Transform3D()


func _ready() -> void:
	add_to_group(GRUPO)
	mass = modelo.massa
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = modelo.centro_massa
	inertia = modelo.inercia
	can_sleep = false
	angular_damp = 0.6
	linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	linear_damp = 0.0
	# O chão da carreta é cenário: as rodas dos carros o enxergam. Os carros
	# batem nela pela máscara deles; a dela não inclui os carros, e assim os
	# travados (sem máscara) não a empurram.
	collision_layer = 1
	collision_mask = 1
	set_meta("piso", Pisos.ASFALTO)
	var mat := PhysicsMaterial.new()
	mat.friction = 0.6
	physics_material_override = mat

	_prep_rodas.curso_suspensao = modelo.curso
	_prep_rodas.rigidez_mola = modelo.rigidez_mola
	_prep_rodas.amortecimento = modelo.amortecimento
	_prep_pes.curso_suspensao = modelo.pes_curso
	_prep_pes.rigidez_mola = RIGIDEZ_PES
	_prep_pes.amortecimento = AMORTECIMENTO_PES
	for posicao in modelo.posicoes_rodas():
		rodas.append(RodaVeiculo.new(posicao, modelo.raio_roda, false))
	for lado in [-1.0, 1.0]:
		pes.append(RodaVeiculo.new(Vector3(lado * modelo.pes_x, modelo.pes_altura, modelo.pes_z), RAIO_PE, false))
	_montar_colisao()
	_montar_visual()
	for nome: String in PIVOS:
		angulos[nome] = _angulo_alvo(nome)
	_aplicar_pivos()


## Cria uma carreta do modelo, pronta para pôr na cena.
static func criar(novo: ModeloCarreta) -> Carreta:
	var c := Carreta.new()
	c.modelo = novo
	c.name = "Carreta"
	return c


## Presa a um cavalo ou, num bitrem, à carreta da frente.
func engatada() -> bool:
	return is_instance_valid(trator) or is_instance_valid(dianteira)


# ------------------------------------------------------------------ conjunto

## Esta carreta e a que ela puxa.
func unidades() -> Array[Carreta]:
	var lista: Array[Carreta] = [self]
	if is_instance_valid(segunda):
		lista.append_array(segunda.unidades())
	return lista


func ultima() -> Carreta:
	return segunda.ultima() if is_instance_valid(segunda) else self


## O cavalo que puxa o conjunto (null = nenhum: as rodas ficam freadas).
func cavalo_do_conjunto() -> Carro:
	if is_instance_valid(trator):
		return trator
	return dianteira.cavalo_do_conjunto() if is_instance_valid(dianteira) else null


func massa_do_conjunto() -> float:
	var total := 0.0
	for u in unidades():
		total += u.mass
	return total


## Massa que esta carreta põe para o lado em quem a puxa: a dela e parte da segunda.
func massa_puxada() -> float:
	return mass + (segunda.massa_puxada() * MASSA_SEGUNDA_NAS_RODAS if is_instance_valid(segunda) else 0.0)


## Peso que a carreta apoia em quem a puxa, parada, em N: o que os eixos dela
## (contados no do meio) não seguram, com a parte que vem da segunda.
func peso_na_quinta_roda() -> float:
	var apoio := modelo.apoio_das_rodas()
	if apoio <= 0.0:
		return 0.0
	var momento := mass * RodaVeiculo.GRAVIDADE * (apoio - center_of_mass.z)
	if is_instance_valid(segunda):
		momento += segunda.peso_na_quinta_roda() * (apoio - modelo.quinta_roda.z)
	return maxf(momento / apoio, 0.0)


## Força de freio com o pedal no fundo, com o peso atual, em N.
func freio_maximo() -> float:
	return minf(modelo.freio, mass * RodaVeiculo.GRAVIDADE * LIMITE_FREIO)


func freio_do_conjunto() -> float:
	var total := 0.0
	for u in unidades():
		total += u.freio_maximo()
	return total


## O menor fator de estabilidade entre as carretas.
func estabilidade_do_conjunto() -> float:
	var menor := INF
	for u in unidades():
		menor = minf(menor, u.estabilidade())
	return menor


## O maior ângulo entre uma unidade e a que a puxa, em graus.
func articulacao_maxima() -> float:
	var maior := 0.0
	for u in unidades():
		maior = maxf(maior, u.angulo_articulacao())
	return maior


## Do pino-rei da primeira à traseira da última, alinhadas, em metros.
func comprimento_do_conjunto() -> float:
	if is_instance_valid(segunda):
		return modelo.quinta_roda.z + segunda.comprimento_do_conjunto()
	return modelo.traseira


func velocidade_kmh() -> float:
	return linear_velocity.length() * 3.6


## Fator de estabilidade da carreta (meia bitola ÷ braço do tombamento, com a
## carga; ver Carro.estabilidade()). Carregada no andar de cima, fica bem menor.
func estabilidade() -> float:
	var h := altura_sobre_chao(self, global_transform * center_of_mass)
	var apoio := modelo.meia_bitola
	if modelo.apoio_lateral > 0.0 and engatada():
		# A parte do peso que vai na quinta roda é segurada pelo prato, mais estreito.
		var total := mass * RodaVeiculo.GRAVIDADE + (segunda.peso_na_quinta_roda() if is_instance_valid(segunda) else 0.0)
		var no_prato := clampf(peso_na_quinta_roda() / total, 0.0, 1.0)
		apoio = lerpf(modelo.meia_bitola, modelo.apoio_lateral, no_prato)
	return apoio / maxf(h - modelo.altura_forca_lateral, 0.1)


## Ângulo (graus, no plano) entre a carreta e quem a puxa (o cavalo ou a
## carreta da frente): 0 = alinhados. Perto de 90 é o "L" (efeito canivete).
func angulo_articulacao() -> float:
	var puxador: Node3D = trator if trator != null else dianteira
	if puxador == null:
		return 0.0
	var a := -global_basis.z
	var b := -puxador.global_basis.z
	a.y = 0.0
	b.y = 0.0
	if a.is_zero_approx() or b.is_zero_approx():
		return 0.0
	return rad_to_deg(a.angle_to(b))


## Altura de um ponto sobre o cenário logo abaixo (sem o próprio corpo nem o
## resto do conjunto).
static func altura_sobre_chao(corpo: RigidBody3D, ponto: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(ponto, ponto + Vector3.DOWN * 8.0, 1)
	var excluir: Array[RID] = [corpo.get_rid()]
	if corpo is Carro and (corpo as Carro).carreta != null:
		for u in (corpo as Carro).carreta.unidades():
			excluir.append(u.get_rid())
	elif corpo is Carreta:
		var c := corpo as Carreta
		if c.trator != null:
			excluir.append(c.trator.get_rid())
		if c.dianteira != null:
			excluir.append(c.dianteira.get_rid())
		for u in c.unidades():
			excluir.append(u.get_rid())
	q.exclude = excluir
	var r := corpo.get_world_3d().direct_space_state.intersect_ray(q)
	return ponto.y - (r["position"] as Vector3).y if not r.is_empty() else 1.0


## Posição do pino-rei no mundo.
func pino_rei() -> Vector3:
	return global_position


## Põe a carreta num lugar, parada (use desengatada). A que ela puxa vai junto.
func teleportar(destino: Transform3D) -> void:
	for u in unidades():
		u._teleporte_pendente = true
	_mover(destino)


## Muda de lugar já, com a que ela puxa na mesma posição em relação a ela.
func _mover(destino: Transform3D) -> void:
	var antes := global_transform
	global_transform = destino
	_teleporte_destino = destino
	if is_instance_valid(segunda):
		segunda._mover(destino * antes.affine_inverse() * segunda.global_transform)


func _integrate_forces(state: PhysicsDirectBodyState3D) -> void:
	if _teleporte_pendente:
		state.transform = _teleporte_destino
		state.linear_velocity = Vector3.ZERO
		state.angular_velocity = Vector3.ZERO
		_teleporte_pendente = false


## Onde está e como estão as rampas, para o save.
func para_dicionario() -> Dictionary:
	var p := global_position
	var frente := -global_basis.z
	return {
		"modelo": modelo.id(),
		"posicao": [p.x, p.y, p.z],
		"angulo": atan2(-frente.x, -frente.z),
		"rampas": int(rampas),
		"peso_carga": peso_carga,
		"material": material_carga,
		"portas": portas_abertas,
		"conteiner": conteiner,
		"conteiner_virado": conteiner_virado,
	}


## Volta ao lugar salvo por para_dicionario() (use depois de pôr na cena).
func restaurar(dados: Dictionary) -> void:
	var p: Array = dados.get("posicao", [0.0, 0.0, 0.0])
	var base := Basis(Vector3.UP, float(dados.get("angulo", 0.0)))
	teleportar(Transform3D(base, Vector3(float(p[0]), float(p[1]), float(p[2]))))
	if modelo.leva_conteiner:
		definir_conteiner(str(dados.get("conteiner", "")), bool(dados.get("conteiner_virado", false)))
	else:
		definir_peso_carga(float(dados.get("peso_carga", 0.0)), str(dados.get("material", "")))
	# Um baú deixado na doca reabre com as portas como estavam: encostado, ele não
	# teria espaço para abri-las.
	portas_abertas = modelo.tem_portas() and bool(dados.get("portas", false))
	definir_rampas(clampi(int(dados.get("rampas", 0)), 0, ModeloCarreta.Rampas.size() - 1) as ModeloCarreta.Rampas, true)


# ------------------------------------------------------------------ engate

## Procura a carreta que o cavalo pode engatar agora. Devolve
## {"carreta": Carreta ou null, "motivo": texto para o jogador (vazio = pode)}.
static func procurar_engate(cavalo: Carro, assistido := engate_assistido) -> Dictionary:
	var resposta := {"carreta": null, "motivo": "Nenhuma carreta atrás do caminhão."}
	if cavalo.modelo == null or not cavalo.modelo.tem_quinta_roda():
		resposta["motivo"] = "Este caminhão não tem quinta roda."
		return resposta
	_procurar(resposta, cavalo, cavalo.modelo.quinta_roda, cavalo.velocidade_kmh(), assistido)
	var achada := resposta["carreta"] as Carreta
	if achada != null and str(resposta["motivo"]) == "" and is_instance_valid(achada.segunda) and not cavalo.modelo.eh_6x4():
		resposta["motivo"] = AVISO_6X4
	return resposta


## Procura a segunda carreta que a da frente pode engatar agora, para formar um
## bitrem. Mesma resposta de procurar_engate(); "carreta" null = nenhuma perto.
static func procurar_segunda(frente: Carreta, assistido := engate_assistido) -> Dictionary:
	var resposta := {"carreta": null, "motivo": "Nenhuma carreta atrás da primeira."}
	if not frente.modelo.tem_quinta_roda() or is_instance_valid(frente.segunda):
		return resposta
	_procurar(resposta, frente, frente.modelo.quinta_roda, frente.velocidade_kmh(), assistido)
	var cavalo := frente.cavalo_do_conjunto()
	if resposta["carreta"] != null and str(resposta["motivo"]) == "" and cavalo != null and not cavalo.modelo.eh_6x4():
		resposta["motivo"] = AVISO_6X4
	return resposta


## A carreta solta mais perto da quinta roda do puxador (o cavalo ou, num
## bitrem, a carreta da frente) e o que falta para engatá-la.
static func _procurar(resposta: Dictionary, puxador: RigidBody3D, quinta_local: Vector3, kmh: float, assistido: bool) -> void:
	var quinta := puxador.global_transform * quinta_local
	var limite := DISTANCIA_ASSISTIDO if assistido else DISTANCIA_ENGATE
	var limite_angulo := ANGULO_ASSISTIDO if assistido else ANGULO_ENGATE
	var melhor := INF
	for no in puxador.get_tree().get_nodes_in_group(GRUPO):
		var c := no as Carreta
		if c == null or c == puxador or c.engatada():
			continue
		if puxador is Carreta and not c.modelo.serve_de_segunda:
			continue
		var d := quinta - c.pino_rei()
		var plano := Vector2(d.x, d.z).length()
		if plano > RAIO_PROCURA or plano >= melhor:
			continue
		melhor = plano
		resposta["carreta"] = c
		var angulo := rad_to_deg(_yaw(puxador.global_basis).angle_to(_yaw(c.global_basis)))
		if plano > limite:
			resposta["motivo"] = "Dê ré até o pino-rei da carreta ficar sobre a quinta roda (falta %.1f m)." % plano
		elif absf(angulo) > limite_angulo:
			resposta["motivo"] = "Alinhe o caminhão com a carreta para engatar."
		elif absf(d.y) > ALTURA_ENGATE:
			resposta["motivo"] = "A quinta roda não está na altura do pino-rei."
		elif absf(kmh) > VELOCIDADE_MANOBRA:
			resposta["motivo"] = "Pare para engatar a carreta."
		else:
			resposta["motivo"] = ""


## A carreta mais perto da posição (pelo pino-rei), até o raio; null se não há.
## Com `so_com_comando`, só conta a que tem o que o K mexe, e uma parada num
## ponto de carga ou de descarga vem antes das outras.
static func mais_proxima(posicao: Vector3, raio: float, so_com_comando := false) -> Carreta:
	var arvore := Engine.get_main_loop() as SceneTree
	var melhor: Carreta = null
	var menor := raio
	var achou_no_ponto := false
	for no in arvore.get_nodes_in_group(GRUPO):
		var c := no as Carreta
		if c == null or (so_com_comando and not c.modelo.tem_comando()):
			continue
		var no_ponto := so_com_comando and (c.no_portico or c.no_descarregador or c.na_doca)
		if achou_no_ponto and not no_ponto:
			continue
		var d := c.pino_rei().distance_to(posicao)
		# Mede também até a traseira, onde ficam as rampas.
		d = minf(d, (c.global_transform * Vector3(0, 0, c.modelo.traseira)).distance_to(posicao))
		if d < (raio if no_ponto and not achou_no_ponto else menor):
			menor = d
			melhor = c
			achou_no_ponto = no_ponto
	return melhor


## A carreta que leva caminhões com a traseira (ou ela embaixo) a até RAIO_DICA
## deste veículo, solta dele; null se não há.
static func prancha_perto(carro: Carro) -> Carreta:
	for no in carro.get_tree().get_nodes_in_group(GRUPO):
		var c := no as Carreta
		if c == null or not c.modelo.leva_caminhoes or c.trator == carro:
			continue
		var p := c.global_transform.affine_inverse() * carro.global_position
		var falta := Vector3(maxf(absf(p.x) - 1.5, 0.0), 0.0, maxf(p.z - c.modelo.traseira, 0.0) + maxf(-p.z, 0.0))
		if falta.length() < RAIO_DICA and absf(p.y) < 4.0:
			return c
	return null


static func _yaw(base: Basis) -> Vector2:
	var frente := -base.z
	return Vector2(frente.x, frente.z).normalized()


## Engata no cavalo: o pino-rei vai para a quinta roda e a articulação fecha.
## No assistido, a carreta também se alinha com o cavalo.
func engatar(cavalo: Carro, assistido := engate_assistido) -> void:
	if engatada():
		return
	_prender(cavalo, cavalo.modelo.quinta_roda, assistido)
	trator = cavalo
	cavalo.carreta = self
	_atualizar_massa()
	estado_mudou.emit()


## Engata atrás de outra carreta, na quinta roda dela: forma um bitrem.
func engatar_na_carreta(frente: Carreta, assistido := engate_assistido) -> void:
	if engatada() or not frente.modelo.tem_quinta_roda() or is_instance_valid(frente.segunda) or frente in unidades():
		return
	_prender(frente, frente.modelo.quinta_roda, assistido)
	dianteira = frente
	frente.segunda = self
	_de_re = false
	_atualizar_massa()
	estado_mudou.emit()


## Leva o pino-rei (e o que a carreta puxa) à quinta roda e fecha a articulação.
func _prender(puxador: RigidBody3D, quinta_local: Vector3, assistido: bool) -> void:
	var quinta := puxador.global_transform * quinta_local
	var base := global_basis
	if assistido:
		var frente := -puxador.global_basis.z
		frente.y = 0.0
		base = Basis.looking_at(frente.normalized(), Vector3.UP)
	_mover(Transform3D(base.orthonormalized(), quinta))
	for u in unidades():
		u.linear_velocity = puxador.linear_velocity
		u.angular_velocity = Vector3.ZERO
	_junta = Generic6DOFJoint3D.new()
	_junta.name = "Engate"
	get_parent().add_child(_junta)
	_junta.global_transform = Transform3D(puxador.global_basis.orthonormalized(), quinta)
	for eixo in ["x", "y", "z"]:
		_junta.set("linear_limit_%s/enabled" % eixo, true)
		_junta.set("linear_limit_%s/upper_distance" % eixo, 0.0)
		_junta.set("linear_limit_%s/lower_distance" % eixo, 0.0)
	_junta.set("angular_limit_x/enabled", true)
	_junta.set("angular_limit_x/upper_angle", deg_to_rad(FOLGA_ARFAGEM))
	_junta.set("angular_limit_x/lower_angle", -deg_to_rad(FOLGA_ARFAGEM))
	_junta.set("angular_limit_y/enabled", false)
	_junta.set("angular_limit_z/enabled", true)
	_junta.set("angular_limit_z/upper_angle", deg_to_rad(FOLGA_ROLAGEM))
	_junta.set("angular_limit_z/lower_angle", -deg_to_rad(FOLGA_ROLAGEM))
	_junta.node_a = _junta.get_path_to(puxador)
	_junta.node_b = _junta.get_path_to(self)


## Solta de quem a puxa: os pés de apoio descem e as rodas ficam freadas. A que
## ela puxa continua engatada nela.
func desengatar() -> void:
	if _junta != null:
		# Já, não no fim do quadro: quem troca de veículo engata de novo no
		# mesmo quadro, e a articulação velha puxaria a carreta.
		_junta.free()
		_junta = null
	if trator != null and is_instance_valid(trator) and trator.carreta == self:
		trator.carreta = null
	trator = null
	if dianteira != null and is_instance_valid(dianteira) and dianteira.segunda == self:
		dianteira.segunda = null
	dianteira = null
	_atualizar_massa()
	estado_mudou.emit()


# ------------------------------------------------------------------ rampas

## Passa para a próxima posição das rampas (recolhidas → andar de cima →
## andar de baixo → recolhidas; sem andar de cima, só abre e fecha). Só parada, e a seção do andar de cima só
## desce se não houver carro travado embaixo dela. Devolve o motivo de não
## poder (vazio = mudou).
func proximas_rampas() -> String:
	if velocidade_kmh() > VELOCIDADE_MANOBRA:
		return "Pare para mexer nas rampas da carreta."
	var proxima := ((rampas + 1) % ModeloCarreta.Rampas.size()) as ModeloCarreta.Rampas
	if not modelo.tem_andar_de_cima:
		proxima = ModeloCarreta.Rampas.BAIXO if rampas == ModeloCarreta.Rampas.RECOLHIDAS else ModeloCarreta.Rampas.RECOLHIDAS
	if proxima == ModeloCarreta.Rampas.CIMA and _carga_sob_a_secao():
		return "Há um carro no andar de baixo, sob a seção: tire-o antes de abrir o andar de cima."
	definir_rampas(proxima)
	return ""


func _carga_sob_a_secao() -> bool:
	for item in carga:
		if _andar_da_carga(item) == ModeloCarreta.Andar.BAIXO and _trecho_da_carga(item).y > modelo.inicio_secao + FOLGA_CARGA:
			return true
	return false


func definir_rampas(estado: ModeloCarreta.Rampas, imediato := false) -> void:
	rampas = estado
	if imediato:
		for nome: String in PIVOS:
			angulos[nome] = _angulo_alvo(nome)
		_aplicar_pivos()
	estado_mudou.emit()


func _angulo_alvo(nome: String) -> float:
	var lista := modelo.angulos_rampa_traseira if nome == "rampa_traseira" else modelo.angulos_secao_superior
	return lista[rampas] if rampas < lista.size() else 0.0


func _aplicar_pivos() -> void:
	for nome: String in _pivos_colisao:
		var info: Dictionary = _pivos_colisao[nome]
		var giro := Transform3D(Basis(Vector3.RIGHT, deg_to_rad(float(angulos.get(nome, 0.0)))), Vector3.ZERO)
		var pivo: Transform3D = (info["base"] as Transform3D) * giro
		var formas: Array = info["formas"]
		var locais: Array = info["locais"]
		for i in formas.size():
			(formas[i] as CollisionShape3D).transform = pivo * (locais[i] as Transform3D)
	for nome: String in _pivos_visuais:
		var par: Array = _pivos_visuais[nome]
		var no := par[0] as Node3D
		var repouso := par[1] as Transform3D
		no.transform = repouso * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(float(angulos.get(nome, 0.0)))), Vector3.ZERO)


# ------------------------------------------------------------------ física

func _physics_process(delta: float) -> void:
	if modelo == null:
		return
	var preso := engatada()
	if (trator != null or dianteira != null) and not preso:
		desengatar()
	var q := _quadro
	q.corpo = self
	q.espaco = get_world_3d().direct_space_state
	q.delta = delta
	q.up = global_basis.y
	q.frente = -global_basis.z
	q.preparacao = _prep_rodas
	q.massa = mass
	q.massa_roda = massa_puxada() / rodas.size()
	# Engatada, as rodas também se agarram ao chão enquanto o cavalo está parado:
	# um bitrem cheio esperando num ponto de carga ia dobrando sozinho.
	var cavalo := cavalo_do_conjunto()
	var intensidade := cavalo.freio_pedido if cavalo != null else 1.0
	q.parado = cavalo.segurando if cavalo != null else velocidade_kmh() < VELOCIDADE_MANOBRA
	q.mola_pelo_chao = q.parado and preso
	if not preso:
		# Os pés também seguram, e cada apoio responde por menos: com a conta das
		# rodas sozinhas, a soma corrigia demais a cada quadro, e a carreta parada
		# balançava de um lado para o outro e andava.
		q.massa_roda = massa_puxada() / (rodas.size() + pes.size()) * CORRECAO_PARADA
	elif q.parado:
		q.massa_roda *= CORRECAO_PARADA
	q.angulo_direcao = 0.0
	q.altura_forca_lateral = modelo.altura_forca_lateral
	q.freio_de_mao = false
	q.largando = false
	q.freio_motor = 0.0
	# Com um cavalo na frente, freia junto com ele; sem, fica freada
	# (estacionamento).
	var freio_roda := freio_maximo() * intensidade / rodas.size()
	rodas_no_chao = 0
	for roda in rodas:
		roda.simular(q, 0.0, freio_roda, 0.0)
		rodas_no_chao += 1 if roda.no_chao else 0
	if not preso:
		q.preparacao = _prep_pes
		for pe in pes:
			pe.simular(q, 0.0, mass * RodaVeiculo.GRAVIDADE, 0.0)
	elif modelo.apoio_lateral > 0.0:
		_apoiar_no_prato()
	if preso and dianteira != null:
		_firmar_de_re(delta)
	passagem_aberta = na_doca and portas_livres() and velocidade_kmh() <= VELOCIDADE_MANOBRA and divide_passagem() and reta_com_a_frente()
	var v := linear_velocity
	var arrasto := modelo.arrasto + (modelo.arrasto_conteiner if conteiner != "" else 0.0)
	apply_central_force(-v * v.length() * arrasto)

	# Andando, as rampas recolhem; e cada pivô anda até a posição pedida.
	if rampas != ModeloCarreta.Rampas.RECOLHIDAS and velocidade_kmh() > VELOCIDADE_RECOLHE:
		definir_rampas(ModeloCarreta.Rampas.RECOLHIDAS)
		Eventos.aviso.emit("As rampas da carreta recolheram.")
	if _lona_aberta and velocidade_kmh() > VELOCIDADE_RECOLHE:
		# Saiu do ponto de carga, talvez sem encher: o save guarda o que entrou.
		_lona_aberta = false
		estado_mudou.emit()
	_escoar(delta)
	if portas_abertas and linear_velocity.dot(-global_basis.z) * 3.6 > VELOCIDADE_FECHA_PORTAS and _espaco_atras():
		portas_abertas = false
		estado_mudou.emit()
		Eventos.aviso.emit("As portas do baú fecharam.")
	var mudou := false
	_atualizar_carga(delta)
	for nome: String in PIVOS:
		var alvo := _angulo_alvo(nome)
		var atual := float(angulos.get(nome, alvo))
		if not is_equal_approx(atual, alvo):
			var passo := absf(_angulo_extremo(nome)) / DURACAO_RAMPA * delta
			angulos[nome] = move_toward(atual, alvo, maxf(passo, 1.0 * delta))
			mudou = true
	if mudou:
		_aplicar_pivos()


## O prato da quinta roda segura a carreta de lado: cede INCLINA_NO_PRATO até o
## peso passar todo para uma borda; dali em diante, ela levanta da outra.
func _apoiar_no_prato() -> void:
	var puxador: RigidBody3D = trator if trator != null else dianteira
	if puxador == null or not is_instance_valid(puxador):
		return
	var eixo := puxador.global_basis.z.normalized()
	var inclina := -asin(clampf(global_basis.y.dot(puxador.global_basis.x.normalized()), -1.0, 1.0))
	var limite := peso_na_quinta_roda() * modelo.apoio_lateral
	var rigidez := limite / deg_to_rad(INCLINA_NO_PRATO)
	var giro := (angular_velocity - puxador.angular_velocity).dot(eixo)
	var torque := clampf(-inclina * rigidez - giro * rigidez * 0.15, -limite, limite)
	apply_torque(eixo * torque)
	puxador.apply_torque(-eixo * torque)


## De ré, um bitrem dobra nas duas articulações, e ninguém o segura numa linha
## (nem um piloto automático). Aqui a de trás fecha a dobra aos poucos e fica
## firme, para o conjunto poder encostar numa doca.
func _firmar_de_re(delta: float) -> void:
	var puxador := dianteira.global_basis
	var v := linear_velocity.dot(-global_basis.z)
	if v > 0.3:
		_de_re = false
		return
	var dobra := (-puxador.z).signed_angle_to(-global_basis.z, Vector3.UP)
	if not _de_re:
		if v > -0.1:
			return
		_de_re = true
		_dobra_de_re = dobra
	_dobra_de_re = move_toward(_dobra_de_re, 0.0, deg_to_rad(FECHA_DE_RE) * maxf(-v, 0.0) * delta)
	var giro := angular_velocity.y - dianteira.angular_velocity.y
	var torque := clampf((_dobra_de_re - dobra) * FIRMEZA_DE_RE - giro * FIRMEZA_DE_RE * 0.35, -TORQUE_DE_RE, TORQUE_DE_RE) * mass
	apply_torque(Vector3.UP * torque)
	dianteira.apply_torque(Vector3.DOWN * torque)


func _angulo_extremo(nome: String) -> float:
	var lista := modelo.angulos_rampa_traseira if nome == "rampa_traseira" else modelo.angulos_secao_superior
	var maior := 0.0
	for a in lista:
		maior = maxf(maior, absf(a))
	return maior


func _process(delta: float) -> void:
	for i in mini(_rodas_visuais.size(), rodas.size()):
		var roda := rodas[i]
		var no := _rodas_visuais[i]
		var base := _bases_rodas[i]
		no.position = Vector3(base.x, roda.posicao.y - (roda.distancia - roda.raio), base.z)
		no.rotation.x = -roda.giro
	if _no_pes != null:
		_no_pes.visible = not engatada()
	_mover_granel(delta)
	if _paletes != null:
		var cheias := ceili(peso_carga / modelo.carga_maxima * modelo.fileiras - 0.001)
		var com_a_de_tras := is_instance_valid(segunda) and segunda.divide_passagem()
		if com_a_de_tras:
			_paletes.definir_fim(modelo.quinta_roda.z + segunda.modelo.traseira)
		var passagem := passagem_aberta or (com_a_de_tras and segunda.passagem_aberta)
		_paletes.atualizar(delta, portas_abertas, passagem, cheias, na_doca and portas_abertas or (com_a_de_tras and passagem))
	if _feixes != null:
		_lona = move_toward(_lona, 1.0 if _lona_aberta else 0.0, delta / DURACAO_LONA)
		_feixes.atualizar(feixes_postos(), _lona > 0.5)


# ------------------------------------------------------------------ carga

## Põe este peso de carga a granel (kg, até o máximo do modelo), do material
## (vazio = o que já está nela ou o primeiro que ela aceita).
func definir_peso_carga(kg: float, material := "") -> void:
	if _por_peso(kg, material):
		estado_mudou.emit()


func aceita(material: String) -> bool:
	return material in modelo.materiais and (material_carga == "" or material_carga == material)


## Enche mais `kg` (o ponto de carga, a cada quadro). Devolve se ainda cabe.
func encher(kg: float, material: String) -> bool:
	var vazia := peso_carga <= 0.0
	_por_peso(peso_carga + kg, material)
	var cheia := peso_carga >= modelo.carga_maxima
	if vazia or cheia:
		estado_mudou.emit()
	return not cheia


## "26,0 t de soja", "contêiner da Portomar, 24,0 t", ou "" vazia.
func descrever_carga() -> String:
	if conteiner != "":
		return ModeloConteiner.buscar(conteiner).descrever()
	return MaterialCarga.descrever(peso_carga, material_carga) if peso_carga > 0.0 and material_carga != "" else ""


## O que o conjunto leva: somado, se for tudo do mesmo material.
func descrever_carga_do_conjunto() -> String:
	var total := 0.0
	var materiais: Array[String] = []
	var textos: Array[String] = []
	for c in unidades():
		var texto := c.descrever_carga()
		if texto == "":
			continue
		textos.append(texto)
		total += c.peso_carga
		var id := c.material_carga if c.conteiner == "" else c.conteiner
		if not id in materiais:
			materiais.append(id)
	if textos.size() > 1 and materiais.size() == 1 and MaterialCarga.buscar(materiais[0]) != null:
		return MaterialCarga.descrever(total, materiais[0])
	return " e ".join(textos)


func _por_peso(kg: float, material := "") -> bool:
	var novo := clampf(kg, 0.0, modelo.carga_maxima)
	if novo == peso_carga:
		return false
	peso_carga = novo
	if novo <= 0.0:
		material_carga = ""
	elif material in modelo.materiais:
		material_carga = material
	elif material_carga == "" and not modelo.materiais.is_empty():
		material_carga = modelo.materiais[0]
	_atualizar_massa()
	return true


## Quantos feixes de toras a florestal leva.
func feixes_postos() -> int:
	return roundi(peso_carga / modelo.peso_do_feixe()) if modelo.feixes > 0 else 0


## Põe este contêiner (o id; "" = tira), com as portas para trás ou, virado,
## para a frente. Ele soma o peso, o arrasto e a caixa de colisão.
func definir_conteiner(id_conteiner: String, virado := false) -> void:
	if not modelo.leva_conteiner:
		return
	var novo := ModeloConteiner.buscar(id_conteiner)
	conteiner = id_conteiner if novo != null else ""
	conteiner_virado = virado and novo != null
	if _no_conteiner != null:
		_no_conteiner.queue_free()
		_no_conteiner = null
		_forma_conteiner.queue_free()
		_forma_conteiner = null
	if novo != null:
		_no_conteiner = novo.visual()
		_no_conteiner.transform = lugar_do_conteiner(virado)
		add_child(_no_conteiner)
		_forma_conteiner = CollisionShape3D.new()
		_forma_conteiner.shape = ModeloConteiner.colisao()
		_forma_conteiner.position = modelo.carga_base + Vector3.UP * ModeloConteiner.TAMANHO.y * 0.5
		add_child(_forma_conteiner)
	peso_carga = novo.peso if novo != null else 0.0
	_atualizar_massa()
	estado_mudou.emit()


## Onde o contêiner assenta, no corpo: o centro do fundo dele.
func lugar_do_conteiner(virado := conteiner_virado) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, PI if virado else 0.0), modelo.carga_base)


## Chama o pórtico para pôr ou tirar o contêiner. Devolve o texto para o jogador.
func usar_portico() -> String:
	if velocidade_kmh() > VELOCIDADE_MANOBRA:
		return "Pare para usar o pórtico."
	if pediu_portico:
		return "O pórtico já está trabalhando. Espere parado."
	if not no_portico:
		return "Pare com a carreta embaixo do pórtico, no terminal de contêineres do pátio de cargas."
	pediu_portico = true
	if conteiner == "":
		return "O pórtico vai pôr um contêiner. Espere parado."
	return "O pórtico vai tirar o contêiner da %s. Espere parado." % ModeloConteiner.buscar(conteiner).armador


## Enrola a lona, abre as tampas, solta as cintas ou abre as travas, para
## carregar; andando, fecha sozinha.
func abrir_lona() -> void:
	_lona_aberta = true


func fechar_lona() -> void:
	_lona_aberta = false


## A lona acabou de enrolar (ou as tampas ou as travas, de abrir): pode vir carga.
func lona_livre() -> bool:
	return (_no_lona == null and _nos_tampas.is_empty() and _feixes == null and _nos_travas.is_empty()) or _lona >= 1.0


## Quanto da mangueira do tanque já está esticado, de 0 a 1.
func mangueira_ligada() -> float:
	return _bocas if modelo.tem_mangueira() else 0.0


## Abre ou fecha as bocas do fundo, ou liga e recolhe a mangueira do tanque.
## Devolve o texto para o jogador.
func usar_bocas() -> String:
	if modelo.tem_mangueira():
		return _usar_mangueira()
	if bocas_abertas:
		bocas_abertas = false
		estado_mudou.emit()
		return "Bocas fechadas."
	if velocidade_kmh() > VELOCIDADE_MANOBRA:
		return "Pare para abrir as bocas da carreta."
	if peso_carga <= 0.0:
		return "A carreta está vazia."
	if not no_descarregador:
		return "Pare com as bocas do fundo em cima da moega para descarregar."
	bocas_abertas = true
	return "Descarregando %s." % descrever_carga()


## O K de um bitrem: abre as bocas (ou liga as mangueiras) de todas as carretas
## que estão no ponto de descarga com carga, ou fecha as abertas. Devolve o texto
## para o jogador.
func usar_bocas_do_conjunto() -> String:
	var lista := unidades()
	if lista.size() == 1:
		return usar_bocas()
	var abertas := lista.filter(func(c: Carreta) -> bool: return c.bocas_abertas)
	if not abertas.is_empty():
		for c: Carreta in abertas:
			c.usar_bocas()
		return "Recolhendo as mangueiras." if modelo.tem_mangueira() else "Bocas fechadas."
	if velocidade_kmh() > VELOCIDADE_MANOBRA:
		return "Pare para ligar as mangueiras do bitrem." if modelo.tem_mangueira() else "Pare para abrir as bocas do bitrem."
	var cheias := lista.filter(func(c: Carreta) -> bool: return c.peso_carga > 0.0)
	if cheias.is_empty():
		return "O bitrem está vazio."
	var prontas := cheias.filter(func(c: Carreta) -> bool: return c.no_descarregador)
	if prontas.is_empty():
		return "Pare com os engates da carreta da frente, do lado direito, na linha azul da descarga de um posto." if modelo.tem_mangueira() else "Pare com as bocas do fundo em cima da moega para descarregar."
	for c: Carreta in prontas:
		c.usar_bocas()
	var qual := "da frente" if prontas[0] == self else "de trás"
	if modelo.tem_mangueira():
		if prontas.size() == cheias.size():
			return "Ligando %s para descarregar %s." % ["as duas mangueiras" if prontas.size() > 1 else "a mangueira", descrever_carga_do_conjunto()]
		return "Ligando só a mangueira do tanque %s: a outra não alcança." % qual
	if prontas.size() == cheias.size():
		return "Descarregando %s." % descrever_carga_do_conjunto()
	return "Descarregando só a carreta %s: a boca da outra está fora da moega." % qual


func _usar_mangueira() -> String:
	if bocas_abertas:
		bocas_abertas = false
		estado_mudou.emit()
		return "Recolhendo a mangueira."
	if velocidade_kmh() > VELOCIDADE_MANOBRA:
		return "Pare para ligar a mangueira do tanque."
	if peso_carga <= 0.0:
		return "O tanque está vazio."
	if not no_descarregador:
		return "Pare com os engates do tanque, do lado direito, junto da descarga de um posto."
	bocas_abertas = true
	return "Ligando a mangueira para descarregar %s." % descrever_carga()


## Abre ou fecha as portas do baú. Devolve o texto para o jogador.
func usar_portas() -> String:
	if velocidade_kmh() > VELOCIDADE_MANOBRA:
		return "Pare para mexer nas portas do baú."
	if not _espaco_atras():
		return "Avance uns 2 m: as portas do baú precisam de espaço para girar."
	portas_abertas = not portas_abertas
	estado_mudou.emit()
	return "Portas do baú abertas." if portas_abertas else "Portas do baú fechadas."


## As portas acabaram de abrir: a carga passa.
func portas_livres() -> bool:
	return portas_abertas and (_paletes == null or _paletes.abertura >= 1.0)


## Esta é a de trás de um bitrem baú.
func divide_passagem() -> bool:
	return modelo.tem_passagem and is_instance_valid(dianteira) and dianteira.modelo.tem_passagem


## Reta com a da frente o bastante para a chapa descer entre as duas.
func reta_com_a_frente() -> bool:
	return angulo_articulacao() < ANGULOS_PASSAGEM[1 if engate_assistido else 0]


## A chapa desceu e as portas de enrolar subiram: a carga da da frente passa.
func passagem_livre() -> bool:
	return passagem_aberta and (_paletes == null or _paletes.passagem >= 1.0)


## Nenhum palete está entrando ou saindo.
func paletes_parados() -> bool:
	return _paletes == null or _paletes.parada()


## Nada logo atrás do baú, na altura do assoalho da doca e acima dele.
func _espaco_atras() -> bool:
	var excluir: Array[RID] = [get_rid()]
	var espaco := get_world_3d().direct_space_state
	for x: float in [-1.15, 0.0, 1.15]:
		for y: float in [-0.1, 1.2]:
			var de := global_transform * Vector3(x, y, modelo.traseira - 0.2)
			var q := PhysicsRayQueryParameters3D.create(de, de + global_basis.z * (ESPACO_PORTAS + 0.2), MASCARA_CARRO, excluir)
			if not espaco.intersect_ray(q).is_empty():
				return false
	return true


## Com as bocas abertas, a carga desce para a moega; com a mangueira ligada, para
## o posto.
func _escoar(delta: float) -> void:
	if not bocas_abertas:
		return
	if not no_descarregador or velocidade_kmh() > VELOCIDADE_MANOBRA:
		bocas_abertas = false
		estado_mudou.emit()
		Eventos.aviso.emit("A mangueira foi recolhida: o tanque saiu do lugar." if modelo.tem_mangueira() else "As bocas da carreta fecharam: ela saiu da moega.")
		return
	if modelo.tem_mangueira() and _bocas < 1.0:
		return
	_por_peso(peso_carga - modelo.vazao * delta)
	if peso_carga <= 0.0:
		bocas_abertas = false
		estado_mudou.emit()
		var todas := (dianteira if is_instance_valid(dianteira) else self).unidades()
		if todas.size() == 1 or todas.any(func(c: Carreta) -> bool: return c.peso_carga > 0.0 and not c.bocas_abertas):
			Eventos.aviso.emit("Tanque vazio. Pode sair." if modelo.tem_mangueira() else "Carreta vazia.")
		elif todas.all(func(c: Carreta) -> bool: return c.peso_carga <= 0.0):
			Eventos.aviso.emit("Bitrem vazio. Pode sair.")


## A superfície da carga, a lona, as tampas e as gavetas seguem o estado.
func _mover_granel(delta: float) -> void:
	if _no_carga != null:
		_no_carga.visible = peso_carga > 0.0
		var cheia := peso_carga / modelo.carga_maxima if modelo.carga_maxima > 0.0 else 0.0
		_no_carga.position = (_repouso[_no_carga] as Transform3D).origin + Vector3.UP * modelo.carga_altura * cheia
	var alvo := 1.0 if _lona_aberta else 0.0
	if _no_lona != null and (_lona != alvo or _no_lona_enrolada.visible != (_lona > 0.6)):
		_lona = move_toward(_lona, alvo, delta / DURACAO_LONA)
		# O pano encolhe para o lado em que enrola.
		var s := maxf(1.0 - _lona, 0.04)
		_no_lona.transform = Transform3D(Basis.from_scale(Vector3(s, 1.0, 1.0)), Vector3(X_LONA * (1.0 - s), 0.0, 0.0)) * (_repouso[_no_lona] as Transform3D)
		_no_lona.visible = _lona < 1.0
		_no_lona_enrolada.visible = _lona > 0.6
	if not _nos_tampas.is_empty():
		_lona = move_toward(_lona, alvo, delta / DURACAO_LONA)
		for no in _nos_tampas:
			no.rotation.z = -deg_to_rad(modelo.abertura_tampas) * smoothstep(0.0, 1.0, _lona)
	if not _nos_travas.is_empty():
		_lona = move_toward(_lona, alvo, delta / DURACAO_LONA)
		for no in _nos_travas:
			no.rotation.y = PI * 0.5 * smoothstep(0.0, 1.0, _lona)
	if modelo.tem_mangueira():
		_bocas = move_toward(_bocas, 1.0 if bocas_abertas else 0.0, delta / DURACAO_MANGUEIRA)
	if _nos_bocas.is_empty():
		return
	_bocas = move_toward(_bocas, 1.0 if bocas_abertas else 0.0, delta / DURACAO_BOCAS)
	for no in _nos_bocas:
		no.position = (_repouso[no] as Transform3D).origin + Vector3(0.0, 0.0, modelo.curso_bocas * _bocas)
	for p in _caindo:
		p.emitting = bocas_abertas and peso_carga > 0.0


## Carreta sob o carro (o carro em cima de um dos andares ou das rampas), ou null.
static func embaixo_de(carro: Carro) -> Carreta:
	var q := PhysicsRayQueryParameters3D.create(carro.global_position, carro.global_position + Vector3.DOWN * 3.0)
	q.exclude = [carro.get_rid()]
	var r := carro.get_world_3d().direct_space_state.intersect_ray(q)
	return r.get("collider") as Carreta


## Trava o carro na carreta, na posição local (no corpo da carreta): ele vira
## carga, congelado e preso a ela, e a massa dele passa a contar na carreta.
func carregar(carro: Carro, local: Transform3D) -> void:
	descarregar(carro)
	var item := {"carro": carro, "pivo": "", "local": local}
	if _pivos_colisao.has(PIVO_SECAO):
		# Em cima da seção basculante: anda com ela.
		var quadro := _quadro_pivo(PIVO_SECAO)
		var p := quadro.affine_inverse() * local.origin
		if p.z > -FOLGA_CARGA and p.z < modelo.andar_cima.z - modelo.inicio_secao and p.y > -0.3 and p.y < 1.5:
			item["pivo"] = PIVO_SECAO
			item["local"] = quadro.affine_inverse() * local
	# Travado, o carro não esbarra em nada (nem na carreta); os outros carros
	# ainda batem nele. Ele vai para o lugar agora e congela no próximo quadro
	# de física: congelado, cada mudança de lugar vira um movimento, e um
	# salto daqui até lá empurraria quem estivesse no caminho.
	carro.collision_mask = 0
	carro.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	item["congelar"] = true
	carga.append(item)
	carro.global_transform = global_transform * _local_da_carga(item)
	# O lugar novo chega à física já: se esperasse, o carro podia congelar antes
	# e o salto viraria o movimento que se quer evitar.
	carro.force_update_transform()
	carro.teleportar(carro.global_transform)
	_atualizar_massa()
	estado_mudou.emit()


## Solta o carro: volta a ser um carro normal, onde está.
func descarregar(carro: Carro) -> void:
	for i in carga.size():
		if carga[i]["carro"] == carro:
			carga.remove_at(i)
			if is_instance_valid(carro):
				carro.freeze = false
				carro.collision_mask = MASCARA_CARRO
				carro.linear_velocity = linear_velocity
			_atualizar_massa()
			estado_mudou.emit()
			return


## Posição de cada carro travado no corpo da carreta.
func local_da_carga(carro: Carro) -> Transform3D:
	for item in carga:
		if item["carro"] == carro:
			return _local_da_carga(item)
	return Transform3D()


## Andar que as rampas abrem agora (-1 = recolhidas).
func andar_aberto() -> int:
	match rampas:
		ModeloCarreta.Rampas.CIMA:
			return ModeloCarreta.Andar.CIMA
		ModeloCarreta.Rampas.BAIXO:
			return ModeloCarreta.Andar.BAIXO
	return -1


## O carro travado mais para trás no andar (o primeiro a descer), ou null.
func carro_mais_atras(andar: int) -> Carro:
	var melhor: Carro = null
	var maior := -INF
	for item in carga:
		if _andar_da_carga(item) != andar:
			continue
		var z := _local_da_carga(item).origin.z
		if z > maior:
			maior = z
			melhor = item["carro"]
	return melhor


## Onde (no corpo) um carro do modelo cabe no andar, o mais à frente
## possível, com o carro a `altura` m do piso; null se não cabe. No andar de
## cima com a seção abaixada, um carro não fica com metade na parte fixa e
## metade na seção: vai para a seção, inclinado com ela.
func vaga_livre(modelo_carro: ModeloCarro, andar: int, altura: float) -> Variant:
	var piso := modelo.piso_do_andar(andar as ModeloCarreta.Andar)
	var fim := piso.z
	var inclinada := andar == ModeloCarreta.Andar.CIMA and _pivos_colisao.has(PIVO_SECAO) \
		and not is_zero_approx(float(angulos.get(PIVO_SECAO, 0.0)))
	var ocupados: Array[Vector2] = []
	for item in carga:
		if _andar_da_carga(item) == andar:
			ocupados.append(_trecho_da_carga(item))
	ocupados.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.x < b.x)
	var corpo := corpo_do_modelo(modelo_carro)
	var comprimento := corpo.y - corpo.x
	var z := piso.y + FOLGA_CARGA
	var i := 0
	while true:
		if inclinada and z < modelo.inicio_secao and z + comprimento > modelo.inicio_secao:
			z = modelo.inicio_secao + FOLGA_CARGA
		if i >= ocupados.size() or z + comprimento + FOLGA_CARGA <= ocupados[i].x:
			break
		z = maxf(z, ocupados[i].y + FOLGA_CARGA)
		i += 1
	if z + comprimento > fim:
		return null
	if inclinada and z >= modelo.inicio_secao:
		# Na seção: a posição vale ao longo dela, a partir da dobradiça.
		return _quadro_pivo(PIVO_SECAO) * Transform3D(Basis.IDENTITY, Vector3(0, altura, z - corpo.x - modelo.inicio_secao))
	# Com as rodas no piso: numa ladeira, o veículo inclina com ela.
	var meio := z - corpo.x
	var atras := meio + modelo_carro.eixo_traseiro
	var y_frente := modelo.altura_do_piso(andar as ModeloCarreta.Andar, meio - modelo_carro.eixo_dianteiro)
	var y_atras := modelo.altura_do_piso(andar as ModeloCarreta.Andar, atras)
	var sobe := (y_frente - y_atras) / modelo_carro.entre_eixos()
	var base := Basis(Vector3.RIGHT, atan(sobe))
	return Transform3D(base, Vector3(0, y_atras + sobe * modelo_carro.eixo_traseiro, meio) + base.y * altura)


## Frente e traseira da carroceria (com a cabine) no corpo do carro, em Z. Num
## cavalo mecânico, a traseira é a do chassi, atrás da quinta roda.
static func corpo_do_modelo(m: ModeloCarro) -> Vector2:
	var tras := maxf(m.posicao_carroceria.z + m.tamanho_carroceria.z * 0.5, m.posicao_cabine.z + m.tamanho_cabine.z * 0.5)
	if m.tem_quinta_roda():
		tras = maxf(tras, m.quinta_roda.z + CHASSI_ATRAS_DA_QUINTA)
	return Vector2(minf(m.posicao_carroceria.z - m.tamanho_carroceria.z * 0.5, m.posicao_cabine.z - m.tamanho_cabine.z * 0.5), tras)


func _local_da_carga(item: Dictionary) -> Transform3D:
	var local := item["local"] as Transform3D
	var pivo := str(item["pivo"])
	return local if pivo == "" else _quadro_pivo(pivo) * local


func _andar_da_carga(item: Dictionary) -> int:
	if not modelo.tem_andar_de_cima:
		return ModeloCarreta.Andar.BAIXO
	if str(item["pivo"]) == PIVO_SECAO:
		return ModeloCarreta.Andar.CIMA
	var meio := (modelo.andar_baixo.x + modelo.andar_cima.x) * 0.5
	return ModeloCarreta.Andar.CIMA if _local_da_carga(item).origin.y > meio else ModeloCarreta.Andar.BAIXO


## Trecho em Z (frente, traseira) que o carro ocupa no andar; na seção, ao
## longo dela (a partir da dobradiça), como se estivesse no lugar.
func _trecho_da_carga(item: Dictionary) -> Vector2:
	var carro := item["carro"] as Carro
	var z := _local_da_carga(item).origin.z
	if str(item["pivo"]) == PIVO_SECAO:
		z = (item["local"] as Transform3D).origin.z + modelo.inicio_secao
	var corpo := corpo_do_modelo(carro.modelo)
	return Vector2(z + corpo.x, z + corpo.y)


func _quadro_pivo(nome: String) -> Transform3D:
	var info: Dictionary = _pivos_colisao[nome]
	return (info["base"] as Transform3D) * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(float(angulos.get(nome, 0.0)))), Vector3.ZERO)


## A massa e o centro de massa somam a carga a granel e os carros travados.
func _atualizar_massa() -> void:
	var total := modelo.massa + peso_carga
	var momento := modelo.centro_massa * modelo.massa + modelo.centro_da_carga(peso_carga) * peso_carga
	for item in carga:
		var carro := item["carro"] as Carro
		if not is_instance_valid(carro):
			continue
		total += carro.mass
		momento += _local_da_carga(item) * carro.center_of_mass * carro.mass
	mass = total
	center_of_mass = momento / total
	if not engatada():
		center_of_mass.z = maxf(center_of_mass.z, modelo.pes_z + ATRAS_DOS_PES)
	inertia = modelo.inercia if conteiner == "" else Vector3.ZERO
	var apoio := modelo.apoio_das_rodas()
	var nos_pes := mass * RodaVeiculo.GRAVIDADE * clampf((apoio - center_of_mass.z) / maxf(apoio - modelo.pes_z, 0.1), 0.0, 1.0)
	_prep_pes.rigidez_mola = maxf(RIGIDEZ_PES, nos_pes / 2.0 / AFUNDA_PES)
	_prep_pes.amortecimento = AMORTECIMENTO_PES * _prep_pes.rigidez_mola / RIGIDEZ_PES


## Leva os carros travados junto, já onde a carreta vai estar no fim do
## quadro de física (assim não ficam para trás).
func _atualizar_carga(delta: float) -> void:
	if carga.is_empty():
		return
	var w := angular_velocity
	var giro := Basis.IDENTITY if w.is_zero_approx() else Basis(w.normalized(), w.length() * delta)
	var adiante := Transform3D(giro * global_basis, global_position + linear_velocity * delta)
	for item in carga:
		var carro := item["carro"] as Carro
		if not is_instance_valid(carro):
			continue
		if item.get("congelar", false):
			carro.freeze = true
			item.erase("congelar")
		carro.global_transform = adiante * _local_da_carga(item)


# ------------------------------------------------------------------ montagem

func _montar_colisao() -> void:
	if modelo.cena_colisao == null:
		return
	var cena := modelo.cena_colisao.instantiate()
	for filho in cena.get_children():
		if filho is CollisionShape3D:
			add_child((filho as CollisionShape3D).duplicate())
		elif filho is Node3D and String(filho.name) in PIVOS:
			var info := {"base": (filho as Node3D).transform, "formas": [], "locais": []}
			for f in filho.get_children():
				if f is CollisionShape3D:
					var copia := (f as CollisionShape3D).duplicate() as CollisionShape3D
					add_child(copia)
					(info["formas"] as Array).append(copia)
					(info["locais"] as Array).append((f as CollisionShape3D).transform)
			_pivos_colisao[String(filho.name)] = info
	cena.free()


func _montar_visual() -> void:
	if modelo.cena_modelo == null:
		return
	var visual := modelo.cena_modelo.instantiate() as Node3D
	visual.name = "Visual"
	add_child(visual)
	for nome: String in PIVOS:
		var no := visual.find_child(nome, true, false) as Node3D
		if no != null:
			_pivos_visuais[nome] = [no, no.transform]
	for i in modelo.eixos.size():
		for lado in ["e", "d"]:
			var no := visual.find_child("roda_%d%s" % [i + 1, lado], true, false) as Node3D
			if no != null:
				_rodas_visuais.append(no)
				_bases_rodas.append(no.position)
	_no_pes = visual.find_child("pes", true, false) as Node3D
	_paletes = CargaPaletes.criar(visual, modelo)
	_feixes = CargaFeixes.criar(visual, modelo)
	_no_carga = visual.find_child("carga", true, false) as Node3D
	_no_lona = visual.find_child("lona", true, false) as Node3D
	_no_lona_enrolada = visual.find_child("lona_enrolada", true, false) as Node3D
	for i in modelo.tampas.size():
		var tampa := visual.find_child("tampa_%d" % (i + 1), true, false) as Node3D
		if tampa != null:
			_nos_tampas.append(tampa)
	for i in (4 if modelo.leva_conteiner else 0):
		var trava := visual.find_child("trava_%d" % (i + 1), true, false) as Node3D
		if trava != null:
			_nos_travas.append(trava)
	for i in modelo.bocas.size():
		var gaveta := visual.find_child("boca_%d" % (i + 1), true, false) as Node3D
		if gaveta != null:
			_nos_bocas.append(gaveta)
		var p := MaterialCaindo.criar(Vector3(0.16, 0.02, 0.16), 0.36)
		p.position = Vector3(0.0, modelo.altura_bocas, modelo.bocas[i])
		var dele := MaterialCarga.buscar(modelo.materiais[0]) if not modelo.materiais.is_empty() else null
		if dele != null:
			p.color = dele.cor
		add_child(p)
		_caindo.append(p)
	for no: Node3D in [_no_carga, _no_lona, _no_lona_enrolada] + _nos_bocas:
		if no != null:
			_repouso[no] = no.transform
	if _no_lona_enrolada != null:
		_no_lona_enrolada.visible = false
