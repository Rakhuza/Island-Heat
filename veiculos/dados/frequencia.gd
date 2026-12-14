class_name Frequencia
extends RefCounted
## Quanto um modelo (carro, caminhão ou carreta) aparece no mundo: no
## tráfego, estacionado e, no futuro, nas lojas de usados. Cada nível tem um
## peso, e sortear() escolhe um modelo da lista na proporção dos pesos.
##
## Contrato: Nivel (o campo frequencia de ModeloCarro e ModeloCarreta),
## peso(nivel), sortear(lista, rng), nome(nivel).

enum Nivel { RARA, POUCO_COMUM, COMUM, MUITO_COMUM }

const PESOS := {Nivel.RARA: 1.0, Nivel.POUCO_COMUM: 3.0, Nivel.COMUM: 6.0, Nivel.MUITO_COMUM: 10.0}
const NOMES := {Nivel.RARA: "rara", Nivel.POUCO_COMUM: "pouco comum", Nivel.COMUM: "comum", Nivel.MUITO_COMUM: "muito comum"}


static func peso(nivel: int) -> float:
	return float(PESOS.get(nivel, 0.0))


static func nome(nivel: int) -> String:
	return str(NOMES.get(nivel, ""))


## Um modelo da lista (cada um com o campo frequencia), na proporção dos
## pesos; null se a lista está vazia.
static func sortear(lista: Array, rng: RandomNumberGenerator) -> Resource:
	var total := 0.0
	for m: Resource in lista:
		total += peso(m.get("frequencia"))
	if total <= 0.0:
		return null
	var r := rng.randf() * total
	for m: Resource in lista:
		r -= peso(m.get("frequencia"))
		if r < 0.0:
			return m
	return lista[lista.size() - 1]
