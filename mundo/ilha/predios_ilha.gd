class_name PrediosIlha
extends Node3D
## As construções da ilha em graybox: uma caixa por prédio, galpão, casa ou
## sítio, montadas a partir de assets/terreno/predios.json (gerado por
## ferramentas/mapa/gerar_predios.py, ao longo das vias e no miolo dos
## quarteirões). Nenhuma fica sobre uma via; a base desce até o ponto mais
## baixo do terreno sob ela.
##
## A ilha é dividida em blocos de TAMANHO_BLOCO_M: cada bloco tem um
## MultiMeshInstance3D (uma caixa com a cor de cada construção), que some a
## ALCANCE_M, e um StaticBody3D com a colisão de todas as caixas dele.
## O shader (predios_ilha.gdshader) desenha janelas nos prédios e nas casas,
## e parte delas acende à noite (nas horas do CicloDiaNoite).
##
## Contrato: montar(terreno) cria tudo com as coordenadas do TerrenoIlha já
## carregado. quantidade, quantidade_do_tipo(tipo) e caixa(i) para os testes.

const ARQUIVO := "res://assets/terreno/predios.json"
const TAMANHO_BLOCO_M := 512.0
const ALCANCE_M := 4000.0
const SEMENTE := 23
const SHADER := preload("res://mundo/ilha/predios_ilha.gdshader")

## Tipos gravados no JSON (iguais aos do gerar_predios.py).
enum Tipo { PREDIO, GALPAO, CASA, SITIO }

## Cores de cada tipo; cada construção sorteia uma delas e um tom.
const CORES := {
	Tipo.PREDIO: [Color(0.78, 0.76, 0.72), Color(0.66, 0.66, 0.68), Color(0.82, 0.78, 0.66),
			Color(0.56, 0.58, 0.62), Color(0.74, 0.68, 0.62)],
	Tipo.GALPAO: [Color(0.55, 0.6, 0.66), Color(0.64, 0.64, 0.6), Color(0.48, 0.52, 0.5)],
	Tipo.CASA: [Color(0.9, 0.84, 0.7), Color(0.84, 0.66, 0.54), Color(0.92, 0.9, 0.86),
			Color(0.72, 0.8, 0.72), Color(0.86, 0.74, 0.5)],
	Tipo.SITIO: [Color(0.62, 0.22, 0.18), Color(0.86, 0.82, 0.72)],
}

## Uma caixa por construção: Transform3D de uma caixa de 1 m centrada.
var _caixas: Array[Transform3D] = []
var _tipos := PackedByteArray()


class Bloco:
	var transformacoes: Array[Transform3D] = []
	var cores := PackedColorArray()
	var dados := PackedColorArray() ## r: tipo / 3; g: semente das janelas


var _material: ShaderMaterial


var quantidade: int:
	get:
		return _caixas.size()


func montar(terreno: TerrenoIlha) -> void:
	var texto := FileAccess.get_file_as_string(ARQUIVO)
	var dados: Variant = JSON.parse_string(texto)
	if not dados is Dictionary:
		push_warning("PrediosIlha: sem %s; a ilha fica sem construções." % ARQUIVO)
		return
	var sorteio := RandomNumberGenerator.new()
	sorteio.seed = SEMENTE
	var blocos := {}
	for p: Array in dados.get("predios", []):
		var tipo := int(p[7])
		var t := _transformacao(terreno, p)
		_caixas.append(t)
		_tipos.append(tipo)
		var chave := Vector2i(floori(t.origin.x / TAMANHO_BLOCO_M), floori(t.origin.z / TAMANHO_BLOCO_M))
		if not blocos.has(chave):
			blocos[chave] = Bloco.new()
		var bloco: Bloco = blocos[chave]
		bloco.transformacoes.append(t)
		var paleta: Array = CORES.get(tipo, CORES[Tipo.PREDIO])
		var cor: Color = paleta[sorteio.randi() % paleta.size()]
		bloco.cores.append(cor.darkened(sorteio.randf_range(0.0, 0.15)))
		bloco.dados.append(Color(tipo / 3.0, sorteio.randf(), 0.0, 0.0))
	_criar_blocos(blocos)
	if not Eventos.hora_mudou.is_connected(_aplicar_hora):
		Eventos.hora_mudou.connect(_aplicar_hora)
	_aplicar_hora(Relogio.hora)


## Quanto das janelas está aceso (0 de dia, 1 à noite).
func noite() -> float:
	return float(_material.get_shader_parameter("noite")) if _material != null else 0.0


func _aplicar_hora(hora: float) -> void:
	if _material != null:
		var acesas := hora >= CicloDiaNoite.ACENDER or hora < CicloDiaNoite.APAGAR
		_material.set_shader_parameter("noite", 1.0 if acesas else 0.0)


func quantidade_do_tipo(tipo: Tipo) -> int:
	return _tipos.count(tipo)


## A caixa da construção i (escala = frente, altura e fundo; origem no centro).
func caixa(i: int) -> Transform3D:
	return _caixas[i]


## [coluna, linha, rumo_graus, frente, fundo, base, altura, tipo] -> caixa de 1 m esticada.
func _transformacao(terreno: TerrenoIlha, p: Array) -> Transform3D:
	var centro := terreno.pixel_para_mundo(Vector2(float(p[0]), float(p[1])))
	var rumo := deg_to_rad(float(p[2]))
	var frente := Vector3(cos(rumo), 0.0, sin(rumo))
	var fundo := Vector3(-sin(rumo), 0.0, cos(rumo))
	var altura := float(p[6])
	var base := Basis(frente * float(p[3]), Vector3.UP * altura, fundo * float(p[4]))
	return Transform3D(base, Vector3(centro.x, float(p[5]) + altura / 2.0, centro.z))


func _criar_blocos(blocos: Dictionary) -> void:
	var caixa_1m := BoxMesh.new()
	_material = ShaderMaterial.new()
	_material.shader = SHADER
	caixa_1m.material = _material
	# Faces de uma caixa de 1 m, para a colisão.
	var faces_1m := caixa_1m.get_faces()
	for chave: Vector2i in blocos:
		var bloco: Bloco = blocos[chave]
		var centro := Vector3((chave.x + 0.5) * TAMANHO_BLOCO_M, 0.0, (chave.y + 0.5) * TAMANHO_BLOCO_M)
		var multi := MultiMesh.new()
		multi.transform_format = MultiMesh.TRANSFORM_3D
		multi.use_colors = true
		multi.use_custom_data = true
		multi.mesh = caixa_1m
		multi.instance_count = bloco.transformacoes.size()
		var faces := PackedVector3Array()
		faces.resize(faces_1m.size() * bloco.transformacoes.size())
		var k := 0
		for i in bloco.transformacoes.size():
			var t := bloco.transformacoes[i]
			multi.set_instance_transform(i, Transform3D(t.basis, t.origin - centro))
			multi.set_instance_color(i, bloco.cores[i])
			multi.set_instance_custom_data(i, bloco.dados[i])
			for v in faces_1m:
				faces[k] = t * v
				k += 1
		var instancia := MultiMeshInstance3D.new()
		instancia.name = "Predios_%d_%d" % [chave.x, chave.y]
		instancia.multimesh = multi
		instancia.position = centro
		instancia.visibility_range_end = ALCANCE_M
		instancia.visibility_range_end_margin = 200.0
		add_child(instancia)
		var corpo := StaticBody3D.new()
		corpo.name = "Colisao_%d_%d" % [chave.x, chave.y]
		corpo.set_meta("piso", Pisos.ASFALTO)
		var forma := CollisionShape3D.new()
		var concava := ConcavePolygonShape3D.new()
		concava.backface_collision = true
		concava.set_faces(faces)
		forma.shape = concava
		corpo.add_child(forma)
		add_child(corpo)
