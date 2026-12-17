class_name Poliguindaste
extends Implemento
## Os braços que pegam e largam a caçamba de entulho (ModeloPoliguindaste).
## Parado, o comando começa a manobra: as sapatas descem, os braços giram para
## trás, pegam a caçamba do chão (ou largam a que está em cima), voltam e as
## sapatas sobem. Durante a manobra as rodas ficam travadas (trava_rodas()) e o
## jogador não troca de veículo (ocupado()).
##
## Para pegar, a caçamba tem de estar atrás do caminhão. O alinhamento segue a
## opção do engate (Carreta.engate_assistido): no realista, o jogador dá ré até
## ela ficar sob os braços; no assistido, basta parar perto e ela se alinha.
##
## Em cima do caminhão a caçamba é estado (tem, entulho), e vai no save com ele
## (para_dicionario()); no chão, é uma CacambaEntulho. Quem cria a que foi
## largada é o CacambasMundo, pelo sinal Carro.largou_cacamba. Quem desenha é o
## CarroVisual, que só lê tem, entulho, angulo, patolas e transform_cacamba().

enum Fase { PARADO, SAPATAS_DESCEM, BRACOS_VAO, BRACOS_VOLTAM, SAPATAS_SOBEM }

## Só mexe nos braços abaixo desta velocidade (km/h).
const VELOCIDADE_MANOBRA := 3.0
## Folga para pegar no realista: para os lados, ao longo e de ângulo (graus).
const FOLGA_LADO := 0.35
const FOLGA_LONGO := 0.5
const FOLGA_ANGULO := 12.0
## E no assistido (distância e ângulo).
const DISTANCIA_ASSISTIDO := 3.0
const ANGULO_ASSISTIDO := 45.0
## Diferença de altura entre o chão da caçamba e o do caminhão.
const FOLGA_ALTURA := 0.5
## Até onde (m) procura uma caçamba, para o aviso e a dica.
const RAIO_PROCURA := 9.0
## O terreno não pode inclinar mais que isto (graus).
const INCLINACAO_MAXIMA := 10.0
## Altura livre (m) de que os braços precisam, do assoalho para cima.
const ALTURA_LIVRE := 2.9
## Segundos para a caçamba pegada torta se acertar nas correntes.
const ACERTO := 1.5

var fase := Fase.PARADO
## Ângulo dos braços (graus) e as sapatas (0 = erguidas, 1 = no chão).
var angulo := 0.0
var patolas := 0.0
## Há uma caçamba no caminhão (no assoalho ou pendurada) e o entulho dela (kg).
var tem := false
var entulho := 0.0

## A caçamba do chão que vai ser pegada.
var _alvo: CacambaEntulho
var _alvo_inicio := Transform3D()
## Quanto a caçamba pegada estava fora do lugar, no corpo, e quanto falta acertar.
var _torta := Transform3D()
var _falta_acertar := 0.0
var _avisada: CacambaEntulho
var _t_dica := 0.0


func _init(novos_dados: ModeloImplemento = null) -> void:
	super(novos_dados)
	angulo = _modelo().angulo_assoalho


func _modelo() -> ModeloPoliguindaste:
	return dados as ModeloPoliguindaste


func usar(carro: Carro) -> String:
	if ocupado():
		return "Espere os braços terminarem."
	if absf(carro.velocidade_kmh()) > VELOCIDADE_MANOBRA:
		return "Pare para mexer nos braços."
	if carro.global_basis.y.angle_to(Vector3.UP) > deg_to_rad(INCLINACAO_MAXIMA):
		return "O terreno é torto demais para os braços."
	if _tem_teto(carro):
		return "Não há espaço em cima para girar os braços."
	if tem:
		if not _atras_livre(carro):
			return "Não há espaço atrás para largar a caçamba."
		fase = Fase.SAPATAS_DESCEM
		return "Largando a caçamba."
	var procura := procurar(carro)
	if procura["motivo"] != "":
		return procura["motivo"]
	_alvo = procura["cacamba"]
	_alvo.prender(true)
	_alvo_inicio = _alvo.global_transform
	_avisada = _alvo
	fase = Fase.SAPATAS_DESCEM
	return "Pegando a %s." % CacambaEntulho.descrever(_alvo.entulho)


## A caçamba que dá para pegar agora: {"cacamba": ou null, "motivo": texto para
## o jogador (vazio = pode)}.
func procurar(carro: Carro, assistido := Carreta.engate_assistido) -> Dictionary:
	var m := _modelo()
	var certo := m.fundo_cacamba(m.angulo_chao)
	var c := CacambaEntulho.procurar(carro.global_transform * certo, RAIO_PROCURA)
	if c == null:
		return {"cacamba": null, "motivo": "Nenhuma caçamba atrás do caminhão."}
	var fora := carro.global_transform.affine_inverse() * c.global_position - certo
	var graus := rad_to_deg(absf(_desvio(carro, c)))
	var motivo := ""
	if c.global_basis.y.y < 0.9:
		motivo = "A caçamba está tombada."
	elif absf(fora.y) > FOLGA_ALTURA:
		motivo = "A caçamba não está na altura do caminhão."
	elif assistido:
		if Vector2(fora.x, fora.z).length() > DISTANCIA_ASSISTIDO:
			motivo = "Pare com a traseira mais perto da caçamba."
		elif graus > ANGULO_ASSISTIDO:
			motivo = "Vire a traseira do caminhão para a caçamba."
	elif graus > FOLGA_ANGULO:
		motivo = "Alinhe o caminhão com a caçamba."
	elif fora.z > FOLGA_LONGO:
		motivo = "Dê ré até a caçamba ficar sob os braços (falta %s m)." % ("%.1f" % fora.z).replace(".", ",")
	elif fora.z < -FOLGA_LONGO:
		motivo = "Ande %s m para a frente: a caçamba está perto demais." % ("%.1f" % -fora.z).replace(".", ",")
	elif absf(fora.x) > FOLGA_LADO:
		motivo = "A caçamba está %s cm para a %s." % [roundi(absf(fora.x) * 100.0), "direita" if fora.x > 0.0 else "esquerda"]
	return {"cacamba": c, "motivo": motivo}


## Ângulo (rad) entre a caçamba e o caminhão; ela é igual dos dois lados, então
## nunca passa de 90 graus.
static func _desvio(carro: Carro, c: CacambaEntulho) -> float:
	var a := carro.global_basis.z
	var b := c.global_basis.z
	return wrapf(atan2(b.x, b.z) - atan2(a.x, a.z), -PI / 2.0, PI / 2.0)


func atualizar(carro: Carro, delta: float) -> void:
	var m := _modelo()
	match fase:
		Fase.PARADO:
			_dar_dica(carro, delta)
			return
		Fase.SAPATAS_DESCEM:
			patolas = move_toward(patolas, 1.0, delta / m.duracao_patolas)
			if patolas >= 1.0:
				fase = Fase.BRACOS_VAO
		Fase.BRACOS_VAO:
			if not tem and not is_instance_valid(_alvo):
				_alvo = null
				fase = Fase.BRACOS_VOLTAM
			else:
				_girar(m.angulo_chao, delta)
				if _alvo != null and Carreta.engate_assistido:
					_alinhar_alvo(carro)
				if is_equal_approx(angulo, m.angulo_chao):
					if tem:
						_largar(carro)
					else:
						_pegar(carro)
					fase = Fase.BRACOS_VOLTAM
		Fase.BRACOS_VOLTAM:
			_falta_acertar = maxf(_falta_acertar - delta / ACERTO, 0.0)
			_girar(m.angulo_assoalho, delta)
			if is_equal_approx(angulo, m.angulo_assoalho):
				fase = Fase.SAPATAS_SOBEM
		Fase.SAPATAS_SOBEM:
			patolas = move_toward(patolas, 0.0, delta / m.duracao_patolas)
			if patolas <= 0.0:
				fase = Fase.PARADO
				if tem:
					Eventos.aviso.emit("No caminhão: %s. K a larga." % CacambaEntulho.descrever(entulho))
	mudou = true


## Gira os braços, mais devagar no começo e no fim.
func _girar(alvo: float, delta: float) -> void:
	var m := _modelo()
	var t := inverse_lerp(m.angulo_assoalho, m.angulo_chao, angulo)
	var ritmo := clampf(minf(t, 1.0 - t) * 6.0, 0.25, 1.0) * 1.25
	angulo = move_toward(angulo, alvo, (m.angulo_chao - m.angulo_assoalho) / m.duracao * ritmo * delta)


## No assistido, a caçamba vai para debaixo dos braços enquanto eles descem.
func _alinhar_alvo(carro: Carro) -> void:
	var m := _modelo()
	var t := smoothstep(0.2, 1.0, inverse_lerp(m.angulo_assoalho, m.angulo_chao, angulo))
	var certo := carro.global_transform * m.fundo_cacamba(m.angulo_chao)
	var base := _alvo_inicio.basis.orthonormalized()
	var giro := -_desvio_de(carro.global_basis, base)
	_alvo.global_transform = Transform3D(Basis(Vector3.UP, giro * t) * base,
		Vector3(lerpf(_alvo_inicio.origin.x, certo.x, t), _alvo_inicio.origin.y, lerpf(_alvo_inicio.origin.z, certo.z, t)))


static func _desvio_de(a: Basis, b: Basis) -> float:
	return wrapf(atan2(b.z.x, b.z.z) - atan2(a.z.x, a.z.z), -PI / 2.0, PI / 2.0)


func _pegar(carro: Carro) -> void:
	tem = true
	entulho = _alvo.entulho
	carga = CacambaEntulho.MASSA_VAZIA + entulho
	var no_corpo := carro.global_transform.affine_inverse() * _alvo.global_transform
	# Vista pelo outro lado, a caçamba é a mesma.
	if no_corpo.basis.z.z < 0.0:
		no_corpo.basis = no_corpo.basis * Basis(Vector3.UP, PI)
	_torta = Transform3D(no_corpo.basis, no_corpo.origin - _modelo().fundo_cacamba(angulo))
	_falta_acertar = 1.0
	var pegada := _alvo
	_alvo = null
	# Por último: quem ouve grava o save, que já tem de ver a caçamba aqui.
	pegada.recolher()


func _largar(carro: Carro) -> void:
	var t := carro.global_transform * transform_cacamba()
	var kg := entulho
	tem = false
	entulho = 0.0
	carga = 0.0
	# Assenta no chão, que pode estar um pouco acima ou abaixo.
	var q := PhysicsRayQueryParameters3D.create(t.origin + Vector3.UP, t.origin + Vector3.DOWN, 1)
	var r := carro.get_world_3d().direct_space_state.intersect_ray(q)
	if not r.is_empty():
		t.origin.y = (r["position"] as Vector3).y + 0.03
	carro.largou_cacamba.emit(kg, t)
	Eventos.aviso.emit("Caçamba no chão.")


## Para a manobra no ato (o caminhão foi teleportado ou trocou de modelo): a
## caçamba fica onde está, no chão ou no caminhão.
func interromper() -> void:
	if _alvo != null and is_instance_valid(_alvo):
		_alvo.prender(false)
	_alvo = null
	fase = Fase.PARADO
	angulo = _modelo().angulo_assoalho
	patolas = 0.0
	_falta_acertar = 0.0
	mudou = true


func ocupado() -> bool:
	return fase != Fase.PARADO


func trava_rodas() -> bool:
	return ocupado()


func parado() -> bool:
	return not ocupado()


## A caçamba pendurada (ou no assoalho), no corpo do caminhão.
func transform_cacamba() -> Transform3D:
	var t := Transform3D(Basis.IDENTITY, _modelo().fundo_cacamba(angulo))
	if _falta_acertar > 0.0:
		var f := smoothstep(0.0, 1.0, _falta_acertar)
		t = Transform3D(Basis.IDENTITY.slerp(_torta.basis.orthonormalized(), f), t.origin + _torta.origin * f)
	return t


func _tem_teto(carro: Carro) -> bool:
	var m := _modelo()
	for z: float in [m.fundo_cacamba(m.angulo_assoalho).z, m.eixo.z, m.eixo.z + 1.6]:
		var de := carro.global_transform * Vector3(0, m.eixo.y + 0.2, z)
		var q := PhysicsRayQueryParameters3D.create(de, de + Vector3.UP * ALTURA_LIVRE, 1)
		if not carro.get_world_3d().direct_space_state.intersect_ray(q).is_empty():
			return true
	return false


## O lugar da caçamba no chão está livre (cenário, veículos e outras caçambas).
func _atras_livre(carro: Carro) -> bool:
	var m := _modelo()
	var caixa := BoxShape3D.new()
	caixa.size = Vector3(1.9, 0.9, 2.9)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = caixa
	q.transform = carro.global_transform * Transform3D(Basis.IDENTITY, m.fundo_cacamba(m.angulo_chao) + Vector3(0, 0.85, 0.05))
	q.collision_mask = 1 | 2
	q.exclude = [carro.get_rid()]
	return carro.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


## Quem chega perto de uma caçamba com o caminhão vazio ganha uma dica, uma vez.
func _dar_dica(carro: Carro, delta: float) -> void:
	_t_dica -= delta
	if _t_dica > 0.0 or tem or not carro.controlador is ControladorJogador:
		return
	_t_dica = 0.5
	var m := _modelo()
	var c := CacambaEntulho.procurar(carro.global_transform * m.fundo_cacamba(m.angulo_chao), RAIO_PROCURA)
	if c == null:
		_avisada = null
	elif c != _avisada:
		_avisada = c
		var modo := "pare com a traseira perto dela" if Carreta.engate_assistido else "dê ré até ela ficar sob os braços"
		Eventos.aviso.emit("Uma %s: %s e aperte K." % [CacambaEntulho.descrever(c.entulho), modo])


func descrever_carga() -> String:
	return CacambaEntulho.descrever(entulho) if tem else ""


func para_dicionario() -> Dictionary:
	return {"cacamba": tem, "entulho": entulho}


func restaurar(salvo: Dictionary) -> void:
	interromper()
	tem = bool(salvo.get("cacamba", false))
	entulho = clampf(float(salvo.get("entulho", 0.0)), 0.0, CacambaEntulho.ENTULHO_MAXIMO) if tem else 0.0
	carga = CacambaEntulho.MASSA_VAZIA + entulho if tem else 0.0
	mudou = true


## A caçamba no lugar dela; pendurada atrás do eixo, as sapatas seguram.
func momento_extra() -> Vector3:
	var p := transform_cacamba() * Vector3(0, 0.6, 0)
	p.z = minf(p.z, _modelo().apoio_patolas)
	return p * carga


func colisao() -> Shape3D:
	return CacambaEntulho.forma()


## Só bate com a caçamba assentada: girando, ela passaria pelo chão e
## empurraria o caminhão.
func colide() -> bool:
	return tem and fase == Fase.PARADO


func transform_colisao() -> Transform3D:
	return transform_cacamba()
