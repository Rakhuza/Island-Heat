class_name MenuInicial
extends Node
## Menu inicial: o carro atual do jogador num palco ao fundo e os botões
## Iniciar, Showroom, Ilha (prévia) e Sair. É a cena de abertura do jogo.
##
## Contrato: só lê a GaragemJogador para mostrar o carro; não grava nada.
## Iniciar troca para CENA_JOGO, Showroom para CENA_SHOWROOM e Ilha para
## CENA_ILHA (passeio livre pela ilha inteira).

const CENA_JOGO := "res://main.tscn"
const CENA_SHOWROOM := "res://ui/showroom/showroom.tscn"
const CENA_ILHA := "res://passeio_ilha.tscn"

var palco: PalcoVitrine
var botoes: Array[Button] = []


func _ready() -> void:
	palco = PalcoVitrine.new()
	palco.name = "Palco"
	# Mira à esquerda do carro: ele fica do lado direito da tela.
	palco.desvio_mira = -2.6
	palco.distancia = 7.0
	add_child(palco)
	var garagem := GaragemJogador.new()
	garagem.carregar()
	palco.mostrar(garagem.modelo_atual(), garagem.personalizacao_atual())

	var tela := CanvasLayer.new()
	add_child(tela)
	var titulo := EstiloMenu.texto("ISLAND HEAT", 92, Vector2(90, 120), EstiloMenu.COR_DESTAQUE)
	titulo.add_theme_constant_override("outline_size", 10)
	titulo.add_theme_color_override("font_outline_color", Color(0.35, 0.1, 0.02))
	tela.add_child(titulo)
	tela.add_child(EstiloMenu.texto("Corridas de rua na ilha", 26, Vector2(96, 240), Color(0.85, 0.85, 0.9)))

	var y := 400.0
	for item: Array in [["Iniciar", iniciar], ["Showroom", abrir_showroom], ["Ilha (prévia)", abrir_ilha],
			[_texto_engate(), alternar_engate], ["Sair", sair]]:
		var b := EstiloMenu.botao(item[0], Vector2(90, y))
		b.pressed.connect(item[1])
		tela.add_child(b)
		botoes.append(b)
		y += 78.0
	botoes[0].grab_focus.call_deferred()

	tela.add_child(EstiloMenu.texto("Seu carro: %s" % garagem.modelo_atual().nome_com_ano(), 20,
		Vector2(96, 790), Color(0.75, 0.75, 0.8)))
	tela.add_child(EstiloMenu.texto("↑↓ escolher   Enter: confirmar", 16, Vector2(96, 830), Color(0.6, 0.6, 0.65)))


## Engate da carreta: realista (dar ré e alinhar na mão) ou assistido (parar
## perto). Fica no save, seção "opcoes".
func alternar_engate() -> void:
	var opcoes := Salvamento.ler("opcoes")
	opcoes["engate_assistido"] = not bool(opcoes.get("engate_assistido", false))
	Salvamento.gravar("opcoes", opcoes)
	botoes[3].text = _texto_engate()


func _texto_engate() -> String:
	var assistido := bool(Salvamento.ler("opcoes").get("engate_assistido", false))
	return "Engate: %s" % ("assistido" if assistido else "realista")


func iniciar() -> void:
	get_tree().change_scene_to_file(CENA_JOGO)


func abrir_showroom() -> void:
	get_tree().change_scene_to_file(CENA_SHOWROOM)


func abrir_ilha() -> void:
	get_tree().change_scene_to_file(CENA_ILHA)


func sair() -> void:
	get_tree().quit()
