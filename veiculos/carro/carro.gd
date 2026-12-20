class_name Carro
extends RigidBody3D
## Física do carro arcade: quatro rodas (RodaVeiculo: suspensão por raycast e
## pneu com aderência por piso) e câmbio automático. O motor entrega potência (força =
## potência ÷ velocidade, limitada pelos pneus); o ar e o rolamento seguram o
## carro na velocidade máxima da ficha, e o corte do motor, logo acima dela,
## segura o carro com potência a mais. Com nitro instalado, o comando nitro
## soma potência enquanto a garrafa tem carga e deixa o motor passar do corte;
## a garrafa enche na garagem (encher_nitro()) e um pouco dirigindo bem
## (RecargaNitro). Na largada (saindo parado, até VELOCIDADE_FIM_LARGADA), a
## roda motriz que recebe força demais patina e perde aderência; o controle de
## largada segura a força no limite do pneu e, com o giro certo para o piso,
## tira um pouco mais dele. O turbo soma potência conforme a pressão, que
## enche acelerando (atraso_turbo) e cai ao soltar; o compressor entrega na
## hora. A redução de peso muda a massa (Preparacao.massa). O centro de massa
## e o freio motor são os do modelo (o caminhão tem os dele: docs/caminhoes.md).
##
## Contrato:
##   recebe   um ModeloCarro (massa, ficha de desempenho, acerto de fábrica,
##            física, colisão, aparência), uma Montagem (peças e ajustes; vazia = de
##            fábrica), uma Personalizacao (opcional) e um ControladorPiloto
##            (quem dirige). O acerto da Montagem, ajustado à ficha do modelo,
##            fica em preparacao_final;
##   oferece  velocidade_kmh(), marcha, em_re, piso_atual, rodas_no_chao,
##            derrapando, largando, patinando, pressao_turbo, nitro_carga,
##            nitro_ligado, nitro_bloqueado (quem organiza uma prova sem nitro
##            liga), tem_nitro(), encher_nitro(), freio_pedido e carreta (a
##            engatada; o comando engatar engata ou desengata e o comando
##            rampas muda as rampas da carreta engatada ou parada perto),
##            implemento (a caçamba basculante… do caminhão, que o comando
##            rampas também move; a carga dela soma na massa, mas não no
##            freio nem no motor: carregado, freia mais longe e anda menos),
##            teleportar(), trocar_modelo(), montar(), personalizar(),
##            cor_pintura() e os sinais piso_mudou, modelo_mudou,
##            personalizacao_mudou, despejou, largou_cacamba e troca_pedida (o piloto pediu para trocar
##            de veículo; quem cuida da frota decide). Congelado (freeze), o
##            carro é carga de uma carreta e não simula nada.
## O carro não lê o teclado nem sabe de corrida, HUD ou câmera. A aparência
## fica em CarroVisual, que só lê o estado das rodas.

signal piso_mudou(piso: String)
## O modelo mudou (massa, colisão e aparência); o CarroVisual se remonta.
signal modelo_mudou
## Só a personalização mudou; o CarroVisual repinta.
signal personalizacao_mudou
## A caçamba despejou um punhado de material (MaterialCarga), neste ponto do mundo.
signal despejou(material: String, kg: float, ponto: Vector3)
## O poliguindaste largou uma caçamba com este entulho (kg), neste lugar do mundo.
signal largou_cacamba(entulho: float, lugar: Transform3D)
## O piloto pediu para trocar de veículo (o comando trocar começou).
signal troca_pedida

## Peças de desempenho e ajustes do dono. Vazio = como sai de fábrica.
## Depois de pôr o carro na cena, use montar().
@export var montagem: Montagem
## Modelo do carro. Defina antes de pôr o carro na cena; depois, use trocar_modelo().
@export var modelo: ModeloCarro:
	set(valor):
		modelo = valor
		_aplicar_geometria()
## Personalização do dono (pintura…). Vazio = como sai de fábrica.
@export var personalizacao: Personalizacao

## Massa usada quando não há modelo.
## Fração da massa da carreta engatada que conta nas rodas do cavalo, para
## segurar o conjunto de lado.
const MASSA_CARRETA_NAS_RODAS := 0.5
## A rampa que um caminhão sobe sem bater as pontas (graus), e o vão embaixo
## delas no plano, com a suspensão afundada (m).
const ANGULO_DE_ENTRADA := 22.0
const VAO_CAMINHAO := 0.3
## Na rampa e em cima de uma carreta, o caminhão usa a marcha reduzida, também na
## ré: força em fração do peso, inteira até a primeira velocidade (km/h) e
## nenhuma a partir da segunda. Sem ela, carregado, ele não vencia a rampa.
const FORCA_REDUZIDA := 0.5
const VELOCIDADES_REDUZIDA := Vector2(8.0, 16.0)
## Teto dessa massa (a do cavalo e a parte da carreta), em massas do cavalo. A
## roda anula 85% do deslize em cada quadro (RodaVeiculo.CORRECAO_LATERAL): com
## mais de umas 2 vezes a massa do corpo em que empurra, passa do ponto, o
## cavalo treme de lado e o tremor come a força do motor.
const MASSA_NAS_RODAS_MAXIMA := 1.8
## Suspensão a ar: o peso da carreta na quinta roda não abaixa a traseira do
## cavalo mais do que isto, em metros (a mola de trás endurece).
const AFUNDA_MAXIMO := 0.1
const MASSA_PADRAO := 1150.0
## Cor usada quando não há modelo nem personalização.
const COR_PADRAO := Color(0.85, 0.32, 0.1)
## Raio da roda sem modelo; cada modelo tem o seu (ModeloCarro.raio_roda).
const RAIO_RODA := 0.33
const GRAVIDADE := 9.8
const VELOCIDADE_RE := 30.0 # km/h
## Resistência ao rolamento de cada roda no chão, em N por m/s.
const ROLAMENTO := RodaVeiculo.ROLAMENTO
## Abaixo desta velocidade (m/s) a força do motor para de crescer (potência ÷
## velocidade iria ao infinito parado; os pneus limitam bem antes).
const VELOCIDADE_MIN_POTENCIA := 3.0
## Força de freio total, em fração do peso (os pneus limitam antes).
const FREIO_MAXIMO := 1.5
## Freio motor ao soltar o acelerador, em fração do peso, sem modelo (cada
## modelo tem o seu: ModeloCarro.freio_motor).
const FREIO_MOTOR := ModeloCarro.FREIO_MOTOR_PADRAO
## O corte do motor tira a força entre a velocidade máxima e tantos % acima
## dela. De fábrica o ar segura o carro na velocidade máxima, antes do corte;
## com potência a mais, o corte segura.
const FAIXA_CORTE := 0.04
## A largada (saindo parado, acelerando) vai até esta velocidade, em km/h.
const VELOCIDADE_FIM_LARGADA := 50.0
## Segundos para a pressão do turbo cair de cheia a zero ao soltar o acelerador.
const QUEDA_TURBO := 0.4
## Abaixo desta velocidade (km/h) o carro conta como parado.
const VELOCIDADE_PARADO := 1.5
## Tempo segurando S já parado até engatar a ré, quando a frenagem veio do movimento.
const ATRASO_RE := 1.0

## Posições das rodas sem modelo (frente = -Z); cada modelo tem as suas
## (ModeloCarro.posicoes_rodas()). Use posicoes, que vale para o modelo atual.
const POSICOES := [
	Vector3(-0.82, -0.05, -1.30), # dianteira esquerda
	Vector3(0.82, -0.05, -1.30),  # dianteira direita
	Vector3(-0.82, -0.05, 1.25),  # traseira esquerda
	Vector3(0.82, -0.05, 1.25),   # traseira direita
]

## O acerto da montagem ajustado à ficha do modelo: é o que a física usa.
var preparacao_final: Preparacao
## Posições das rodas do modelo atual, na ordem de POSICOES (seguem o modelo
## desde que ele é definido, antes mesmo do _ready).
var posicoes: Array[Vector3] = [POSICOES[0], POSICOES[1], POSICOES[2], POSICOES[3]]
## Raio da roda do modelo atual.
var raio_roda := RAIO_RODA
## As quatro rodas, na ordem de POSICOES: a física de cada uma (RodaVeiculo).
var rodas: Array[RodaVeiculo] = [
	RodaVeiculo.new(POSICOES[0], RAIO_RODA, true),
	RodaVeiculo.new(POSICOES[1], RAIO_RODA, true),
	RodaVeiculo.new(POSICOES[2], RAIO_RODA, false),
	RodaVeiculo.new(POSICOES[3], RAIO_RODA, false),
]

## Quem dirige. Sem controlador, o carro fica parado.
var controlador: ControladorPiloto
## Comando do quadro atual, preenchido pelo controlador.
var comando := ComandoPiloto.new()

var angulo_direcao := 0.0 # graus, positivo = direita
var marcha := 1 # -1 = ré
var em_re := false
## Nome de quem dirige, só para exibição (placar, painel).
var nome_piloto := ""
var piso_atual := Pisos.ASFALTO
var rodas_no_chao := 0
var derrapando := false
## Freando ou dando ré (acende a luz de freio).
var freando := false
## Distância do ponto de fixação até o chão, por roda.
var distancia_rodas: Array[float] = [0.0, 0.0, 0.0, 0.0]
## Ângulo de giro acumulado de cada roda, em radianos.
var giro_rodas: Array[float] = [0.0, 0.0, 0.0, 0.0]
## Saindo parado, até VELOCIDADE_FIM_LARGADA ou soltar o acelerador.
var largando := false
## Alguma roda motriz patinou na largada neste quadro (sem controle de largada).
var patinando := false
## Pressão do turbo, de 0 a 1 (com compressor, cheia sempre que acelera).
var pressao_turbo := 0.0
## Carga da garrafa de nitro, de 0 a 1 (começa cheia).
var nitro_carga := 1.0
## O nitro está ligado neste quadro.
var nitro_ligado := false
## Nitro proibido (prova legal): o comando não liga.
var nitro_bloqueado := false
## Freio pedido neste quadro, de 0 a 1 (a carreta engatada freia junto).
var freio_pedido := 0.0
## Parado com carreta, sem acelerar nem dar ré: as rodas do conjunto seguram o
## lugar delas (a carreta lê).
var segurando := false
## Carreta engatada na quinta roda (Carreta.engatar()); null = sem carreta.
var carreta: Carreta
## O implemento do caminhão (ModeloCarro.implemento); null = não tem.
var implemento: Implemento

var _forma_implemento: CollisionShape3D
var _quadro_rodas := RodaVeiculo.Quadro.new()
var _engatar_antes := false
var _rampas_antes := false
var _trocar_antes := false
var _dica_engate := 0.0
var _carreta_avisada: Carreta
var _massa := MASSA_PADRAO
var _teleporte_pendente := false
var _teleporte_destino := Transform3D()
var _freio_desde_movimento := false # S está sendo segurado desde antes de parar
var _espera_re := 0.0
var _recarga_nitro := RecargaNitro.new()


func _ready() -> void:
	_massa = modelo.massa if modelo != null else MASSA_PADRAO
	mass = _massa
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = _centro_massa()
	can_sleep = false
	continuous_cd = true
	angular_damp = 0.6
	# Sem amortecimento linear: quem freia o carro é o ar e o rolamento, e a
	# velocidade máxima da ficha é a que ele alcança.
	linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	linear_damp = 0.0
	collision_layer = 2
	collision_mask = 1 | 2 # cenário e outros carros
	var mat := PhysicsMaterial.new()
	mat.friction = 0.3
	physics_material_override = mat
	_montar_colisao()
	_ajustar_preparacao()


## Troca o carro por outro modelo, mantendo posição, montagem e controlador
## (o acerto é recalculado para o modelo novo).
## Use parado (na garagem): a massa e a colisão mudam na hora.
func trocar_modelo(novo: ModeloCarro, nova_personalizacao: Personalizacao = null) -> void:
	if carreta != null:
		carreta.desengatar()
	if implemento != null:
		implemento.interromper()
	modelo = novo
	personalizacao = nova_personalizacao
	_massa = modelo.massa if modelo != null else MASSA_PADRAO
	mass = _massa
	center_of_mass = _centro_massa()
	for filho in get_children():
		if filho is CollisionShape3D:
			remove_child(filho)
			filho.queue_free()
	_montar_colisao()
	_ajustar_preparacao()
	modelo_mudou.emit()


## Centro de massa do modelo (o dos carros, sem modelo).
func _centro_massa() -> Vector3:
	return modelo.centro_massa if modelo != null else ModeloCarro.CENTRO_MASSA_PADRAO


## Freio motor do modelo, em fração do peso.
func _freio_motor() -> float:
	return modelo.freio_motor if modelo != null else FREIO_MOTOR


func _aplicar_geometria() -> void:
	if modelo != null:
		posicoes = modelo.posicoes_rodas()
		raio_roda = modelo.raio_roda
	else:
		posicoes = [POSICOES[0], POSICOES[1], POSICOES[2], POSICOES[3]]
		raio_roda = RAIO_RODA
	for i in rodas.size():
		rodas[i].posicao = posicoes[i]
		rodas[i].raio = raio_roda


## Troca a personalização. O aerofólio conta na física (pressão e arrasto),
## então o acerto é recalculado.
func personalizar(nova: Personalizacao) -> void:
	personalizacao = nova
	_ajustar_preparacao()
	personalizacao_mudou.emit()


## Cor da carroceria: a da personalização ou, se não houver, a de fábrica.
func cor_pintura() -> Color:
	if personalizacao != null and personalizacao.tem_pintura():
		return Color(personalizacao.cor_pintura, 1.0)
	return modelo.cor if modelo != null else COR_PADRAO


## Troca as peças e os ajustes. null = de fábrica.
func montar(nova: Montagem) -> void:
	montagem = nova
	_ajustar_preparacao()


func _ajustar_preparacao() -> void:
	var m := montagem if montagem != null else Montagem.new()
	preparacao_final = m.preparacao_para(modelo, personalizacao).ajustada_para(modelo)
	# A redução de peso muda a massa do carro.
	_massa = preparacao_final.massa
	contar_implemento()


## Massa, centro de massa e inércia do carro com o que o implemento soma (e a
## colisão dele, que se mexe). _massa continua a do carro vazio: é ela que o
## freio e o freio motor usam. O carro refaz a conta quando o implemento muda;
## chame depois de mexer nele com o carro travado numa carreta, que não a faz.
func contar_implemento() -> void:
	mass = _massa
	center_of_mass = _centro_massa()
	if implemento != null:
		mass = _massa + implemento.massa_extra()
		center_of_mass = (_centro_massa() * _massa + implemento.momento_extra()) / mass
		if _forma_implemento != null:
			_forma_implemento.transform = implemento.transform_colisao()
			_forma_implemento.disabled = not implemento.colide()
		implemento.mudou = false
	inertia = modelo.inercia(mass) if modelo != null else Vector3.ZERO


## Troca quem dirige. O controlador anterior é removido.
func definir_controlador(novo: ControladorPiloto) -> void:
	if controlador != null and controlador != novo:
		if controlador.get_parent() == self:
			remove_child(controlador)
		controlador.queue_free()
	controlador = novo
	if novo != null and novo.get_parent() == null:
		add_child(novo)


## O carro tem nitro instalado.
func tem_nitro() -> bool:
	return preparacao_final != null and preparacao_final.nitro_duracao > 0.0 and preparacao_final.nitro_potencia > 0.0


## Enche a garrafa de nitro (na garagem).
func encher_nitro() -> void:
	nitro_carga = 1.0


func velocidade_kmh() -> float:
	return linear_velocity.dot(-global_transform.basis.z) * 3.6


## Fator de estabilidade: meia bitola ÷ braço do tombamento (a altura do
## centro de massa sobre o chão menos a altura em que a força lateral dos
## pneus age). Numa curva, acima de (fator × g) de aceleração lateral o
## veículo tomba.
func estabilidade() -> float:
	var h := Carreta.altura_sobre_chao(self, global_transform * center_of_mass)
	return modelo.meia_bitola / maxf(h - modelo.altura_forca_lateral, 0.1)


func teleportar(destino: Transform3D) -> void:
	# A carreta não vai junto: fica onde está, desengatada.
	if carreta != null:
		carreta.desengatar()
	if implemento != null:
		implemento.interromper()
	_teleporte_destino = destino
	_teleporte_pendente = true


func _integrate_forces(state: PhysicsDirectBodyState3D) -> void:
	if _teleporte_pendente:
		state.transform = _teleporte_destino
		state.linear_velocity = Vector3.ZERO
		state.angular_velocity = Vector3.ZERO
		_teleporte_pendente = false


func _physics_process(delta: float) -> void:
	if preparacao_final == null or freeze:
		return
	var p := preparacao_final
	var base := global_transform.basis
	var up := base.y
	var frente := -base.z
	var vel_kmh := velocidade_kmh()
	var veloc := absf(vel_kmh)

	# --- Entrada ---
	if controlador != null and controlador.ativo:
		controlador.preencher(comando, self, delta)
	else:
		comando.zerar()
	if implemento != null and implemento.trava_rodas():
		# As sapatas seguram o caminhão durante a manobra.
		comando.acelerar = 0.0
		comando.frear = 0.0
		comando.freio_de_mao = true
	var acel := comando.acelerar
	var freio := comando.frear
	var direcao := comando.direcao
	var freio_mao := comando.freio_de_mao
	if comando.engatar and not _engatar_antes:
		_alternar_engate()
	_engatar_antes = comando.engatar
	if comando.rampas and not _rampas_antes:
		# Junto da prancha, com a caçamba recolhida, o K é das rampas dela.
		var prancha := Carreta.prancha_perto(self) if implemento != null and implemento.recolhido() else null
		if prancha != null:
			_mudar_rampas(prancha)
		elif implemento != null:
			Eventos.aviso.emit(implemento.usar(self))
		else:
			_mudar_rampas()
	_rampas_antes = comando.rampas
	if comando.trocar and not _trocar_antes:
		troca_pedida.emit()
	_trocar_antes = comando.trocar
	if implemento != null:
		implemento.atualizar(self, delta)
		if implemento.mudou:
			contar_implemento()
	_dica_engate -= delta
	if _dica_engate <= 0.0:
		_dica_engate = 0.5
		_dar_dica_engate()

	# --- Direção: menos esterço em velocidade alta ---
	var t_vel := clampf(veloc / 140.0, 0.0, 1.0)
	var angulo_alvo := direcao * lerpf(p.direcao_maxima, p.direcao_em_alta, t_vel)
	angulo_direcao = move_toward(angulo_direcao, angulo_alvo, 140.0 * delta)

	# --- Câmbio automático ---
	marcha = p.marchas.size()
	for i in p.marchas.size():
		if veloc < p.marchas[i] - 2.0:
			marcha = i + 1
			break

	# --- Freio e marcha à ré ---
	# Segurando S em movimento: freia até parar. Parado, continuando a segurar,
	# engata a ré depois de ATRASO_RE. Se soltar e apertar S de novo já parado,
	# engata a ré na hora.
	var freio_apertado := freio > 0.05
	var acel_apertado := acel > 0.05
	var parado := veloc < VELOCIDADE_PARADO
	if not freio_apertado:
		_freio_desde_movimento = false
		_espera_re = 0.0
	if acel_apertado:
		em_re = false
	elif em_re and vel_kmh > 5.0:
		em_re = false # o carro está indo para a frente (descida, empurrão)
	if freio_apertado and not em_re and not parado and vel_kmh > 0.0:
		_freio_desde_movimento = true
	if freio_apertado and parado and not em_re:
		if _freio_desde_movimento:
			_espera_re += delta
			if _espera_re >= ATRASO_RE:
				em_re = true
		else:
			em_re = true

	# --- Largada: começa parado e vai até VELOCIDADE_FIM_LARGADA ---
	if parado and not em_re:
		largando = true
	elif em_re or veloc > VELOCIDADE_FIM_LARGADA or not acel_apertado:
		largando = false

	# --- Nitro: liga acelerando para a frente, com carga na garrafa ---
	nitro_ligado = comando.nitro and acel_apertado and not em_re and vel_kmh > -VELOCIDADE_PARADO \
		and not nitro_bloqueado and nitro_carga > 0.0 and tem_nitro()
	var potencia := p.potencia_rodas
	var v_corte := p.velocidade_maxima
	# --- Turbo ou compressor: a pressão enche acelerando e cai ao soltar ---
	if p.ganho_turbo > 0.0:
		if acel_apertado and not em_re:
			pressao_turbo = 1.0 if p.atraso_turbo <= 0.0 else minf(pressao_turbo + delta / p.atraso_turbo, 1.0)
		else:
			pressao_turbo = maxf(pressao_turbo - delta / QUEDA_TURBO, 0.0)
		potencia *= 1.0 + p.ganho_turbo * pressao_turbo
	else:
		pressao_turbo = 0.0
	if nitro_ligado:
		potencia *= 1.0 + p.nitro_potencia
		v_corte *= p.fator_corte_nitro()
		nitro_carga = maxf(nitro_carga - delta / p.nitro_duracao, 0.0)

	# --- Força do motor: potência ÷ velocidade, até o limite dos pneus ---
	var forca_total := 0.0
	var dando_re := false
	var intensidade_freio := 0.0
	if acel_apertado and vel_kmh > -VELOCIDADE_PARADO:
		var v_ms := maxf(veloc / 3.6, VELOCIDADE_MIN_POTENCIA)
		var corte := clampf((v_corte * (1.0 + FAIXA_CORTE) - veloc) / (v_corte * FAIXA_CORTE), 0.0, 1.0)
		forca_total = potencia / v_ms * corte * acel * p.fator_aceleracao(_massa)
	elif acel_apertado:
		# W andando de ré: freia primeiro.
		intensidade_freio = acel
	elif em_re and freio_apertado:
		dando_re = true
		var corte_re := clampf(1.0 - veloc / VELOCIDADE_RE, 0.0, 1.0)
		forca_total = -p.forca_motor * 0.5 * corte_re * freio
	elif freio_apertado:
		# Freando, ou parado esperando a ré engatar (segura o carro).
		intensidade_freio = freio
	if forca_total != 0.0 and modelo.eh_caminhao() and rodas.any(func(r: RodaVeiculo) -> bool: return r.em_carreta):
		var reduzida := mass * GRAVIDADE * FORCA_REDUZIDA * (freio if dando_re else acel) \
			* clampf(inverse_lerp(VELOCIDADES_REDUZIDA.y, VELOCIDADES_REDUZIDA.x, veloc), 0.0, 1.0)
		forca_total = signf(forca_total) * maxf(absf(forca_total), reduzida)
	if em_re:
		marcha = -1
	var aplicando_freio := intensidade_freio > 0.0
	# O freio de mão (estacionado) também segura a carreta.
	freio_pedido = maxf(intensidade_freio, 1.0 if freio_mao else 0.0)
	# Força de freio por roda: o balanço divide a frenagem entre os eixos.
	var forca_freio := _massa * GRAVIDADE * FREIO_MAXIMO * p.freio * intensidade_freio * p.fator_frenagem(_massa)
	var freio_roda_frente := forca_freio * p.balanco_freio * 0.5
	var freio_roda_tras := forca_freio * (1.0 - p.balanco_freio) * 0.5

	# --- Rodas ---
	var q := _quadro_rodas
	q.corpo = self
	q.espaco = get_world_3d().direct_space_state
	q.delta = delta
	q.up = up
	q.frente = frente
	q.preparacao = p
	q.massa = mass
	q.massa_roda = mass / 4.0
	if carreta != null:
		# A carreta engatada também é massa que as rodas do cavalo seguram de
		# lado (a parte dela que vai na quinta roda e a que ela empurra).
		q.massa_roda = minf(mass + carreta.massa_puxada() * MASSA_CARRETA_NAS_RODAS, mass * MASSA_NAS_RODAS_MAXIMA) / 4.0
	var reforco := 0.0
	if carreta != null:
		reforco = maxf(carreta.peso_na_quinta_roda() * 0.5 / AFUNDA_MAXIMO - p.rigidez_mola, 0.0)
	rodas[2].reforco_mola = reforco
	rodas[3].reforco_mola = reforco
	q.angulo_direcao = angulo_direcao
	q.freio_de_mao = freio_mao
	q.largando = largando
	q.altura_forca_lateral = modelo.altura_forca_lateral
	segurando = carreta != null and absf(vel_kmh) < Carreta.VELOCIDADE_PARADA and not acel_apertado and not dando_re
	q.parado = segurando
	if segurando:
		# Como na carreta: com a conta inteira, a soma corrigia demais, e o
		# conjunto parado ia andando.
		q.massa_roda *= Carreta.CORRECAO_PARADA
	q.mola_pelo_chao = segurando
	q.freio_motor = 0.0 if acel_apertado or dando_re else _massa * GRAVIDADE * _freio_motor() / 4.0
	rodas_no_chao = 0
	var pisos := {}
	derrapando = false
	patinando = false
	# Autoblocante: o que a outra roda do mesmo eixo (0↔1, 2↔3) patinou no
	# quadro anterior.
	var excesso_anterior: Array[float] = []
	for roda in rodas:
		excesso_anterior.append(roda.excesso_motor)

	for i in rodas.size():
		var roda := rodas[i]
		var parte_motor := p.tracao_dianteira if roda.dianteira else (1.0 - p.tracao_dianteira)
		var forca_freio_roda := 0.0
		if aplicando_freio:
			forca_freio_roda = freio_roda_frente if roda.dianteira else freio_roda_tras
		roda.simular(q, forca_total * parte_motor * 0.5, forca_freio_roda, excesso_anterior[i ^ 1])
		distancia_rodas[i] = roda.distancia
		giro_rodas[i] = roda.giro
		if not roda.no_chao:
			continue
		rodas_no_chao += 1
		pisos[roda.piso] = int(pisos.get(roda.piso, 0)) + 1
		derrapando = derrapando or roda.derrapando
		patinando = patinando or roda.patinando

	# Piso predominante
	var novo_piso := piso_atual
	var maior := 0
	for k in pisos.keys():
		if int(pisos[k]) > maior:
			maior = int(pisos[k])
			novo_piso = str(k)
	if novo_piso != piso_atual:
		piso_atual = novo_piso
		piso_mudou.emit(piso_atual)

	# Arrasto do ar e pressão aerodinâmica
	var v := linear_velocity
	apply_central_force(-v * v.length() * p.arrasto * (1.0 + p.arrasto_extra))
	# Pressão das asas e defletores: em cada eixo, com o quadrado da velocidade.
	var v_frente := maxf(v.dot(frente), 0.0)
	if p.pressao_dianteira > 0.0:
		apply_force(-up * p.pressao_dianteira * v_frente * v_frente,
			global_transform.basis * Vector3(0, posicoes[0].y, posicoes[0].z))
	if p.pressao_traseira > 0.0:
		apply_force(-up * p.pressao_traseira * v_frente * v_frente,
			global_transform.basis * Vector3(0, posicoes[2].y, posicoes[2].z))
	if rodas_no_chao > 0:
		apply_central_force(-up * v.length() * 18.0)
	else:
		# No ar: endireita o carro devagar
		var eixo := up.cross(Vector3.UP)
		apply_torque(eixo * _massa * 6.0 - angular_velocity * _massa * 0.6)

	freando = dando_re or aplicando_freio

	# Nitro que volta dirigindo bem (drift, vácuo, quase-batida).
	if not nitro_ligado and nitro_carga < 1.0 and tem_nitro():
		nitro_carga = minf(nitro_carga + _recarga_nitro.atualizar(self, delta), 1.0)


# ---------------------------------------------------------------- carreta

## Engata a carreta que está atrás (ou desengata a engatada, parado).
func _alternar_engate() -> void:
	if carreta != null:
		if absf(velocidade_kmh()) > Carreta.VELOCIDADE_MANOBRA:
			Eventos.aviso.emit("Pare o caminhão para desengatar a carreta.")
			return
		_alternar_segunda()
		return
	if modelo == null or not modelo.tem_quinta_roda():
		return
	var achou := Carreta.procurar_engate(self)
	var alvo := achou["carreta"] as Carreta
	if alvo == null or str(achou["motivo"]) != "":
		Eventos.aviso.emit(str(achou["motivo"]))
		return
	alvo.engatar(self)
	Eventos.aviso.emit("Carreta engatada. T desengata (parado)%s." % _dica_k(alvo.modelo))


func _dica_k(m: ModeloCarreta) -> String:
	if m.tem_rampas:
		return "; K abre as rampas (parado)"
	if m.tem_portas():
		return "; K abre as portas (antes de encostar na doca)"
	if m.tem_passagem:
		return "; para usar a doca, engate o baú de trás"
	if m.tem_mangueira():
		return "; K liga a mangueira (na descarga de um posto)"
	if m.leva_conteiner:
		return "; K chama o pórtico (parado embaixo dele)"
	return "; K abre as bocas do fundo (em cima da moega)" if m.tem_bocas() else ""


## Com carreta: engata a segunda, se a primeira tem quinta roda e há uma logo
## atrás; senão, solta a última do conjunto.
func _alternar_segunda() -> void:
	var ponta := carreta.ultima()
	var achou := Carreta.procurar_segunda(ponta)
	var alvo := achou["carreta"] as Carreta
	if alvo != null and str(achou["motivo"]) == "":
		alvo.engatar_na_carreta(ponta)
		Eventos.aviso.emit("Segunda carreta engatada: bitrem formado. T a solta (parado).")
		return
	if alvo != null:
		# Perto demais para o jogador querer soltar a primeira: diz o que falta.
		var d := ponta.global_transform * ponta.modelo.quinta_roda - alvo.pino_rei()
		if Vector2(d.x, d.z).length() < Carreta.DISTANCIA_ASSISTIDO:
			Eventos.aviso.emit(str(achou["motivo"]))
			return
	var era_segunda := ponta != carreta
	ponta.desengatar()
	if era_segunda:
		Eventos.aviso.emit("Segunda carreta solta. Avance um pouco para poder soltar a primeira.")
	else:
		Eventos.aviso.emit("Carreta desengatada: os pés de apoio desceram.")


## Muda as rampas (ou as bocas, a mangueira ou as portas, ou chama o pórtico) da
## carreta engatada ou da que está parada perto (ou de `esta`).
func _mudar_rampas(esta: Carreta = null) -> void:
	var alvo := esta if esta != null else carreta
	if alvo == null:
		alvo = Carreta.mais_proxima(global_position, Carreta.RAIO_RAMPAS, true)
	if alvo == null:
		return
	if alvo.modelo.tem_bocas() or alvo.modelo.tem_mangueira():
		Eventos.aviso.emit(alvo.usar_bocas_do_conjunto())
		return
	if alvo.ultima().modelo.tem_portas():
		Eventos.aviso.emit(alvo.ultima().usar_portas())
		return
	if alvo.modelo.tem_passagem:
		Eventos.aviso.emit("O baú da frente não encosta na doca: os paletes passam pelo de trás. Dê ré até ele e aperte T.")
		return
	if alvo.modelo.leva_conteiner:
		Eventos.aviso.emit(alvo.usar_portico())
		return
	if not alvo.modelo.tem_rampas:
		return
	if absf(velocidade_kmh()) > Carreta.VELOCIDADE_MANOBRA:
		Eventos.aviso.emit("Pare para mexer nas rampas da carreta.")
		return
	var motivo := alvo.proximas_rampas()
	if motivo != "":
		Eventos.aviso.emit(motivo)
		return
	Eventos.aviso.emit("Rampas %s." % alvo.modelo.nome_rampas(alvo.rampas))


## Quem dirige um cavalo perto de uma carreta solta ganha uma dica, uma vez
## (puxando a primeira de um bitrem, perto da segunda).
func _dar_dica_engate() -> void:
	if modelo == null or not modelo.tem_quinta_roda() or not controlador is ControladorJogador:
		return
	var perto: Carreta = null
	if carreta != null:
		perto = Carreta.procurar_segunda(carreta.ultima())["carreta"]
	else:
		perto = Carreta.mais_proxima(global_transform * modelo.quinta_roda, Carreta.RAIO_DICA)
	if perto == null or perto.engatada():
		_carreta_avisada = null
		return
	if perto == _carreta_avisada:
		return
	_carreta_avisada = perto
	var modo := "pare perto do pino-rei" if Carreta.engate_assistido else "dê ré até o pino-rei ficar sobre a quinta roda"
	Eventos.aviso.emit("Carreta atrás: %s e aperte T para engatar." % modo)


# ---------------------------------------------------------------- colisão

func _montar_colisao() -> void:
	var m := modelo if modelo != null else ModeloCarro.new()
	if m.eh_caminhao():
		var col := CollisionShape3D.new()
		col.shape = _forma_caminhao(m)
		add_child(col)
	else:
		_caixa_colisao(m.tamanho_carroceria, m.posicao_carroceria)
	_caixa_colisao(m.tamanho_cabine, m.posicao_cabine)
	implemento = m.implemento.criar() if m.implemento != null else null
	_forma_implemento = null
	if implemento != null and implemento.colisao() != null:
		_forma_implemento = CollisionShape3D.new()
		_forma_implemento.shape = implemento.colisao()
		_forma_implemento.transform = implemento.transform_colisao()
		add_child(_forma_implemento)


## A carroceria de um caminhão: a caixa do modelo com o fundo subindo nas
## pontas, à frente e atrás das rodas, para o que fica em balanço não bater numa
## rampa (os ângulos de entrada e de saída).
func _forma_caminhao(m: ModeloCarro) -> ConvexPolygonShape3D:
	var meio := m.tamanho_carroceria * 0.5
	var frente := m.posicao_carroceria.z - meio.z
	var tras := m.posicao_carroceria.z + meio.z
	var fundo := m.posicao_carroceria.y - meio.y
	var topo := m.posicao_carroceria.y + meio.y
	# Pontos do contorno, de lado: (Z, altura).
	var perfil := [Vector2(frente, topo), Vector2(tras, topo)]
	for ponta: Vector2 in [Vector2(frente, -m.eixo_dianteiro - m.raio_roda), Vector2(tras, m.eixo_traseiro + m.raio_roda)]:
		var balanco := absf(ponta.x - ponta.y) + m.raio_roda
		var sobe := clampf(balanco * tan(deg_to_rad(ANGULO_DE_ENTRADA)) - VAO_CAMINHAO, 0.0, m.tamanho_carroceria.y * 0.7)
		perfil.append(Vector2(ponta.x, fundo + sobe))
		perfil.append(Vector2(clampf(ponta.y, frente, tras), fundo))
	var pontos := PackedVector3Array()
	for p: Vector2 in perfil:
		for lado: float in [-1.0, 1.0]:
			pontos.append(Vector3(m.posicao_carroceria.x + lado * meio.x, p.y, p.x))
	var forma := ConvexPolygonShape3D.new()
	forma.points = pontos
	return forma


func _caixa_colisao(tamanho: Vector3, posicao: Vector3) -> void:
	var col := CollisionShape3D.new()
	var caixa := BoxShape3D.new()
	caixa.size = tamanho
	col.shape = caixa
	col.position = posicao
	add_child(col)
