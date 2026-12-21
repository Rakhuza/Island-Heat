extends Node3D
## Passeio livre pela ilha inteira (prévia da fase 4): o carro atual da
## garagem, sem corrida nem encontros, sobre o relevo gerado a partir do mapa.
## Como o main.gd, só monta a sessão e liga os sistemas.
##
## O relevo leva um instante para importar (menos de 1 s); enquanto isso a tela mostra
## "Carregando a ilha". O sinal pronto sai quando o carro já está na largada.
## Tab abre o mapa grande (MapaIlha); Esc volta ao menu inicial.

signal pronto

const CENA_ILHA := preload("res://mundo/ilha/ilha.tscn")
const CENA_CARRO := preload("res://veiculos/carro/carro.tscn")
const CENA_MENU := "res://ui/menus/menu_inicial.tscn"
## Distância de visão da câmera na ilha (o trecho usa 3 km).
const ALCANCE_CAMERA := 9000.0
## Abaixo desta altura o carro caiu no mar e volta ao último ponto seguro.
const ALTURA_MAR := -1.5
## Carros dos outros rodando pelas vias em volta do jogador: o tráfego comum
## (TrafegoComum, simulação básica, quase sem custo) e os corredores
## (CorredoresIlha, poucos, com a simulação completa do carro).
const QUANTIDADE_TRAFEGO := 120
const QUANTIDADE_CORREDORES := 6
const AJUDA := "W/S ou setas: acelerar/frear/ré   A/D: direção   Espaço: freio de mão   Shift: nitro\nH: esperar 1 h   R: reposicionar   G: voltar à largada   Tab: mapa\nC: câmera   L: faróis   J: giroflex   Esc: menu inicial\nControle: RT/LT, analógico, A, X, LB, Y, Back, RB"

## Liga o tráfego (os testes que não precisam dele desligam).
@export var com_trafego := true
## Semente do sorteio do tráfego (0 = um sorteio a cada sessão).
@export var semente_trafego := 0

var garagem := GaragemJogador.new()

var ilha: Ilha
var carro: Carro
var camera: CameraPerseguicao
var resgate: Resgate
var hud: Hud
var ciclo: CicloDiaNoite
var mapa: MapaIlha
var rede: RedeVias
var mundo: VeiculosMundo
var trafego: TrafegoComum
var corredores: CorredoresIlha
var esta_pronto := false


func _ready() -> void:
	var tela := CanvasLayer.new()
	add_child(tela)
	var aviso := EstiloMenu.texto("Carregando a ilha…", 40, Vector2(90, 420), EstiloMenu.COR_DESTAQUE)
	tela.add_child(aviso)
	# Deixa a tela de carregamento aparecer antes da importação do relevo.
	await get_tree().process_frame
	await get_tree().process_frame
	_montar()
	tela.queue_free()
	esta_pronto = true
	pronto.emit()


func _montar() -> void:
	garagem.carregar()

	ilha = CENA_ILHA.instantiate()
	ilha.name = "Ilha"
	add_child(ilha)
	ciclo = CicloDiaNoite.new()
	ciclo.name = "CicloDiaNoite"
	add_child(ciclo)
	ciclo.configurar(ilha.sol, ilha.ambiente, ilha.luzes_noturnas)

	carro = CENA_CARRO.instantiate()
	carro.name = "Carro"
	carro.modelo = garagem.modelo_atual()
	carro.personalizacao = garagem.personalizacao_atual()
	carro.montagem = garagem.montagem_atual()
	carro.nome_piloto = "Você"
	add_child(carro)
	carro.global_transform = ilha.transform_largada()
	# A água do caminhão-pipa molha o chão também aqui.
	var rastro := RastroMolhado.new()
	rastro.name = "RastroMolhado"
	add_child(rastro)
	carro.despejou.connect(rastro.despejar)
	carro.definir_controlador(ControladorJogador.new())

	resgate = Resgate.new()
	resgate.name = "Resgate"
	resgate.carro = carro
	resgate.altura_minima = ALTURA_MAR
	resgate.definir_ponto_seguro(ilha.transform_largada())
	add_child(resgate)

	camera = CameraPerseguicao.new()
	camera.alvo = carro
	add_child(camera)
	camera.far = ALCANCE_CAMERA
	camera.posicionar_atras()
	ilha.terreno.set_camera(camera)
	# A colisão do terreno acompanha o carro, não a câmera (que pode ser a livre).
	ilha.terreno.set_collision_target(carro)

	if com_trafego:
		_montar_trafego()

	hud = Hud.new()
	hud.carro = carro
	hud.texto_ajuda = AJUDA
	add_child(hud)
	var gps := ilha.mapa_gps()
	hud.mostrar_mapa(gps["textura"], gps["retangulo"])
	mapa = MapaIlha.new()
	mapa.name = "Mapa"
	mapa.carro = carro
	add_child(mapa)
	mapa.configurar(gps["textura"], gps["retangulo"], gps["nomes"])
	Eventos.aviso.emit("Passeio pela ilha (prévia em graybox). As vias seguem o mapa; fora delas é grama.")


func _montar_trafego() -> void:
	rede = RedeVias.new()
	rede.montar(ilha.vias, ilha.viadutos)
	mundo = VeiculosMundo.new()
	mundo.name = "VeiculosMundo"
	mundo.modelos = garagem.modelos
	if semente_trafego != 0:
		mundo.rng.seed = semente_trafego
	add_child(mundo)
	corredores = CorredoresIlha.new()
	corredores.name = "Corredores"
	corredores.rede = rede
	corredores.mundo = mundo
	corredores.alvo = carro
	corredores.quantidade = QUANTIDADE_CORREDORES
	add_child(corredores)
	corredores.iniciar()
	trafego = TrafegoComum.new()
	trafego.name = "Trafego"
	trafego.rede = rede
	trafego.mundo = mundo
	trafego.alvo = carro
	trafego.quantidade = QUANTIDADE_TRAFEGO
	for c in corredores.veiculos:
		trafego.outros.append(c)
	add_child(trafego)
	trafego.iniciar()


func _unhandled_input(event: InputEvent) -> void:
	if not esta_pronto:
		return
	if event.is_action_pressed("mapa"):
		get_viewport().set_input_as_handled()
		mapa.abrir()
	elif event.is_action_pressed("ui_cancel"):
		get_tree().change_scene_to_file(CENA_MENU)
	elif event.is_action_pressed("reposicionar"):
		resgate.reposicionar()
	elif event.is_action_pressed("voltar_garagem"):
		carro.teleportar(ilha.transform_largada())
		resgate.definir_ponto_seguro(ilha.transform_largada())
		carro.encher_nitro()
	elif event.is_action_pressed("farois"):
		var visual := carro.get_node("Visual") as CarroVisual
		Eventos.aviso.emit("Faróis acesos" if visual.alternar_farois() else "Faróis apagados")
	elif event.is_action_pressed("giroflex"):
		var visual_g := carro.get_node("Visual") as CarroVisual
		if visual_g.tem_giroflex():
			Eventos.aviso.emit("Giroflex ligado" if visual_g.alternar_giroflex() else "Giroflex desligado")
	elif event.is_action_pressed("camera"):
		camera.alternar_modo()
		if camera.modo == CameraPerseguicao.Modo.LIVRE:
			carro.definir_controlador(ControladorPiloto.new())
		else:
			carro.definir_controlador(ControladorJogador.new())
		Eventos.aviso.emit("Câmera: %s" % CameraPerseguicao.NOMES[camera.modo])
	elif event.is_action_pressed("esperar"):
		Relogio.adiantar(1.0)
		Eventos.aviso.emit("Uma hora depois: %s" % Relogio.texto())
