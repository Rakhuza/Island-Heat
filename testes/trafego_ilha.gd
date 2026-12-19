extends Node
## Teste do tráfego da ilha: a rede de navegação liga as vias e os viadutos
## em cruzamentos, a rodovia tem mão (cada linha num sentido, combinando com
## a vizinha); o tráfego comum (simulação básica) roda pelas vias em volta do
## jogador, guardando distância, e os corredores (simulação completa) andam
## mais rápido, na pista, sem capotar. Mede o custo por quadro e os picos.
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
	var trafego: TrafegoComum = passeio.trafego
	var corredores: CorredoresIlha = passeio.corredores
	_conferir(trafego.veiculos.size() == passeio.QUANTIDADE_TRAFEGO, "%d carros no tráfego comum" % trafego.veiculos.size())
	_conferir(corredores.veiculos.size() == passeio.QUANTIDADE_CORREDORES, "%d corredores" % corredores.veiculos.size())
	for v in trafego.veiculos:
		_conferir(not v.modelo.eh_caminhao(), "no tráfego comum, só carros (%s)" % v.modelo.id())
	for c in corredores.veiculos:
		_conferir(c.modelo.potencia >= CorredoresIlha.POTENCIA_MIN, "corredor esportivo (%s, %.0f cv)" % [c.modelo.id(), c.modelo.potencia])
	var todos: Array[Node3D] = []
	todos.append_array(trafego.veiculos)
	todos.append_array(corredores.veiculos)
	for v in todos:
		_andado[v] = 0.0
		_anterior[v] = v.global_position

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
	var quadros_ms := PackedFloat32Array()
	var ultimo_us := Time.get_ticks_usec()
	var encostados := 0
	var amostras_comum := 0
	var t := 0.0
	var proxima := AMOSTRA_S
	while t < TEMPO_S:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		maior_com_fisica = maxi(maior_com_fisica, corredores.com_fisica)
		var agora_us := Time.get_ticks_usec()
		quadros_ms.append((agora_us - ultimo_us) / 1000.0)
		ultimo_us = agora_us
		for v in todos:
			var passo: float = v.global_position.distance_to(_anterior[v])
			if passo < 5.0: # sem contar quem voltou a nascer
				_andado[v] = float(_andado[v]) + passo
			_anterior[v] = v.global_position
		if t >= proxima:
			proxima += AMOSTRA_S
			for c in corredores.veiculos:
				if not c.freeze and absf(c.velocidade_kmh()) > 5.0:
					_amostras += 1
					if c.piso_atual == Pisos.GRAMA or c.rodas_no_chao < 2:
						_fora += 1
				if c.global_basis.y.dot(Vector3.UP) < 0.3:
					_capotados += 1
			# Dois carros do tráfego comum um dentro do outro (andando na mesma faixa).
			for a in trafego.veiculos.size():
				amostras_comum += 1
				for b in range(a + 1, trafego.veiculos.size()):
					if trafego.veiculos[a].global_position.distance_to(trafego.veiculos[b].global_position) < 2.5:
						encostados += 1

	print("%.2f ms de processamento por quadro de física (sem desenhar)" % (float(Time.get_ticks_msec() - inicio_ms) / (TEMPO_S * Engine.physics_ticks_per_second)))
	quadros_ms.sort()
	var picos := 0
	for q in quadros_ms:
		if q > 8.0:
			picos += 1
	print("quadro de física: mediana %.2f ms, 99%% %.2f ms, pior %.1f ms, %d acima de 8 ms" % [quadros_ms[quadros_ms.size() / 2],
			quadros_ms[int(quadros_ms.size() * 0.99)], quadros_ms[quadros_ms.size() - 1], picos])
	_conferir(maior_com_fisica <= corredores.veiculos.size(), "corredores com física: no máximo %d" % maior_com_fisica)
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
	var total_corr := 0.0
	for c in corredores.veiculos:
		total_corr += float(_andado[c])
	var media_corr := total_corr / maxi(corredores.veiculos.size(), 1) / TEMPO_S * 3.6
	print("comum: média %.1f km/h, %d de %d andaram mais de 150 m, %d reciclados, %d encostados em %d amostras; corredores: média %.1f km/h, %d reciclados %s, %d de %d amostras fora da pista, %d capotados"
			% [media_kmh, andaram, trafego.veiculos.size(), trafego.reciclados, encostados, amostras_comum,
			media_corr, corredores.reciclados, corredores.motivos, _fora, _amostras, _capotados])
	_conferir(andaram >= trafego.veiculos.size() * 0.75, "o tráfego comum roda (%d de %d)" % [andaram, trafego.veiculos.size()])
	print("batidas no tráfego comum: %d, retomadas: %d" % [trafego.batidas, trafego.retomadas])
	_conferir(media_kmh > 20.0, "velocidade média do tráfego comum %.1f km/h" % media_kmh)
	_conferir(encostados <= amostras_comum / 50, "o tráfego comum guarda distância (%d encostados)" % encostados)
	# Os corredores ainda não ultrapassam: no meio do tráfego, andam no ritmo dele.
	_conferir(media_corr > 25.0, "corredores andando (%.1f km/h)" % media_corr)
	_conferir(_fora <= _amostras / 10, "corredores na pista (%d de %d amostras fora)" % [_fora, _amostras])
	_conferir(_capotados <= 2, "corredores sem capotar (%d)" % _capotados)
	if falhas == 0:
		print("TRAFEGO ILHA OK")
	get_tree().quit(0 if falhas == 0 else 1)


func _conferir(ok: bool, o_que: String) -> void:
	if ok:
		print("ok     ", o_que)
	else:
		print("FALHA  ", o_que)
		falhas += 1
