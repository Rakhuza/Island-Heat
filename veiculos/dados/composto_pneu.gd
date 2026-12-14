class_name CompostoPneu
extends Resource
## Um composto de pneu: quanto agarra, em que piso e quanto a traseira solta no
## freio de mão. O pneu de série de cada carro é um composto (ModeloCarro.pneu);
## na etapa 2 da tunagem (docs/tunagem.md) os pneus de loja serão peças que
## apontam para um composto. Composto novo: salve um .tres em
## veiculos/dados/pneus/.
##
## Contrato: Preparacao.de_fabrica() copia aderencia, aderencia_por_piso e
## aderencia_freio_de_mao para a preparação; a ficha do modelo multiplica
## depois (Preparacao.ajustada_para()).

@export var nome: String = ""
@export_multiline var descricao: String = ""
## Aderência base (coeficiente de atrito).
@export var aderencia: float = 1.45
## Multiplicador de aderência por tipo de piso.
@export var aderencia_por_piso: Dictionary = {
	"asfalto": 1.0,
	"terra": 0.45,
	"paralelepipedo": 0.65,
	"grama": 0.35,
}
## Quanto da aderência traseira sobra com o freio de mão puxado.
@export var aderencia_freio_de_mao: float = 0.3
