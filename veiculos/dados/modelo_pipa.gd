class_name ModeloPipa
extends ModeloImplemento
## Tanque de água de um caminhão-pipa (docs/caminhoes.md, quinta leva): enche
## pela boca de visita, em cima, e esvazia pela barra de aspersão, atrás, que
## molha o chão. A água conta só pelo peso: não balança dentro do tanque.
##
## Coordenadas no corpo do caminhão (frente = -Z). O tanque não tem nós que se
## mexem: quem mostra a água saindo é o CarroVisual, na barra.

## Quanto cabe, em metros cúbicos (com a densidade da água, o peso cheio, até
## carga_maxima).
@export var volume: float = 12.0
## Centro da água com o tanque cheio e a altura do fundo dele: com pouca água,
## o centro desce até perto do fundo.
@export var centro_carga: Vector3 = Vector3(0, 1.15, 2.35)
@export var fundo: float = 0.41
## Segundos para a barra esvaziar o tanque cheio.
@export var segundos_esvaziar: float = 60.0
## Meio da barra de aspersão e a largura da faixa que ela molha (m).
@export var ponto_barra: Vector3 = Vector3(0, -0.37, 4.8)
@export var largura_barra: float = 2.3
## Meio da boca de visita, no topo do tanque (onde a bica da caixa d'água tem
## de estar para encher).
@export var boca: Vector3 = Vector3(0, 2.02, 1.05)
## Caixa de colisão do tanque.
@export var tamanho_caixa: Vector3 = Vector3(2.36, 1.48, 4.24)
@export var posicao_caixa: Vector3 = Vector3(0, 1.15, 2.34)


func criar() -> Implemento:
	return Pipa.new(self)
