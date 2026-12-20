class_name Implemento
extends RefCounted
## O que um caminhão traz atrás da cabine e se mexe, com a carga dele
## (docs/caminhoes.md). Base dos tipos (Basculante, Poliguindaste); cada Carro tem o seu,
## criado do ModeloCarro.implemento.
##
## A carga é de um MaterialCarga (material é o id dele).
##
## Contrato: usar(carro) é o comando do piloto (K) e devolve o aviso a
## mostrar; atualizar(carro, delta) roda a cada quadro de física;
## carregar(kg, material) e descarregar() mudam a carga; massa_extra() e
## momento_extra() dizem quanto ele soma à massa do caminhão e o que tira do
## lugar o centro de massa; para_dicionario() e restaurar() são o save (quem
## guarda é a FrotaJogador), e parado() diz se nada está se mexendo; mudou avisa
## o Carro para refazer a massa e a colisão; colisao(), colide() e
## transform_colisao() dão a parte que bate. Numa manobra que não pode ser
## largada no meio, ocupado() impede a troca de veículo, trava_rodas() segura o
## caminhão e interromper() a encerra no ato (teleporte, troca de modelo).
## descrever_carga() é o texto do painel ("" = vazio).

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
	carga = clampf(kg, 0.0, capacidade(de_que))
	material = de_que if carga > 0.0 else ""
	mudou = true


func descarregar() -> void:
	carregar(0.0, "")


## Quantos quilos deste material cabem.
func capacidade(_de_que: String) -> float:
	return dados.carga_maxima


## Quanto do que cabe, de 0 a 1.
func enchimento() -> float:
	return carga / maxf(capacidade(material), 1.0)


## Nada está se mexendo nem caindo (dá para gravar).
func parado() -> bool:
	return true


## Parado na posição de andar na estrada.
func recolhido() -> bool:
	return parado()


func ocupado() -> bool:
	return false


func trava_rodas() -> bool:
	return false


func interromper() -> void:
	pass


func descrever_carga() -> String:
	return MaterialCarga.descrever(carga, material) if carga > 0.0 else ""


func para_dicionario() -> Dictionary:
	return {"carga": carga, "material": material}


func restaurar(salvo: Dictionary) -> void:
	carregar(float(salvo.get("carga", 0.0)), str(salvo.get("material", "")))


func massa_extra() -> float:
	return carga


## Soma ao momento (massa × posição) do caminhão, no corpo dele.
func momento_extra() -> Vector3:
	return Vector3.ZERO


## Forma da parte que bate (null = nenhuma) e onde ela está, no corpo.
func colisao() -> Shape3D:
	return null


## A parte está batendo agora.
func colide() -> bool:
	return true


func transform_colisao() -> Transform3D:
	return Transform3D.IDENTITY
