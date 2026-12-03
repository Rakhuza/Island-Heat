class_name Checkpoint
extends Area3D
## Área invisível que avisa quando um carro entra ou sai.
## Detecta apenas a camada dos carros (2).

signal carro_entrou(id: String, corpo: Node3D)
signal carro_saiu(id: String, corpo: Node3D)

## Altura do centro da área acima do marcador.
const ELEVACAO := 2.0

var id := ""


static func criar(id_checkpoint: String, posicao: Vector3, tamanho: Vector3) -> Checkpoint:
	var c := Checkpoint.new()
	c.id = id_checkpoint
	c.name = "Checkpoint_" + id_checkpoint
	c.position = posicao + Vector3.UP * ELEVACAO
	c.collision_layer = 0
	c.collision_mask = 2
	var col := CollisionShape3D.new()
	var forma := BoxShape3D.new()
	forma.size = tamanho
	col.shape = forma
	c.add_child(col)
	c.body_entered.connect(func(b: Node3D) -> void: c.carro_entrou.emit(c.id, b))
	c.body_exited.connect(func(b: Node3D) -> void: c.carro_saiu.emit(c.id, b))
	return c
