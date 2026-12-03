class_name PaletaPintura
extends Resource
## Cores que o jogador pode escolher na garagem. Uma cor por nome, na mesma
## ordem. Novas cores: acrescente ao .tres em veiculos/dados/paletas/.

@export var nomes: PackedStringArray = []
@export var cores: PackedColorArray = []


func tamanho() -> int:
	return mini(nomes.size(), cores.size())


## Diferença máxima por canal para duas cores contarem como a mesma (o save
## guarda a cor em hexadecimal, com 8 bits por canal).
const TOLERANCIA := 0.01


## Índice da cor da paleta igual a esta (para mostrar o nome de uma cor
## salva), ou -1 se não estiver na paleta.
func indice_de(cor: Color) -> int:
	for i in tamanho():
		var c := cores[i]
		if absf(c.r - cor.r) < TOLERANCIA and absf(c.g - cor.g) < TOLERANCIA and absf(c.b - cor.b) < TOLERANCIA:
			return i
	return -1
