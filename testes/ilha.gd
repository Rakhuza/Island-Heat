extends Node
## Teste da ilha (fase 4): o relevo entra no Terrain3D, os pisos batem com o
## mapa, as vias viram malhas com o piso certo e acima do terreno, as
## construções de cada tipo entram com colisão, as calçadas ficam na altura
## do meio-fio, os postes e as janelas acendem à noite, a colisão
## segura o carro e ele anda pela rua da largada e por uma estrada de terra.
## Uso: godot --headless --path . --fixed-fps 120 res://testes/ilha.tscn

const ALTURA_LARGADA_M := 271.3 # topo da pista no pixel (1241, 906) do relevo
const PISO_DO_TIPO := {
	"rodovia": Pisos.ASFALTO, "ligacao": Pisos.ASFALTO, "avenida": Pisos.ASFALTO, "rua": Pisos.ASFALTO,
	"estrada_antiga": Pisos.ASFALTO, "paralelepipedo": Pisos.PARALELEPIPEDO, "terra": Pisos.TERRA,
}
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
	passeio.com_trafego = false # o tráfego tem o seu teste (trafego_ilha)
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
		# Um viaduto em curva é uma sequência de tabuleiros: conta-se cada viaduto
		# pelo trecho mais alto, e nenhum trecho pode ficar enterrado no morro.
		var cadeias := _viadutos_inteiros(viadutos)
		var mais_alto := 0
		for cadeia: Array in cadeias:
			var maior := -INF
			for i: int in cadeia:
				var p := viadutos.tabuleiro(i)
				maior = maxf(maior, p.y - terreno.altura_em(p))
			if maior >= 5.0:
				mais_alto += 1
		_conferir(mais_alto >= cadeias.size() / 2, "%d de %d viadutos com 5 m ou mais sobre o terreno" % [mais_alto, cadeias.size()])
		var enterrados := 0
		for i in viadutos.quantidade:
			var pp := viadutos.pontas(i)
			for f in [0.25, 0.5, 0.75]:
				var p := pp[0].lerp(pp[1], f)
				if terreno.altura_em(p) > p.y + 0.5:
					enterrados += 1
		_conferir(enterrados == 0, "terreno abaixo dos tabuleiros (%d pontos enterrados)" % enterrados)

	_conferir_vias(ilha)
	_conferir_mini_mapa(passeio.hud, ilha)
	_conferir_predios(ilha)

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
	_conferir(carro.piso_atual == Pisos.ASFALTO, "carro lê o piso da pista")
	await _atravessar_viaduto(ilha, carro)
	await _andar_na_terra(ilha, carro)
	_conferir_calcada(ilha)
	await _conferir_noite(ilha)

	print("ILHA OK" if falhas == 0 else "ILHA FALHA (%d)" % falhas)
	get_tree().quit(0 if falhas == 0 else 1)


## Põe o carro na rodovia, um pouco antes do viaduto mais alto, e passa por cima dele.
func _atravessar_viaduto(ilha: Ilha, carro: Carro) -> void:
	var viadutos := ilha.viadutos
	var terreno := ilha.terreno
	# O primeiro trecho de um viaduto (o carro chega a ele pelo chão), o mais alto.
	var melhor := -1
	var folga_melhor := 0.0
	for cadeia: Array in _viadutos_inteiros(viadutos):
		var i: int = cadeia[0]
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


## Os tabuleiros agrupados por viaduto: cada grupo é a sequência de trechos em
## que o fim de um é o começo do outro, a partir do que começa no chão.
func _viadutos_inteiros(viadutos: ViadutosIlha) -> Array:
	var chave := func(p: Vector3) -> Vector2i: return Vector2i(roundi(p.x * 10.0), roundi(p.z * 10.0))
	var por_inicio := {}
	var fins := {}
	for i in viadutos.quantidade:
		var pp := viadutos.pontas(i)
		por_inicio[chave.call(pp[0])] = i
		fins[chave.call(pp[1])] = true
	var lista := []
	for i in viadutos.quantidade:
		if fins.has(chave.call(viadutos.pontas(i)[0])):
			continue
		var cadeia := [i]
		var k := i
		while por_inicio.has(chave.call(viadutos.pontas(k)[1])) and cadeia.size() < viadutos.quantidade:
			k = por_inicio[chave.call(viadutos.pontas(k)[1])]
			cadeia.append(k)
		lista.append(cadeia)
	return lista


## As vias como malhas: quantas são, o piso de cada tipo pela colisão e a
## pista sempre acima do terreno.
func _conferir_vias(ilha: Ilha) -> void:
	var vias := ilha.vias
	var terreno := ilha.terreno
	print("%d vias, %.0f km" % [vias.quantidade, vias.comprimento_total_m / 1000.0])
	_conferir(vias.quantidade > 900 and vias.comprimento_total_m > 300000.0, "vias da ilha inteira")
	var espaco := get_viewport().get_world_3d().direct_space_state
	for tipo: String in PISO_DO_TIPO:
		var t := vias.meio_da_via(tipo)
		var q := PhysicsRayQueryParameters3D.create(t.origin + Vector3.UP * 3.0, t.origin + Vector3.DOWN * 3.0)
		var hit := espaco.intersect_ray(q)
		var ok: bool = not hit.is_empty() and hit["collider"] is StaticBody3D \
				and hit["collider"].get_meta("piso", "") == PISO_DO_TIPO[tipo] \
				and absf(float(hit["position"].y) - t.origin.y) < 0.1
		_conferir(ok, "pista de %s com piso %s" % [tipo, PISO_DO_TIPO[tipo]])
	# A cada 20 m de cada via, o terreno tem de ficar abaixo da pista.
	var pontos := 0
	var furos := 0
	for i in vias.quantidade:
		var v := vias.via(i)
		var pp: PackedVector3Array = v["pontos"]
		var dist: PackedFloat32Array = v["distancias"]
		var s := 0.0
		var k := 1
		while s < float(v["comprimento"]):
			while k < pp.size() - 1 and dist[k] < s:
				k += 1
			var f := clampf((s - dist[k - 1]) / maxf(dist[k] - dist[k - 1], 0.001), 0.0, 1.0)
			var p := pp[k - 1].lerp(pp[k], f)
			pontos += 1
			if terreno.altura_em(p) > p.y - 0.05:
				furos += 1
			s += 20.0
	print("terreno acima da pista em %d de %d pontos" % [furos, pontos])
	_conferir(furos <= pontos / 200, "pista acima do terreno")


## As construções: de cada tipo, com colisão no telhado e a base no terreno.
func _conferir_predios(ilha: Ilha) -> void:
	var predios := ilha.predios
	print("%d construções: %d prédios, %d galpões, %d casas, %d sítios" % [predios.quantidade,
			predios.quantidade_do_tipo(PrediosIlha.Tipo.PREDIO), predios.quantidade_do_tipo(PrediosIlha.Tipo.GALPAO),
			predios.quantidade_do_tipo(PrediosIlha.Tipo.CASA), predios.quantidade_do_tipo(PrediosIlha.Tipo.SITIO)])
	var todos_os_tipos := true
	for tipo in PrediosIlha.Tipo.values():
		todos_os_tipos = todos_os_tipos and predios.quantidade_do_tipo(tipo) > 0
	_conferir(predios.quantidade > 10000 and todos_os_tipos, "construções de todos os tipos")
	var espaco := get_viewport().get_world_3d().direct_space_state
	var c := predios.caixa(predios.quantidade / 2)
	var topo := c.origin + Vector3.UP * c.basis.y.length() / 2.0
	var hit := espaco.intersect_ray(PhysicsRayQueryParameters3D.create(topo + Vector3.UP * 5.0, topo + Vector3.DOWN * 5.0))
	_conferir(not hit.is_empty() and absf(float(hit["position"].y) - topo.y) < 0.1, "colisão no telhado de uma construção")
	var enterradas := 0
	for i in range(0, predios.quantidade, 50):
		var b := predios.caixa(i)
		var base := b.origin.y - b.basis.y.length() / 2.0
		if base > ilha.terreno.altura_em(b.origin) + 0.1:
			enterradas += 1
	_conferir(enterradas == 0, "construções apoiadas no terreno (%d soltas)" % enterradas)


## O mini mapa aparece, e o ponto do carro na largada cai numa via do mapa
## (as vias são claras; a terra e as construções, escuras).
func _conferir_mini_mapa(hud: Hud, ilha: Ilha) -> void:
	var mapa := hud.mini_mapa
	var gps := ilha.mapa_gps()
	var imagem: Image = (gps["textura"] as Texture2D).get_image()
	if imagem.is_compressed():
		imagem.decompress()
	var uv := mapa.uv_do_carro()
	var px := Vector2i(uv * Vector2(imagem.get_size()))
	var cor := imagem.get_pixelv(px.clamp(Vector2i.ZERO, imagem.get_size() - Vector2i.ONE))
	print("mini mapa: carro em uv %s, cor %s" % [uv, cor])
	_conferir(mapa.visible and cor.get_luminance() > 0.45, "mini mapa com o carro sobre uma via")
	# Mapa grande: abre pausando o jogo, com os nomes e o carro na tela; fecha despausando.
	var grande: MapaIlha = passeio.mapa
	grande.abrir()
	var na_tela := grande.ponto_na_tela(grande.uv_do_carro())
	var dentro := Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).has_point(na_tela)
	print("mapa grande: %d nomes, carro na tela em %s" % [(gps["nomes"]["lugares"] as Array).size(), na_tela])
	_conferir(grande.aberto and get_tree().paused and dentro and (gps["nomes"]["lugares"] as Array).size() >= 10,
			"mapa grande abre com o carro e os nomes")
	grande.fechar()
	_conferir(not grande.aberto and not get_tree().paused, "mapa grande fecha e o jogo continua")

## A calçada da rua mais longa: na altura do meio-fio, com colisão.
func _conferir_calcada(ilha: Ilha) -> void:
	var t := ilha.vias.meio_da_via("rua")
	var meia := 4.5
	for i in ilha.vias.quantidade:
		var v := ilha.vias.via(i)
		if v["tipo"] == "rua":
			meia = float(v["largura"]) / 2.0
			break
	var p := t.origin + t.basis.x * (meia + ViasIlha.MEIO_FIO_LARGURA_M + 1.0)
	var espaco := get_viewport().get_world_3d().direct_space_state
	var hit := espaco.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 3.0, p + Vector3.DOWN * 3.0))
	var ok: bool = not hit.is_empty() and absf(float(hit["position"].y) - (t.origin.y + ViasIlha.MEIO_FIO_ALTURA_M)) < 0.05
	_conferir(ok, "calçada na altura do meio-fio")
	# Nos cruzamentos em T, a via que segue reto tem o lado sem rua contínuo.
	var continuos := 0
	var cortados := 0
	for i in ilha.vias.quantidade:
		var v := ilha.vias.via(i)
		if not ViasIlha.ESTILOS[v["tipo"]]["meio_fio"]:
			continue
		for ponta in 2:
			if float(v["cruzamento"][ponta]) <= 0.0:
				continue
			var c: Array = v["cortes"][ponta]
			if minf(c[0], c[1]) == 0.0 and maxf(c[0], c[1]) > 0.0:
				continuos += 1
			elif minf(c[0], c[1]) > 0.0:
				cortados += 1
	print("pontas em cruzamento: %d com um lado contínuo, %d cortadas dos dois lados" % [continuos, cortados])
	_conferir(continuos > 200, "calçada contínua do lado sem rua nos cruzamentos em T")


## Postes, luzes de verdade e janelas: acesos às 21h, apagados ao meio-dia.
func _conferir_noite(ilha: Ilha) -> void:
	# As luzes de verdade vão para os postes perto da câmera: o carro volta
	# para a largada, numa avenida, antes de anoitecer.
	passeio.carro.teleportar(ilha.transform_largada())
	var espera := 0.0
	while espera < 0.6:
		await get_tree().physics_frame
		espera += get_physics_process_delta_time()
	var postes := ilha.postes
	print("%d postes" % postes.quantidade)
	_conferir(postes.quantidade > 5000, "postes nas ruas e avenidas")
	Relogio.definir(21.0)
	for i in 3:
		await get_tree().process_frame
	print("às 21h: %d luzes de verdade acesas, janelas %.0f" % [postes.luzes_reais_acesas(), ilha.predios.noite()])
	_conferir(postes.acesas and postes.luzes_reais_acesas() > 0 and ilha.predios.noite() > 0.5, "luzes acesas à noite")
	Relogio.definir(12.0)
	for i in 3:
		await get_tree().process_frame
	_conferir(not postes.acesas and postes.luzes_reais_acesas() == 0 and ilha.predios.noite() < 0.5, "luzes apagadas de dia")


## Põe o carro no meio da estrada de terra mais longa e anda um pouco.
func _andar_na_terra(ilha: Ilha, carro: Carro) -> void:
	var t := ilha.vias.meio_da_via("terra")
	# O meio da estrada de terra mais longa pode cair numa subida: o carro sai
	# no sentido da descida (o teste é de andar na terra, não de subir).
	var frente := -t.basis.z * 15.0
	if ilha.terreno.altura_em(t.origin + frente) > ilha.terreno.altura_em(t.origin - frente):
		t.basis = t.basis.rotated(Vector3.UP, PI)
	carro.teleportar(Transform3D(t.basis, t.origin + Vector3.UP * 1.0))
	for i in 3:
		await get_tree().physics_frame
	var inicio := carro.global_position
	var tempo := 0.0
	while tempo < 3.0:
		await get_tree().physics_frame
		tempo += get_physics_process_delta_time()
	var andou := Vector2(carro.global_position.x - inicio.x, carro.global_position.z - inicio.z).length()
	print("na terra: andou %.0f m, piso %s, %d rodas no chão" % [andou, carro.piso_atual, carro.rodas_no_chao])
	_conferir(andou > 10.0 and carro.piso_atual == Pisos.TERRA, "o carro anda na estrada de terra")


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
