class_name TerrenoIlha
extends Terrain3D
## Terreno da ilha inteira no Terrain3D, montado a partir dos arquivos de
## assets/terreno/ gerados por ferramentas/mapa/gerar_relevo.py:
##   relevo_ilha.r16 + relevo_ilha.json  alturas e escala
##   cores_ilha.png                      mapa de cores do graybox (vegetação, praia, rocha, vias)
##   pisos_ilha.png                      piso de cada pixel (índices em PISOS)
##
## O relevo é importado a cada carga (menos de 1 s), sem dados salvos do Terrain3D:
## a fonte do relevo continua sendo o script Python. Como o trecho do protótipo,
## é montado em código (graybox) e só aparece com o jogo rodando.
##
## Colisão: dinâmica, em volta do collision_target (quem monta a cena põe o
## carro), num raio de uns 290 m (64 vértices). Fora disso não há chão.
##
## Coordenadas: o centro da imagem fica na origem; cada pixel é um vértice,
## a metros_por_pixel do vizinho. x cresce para leste e z para o sul do mapa.
##
## Contrato: piso_em(posicao) devolve o piso (Pisos) sob um ponto; o carro o
## chama quando a roda toca o terreno. altura_em(), pixel_para_mundo() e
## mundo_para_pixel() convertem posições. Sinal carregado quando o relevo entra.

signal carregado

const PASTA := "res://assets/terreno/"
## Índices gravados em pisos_ilha.png (iguais aos do gerar_relevo.py).
const PISOS: Array[String] = [Pisos.GRAMA, Pisos.ASFALTO, Pisos.TERRA, Pisos.PARALELEPIPEDO]

var metros_por_pixel := 1.0
var tamanho_px := Vector2i.ZERO
var esta_carregado := false
var _pisos := PackedByteArray()


func _ready() -> void:
	if esta_carregado:
		return
	carregar()


## Lê os arquivos e importa o relevo. Chamado sozinho no _ready().
func carregar() -> void:
	var info := _ler_info()
	if info.is_empty():
		return
	metros_por_pixel = float(info["metros_por_pixel"])
	tamanho_px = Vector2i(int(info["largura_px"]), int(info["altura_px"]))
	var faixa := Vector2(float(info["altura_min_m"]), float(info["altura_max_m"]))

	var alturas: Image = Terrain3DUtil.load_image(PASTA + "relevo_ilha.r16", ResourceLoader.CACHE_MODE_IGNORE, faixa, tamanho_px)
	var cores: Image = load(PASTA + "cores_ilha.png")
	var pisos: Image = load(PASTA + "pisos_ilha.png")
	if alturas == null or cores == null or pisos == null:
		push_error("TerrenoIlha: faltam arquivos em %s (rode ferramentas/mapa/gerar_relevo.py)." % PASTA)
		return
	pisos.convert(Image.FORMAT_L8)
	_pisos = pisos.get_data()
	cores.convert(Image.FORMAT_RGBA8)

	vertex_spacing = metros_por_pixel
	free_editor_textures = false
	_material_graybox()
	collision.mode = Terrain3DCollision.DYNAMIC_GAME
	# Canto noroeste da imagem, alinhado à grade de regiões do Terrain3D.
	var canto := pixel_para_mundo(Vector2.ZERO) + Vector3(0.01, 0.0, 0.01)
	data.import_images([alturas, null, cores], canto, 0.0, 1.0)
	esta_carregado = true
	carregado.emit()


## Piso sob a posição (Pisos.ASFALTO, TERRA...); fora do mapa, grama.
func piso_em(posicao: Vector3) -> String:
	var px := mundo_para_pixel(posicao)
	if px.x < 0 or px.y < 0 or px.x >= tamanho_px.x or px.y >= tamanho_px.y or _pisos.is_empty():
		return Pisos.GRAMA
	var i := _pisos[px.y * tamanho_px.x + px.x]
	return PISOS[i] if i < PISOS.size() else Pisos.GRAMA


func altura_em(posicao: Vector3) -> float:
	return data.get_height(posicao)


## Posição no mundo (na altura 0) do pixel (coluna, linha) das imagens.
func pixel_para_mundo(pixel: Vector2) -> Vector3:
	return Vector3((pixel.x - tamanho_px.x / 2) * metros_por_pixel, 0.0, (pixel.y - tamanho_px.y / 2) * metros_por_pixel)


## Pixel mais próximo da posição.
func mundo_para_pixel(posicao: Vector3) -> Vector2i:
	return Vector2i(roundi(posicao.x / metros_por_pixel) + tamanho_px.x / 2, roundi(posicao.z / metros_por_pixel) + tamanho_px.y / 2)


func _ler_info() -> Dictionary:
	var texto := FileAccess.get_file_as_string(PASTA + "relevo_ilha.json")
	var info: Variant = JSON.parse_string(texto)
	if not info is Dictionary:
		push_error("TerrenoIlha: não deu para ler %srelevo_ilha.json." % PASTA)
		return {}
	return info


## Uma única textura clara, com pouco ruído: a cor vem do mapa de cores.
func _material_graybox() -> void:
	material.world_background = Terrain3DMaterial.NONE
	material.auto_shader_enabled = false
	var ruido := FastNoiseLite.new()
	ruido.seed = 7
	ruido.frequency = 0.05
	var base := ruido.get_seamless_image(512, 512)
	var albedo := Image.create_empty(512, 512, false, Image.FORMAT_RGBA8)
	for y in 512:
		for x in 512:
			var v := 0.84 + 0.16 * base.get_pixel(x, y).r
			albedo.set_pixel(x, y, Color(v, v, v, v))
	albedo.generate_mipmaps()
	var normal := Image.create_empty(512, 512, false, Image.FORMAT_RGBA8)
	normal.fill(Color(0.5, 0.5, 1.0, 0.85))
	normal.generate_mipmaps()
	var textura := Terrain3DTextureAsset.new()
	textura.name = "Graybox"
	textura.albedo_texture = ImageTexture.create_from_image(albedo)
	textura.normal_texture = ImageTexture.create_from_image(normal)
	textura.uv_scale = 0.05
	assets.set_texture_asset(0, textura)
