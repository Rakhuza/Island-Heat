class_name DescargaPosto
extends Patio
## A descarga de combustível de um posto (docs/carretas.md): as bocas dos
## tanques enterrados, numa ilha à direita da via de serviço. Com o tanque
## parado ao lado dela e os engates dele (do lado direito) perto das bocas, K
## liga a mangueira e a gasolina desce. A via passa a oeste (-X), para o norte
## (-Z), e a origem é a primeira boca, no chão.
##
## Contrato:
##   oferece  luzes (do Patio)
##   faz      diz às carretas com mangueira se elas estão na descarga
##            (Carreta.no_descarregador) e desenha a mangueira de quem a ligou

## Da boca à lateral direita da carreta (m), e quanto o engate pode ficar à
## frente ou atrás dela.
const ALCANCE := Vector2(0.3, 5.0)
const FOLGA_AO_LONGO := 3.0
const ALTURA_BOCA := 0.34
const RAIO_MANGUEIRA := 0.055
const LADOS := 8

const COR_ZARCAO := Color(0.8, 0.15, 0.12)
const COR_AMARELO := Color(0.95, 0.75, 0.1)
const CORES_BOCAS: Array[Color] = [Color(0.75, 0.08, 0.06), Color(0.9, 0.68, 0.1), Color(0.1, 0.42, 0.2), Color(0.1, 0.25, 0.6)]

var _mangueira := MeshInstance3D.new()
var _ligada: Carreta
## Quanto da mangueira está desenhado, e onde estava o engate.
var _feito := 0.0
var _engate := Vector3.ZERO


func _ready() -> void:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.05, 0.05, 0.055)
	m.roughness = 0.7
	_mangueira.material_override = m
	_mangueira.visible = false
	add_child(_mangueira)
	_montar()


func _physics_process(_delta: float) -> void:
	for no in get_tree().get_nodes_in_group(Carreta.GRUPO):
		var c := no as Carreta
		if c == null or not c.modelo.tem_mangueira():
			continue
		c.no_descarregador = _alcanca(c)
		if c.bocas_abertas and c.no_descarregador:
			_ligada = c


func _process(_delta: float) -> void:
	if _ligada == null:
		return
	var quanto := _ligada.mangueira_ligada() if is_instance_valid(_ligada) else 0.0
	if quanto <= 0.0 and not (is_instance_valid(_ligada) and _ligada.bocas_abertas):
		_ligada = null
		_mangueira.visible = false
		_feito = 0.0
		return
	var engate := to_local(_ligada.global_transform * _ligada.modelo.engate_descarga)
	if quanto > 0.0 and (quanto != _feito or engate.distance_to(_engate) > 0.02):
		_feito = quanto
		_engate = engate
		_mangueira.mesh = _malha(_caminho(engate, (global_basis.inverse() * _ligada.global_basis.x).normalized()), quanto)
		_mangueira.visible = true


## A boca do lado direito da carreta, ao alcance da mangueira.
func _alcanca(c: Carreta) -> bool:
	var p := c.global_transform.affine_inverse() * global_position
	var engate := c.modelo.engate_descarga
	var de_lado := p.x - engate.x
	return de_lado > ALCANCE.x and de_lado < ALCANCE.y and absf(p.z - engate.z) < FOLGA_AO_LONGO and absf(p.y) < 3.0


## Da boca do posto ao engate do tanque, pelo chão, com uma folga em S.
func _caminho(engate: Vector3, fora: Vector3) -> PackedVector3Array:
	var chao := RAIO_MANGUEIRA + 0.02
	var curva := Curve3D.new()
	curva.bake_interval = 0.08
	var perto := engate + fora * 0.55
	perto.y = chao
	var meio := Vector3(perto.x * 0.5, chao, perto.z * 0.5 + 0.45)
	curva.add_point(Vector3(0, ALTURA_BOCA, 0), Vector3.ZERO, Vector3(0, 0.22, 0))
	curva.add_point(Vector3(-0.42, chao, 0.08), Vector3(0.2, 0.12, 0), Vector3(-0.25, 0, 0.1))
	curva.add_point(meio, Vector3(0.35, 0, 0.12), Vector3(-0.35, 0, -0.12))
	curva.add_point(perto, Vector3(0.3, 0, 0), Vector3(-0.2, 0.0, 0))
	curva.add_point(engate, fora * 0.25, Vector3.ZERO)
	return curva.get_baked_points()


## O tubo pelos pontos, até a fração `quanto` do caminho.
func _malha(pontos: PackedVector3Array, quanto: float) -> ArrayMesh:
	var n := clampi(ceili(pontos.size() * quanto), 2, pontos.size())
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in n:
		var eixo := (pontos[mini(i + 1, n - 1)] - pontos[maxi(i - 1, 0)]).normalized()
		var u := eixo.cross(Vector3.UP if absf(eixo.y) < 0.95 else Vector3.FORWARD).normalized()
		var v := eixo.cross(u)
		for k in LADOS:
			var g := TAU * k / LADOS
			var normal := u * cos(g) + v * sin(g)
			st.set_normal(normal)
			st.add_vertex(pontos[i] + normal * RAIO_MANGUEIRA)
	for i in n - 1:
		for k in LADOS:
			var a := i * LADOS + k
			var b := i * LADOS + (k + 1) % LADOS
			for idx: int in [a, a + LADOS, b, b, a + LADOS, b + LADOS]:
				st.add_index(idx)
	return st.commit()


# ------------------------------------------------------------------ cenário

func _montar() -> void:
	# A ilha, com as quatro bocas: a da gasolina fica na origem.
	_caixa(Vector3(0.15, 0.06, -1.0), Vector3(1.1, 0.12, 3.6), COR_CONCRETO, false)
	for i in CORES_BOCAS.size():
		var p := Vector3(0, 0, -0.7 * i)
		_cilindro(p + Vector3(0, 0.16, 0), 0.17, 0.1, COR_ACO)
		_cilindro(p + Vector3(0, 0.25, 0), 0.085, 0.16, COR_ACO)
		_cilindro(p + Vector3(0, 0.33, 0), 0.11, 0.05, CORES_BOCAS[i])
	# Respiros dos tanques enterrados e as balizas em volta.
	for i in 3:
		_cilindro(Vector3(0.95, 2.0, -4.5 - i * 0.4), 0.04, 4.0, Color(0.8, 0.8, 0.8))
		_cilindro(Vector3(0.95, 4.02, -4.5 - i * 0.4), 0.09, 0.1, COR_ZARCAO)
	for z: float in [1.25, -3.25]:
		_caixa(Vector3(0.15, 0.45, z), Vector3(0.18, 0.9, 0.18), COR_AMARELO, true)
	# A placa, virada para quem chega da avenida.
	_caixa(Vector3(0.9, 1.5, -3.9), Vector3(0.1, 3.0, 0.1), COR_ACO, false)
	_caixa(Vector3(0.9, 3.2, -3.9), Vector3(2.3, 1.0, 0.08), COR_ZARCAO, false)
	_letreiro(Vector3(0.9, 3.42, -3.85), "DESCARGA", 34, 0.0)
	_letreiro(Vector3(0.9, 3.02, -3.85), "ENGATES À DIREITA", 18, 0.0)
	# Na via: a vaga do tanque e a linha em que os engates param.
	for x: float in [-6.45, -2.95]:
		_caixa(Vector3(x, 0.032, 0.5), Vector3(0.14, 0.02, 15.0), COR_AMARELO, false)
	_caixa(Vector3(-2.1, 0.034, 0), Vector3(1.5, 0.02, 0.35), CORES_BOCAS[0], false)
	var luz := OmniLight3D.new()
	luz.position = Vector3(0.6, 5.0, -1.0)
	luz.light_color = Color(0.95, 0.97, 1.0)
	luz.light_energy = 2.5
	luz.omni_range = 12.0
	luzes.append(luz)
	add_child(luz)
