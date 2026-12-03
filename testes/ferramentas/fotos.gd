extends Node
## Tira fotos de alguns pontos do trecho (para conferir o visual).
var main: Node
var pontos := []
var i := 0
var espera := 0

func _ready() -> void:
	Salvamento.modo_teste() # não mexe no save do jogador
	main = load("res://main.tscn").instantiate()
	add_child(main)

func _process(_d: float) -> void:
	if pontos.is_empty():
		var tr: Trecho = main.trecho
		var pa: PackedVector3Array = tr.pontos_asfalto
		var pt: PackedVector3Array = tr.pontos_terra
		pontos = [
			["1_garagem", tr.transform_largada()],
			["3_estrada_antiga", _t(pa[int(pa.size() * 0.45)] + Vector3.UP * 1.2, pa[int(pa.size() * 0.45) + 3] - pa[int(pa.size() * 0.45)])],
			["4b_terra", _t(pt[int(pt.size() * 0.4)] + Vector3.UP * 1.2, pt[int(pt.size() * 0.4) + 3] - pt[int(pt.size() * 0.4)])],
			["5_mirante", _t(Trecho.MIRANTE + Vector3(-15, 1.2, 0), Vector3(1, 0, 0.3))],
		]
	espera += 1
	if espera == 1:
		main.carro.teleportar(pontos[i][1])
		main.camera.global_position = (pontos[i][1] as Transform3D).origin + (pontos[i][1] as Transform3D).basis.z * 7 + Vector3.UP * 2.5
	if espera == 90:
		var img := get_viewport().get_texture().get_image()
		img.save_png("user://foto_%s.png" % pontos[i][0])
		i += 1
		espera = 0
		if i >= pontos.size():
			get_tree().quit()

func _t(pos: Vector3, frente: Vector3) -> Transform3D:
	frente.y = 0
	var b := Basis.looking_at(frente.normalized(), Vector3.UP)
	return Transform3D(b, pos)
