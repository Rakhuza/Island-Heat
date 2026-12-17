extends Node
class Parado extends ControladorPiloto:
	func preencher(comando: ComandoPiloto, _carro: Carro, _delta: float) -> void:
		comando.zerar()
		comando.freio_de_mao = true
func _ready() -> void:
	Salvamento.modo_teste()
	var passeio: Node = load("res://passeio_ilha.tscn").instantiate()
	add_child(passeio)
	await passeio.pronto
	passeio.carro.definir_controlador(Parado.new())
	for s in 4:
		var d: Array[float] = []
		for v in passeio.trafego.veiculos:
			d.append(v.global_position.distance_to(passeio.carro.global_position))
		d.sort()
		var perto := d.filter(func(x): return x < 200.0).size()
		print("t=%d s: %d carros, %d a menos de 200 m, mais perto %.0f m, visiveis=%s" % [s * 10, d.size(), perto, d[0], passeio.trafego.veiculos.filter(func(v): return v.is_visible_in_tree()).size()])
		for i in 1200:
			await get_tree().physics_frame
	get_tree().quit()
