class_name Hud
extends CanvasLayer
## Velocímetro, carga da caçamba ou da carreta, piso (e se o carro derrapa, patina ou larga com o controle de
## largada), nitro (só com nitro instalado), cronômetro, avisos, ajuda de
## controles e, onde houver mapa, o mini mapa (mostrar_mapa()).
## Só lê o estado do carro e da corrida; avisos chegam por Eventos.aviso.

const DURACAO_AVISO := 6.0

var carro: Carro
var corrida: GerenciadorCorrida
## Ajuda de controles no canto da tela. Mude antes de pôr o HUD na árvore.
var texto_ajuda := "W/S ou setas: acelerar/frear/ré   A/D: direção   Espaço: freio de mão   Shift: nitro\nM: garagem (carro, pintura, peças)   H: esperar 1 h   E: falar\nR: reposicionar   G: voltar à garagem   C: câmera   L: faróis (controle: ↑)   J: giroflex\nControle: RT/LT, analógico, A, X, Start, LB, B, Y, Back, RB"

var _vel: Label
var _info: Label
var _tempo: Label
var _msg: Label
var _hora: Label
var _nitro: ProgressBar
var _rotulo_nitro: Label
var _cor_nitro := StyleBoxFlat.new()
var _mensagem := ""
## O mini mapa (MiniMapa), invisível até mostrar_mapa().
var mini_mapa: MiniMapa
var _mensagem_t := 0.0


func _ready() -> void:
	_vel = _label(56, Vector2(30, 760))
	_info = _label(20, Vector2(30, 690))
	_tempo = _label(40, Vector2(1300, 30))
	_hora = _label(26, Vector2(1300, 84))
	_msg = _label(22, Vector2(30, 30))
	_msg.custom_minimum_size = Vector2(1100, 0)
	_msg.autowrap_mode = TextServer.AUTOWRAP_WORD
	_rotulo_nitro = _label(18, Vector2(30, 652))
	_rotulo_nitro.text = "NITRO"
	_nitro = ProgressBar.new()
	_nitro.position = Vector2(100, 656)
	_nitro.size = Vector2(220, 18)
	_nitro.max_value = 1.0
	_nitro.step = 0.0
	_nitro.show_percentage = false
	var fundo := StyleBoxFlat.new()
	fundo.bg_color = Color(0, 0, 0, 0.5)
	fundo.set_corner_radius_all(3)
	_nitro.add_theme_stylebox_override("background", fundo)
	_cor_nitro.set_corner_radius_all(3)
	_nitro.add_theme_stylebox_override("fill", _cor_nitro)
	add_child(_nitro)
	var ajuda := _label(15, Vector2(820, 782))
	ajuda.text = texto_ajuda
	ajuda.modulate = Color(1, 1, 1, 0.75)
	mini_mapa = MiniMapa.new()
	mini_mapa.position = Vector2(1330, 130)
	mini_mapa.carro = carro
	add_child(mini_mapa)
	Eventos.aviso.connect(avisar)


## Mostra o mini mapa com a textura que cobre o retângulo do mundo (XZ).
func mostrar_mapa(textura: Texture2D, retangulo: Rect2) -> void:
	mini_mapa.carro = carro
	mini_mapa.configurar(textura, retangulo)


func avisar(texto: String) -> void:
	_mensagem = texto
	_mensagem_t = DURACAO_AVISO


func _process(delta: float) -> void:
	if carro != null:
		var marcha_txt := "R" if carro.marcha < 0 else "%dª" % carro.marcha
		_vel.text = "%d km/h   %s" % [int(absf(carro.velocidade_kmh())), marcha_txt]
		_info.text = "%sPiso: %s%s" % [_carga(), Pisos.nome(carro.piso_atual), _estado_pneus()]
		_atualizar_nitro()
	if corrida != null:
		if corrida.estado == GerenciadorCorrida.Estado.AGUARDANDO:
			_tempo.text = "Na garagem"
		else:
			_tempo.text = Formato.tempo(corrida.tempo)
	_hora.text = Relogio.texto()
	if _mensagem_t > 0.0:
		_mensagem_t -= delta
		_msg.text = _mensagem
	else:
		_msg.text = ""


## O que o caminhão leva na caçamba ou na carreta.
func _carga() -> String:
	var i := carro.implemento
	var texto := i.descrever_carga() if i != null else ""
	if carro.carreta != null:
		texto = carro.carreta.descrever_carga_do_conjunto()
	return "Carga: %s   " % texto if texto != "" else ""


## Derrapando, patinando na largada ou largando com o controle de largada.
func _estado_pneus() -> String:
	if carro.patinando:
		return "   (patinando)"
	if carro.derrapando:
		return "   (derrapando)"
	if carro.largando and carro.preparacao_final.controle_largada > 0.0 and absf(carro.velocidade_kmh()) > 1.0:
		return "   (controle de largada)"
	return ""


## A barra só aparece com nitro instalado; fica cinza numa prova legal.
func _atualizar_nitro() -> void:
	var tem := carro.tem_nitro()
	_nitro.visible = tem
	_rotulo_nitro.visible = tem
	if not tem:
		return
	_nitro.value = carro.nitro_carga
	var cor := Color(0.25, 0.75, 1.0)
	if carro.nitro_bloqueado:
		cor = Color(0.5, 0.5, 0.5)
	elif carro.nitro_ligado:
		cor = Color(0.6, 0.95, 1.0)
	_cor_nitro.bg_color = cor


func _label(tamanho: int, pos: Vector2) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", tamanho)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 6)
	add_child(l)
	return l
