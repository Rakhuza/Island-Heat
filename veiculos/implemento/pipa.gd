class_name Pipa
extends Implemento
## Tanque de água do caminhão-pipa (ModeloPipa). O comando (K) abre e fecha a
## barra de aspersão, parado ou andando: aberta, a água sai na vazão do
## modelo e o caminhão fica mais leve a cada metro. O que cai vai pelo sinal
## Carro.despejou, um punhado a cada PASSO metros andados (ou a cada
## PAUSA segundos parado), no meio da barra, para quem molha o chão
## (RastroMolhado). Quem enche é a caixa d'água do pátio de obras (PatioObras).
## Quem desenha a água saindo é o CarroVisual, que só lê aspergindo.
## O canhão do caminhão de bombeiros (CanhaoAgua) é um Pipa que joga a água
## para a frente: ele troca ponto_agua() e os textos.

const MATERIAL := "agua"
## De quantos em quantos metros (ou segundos, parado) a água que caiu é avisada.
const PASSO := 1.6
const PAUSA := 0.5

## A barra está aberta e sai água.
var aspergindo := false

var _caiu := 0.0
var _andou := 0.0
var _parado := 0.0
var _anterior := Vector3.INF


func _modelo() -> ModeloPipa:
	return dados as ModeloPipa


func usar(_carro: Carro) -> String:
	if aspergindo:
		aspergindo = false
		return "Barra fechada."
	if carga <= 0.0:
		return "O tanque está vazio. Encha na caixa d'água do pátio de obras."
	aspergindo = true
	return "Barra aberta: molhando o chão. K fecha."


## O que dizer quando o tanque acaba de encher.
func dica_cheio() -> String:
	return "K abre a barra de aspersão, parado ou andando."


## Onde a água que sai agora cai, no mundo.
func ponto_agua(carro: Carro) -> Vector3:
	return carro.global_transform * _modelo().ponto_barra


func atualizar(carro: Carro, delta: float) -> void:
	if not aspergindo:
		_anterior = Vector3.INF
		return
	var m := _modelo()
	var kg := minf(capacidade(MATERIAL) / maxf(m.segundos_esvaziar, 1.0) * delta, carga)
	# O resto do fundo vai junto, para o tanque ficar vazio de vez.
	if carga - kg < 2.0:
		kg = carga
	carregar(carga - kg, MATERIAL)
	_caiu += kg
	var ponto := ponto_agua(carro)
	if _anterior != Vector3.INF:
		_andou += Vector2(ponto.x - _anterior.x, ponto.z - _anterior.z).length()
	_anterior = ponto
	_parado += delta
	if _andou >= PASSO or _parado >= PAUSA or carga <= 0.0:
		carro.despejou.emit(MATERIAL, _caiu, ponto)
		_caiu = 0.0
		_andou = 0.0
		_parado = 0.0
	if carga <= 0.0:
		aspergindo = false
		if carro.controlador is ControladorJogador:
			Eventos.aviso.emit("Tanque vazio. Encha na caixa d'água do pátio de obras.")


func capacidade(_de_que: String) -> float:
	var agua := MaterialCarga.buscar(MATERIAL)
	return minf(agua.densidade * _modelo().volume, dados.carga_maxima) if agua != null else dados.carga_maxima


func carregar(kg: float, _de_que: String) -> void:
	super.carregar(kg, MATERIAL)


func parado() -> bool:
	return not aspergindo


func interromper() -> void:
	aspergindo = false
	_anterior = Vector3.INF


## O centro da água: cheia, no meio do tanque; com pouca, perto do fundo.
func momento_extra() -> Vector3:
	var m := _modelo()
	var centro := m.centro_carga
	centro.y = lerpf(m.fundo + 0.05, m.centro_carga.y, pow(enchimento(), 0.7))
	return centro * carga


func colisao() -> Shape3D:
	var caixa := BoxShape3D.new()
	caixa.size = _modelo().tamanho_caixa
	return caixa


func transform_colisao() -> Transform3D:
	return Transform3D(Basis.IDENTITY, _modelo().posicao_caixa)
