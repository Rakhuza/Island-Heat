class_name Hud
extends CanvasLayer
## Velocímetro, preparação e piso, cronômetro, avisos e ajuda de controles.
## Só lê o estado do carro e da corrida; avisos chegam por Eventos.aviso.

const DURACAO_AVISO := 6.0

var carro: Carro
var corrida: GerenciadorCorrida
## Ajuda de controles no canto da tela. Mude antes de pôr o HUD na árvore.
var texto_ajuda := "W/S ou setas: acelerar/frear/ré   A/D: direção   Espaço: freio de mão\nM: garagem (carro, pintura)   T: preparação   H: esperar 1 h   E: falar\nR: reposicionar   G: voltar à garagem   C: câmera   L: faróis (controle: ↑)\nControle: RT/LT, analógico, A, Start, X, LB, B, Y, Back, RB"

var _vel: Label
var _info: Label
var _tempo: Label
var _msg: Label
var _hora: Label
var _mensagem := ""
var _mensagem_t := 0.0


func _ready() -> void:
	_vel = _label(56, Vector2(30, 760))
	_info = _label(20, Vector2(30, 690))
	_tempo = _label(40, Vector2(1300, 30))
	_hora = _label(26, Vector2(1300, 84))
	_msg = _label(22, Vector2(30, 30))
	_msg.custom_minimum_size = Vector2(1100, 0)
	_msg.autowrap_mode = TextServer.AUTOWRAP_WORD
	var ajuda := _label(15, Vector2(820, 782))
	ajuda.text = texto_ajuda
	ajuda.modulate = Color(1, 1, 1, 0.75)
	Eventos.aviso.connect(avisar)


func avisar(texto: String) -> void:
	_mensagem = texto
	_mensagem_t = DURACAO_AVISO


func _process(delta: float) -> void:
	if carro != null:
		var marcha_txt := "R" if carro.marcha < 0 else "%dª" % carro.marcha
		_vel.text = "%d km/h   %s" % [int(absf(carro.velocidade_kmh())), marcha_txt]
		var nome_prep := carro.preparacao.nome if carro.preparacao != null else "—"
		_info.text = "Preparação: %s\nPiso: %s%s" % [nome_prep, Pisos.nome(carro.piso_atual), "   (derrapando)" if carro.derrapando else ""]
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


func _label(tamanho: int, pos: Vector2) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", tamanho)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 6)
	add_child(l)
	return l
