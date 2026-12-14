class_name PostesIlha
extends Node3D
## Os postes das ruas, avenidas e vias de paralelepípedo da ilha, com a luz
## que acende à noite (nas horas do CicloDiaNoite).
##
## Cada poste tem três partes, todas em MultiMesh por bloco de
## TAMANHO_BLOCO_M: a coluna com o braço, a luminária (que brilha à noite) e
## uma mancha de luz no asfalto (um quadrado com degradê, somado à cor da
## pista, que só aparece à noite). Luzes de verdade (OmniLight3D) são caras
## aos milhares, então só LUZES_REAIS delas existem: a cada
## INTERVALO_LUZES_S, vão para os postes mais perto da câmera.
##
## Os postes ficam na calçada, junto ao meio-fio, e param no raio de cada
## cruzamento. Nas avenidas, dos dois lados; nas ruas, alternando os lados.
##
## Contrato: montar(vias) depois de ViasIlha.montar(). quantidade e
## posicao_lampada(i) para os testes; acesas diz se a luz está ligada.

const TAMANHO_BLOCO_M := 512.0
## Distância entre postes do mesmo lado, por tipo de via.
const ESPACO_M := {"avenida": 38.0, "rua": 34.0, "paralelepipedo": 40.0}
const DOS_DOIS_LADOS := {"avenida": true}
## Quanto o pé do poste fica além da borda da pista (na calçada; nas vias sem
## calçada, no acostamento).
const AFASTAMENTO_M := 0.8
const AFASTAMENTO_SEM_CALCADA_M := 1.2
const ALTURA_M := 7.5
const BRACO_M := 1.8
const ALCANCE_POSTES_M := 1500.0
const ALCANCE_LAMPADAS_M := 3500.0
const ALCANCE_MANCHAS_M := 700.0
const MANCHA_M := 15.0
const MANCHA_ACIMA_M := 0.05

const LUZES_REAIS := 24
const RAIO_LUZES_REAIS_M := 180.0
const INTERVALO_LUZES_S := 0.25
const COR_LUZ := Color(1.0, 0.72, 0.4)
const ENERGIA_LUZ := 3.0
const ALCANCE_LUZ_M := 24.0
const COR_POSTE := Color(0.28, 0.28, 0.3)

var acesas := false
var _lampadas := PackedVector3Array()
## Célula de 64 m -> índices de _lampadas, para achar as mais perto da câmera.
var _celulas := {}
var _luzes: Array[OmniLight3D] = []
var _material_lampada: StandardMaterial3D
var _manchas: Array[MultiMeshInstance3D] = []
var _espera := 0.0


class Bloco:
	var postes: Array[Transform3D] = []
	var lampadas: Array[Transform3D] = []
	var manchas: Array[Transform3D] = []


var quantidade: int:
	get:
		return _lampadas.size()


func montar(vias: ViasIlha) -> void:
	var blocos := {}
	for i in vias.quantidade:
		var v := vias.via(i)
		var tipo := str(v["tipo"])
		if not ESPACO_M.has(tipo):
			continue
		var estilo: Dictionary = ViasIlha.ESTILOS[tipo]
		var borda := float(v["largura"]) / 2.0
		if estilo.get("meio_fio", false):
			borda += ViasIlha.MEIO_FIO_LARGURA_M + AFASTAMENTO_M
		else:
			borda += AFASTAMENTO_SEM_CALCADA_M
		var calcada := ViasIlha.MEIO_FIO_ALTURA_M if estilo.get("meio_fio", false) else 0.0
		var cruz: Array = v["cruzamento"]
		var comp := float(v["comprimento"])
		var espaco: float = ESPACO_M[tipo]
		var dois_lados: bool = DOS_DOIS_LADOS.get(tipo, false)
		var s := float(cruz[0]) + espaco / 3.0
		var k := 0
		while s < comp - float(cruz[1]) - 2.0:
			var lados := [-1.0, 1.0] if dois_lados else [1.0 if k % 2 == 0 else -1.0]
			for lado: float in lados:
				# Nas avenidas, os dois lados ficam desencontrados.
				var s_lado := s + (espaco / 2.0 if dois_lados and lado < 0.0 else 0.0)
				if s_lado < comp - float(cruz[1]) - 2.0:
					_poste(vias, v, s_lado, lado, borda, calcada, blocos)
			s += espaco / (1.0 if dois_lados else 2.0)
			k += 1
	_criar_blocos(blocos)
	_criar_luzes()
	if not Eventos.hora_mudou.is_connected(_aplicar_hora):
		Eventos.hora_mudou.connect(_aplicar_hora)
	_aplicar_hora(Relogio.hora)


## Posição da luminária do poste i.
func posicao_lampada(i: int) -> Vector3:
	return _lampadas[i]


## As luzes de verdade que estão acesas agora (para os testes).
func luzes_reais_acesas() -> int:
	return _luzes.filter(func(l: OmniLight3D) -> bool: return l.visible).size()


func _poste(vias: ViasIlha, v: Dictionary, s: float, lado: float, borda: float, calcada: float, blocos: Dictionary) -> void:
	var eixo := vias.ponto_em(v, s)
	var direita := vias.direita_em(v, s)
	var pe := eixo + direita * lado * borda + Vector3.UP * calcada
	# O braço aponta para o meio da pista.
	var para_pista := -direita * lado
	var base := Basis(para_pista, Vector3.UP, para_pista.cross(Vector3.UP))
	var lampada := pe + para_pista * BRACO_M + Vector3.UP * ALTURA_M
	var chave := Vector2i(floori(pe.x / TAMANHO_BLOCO_M), floori(pe.z / TAMANHO_BLOCO_M))
	if not blocos.has(chave):
		blocos[chave] = Bloco.new()
	var bloco: Bloco = blocos[chave]
	bloco.postes.append(Transform3D(base, pe))
	bloco.lampadas.append(Transform3D(base, lampada))
	var chao := eixo.y + MANCHA_ACIMA_M
	bloco.manchas.append(Transform3D(Basis(), Vector3(lampada.x, chao, lampada.z)))
	var i := _lampadas.size()
	_lampadas.append(lampada)
	var celula := Vector2i(floori(lampada.x / 64.0), floori(lampada.z / 64.0))
	if not _celulas.has(celula):
		_celulas[celula] = PackedInt32Array()
	var lista: PackedInt32Array = _celulas[celula]
	lista.append(i)
	_celulas[celula] = lista


func _criar_blocos(blocos: Dictionary) -> void:
	var material_poste := StandardMaterial3D.new()
	material_poste.albedo_color = COR_POSTE
	material_poste.roughness = 0.6
	var malha_poste := _malha_poste(material_poste)

	_material_lampada = StandardMaterial3D.new()
	_material_lampada.albedo_color = Color(0.85, 0.85, 0.8)
	_material_lampada.emission_enabled = true
	_material_lampada.emission = COR_LUZ
	var malha_lampada := BoxMesh.new()
	malha_lampada.size = Vector3(0.7, 0.16, 0.35)
	malha_lampada.material = _material_lampada

	var material_mancha := StandardMaterial3D.new()
	material_mancha.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material_mancha.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material_mancha.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	material_mancha.albedo_color = Color(COR_LUZ.r, COR_LUZ.g, COR_LUZ.b, 0.55)
	var degrade := GradientTexture2D.new()
	degrade.fill = GradientTexture2D.FILL_RADIAL
	degrade.fill_from = Vector2(0.5, 0.5)
	degrade.fill_to = Vector2(0.5, 0.0)
	var cores := Gradient.new()
	cores.set_color(0, Color.WHITE)
	cores.set_color(1, Color(1, 1, 1, 0))
	cores.add_point(0.45, Color(1, 1, 1, 0.45))
	degrade.gradient = cores
	material_mancha.albedo_texture = degrade
	var malha_mancha := PlaneMesh.new()
	malha_mancha.size = Vector2(MANCHA_M, MANCHA_M)
	malha_mancha.material = material_mancha

	for chave: Vector2i in blocos:
		var bloco: Bloco = blocos[chave]
		var centro := Vector3((chave.x + 0.5) * TAMANHO_BLOCO_M, 0.0, (chave.y + 0.5) * TAMANHO_BLOCO_M)
		_multi("Postes_%d_%d" % [chave.x, chave.y], malha_poste, bloco.postes, centro, ALCANCE_POSTES_M, true)
		_multi("Lampadas_%d_%d" % [chave.x, chave.y], malha_lampada, bloco.lampadas, centro, ALCANCE_LAMPADAS_M, false)
		_manchas.append(_multi("Manchas_%d_%d" % [chave.x, chave.y], malha_mancha, bloco.manchas, centro, ALCANCE_MANCHAS_M, false))


## Coluna e braço numa malha só, com o pé na origem e o braço para +X.
func _malha_poste(material: Material) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var coluna := BoxMesh.new()
	coluna.size = Vector3(0.18, ALTURA_M, 0.18)
	st.append_from(coluna, 0, Transform3D(Basis(), Vector3(0, ALTURA_M / 2.0, 0)))
	var braco := BoxMesh.new()
	braco.size = Vector3(BRACO_M + 0.1, 0.12, 0.12)
	st.append_from(braco, 0, Transform3D(Basis(), Vector3(BRACO_M / 2.0, ALTURA_M + 0.06, 0)))
	st.set_material(material)
	return st.commit()


func _multi(nome: String, malha: Mesh, lista: Array[Transform3D], centro: Vector3, alcance: float,
		sombra: bool) -> MultiMeshInstance3D:
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.mesh = malha
	multi.instance_count = lista.size()
	for i in lista.size():
		multi.set_instance_transform(i, Transform3D(lista[i].basis, lista[i].origin - centro))
	var instancia := MultiMeshInstance3D.new()
	instancia.name = nome
	instancia.multimesh = multi
	instancia.position = centro
	instancia.visibility_range_end = alcance
	instancia.visibility_range_end_margin = 100.0
	if not sombra:
		instancia.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(instancia)
	return instancia


func _criar_luzes() -> void:
	for i in LUZES_REAIS:
		var luz := OmniLight3D.new()
		luz.name = "Luz%d" % i
		luz.light_color = COR_LUZ
		luz.light_energy = ENERGIA_LUZ
		luz.omni_range = ALCANCE_LUZ_M
		luz.omni_attenuation = 1.2
		luz.visible = false
		add_child(luz)
		_luzes.append(luz)


func _aplicar_hora(hora: float) -> void:
	acesas = hora >= CicloDiaNoite.ACENDER or hora < CicloDiaNoite.APAGAR
	if _material_lampada != null:
		_material_lampada.emission_energy_multiplier = 4.0 if acesas else 0.0
	for m in _manchas:
		m.visible = acesas
	if acesas:
		_distribuir_luzes()
	else:
		for l in _luzes:
			l.visible = false


func _process(delta: float) -> void:
	if not acesas:
		return
	_espera -= delta
	if _espera <= 0.0:
		_espera = INTERVALO_LUZES_S
		_distribuir_luzes()


## Põe as luzes de verdade nos postes mais perto da câmera.
func _distribuir_luzes() -> void:
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	if camera == null or _luzes.is_empty():
		return
	var c := camera.global_position
	var r := RAIO_LUZES_REAIS_M
	var perto: Array = []
	for cx in range(floori((c.x - r) / 64.0), floori((c.x + r) / 64.0) + 1):
		for cz in range(floori((c.z - r) / 64.0), floori((c.z + r) / 64.0) + 1):
			var lista: PackedInt32Array = _celulas.get(Vector2i(cx, cz), PackedInt32Array())
			for i in lista:
				var d := _lampadas[i].distance_squared_to(c)
				if d < r * r:
					perto.append([d, i])
	perto.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for k in _luzes.size():
		var luz := _luzes[k]
		if k < perto.size():
			luz.global_position = _lampadas[int(perto[k][1])] + Vector3.DOWN * 0.3
			luz.visible = true
		else:
			luz.visible = false
