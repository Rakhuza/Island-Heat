class_name BauCaminhao
extends Implemento
## O baú de um caminhão sem carreta (ModeloBauCaminhao), como o da carreta: o
## comando (K) abre e fecha as portas de trás, parado e com espaço atrás para
## elas girarem; andando para a frente, elas fecham sozinhas. Quem passa os
## paletes é a doca do pátio de cargas (PatioCargas), que diz quando o baú
## encostou (na_doca), uma fileira por vez. Quem desenha as portas, os paletes
## e a hélice da máquina de frio é o CarroVisual, que só lê o estado.
##
## A carga é "carga_geral" (MaterialCarga), em kg; cheias() diz quantas
## fileiras se veem. O frio da carga ainda não conta: entra com os fretes.

const MATERIAL := "carga_geral"

## As portas estão abertas (ou abrindo).
var portas_abertas := false
## Quanto as portas já abriram (0 = fechadas, 1 = encostadas na lateral).
var abertura := 0.0
## A traseira encostou numa baia da doca (dito pelo PatioCargas).
var na_doca := false


func _modelo() -> ModeloBauCaminhao:
	return dados as ModeloBauCaminhao


func usar(carro: Carro) -> String:
	if absf(carro.velocidade_kmh()) > Carreta.VELOCIDADE_MANOBRA:
		return "Pare para mexer nas portas do baú."
	if not _espaco_atras(carro):
		return "Avance uns 2 m: as portas do baú precisam de espaço para girar."
	portas_abertas = not portas_abertas
	mudou = true
	return "Portas do baú abertas." if portas_abertas else "Portas do baú fechadas."


func atualizar(carro: Carro, delta: float) -> void:
	abertura = move_toward(abertura, 1.0 if portas_abertas else 0.0, delta / CargaPaletes.DURACAO_PORTAS)
	var para_frente := carro.linear_velocity.dot(-carro.global_basis.z) * 3.6
	if portas_abertas and para_frente > Carreta.VELOCIDADE_FECHA_PORTAS and _espaco_atras(carro):
		portas_abertas = false
		mudou = true
		if carro.controlador is ControladorJogador:
			Eventos.aviso.emit("As portas do baú fecharam.")


## As portas acabaram de abrir: a carga passa.
func portas_livres() -> bool:
	return portas_abertas and abertura >= 1.0


## Quantas fileiras de paletes se veem.
func cheias() -> int:
	var m := _modelo()
	return ceili(carga / maxf(m.carga_maxima, 1.0) * m.fileiras - 0.001)


## O peso de uma fileira cheia.
func peso_da_fileira() -> float:
	return _modelo().carga_maxima / maxi(_modelo().fileiras, 1)


func carregar(kg: float, _de_que: String) -> void:
	super.carregar(kg, MATERIAL)


func parado() -> bool:
	return is_equal_approx(abertura, 1.0 if portas_abertas else 0.0)


## Com as portas abertas, o K perto da prancha continua sendo do baú.
func recolhido() -> bool:
	return not portas_abertas


func para_dicionario() -> Dictionary:
	var d := super.para_dicionario()
	d["portas"] = portas_abertas
	return d


func restaurar(salvo: Dictionary) -> void:
	super.restaurar(salvo)
	portas_abertas = bool(salvo.get("portas", false))
	abertura = 1.0 if portas_abertas else 0.0


func momento_extra() -> Vector3:
	return _modelo().centro_da_carga(carga) * carga


func colisao() -> Shape3D:
	var caixa := BoxShape3D.new()
	caixa.size = _modelo().tamanho_caixa
	return caixa


func transform_colisao() -> Transform3D:
	return Transform3D(Basis.IDENTITY, _modelo().posicao_caixa)


## Nada logo atrás do baú, da altura do assoalho para cima.
func _espaco_atras(carro: Carro) -> bool:
	var m := _modelo()
	var excluir: Array[RID] = [carro.get_rid()]
	var espaco := carro.get_world_3d().direct_space_state
	var meia := m.tamanho_caixa.x * 0.5 - 0.1
	for x: float in [-meia, 0.0, meia]:
		for y: float in [m.piso + 0.1, m.piso + 1.2]:
			var de := carro.global_transform * Vector3(x, y, m.traseira - 0.2)
			var q := PhysicsRayQueryParameters3D.create(de, de + carro.global_basis.z * (Carreta.ESPACO_PORTAS + 0.2), Carreta.MASCARA_CARRO, excluir)
			if not espaco.intersect_ray(q).is_empty():
				return false
	return true
