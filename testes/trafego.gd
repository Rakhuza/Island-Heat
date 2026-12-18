extends Node
## Teste dos veículos do mundo (docs/caminhoes.md, etapa 7). A frequência das
## marcas de caminhão pesa no sorteio (cada modelo sai na proporção do peso do
## nível dele, `Frequencia.PESOS`). A parada de caminhões tem uma cegonha com três carros dos
## outros, assentados e travados, e dois caminhões estacionados. Na rodovia,
## seis caminhões andam cada um na sua faixa, sem sair dela, o primeiro de
## cada faixa puxando uma cegonha com dois carros (que vai junto, de pé e
## alinhada); o que puxa a cegonha para atrás de um carro parado na faixa sem
## bater; quem chega ao fim da faixa
## volta ao começo como um caminhão novo. Os carros dos outros na cegonha não
## são do jogador: F não os tira.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/trafego.tscn

const CAMINHOES := ["imbuia_peroba", "imbuia_jatoba", "imbuia_angico", "harlan_coyote", "harlan_grizzly", "norrvik_alg", "eisenhardt_amboss", "tetsuyama_kame", "tetsuyama_kabuto"]


## Segura o carro do jogador parado (freio de mão).
class Parado extends ControladorPiloto:
	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.freio_de_mao = true


var main: Node
var _quadro := 0
var _falhas: Array[String] = []
var _medidas: Array[String] = []
var _inicio: Dictionary = {}
## Metros andados por cada caminhão (sem contar a volta ao começo).
var _andado: Dictionary = {}
var _seguidor: Carro
var _reciclado: Carro
var _pos_jogador := Vector3.ZERO


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	main = load("res://main.tscn").instantiate()
	main.com_rival = false
	main.com_veiculos_mundo = true
	main.semente_mundo = 7
	add_child(main)


func _physics_process(_delta: float) -> void:
	_quadro += 1
	var trafego: Trafego = main.trafego
	var mundo: VeiculosMundo = main.mundo
	for v: Carro in _inicio:
		var passo := v.global_position.distance_to(_inicio[v])
		if passo < 5.0:
			_andado[v] = float(_andado.get(v, 0.0)) + passo
		_inicio[v] = v.global_position
	match _quadro:
		5:
			_frequencias(mundo)
			_conferir(trafego.veiculos.size() == 6, "seis caminhões no tráfego (%d)" % trafego.veiculos.size())
			var conjuntos := 0
			for v in trafego.veiculos:
				_conferir(v.modelo.eh_caminhao(), "no tráfego, só caminhões (%s)" % v.modelo.id())
				_inicio[v] = v.global_position
				if v.carreta != null:
					conjuntos += 1
			_conferir(conjuntos == 2, "um caminhão com cegonha em cada faixa (%d)" % conjuntos)
			main.carro.definir_controlador(Parado.new())
		360: # 3 s: a parada assentou.
			var c: Carreta = mundo.carretas[0]
			_conferir(c.carga.size() == 3, "a cegonha da parada leva três carros dos outros (%d)" % c.carga.size())
			for item in c.carga:
				var v := item["carro"] as Carro
				var local := c.local_da_carga(v)
				var piso := c.modelo.andar_cima.x if local.origin.y > 0.55 else c.modelo.andar_baixo.x
				_conferir(v.freeze and not v in main.frota.veiculos, "travados e sem dono jogador")
				_conferir(local.origin.y - piso > 0.3 and local.origin.y - piso < 0.9,
					"assentados no andar (%.2f m acima do piso)" % (local.origin.y - piso))
			var parados := 0
			for v in mundo.veiculos:
				if v.modelo.eh_caminhao() and v.controlador is ControladorEstacionado:
					parados += 1
			_conferir(parados == 2, "dois caminhões estacionados na parada (%d)" % parados)
			_conferir(c.global_position.distance_to(main.trecho.vagas_parada()["carreta"].origin) < 0.5, "a cegonha fica na vaga")
			# Os carros dos outros não saem pela mão do jogador.
			c.definir_rampas(ModeloCarreta.Rampas.BAIXO, true)
			main.carro.teleportar(c.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, -0.1, c.modelo.traseira + 8.0)))
		480:
			var motivo: String = main.frota.trocar()
			_conferir(motivo.contains("não é seu"), "F atrás da cegonha da parada: os carros não são do jogador (%s)" % motivo)
		2400: # 20 s andando.
			for v in trafego.veiculos:
				var f: PackedVector3Array = trafego._faixa_de[v]
				var andou := float(_andado.get(v, 0.0))
				var fora := absf(v.global_position.x - f[0].x)
				_conferir(andou > 200.0, "%s anda na faixa (%.0f m em 20 s)" % [v.modelo.id(), andou])
				_conferir(fora < 1.5, "%s não sai da faixa (%.2f m)" % [v.modelo.id(), fora])
				_conferir(v.global_basis.y.dot(Vector3.UP) > 0.95, "%s de pé" % v.modelo.id())
				if v.carreta != null:
					var c := v.carreta
					_conferir(c.engatada() and c.global_basis.y.dot(Vector3.UP) > 0.95 and c.angulo_articulacao() < 10.0,
						"a cegonha do tráfego vai junto, de pé e alinhada (%.1f°)" % c.angulo_articulacao())
					_conferir(c.carga.size() == 2, "com dois carros travados (%d)" % c.carga.size())
			_medidas.append("tráfego: %s" % ", ".join(trafego.veiculos.map(func(v: Carro) -> String: return "%.0f km/h" % v.velocidade_kmh())))
			# Um carro parado na faixa, 60 m à frente de um caminhão.
			_seguidor = trafego.veiculos[0]
			_conferir(_seguidor.carreta != null, "o primeiro da faixa puxa a cegonha")
			var f0: PackedVector3Array = trafego._faixa_de[_seguidor]
			var frente := (f0[1] - f0[0]).normalized()
			var ponto := Vector3(f0[0].x, f0[0].y + 1.2, _seguidor.global_position.z) + frente * 60.0
			main.carro.teleportar(Transform3D(Basis.looking_at(frente, Vector3.UP), ponto))
			# Outro caminhão, perto do fim da faixa.
			_reciclado = trafego.veiculos[4]
			var f1: PackedVector3Array = trafego._faixa_de[_reciclado]
			var rumo := (f1[f1.size() - 1] - f1[f1.size() - 2]).normalized()
			_reciclado.teleportar(Transform3D(Basis.looking_at(rumo, Vector3.UP), f1[f1.size() - 1] - rumo * 25.0 + Vector3.UP * 1.2))
		2420:
			_pos_jogador = main.carro.global_position
		4200: # 15 s depois.
			_conferir(absf(_seguidor.velocidade_kmh()) < 2.0, "o caminhão para atrás do carro parado (%.1f km/h)" % _seguidor.velocidade_kmh())
			var vao := _seguidor.global_position.distance_to(main.carro.global_position)
			_conferir(vao > 6.0 and vao < 30.0, "sem bater, com folga (%.1f m entre as origens)" % vao)
			_conferir(main.carro.global_position.distance_to(_pos_jogador) < 0.5, "e o carro parado não foi empurrado")
			_medidas.append("parou a %.1f m do carro" % vao)
			var f1: PackedVector3Array = trafego._faixa_de[_reciclado]
			var do_comeco := Vector2(_reciclado.global_position.x - f1[0].x, _reciclado.global_position.z - f1[0].z).length()
			_conferir(do_comeco < 300.0, "quem chega ao fim volta ao começo da faixa (%.0f m do começo)" % do_comeco)
			_terminar()


func _frequencias(mundo: VeiculosMundo) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1
	var lista: Array = []
	for m in mundo.modelos:
		if m.eh_caminhao():
			lista.append(m)
	var contagem := {}
	for i in 4000:
		var m := Frequencia.sortear(lista, rng) as ModeloCarro
		contagem[m.id()] = int(contagem.get(m.id(), 0)) + 1
	var soma := 0.0
	for m: ModeloCarro in lista:
		soma += Frequencia.PESOS[m.frequencia]
	for m: ModeloCarro in lista:
		var parte := float(contagem.get(m.id(), 0)) / 4000.0
		var esperada: float = Frequencia.PESOS[m.frequencia] / soma
		_conferir(absf(parte - esperada) < 0.03, "%s sai na proporção da frequência (%.0f%%, esperado %.0f%%)" % [m.id(), parte * 100.0, esperada * 100.0])
	_medidas.append("sorteio: %s" % ", ".join(CAMINHOES.map(func(id: String) -> String: return "%s %d" % [id, int(contagem.get(id, 0))])))


func _terminar() -> void:
	if _falhas.is_empty():
		print("TRAFEGO OK (%s)" % "; ".join(_medidas))
		get_tree().quit()
	else:
		for f in _falhas:
			print("FALHA: ", f)
		get_tree().quit(1)


func _conferir(condicao: bool, descricao: String) -> void:
	if not condicao:
		_falhas.append(descricao)
