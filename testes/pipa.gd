extends Node3D
## Teste do caminhão-pipa Imbuia Ingá (docs/caminhoes.md, quinta leva), no
## jogo inteiro: começa vazio e a barra não abre sem água; embaixo da bica da
## caixa d'água do pátio de obras, só com a boca do tanque no lugar e parado,
## enche aos poucos até os 12 mil litros; o basculante não carrega água ali;
## K abre a barra andando, a água sai (as gotas aparecem), o caminhão fica
## mais leve, o chão fica molhado e não aparece monte; o centro de massa
## desce com o tanque pela metade; a barra fecha sozinha com o tanque vazio, e o chão seca;
## a água fica com o caminhão pela garagem.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/pipa.tscn


class PilotoTeste extends ControladorPiloto:
	var acelerar := 0.0
	var frear := 0.0
	var mexer := false

	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.acelerar = acelerar
		comando.frear = frear
		comando.rampas = mexer


var _main: Node
var _piloto: PilotoTeste
var _falhas: Array[String] = []
var _medidas: Array[String] = []
var _avisos: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	Eventos.aviso.connect(func(texto: String) -> void: _avisos.append(texto))
	await _rodar()
	if _falhas.is_empty():
		print("PIPA OK (%s)" % "; ".join(_medidas))
	else:
		for f in _falhas:
			print("FALHA: ", f)
		print("medidas: ", "; ".join(_medidas))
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


func _apertar() -> void:
	_piloto.mexer = true
	await _quadros(2)
	_piloto.mexer = false


## Põe o caminhão no pátio, apontando para oeste, com o ponto `no_corpo` (a
## boca do tanque, o meio da caçamba) a `desvio` (no pátio) da bica da água.
func _por(no_corpo: Vector3, desvio := Vector3.ZERO) -> void:
	var carro: Carro = _main.carro
	var bica: Vector3 = _main.trecho.patio_obras.bicas[Pipa.MATERIAL]
	var base := Basis(Vector3.UP, PI / 2.0)
	carro.teleportar(Transform3D(base, bica + desvio - base * Vector3(0, 0, no_corpo.z) + Vector3(0, 0.9, 0)))
	await _quadros(120)


func _rodar() -> void:
	await _abrir()
	var carro: Carro = _main.carro
	var patio: PatioObras = _main.trecho.patio_obras

	# O basculante embaixo da caixa d'água não carrega água.
	_main._on_carro_escolhido(_main.garagem.indice_de("imbuia_jatoba"))
	await _por((carro.modelo.implemento as ModeloBasculante).centro_carga)
	await _quadros(120 * 2)
	_conferir(carro.implemento.carga == 0.0 and patio.carregando == "", "o basculante não carrega água")

	_main._on_carro_escolhido(_main.garagem.indice_de("imbuia_inga"))
	var p := carro.implemento as Pipa
	var m := carro.modelo.implemento as ModeloPipa
	_conferir(p != null and p.carga == 0.0, "o pipa começa vazio")
	await _apertar()
	_conferir(not p.aspergindo and _avisos.back().contains("vazio"), "vazio, a barra não abre")

	# Longe da bica não enche; embaixo, enche aos poucos.
	await _por(m.boca, Vector3(5, 0, 0))
	_conferir(p.carga == 0.0, "longe da bica, não enche")
	await _por(m.boca)
	_conferir(p.carga > 0.0 and p.carga < 3000.0 and patio.carregando == Pipa.MATERIAL, "embaixo da bica, enche aos poucos (%.0f kg)" % p.carga)
	_conferir(carro.global_basis.y.y > 0.99 and carro.rodas_no_chao == 4, "o caminhão cabe embaixo da caixa d'água")
	await _quadros(120 * 15)
	_conferir(is_equal_approx(p.carga, 12000.0) and patio.carregando == "", "o tanque enche (%.0f kg) e a bica fecha" % p.carga)
	_conferir(_avisos.any(func(a: String) -> bool: return a.contains("12,0 t de água")), "o aviso diz a carga")
	_conferir(is_equal_approx(carro.mass, carro.modelo.massa + 12000.0), "o caminhão pesa mais (%.0f kg)" % carro.mass)
	var cheio_cm := carro.center_of_mass.y
	var estavel_cheio := carro.estabilidade()
	_medidas.append("estabilidade %.2f cheio" % estavel_cheio)

	# A água segue o caminhão pela garagem.
	_main._on_carro_escolhido(0)
	_conferir(carro.implemento == null, "o outro carro não tem tanque")
	_main._on_carro_escolhido(_main.garagem.indice_de("imbuia_inga"))
	p = carro.implemento as Pipa
	_conferir(is_equal_approx(p.carga, 12000.0), "a garagem guarda a água")

	# Andando, K abre a barra: a água sai e molha o chão, sem monte.
	await _por(m.boca, Vector3(40, 0, 6))
	_piloto.acelerar = 0.35
	await _quadros(120)
	await _apertar()
	_conferir(p.aspergindo, "andando, K abre a barra")
	await _quadros(120 * 5)
	var visual := carro.get_node("Visual") as CarroVisual
	_conferir(visual._caindo != null and visual._caindo.emitting, "a água aparece saindo da barra")
	var saiu := 12000.0 - p.carga
	_medidas.append("%.0f kg em 5 s, a %.0f km/h" % [saiu, carro.velocidade_kmh()])
	_conferir(saiu > 900.0 and saiu < 1100.0, "sai uns 200 kg por segundo (%.0f kg em 5 s)" % saiu)
	_conferir(is_equal_approx(carro.mass, carro.modelo.massa + p.carga), "fica mais leve")
	var rastro: RastroMolhado = _main.rastro
	_conferir(rastro._trechos.size() >= 4, "o chão fica molhado (%d trechos)" % rastro._trechos.size())
	_conferir(_main.montes.montes.is_empty(), "a água não vira monte")
	await _apertar()
	_conferir(not p.aspergindo, "K fecha a barra")
	_piloto.acelerar = 0.0
	_piloto.frear = 1.0
	await _quadros(120 * 3)
	_piloto.frear = 0.0

	# Pela metade, o centro de massa desce.
	p.carregar(6000.0, Pipa.MATERIAL)
	await _quadros(4)
	_conferir(carro.center_of_mass.y < cheio_cm - 0.05, "pela metade, o centro de massa desce (%.2f, cheio %.2f)" % [carro.center_of_mass.y, cheio_cm])

	# Parado, esvazia até o fim e a barra fecha sozinha.
	p.carregar(400.0, Pipa.MATERIAL)
	await _apertar()
	await _quadros(120 * 3)
	_conferir(p.carga == 0.0 and not p.aspergindo, "vazio, a barra fecha sozinha")
	_conferir(is_equal_approx(carro.mass, carro.modelo.massa), "vazio, volta ao peso de fábrica")

	# Os decalques secam: o mais antigo some depois de RastroMolhado.SECA segundos.
	var antes := rastro._trechos.size()
	await _quadros(int(120 * (RastroMolhado.SECA + 1.0)))
	_conferir(rastro._trechos.size() < antes, "o chão seca (%d → %d)" % [antes, rastro._trechos.size()])


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
