class_name ControladorPiloto
extends Node
## Base de quem dirige um carro. O carro chama preencher() no início de cada
## quadro de física, então o comando vale sempre para o mesmo quadro.
## Para criar um novo tipo de piloto, estenda esta classe.

## Desligado, o carro recebe comando zerado (fica parado ou desliza).
var ativo := true


func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
	comando.zerar()
