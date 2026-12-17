extends Node
## Teste do tráfego da ilha: a rede de navegação liga as vias e os viadutos
## em cruzamentos, a rodovia tem mão (cada linha num sentido, combinando com
## a vizinha) e os carros dos outros nascem em volta do jogador e rodam pelas
## vias, na pista, sem capotar, escolhendo caminhos nos cruzamentos.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/trafego_ilha.tscn

const TEMPO_S := 45.0
const AMOSTRA_S := 0.5


## Segura o carro do jogador parado (freio de mão).
class Parado extends ControladorPiloto:
	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.freio_de_mao = true


var passeio: Node
var falhas := 0
var _andado := {}
var _anterior := {}
var _cruzamentos := {}
var _amostras := 0
var _fora := 0
var _capotados := 0


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	passeio = load("res://passeio_ilha.tscn").instantiate()
	passeio.semente_trafego = 11
	add_child(passeio)
	await passeio.pronto
	passeio.carro.definir_controlador(Parado.new())
	var rede: RedeVias = passeio.rede
	var ilha: Ilha = passeio.ilha
	var trafego: TrafegoIlha = passeio.trafego

	_conferir(rede.quantidade_arestas == ilha.vias.quantidade + ilha.viadutos.quantidade, "%d arestas (vias e tabuleiros)" % rede.quantidade_arestas)
	_conferir(rede.quantidade_nos > 500, "%d cruzamentos e pontas" % rede.quantidade_nos)
	var rodovias := 0
	var com_mao := 0
	for i in rede.quantidade_arestas:
		if rede.tipo(i) in ["rodovia", "tabuleiro"]:
			rodovias += 1
			if rede.sentidos(i).size() == 1:
				com_mao += 1
	_conferir(com_mao > rodovias * 0.8, "rodovia com mão: %d de %d trechos" % [com_mao, rodovias])
	var desencontradas := rede.maos_desencontradas()
	_conferir(desencontradas <= rodovias / 20, "mão da rodovia combinando entre trechos (%d desencontrados)" % desencontradas)
	_conferir(trafego.veiculos.size() == passeio.QUANTIDADE_TRAFEGO, "%d carros no tráfego" % trafego.veiculos.size())
	for v in trafego.veiculos:
		_conferir(not v.modelo.eh_caminhao(), "no tráfego da ilha, só carros (%s)" % v.modelo.id())
		_andado[v] = 0.0
		_anterior[v] = v.global_position
		_cruzamentos[v] = 0

	# Os populares (muito comuns) se repetem; os raros quase não aparecem.
	var por_modelo := {}
	var comuns := 0
	for v in trafego.veiculos:
		por_modelo[v.modelo.id()] = int(por_modelo.get(v.modelo.id(), 0)) + 1
		if v.modelo.frequencia == Frequencia.Nivel.MUITO_COMUM:
			comuns += 1
	var repetido: int = por_modelo.values().max() if not por_modelo.is_empty() else 0
	_conferir(comuns >= trafego.veiculos.size() / 4, "muito comuns no tráfego: %d de %d" % [comuns, trafego.veiculos.size()])
	_conferir(repetido >= 3, "modelos repetidos (o mais visto aparece %d vezes; %d modelos diferentes)" % [repetido, por_modelo.size()])

	var inicio_ms := Time.get_ticks_msec()
	var maior_com_fisica := 0
	var t := 0.0
	var proxima := AMOSTRA_S
	while t < TEMPO_S:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		maior_com_fisica = maxi(maior_com_fisica, trafego.com_fisica)
		for v in trafego.veiculos:
			var passo: float = v.global_position.distance_to(_anterior[v])
			if passo < 5.0: # sem contar quem voltou a nascer
				_andado[v] = float(_andado[v]) + passo
			_anterior[v] = v.global_position
		if t >= proxima:
			proxima += AMOSTRA_S
			for v in trafego.veiculos:
				# Sem física (longe), o carro não lê o piso: vale a física de perto.
				if not v.freeze and absf(v.velocidade_kmh()) > 5.0:
					_amostras += 1
					if v.piso_atual == Pisos.GRAMA or v.rodas_no_chao < 2:
						_fora += 1
				if v.global_basis.y.dot(Vector3.UP) < 0.3:
					_capotados += 1

	print("%.1f ms de processamento por quadro de física (sem desenhar)" % (float(Time.get_ticks_msec() - inicio_ms) / (TEMPO_S * Engine.physics_ticks_per_second)))
	_conferir(maior_com_fisica < trafego.veiculos.size() / 2, "física completa só nos de perto (no máximo %d de %d)" % [maior_com_fisica, trafego.veiculos.size()])
	var perto := 0
	for v in trafego.veiculos:
		if v.global_position.distance_to(passeio.carro.global_position) < 300.0:
			perto += 1
	_conferir(perto >= trafego.veiculos.size() * 2 / 5, "tráfego perto do jogador: %d a menos de 300 m" % perto)
	var andaram := 0
	var total := 0.0
	for v in trafego.veiculos:
		total += float(_andado[v])
		if float(_andado[v]) > 150.0:
			andaram += 1
	var media_kmh := total / trafego.veiculos.size() / TEMPO_S * 3.6
	print("média %.1f km/h, %d de %d andaram mais de 150 m, %d reciclados %s, %d de %d amostras fora da pista, %d capotados"
			% [media_kmh, andaram, trafego.veiculos.size(), trafego.reciclados, trafego.motivos, _fora, _amostras, _capotados])
	_conferir(andaram >= trafego.veiculos.size() * 0.75, "os carros rodam (%d de %d)" % [andaram, trafego.veiculos.size()])
	_conferir(media_kmh > 20.0, "velocidade média %.1f km/h" % media_kmh)
	_conferir(_fora <= _amostras / 10, "na pista (%d de %d amostras fora)" % [_fora, _amostras])
	_conferir(_capotados <= _amostras / 50, "sem capotar (%d)" % _capotados)
	if falhas == 0:
		print("TRAFEGO ILHA OK")
	get_tree().quit(0 if falhas == 0 else 1)


func _conferir(ok: bool, o_que: String) -> void:
	if ok:
		print("ok     ", o_que)
	else:
		print("FALHA  ", o_que)
		falhas += 1
