extends Node
## Teste da ilha (fase 4): o relevo entra no Terrain3D, os pisos batem com o
## mapa, a colisão segura o carro e ele anda pela rua da largada.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/ilha.tscn

const ALTURA_LARGADA_M := 271.6 # pixel (1244, 905) do relevo_ilha.r16
const TEMPO_DIRIGINDO_S := 6.0


class Reto extends ControladorPiloto:
	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.acelerar = 0.5


var passeio: Node
var falhas := 0


func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	passeio = load("res://passeio_ilha.tscn").instantiate()
	add_child(passeio)
	var t0 := Time.get_ticks_msec()
	await passeio.pronto
	print("ilha carregada em %.1f s" % ((Time.get_ticks_msec() - t0) / 1000.0))
	var ilha: Ilha = passeio.ilha
	var terreno := ilha.terreno
	var carro: Carro = passeio.carro

	_conferir(terreno.esta_carregado, "relevo importado")
	var largada := ilha.marcador("largada")
	_conferir(absf(largada.y - ALTURA_LARGADA_M) < 0.5, "altura da largada %.1f m" % largada.y)
	_conferir(terreno.piso_em(largada) == Pisos.ASFALTO, "largada no asfalto")
	_conferir(terreno.piso_em(Vector3(0, 0, -20000)) == Pisos.GRAMA, "fora do mapa é grama")
	_conferir(terreno.altura_em(terreno.pixel_para_mundo(Vector2(30, 870))) < 0.0, "mar a oeste da capital")

	# A colisão do terreno diz o piso de cada ponto: procura um ponto de terra.
	var terra := _primeiro_pixel(terreno, 2)
	var pos_terra := terreno.pixel_para_mundo(Vector2(terra))
	# A colisão só existe em volta do alvo (o carro): leva o alvo até lá.
	var alvo := Node3D.new()
	add_child(alvo)
	alvo.global_position = pos_terra
	terreno.set_collision_target(alvo)
	for i in 3:
		await get_tree().physics_frame
	var q := PhysicsRayQueryParameters3D.create(pos_terra + Vector3.UP * 600.0, pos_terra + Vector3.DOWN * 100.0)
	var hit := get_viewport().get_world_3d().direct_space_state.intersect_ray(q)
	_conferir(not hit.is_empty() and hit["collider"] == terreno, "colisão do terreno")
	if not hit.is_empty():
		_conferir(absf(float(hit["position"].y) - terreno.altura_em(pos_terra)) < 1.0, "colisão na altura do relevo")
		_conferir(str(hit["collider"].call("piso_em", hit["position"])) == Pisos.TERRA, "piso de terra pela colisão")

	# Viadutos: o tabuleiro fica acima do terreno e tem colisão própria, com piso de asfalto.
	var viadutos: ViadutosIlha = ilha.viadutos
	_conferir(viadutos.quantidade > 0, "%d viadutos" % viadutos.quantidade)
	if viadutos.quantidade > 0:
		var topo := viadutos.tabuleiro(0)
		var qv := PhysicsRayQueryParameters3D.create(topo + Vector3.UP * 5.0, topo + Vector3.DOWN * 5.0)
		var hv := get_viewport().get_world_3d().direct_space_state.intersect_ray(qv)
		_conferir(not hv.is_empty() and hv["collider"] is StaticBody3D and hv["collider"].get_meta("piso", "") == Pisos.ASFALTO,
				"colisão do viaduto, com piso de asfalto")
		if not hv.is_empty():
			_conferir(absf(float(hv["position"].y) - topo.y) < 0.2, "tabuleiro na altura do perfil")
		var ingremes := 0
		for i in viadutos.quantidade:
			var pp := viadutos.pontas(i)
			var plano := Vector2(pp[1].x - pp[0].x, pp[1].z - pp[0].z).length()
			if absf(pp[1].y - pp[0].y) > 0.085 * plano + 0.5:
				ingremes += 1
		_conferir(ingremes == 0, "tabuleiros na rampa da rodovia (%d íngremes)" % ingremes)
		var mais_alto := 0
		for i in viadutos.quantidade:
			var p := viadutos.tabuleiro(i)
			if p.y - terreno.altura_em(p) >= 5.0:
				mais_alto += 1
		_conferir(mais_alto >= viadutos.quantidade / 2, "%d de %d tabuleiros com 5 m ou mais sobre o terreno" % [mais_alto, viadutos.quantidade])

	terreno.set_collision_target(carro)
	alvo.queue_free()
	for i in 3:
		await get_tree().physics_frame
	carro.definir_controlador(Reto.new())
	var inicio := carro.global_position
	var t := 0.0
	while t < TEMPO_DIRIGINDO_S:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	var fim := carro.global_position
	var andou := Vector2(fim.x - inicio.x, fim.z - inicio.z).length()
	print("andou %.0f m a %.0f km/h, piso %s, %d rodas no chão" % [andou, carro.velocidade_kmh(), carro.piso_atual, carro.rodas_no_chao])
	_conferir(andou > 40.0, "o carro anda")
	_conferir(carro.rodas_no_chao >= 3, "rodas no chão")
	_conferir(absf(fim.y - terreno.altura_em(fim)) < 3.0, "carro sobre o relevo")
	_conferir(carro.piso_atual == Pisos.ASFALTO, "carro lê o piso do terreno")
	await _atravessar_viaduto(ilha, carro)

	print("ILHA OK" if falhas == 0 else "ILHA FALHA (%d)" % falhas)
	get_tree().quit(0 if falhas == 0 else 1)


## Põe o carro na rodovia, um pouco antes do viaduto mais alto, e passa por cima dele.
func _atravessar_viaduto(ilha: Ilha, carro: Carro) -> void:
	var viadutos := ilha.viadutos
	var terreno := ilha.terreno
	var melhor := -1
	var folga_melhor := 0.0
	for i in viadutos.quantidade:
		var p := viadutos.tabuleiro(i)
		var pp := viadutos.pontas(i)
		var folga := p.y - terreno.altura_em(p)
		if folga > folga_melhor and pp[0].distance_to(pp[1]) > 40.0:
			melhor = i
			folga_melhor = folga
	if melhor < 0:
		_conferir(false, "um viaduto para atravessar")
		return
	var de := viadutos.pontas(melhor)[0]
	var ate := viadutos.pontas(melhor)[1]
	var rumo := Vector3(ate.x - de.x, 0.0, ate.z - de.z).normalized()
	var inicio := de - rumo * 25.0
	inicio.y = terreno.altura_em(inicio)
	carro.teleportar(Transform3D(Basis.looking_at(rumo, Vector3.UP), inicio + Vector3.UP * 1.2))
	for i in 3:
		await get_tree().physics_frame
	var meio := viadutos.tabuleiro(melhor)
	var passou_por_cima := false
	var t := 0.0
	while t < 15.0 and not passou_por_cima:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var c := carro.global_position
		if Vector2(c.x - meio.x, c.z - meio.z).length() < 6.0:
			passou_por_cima = absf(c.y - meio.y) < 2.5
			if not passou_por_cima:
				break
	print("viaduto %d: %.1f m sobre o terreno; carro a %.1f m do topo no meio" % [melhor, folga_melhor, carro.global_position.y - meio.y])
	_conferir(passou_por_cima, "o carro passa por cima do viaduto")


func _primeiro_pixel(terreno: TerrenoIlha, indice: int) -> Vector2i:
	var pisos: Image = load(TerrenoIlha.PASTA + "pisos_ilha.png")
	pisos.convert(Image.FORMAT_L8)
	var dados := pisos.get_data()
	var i := dados.find(indice)
	return Vector2i(i % terreno.tamanho_px.x, i / terreno.tamanho_px.x)


func _conferir(ok: bool, o_que: String) -> void:
	print(("ok     " if ok else "FALHA  ") + o_que)
	if not ok:
		falhas += 1
