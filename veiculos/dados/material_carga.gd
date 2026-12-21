class_name MaterialCarga
extends Resource
## Um material que um caminhão leva, a granel (terra, areia, pedra, soja), em
## paletes (carga geral) ou líquido (gasolina, água): o peso por metro cúbico e
## a aparência. Um arquivo por material em veiculos/dados/materiais/; o id é o
## nome do arquivo. Um líquido não vira monte no chão: o que cai dele molha
## (RastroMolhado).

const PASTA := "res://veiculos/dados/materiais/"

static var _todos: Dictionary = {}

## Nome como aparece numa frase ("12,4 t de areia").
@export var nome: String = ""
## Quilos por metro cúbico, solto.
@export var densidade: float = 1500.0
## Cor das placas e do material caindo.
@export var cor := Color(0.5, 0.35, 0.2)
@export var textura: Texture2D
## Escorre em vez de amontoar.
@export var liquido := false


func id() -> String:
	return resource_path.get_file().get_basename()


## Material opaco e fosco com a textura, para o monte e a carga.
func superficie(escala := 1.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = textura
	m.uv1_scale = Vector3.ONE * escala
	m.roughness = 1.0
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


## O material do id, ou null.
static func buscar(id_material: String) -> MaterialCarga:
	if id_material == "":
		return null
	if not _todos.has(id_material):
		var caminho := PASTA + id_material + ".tres"
		_todos[id_material] = load(caminho) if ResourceLoader.exists(caminho) else null
	return _todos[id_material] as MaterialCarga


## "12,4 t de areia".
static func descrever(kg: float, id_material: String) -> String:
	var m := buscar(id_material)
	return "%s t de %s" % [("%.1f" % (kg / 1000.0)).replace(".", ","), m.nome if m != null else id_material]
