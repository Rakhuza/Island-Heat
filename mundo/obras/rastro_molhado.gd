class_name RastroMolhado
extends Node3D
## O chão molhado que o caminhão-pipa deixa: decalques escuros e brilhantes
## no asfalto ou na terra, que secam aos poucos e somem. Só visual: não muda
## a aderência de ninguém (docs/caminhoes.md, quinta leva), e não entra no
## save.
##
## Cada punhado de água (Carro.despejou, de um material líquido) vira um
## trecho de LARGURA metros, que vai do ponto anterior da mesma barra até o
## novo (se ele está perto e é recente); parado, a poça cresce no mesmo
## lugar. Passando de MAXIMO, o mais antigo some.
##
## Contrato: despejar(material, kg, ponto) (ligado a Carro.despejou, como o
## MontesMundo, que ignora os líquidos).

const MAXIMO := 220
const LARGURA := 2.4
## Um ponto a até isto (m) do anterior, e com menos de RECENTE s, continua o
## mesmo trecho; mais perto que JUNTO, é a mesma poça.
const LIGA := 5.0
const RECENTE := 1.2
const JUNTO := 0.4
## Segundos até começar a secar e até sumir de vez.
const MOLHADO := 25.0
const SECA := 70.0
## Altura da caixa do decalque: pega o chão abaixo da barra, com folga.
const ALTURA := 1.4

static var _textura: Texture2D
static var _textura_orm: Texture2D

var _trechos: Array[Decal] = []
var _idade: Dictionary = {}
var _ultimo := Vector3.INF
var _quando := -100.0
var _agora := 0.0


func despejar(material: String, _kg: float, ponto: Vector3) -> void:
	var m := MaterialCarga.buscar(material)
	if m == null or not m.liquido:
		return
	var de := ponto
	var junto := _ultimo != Vector3.INF and _agora - _quando < RECENTE
	var d := Vector2(ponto.x - _ultimo.x, ponto.z - _ultimo.z).length() if junto else INF
	if d < JUNTO:
		# Parado: a poça que já está lá fica molhada de novo.
		if not _trechos.is_empty():
			_idade[_trechos.back()] = 0.0
		_quando = _agora
		return
	if d < LIGA:
		de = _ultimo
	_por(de, ponto)
	_ultimo = ponto
	_quando = _agora


func _process(delta: float) -> void:
	_agora += delta
	var i := 0
	while i < _trechos.size():
		var t := _trechos[i]
		var idade := float(_idade[t]) + delta
		_idade[t] = idade
		if idade >= SECA:
			_tirar(i)
			continue
		t.modulate.a = 1.0 - clampf((idade - MOLHADO) / (SECA - MOLHADO), 0.0, 1.0)
		i += 1


func _por(de: Vector3, ate: Vector3) -> void:
	var t := Decal.new()
	var meio := (de + ate) * 0.5
	var ao_longo := Vector2(ate.x - de.x, ate.z - de.z)
	var comprimento := ao_longo.length() + LARGURA * 0.6
	t.size = Vector3(LARGURA, ALTURA, comprimento)
	t.texture_albedo = _textura_padrao()
	t.texture_orm = _textura_orm_padrao()
	t.albedo_mix = 1.0
	t.upper_fade = 0.2
	t.lower_fade = 0.2
	t.cull_mask = 1
	add_child(t)
	var giro := atan2(ao_longo.x, ao_longo.y) if ao_longo.length() > 0.01 else randf() * TAU
	t.global_transform = Transform3D(Basis(Vector3.UP, giro), meio + Vector3.DOWN * (ALTURA * 0.5 - 0.15))
	_trechos.append(t)
	_idade[t] = 0.0
	while _trechos.size() > MAXIMO:
		_tirar(0)


func _tirar(i: int) -> void:
	var t := _trechos[i]
	_trechos.remove_at(i)
	_idade.erase(t)
	t.queue_free()


## Mancha escura e meio transparente, de bordas irregulares.
static func _textura_padrao() -> Texture2D:
	if _textura == null:
		_textura = ImageTexture.create_from_image(_mancha(Color(0.05, 0.045, 0.04), 0.55))
	return _textura


## Pouca aspereza: o molhado brilha.
static func _textura_orm_padrao() -> Texture2D:
	if _textura_orm == null:
		_textura_orm = ImageTexture.create_from_image(_mancha(Color(1.0, 0.12, 0.0), 1.0))
	return _textura_orm


static func _mancha(cor: Color, opacidade: float) -> Image:
	var n := 64
	var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
	var ruido := FastNoiseLite.new()
	ruido.seed = 7
	ruido.frequency = 0.09
	for y in n:
		for x in n:
			# Borda que some aos poucos dos lados e nas pontas, recortada pelo ruído.
			var bx := minf(x, n - 1 - x) / (n * 0.5)
			var by := minf(y, n - 1 - y) / (n * 0.5)
			var borda := smoothstep(0.0, 0.55, minf(bx, by * 2.0) + ruido.get_noise_2d(x, y) * 0.35)
			img.set_pixel(x, y, Color(cor.r, cor.g, cor.b, opacidade * borda))
	return img
