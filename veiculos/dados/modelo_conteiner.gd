class_name ModeloConteiner
extends Resource
## Um contêiner de 40 pés (docs/carretas.md): o armador, a cor e o peso, com o
## que leva dentro. Todos usam o mesmo conteiner.glb, tingido na cor dele e com
## a marca dele à mostra. Um arquivo por contêiner em
## veiculos/dados/conteineres/; o id é o nome do arquivo, e existe um de cada.
##
## Contrato: ids(); buscar(id) (null = não existe); visual() (um nó novo, com a origem
## no centro do fundo, o comprimento em Z e as portas em +Z); descrever();
## TAMANHO e colisao() servem à carreta, à pilha e ao pórtico.

const PASTA := "res://veiculos/dados/conteineres/"
const CENA := preload("res://assets/modelos/carretas/conteiner.glb")
const TAMANHO := Vector3(2.438, 2.591, 12.192)

static var _todos: Dictionary = {}

## Como aparece numa frase ("contêiner da Portomar").
@export var armador: String = ""
## Qual marca do modelo mostrar (armador_1, armador_2…).
@export var marca: int = 1
@export var cor := Color(0.6, 0.6, 0.6)
## Peso total, em kg: a caixa vazia pesa 3.800.
@export var peso: float = 24000.0

## Os materiais tingidos (nome no modelo → material), feitos uma vez só.
var _tinta: Dictionary = {}


func id() -> String:
	return resource_path.get_file().get_basename()


## Os ids de todos, em ordem.
static func ids() -> Array[String]:
	var lista: Array[String] = []
	for arquivo: String in ResourceLoader.list_directory(PASTA):
		if arquivo.ends_with(".tres") or arquivo.ends_with(".res"):
			lista.append(arquivo.get_basename())
	lista.sort()
	return lista


static func buscar(id_conteiner: String) -> ModeloConteiner:
	if id_conteiner == "":
		return null
	if not _todos.has(id_conteiner):
		var caminho := PASTA + id_conteiner + ".tres"
		_todos[id_conteiner] = load(caminho) if ResourceLoader.exists(caminho) else null
	return _todos[id_conteiner] as ModeloConteiner


## "contêiner da Portomar, 24,0 t".
func descrever() -> String:
	return "contêiner da %s, %s t" % [armador, ("%.1f" % (peso / 1000.0)).replace(".", ",")]


func visual() -> Node3D:
	var v := CENA.instantiate() as Node3D
	v.name = "VisualConteiner"
	for no in v.find_children("*", "MeshInstance3D", true, false):
		var malha := no as MeshInstance3D
		if String(malha.name).begins_with("armador_"):
			malha.visible = String(malha.name) == "armador_%d" % marca
			continue
		for i in malha.mesh.get_surface_count():
			var m := malha.mesh.surface_get_material(i) as StandardMaterial3D
			if m != null and m.resource_name.begins_with("pintura"):
				malha.set_surface_override_material(i, _tingir(m))
	return v


static func colisao() -> BoxShape3D:
	var caixa := BoxShape3D.new()
	caixa.size = TAMANHO
	return caixa


func _tingir(m: StandardMaterial3D) -> StandardMaterial3D:
	if not _tinta.has(m.resource_name):
		var novo := m.duplicate() as StandardMaterial3D
		novo.albedo_color = m.albedo_color * cor
		_tinta[m.resource_name] = novo
	return _tinta[m.resource_name]
