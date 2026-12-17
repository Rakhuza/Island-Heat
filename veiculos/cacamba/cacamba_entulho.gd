class_name CacambaEntulho
extends RigidBody3D
## Uma caçamba de entulho no chão (docs/caminhoes.md): um corpo solto, pesado,
## que fica onde foi deixado e que um carro empurra se bater. O Poliguindaste a
## leva: em cima do caminhão ela deixa de ser um corpo e vira estado dele (o
## CarroVisual a desenha com visual()); ao largar, o caminhão emite
## Carro.largou_cacamba e o CacambasMundo cria outra igual.
##
## Contrato: criar(entulho) antes de pôr na cena; entulho (kg, 0 = vazia);
## prender(sim) a deixa parada enquanto o braço vem; recolher() a tira do
## mundo e emite recolhida; procurar(ponto, raio) acha a mais perto;
## forma(), visual(entulho) e acertar_visual() servem também ao caminhão.

signal recolhida

const CENA := preload("res://assets/modelos/obras/cacamba_entulho.glb")
const GRUPO := "cacambas"
const MASSA_VAZIA := 500.0
const ENTULHO_MAXIMO := 5500.0
## Medidas do modelo (a origem é o centro do fundo): meia largura, meio
## comprimento embaixo e na borda, e altura.
const MEIA_LARGURA := 0.90
const MEIO_FUNDO := 0.86
const MEIO_TOPO := 1.47
const ALTURA := 1.28

static var _forma: ConvexPolygonShape3D

var entulho := 0.0


static func criar(kg: float) -> CacambaEntulho:
	var c := CacambaEntulho.new()
	c.name = "Cacamba"
	c.entulho = clampf(kg, 0.0, ENTULHO_MAXIMO)
	return c


func _ready() -> void:
	add_to_group(GRUPO)
	collision_layer = 2 # como os veículos
	collision_mask = 1 | 2
	mass = MASSA_VAZIA + entulho
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3(0, 0.55, 0)
	var atrito := PhysicsMaterial.new()
	atrito.friction = 0.9
	physics_material_override = atrito
	freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	var col := CollisionShape3D.new()
	col.shape = forma()
	add_child(col)
	add_child(visual(entulho))


func prender(sim: bool) -> void:
	freeze = sim
	if not sim:
		sleeping = false


func recolher() -> void:
	remove_from_group(GRUPO)
	recolhida.emit()
	queue_free()


## A caçamba no chão mais perto do ponto, até o raio; null se não há.
static func procurar(ponto: Vector3, raio: float) -> CacambaEntulho:
	var melhor: CacambaEntulho = null
	var menor := raio
	for no in (Engine.get_main_loop() as SceneTree).get_nodes_in_group(GRUPO):
		var c := no as CacambaEntulho
		var d := c.global_position.distance_to(ponto)
		if d < menor:
			menor = d
			melhor = c
	return melhor


## O barco: fundo curto, borda comprida.
static func forma() -> ConvexPolygonShape3D:
	if _forma == null:
		var pontos := PackedVector3Array()
		for x: float in [-MEIA_LARGURA, MEIA_LARGURA]:
			for z: float in [-1.0, 1.0]:
				pontos.append(Vector3(x, 0.0, z * MEIO_FUNDO))
				pontos.append(Vector3(x, ALTURA, z * MEIO_TOPO))
		_forma = ConvexPolygonShape3D.new()
		_forma.points = pontos
	return _forma


static func visual(kg: float) -> Node3D:
	var v := CENA.instantiate() as Node3D
	v.name = "VisualCacamba"
	acertar_visual(v, kg)
	return v


## O monte de entulho na altura da carga e, como a caçamba estreita para baixo,
## no comprimento que ela tem nessa altura.
static func acertar_visual(v: Node3D, kg: float) -> void:
	var monte := v.find_child("entulho", true, false) as Node3D
	if monte == null:
		return
	monte.visible = kg > 50.0
	var y := lerpf(0.35, 1.0, clampf(kg / ENTULHO_MAXIMO, 0.0, 1.0))
	monte.scale = Vector3(1.0, y, 0.62 + 0.38 * y)


## "caçamba vazia" ou "caçamba com 5,5 t de entulho".
static func descrever(kg: float) -> String:
	if kg <= 50.0:
		return "caçamba vazia"
	return "caçamba com %s t de entulho" % ("%.1f" % (kg / 1000.0)).replace(".", ",")
