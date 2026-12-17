class_name VeiculoSimples
extends AnimatableBody3D
## Um carro do tráfego comum: só o modelo 3D, pintado, com uma caixa de
## colisão, movido por quem o controla (sem rodas simuladas, suspensão, pneus
## nem motor). Custa quase nada: o jogador bate nele como num obstáculo que
## anda, e ele não é empurrado. As rodas giram pela distância andada; à noite,
## acendem as lentes dos faróis e as lanternas (sem luz de verdade, que custa
## caro).
##
## Contrato: montar(modelo, cor); posicionar(no_chao, frente, metros) põe o
## carro com as rodas no ponto `no_chao`, olhando para `frente` (com a rampa),
## e gira as rodas pelos metros andados; luzes(farois, freio). Oferece modelo,
## comprimento e largura.

## As rodas do modelo; as duas últimas só existem nos caminhões 6x4.
const RODAS := ["roda_de", "roda_dd", "roda_te", "roda_td", "roda_te2", "roda_td2"]
const MATERIAIS_FAROL := ["farol", "neblina", "assinatura_clara"]

## Medidas do modelo 3D (chão e caixa) por id do modelo, calculadas uma vez.
static var _medidas := {}

var modelo: ModeloCarro
var comprimento := 4.0
var largura := 1.7

var _rodas: Array[Node3D] = []
var _giro_base: Array[Basis] = []
var _angulo := 0.0
var _lentes: Array[StandardMaterial3D] = []
var _lanterna: StandardMaterial3D
var _raio := 0.33
var _farois := false
var _freio := false


func _init() -> void:
	collision_layer = 2 # como os carros: o jogador bate nele
	collision_mask = 0 # ele não reage a nada
	sync_to_physics = true


func montar(m: ModeloCarro, cor: Color) -> void:
	modelo = m
	_raio = m.raio_roda
	var visual := m.cena_modelo.instantiate() as Node3D
	visual.name = "Modelo"
	add_child(visual)
	CarroVisual.pintar_modelo(visual, cor)
	var med := _medir(m, visual)
	# A origem do VeiculoSimples fica no chão, entre as rodas.
	visual.position = Vector3(0, -float(med["chao"]), 0)
	var caixa: AABB = med["caixa"]
	comprimento = caixa.size.z
	largura = caixa.size.x
	var forma := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(caixa.size.x, maxf(caixa.size.y - 0.25, 0.5), caixa.size.z)
	forma.shape = box
	forma.position = caixa.get_center() - Vector3(0, float(med["chao"]) - 0.125, 0)
	add_child(forma)
	for nome: String in RODAS:
		var roda := visual.find_child(nome, true, false) as Node3D
		if roda != null:
			_rodas.append(roda)
			_giro_base.append(roda.basis)
	_preparar_luzes(visual)


## Põe as rodas no chão em `no_chao`, olhando para `frente`, e gira as rodas.
func posicionar(no_chao: Vector3, frente: Vector3, metros: float) -> void:
	var base := global_basis
	if frente.length_squared() > 0.0001:
		base = Basis.looking_at(frente.normalized(), Vector3.UP)
	global_transform = Transform3D(base, no_chao)
	if metros != 0.0:
		_angulo = fmod(_angulo - metros / _raio, TAU)
		var giro := Basis(Vector3.RIGHT, _angulo)
		for i in _rodas.size():
			_rodas[i].basis = _giro_base[i] * giro


func luzes(farois: bool, freio: bool) -> void:
	if farois == _farois and freio == _freio:
		return
	if farois != _farois:
		for l in _lentes:
			l.emission_enabled = farois
	_farois = farois
	_freio = freio
	if _lanterna != null:
		_lanterna.emission_energy_multiplier = 4.0 if freio else (0.6 if farois else 0.0)


func _preparar_luzes(raiz: Node) -> void:
	for no in raiz.find_children("*", "MeshInstance3D", true, false):
		var malha := no as MeshInstance3D
		for i in malha.get_surface_override_material_count():
			var material := malha.get_active_material(i) as StandardMaterial3D
			if material != null and (material.resource_name in MATERIAIS_FAROL or material.resource_name.begins_with("lente_")):
				var lente := material.duplicate() as StandardMaterial3D
				lente.emission_enabled = false
				malha.set_surface_override_material(i, lente)
				_lentes.append(lente)
	var lanternas := raiz.find_child("lanternas", true, false) as MeshInstance3D
	if lanternas != null:
		var base := lanternas.get_active_material(0) as StandardMaterial3D
		_lanterna = base.duplicate() if base != null else StandardMaterial3D.new()
		_lanterna.emission_enabled = true
		_lanterna.emission = Color(1, 0.12, 0.08)
		_lanterna.emission_energy_multiplier = 0.0
		lanternas.material_override = _lanterna


## Chão (altura da base das rodas, no espaço do modelo) e caixa do modelo.
static func _medir(m: ModeloCarro, visual: Node3D) -> Dictionary:
	if _medidas.has(m.id()):
		return _medidas[m.id()]
	var caixa := AABB()
	var primeira := true
	for no in visual.find_children("*", "MeshInstance3D", true, false):
		var mi := no as MeshInstance3D
		if mi.mesh == null:
			continue
		var a := _no_modelo(mi, visual) * mi.mesh.get_aabb()
		caixa = a if primeira else caixa.merge(a)
		primeira = false
	var chao := caixa.position.y
	var roda := visual.find_child(RODAS[0], true, false) as Node3D
	if roda != null:
		chao = _no_modelo(roda, visual).origin.y - m.raio_roda
	var med := {"chao": chao, "caixa": caixa}
	_medidas[m.id()] = med
	return med


static func _no_modelo(no: Node3D, raiz: Node3D) -> Transform3D:
	var t := Transform3D.IDENTITY
	var n: Node = no
	while n != null and n != raiz:
		if n is Node3D:
			t = (n as Node3D).transform * t
		n = n.get_parent()
	return t
