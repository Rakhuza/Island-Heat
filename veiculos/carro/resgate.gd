class_name Resgate
extends Node
## Guarda a última posição segura do carro (na estrada, de pé) e o devolve
## para lá quando ele capota e fica parado, cai do mapa, ou quando o jogador pede.

## Carro vigiado.
var carro: Carro
## Segundos capotado e parado até o resgate automático.
var tempo_capotado := 2.0
## Altura abaixo da qual o carro é considerado caído do mapa.
var altura_minima := -30.0

var _ultimo_seguro := Transform3D()
var _timer_seguro := 0.0
var _capotado_t := 0.0


func definir_ponto_seguro(t: Transform3D) -> void:
	_ultimo_seguro = t


func reposicionar() -> void:
	_capotado_t = 0.0
	var t := _ultimo_seguro
	t.origin += Vector3.UP * 1.0
	carro.teleportar(t)


func _physics_process(delta: float) -> void:
	if carro == null:
		return
	_timer_seguro += delta
	var de_pe := carro.global_transform.basis.y.dot(Vector3.UP) > 0.8
	if _timer_seguro > 1.0 and carro.rodas_no_chao >= 3 and de_pe and carro.piso_atual != Pisos.GRAMA:
		_timer_seguro = 0.0
		_ultimo_seguro = carro.global_transform

	if not de_pe and absf(carro.velocidade_kmh()) < 5.0:
		_capotado_t += delta
		if _capotado_t > tempo_capotado:
			reposicionar()
	else:
		_capotado_t = 0.0
	if carro.global_position.y < altura_minima:
		reposicionar()
