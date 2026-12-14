class_name PontoEncontro
extends Node3D
## Um encontro montado no trecho: estaciona os carros enquanto está aberto,
## avisa quando o jogador chega e lança o desafio quando ele fala com o piloto.
##
## Contrato:
##   recebe   um Encontro, o Trecho, o carro do jogador e se o desafio já foi
##            aceito (configurar());
##   oferece  pode_interagir(), interagir() e o sinal desafio_aceito(piloto).
## Quem decide o que o desafio libera é quem escuta o sinal (main.gd).

signal desafio_aceito(piloto: Piloto)

const CENA_CARRO := preload("res://veiculos/carro/carro.tscn")
## Vagas em relação ao marcador, de frente para a avenida.
const VAGAS := [Vector3(-12, 1.2, 10), Vector3(-6, 1.2, 10), Vector3(6, 1.2, 10), Vector3(12, 1.2, 10)]
## Velocidade máxima, em km/h, para conversar.
const VELOCIDADE_CONVERSA := 15.0

var encontro: Encontro
var jogador: Carro
var desafio_feito := false

var _centro := Vector3.ZERO
var _carros: Array[Carro] = []
var _carro_desafiante: Carro
var _dentro := false


func configurar(novo: Encontro, trecho: Trecho, carro_jogador: Carro, ja_aceito: bool) -> void:
	encontro = novo
	jogador = carro_jogador
	desafio_feito = ja_aceito
	_centro = trecho.marcador(encontro.marcador)
	Eventos.hora_mudou.connect(func(_h: float) -> void: _atualizar_carros())
	_atualizar_carros()


func aberto() -> bool:
	return Relogio.esta_entre(encontro.abre, encontro.fecha)


func carros_estacionados() -> int:
	return _carros.size()


func jogador_perto() -> bool:
	return jogador != null and _plano(jogador.global_position).distance_to(_plano(_centro)) < encontro.raio


func pode_interagir() -> bool:
	return aberto() and jogador_perto() and absf(jogador.velocidade_kmh()) < VELOCIDADE_CONVERSA


func interagir() -> void:
	if not pode_interagir():
		return
	if desafio_feito or encontro.desafiante == null:
		Eventos.aviso.emit(encontro.fala_vazio)
		return
	desafio_feito = true
	Eventos.aviso.emit(encontro.fala_desafio)
	desafio_aceito.emit(encontro.desafiante)
	_atualizar_carros()


func _physics_process(_delta: float) -> void:
	if encontro == null:
		return
	var perto := jogador_perto()
	if perto and not _dentro:
		if not aberto():
			Eventos.aviso.emit(encontro.mensagem_fechado)
		elif not desafio_feito and encontro.desafiante != null:
			Eventos.aviso.emit(encontro.fala_chegada)
		else:
			Eventos.aviso.emit(encontro.fala_vazio)
	_dentro = perto


## Estaciona ou tira os carros conforme o horário e o desafio.
func _atualizar_carros() -> void:
	var quer_aberto := aberto()
	var quer_desafiante := quer_aberto and not desafio_feito and encontro.desafiante != null
	if not quer_aberto and not _carros.is_empty():
		for c in _carros:
			c.queue_free()
		_carros.clear()
		_carro_desafiante = null
	if quer_aberto and _carros.is_empty():
		var vaga := 0
		if quer_desafiante:
			var p := encontro.desafiante
			_carro_desafiante = _estacionar(p.modelo_efetivo(), p.montagem, p.nome, vaga)
			vaga += 1
		for m in encontro.figurantes:
			if vaga >= VAGAS.size():
				break
			_estacionar(m, null, "", vaga)
			vaga += 1
	if not quer_desafiante and _carro_desafiante != null:
		_carros.erase(_carro_desafiante)
		_carro_desafiante.queue_free()
		_carro_desafiante = null


## Montagem null = o carro como sai de fábrica.
func _estacionar(modelo: ModeloCarro, montagem: Montagem, nome: String, vaga: int) -> Carro:
	var c: Carro = CENA_CARRO.instantiate()
	c.modelo = modelo
	c.nome_piloto = nome
	c.montagem = montagem
	c.name = "Estacionado_%d" % vaga
	add_child(c)
	c.global_transform = Transform3D(Basis(Vector3.UP, PI), _centro + VAGAS[vaga])
	_carros.append(c)
	return c


func _plano(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)
