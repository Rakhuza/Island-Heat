extends Node3D
## Teste do pátio de obras (docs/caminhoes.md), no jogo inteiro: embaixo do
## silo o Imbuia Jatobá enche aos poucos, só parado, até a caçamba cheia do
## material (a areia pesa mais que a terra); não mistura materiais e não ergue
## a caçamba ali; despeja num monte com o peso que caiu, que fica sólido depois
## que o caminhão sai; a carga e os montes ficam no save e seguem com o
## caminhão ao trocar de veículo, na garagem e ao reabrir o jogo.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/obras.tscn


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
		print("OBRAS OK (%s)" % "; ".join(_medidas))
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


## Põe o caminhão no pátio, apontando para oeste, com o meio da caçamba a
## `desvio` (no pátio) da bica.
func _por(id: String, desvio := Vector3.ZERO) -> void:
	var carro: Carro = _main.carro
	var meio := (carro.modelo.implemento as ModeloBasculante).centro_carga
	var bica: Vector3 = _main.trecho.patio_obras.bicas[id]
	var base := Basis(Vector3.UP, PI / 2.0)
	carro.teleportar(Transform3D(base, bica + desvio - base * Vector3(0, 0, meio.z) + Vector3(0, 0.9, 0)))
	await _quadros(120)


func _rodar() -> void:
	await _abrir()
	var carro: Carro = _main.carro
	_main._on_carro_escolhido(_main.garagem.indice_de("imbuia_jatoba"))
	var b := carro.implemento as Basculante
	var patio: PatioObras = _main.trecho.patio_obras
	_conferir(b.carga == 0.0, "o caminhão começa vazio")

	# Fora da bica não carrega; embaixo, enche aos poucos.
	await _por("areia", Vector3(6, 0, 0))
	_conferir(b.carga == 0.0, "longe da bica, não carrega")
	await _por("areia")
	_conferir(b.carga > 0.0 and b.carga < 4000.0 and patio.carregando == "areia", "embaixo da bica, enche aos poucos (%.0f kg)" % b.carga)
	_conferir(carro.global_basis.y.y > 0.99 and carro.rodas_no_chao == 4, "o caminhão cabe embaixo do silo")
	await _quadros(120 * 10)
	_conferir(is_equal_approx(b.carga, 12450.0) and patio.carregando == "", "a caçamba enche de areia (%.0f kg) e a bica fecha" % b.carga)
	_conferir(_avisos.any(func(a: String) -> bool: return a.contains("12,4 t de areia") or a.contains("12,5 t de areia")), "o aviso diz a carga")
	_conferir(is_equal_approx(carro.mass, carro.modelo.massa + 12450.0), "o caminhão pesa mais")

	# Não ergue embaixo do silo e não mistura.
	await _apertar()
	_conferir(not b.subindo, "embaixo do silo, a caçamba não sobe")
	await _por("pedra")
	_conferir(b.material == "areia" and is_equal_approx(b.carga, 12450.0), "não mistura pedra com areia")

	# A carga segue o caminhão pela garagem.
	_main._on_carro_escolhido(0)
	_conferir(carro.implemento == null, "o outro carro não tem caçamba")
	_main._on_carro_escolhido(_main.garagem.indice_de("imbuia_jatoba"))
	b = carro.implemento as Basculante
	_conferir(is_equal_approx(b.carga, 12450.0) and b.material == "areia", "a garagem guarda a carga")

	# Despeja na área livre: um monte com o peso todo.
	await _por("areia", Vector3(34, 0, 6))
	await _apertar()
	await _quadros(120 * 11)
	var montes: MontesMundo = _main.montes
	_conferir(b.carga == 0.0, "despeja tudo")
	_conferir(montes.montes.size() == 1 and absf(montes.montes[0].kg - 12450.0) < 1.0, "fica um monte com o peso todo (%d, %.0f kg)" % [montes.montes.size(), montes.montes[0].kg if not montes.montes.is_empty() else 0.0])
	var monte := montes.montes[0]
	_medidas.append("monte de %.1f m de raio" % monte.raio())
	_conferir(monte.raio() > 2.0 and monte.raio() < 3.5, "o tamanho do monte acompanha a carga (%.1f m)" % monte.raio())
	_conferir(not monte.solido, "com o caminhão encostado, o monte não é sólido")
	_piloto.acelerar = 0.6
	await _quadros(120 * 4)
	_piloto.acelerar = 0.0
	_piloto.frear = 1.0
	await _quadros(120 * 2)
	_piloto.frear = 0.0
	_conferir(monte.solido, "depois que ele sai, o monte fica sólido")
	var q := PhysicsRayQueryParameters3D.create(monte.global_position + Vector3.UP * 6.0, monte.global_position + Vector3.DOWN, 1)
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	_conferir(r.get("collider") == monte and (r["normal"] as Vector3).y > 0.5, "o monte colide, com a frente para cima")
	_conferir(carro.global_basis.y.y > 0.98, "o caminhão sai de pé")

	# Cheio de terra, troca de veículo; o estacionado segue cheio.
	await _apertar()
	await _quadros(120 * 8)
	_conferir(is_zero_approx(b.angulo), "a caçamba desce")
	await _por("terra")
	await _quadros(120 * 10)
	_conferir(is_equal_approx(b.carga, 1300.0 * 8.3), "a terra pesa menos (%.0f kg)" % b.carga)
	await _por("terra", Vector3(34, 0, 0))
	var ao_lado := carro.global_transform.translated(Vector3(0, 0, 5))
	_main.frota.adicionar(_main.garagem.modelos[0], ao_lado)
	await _quadros(120)
	var recusa: String = _main.frota.trocar()
	await _quadros(30)
	_conferir(recusa == "" and carro.implemento == null, "passa para o carro ao lado (%s)" % recusa)
	var parado: Carro = _main.frota.veiculos[0]
	_conferir(parado.implemento != null and is_equal_approx(parado.implemento.carga, 10790.0), "o caminhão estacionado segue cheio")
	_main.frota.gravar()

	# Reabre o jogo.
	_main.queue_free()
	await _quadros(4)
	await _abrir()
	parado = _main.frota.veiculos[0] if not _main.frota.veiculos.is_empty() else null
	_conferir(parado != null and parado.implemento != null and is_equal_approx(parado.implemento.carga, 10790.0) and parado.implemento.material == "terra", "ao reabrir, o caminhão está lá com a terra")
	montes = _main.montes
	_conferir(montes.montes.size() == 1 and montes.montes[0].material == "areia" and absf(montes.montes[0].kg - 12450.0) < 1.0, "ao reabrir, o monte continua")
	_main._on_carro_escolhido(_main.garagem.indice_de("imbuia_jatoba"))
	_conferir(is_equal_approx((_main.carro.implemento as Basculante).carga, 10790.0), "escolhido na garagem, vem com a terra")


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
