class_name ViadutosIlha
extends Node3D
## Viadutos e pontes da rodovia na ilha (graybox): um tabuleiro reto, com
## mureta dos dois lados, para cada trecho de assets/terreno/viadutos.json
## (gerado por ferramentas/mapa/gerar_relevo.py). Um viaduto em curva é uma
## sequência de trechos (o fim de um é o começo do outro), e a sobra de cada
## ponta cobre a emenda. No relevo, a rodovia some nesses trechos e o
## terreno embaixo segue a via que passa por baixo.
##
## Contrato: montar(terreno) cria os tabuleiros com as coordenadas do
## TerrenoIlha já carregado. Cada tabuleiro é um StaticBody3D com o
## metadado "piso" = Pisos.ASFALTO. quantidade, tabuleiro(i) e pontas(i)
## para os testes.

const ARQUIVO := "res://assets/terreno/viadutos.json"
## Quanto o tabuleiro avança além de cada ponta, sobre o aterro.
const SOBRA_M := 3.0
const MURETA_ALTURA_M := 0.9
const MURETA_LARGURA_M := 0.4
const COR_TABULEIRO := Color(0.2, 0.2, 0.21)
const COR_MURETA := Color(0.62, 0.62, 0.6)

## Topo do tabuleiro (no meio) e o corpo, um por trecho.
var _meios: Array[Vector3] = []
var _pontas: Array[PackedVector3Array] = []
var _corpos: Array[StaticBody3D] = []


var quantidade: int:
	get:
		return _corpos.size()


func montar(terreno: TerrenoIlha) -> void:
	var texto := FileAccess.get_file_as_string(ARQUIVO)
	var dados: Variant = JSON.parse_string(texto)
	if not dados is Dictionary:
		push_warning("ViadutosIlha: sem %s; a ilha fica sem viadutos." % ARQUIVO)
		return
	var largura := float(dados.get("largura_m", 11.0))
	var espessura := float(dados.get("espessura_m", 1.2))
	var mat_tabuleiro := _material(COR_TABULEIRO)
	var mat_mureta := _material(COR_MURETA)
	for t: Dictionary in dados.get("tabuleiros", []):
		var de := _ponto(terreno, t["de"])
		var ate := _ponto(terreno, t["ate"])
		_tabuleiro(de, ate, largura, espessura, mat_tabuleiro, mat_mureta)


## Topo do tabuleiro i, no meio do vão.
func tabuleiro(i: int) -> Vector3:
	return _meios[i]


## Topo do tabuleiro i nas duas pontas.
func pontas(i: int) -> PackedVector3Array:
	return _pontas[i]


func _ponto(terreno: TerrenoIlha, v: Array) -> Vector3:
	var p := terreno.pixel_para_mundo(Vector2(float(v[0]), float(v[1])))
	return Vector3(p.x, float(v[2]), p.z)


func _tabuleiro(de: Vector3, ate: Vector3, largura: float, espessura: float,
		mat_tabuleiro: Material, mat_mureta: Material) -> void:
	var eixo := ate - de
	var comprimento := eixo.length() + 2.0 * SOBRA_M
	var frente := eixo.normalized()
	var lado := frente.cross(Vector3.UP).normalized()
	var cima := lado.cross(frente).normalized()
	# Base do corpo: x para o lado, y para cima, z ao longo do tabuleiro.
	var base := Basis(lado, cima, frente)
	var meio := (de + ate) / 2.0

	var corpo := StaticBody3D.new()
	corpo.name = "Viaduto%d" % _corpos.size()
	corpo.set_meta("piso", Pisos.ASFALTO)
	corpo.transform = Transform3D(base, meio)
	add_child(corpo)
	_caixa(corpo, Vector3(largura, espessura, comprimento), Vector3(0, -espessura / 2.0, 0), mat_tabuleiro)
	var x := largura / 2.0 - MURETA_LARGURA_M / 2.0
	for s in [-1.0, 1.0]:
		_caixa(corpo, Vector3(MURETA_LARGURA_M, MURETA_ALTURA_M, comprimento),
				Vector3(s * x, MURETA_ALTURA_M / 2.0, 0), mat_mureta)
	_corpos.append(corpo)
	_meios.append(meio)
	_pontas.append(PackedVector3Array([de, ate]))


func _caixa(corpo: StaticBody3D, tamanho: Vector3, posicao: Vector3, material: Material) -> void:
	var forma := CollisionShape3D.new()
	var caixa := BoxShape3D.new()
	caixa.size = tamanho
	forma.shape = caixa
	forma.position = posicao
	corpo.add_child(forma)
	var malha := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = tamanho
	malha.mesh = box
	malha.material_override = material
	malha.position = posicao
	corpo.add_child(malha)


func _material(cor: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.roughness = 0.9
	return m
