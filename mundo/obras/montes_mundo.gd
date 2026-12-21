class_name MontesMundo
extends Node3D
## Os montes que os caminhões despejaram no chão. Quem cai perto de um monte
## do mesmo material aumenta esse; senão, começa outro. O monte só fica sólido
## quando ninguém está em cima nem colado nele. Passando de MAXIMO, o mais
## antigo some.
##
## Contrato: despejar(material, kg, ponto) (ligado a Carro.despejou; um
## material líquido não vira monte, e quem cuida dele é o RastroMolhado);
## veiculos (função que dá os carros a esperar); para_lista() e restaurar()
## (o save, seção "obras"); mudou (um monte ficou pronto: hora de gravar).

signal mudou

const MAXIMO := 14
## Um punhado a até esta distância (m) da beirada cai no mesmo monte.
const FOLGA_MESMO := 0.8
## O monte endurece com os veículos a mais que isto (m) da beirada dele.
const FOLGA_SOLIDO := 3.2

## Devolve os carros que não podem ficar dentro de um monte sólido.
var veiculos := Callable()
var montes: Array[MonteCarga] = []

var _t := 0.0


func despejar(material: String, kg: float, ponto: Vector3) -> void:
	var dele := MaterialCarga.buscar(material)
	if dele == null or dele.liquido:
		return
	for m in montes:
		if m.material == material and not m.solido and _no_plano(m.global_position, ponto) < m.raio() + FOLGA_MESMO:
			m.somar(kg)
			return
	for m in montes:
		if m.material == material and _no_plano(m.global_position, ponto) < m.raio() * 0.7:
			m.solido = false
			m.somar(kg)
			return
	var chao := _chao(ponto)
	if chao == Vector3.INF:
		return
	_por(MonteCarga.criar(material, kg), chao)


func para_lista() -> Array:
	var lista: Array = []
	for m in montes:
		var p := m.global_position
		lista.append({"material": m.material, "kg": m.kg, "posicao": [p.x, p.y, p.z]})
	return lista


func restaurar(lista: Array) -> void:
	for d: Variant in lista:
		if not d is Dictionary or MaterialCarga.buscar(str(d.get("material", ""))) == null:
			continue
		var p: Array = d.get("posicao", [])
		if p.size() == 3:
			_por(MonteCarga.criar(str(d["material"]), float(d.get("kg", 0.0))), Vector3(p[0], p[1], p[2]))


func _por(m: MonteCarga, lugar: Vector3) -> void:
	add_child(m)
	m.global_position = lugar
	montes.append(m)
	if montes.size() > MAXIMO:
		var velho: MonteCarga = montes.pop_front()
		velho.queue_free()


func _physics_process(delta: float) -> void:
	_t -= delta
	if _t > 0.0:
		return
	_t = 0.5
	var carros: Array = veiculos.call() if veiculos.is_valid() else []
	for m in montes:
		if m.solido:
			continue
		var livre := true
		for c: Node3D in carros:
			# Os eixos do carro, não só o meio: um caminhão é comprido.
			for z: float in [-3.0, 0.0, 3.0]:
				livre = livre and _no_plano(m.global_position, c.global_transform * Vector3(0, 0, z)) > m.raio() + FOLGA_SOLIDO
		if livre:
			m.solido = true
			mudou.emit()


## O chão sob o ponto (sem contar veículos nem outros montes), ou INF.
func _chao(ponto: Vector3) -> Vector3:
	var fora: Array[RID] = []
	for m in montes:
		fora.append(m.get_rid())
	var q := PhysicsRayQueryParameters3D.create(ponto + Vector3.UP * 2.0, ponto + Vector3.DOWN * 12.0, 1, fora)
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	return r["position"] if not r.is_empty() else Vector3.INF


func _no_plano(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()
