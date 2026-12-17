class_name Implemento
extends RefCounted
## O que um caminhão traz atrás da cabine e se mexe, com a carga dele
## (docs/caminhoes.md). Base dos tipos (Basculante…); cada Carro tem o seu,
## criado do ModeloCarro.implemento.
##
## Contrato: usar(carro) é o comando do piloto (K) e devolve o aviso a
## mostrar; atualizar(carro, delta) roda a cada quadro de física;
## carregar(kg, material) e descarregar() mudam a carga; massa_extra() e
## momento_extra() dizem quanto ele soma à massa do caminhão e o que tira do
## lugar o centro de massa; mudou avisa o Carro para refazer a massa e a
## colisão; colisao() e transform_colisao() dão a parte que bate.

var dados: ModeloImplemento
## Carga atual, em kg, e o que é (texto; "" = vazio).
var carga := 0.0
var material := ""
## Algo mudou (posição ou carga): o Carro refaz a massa e a colisão.
var mudou := true


func _init(novos_dados: ModeloImplemento = null) -> void:
	dados = novos_dados


func usar(_carro: Carro) -> String:
	return ""


func atualizar(_carro: Carro, _delta: float) -> void:
	pass


func carregar(kg: float, de_que: String) -> void:
	carga = clampf(kg, 0.0, dados.carga_maxima)
	material = de_que if carga > 0.0 else ""
	mudou = true


func descarregar() -> void:
	carregar(0.0, "")


## Quanto da carga máxima, de 0 a 1.
func enchimento() -> float:
	return carga / dados.carga_maxima if dados.carga_maxima > 0.0 else 0.0


func massa_extra() -> float:
	return carga


## Soma ao momento (massa × posição) do caminhão, no corpo dele.
func momento_extra() -> Vector3:
	return Vector3.ZERO


## Forma da parte que bate (null = nenhuma) e onde ela está, no corpo.
func colisao() -> Shape3D:
	return null


func transform_colisao() -> Transform3D:
	return Transform3D.IDENTITY
