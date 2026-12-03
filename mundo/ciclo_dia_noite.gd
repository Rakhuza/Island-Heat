class_name CicloDiaNoite
extends Node
## Muda céu, sol (ou lua), luz ambiente e postes conforme a hora do Relogio.
##
## Contrato: recebe a luz principal, o Environment e as luzes noturnas do trecho
## (configurar()); escuta Eventos.hora_mudou. Não muda nada na física.

## Quadros-chave: hora, cor do alto do céu, cor do horizonte, luz ambiente,
## energia da luz principal, cor da luz principal. Entre eles, interpola.
const QUADROS := [
	[0.0, Color(0.02, 0.03, 0.07), Color(0.07, 0.08, 0.14), 0.25, 0.18, Color(0.6, 0.7, 1.0)],
	[5.0, Color(0.02, 0.03, 0.07), Color(0.07, 0.08, 0.14), 0.25, 0.18, Color(0.6, 0.7, 1.0)],
	[5.5, Color(0.05, 0.06, 0.14), Color(0.3, 0.2, 0.22), 0.35, 0.0, Color(1.0, 0.6, 0.4)],
	[6.0, Color(0.12, 0.14, 0.3), Color(0.85, 0.5, 0.35), 0.6, 0.6, Color(1.0, 0.65, 0.4)],
	[8.0, Color(0.25, 0.45, 0.8), Color(0.75, 0.8, 0.85), 1.0, 1.3, Color(1.0, 0.95, 0.88)],
	[16.0, Color(0.25, 0.45, 0.8), Color(0.75, 0.8, 0.85), 1.0, 1.3, Color(1.0, 0.95, 0.88)],
	[18.0, Color(0.16, 0.2, 0.42), Color(0.95, 0.55, 0.32), 1.1, 1.4, Color(1.0, 0.7, 0.45)],
	[19.0, Color(0.06, 0.07, 0.17), Color(0.35, 0.2, 0.2), 0.5, 0.0, Color(1.0, 0.5, 0.3)],
	[19.5, Color(0.03, 0.04, 0.09), Color(0.1, 0.1, 0.17), 0.3, 0.15, Color(0.6, 0.7, 1.0)],
	[24.0, Color(0.02, 0.03, 0.07), Color(0.07, 0.08, 0.14), 0.25, 0.18, Color(0.6, 0.7, 1.0)],
]
## Entre estas horas a luz principal é o sol; fora delas, a lua.
const NASCER := 5.5
const POR := 19.0
## Postes acesos entre estas horas.
const ACENDER := 18.25
const APAGAR := 6.25
## Direção (azimute) da luz principal, em graus.
const AZIMUTE := -60.0
const ELEVACAO_LUA := 40.0

var _luz: DirectionalLight3D
var _ambiente: Environment
var _ceu: ProceduralSkyMaterial
var _luzes: Array[Light3D] = []


func configurar(luz: DirectionalLight3D, ambiente: Environment, luzes_noturnas: Array[Light3D]) -> void:
	_luz = luz
	_ambiente = ambiente
	_ceu = ambiente.sky.sky_material as ProceduralSkyMaterial if ambiente.sky != null else null
	_luzes = luzes_noturnas
	if not Eventos.hora_mudou.is_connected(aplicar):
		Eventos.hora_mudou.connect(aplicar)
	aplicar(Relogio.hora)


func aplicar(hora: float) -> void:
	if _luz == null:
		return
	var a: Array = QUADROS[0]
	var b: Array = QUADROS[1]
	for i in QUADROS.size() - 1:
		if hora >= float(QUADROS[i][0]) and hora <= float(QUADROS[i + 1][0]):
			a = QUADROS[i]
			b = QUADROS[i + 1]
			break
	var t := inverse_lerp(float(a[0]), float(b[0]), hora)
	var topo: Color = (a[1] as Color).lerp(b[1], t)
	var horizonte: Color = (a[2] as Color).lerp(b[2], t)
	if _ceu != null:
		_ceu.sky_top_color = topo
		_ceu.sky_horizon_color = horizonte
		_ceu.ground_horizon_color = horizonte * 0.65
	_ambiente.ambient_light_energy = lerpf(float(a[3]), float(b[3]), t)
	_ambiente.fog_light_color = horizonte.lerp(topo, 0.3)
	_luz.light_energy = lerpf(float(a[4]), float(b[4]), t)
	_luz.light_color = (a[5] as Color).lerp(b[5], t)

	var elevacao := ELEVACAO_LUA
	if hora >= NASCER and hora < POR:
		elevacao = maxf(sin((hora - 6.0) / 12.0 * PI) * 65.0, 3.0)
	_luz.rotation_degrees = Vector3(-elevacao, AZIMUTE, 0)

	var acesas := hora >= ACENDER or hora < APAGAR
	for l in _luzes:
		l.visible = acesas
