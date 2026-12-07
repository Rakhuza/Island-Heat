class_name ComandoPiloto
extends RefCounted
## O que o piloto pede ao carro num quadro de física.
## Quem preenche é um ControladorPiloto (jogador, IA, teste, replay, rede).

## 0 a 1.
var acelerar := 0.0
## 0 a 1. Parado, segurar o freio engata a ré.
var frear := 0.0
## -1 (esquerda) a 1 (direita).
var direcao := 0.0
var freio_de_mao := false
## Pede o nitro (só liga acelerando, com nitro instalado e carga na garrafa).
var nitro := false
## Engata ou desengata a carreta (o carro age quando o pedido começa).
var engatar := false
## Muda as rampas da carreta engatada ou parada perto (o carro age quando o
## pedido começa).
var rampas := false
## Troca de veículo: entra no veículo seu mais perto e deixa este estacionado
## (ou travado na cegonha, se estiver em cima dela).
var trocar := false


func zerar() -> void:
	acelerar = 0.0
	frear = 0.0
	direcao = 0.0
	freio_de_mao = false
	nitro = false
	engatar = false
	rampas = false
	trocar = false
