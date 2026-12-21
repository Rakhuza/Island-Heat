extends Node3D
## Cena principal do protótipo. Monta a sessão (trecho, céu, carro, câmera,
## corrida, encontro, HUD) e liga os sistemas entre si. As regras ficam em
## cada sistema; aqui só ficam as ligações, o progresso da sessão e as ações
## do jogador que atravessam sistemas (garagem, voltar à garagem, esperar,
## falar, trocar de veículo).

const CENA_TRECHO := preload("res://mundo/trechos/sudeste_capital/sudeste_capital.tscn")
const CENA_CARRO := preload("res://veiculos/carro/carro.tscn")
const EVENTO := preload("res://corridas/eventos/sprint_garagem_mirante.tres")
const PALETA := preload("res://veiculos/dados/paletas/pintura.tres")
const ENCONTROS: Array[Encontro] = [preload("res://encontros/dados/posto_do_trevo.tres")]
## Seção do salvamento com o progresso: {"rivais": [ids dos pilotos desafiados]}.
const SECAO_PROGRESSO := "progresso"
## Seção com as carretas deixadas no mundo: {"lista": [Carreta.para_dicionario()]},
## com "segunda" (o índice nesta lista) na que puxa outra, num bitrem.
const SECAO_CARRETAS := "carretas"
## Seção com as opções do jogador: {"engate_assistido": bool}.
const SECAO_OPCOES := "opcoes"
## Seção com os montes despejados e as caçambas de entulho no chão:
## {"montes": MontesMundo.para_lista(), "cacambas": CacambasMundo.para_lista()}.
const SECAO_OBRAS := "obras"
## Seção com os contêineres do terminal: {"pilha": PorticoConteineres.para_lista()}.
## O que está na carreta fica na seção dela.
const SECAO_CONTEINERES := "conteineres"
const CARRETA_INICIAL := preload("res://veiculos/dados/carretas/cegonha.tres")

## Desligue para jogar (ou testar) sem rivais.
@export var com_rival := true
## Para testes: põe na prova todos os desafiantes dos encontros, sem precisar
## falar com eles antes.
@export var forcar_rivais := false
## Veículos que não são do jogador: a parada de caminhões e o tráfego na
## rodovia. Os testes que medem tempo desligam.
@export var com_veiculos_mundo := true
## Semente do sorteio dos veículos do mundo (0 = um sorteio a cada sessão).
@export var semente_mundo := 0

var recordes := Recordes.new()
var progresso: Dictionary = {}
## Carros do jogador, a personalização e a montagem de cada um.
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
## Carretas no mundo (de início, cada uma em Trecho.carretas_iniciais()).
var carretas: Array[Carreta] = []
## Os veículos do jogador deixados no mundo (estacionados ou na cegonha).
var frota: FrotaJogador
## Os veículos que não são do jogador e o tráfego da rodovia.
var mundo: VeiculosMundo
var trafego: Trafego
## Os montes que os caminhões despejaram.
var montes: MontesMundo
## As caçambas de entulho no chão.
var cacambas: CacambasMundo
## O chão molhado pelo caminhão-pipa.
var rastro: RastroMolhado


func _ready() -> void:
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
	carro.montagem = garagem.montagem_atual()
	carro.nome_piloto = "Você"
	add_child(carro)
	carro.global_transform = trecho.transform_largada()
	carro.definir_controlador(ControladorJogador.new())
	_montar_carretas()
	frota = FrotaJogador.new()
	frota.name = "Frota"
	frota.garagem = garagem
	frota.carro = carro
	frota.carretas = carretas
	add_child(frota)
	frota.carregar()
	carro.troca_pedida.connect(_on_troca_pedida)
	_montar_obras()
	if com_veiculos_mundo:
		_montar_mundo()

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
	frota.trocou.connect(camera.posicionar_atras)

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
	menu.desempenho_escolhido.connect(_on_desempenho_escolhido)
	menu.ajuste_escolhido.connect(_on_ajuste_escolhido)
	menu.fechado.connect(_on_garagem_fechada)

	if rivais.is_empty():
		Eventos.aviso.emit("Saia da garagem: a corrida até o mirante começa ao sair. À noite, o pessoal se encontra no posto do trevo (avenida ao norte).")
	else:
		Eventos.aviso.emit("O Dimas espera ao lado. Saia da garagem: a corrida começa ao sair.")


## Põe as carretas onde o save diz (ou no lugar inicial) e grava quando
## alguma engata, desengata ou mexe nas rampas.
func _montar_carretas() -> void:
	Carreta.engate_assistido = bool(Salvamento.ler(SECAO_OPCOES).get("engate_assistido", false))
	var lista: Array = Salvamento.ler(SECAO_CARRETAS).get("lista", [])
	# As que o save não tem (jogo novo, ou carreta que entrou depois) começam no
	# lugar delas, no fim da lista: a frota guarda o índice das outras.
	var iniciais := trecho.carretas_iniciais()
	for id: String in iniciais:
		if not lista.any(func(d: Dictionary) -> bool: return d.get("modelo", "") == id):
			var t: Transform3D = iniciais[id]
			lista.append({"modelo": id, "posicao": [t.origin.x, t.origin.y, t.origin.z], "angulo": t.basis.get_euler().y})
	var segundas: Array[int] = []
	for dados: Dictionary in lista:
		var caminho := "res://veiculos/dados/carretas/%s.tres" % str(dados.get("modelo", ""))
		if not ResourceLoader.exists(caminho):
			continue
		var c := Carreta.criar(load(caminho) as ModeloCarreta)
		add_child(c)
		c.restaurar(dados)
		if trecho.patio_cargas.na_vaga_antiga(c.modelo.id(), c.global_position):
			c.teleportar(iniciais[c.modelo.id()])
		carretas.append(c)
		segundas.append(int(dados.get("segunda", -1)))
	# Os bitrens deixados engatados, depois que todas estão no lugar.
	for i in carretas.size():
		if segundas[i] >= 0 and segundas[i] < carretas.size() and segundas[i] != i:
			carretas[segundas[i]].engatar_na_carreta(carretas[i], false)
	for c in carretas:
		c.estado_mudou.connect(_gravar_carretas)


func _gravar_carretas() -> void:
	var lista: Array = []
	for c in carretas:
		var dados := c.para_dicionario()
		if is_instance_valid(c.segunda):
			dados["segunda"] = carretas.find(c.segunda)
		lista.append(dados)
	Salvamento.gravar(SECAO_CARRETAS, {"lista": lista})


## Os pátios carregam o carro do jogador (ou a carreta dele), o que ele despeja
## vira monte, as caçambas de entulho ficam onde ele as larga (de início, no
## pátio) e os contêineres, na pilha do terminal ou na carreta.
func _montar_obras() -> void:
	trecho.patio_obras.carro = carro
	trecho.patio_cargas.carro = carro
	var portico := trecho.patio_cargas.portico
	portico.restaurar(Salvamento.ler(SECAO_CONTEINERES).get("pilha", portico.iniciais()))
	portico.mudou.connect(func() -> void: Salvamento.gravar(SECAO_CONTEINERES, {"pilha": portico.para_lista()}))
	montes = MontesMundo.new()
	montes.name = "Montes"
	montes.veiculos = func() -> Array: return [carro] + frota.veiculos
	add_child(montes)
	cacambas = CacambasMundo.new()
	cacambas.name = "Cacambas"
	add_child(cacambas)
	var salvo := Salvamento.ler(SECAO_OBRAS)
	montes.restaurar(salvo.get("montes", []))
	cacambas.restaurar(salvo.get("cacambas", trecho.patio_obras.cacambas_iniciais()))
	montes.mudou.connect(_gravar_obras)
	cacambas.mudou.connect(func() -> void:
		# As duas juntas: a caçamba pegada sai do chão e entra no caminhão.
		_gravar_obras()
		frota.gravar())
	carro.largou_cacamba.connect(cacambas.largar)
	carro.despejou.connect(montes.despejar)
	# Quem desceu no meio do despejo deixa o caminhão terminando.
	frota.despejou.connect(montes.despejar)
	# A água do caminhão-pipa molha o chão.
	rastro = RastroMolhado.new()
	rastro.name = "RastroMolhado"
	add_child(rastro)
	carro.despejou.connect(rastro.despejar)
	frota.despejou.connect(rastro.despejar)


func _gravar_obras() -> void:
	Salvamento.gravar(SECAO_OBRAS, {"montes": montes.para_lista(), "cacambas": cacambas.para_lista()})


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("menu_garagem"):
		abrir_garagem()
	elif event.is_action_pressed("reposicionar"):
		resgate.reposicionar()
	elif event.is_action_pressed("voltar_garagem"):
		voltar_garagem()
	elif event.is_action_pressed("farois"):
		var visual := carro.get_node("Visual") as CarroVisual
		var acesos := visual.alternar_farois()
		Eventos.aviso.emit("Faróis acesos" if acesos else "Faróis apagados")
	elif event.is_action_pressed("giroflex"):
		var visual_g := carro.get_node("Visual") as CarroVisual
		if visual_g.tem_giroflex():
			Eventos.aviso.emit("Giroflex ligado" if visual_g.alternar_giroflex() else "Giroflex desligado")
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


func voltar_garagem(avisar := true) -> void:
	carro.teleportar(trecho.transform_largada())
	# A garrafa de nitro enche na garagem (de graça por enquanto: a oficina
	# paga entra com o dinheiro).
	carro.encher_nitro()
	resgate.definir_ponto_seguro(trecho.transform_largada())
	corrida.reiniciar()
	painel.esconder()
	if avisar:
		Eventos.aviso.emit("Na garagem. M abre a garagem (carro, pintura e peças), H espera uma hora.")


## Abre o menu da garagem (carro, pintura e peças), parado na largada.
func abrir_garagem() -> void:
	if corrida.estado != GerenciadorCorrida.Estado.AGUARDANDO or absf(carro.velocidade_kmh()) >= 5.0:
		Eventos.aviso.emit("Só dá para mexer no carro parado na garagem (G para voltar).")
		return
	# Enquanto o menu está aberto, ninguém dirige: as setas mudam as opções.
	carro.definir_controlador(ControladorPiloto.new())
	camera.vitrine = true
	menu.abrir(garagem, PALETA)


func _on_carro_escolhido(indice: int) -> void:
	frota.guardar_implemento(carro)
	garagem.escolher(indice)
	# Se esse carro ficou no mundo (estacionado ou na cegonha), ele volta.
	frota.recolher(garagem.modelo_atual().id())
	carro.trocar_modelo(garagem.modelo_atual(), garagem.personalizacao_atual())
	carro.montar(garagem.montagem_atual())
	frota.devolver_implemento(carro)
	frota.gravar()
	# Outro carro, outra altura: recoloca na vaga para assentar a suspensão.
	carro.teleportar(trecho.transform_largada())


func _on_pintura_escolhida(cor: Color) -> void:
	garagem.pintar(cor)
	carro.personalizar(garagem.personalizacao_atual())


func _on_peca_escolhida(categoria: String, id_peca: String) -> void:
	garagem.instalar(categoria, id_peca)
	carro.personalizar(garagem.personalizacao_atual())


func _on_desempenho_escolhido(categoria: String, id_peca: String, id_marca: String) -> void:
	garagem.instalar_desempenho(categoria, id_peca, id_marca)
	carro.montar(garagem.montagem_atual())
	var nome_categoria: String = PecaDesempenho.NOMES_CATEGORIAS.get(categoria, categoria)
	var montagem := garagem.montagem_atual()
	if montagem.peca(categoria) == null:
		Eventos.aviso.emit("%s: de volta à peça de fábrica." % nome_categoria)
	else:
		Eventos.aviso.emit("%s: agora com %s (%s)." % [nome_categoria, montagem.peca(categoria).nome, montagem.marca(categoria).nome])


func _on_ajuste_escolhido(ajuste: String, valor: float) -> void:
	garagem.ajustar(ajuste, valor)
	carro.montar(garagem.montagem_atual())


func _on_garagem_fechada() -> void:
	if camera.modo == CameraPerseguicao.Modo.LIVRE:
		carro.definir_controlador(ControladorPiloto.new())
	else:
		carro.definir_controlador(ControladorJogador.new())
	camera.vitrine = false
	Eventos.aviso.emit("%s pronto. Saia da garagem para começar a corrida." % garagem.modelo_atual().nome_completo())


## A parada de caminhões (uma cegonha com carros dos outros, outra carreta
## qualquer e dois caminhões, sorteados pela frequência) e os caminhões na rodovia.
func _montar_mundo() -> void:
	mundo = VeiculosMundo.new()
	mundo.name = "VeiculosMundo"
	mundo.modelos = garagem.modelos
	mundo.modelos_carreta = ModeloCarreta.carregar_todos()
	if semente_mundo != 0:
		mundo.rng.seed = semente_mundo
	add_child(mundo)
	var vagas := trecho.vagas_parada()
	mundo.estacionar_carreta(CARRETA_INICIAL, vagas["carretas"][0], VeiculosMundo.CARROS_NA_CEGONHA)
	mundo.carregar_carreta(mundo.estacionar_carreta(mundo.sortear_carreta(), vagas["carretas"][1], 0, true), vagas["carretas"][1])
	for t: Transform3D in vagas["caminhoes"]:
		mundo.estacionar(mundo.sortear("caminhao"), t)
	trafego = Trafego.new()
	trafego.name = "Trafego"
	trafego.mundo = mundo
	trafego.faixas = trecho.faixas_rodovia()
	add_child(trafego)
	trafego.iniciar()


## Troca de veículo (F). Trocar no meio do sprint cancela a prova (ela
## começa de novo ao sair da garagem).
func _on_troca_pedida() -> void:
	# Depois do quadro de física: o carro pediu no meio do dele.
	_trocar_veiculo.call_deferred()


func _trocar_veiculo() -> void:
	var correndo := corrida.estado == GerenciadorCorrida.Estado.CORRENDO
	if frota.trocar() == "" and correndo:
		corrida.reiniciar()
		painel.esconder()
		Eventos.aviso.emit("Prova cancelada: você trocou de veículo.")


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
	c.montagem = piloto.montagem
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
	painel.mostrar(resultado, novo, EVENTO, recordes)
