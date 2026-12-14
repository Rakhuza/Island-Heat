class_name ControladorEstacionado
extends ControladorPiloto
## Ninguém dirige: o veículo fica parado com o freio de mão puxado (e, se
## tiver carreta engatada, ela fica freada junto). Usado nos veículos do
## jogador deixados no mundo.


func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
	comando.zerar()
	comando.freio_de_mao = true
