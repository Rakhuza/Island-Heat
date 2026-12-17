class_name MonteCarga
extends StaticBody3D
## Um monte de material (terra, areia ou pedra) no chão: cresce conforme cai
## mais em cima e, depois de pronto, é um morrinho de terra que se sobe de
## carro. O tamanho sai do peso: um cone com a inclinação natural do material.
##
## Contrato: criar(material, kg) antes de pôr na cena; somar(kg); solido
## (colide; enquanto o caminhão despeja, não, para não empurrá-lo); raio().

## Altura ÷ raio do monte (uns 29 graus).
const INCLINACAO := 0.55

static var _malha: ArrayMesh

var material := ""
var kg := 0.0
var solido := false:
	set(valor):
		solido = valor
		if _colisao != null:
			_atualizar_colisao()

var _visual: MeshInstance3D
var _colisao: CollisionShape3D


static func criar(de_que: String, quilos: float) -> MonteCarga:
	var m := MonteCarga.new()
	m.material = de_que
	m.kg = quilos
	return m


func _ready() -> void:
	collision_layer = 1
	collision_mask = 0
	set_meta("piso", Pisos.TERRA)
	_visual = MeshInstance3D.new()
	_visual.mesh = malha_unitaria()
	var dele := MaterialCarga.buscar(material)
	if dele != null:
		_visual.material_override = dele.superficie(3.0)
	add_child(_visual)
	_colisao = CollisionShape3D.new()
	add_child(_colisao)
	_visual.scale = _escala()
	_atualizar_colisao()


func somar(quilos: float) -> void:
	kg += quilos
	if _visual != null:
		_visual.scale = _escala()


## Raio do monte, em metros: volume do cone = π r² (INCLINACAO r) ÷ 3.
func raio() -> float:
	var dele := MaterialCarga.buscar(material)
	var volume := kg / (dele.densidade if dele != null else 1500.0)
	return pow(3.0 * volume / (PI * INCLINACAO), 1.0 / 3.0)


func _escala() -> Vector3:
	var r := maxf(raio(), 0.05)
	return Vector3(r, r * INCLINACAO, r)


func _atualizar_colisao() -> void:
	_colisao.disabled = not solido
	if not solido:
		return
	var escala := _escala()
	var faces := malha_unitaria().get_faces()
	for i in faces.size():
		faces[i] *= escala
	var forma := ConcavePolygonShape3D.new()
	forma.set_faces(faces)
	_colisao.shape = forma


## Monte de raio e altura 1, de topo arredondado e beirada irregular.
static func malha_unitaria() -> ArrayMesh:
	if _malha != null:
		return _malha
	var aneis := 7
	var lados := 22
	var ruido := RandomNumberGenerator.new()
	ruido.seed = 4
	var pontos: Array[PackedVector3Array] = []
	for a in aneis + 1:
		var linha := PackedVector3Array()
		var t := float(a) / aneis
		for l in lados:
			var ang := TAU * l / lados
			var r := t * (1.0 + (ruido.randf_range(-0.07, 0.07) if a > 1 else 0.0))
			# Cone com o topo redondo; a beirada entra um pouco no chão.
			var y := 1.0 - t - 0.16 * exp(-t * 9.0) if a < aneis else -0.06
			if a > 0 and a < aneis:
				y += ruido.randf_range(-0.03, 0.03)
			linha.append(Vector3(cos(ang) * r, y, sin(ang) * r))
		pontos.append(linha)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for a in aneis:
		for l in lados:
			var m := (l + 1) % lados
			var q := [pontos[a][l], pontos[a][m], pontos[a + 1][m], pontos[a + 1][l]]
			for i: int in ([0, 2, 1, 0, 3, 2] if a > 0 else [0, 3, 2]):
				var p: Vector3 = q[i]
				st.set_uv(Vector2(p.x, p.z))
				st.add_vertex(p)
	st.index()
	st.generate_normals()
	_malha = st.commit()
	return _malha
