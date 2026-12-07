class_name RecargaNitro
extends RefCounted
## O nitro que volta dirigindo bem: derrapar rápido, andar no vácuo de outro
## carro e passar raspando por ele sem bater. A garrafa enche de vez na garagem
## (Carro.encher_nitro()); aqui só volta um pouco.
##
## Contrato: o Carro chama atualizar(carro, delta) no fim de cada quadro de
## física, só quando tem nitro, não está com ele ligado e a garrafa não está
## cheia, e soma o que ela devolve à carga (em fração da garrafa). Olha os
## outros carros pela camada de colisão 2.

## Abaixo desta velocidade (km/h) nada recarrega.
const VELOCIDADE_MINIMA := 60.0
## Fração da garrafa por segundo derrapando.
const POR_SEGUNDO_DRIFT := 0.03
## Fração da garrafa por segundo no vácuo de outro carro.
const POR_SEGUNDO_VACUO := 0.02
## Até esta distância atrás de outro carro, em m, conta como vácuo.
const DISTANCIA_VACUO := 18.0
## Fração da garrafa a cada quase-batida.
const POR_QUASE_BATIDA := 0.08
## Folga em volta da carroceria que conta como "raspando", em m.
const MARGEM_QUASE_BATIDA := 1.2
## Diferença de velocidade mínima com o outro carro para contar, em km/h.
const VELOCIDADE_QUASE_BATIDA := 30.0
const CAMADA_CARROS := 2

## Carros que passaram raspando e ainda não saíram de perto: RID -> bateu.
var _perto: Dictionary = {}


func atualizar(carro: Carro, delta: float) -> float:
	if absf(carro.velocidade_kmh()) < VELOCIDADE_MINIMA or carro.rodas_no_chao < 3:
		_perto.clear()
		return 0.0
	var ganho := 0.0
	if carro.derrapando:
		ganho += POR_SEGUNDO_DRIFT * delta
	var space := carro.get_world_3d().direct_space_state
	if _no_vacuo(carro, space):
		ganho += POR_SEGUNDO_VACUO * delta
	ganho += _quase_batidas(carro, space)
	return ganho


## Outro carro logo à frente, na mesma direção.
func _no_vacuo(carro: Carro, space: PhysicsDirectSpaceState3D) -> bool:
	var m := carro.modelo if carro.modelo != null else ModeloCarro.new()
	var frente := -carro.global_transform.basis.z
	var origem := carro.global_transform * (m.posicao_carroceria - Vector3(0, 0, m.tamanho_carroceria.z * 0.5 + 0.1))
	var q := PhysicsRayQueryParameters3D.create(origem, origem + frente * DISTANCIA_VACUO, CAMADA_CARROS)
	q.exclude = [carro.get_rid()]
	var hit := space.intersect_ray(q)
	if hit.is_empty() or not (hit["collider"] is Carro):
		return false
	var outro := hit["collider"] as Carro
	return outro.linear_velocity.dot(frente) > 0.0


## Quase-batida: um carro entra na folga em volta da carroceria, com
## diferença de velocidade, e sai sem ter encostado.
func _quase_batidas(carro: Carro, space: PhysicsDirectSpaceState3D) -> float:
	var m := carro.modelo if carro.modelo != null else ModeloCarro.new()
	var margem := Vector3(MARGEM_QUASE_BATIDA * 2.0, 0.4, MARGEM_QUASE_BATIDA)
	var perto := _carros_em(carro, space, m.tamanho_carroceria + margem, m.posicao_carroceria)
	var encostados := _carros_em(carro, space, m.tamanho_carroceria + Vector3(0.15, 0.15, 0.15), m.posicao_carroceria)
	for rid: RID in perto:
		if not _perto.has(rid):
			var outro := perto[rid] as Carro
			var relativa := (carro.linear_velocity - outro.linear_velocity).length() * 3.6
			if relativa < VELOCIDADE_QUASE_BATIDA:
				continue
			_perto[rid] = false
		if encostados.has(rid):
			_perto[rid] = true
	var ganho := 0.0
	for rid: RID in _perto.keys():
		if not perto.has(rid):
			if not _perto[rid]:
				ganho += POR_QUASE_BATIDA
			_perto.erase(rid)
	return ganho


## Carros dentro de uma caixa presa ao carro: RID -> Carro.
func _carros_em(carro: Carro, space: PhysicsDirectSpaceState3D, tamanho: Vector3, centro: Vector3) -> Dictionary:
	var caixa := BoxShape3D.new()
	caixa.size = tamanho
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = caixa
	q.transform = carro.global_transform * Transform3D(Basis.IDENTITY, centro)
	q.collision_mask = CAMADA_CARROS
	q.exclude = [carro.get_rid()]
	var achados := {}
	for r in space.intersect_shape(q, 8):
		if r["collider"] is Carro:
			achados[r["rid"]] = r["collider"]
	return achados
