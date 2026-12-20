extends Node
## Teste das carretas paradas (docs/carretas.md): soltas do cavalo, cheias e
## vazias, na vaga e num lugar qualquer, viradas para qualquer lado, ficam onde
## foram deixadas, sem andar nem balançar; e uma que leva um tranco para de novo.
## Engatados e cheios, com o cavalo parado, os bitrens também não dobram sozinhos,
## com e sem o freio de mão, e saem quando ele acelera.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/parada.tscn

const SEGUNDOS := 60
## Quanto pode mudar de lugar (m) e de ângulo (graus), e a velocidade (km/h).
const ANDA := 0.03
const GIRA := 0.1
const BALANCA := 0.2

var _main: Node
var _falhas: Array[String] = []
var _pior := 0.0
var _medidas: Array[String] = []


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	_main.com_rival = false
	_main.com_veiculos_mundo = false
	add_child(_main)
	_main.carro.definir_controlador(ControladorPiloto.new())
	for cheia: bool in [true, false]:
		for na_vaga: bool in [true, false]:
			await _medir(cheia, na_vaga)
	await _tranco()
	await _engatados()
	if _falhas.is_empty():
		print("PARADA OK (o que mais andou em %d s: %.1f cm; %s)" % [SEGUNDOS, _pior * 100.0, "; ".join(_medidas)])
	else:
		for f in _falhas:
			print("FALHA: ", f)
	get_tree().quit(0 if _falhas.is_empty() else 1)


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _medir(cheia: bool, na_vaga: bool) -> void:
	var carretas: Array[Carreta] = _main.carretas
	var iniciais: Dictionary = _main.trecho.carretas_iniciais()
	for i in carretas.size():
		var c := carretas[i]
		if c.modelo.leva_conteiner:
			c.definir_conteiner("portomar" if cheia else "")
		else:
			c.definir_peso_carga(c.modelo.carga_maxima if cheia else 0.0)
		c.teleportar(iniciais[c.modelo.id()] if na_vaga else Transform3D(Basis(Vector3.UP, 0.3 + i), Vector3(-160 + (i % 8) * 28, 1.4, -260 + (i / 8) * 32)))
	await _quadros(240)
	var antes: Array = carretas.map(func(c: Carreta) -> Transform3D: return c.global_transform)
	await _quadros(120 * SEGUNDOS)
	for i in carretas.size():
		var c := carretas[i]
		var andou := c.global_position.distance_to((antes[i] as Transform3D).origin)
		var girou := rad_to_deg(c.global_basis.z.angle_to((antes[i] as Transform3D).basis.z))
		_pior = maxf(_pior, andou)
		if andou > ANDA or girou > GIRA or c.velocidade_kmh() > BALANCA:
			_falhas.append("%s %s %s: andou %.2f m, girou %.1f graus, a %.2f km/h" % [c.modelo.id(), "cheia" if cheia else "vazia", "na vaga" if na_vaga else "fora da vaga", andou, girou, c.velocidade_kmh()])


class PilotoParado extends ControladorPiloto:
	var mao := true
	var acelera := false

	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.freio_de_mao = mao and not acelera
		comando.acelerar = 1.0 if acelera else 0.0


## Cada bitrem cheio atrás do Grizzly, 20 s com o freio de mão e 20 s sem.
func _engatados() -> void:
	var carro: Carro = _main.carro
	var piloto := PilotoParado.new()
	carro.definir_controlador(piloto)
	carro.trocar_modelo(load("res://veiculos/dados/modelos/harlan_grizzly.tres"))
	var faixa: PackedVector3Array = _main.trecho.faixas_rodovia()[0]
	var base := Basis.looking_at((faixa[1] - faixa[0]).normalized(), Vector3.UP)
	var pior := 0.0
	for f: Carreta in _main.carretas:
		if not f.modelo.tem_quinta_roda():
			continue
		var t: Carreta = null
		for c: Carreta in _main.carretas:
			if c.modelo == f.modelo.par:
				t = c
		piloto.mao = true
		piloto.acelera = false
		carro.teleportar(Transform3D(base, faixa[10] + Vector3.UP * 0.6))
		await _quadros(60)
		var pino := carro.global_transform * carro.modelo.quinta_roda
		for c: Carreta in [f, t]:
			c.definir_peso_carga(c.modelo.carga_maxima)
			c.teleportar(Transform3D(base, pino + (base * f.modelo.quinta_roda if c == t else Vector3.ZERO)))
		t.engatar_na_carreta(f, true)
		f.engatar(carro, true)
		await _quadros(240)
		for mao: bool in [true, false]:
			piloto.mao = mao
			await _quadros(120)
			var antes := f.articulacao_maxima()
			var lugar := carro.global_position
			await _quadros(120 * 20)
			var dobrou := f.articulacao_maxima() - antes
			pior = maxf(pior, dobrou)
			if dobrou > 1.5 or carro.global_position.distance_to(lugar) > 0.15:
				_falhas.append("%s parado %s o freio de mão: dobrou %.1f graus e andou %.2f m em 20 s" % [f.modelo.id(), "com" if mao else "sem", dobrou, carro.global_position.distance_to(lugar)])
		piloto.acelera = true
		await _quadros(120 * 6)
		if carro.velocidade_kmh() < 12.0:
			_falhas.append("%s: acelerando, sai (%.0f km/h em 6 s)" % [f.modelo.id(), carro.velocidade_kmh()])
		f.desengatar()
		t.desengatar()
		for c: Carreta in [f, t]:
			c.teleportar(_main.trecho.carretas_iniciais()[c.modelo.id()])
	_medidas.append("engatados, dobraram até %.1f°" % pior)


## Um empurrão forte a tira do lugar; ela freia e fica no novo.
func _tranco() -> void:
	var c: Carreta = _main.carretas[1]
	var antes := c.global_position
	c.linear_velocity = -c.global_basis.z * 4.0
	await _quadros(480) # freia e acaba de assentar
	var novo := c.global_position
	await _quadros(120 * 10)
	if novo.distance_to(antes) < 0.3 or c.global_position.distance_to(novo) > ANDA or c.global_basis.y.y < 0.99:
		_falhas.append("empurrada, anda %.2f m e depois fica (%.3f m)" % [novo.distance_to(antes), c.global_position.distance_to(novo)])
