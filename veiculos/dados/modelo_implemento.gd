class_name ModeloImplemento
extends Resource
## O que um caminhão traz atrás da cabine e se mexe (docs/caminhoes.md): base
## dos dados de cada tipo de implemento (ModeloBasculante…). Fica em
## ModeloCarro.implemento; criar() dá o Implemento que o Carro usa.

## Carga que o implemento aguenta, em kg.
@export var carga_maxima: float = 10000.0


## O implemento pronto para o caminhão. Cada tipo devolve o seu.
func criar() -> Implemento:
	return null
