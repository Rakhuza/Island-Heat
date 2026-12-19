class_name ModeloCarro
extends Resource
## Um modelo de carro: identidade (nome, marca, ano), massa, ficha de
## desempenho, acerto de fábrica, colisão e aparência. A ficha (potência,
## velocidade máxima, tração, aderência, agilidade, freios) é o que diferencia
## os carros na pilotagem. O grupo "De fábrica" é o acerto de série (pneu,
## suspensão, câmbio) e a alimentação do motor: Preparacao.de_fabrica() parte
## dele, a Montagem do dono aplica peças e ajustes (docs/tunagem.md) e
## Preparacao.ajustada_para() aplica a ficha.
## Cada modelo tem a sua geometria de rodas (grupo Rodas: eixos, bitola e raio);
## os valores padrão são os de Carro.POSICOES e Carro.RAIO_RODA.
## O tipo (carro ou caminhão) e o grupo Física (centro de massa, freio motor)
## separam os caminhões dos carros (docs/caminhoes.md); os valores padrão são os
## de sempre dos carros.

enum Tracao { TRASEIRA, DIANTEIRA, INTEGRAL }

## Carro ou caminhão. Decide que peças servem, a câmera e o lugar na garagem.
enum Tipo { CARRO, CAMINHAO }

const NOMES_TIPO := {
	Tipo.CARRO: "carro",
	Tipo.CAMINHAO: "caminhão",
}

## Centro de massa dos carros, no corpo (frente = -Z): baixo e um pouco atrás.
const CENTRO_MASSA_PADRAO := Vector3(0, -0.4, 0.05)
## Freio motor dos carros: fração do peso que o motor segura sem acelerar.
const FREIO_MOTOR_PADRAO := 0.08
## Número de marchas de referência (as de Preparacao.MARCHAS_REFERENCIA).
const MARCHAS_PADRAO := 5

const NOMES_TRACAO := {
	Tracao.TRASEIRA: "traseira",
	Tracao.DIANTEIRA: "dianteira",
	Tracao.INTEGRAL: "integral",
}

## Como o motor é alimentado. Decide que peças de eletrônica servem no carro
## (ignição nos carburados, módulo de injeção nos injetados, bomba injetora
## nos diesel).
enum Alimentacao { CARBURADOR, INJECAO, DIESEL }

const NOMES_ALIMENTACAO := {
	Alimentacao.CARBURADOR: "carburador",
	Alimentacao.INJECAO: "injeção",
	Alimentacao.DIESEL: "diesel",
}

@export var nome: String = ""
@export var marca: String = ""
@export var tipo: Tipo = Tipo.CARRO
## Quanto aparece no mundo (tráfego, estacionado): Frequencia.Nivel.
@export var frequencia: Frequencia.Nivel = Frequencia.Nivel.COMUM
## Ano do modelo (0 = sem ano).
@export var ano: int = 0
## Posição na lista de carros da garagem (menor primeiro).
@export var ordem: int = 0
## Onde fica o aro personalizado em cada roda (X local, para fora), em metros.
## Ver docs/personalizacao.md.
@export var deslocamento_aro: float = 0.08
@export_multiline var descricao: String = ""
## Massa em kg.
@export var massa: float = 1150.0

@export_group("Desempenho")
## Potência do motor, em cv. A força nas rodas é potência ÷ velocidade, até o
## limite dos pneus: a aceleração depende dela, da massa e da aderência.
@export var potencia: float = 80.0
## Velocidade máxima de fábrica, em km/h, com o câmbio de referência
## (relacao_cambio 1,0): é a que o carro alcança numa reta longa (o arrasto do
## ar é calibrado para isso). As marchas crescem na mesma proporção.
@export var velocidade_maxima: float = 195.0
## Eixo que recebe a força do motor.
@export var tracao: Tracao = Tracao.TRASEIRA
## Multiplicador da aderência dos pneus em qualquer piso (chassi, bitola, pneus).
@export_range(0.5, 1.5, 0.01) var aderencia: float = 1.0
## Multiplicador extra da aderência na terra e na grama (vão livre, pneu, curso).
@export_range(0.5, 1.5, 0.01) var aderencia_terra: float = 1.0
## Multiplicador do ângulo de esterço: mais = vira mais fechado.
@export_range(0.3, 1.5, 0.01) var agilidade: float = 1.0
## Multiplicador da força de freio.
@export_range(0.3, 1.5, 0.01) var freios: float = 1.0
## Potencial de preparação: quantos pontos de peças de desempenho o carro
## aguenta (PecaDesempenho.potencial). Acima disso ele fica instável: perde
## aderência (Montagem.PERDA_POR_PONTO por ponto a mais).
@export_range(0, 60) var potencial: int = 20

@export_group("De fábrica")
## Alimentação do motor (carburador ou injeção).
@export var alimentacao: Alimentacao = Alimentacao.CARBURADOR
## Pneu de série (veiculos/dados/pneus/). Vazio = o de rua (os valores padrão
## da Preparacao).
@export var pneu: CompostoPneu
## Altura: distância de repouso da suspensão, em metros.
@export var altura_suspensao: float = 0.28
## Rigidez da mola (N/m por roda).
@export var rigidez_mola: float = 46000.0
## Amortecimento (N·s/m por roda).
@export var amortecimento: float = 3800.0
## Relação do câmbio de série: 1,0 = a de referência, em que vale a
## velocidade_maxima da ficha; menor = marchas mais curtas.
@export_range(0.7, 1.2, 0.01) var relacao_cambio: float = 1.0
## Número de marchas do câmbio de série (o caminhão tem muitas). Só muda o
## número da marcha no HUD: a física não troca de marcha.
@export_range(3, 16) var marchas: int = MARCHAS_PADRAO
## Turbo de série: potência a mais com a pressão cheia (0 = aspirado). A
## potência da ficha é a com o turbo cheio; sem pressão, o motor rende
## potencia ÷ (1 + turbo). Uma peça de sobrealimentação substitui o de série
## quando rende mais (PecaDesempenho.aplicar()).
@export_range(0.0, 1.0, 0.01) var turbo: float = 0.0
## Segundos para o turbo de série encher acelerando.
@export_range(0.0, 5.0, 0.05) var atraso_turbo: float = 0.0

@export_group("Física")
## Centro de massa no corpo, em metros (frente = -Z). O caminhão tem o dele
## mais alto: inclina mais nas curvas e pode tombar.
@export var centro_massa: Vector3 = CENTRO_MASSA_PADRAO
## Freio motor: fração do peso que o motor segura sem acelerar (o caminhão
## segura bem mais, para descer a serra).
@export_range(0.0, 0.5, 0.01) var freio_motor: float = FREIO_MOTOR_PADRAO
## Comprimento que conta na inércia, em metros (0 = a inércia sai das caixas de
## colisão, como em todos os carros). Num cavalo mecânico a colisão deixa a
## traseira livre para a carreta, e a inércia sai menor que a real: com o eixo
## de trás longe, a força lateral dos pneus faz o corpo tremer a cada quadro e
## come a força do motor. Aqui vai o comprimento de ponta a ponta.
@export var comprimento_inercia: float = 0.0
## Centro da quinta roda no corpo, em metros (só cavalos mecânicos; zero = não
## puxa carreta). É onde o pino-rei da carreta encaixa (Carreta.engatar()).
@export var quinta_roda: Vector3 = Vector3.ZERO
## Eixos de trás que tracionam: 2 = 6x4. A física usa um eixo só, no meio dos
## dois (o outro é visual); só um cavalo 6x4 puxa um bitrem.
@export_range(1, 2) var eixos_motrizes: int = 1
## O que o caminhão traz atrás e se mexe (caçamba basculante…); vazio = nada.
@export var implemento: ModeloImplemento

@export_group("Aparência")
## Cena do modelo 3D (.glb). Vazio = carro desenhado com caixas.
## O modelo deve ter os nós roda_de, roda_dd, roda_te e roda_td e, se quiser
## luz de freio, um nó "lanternas". A cor é aplicada ao material "pintura".
@export var cena_modelo: PackedScene
## Altura do chão do modelo em relação ao corpo, com a suspensão em repouso.
@export var altura_modelo: float = -0.60
@export var cor := Color(0.85, 0.32, 0.1)

@export_group("Rodas")
## Distância do eixo dianteiro ao centro do carro, em metros (para a frente).
@export var eixo_dianteiro: float = 1.30
## Distância do eixo traseiro ao centro do carro, em metros (para trás).
@export var eixo_traseiro: float = 1.25
## Meia bitola: distância do centro da roda ao meio do carro, em metros.
@export var meia_bitola: float = 0.82
## Altura acima do chão (m) onde a força lateral dos pneus age. Quanto mais
## baixa, mais o veículo inclina e mais cedo tomba numa curva: os carros usam
## 0,4 (não capotam à toa); os caminhões, menos.
@export var altura_forca_lateral: float = 0.4
## Raio da roda com o pneu, em metros.
@export var raio_roda: float = 0.33

@export_group("Colisão")
@export var tamanho_carroceria := Vector3(1.7, 0.55, 4.0)
@export var posicao_carroceria := Vector3(0, 0.05, 0)
@export var tamanho_cabine := Vector3(1.4, 0.45, 1.9)
@export var posicao_cabine := Vector3(0, 0.5, 0.25)


## Identificador estável do modelo (o nome do arquivo .tres), usado no save.
func id() -> String:
	return resource_path.get_file().get_basename()


## "Montana Tropeiro" (só a primeira palavra da marca).
func nome_completo() -> String:
	return ("%s %s" % [marca.get_slice(" ", 0), nome]).strip_edges()


## Marca, modelo e ano: "Vetra Sabiá 1986".
func nome_com_ano() -> String:
	return nome_completo() if ano <= 0 else "%s %d" % [nome_completo(), ano]


## Posições das rodas no corpo do carro (frente = -Z), na ordem de Carro.POSICOES:
## dianteira esquerda, dianteira direita, traseira esquerda, traseira direita.
func posicoes_rodas() -> Array[Vector3]:
	var y := -0.05
	return [
		Vector3(-meia_bitola, y, -eixo_dianteiro),
		Vector3(meia_bitola, y, -eixo_dianteiro),
		Vector3(-meia_bitola, y, eixo_traseiro),
		Vector3(meia_bitola, y, eixo_traseiro),
	]


## Entre-eixos, em metros.
func entre_eixos() -> float:
	return eixo_dianteiro + eixo_traseiro


func tem_quinta_roda() -> bool:
	return quinta_roda != Vector3.ZERO


func eh_6x4() -> bool:
	return eixos_motrizes >= 2


## Inércia do corpo com a massa dada, em kg·m² (a de uma caixa do comprimento
## comprimento_inercia e da largura e altura da colisão); zero = a física a
## calcula pelas caixas de colisão.
func inercia(massa_atual: float) -> Vector3:
	if comprimento_inercia <= 0.0:
		return Vector3.ZERO
	var largura := tamanho_carroceria.x
	var altura := (posicao_cabine.y + tamanho_cabine.y * 0.5) - (posicao_carroceria.y - tamanho_carroceria.y * 0.5)
	var q := Vector3(largura * largura, altura * altura, comprimento_inercia * comprimento_inercia)
	return Vector3(q.y + q.z, q.x + q.z, q.x + q.y) * massa_atual / 12.0


func eh_caminhao() -> bool:
	return tipo == Tipo.CAMINHAO


func nome_tipo() -> String:
	return NOMES_TIPO.get(tipo, "")


func nome_tracao() -> String:
	return NOMES_TRACAO.get(tracao, "")


func nome_alimentacao() -> String:
	return NOMES_ALIMENTACAO.get(alimentacao, "")


## Nome do pneu de série ("Rua" quando o modelo não define um).
func nome_pneu() -> String:
	return pneu.nome if pneu != null else "Rua"


## Notas brutas da ficha, para comparar carros (o showroom normaliza entre
## todos os modelos). Maior é melhor em todas.
func notas() -> Dictionary:
	return {
		"aceleracao": potencia / massa,
		"velocidade": velocidade_maxima,
		"curvas": aderencia * agilidade,
		"freios": freios * aderencia,
		"terra": aderencia * aderencia_terra * (1.3 if tracao == Tracao.INTEGRAL else 1.0),
	}


## Todos os modelos da pasta, na ordem da garagem.
static func carregar_todos(pasta := "res://veiculos/dados/modelos") -> Array[ModeloCarro]:
	var lista: Array[ModeloCarro] = []
	for arquivo: String in ResourceLoader.list_directory(pasta):
		if not arquivo.ends_with(".tres") and not arquivo.ends_with(".res"):
			continue
		var m := load(pasta.path_join(arquivo)) as ModeloCarro
		if m != null:
			lista.append(m)
	lista.sort_custom(func(a: ModeloCarro, b: ModeloCarro) -> bool:
		return a.ordem < b.ordem if a.ordem != b.ordem else a.id() < b.id())
	return lista
