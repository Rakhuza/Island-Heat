class_name Basculante
extends Implemento
## Caçamba basculante (ModeloBasculante). Parado, o comando sobe ou desce a
## caçamba; erguida, o peso dela e da carga sobe junto, e o caminhão tomba mais
## fácil num terreno inclinado ou numa curva. Dá para andar devagar com ela
## erguida (para espalhar a carga), com um aviso acima de VELOCIDADE_AVISO.
## Quem desenha é o CarroVisual, que só lê angulo e enchimento().

## Só mexe na caçamba abaixo desta velocidade (km/h).
const VELOCIDADE_MANOBRA := 3.0
const VELOCIDADE_AVISO := 10.0
## Acima deste ângulo (graus) a caçamba conta como erguida.
const ANGULO_ERGUIDA := 2.0

## Subindo ou erguida (o alvo do movimento).
var subindo := false
## Ângulo atual, em graus.
var angulo := 0.0

var _avisou := false


func _modelo() -> ModeloBasculante:
	return dados as ModeloBasculante


func erguida() -> bool:
	return angulo > ANGULO_ERGUIDA


func usar(carro: Carro) -> String:
	if absf(carro.velocidade_kmh()) > VELOCIDADE_MANOBRA:
		return "Pare para mexer na caçamba."
	subindo = not subindo
	return "Caçamba subindo. K desce." if subindo else "Caçamba descendo."


func atualizar(carro: Carro, delta: float) -> void:
	var m := _modelo()
	var alvo := m.angulo_maximo if subindo else 0.0
	if not is_equal_approx(angulo, alvo):
		angulo = move_toward(angulo, alvo, m.angulo_maximo / maxf(m.duracao, 0.1) * delta)
		mudou = true
	var rapido := erguida() and absf(carro.velocidade_kmh()) > VELOCIDADE_AVISO
	if rapido and not _avisou and carro.controlador is ControladorJogador:
		Eventos.aviso.emit("Caçamba erguida: pare e aperte K para descer.")
	_avisou = rapido


## O giro da caçamba em volta da dobradiça, no corpo do caminhão.
func giro() -> Transform3D:
	var d := _modelo().dobradica
	return Transform3D(Basis(Vector3.RIGHT, deg_to_rad(angulo)), d) * Transform3D(Basis.IDENTITY, -d)


## A carga no lugar dela, mais o quanto a caçamba saiu do lugar.
func momento_extra() -> Vector3:
	var m := _modelo()
	var g := giro()
	return (g * m.centro_carga) * carga + (g * m.centro_cacamba - m.centro_cacamba) * m.massa_cacamba


func colisao() -> Shape3D:
	var caixa := BoxShape3D.new()
	caixa.size = _modelo().tamanho_caixa
	return caixa


func transform_colisao() -> Transform3D:
	return giro() * Transform3D(Basis.IDENTITY, _modelo().posicao_caixa)
