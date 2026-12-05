class_name ControladorIA
extends ControladorPiloto
## Piloto automático: segue uma linha de corrida e ajusta a velocidade pela
## curvatura à frente e pela aderência do piso. Serve para os testes de tempo
## e é a base dos rivais.

## Pontos da linha de corrida, em ordem.
var caminho := PackedVector3Array()
## Velocidade máxima que a IA busca nas retas, em km/h.
var velocidade_reta := 165.0
## Velocidade de curva fechada com aderência 1,3, em km/h.
var velocidade_curva := 52.0
## Multiplica as duas velocidades acima: 1,0 é o piloto automático dos testes;
## valores menores deixam o rival mais lento e previsível.
var ritmo := 1.0


func preencher(comando: ComandoPiloto, carro: Carro, _delta: float) -> void:
	comando.zerar()
	if caminho.size() < 2:
		return
	var pos := carro.global_position

	# Ponto mais próximo da linha
	var melhor := 0
	var md := 1e9
	for i in caminho.size():
		var d := Vector2(caminho[i].x - pos.x, caminho[i].z - pos.z).length_squared()
		if d < md:
			md = d
			melhor = i

	# Ponto de mira, mais longe quanto maior a velocidade
	var vel := carro.linear_velocity.length()
	var olhar := 8.0 + vel * 0.5
	var alvo := caminho[caminho.size() - 1]
	var acum := 0.0
	for i in range(melhor, caminho.size() - 1):
		acum += caminho[i].distance_to(caminho[i + 1])
		if acum > olhar:
			alvo = caminho[i + 1]
			break
	var frente := -carro.global_transform.basis.z
	frente.y = 0
	var para := alvo - pos
	para.y = 0
	# signed_angle_to com eixo UP: positivo = à esquerda
	var ang := rad_to_deg(frente.normalized().signed_angle_to(para.normalized(), Vector3.UP))
	var dir := clampf(-ang / 20.0, -1.0, 1.0)

	# Velocidade-alvo pela curvatura à frente
	var curva := 0.0
	var a0 := melhor
	var a1 := mini(melhor + 12, caminho.size() - 1)
	var a2 := mini(melhor + 30, caminho.size() - 1)
	if a2 > a1 and a1 > a0:
		var d1 := caminho[a1] - caminho[a0]
		var d2 := caminho[a2] - caminho[a1]
		d1.y = 0
		d2.y = 0
		if d1.length() > 0.1 and d2.length() > 0.1:
			curva = rad_to_deg(d1.angle_to(d2))
	# A velocidade de curva cresce com a raiz da aderência disponível (como um piloto faria).
	var mu := carro.preparacao_final.aderencia_no(carro.piso_atual)
	var v_curva := velocidade_curva * ritmo * sqrt(mu / 1.3)
	var v_alvo := lerpf(velocidade_reta * ritmo, v_curva, clampf(curva / 70.0, 0.0, 1.0))
	var kmh := carro.velocidade_kmh()

	comando.direcao = dir
	if kmh < v_alvo:
		comando.acelerar = 1.0
	elif kmh > v_alvo + 8:
		comando.frear = clampf((kmh - v_alvo) / 30.0, 0.2, 1.0)
