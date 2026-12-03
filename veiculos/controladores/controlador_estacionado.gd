class_name ControladorEstacionado
extends ControladorPiloto
## Carro parado com o freio de mão puxado: rivais esperando num encontro,
## carros estacionados. Trocar por um ControladorIA faz o carro sair.


func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
	comando.zerar()
	comando.freio_de_mao = true
