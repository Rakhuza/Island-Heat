class_name ModeloCanhao
extends ModeloPipa
## Tanque e canhão monitor do caminhão de bombeiros (docs/caminhoes.md, sexta
## leva): enche como o pipa, pela boca de cima, na caixa d'água do pátio de
## obras, e joga a água para a frente pelo canhão no teto da carroceria, que
## molha o chão onde ela cai. A água conta só pelo peso, como no pipa.
##
## Coordenadas no corpo do caminhão (frente = -Z). O ponto_barra do ModeloPipa
## não é usado: a água cai `alcance` metros à frente do bico, no chão.

## Ponta do canhão (de onde o jato sai).
@export var bico: Vector3 = Vector3(0, 2.3, -1.3)
## Até onde o jato chega, em metros à frente do bico, no chão plano.
@export var alcance: float = 14.0
## Ângulo do canhão acima da horizontal, em graus.
@export_range(0.0, 45.0, 1.0) var elevacao: float = 12.0


func criar() -> Implemento:
	return CanhaoAgua.new(self)


## Velocidade de saída (m/s) e tempo de voo (s) do jato para cair a `alcance`
## metros, saindo a `altura` metros do chão com a elevacao do canhão.
func jato(altura: float) -> Vector2:
	var ang := deg_to_rad(elevacao)
	var g := 9.8
	var lento := 0.5
	var rapido := 80.0
	for _i in 40:
		var v := (lento + rapido) * 0.5
		var vy := v * sin(ang)
		var t := (vy + sqrt(vy * vy + 2.0 * g * maxf(altura, 0.0))) / g
		if v * cos(ang) * t < alcance:
			lento = v
		else:
			rapido = v
	var v := (lento + rapido) * 0.5
	var vy := v * sin(ang)
	return Vector2(v, (vy + sqrt(vy * vy + 2.0 * g * maxf(altura, 0.0))) / g)
