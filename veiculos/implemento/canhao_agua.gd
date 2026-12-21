class_name CanhaoAgua
extends Pipa
## O tanque e o canhão monitor do caminhão de bombeiros (ModeloCanhao). Enche
## como o pipa (o PatioObras vê um Pipa); o comando (K) liga e desliga o jato,
## parado ou andando, que joga a água para a frente e molha o chão onde ela cai
## (Carro.despejou, como o pipa). Quem desenha o jato é o CarroVisual, que só
## lê aspergindo.


func _canhao() -> ModeloCanhao:
	return dados as ModeloCanhao


func usar(_carro: Carro) -> String:
	if aspergindo:
		aspergindo = false
		return "Canhão desligado."
	if carga <= 0.0:
		return "O tanque está vazio. Encha na caixa d'água do pátio de obras."
	aspergindo = true
	return "Canhão ligado: jogando água à frente. K desliga."


func dica_cheio() -> String:
	return "K liga o canhão, parado ou andando."


## No chão, `alcance` metros à frente do bico (se há chão ali; senão, na
## altura das rodas).
func ponto_agua(carro: Carro) -> Vector3:
	var m := _canhao()
	var alvo := carro.global_transform * Vector3(m.bico.x, m.bico.y, m.bico.z - m.alcance)
	var chao := carro.global_transform * Vector3(m.bico.x, -carro.raio_roda - 0.3, m.bico.z - m.alcance)
	if not carro.is_inside_tree():
		return chao
	var consulta := PhysicsRayQueryParameters3D.create(alvo, chao + (chao - alvo).normalized() * 4.0, 1)
	consulta.exclude = [carro.get_rid()]
	var hit := carro.get_world_3d().direct_space_state.intersect_ray(consulta)
	return hit["position"] if not hit.is_empty() else chao
