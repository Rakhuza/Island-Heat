extends Node3D
## Cena principal do protótipo. Monta a sessão (trecho, carro, piloto, câmera,
## corrida, HUD) e liga os sistemas entre si. As regras ficam em cada sistema;
## aqui só ficam as ligações e as ações do jogador que atravessam sistemas
## (trocar preparação, voltar à garagem).

const CENA_TRECHO := preload("res://mundo/trechos/sudeste_capital/sudeste_capital.tscn")
const CENA_CARRO := preload("res://veiculos/carro/carro.tscn")
const EVENTO := preload("res://corridas/eventos/sprint_garagem_mirante.tres")
const MODELO_JOGADOR := preload("res://veiculos/dados/modelos/vetra_sabia.tres")
const RIVAL := preload("res://pilotos/elenco/dimas.tres")

## Desligue para jogar (ou testar) sozinho.
@export var com_rival := true

var preparacoes: Array[Preparacao] = []
var indice_prep := 0
var recordes := Recordes.new()

var trecho: Trecho
var carro: Carro
var rival: Carro
var camera: CameraPerseguicao
var corrida: GerenciadorCorrida
var resgate: Resgate
var hud: Hud
var painel: PainelResultado


func _ready() -> void:
	preparacoes = Preparacao.carregar_todas()
	recordes.carregar()

	trecho = CENA_TRECHO.instantiate()
	trecho.name = "Trecho"
	add_child(trecho)

	carro = CENA_CARRO.instantiate()
	carro.name = "Carro"
	carro.modelo = MODELO_JOGADOR
	carro.nome_piloto = "Você"
	carro.aplicar_preparacao(preparacoes[indice_prep])
	add_child(carro)
	carro.global_transform = trecho.transform_largada()
	carro.definir_controlador(ControladorJogador.new())

	var rivais: Array[Carro] = []
	if com_rival:
		rival = _criar_rival(RIVAL, 1)
		rivais.append(rival)

	resgate = Resgate.new()
	resgate.name = "Resgate"
	resgate.carro = carro
	resgate.definir_ponto_seguro(trecho.transform_largada())
	add_child(resgate)

	corrida = GerenciadorCorrida.new()
	corrida.name = "Corrida"
	add_child(corrida)
	corrida.preparar(EVENTO, trecho, carro, rivais)
	corrida.terminou.connect(_on_corrida_terminou)
	corrida.voltou_largada.connect(func() -> void: painel.esconder())

	camera = CameraPerseguicao.new()
	camera.alvo = carro
	add_child(camera)
	camera.posicionar_atras()

	hud = Hud.new()
	hud.carro = carro
	hud.corrida = corrida
	add_child(hud)
	painel = PainelResultado.new()
	hud.add_child(painel)

	Eventos.aviso.emit("Escolha a preparação com T e saia da garagem. A corrida começa ao sair.")


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("trocar_preparacao"):
		if corrida.estado == GerenciadorCorrida.Estado.AGUARDANDO and absf(carro.velocidade_kmh()) < 5.0:
			escolher_preparacao((indice_prep + 1) % preparacoes.size())
			var p := preparacoes[indice_prep]
			Eventos.aviso.emit("Preparação: %s. %s" % [p.nome, p.descricao])
		else:
			Eventos.aviso.emit("Só dá para trocar a preparação parado na garagem (G para voltar).")
	elif event.is_action_pressed("reposicionar"):
		resgate.reposicionar()
	elif event.is_action_pressed("voltar_garagem"):
		voltar_garagem()
	elif event.is_action_pressed("camera"):
		camera.alternar_modo()


func _criar_rival(piloto: Piloto, vaga: int) -> Carro:
	var c: Carro = CENA_CARRO.instantiate()
	c.name = "Rival_" + piloto.nome
	c.modelo = piloto.modelo_efetivo()
	c.nome_piloto = piloto.nome
	c.aplicar_preparacao(piloto.preparacao_efetiva())
	add_child(c)
	c.global_transform = trecho.transform_largada(vaga)
	var ia := ControladorIA.new()
	ia.caminho = trecho.linha_de_corrida(piloto.rota_preferida, vaga)
	ia.ritmo = piloto.ritmo
	ia.ativo = false
	c.definir_controlador(ia)
	return c


func escolher_preparacao(indice: int) -> void:
	indice_prep = indice
	carro.aplicar_preparacao(preparacoes[indice_prep])


func voltar_garagem() -> void:
	carro.teleportar(trecho.transform_largada())
	resgate.definir_ponto_seguro(trecho.transform_largada())
	corrida.reiniciar()
	painel.esconder()
	Eventos.aviso.emit("Na garagem. T troca a preparação.")


func _on_corrida_terminou(resultado: Dictionary) -> void:
	var novo := recordes.registrar(resultado)
	painel.mostrar(resultado, novo, EVENTO, preparacoes, recordes)
