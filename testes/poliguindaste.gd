extends Node3D
## Teste do Imbuia Angico e da caçamba de entulho (docs/caminhoes.md), no jogo
## inteiro: o pátio começa com três caçambas; no realista, o caminhão só pega a
## que está sob os braços e alinhada, e diz o que falta; a caçamba sai do chão,
## passa sobre o caminhão sem empiná-lo e vira carga; ele anda com ela, a larga
## em outro lugar e não a larga contra uma parede; no assistido, ela se alinha;
## no meio da manobra não se troca de veículo, e voltar à garagem a desfaz; a
## caçamba segue o caminhão na troca de veículo, na garagem e ao reabrir o
## jogo, sem sumir nem se duplicar.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/poliguindaste.tscn


class PilotoTeste extends ControladorPiloto:
	var acelerar := 0.0
	var frear := 0.0
	var mexer := false

	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.acelerar = acelerar
		comando.frear = frear
		comando.rampas = mexer


const MANOBRA := 15.0

var _main: Node
var _piloto: PilotoTeste
var _falhas: Array[String] = []
var _medidas: Array[String] = []
var _avisos: Array[String] = []
var _pior_prumo := 1.0
var _tempo := 0.0


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	Eventos.aviso.connect(func(texto: String) -> void: _avisos.append(texto))
	await _rodar()
	Carreta.engate_assistido = false
	if _falhas.is_empty():
		print("POLIGUINDASTE OK (%s)" % "; ".join(_medidas))
	else:
		for f in _falhas:
			print("FALHA: ", f)
		print("medidas: ", "; ".join(_medidas))
		print("avisos: ", "; ".join(_avisos))
	get_tree().quit(0 if _falhas.is_empty() else 1)


func _abrir() -> void:
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	_main.com_rival = false
	_main.com_veiculos_mundo = false
	add_child(_main)
	_piloto = PilotoTeste.new()
	_main.carro.definir_controlador(_piloto)
	await _quadros(30)


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _apertar() -> String:
	await _quadros(2)
	_piloto.mexer = true
	await _quadros(2)
	_piloto.mexer = false
	return _avisos[-1] if not _avisos.is_empty() else ""


func _guindaste() -> Poliguindaste:
	return _main.carro.implemento as Poliguindaste


## Espera a manobra acabar, guardando o pior prumo e o tempo.
func _manobra() -> void:
	_pior_prumo = 1.0
	_tempo = 0.0
	while _guindaste().ocupado() and _tempo < MANOBRA:
		await get_tree().physics_frame
		_tempo += 1.0 / 120.0
		_pior_prumo = minf(_pior_prumo, _main.carro.global_basis.y.y)


## Põe o caminhão de costas para a caçamba, com ela fora do lugar por `fora`
## (para a direita dele, para trás) e torto em `graus`.
func _atras(c: CacambaEntulho, fora := Vector2.ZERO, graus := 0.0) -> void:
	var m := _guindaste().dados as ModeloPoliguindaste
	var base := c.global_basis.orthonormalized() * Basis(Vector3.UP, PI + deg_to_rad(graus))
	var fundo := m.fundo_cacamba(m.angulo_chao)
	var lugar := c.global_position - base * Vector3(fundo.x + fora.x, 0, fundo.z + fora.y)
	_main.carro.teleportar(Transform3D(base, lugar + Vector3(0, 0.85, 0)))
	await _quadros(150)


func _rodar() -> void:
	Salvamento.gravar("opcoes", {"engate_assistido": false})
	await _abrir()
	var carro: Carro = _main.carro
	_main._on_carro_escolhido(_main.garagem.indice_de("imbuia_angico"))
	await _quadros(60)
	var mundo: CacambasMundo = _main.cacambas
	var g := _guindaste()
	var vazio := carro.mass
	_conferir(mundo.cacambas.size() == 3 and not g.tem, "o pátio começa com três caçambas e o caminhão, vazio")
	_conferir((await _apertar()).begins_with("Nenhuma caçamba"), "longe de tudo, não há o que pegar")

	# Realista: o aviso diz o que falta.
	var cheia: CacambaEntulho = mundo.cacambas[2]
	await _atras(cheia, Vector2(0, 2.0))
	_conferir((await _apertar()).contains("falta 2,0 m"), "longe, diz quanto falta (%s)" % _avisos[-1])
	await _atras(cheia, Vector2(0.6, 0))
	_conferir((await _apertar()).contains("para a direita"), "fora do centro, diz o lado (%s)" % _avisos[-1])
	await _atras(cheia, Vector2.ZERO, 20.0)
	_conferir((await _apertar()).begins_with("Alinhe"), "torto, pede para alinhar")
	_conferir(not g.ocupado() and mundo.cacambas.size() == 3, "recusado, nada se mexe")

	# Pega a cheia, um pouco fora do centro.
	await _atras(cheia, Vector2(0.2, 0.25), 5.0)
	var parado_em := carro.global_position
	await _apertar()
	_conferir(g.ocupado() and cheia.freeze, "alinhado, a manobra começa")
	_conferir(_main.frota.trocar().begins_with("Espere"), "no meio da manobra, não troca de veículo")
	_piloto.acelerar = 1.0
	await _manobra()
	_piloto.acelerar = 0.0
	_medidas.append("pega em %.1f s" % _tempo)
	_conferir(g.tem and is_equal_approx(g.entulho, 5500.0) and mundo.cacambas.size() == 2, "a caçamba cheia está no caminhão")
	_conferir(_tempo > 9.0 and _tempo < MANOBRA, "a manobra leva uns 12 s (%.1f)" % _tempo)
	_conferir(_pior_prumo > 0.995, "o caminhão não empina (%.4f)" % _pior_prumo)
	_conferir(carro.global_position.distance_to(parado_em) < 0.25, "as sapatas seguram o caminhão, mesmo acelerando (%.2f m)" % carro.global_position.distance_to(parado_em))
	_conferir(is_equal_approx(carro.mass, vazio + 6000.0), "o caminhão pesa 6 t a mais")
	_conferir(carro.rodas_no_chao == 4, "as quatro rodas no chão")
	_conferir((_main.hud._carga() as String).contains("5,5 t de entulho"), "o painel mostra a carga")
	_conferir(_main.carro.get_node("Visual").find_child("VisualCacamba", true, false) != null, "a caçamba aparece em cima")

	# Anda com ela e larga no meio do pátio.
	_piloto.acelerar = 1.0
	await _quadros(120 * 4)
	_piloto.acelerar = 0.0
	_conferir(carro.velocidade_kmh() > 10.0, "anda carregado (%.0f km/h)" % carro.velocidade_kmh())
	_conferir((await _apertar()).begins_with("Pare"), "andando, os braços não mexem")
	_piloto.frear = 1.0
	while carro.velocidade_kmh() > 1.0:
		await get_tree().physics_frame
	_piloto.frear = 0.0
	await _quadros(60)
	await _apertar()
	await _manobra()
	_conferir(_pior_prumo > 0.995, "largando, não empina (%.4f)" % _pior_prumo)
	_conferir(not g.tem and mundo.cacambas.size() == 3 and is_equal_approx(carro.mass, vazio), "larga a caçamba e volta a pesar o de antes")
	var largada: CacambaEntulho = mundo.cacambas[-1]
	await _quadros(240)
	var m := g.dados as ModeloPoliguindaste
	var certo := carro.global_transform * m.fundo_cacamba(m.angulo_chao)
	_conferir(is_equal_approx(largada.entulho, 5500.0) and largada.global_position.distance_to(certo) < 0.15 and largada.global_basis.y.y > 0.99,
		"a caçamba fica de pé atrás do caminhão (%.2f m)" % largada.global_position.distance_to(certo))

	# Assistido: longe e torto, ela vem para debaixo dos braços.
	Carreta.engate_assistido = true
	await _atras(largada, Vector2(0.9, 1.8), 25.0)
	await _apertar()
	_conferir(g.ocupado(), "assistido, pega de longe e torto (%s)" % _avisos[-1])
	await _manobra()
	_conferir(g.tem and _pior_prumo > 0.995, "assistido, a caçamba sobe")
	Carreta.engate_assistido = false

	# Contra uma parede, não larga.
	var parede := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	var caixa := BoxShape3D.new()
	caixa.size = Vector3(6, 3, 0.5)
	forma.shape = caixa
	parede.add_child(forma)
	add_child(parede)
	parede.global_transform = carro.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 0.5, 5.4))
	await _quadros(4)
	_conferir((await _apertar()).begins_with("Não há espaço atrás"), "contra uma parede, não larga")
	parede.free()

	# No meio da manobra, voltar à garagem desfaz; a caçamba segue com ele.
	await _apertar()
	await _quadros(120 * 3)
	_conferir(g.ocupado(), "a manobra começou")
	_main.voltar_garagem()
	await _quadros(60)
	_conferir(not g.ocupado() and g.tem and mundo.cacambas.size() == 2, "na garagem, a caçamba continua no caminhão")
	_main._on_carro_escolhido(0)
	_conferir(carro.implemento == null and mundo.cacambas.size() == 2, "outro carro, sem caçamba")
	_main._on_carro_escolhido(_main.garagem.indice_de("imbuia_angico"))
	g = _guindaste()
	_conferir(g.tem and is_equal_approx(g.entulho, 5500.0), "a garagem guarda a caçamba")
	await _quadros(60)

	# Parando de pegar no meio, a do chão fica onde estava.
	var vazia: CacambaEntulho = mundo.cacambas[0]
	await _atras(vazia, Vector2(0, 12.0))
	await _apertar()
	await _manobra()
	_conferir(mundo.cacambas.size() == 3 and not g.tem, "larga ao lado das outras")
	var onde := vazia.global_position
	await _atras(vazia)
	await _apertar()
	await _quadros(120 * 2)
	_main.voltar_garagem()
	await _quadros(30)
	_conferir(not g.tem and not vazia.freeze and vazia.global_position.distance_to(onde) < 0.1, "manobra desfeita, a caçamba fica no chão")

	# Estaciona com a caçamba vazia em cima, troca de veículo e reabre o jogo.
	await _atras(vazia)
	await _apertar()
	await _manobra()
	_conferir(g.tem and g.entulho == 0.0 and is_equal_approx(carro.mass, vazio + 500.0), "a vazia pesa 500 kg")
	_main.frota.adicionar(_main.garagem.modelos[0], carro.global_transform.translated_local(Vector3(5, 0, 0)))
	await _quadros(120)
	var recusa: String = _main.frota.trocar()
	await _quadros(30)
	_conferir(recusa == "" and carro.implemento == null, "passa para o carro ao lado (%s)" % recusa)
	_main.queue_free()
	await _quadros(4)
	await _abrir()
	var parado: Carro = _main.frota.veiculos[0] if not _main.frota.veiculos.is_empty() else null
	_conferir(parado != null and parado.implemento is Poliguindaste and (parado.implemento as Poliguindaste).tem, "ao reabrir, o caminhão estacionado tem a caçamba")
	mundo = _main.cacambas
	var entulhos: Array = mundo.cacambas.map(func(c: CacambaEntulho) -> float: return c.entulho)
	entulhos.sort()
	_conferir(entulhos == [3200.0, 5500.0], "ao reabrir, as outras duas estão no chão (%s)" % str(entulhos))


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
