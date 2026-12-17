class_name CacambasMundo
extends Node3D
## As caçambas de entulho no chão. Quem as tira e põe é o Poliguindaste.
##
## Contrato: largar(entulho, lugar) (ligado a Carro.largou_cacamba);
## para_lista() e restaurar() (o save, seção "obras"); mudou (uma foi pegada,
## largada ou empurrada e já parou: hora de gravar, junto com a frota).

signal mudou

## Uma caçamba empurrada mais que isto (m) conta como fora do lugar salvo.
const MEXEU := 0.3

var cacambas: Array[CacambaEntulho] = []

## Onde cada uma estava na última gravação (id da instância -> posição).
var _salvas: Dictionary = {}
var _t := 0.0


func largar(entulho: float, lugar: Transform3D) -> void:
	_por(entulho, lugar)
	mudou.emit()


func para_lista() -> Array:
	var lista: Array = []
	for c in cacambas:
		var p := c.global_position
		var q := c.global_basis.get_rotation_quaternion()
		lista.append({"entulho": c.entulho, "posicao": [p.x, p.y, p.z], "giro": [q.x, q.y, q.z, q.w]})
		_salvas[c.get_instance_id()] = p
	return lista


func restaurar(lista: Array) -> void:
	for d: Variant in lista:
		if not d is Dictionary:
			continue
		var p: Array = d.get("posicao", [])
		var q: Array = d.get("giro", [])
		if p.size() != 3 or q.size() != 4:
			continue
		var giro := Quaternion(float(q[0]), float(q[1]), float(q[2]), float(q[3]))
		if giro.length_squared() < 0.5:
			continue
		_por(float(d.get("entulho", 0.0)), Transform3D(Basis(giro.normalized()), Vector3(float(p[0]), float(p[1]), float(p[2]))))


func _por(entulho: float, lugar: Transform3D) -> void:
	var c := CacambaEntulho.criar(entulho)
	add_child(c, true)
	c.global_transform = lugar.orthonormalized()
	cacambas.append(c)
	_salvas[c.get_instance_id()] = lugar.origin
	c.recolhida.connect(func() -> void:
		cacambas.erase(c)
		_salvas.erase(c.get_instance_id())
		mudou.emit())


func _physics_process(delta: float) -> void:
	_t -= delta
	if _t > 0.0:
		return
	_t = 1.0
	for c in cacambas:
		if c.sleeping and c.global_position.distance_to(_salvas[c.get_instance_id()]) > MEXEU:
			mudou.emit()
			return
