class_name CarroVisual
extends Node3D
## Aparência do carro. Fica como filho do Carro e só lê o estado dele:
## posição e giro das rodas, direção e freio.
## Usa o modelo 3D do ModeloCarro (cena_modelo) quando existe; sem ele, desenha
## o carro com caixas. A física não muda em nenhum dos casos.
## Faróis escamoteáveis (nós escamoteavel_e e escamoteavel_d, com a origem na
## dobradiça) acompanham os faróis, automáticos pelo Relogio ou manuais.
## Peças de estilo da Personalizacao (aerofólio, aros, faróis, lanternas) são
## montadas sobre o modelo, como descrito em PecaVisual. Com o nitro ligado,
## sai uma chama azul da traseira.
## Giroflex: as superfícies de material giroflex_a e giroflex_b (as duas fases
## do pisca) acendem alternando enquanto giroflex_ligado (alternar_giroflex(),
## tecla J); só no visual.

## Nós das rodas no modelo 3D, na mesma ordem de Carro.posicoes.
const RODAS_MODELO := ["roda_de", "roda_dd", "roda_te", "roda_td"]
## Segundo eixo de trás dos caminhões 6x4 (opcional): nó -> roda da física que
## ele acompanha. A física tem um eixo só, no meio dos dois.
const RODAS_TANDEM := {"roda_te2": 2, "roda_td2": 3}
## Giro da hélice da máquina de frio (rad/s).
const GIRO_VENTOINHA := 25.0
## Material do modelo que recebe a cor do carro.
const MATERIAL_PINTURA := "pintura"
## Faróis escamoteáveis no modelo 3D (opcionais).
const ESCAMOTEAVEIS := ["escamoteavel_e", "escamoteavel_d"]
## Quanto o farol escamoteável gira para abrir, em graus (a frente sobe).
const ANGULO_ESCAMOTEAVEL := 80.0
## Velocidade de abertura, em graus por segundo.
const VELOCIDADE_ESCAMOTEAVEL := 150.0
## Faróis acesos no mesmo horário dos postes.
const HORA_ACENDER := 18.25
const HORA_APAGAR := 6.25

## Materiais que só brilham com os faróis acesos (além dos "lente_*" das peças).
const MATERIAIS_FAROL := ["farol", "neblina", "assinatura_clara"]
## As duas fases do giroflex: um material de cada acende por vez.
const MATERIAIS_GIROFLEX := ["giroflex_a", "giroflex_b"]
## Tempo de uma volta do pisca (as duas fases), em segundos.
const PERIODO_GIROFLEX := 0.6
## Brilho da fase acesa.
const BRILHO_GIROFLEX := 5.0

## -1 segue o relógio; 0 e 1 mantêm a escolha manual nesta sessão.
var farois_manuais := -1
var _farois: Array[SpotLight3D] = []
var _lentes: Array[StandardMaterial3D] = []
## Giroflex ligado (mantido ao remontar). Sem giroflex no modelo, não liga.
var giroflex_ligado := false
## Materiais de cada fase do giroflex (cópias, deste carro).
var _giroflex: Array[Array] = [[], []]
var _tempo_giroflex := 0.0

var _carro: Carro
var _pivos: Array[Node3D] = []  # pivô de esterço de cada roda
var _giros: Array[Node3D] = []  # nó que gira com a roda
## Roda da física que cada pivô acompanha (as quatro primeiras, na ordem) e
## quanto ele fica atrás dela, em metros (só no 6x4; nos outros, zero).
var _roda_fisica: Array[int] = []
var _recuos: Array[float] = []
var _luz_freio: StandardMaterial3D
var _escamoteaveis: Array[Node3D] = []
var _modelo_3d: Node3D
var _pintura_caixas: StandardMaterial3D
## Peças montadas agora (categoria -> id), para saber se é preciso remontar.
var _pecas_montadas: Dictionary = {}
## Nós do implemento no modelo 3D (ModeloBasculante): nome -> Node3D, e a
## posição de repouso dos que giram.
var _nos_implemento: Dictionary = {}
var _pistao_base := Transform3D.IDENTITY
## O material do monte agora, e o que cai da caçamba erguida (ou a água da
## barra do caminhão-pipa).
var _material_monte := ""
var _caindo: CPUParticles3D
## As portas e os paletes do baú de um caminhão (BauCaminhao), e a hélice da
## máquina de frio (null = não há), que gira enquanto o caminhão existe.
var _paletes: CargaPaletes
var _ventoinha: Node3D
## A caçamba de entulho em cima do caminhão (null = não há).
var _visual_cacamba: Node3D
## Chama do nitro, atrás do carro (aparece com o nitro ligado).
var _chama: Node3D


func _ready() -> void:
	_carro = get_parent() as Carro
	if _carro == null:
		push_error("CarroVisual precisa ser filho de um Carro.")
		return
	_carro.modelo_mudou.connect(_remontar)
	_carro.personalizacao_mudou.connect(_repintar)
	_montar()


## Desfaz tudo e monta de novo (o carro trocou de modelo).
func _remontar() -> void:
	for filho in get_children():
		remove_child(filho)
		filho.queue_free()
	_pivos.clear()
	_giros.clear()
	_roda_fisica.clear()
	_recuos.clear()
	_nos_implemento.clear()
	_visual_cacamba = null
	_paletes = null
	_ventoinha = null
	_escamoteaveis.clear()
	_farois.clear()
	_lentes.clear()
	_giroflex = [[], []]
	_modelo_3d = null
	_pintura_caixas = null
	_pecas_montadas = {}
	_chama = null
	_montar()
	if not tem_giroflex():
		giroflex_ligado = false


func _repintar() -> void:
	if _pecas_do_carro() != _pecas_montadas:
		_remontar()
		return
	var cor := _carro.cor_pintura()
	if _modelo_3d != null:
		_pintar(_modelo_3d, cor)
	elif _pintura_caixas != null:
		_pintura_caixas.albedo_color = cor


func _process(delta: float) -> void:
	if _carro == null:
		return
	for k in _pivos.size():
		var i := _roda_fisica[k]
		var local: Vector3 = _carro.posicoes[i] + Vector3.BACK * _recuos[k]
		var pivo := _pivos[k]
		pivo.position = local - Vector3.UP * (_carro.distancia_rodas[i] - _carro.raio_roda)
		if i < 2:
			pivo.rotation.y = -deg_to_rad(_carro.angulo_direcao)
		_giros[k].rotation.x = -_carro.giro_rodas[i]
	_mover_implemento(delta)
	if _ventoinha != null:
		_ventoinha.rotate_object_local(Vector3.BACK, GIRO_VENTOINHA * delta)
	# Luz projetada, brilho das lentes e tampas usam o mesmo estado.
	var acesos := farois_acesos()
	_luz_freio.emission_energy_multiplier = 4.0 if _carro.freando else (0.6 if acesos else 0.0)
	for luz in _farois:
		luz.visible = acesos
	for lente in _lentes:
		lente.emission_enabled = acesos
	_piscar_giroflex(delta)
	_chama.visible = _carro.nitro_ligado
	if _chama.visible:
		_chama.scale = Vector3(1.0, 1.0, randf_range(0.75, 1.25))
	if not _escamoteaveis.is_empty():
		var alvo := deg_to_rad(ANGULO_ESCAMOTEAVEL) if acesos else 0.0
		for farol in _escamoteaveis:
			farol.rotation.x = move_toward(farol.rotation.x, alvo, deg_to_rad(VELOCIDADE_ESCAMOTEAVEL) * delta)


## Inverte o estado atual e passa a respeitar a escolha do jogador.
func alternar_farois() -> bool:
	farois_manuais = 0 if farois_acesos() else 1
	return farois_acesos()


## Liga ou desliga o giroflex; devolve o estado (sempre falso sem giroflex).
func alternar_giroflex() -> bool:
	giroflex_ligado = tem_giroflex() and not giroflex_ligado
	return giroflex_ligado


func tem_giroflex() -> bool:
	return not (_giroflex[0].is_empty() and _giroflex[1].is_empty())


## Qual fase do giroflex está acesa agora (0 ou 1; -1 = apagado).
func fase_giroflex() -> int:
	if not giroflex_ligado:
		return -1
	return 0 if fmod(_tempo_giroflex, PERIODO_GIROFLEX) < PERIODO_GIROFLEX * 0.5 else 1


func _piscar_giroflex(delta: float) -> void:
	if not tem_giroflex():
		return
	_tempo_giroflex = _tempo_giroflex + delta if giroflex_ligado else 0.0
	var fase := fase_giroflex()
	for i in 2:
		for mat: StandardMaterial3D in _giroflex[i]:
			mat.emission_energy_multiplier = BRILHO_GIROFLEX if fase == i else 0.0


## Os carros sem escolha manual continuam acompanhando o relógio.
func farois_acesos() -> bool:
	return farois_manuais == 1 if farois_manuais >= 0 else Relogio.esta_entre(HORA_ACENDER, HORA_APAGAR)


func _montar() -> void:
	var m := _carro.modelo
	var cor := _carro.cor_pintura()
	var modelo_3d: Node3D = null
	if m != null and m.cena_modelo != null:
		modelo_3d = m.cena_modelo.instantiate() as Node3D
	if modelo_3d != null:
		_modelo_3d = modelo_3d
		modelo_3d.name = "Modelo"
		modelo_3d.position = Vector3(0, m.altura_modelo, 0)
		add_child(modelo_3d)
		_instalar_pecas(modelo_3d, m)
		_pintar(modelo_3d, cor)
		_preparar_lanternas(modelo_3d)
		_preparar_lentes(modelo_3d)
		_preparar_giroflex(modelo_3d)
		_preparar_implemento(modelo_3d)
		for nome: String in ESCAMOTEAVEIS:
			var farol := modelo_3d.find_child(nome, true, false) as Node3D
			if farol != null:
				_escamoteaveis.append(farol)
	else:
		_carroceria_caixas(cor)

	var altura_farol := 0.04 if modelo_3d != null else 0.1
	for lado: float in [-0.6, 0.6]:
		var luz := SpotLight3D.new()
		luz.position = Vector3(lado, altura_farol, -2.1)
		luz.spot_range = 60.0
		luz.spot_angle = 28.0
		luz.light_energy = 6.0
		luz.light_color = Color(1, 0.95, 0.85)
		luz.rotation_degrees = Vector3(-4, 0, 0)
		# De longe, a luz no chão quase não se vê e custa caro (no tráfego são
		# dezenas de faróis): some entre 90 e 120 m da câmera.
		luz.distance_fade_enabled = true
		luz.distance_fade_begin = 90.0
		luz.distance_fade_length = 30.0
		luz.visible = farois_acesos()
		add_child(luz)
		_farois.append(luz)

	_montar_chama(m if m != null else ModeloCarro.new())

	var tandem := modelo_3d != null and modelo_3d.find_child("roda_te2", true, false) != null
	for i in 4:
		_montar_roda(RODAS_MODELO[i], i, modelo_3d, tandem and i >= 2)
	if tandem:
		for nome: String in RODAS_TANDEM:
			_montar_roda(nome, RODAS_TANDEM[nome], modelo_3d, true)


## Pivô e giro de uma roda, com o nó do modelo 3D (ou uma roda de caixas).
## Com `recuada` (6x4), a roda fica onde o modelo a pôs ao longo do caminhão,
## à frente ou atrás do eixo da física.
func _montar_roda(nome: String, i: int, modelo_3d: Node3D, recuada: bool) -> void:
	var pivo := Node3D.new()
	add_child(pivo)
	var giro := Node3D.new()
	pivo.add_child(giro)
	_pivos.append(pivo)
	_giros.append(giro)
	_roda_fisica.append(i)
	var roda: Node3D = null
	if modelo_3d != null:
		roda = modelo_3d.find_child(nome, true, false) as Node3D
	var recuo := 0.0
	if roda != null:
		# A roda passa a seguir a suspensão e o esterço. O modelo põe as rodas
		# um pouco para dentro da posição da física (só no visual).
		var dx := roda.position.x - _carro.posicoes[i].x
		if recuada:
			recuo = roda.position.z - _carro.posicoes[i].z
		roda.get_parent().remove_child(roda)
		giro.add_child(roda)
		roda.transform = Transform3D(Basis.IDENTITY, Vector3(dx, 0, 0))
	else:
		_roda_caixas(giro)
	_recuos.append(recuo)
	pivo.position = _carro.posicoes[i] + Vector3.BACK * recuo


## Guarda os nós do implemento (a caçamba basculante) para mover depois.
func _preparar_implemento(modelo_3d: Node3D) -> void:
	for nome: String in ["cacamba", "tampa", "carga", "pistao", "pistao_topo",
			"braco", "cilindro", "haste", "corrente_f", "corrente_t", "patolas"]:
		var no := modelo_3d.find_child(nome, true, false) as Node3D
		if no != null:
			_nos_implemento[nome] = no
	if _nos_implemento.has("pistao"):
		_pistao_base = (_nos_implemento["pistao"] as Node3D).transform
	_material_monte = ""
	_caindo = null
	var b := _carro.implemento as Basculante
	if b != null:
		_caindo = MaterialCaindo.criar(Vector3(0.85, 0.05, 0.15), 0.55)
		_caindo.position = (b.dados as ModeloBasculante).ponto_despejo + Vector3(0, 0.35, -0.35)
		_caindo.direction = Vector3(0, -1, 0.6)
		add_child(_caindo)
	_ventoinha = modelo_3d.find_child("ventoinha", true, false) as Node3D
	var bau := _carro.implemento as BauCaminhao
	if bau != null:
		var mb := bau.dados as ModeloBauCaminhao
		_paletes = CargaPaletes.criar_para(modelo_3d, mb.lugares(), mb.abertura_portas, mb.traseira)
	var canhao := _carro.implemento as CanhaoAgua
	if canhao != null:
		# O jato sai do bico para a frente e cai no chão a `alcance` metros.
		var mc := canhao.dados as ModeloCanhao
		var jato := mc.jato(mc.bico.y - _carro.modelo.altura_modelo)
		var ang := deg_to_rad(mc.elevacao)
		_caindo = AguaCaindo.criar(Vector3(0.03, 0.03, 0.03), jato.y, Vector3(0, sin(ang), -cos(ang)), jato.x)
		_caindo.spread = 2.5
		_caindo.amount = 320
		_caindo.initial_velocity_min = jato.x * 0.93
		_caindo.initial_velocity_max = jato.x * 1.02
		_caindo.scale_amount_min = 1.4
		_caindo.scale_amount_max = 2.4
		_caindo.position = mc.bico
		add_child(_caindo)
	var pipa := _carro.implemento as Pipa
	if pipa != null and canhao == null:
		# A água sai dos bicos em leque, para baixo e para trás, da largura da barra.
		var mp := pipa.dados as ModeloPipa
		_caindo = AguaCaindo.criar(Vector3(mp.largura_barra * 0.42, 0.02, 0.04), 0.45, Vector3(0, -1, 0.9), 3.5)
		_caindo.position = mp.ponto_barra + Vector3(0, -0.06, 0.12)
		add_child(_caindo)


func _mover_implemento(delta: float) -> void:
	if _carro.implemento is BauCaminhao:
		var bau := _carro.implemento as BauCaminhao
		if _paletes != null:
			_paletes.atualizar(delta, bau.portas_abertas, false, bau.cheias(), bau.na_doca and bau.portas_abertas)
	elif _carro.implemento is Poliguindaste:
		_mover_bracos(_carro.implemento as Poliguindaste)
	elif _carro.implemento is Pipa:
		if _caindo != null:
			_caindo.emitting = (_carro.implemento as Pipa).aspergindo
	else:
		_mover_cacamba()


## Os braços no ângulo deles, o cilindro esticado até o olhal, as correntes na
## ponta (abertas quando presas na caçamba), as sapatas e a caçamba de entulho.
func _mover_bracos(g: Poliguindaste) -> void:
	if _visual_cacamba != null and not g.tem:
		_visual_cacamba.queue_free()
		_visual_cacamba = null
	elif _visual_cacamba == null and g.tem:
		_visual_cacamba = CacambaEntulho.visual(g.entulho)
		add_child(_visual_cacamba)
	if _visual_cacamba != null:
		_visual_cacamba.transform = g.transform_cacamba()
		CacambaEntulho.acertar_visual(_visual_cacamba, g.entulho)
	if not _nos_implemento.has("braco") or not _nos_implemento.has("haste"):
		return
	var m := g.dados as ModeloPoliguindaste
	var braco := _nos_implemento["braco"] as Node3D
	var giro := Basis(Vector3.RIGHT, deg_to_rad(g.angulo))
	braco.basis = giro
	var cilindro := _nos_implemento["cilindro"] as Node3D
	var haste := _nos_implemento["haste"] as Node3D
	var eixo := braco.position + giro * Vector3(0, m.olhal, 0) - cilindro.position
	var base := Basis(Vector3.RIGHT, atan2(eixo.z, eixo.y))
	cilindro.basis = base
	haste.basis = base * Basis.from_scale(Vector3(1, eixo.length(), 1))
	var abre := 1.0 if g.tem else smoothstep(m.angulo_chao - 12.0, m.angulo_chao, g.angulo)
	for nome: String in ["corrente_f", "corrente_t"]:
		var corrente := _nos_implemento[nome] as Node3D
		corrente.position = braco.position + giro * Vector3(0, m.comprimento, 0)
		corrente.rotation.x = deg_to_rad(m.angulo_corrente) * abre * (1.0 if nome == "corrente_f" else -1.0)
	(_nos_implemento["patolas"] as Node3D).position.y = -m.curso_patolas * g.patolas


## A caçamba no ângulo dela, a tampa pendurada (fica em pé enquanto a caçamba
## sobe), o monte de carga na altura do enchimento e o pistão esticado.
func _mover_cacamba() -> void:
	var b := _carro.implemento as Basculante
	if b == null or not _nos_implemento.has("cacamba"):
		return
	var cacamba := _nos_implemento["cacamba"] as Node3D
	cacamba.rotation.x = deg_to_rad(b.angulo)
	if _nos_implemento.has("tampa"):
		(_nos_implemento["tampa"] as Node3D).rotation.x = -deg_to_rad(b.angulo)
	if _nos_implemento.has("carga"):
		var monte := _nos_implemento["carga"] as Node3D
		monte.visible = b.enchimento() > 0.01
		monte.scale = (b.dados as ModeloBasculante).escala_monte(b.enchimento())
		if b.material != "" and b.material != _material_monte:
			_material_monte = b.material
			var dele := MaterialCarga.buscar(b.material)
			if dele != null:
				(monte as MeshInstance3D).material_override = dele.superficie(0.9)
				if _caindo != null:
					_caindo.color = dele.cor
	if _caindo != null:
		_caindo.emitting = b.despejando
	if _nos_implemento.has("pistao") and _nos_implemento.has("pistao_topo"):
		var pistao := _nos_implemento["pistao"] as Node3D
		var topo := cacamba.transform * (_nos_implemento["pistao_topo"] as Node3D).position
		var eixo := topo - _pistao_base.origin
		var y := eixo.normalized()
		var x := Vector3.RIGHT
		pistao.transform = Transform3D(Basis(x, y * eixo.length(), x.cross(y)), _pistao_base.origin)


## A chama do nitro: um cone azul que sai da traseira, embaixo, do lado
## esquerdo (onde costuma ficar o escape), e uma luz.
func _montar_chama(m: ModeloCarro) -> void:
	_chama = Node3D.new()
	_chama.name = "ChamaNitro"
	var traseira := m.posicao_carroceria.z + m.tamanho_carroceria.z * 0.5
	_chama.position = Vector3(-m.tamanho_carroceria.x * 0.25,
		m.posicao_carroceria.y - m.tamanho_carroceria.y * 0.3, traseira + 0.05)
	_chama.visible = false
	add_child(_chama)
	var cone := CylinderMesh.new()
	cone.top_radius = 0.01
	cone.bottom_radius = 0.1
	cone.height = 0.8
	cone.radial_segments = 10
	cone.rings = 1
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.albedo_color = Color(0.45, 0.7, 1.0, 0.85)
	cone.material = mat
	var malha := MeshInstance3D.new()
	malha.mesh = cone
	malha.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# O cilindro fica em pé (eixo Y); deitado, a ponta fina aponta para trás.
	malha.rotation_degrees = Vector3(90, 0, 0)
	malha.position = Vector3(0, 0, cone.height * 0.5)
	_chama.add_child(malha)
	var luz := OmniLight3D.new()
	luz.light_color = Color(0.5, 0.75, 1.0)
	luz.light_energy = 2.0
	luz.omni_range = 3.0
	luz.position = Vector3(0, 0, 0.3)
	_chama.add_child(luz)


func _pecas_do_carro() -> Dictionary:
	return _carro.personalizacao.pecas if _carro.personalizacao != null else {}


## Monta as peças de estilo da personalização sobre o modelo 3D.
func _instalar_pecas(modelo_3d: Node3D, m: ModeloCarro) -> void:
	_pecas_montadas = _pecas_do_carro().duplicate()
	var catalogo := PecaVisual.todas()
	for categoria: String in _pecas_montadas:
		var peca := PecaVisual.buscar(catalogo, categoria, str(_pecas_montadas[categoria]))
		if peca == null or peca.cena == null or not peca.serve_em(m):
			continue
		match categoria:
			"aros":
				_instalar_aros(modelo_3d, peca, m.deslocamento_aro, m.raio_roda / Carro.RAIO_RODA)
			"lanternas":
				# A peça traz a sua própria malha "lanternas"; a de fábrica sai.
				var original := modelo_3d.find_child("lanternas", true, false)
				if original != null:
					original.get_parent().remove_child(original)
					original.free()
				modelo_3d.add_child(peca.cena.instantiate())
			"farois":
				# Faróis fixos: a peça cobre os de fábrica, que saem (como as
				# lanternas), para a lente de fábrica poder acompanhar a lataria
				# sem aparecer na frente da peça. Os escamoteáveis não têm a
				# malha "farois": a lente de fábrica fica na tampa.
				var de_fabrica := modelo_3d.find_child("farois", true, false)
				if de_fabrica != null:
					de_fabrica.get_parent().remove_child(de_fabrica)
					de_fabrica.free()
				var conjunto := peca.cena.instantiate() as Node3D
				modelo_3d.add_child(conjunto)
				# Com faróis escamoteáveis, cada lente vai para dentro da sua tampa.
				for lado: String in ["e", "d"]:
					var lente := conjunto.find_child("lente_" + lado, true, false) as Node3D
					var tampa := modelo_3d.find_child("escamoteavel_" + lado, true, false) as Node3D
					if lente != null and tampa != null:
						lente.get_parent().remove_child(lente)
						tampa.add_child(lente)
						lente.transform = Transform3D.IDENTITY
			_:
				modelo_3d.add_child(peca.cena.instantiate())


## Um aro em cada roda, para fora da face de fábrica; girado nas da esquerda.
## Os aros são feitos para a roda padrão e crescem na proporção do raio.
func _instalar_aros(modelo_3d: Node3D, peca: PecaVisual, deslocamento: float, escala: float) -> void:
	for nome: String in RODAS_MODELO + RODAS_TANDEM.keys():
		var roda := modelo_3d.find_child(nome, true, false) as Node3D
		if roda == null:
			continue
		var aro := peca.cena.instantiate() as Node3D
		var esquerda := nome.trim_suffix("2").ends_with("e")
		aro.position = Vector3(-deslocamento if esquerda else deslocamento, 0, 0)
		if esquerda:
			aro.rotation_degrees = Vector3(0, 180, 0)
		aro.scale = Vector3.ONE * escala
		roda.add_child(aro)


## Troca a cor do material "pintura" por uma cópia com a cor do carro.
func _pintar(raiz: Node, cor: Color) -> void:
	pintar_modelo(raiz, cor)


## Pinta as superfícies de material "pintura" de um modelo 3D de carro (com
## cópias do material, para não pintar os outros carros). Também usado pelo
## VeiculoSimples.
static func pintar_modelo(raiz: Node, cor: Color) -> void:
	for no in raiz.find_children("*", "MeshInstance3D", true, false):
		var mi := no as MeshInstance3D
		for s in mi.get_surface_override_material_count():
			var mat := mi.get_active_material(s) as StandardMaterial3D
			if mat != null and mat.resource_name == MATERIAL_PINTURA:
				var nova := mat.duplicate() as StandardMaterial3D
				nova.albedo_color = cor
				mi.set_surface_override_material(s, nova)


# Duplica apenas materiais dos faróis para não alterar outros carros.
func _preparar_lentes(raiz: Node) -> void:
	for no in raiz.find_children("*", "MeshInstance3D", true, false):
		var malha := no as MeshInstance3D
		for i in malha.get_surface_override_material_count():
			var material := malha.get_active_material(i) as StandardMaterial3D
			if material != null and (material.resource_name in MATERIAIS_FAROL or material.resource_name.begins_with("lente_")):
				var lente := material.duplicate() as StandardMaterial3D
				lente.emission_enabled = farois_acesos()
				malha.set_surface_override_material(i, lente)
				_lentes.append(lente)


# Duplica os materiais do giroflex (cada carro pisca por si) e os deixa
# prontos para brilhar na própria cor.
func _preparar_giroflex(raiz: Node) -> void:
	for no in raiz.find_children("*", "MeshInstance3D", true, false):
		var malha := no as MeshInstance3D
		for i in malha.get_surface_override_material_count():
			var material := malha.get_active_material(i) as StandardMaterial3D
			if material == null or not (material.resource_name in MATERIAIS_GIROFLEX):
				continue
			var luz := material.duplicate() as StandardMaterial3D
			luz.emission_enabled = true
			luz.emission = material.albedo_color
			luz.emission_energy_multiplier = 0.0
			malha.set_surface_override_material(i, luz)
			_giroflex[MATERIAIS_GIROFLEX.find(material.resource_name)].append(luz)


func _preparar_lanternas(raiz: Node) -> void:
	var lanternas := raiz.find_child("lanternas", true, false) as MeshInstance3D
	if lanternas == null:
		_luz_freio = StandardMaterial3D.new()
		return
	var base := lanternas.get_active_material(0) as StandardMaterial3D
	_luz_freio = base.duplicate() if base != null else StandardMaterial3D.new()
	_luz_freio.emission_enabled = true
	_luz_freio.emission = Color(1, 0.12, 0.08)
	lanternas.material_override = _luz_freio


func _carroceria_caixas(cor: Color) -> void:
	var pintura := StandardMaterial3D.new()
	_pintura_caixas = pintura
	pintura.albedo_color = cor
	pintura.metallic = 0.4
	pintura.roughness = 0.35
	_caixa(Vector3(1.75, 0.5, 4.1), Vector3(0, 0.05, 0), pintura)
	var vidro := StandardMaterial3D.new()
	vidro.albedo_color = Color(0.08, 0.1, 0.14)
	vidro.roughness = 0.1
	vidro.metallic = 0.6
	_caixa(Vector3(1.45, 0.45, 1.9), Vector3(0, 0.5, 0.25), vidro)

	var farol := StandardMaterial3D.new()
	farol.albedo_color = Color(1, 0.95, 0.8)
	farol.emission_enabled = farois_acesos()
	_lentes.append(farol)
	farol.emission = Color(1, 0.95, 0.8)
	farol.emission_energy_multiplier = 3.0
	_caixa(Vector3(0.35, 0.12, 0.05), Vector3(-0.6, 0.1, -2.06), farol)
	_caixa(Vector3(0.35, 0.12, 0.05), Vector3(0.6, 0.1, -2.06), farol)
	_luz_freio = StandardMaterial3D.new()
	_luz_freio.albedo_color = Color(0.5, 0.02, 0.02)
	_luz_freio.emission_enabled = true
	_luz_freio.emission = Color(1, 0.05, 0.05)
	_luz_freio.emission_energy_multiplier = 0.6
	_caixa(Vector3(0.4, 0.12, 0.05), Vector3(-0.6, 0.12, 2.06), _luz_freio)
	_caixa(Vector3(0.4, 0.12, 0.05), Vector3(0.6, 0.12, 2.06), _luz_freio)


func _roda_caixas(giro: Node3D) -> void:
	var borracha := StandardMaterial3D.new()
	borracha.albedo_color = Color(0.06, 0.06, 0.06)
	var aro := StandardMaterial3D.new()
	aro.albedo_color = Color(0.75, 0.75, 0.78)
	aro.metallic = 0.8
	var pneu := MeshInstance3D.new()
	var cil := CylinderMesh.new()
	cil.top_radius = _carro.raio_roda
	cil.bottom_radius = _carro.raio_roda
	cil.height = 0.26
	pneu.mesh = cil
	pneu.material_override = borracha
	pneu.rotation_degrees = Vector3(0, 0, 90)
	giro.add_child(pneu)
	var raio := MeshInstance3D.new()
	var bx := BoxMesh.new()
	bx.size = Vector3(0.27, 0.5, 0.08)
	raio.mesh = bx
	raio.material_override = aro
	giro.add_child(raio)


func _caixa(tamanho: Vector3, pos: Vector3, mat: Material) -> void:
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = tamanho
	m.mesh = b
	m.position = pos
	m.material_override = mat
	add_child(m)
