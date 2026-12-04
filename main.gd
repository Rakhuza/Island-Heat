extends Node3D
## Cena principal do protótipo. Monta a sessão (trecho, céu, carro, câmera,
## corrida, encontro, HUD) e liga os sistemas entre si. As regras ficam em
## cada sistema; aqui só ficam as ligações, o progresso da sessão e as ações
## do jogador que atravessam sistemas (garagem, trocar preparação, voltar à
## garagem, esperar, falar).

const CENA_TRECHO := preload("res://mundo/trechos/sudeste_capital/sudeste_capital.tscn")
const CENA_CARRO := preload("res://veiculos/carro/carro.tscn")
const EVENTO := preload("res://corridas/eventos/sprint_garagem_mirante.tres")
const PALETA := preload("res://veiculos/dados/paletas/pintura.tres")
const ENCONTROS: Array[Encontro] = [preload("res://encontros/dados/posto_do_trevo.tres")]
## Seção do salvamento com o progresso: {"rivais": [ids dos pilotos desafiados]}.
const SECAO_PROGRESSO := "progresso"

## Desligue para jogar (ou testar) sem rivais.
@export var com_rival := true
## Para testes: põe na prova todos os desafiantes dos encontros, sem precisar
## falar com eles antes.
@export var forcar_rivais := false

var preparacoes: Array[Preparacao] = []
var indice_prep := 0
var recordes := Recordes.new()
var progresso: Dictionary = {}
## Carros do jogador e a personalização de cada um.
var garagem := GaragemJogador.new()

var trecho: Trecho
var carro: Carro
## Primeiro rival na prova (null enquanto ninguém foi desafiado).
var rival: Carro
var rivais: Array[Carro] = []
var encontros: Array[PontoEncontro] = []
var camera: CameraPerseguicao
var corrida: GerenciadorCorrida
var resgate: Resgate
var hud: Hud
var ciclo: CicloDiaNoite
var painel: PainelResultado
var menu: MenuGaragem


func _ready() -> void:
	preparacoes = Preparacao.carregar_todas()
	recordes.carregar()
	progresso = Salvamento.ler(SECAO_PROGRESSO)
	garagem.carregar()

	trecho = CENA_TRECHO.instantiate()
	trecho.name = "Trecho"
	add_child(trecho)
	ciclo = CicloDiaNoite.new()
	ciclo.name = "CicloDiaNoite"
	add_child(ciclo)
	ciclo.configurar(trecho.sol, trecho.ambiente, trecho.luzes_noturnas)

	carro = CENA_CARRO.instantiate()
	carro.name = "Carro"
	carro.modelo = garagem.modelo_atual()
	carro.personalizacao = garagem.personalizacao_atual()
	carro.nome_piloto = "Você"
	carro.aplicar_preparacao(preparacoes[indice_prep])
	add_child(carro)
	carro.global_transform = trecho.transform_largada()
	carro.definir_controlador(ControladorJogador.new())

	resgate = Resgate.new()
	resgate.name = "Resgate"
	resgate.carro = carro
	resgate.definir_ponto_seguro(trecho.transform_largada())
	add_child(resgate)

	corrida = GerenciadorCorrida.new()
	corrida.name = "Corrida"
	add_child(corrida)
	corrida.terminou.connect(_on_corrida_terminou)
	corrida.voltou_largada.connect(func() -> void: painel.esconder())

	for e in ENCONTROS:
		var ponto := PontoEncontro.new()
		ponto.name = "Encontro_" + e.id
		add_child(ponto)
		ponto.configurar(e, trecho, carro, _rival_liberado(e.desafiante))
		ponto.desafio_aceito.connect(_on_desafio_aceito)
		encontros.append(ponto)
		if com_rival and e.desafiante != null and (forcar_rivais or _rival_liberado(e.desafiante)):
			_adicionar_rival(e.desafiante)
	corrida.preparar(EVENTO, trecho, carro, rivais)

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
	menu = MenuGaragem.new()
	menu.name = "MenuGaragem"
	hud.add_child(menu)
	menu.carro_escolhido.connect(_on_carro_escolhido)
	menu.pintura_escolhida.connect(_on_pintura_escolhida)
	menu.peca_escolhida.connect(_on_peca_escolhida)
	menu.preparacao_escolhida.connect(escolher_preparacao)
	menu.fechado.connect(_on_garagem_fechada)

	if rivais.is_empty():
		Eventos.aviso.emit("Saia da garagem: a corrida até o mirante começa ao sair. À noite, o pessoal se encontra no posto do trevo (avenida ao norte).")
	else:
		Eventos.aviso.emit("Escolha a preparação com T e saia da garagem. A corrida começa ao sair.")


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("menu_garagem"):
		abrir_garagem()
	elif event.is_action_pressed("trocar_preparacao"):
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
	elif event.is_action_pressed("farois"):
		var visual := carro.get_node("Visual") as CarroVisual
		var acesos := visual.alternar_farois()
		Eventos.aviso.emit("Faróis acesos" if acesos else "Faróis apagados")
	elif event.is_action_pressed("camera"):
		camera.alternar_modo()
		# Na livre, o carro deixa de receber os comandos usados para mover a câmera.
		if camera.modo == CameraPerseguicao.Modo.LIVRE:
			carro.definir_controlador(ControladorPiloto.new())
		else:
			carro.definir_controlador(ControladorJogador.new())
		var aviso: String = "Câmera: %s" % CameraPerseguicao.NOMES[camera.modo]
		if camera.modo == CameraPerseguicao.Modo.LIVRE:
			aviso += ". WASD/analógico: mover; Espaço/Shift ou RT/LT: altura; botão direito + mouse/analógico direito: olhar."
		Eventos.aviso.emit(aviso)
	elif event.is_action_pressed("esperar"):
		esperar()
	elif event.is_action_pressed("interagir"):
		interagir()


func escolher_preparacao(indice: int) -> void:
	indice_prep = indice
	carro.aplicar_preparacao(preparacoes[indice_prep])


func voltar_garagem(avisar := true) -> void:
	carro.teleportar(trecho.transform_largada())
	resgate.definir_ponto_seguro(trecho.transform_largada())
	corrida.reiniciar()
	painel.esconder()
	if avisar:
		Eventos.aviso.emit("Na garagem. M abre a garagem (carro e pintura), T troca a preparação, H espera uma hora.")


## Abre o menu da garagem (carro, pintura, peças e preparação), parado na largada.
func abrir_garagem() -> void:
	if corrida.estado != GerenciadorCorrida.Estado.AGUARDANDO or absf(carro.velocidade_kmh()) >= 5.0:
		Eventos.aviso.emit("Só dá para mexer no carro parado na garagem (G para voltar).")
		return
	# Enquanto o menu está aberto, ninguém dirige: as setas mudam as opções.
	carro.definir_controlador(ControladorPiloto.new())
	camera.vitrine = true
	menu.abrir(garagem, PALETA, preparacoes, indice_prep)


func _on_carro_escolhido(indice: int) -> void:
	garagem.escolher(indice)
	carro.trocar_modelo(garagem.modelo_atual(), garagem.personalizacao_atual())
	# Outro carro, outra altura: recoloca na vaga para assentar a suspensão.
	carro.teleportar(trecho.transform_largada())


func _on_pintura_escolhida(cor: Color) -> void:
	garagem.pintar(cor)
	carro.personalizar(garagem.personalizacao_atual())


func _on_peca_escolhida(categoria: String, id_peca: String) -> void:
	garagem.instalar(categoria, id_peca)
	carro.personalizar(garagem.personalizacao_atual())


func _on_garagem_fechada() -> void:
	if camera.modo == CameraPerseguicao.Modo.LIVRE:
		carro.definir_controlador(ControladorPiloto.new())
	else:
		carro.definir_controlador(ControladorJogador.new())
	camera.vitrine = false
	Eventos.aviso.emit("%s pronto. Saia da garagem para começar a corrida." % garagem.modelo_atual().nome_completo())


## Passa uma hora, parado na garagem (para chegar à hora de um encontro).
func esperar() -> void:
	if corrida.estado == GerenciadorCorrida.Estado.AGUARDANDO and absf(carro.velocidade_kmh()) < 5.0:
		Relogio.adiantar(1.0)
		Eventos.aviso.emit("Você esperou uma hora na garagem. Agora são %s." % Relogio.texto())
	else:
		Eventos.aviso.emit("Só dá para esperar parado na garagem (G para voltar).")


## Fala com quem estiver por perto, se houver alguém.
func interagir() -> void:
	for e in encontros:
		if e.pode_interagir():
			e.interagir()
			return


func _on_desafio_aceito(piloto: Piloto) -> void:
	var ids: Array = progresso.get("rivais", [])
	if not ids.has(piloto.id):
		ids.append(piloto.id)
	progresso["rivais"] = ids
	Salvamento.gravar(SECAO_PROGRESSO, progresso)
	if com_rival and not _tem_rival(piloto):
		_adicionar_rival(piloto)
		corrida.preparar(EVENTO, trecho, carro, rivais)
	# A fala do desafio (emitida pelo encontro) já diz que ele espera na garagem.
	voltar_garagem(false)


func _rival_liberado(piloto: Piloto) -> bool:
	return piloto != null and (progresso.get("rivais", []) as Array).has(piloto.id)


func _tem_rival(piloto: Piloto) -> bool:
	for r in rivais:
		if r.nome_piloto == piloto.nome:
			return true
	return false


func _adicionar_rival(piloto: Piloto) -> void:
	var c := _criar_rival(piloto, rivais.size() + 1)
	rivais.append(c)
	if rival == null:
		rival = c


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


func _on_corrida_terminou(resultado: Dictionary) -> void:
	var novo := recordes.registrar(resultado)
	painel.mostrar(resultado, novo, EVENTO, preparacoes, recordes)
