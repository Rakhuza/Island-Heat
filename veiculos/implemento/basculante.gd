class_name Basculante
extends Implemento
## Caçamba basculante (ModeloBasculante). Parado, o comando sobe ou desce a
## caçamba; erguida, o peso dela e da carga sobe junto, e o caminhão tomba mais
## fácil num terreno inclinado ou numa curva. Dá para andar devagar com ela
## erguida (para espalhar a carga), com um aviso acima de VELOCIDADE_AVISO.
## Acima de ANGULO_DESPEJO o material escorre para trás (Carro.despejou leva
## cada punhado a quem cuida do chão). Quem desenha é o CarroVisual, que só lê
## angulo, despejando e enchimento().

## Só mexe na caçamba abaixo desta velocidade (km/h).
const VELOCIDADE_MANOBRA := 3.0
const VELOCIDADE_AVISO := 10.0
## Acima deste ângulo (graus) a caçamba conta como erguida.
const ANGULO_ERGUIDA := 2.0
## O material escorre a partir deste ângulo (graus) e, 15 graus acima, na
## vazão cheia, que esvazia a caçamba cheia em SEGUNDOS_DESPEJO.
const ANGULO_DESPEJO := 24.0
const SEGUNDOS_DESPEJO := 4.0
## Altura livre (m) que a caçamba precisa em cima para subir.
const ALTURA_LIVRE := 3.4

## Subindo ou erguida (o alvo do movimento).
var subindo := false
## Ângulo atual, em graus.
var angulo := 0.0
## O material está caindo agora.
var despejando := false

var _avisou := false


func _modelo() -> ModeloBasculante:
	return dados as ModeloBasculante


func erguida() -> bool:
	return angulo > ANGULO_ERGUIDA


func usar(carro: Carro) -> String:
	if absf(carro.velocidade_kmh()) > VELOCIDADE_MANOBRA:
		return "Pare para mexer na caçamba."
	if not subindo and _tem_teto(carro):
		return "Não há espaço em cima para erguer a caçamba."
	subindo = not subindo
	return "Caçamba subindo. K desce." if subindo else "Caçamba descendo."


func atualizar(carro: Carro, delta: float) -> void:
	var m := _modelo()
	var alvo := m.angulo_maximo if subindo else 0.0
	if not is_equal_approx(angulo, alvo):
		angulo = move_toward(angulo, alvo, m.angulo_maximo / maxf(m.duracao, 0.1) * delta)
		mudou = true
	despejando = carga > 0.0 and angulo > ANGULO_DESPEJO
	if despejando:
		var vazao := capacidade(material) / SEGUNDOS_DESPEJO * clampf((angulo - ANGULO_DESPEJO) / 15.0, 0.1, 1.0)
		var de_que := material
		var kg := minf(vazao * delta, carga)
		# Um resto de poeira vai junto, para a caçamba ficar vazia de vez.
		if carga - kg < 5.0:
			kg = carga
		carregar(carga - kg, de_que)
		carro.despejou.emit(de_que, kg, carro.global_transform * m.ponto_despejo)
	var rapido := erguida() and absf(carro.velocidade_kmh()) > VELOCIDADE_AVISO
	if rapido and not _avisou and carro.controlador is ControladorJogador:
		Eventos.aviso.emit("Caçamba erguida: pare e aperte K para descer.")
	_avisou = rapido


## Algo do cenário logo acima da frente da caçamba (um silo, um teto).
func _tem_teto(carro: Carro) -> bool:
	var m := _modelo()
	var frente := m.posicao_caixa - Vector3(0, -m.tamanho_caixa.y * 0.5, m.tamanho_caixa.z * 0.5 - 0.3)
	for p: Vector3 in [frente, m.posicao_caixa + Vector3(0, m.tamanho_caixa.y * 0.5, 0)]:
		var de := carro.global_transform * p
		var q := PhysicsRayQueryParameters3D.create(de, de + Vector3.UP * ALTURA_LIVRE, 1)
		if not carro.get_world_3d().direct_space_state.intersect_ray(q).is_empty():
			return true
	return false


func capacidade(de_que: String) -> float:
	var dele := MaterialCarga.buscar(de_que)
	return minf(dele.densidade * _modelo().volume, dados.carga_maxima) if dele != null else dados.carga_maxima


func parado() -> bool:
	return not despejando and is_equal_approx(angulo, _modelo().angulo_maximo if subindo else 0.0)


func recolhido() -> bool:
	return parado() and not subindo


func para_dicionario() -> Dictionary:
	var d := super.para_dicionario()
	d["erguida"] = subindo
	return d


func restaurar(salvo: Dictionary) -> void:
	super.restaurar(salvo)
	subindo = bool(salvo.get("erguida", false))
	angulo = _modelo().angulo_maximo if subindo else 0.0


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
