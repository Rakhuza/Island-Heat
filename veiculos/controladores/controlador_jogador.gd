class_name ControladorJogador
extends ControladorPiloto
## O jogador, pelo teclado ou controle (ações definidas em core/controles.gd).
## É o único lugar do jogo que lê a direção do Input.


func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
	comando.acelerar = Input.get_action_strength("acelerar")
	comando.frear = Input.get_action_strength("frear")
	comando.direcao = Input.get_action_strength("direita") - Input.get_action_strength("esquerda")
	comando.freio_de_mao = Input.is_action_pressed("freio_de_mao")
	comando.nitro = Input.is_action_pressed("nitro")
	comando.engatar = Input.is_action_pressed("engatar")
	comando.rampas = Input.is_action_pressed("rampas")
	comando.trocar = Input.is_action_pressed("trocar_veiculo")
