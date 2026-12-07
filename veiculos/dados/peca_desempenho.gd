class_name PecaDesempenho
extends Resource
## Peça de desempenho: o que muda no acerto do carro, em que nível, quanto
## custa e quanto do potencial do carro consome. A peça não tem marca: no jogo,
## o jogador compra a peça de uma marca (MarcaPeca), que decide o preço e
## quanto do ganho ela entrega. Cada peça é um .tres em
## veiculos/dados/pecas/<categoria>/; o plano completo está em docs/tunagem.md.
##
## Contrato: a Montagem chama aplicar(preparacao, fator) com fator =
## rendimento da marca (× FRACAO_SEM_ELETRONICA quando a eletrônica não
## acompanha o motor). efeitos é {campo: multiplicador} sobre a Preparacao;
## o ganho de cada multiplicador é escalado pelo fator (1,04 com fator 0,75 →
## 1,03). Os pneus trocam o composto inteiro e a marca mexe pouco na aderência.
## As peças de aerodinâmica somam pressão (kg a 150 km/h), escalada pelo fator,
## e arrasto, que não muda com a marca (a peça barata tem o mesmo arrasto e
## menos pressão).

## Categorias de peça, na ordem do menu. A segunda leva da tunagem trouxe
## controle de largada, embreagem, autoblocante, barras, rodas leves,
## aerodinâmica e nitro; depois vieram turbo ou compressor e redução de peso.
const CATEGORIAS := [
	"admissao", "escape", "cabecote", "forjado", "sobrealimentacao", "arrefecimento",
	"ignicao", "modulo", "bomba_injetora", "limitador", "controle_largada", "instrumentos",
	"cambio", "embreagem", "autoblocante", "suspensao", "barras", "direcao", "rodas", "pneus", "freios", "freio_de_mao",
	"aerodinamica", "alivio", "nitro",
]
const NOMES_CATEGORIAS := {
	"admissao": "Admissão",
	"escape": "Escape",
	"cabecote": "Cabeçote e comando",
	"forjado": "Forjados",
	"sobrealimentacao": "Turbo ou compressor",
	"arrefecimento": "Arrefecimento",
	"ignicao": "Ignição",
	"modulo": "Módulo de injeção",
	"bomba_injetora": "Bomba injetora",
	"limitador": "Limitador de giro",
	"controle_largada": "Controle de largada",
	"instrumentos": "Instrumentos",
	"cambio": "Câmbio",
	"embreagem": "Embreagem e volante",
	"autoblocante": "Autoblocante",
	"barras": "Barras estabilizadoras",
	"rodas": "Rodas leves",
	"suspensao": "Suspensão",
	"direcao": "Caixa de direção",
	"pneus": "Pneus",
	"freios": "Freios",
	"freio_de_mao": "Freio de mão",
	"aerodinamica": "Aerodinâmica",
	"alivio": "Redução de peso",
	"nitro": "Nitro",
}
const NOMES_NIVEL := {1: "Rua", 2: "Esportiva", 3: "Competição", 4: "Exclusiva"}
## Peças de motor que a eletrônica destrava: de nível Esportiva para cima,
## acima do nível da ignição, do módulo ou da bomba injetora (no diesel)
## instalada, rendem só FRACAO_SEM_ELETRONICA do ganho.
const CATEGORIAS_DESTRAVADAS := ["admissao", "escape", "cabecote", "sobrealimentacao"]
const CATEGORIAS_ELETRONICA := ["ignicao", "modulo", "bomba_injetora"]
const FRACAO_SEM_ELETRONICA := 0.6
## Nos pneus, a marca muda só esta fração da aderência que mudaria nas outras
## peças: o composto manda (um pneu de rua paralelo não vira pneu careca).
const EFEITO_MARCA_NO_PNEU := 0.25
## Campos da Preparacao que uma peça pode multiplicar. Os especiais:
## velocidade_maxima também encurta ou alonga as marchas; aderencia_fora_de_estrada
## multiplica a aderência na terra e na grama.
const EFEITOS := [
	"forca_motor", "velocidade_maxima", "corte_giro",
	"massa_rotativa_rodas", "massa_rotativa_motor",
	"curso_suspensao", "rigidez_mola", "amortecimento",
	"aderencia", "aderencia_fora_de_estrada", "aderencia_freio_de_mao",
	"direcao_maxima", "direcao_em_alta", "freio", "fator_massa",
]
## Campos da Preparacao que uma peça pode somar (somas).
const SOMAS := ["travamento", "nitro_duracao", "nitro_potencia", "controle_largada", "ganho_turbo"]
const PASTA := "res://veiculos/dados/pecas"
## Valores de veiculo.
const VEICULO_SO_CARROS := 1
const VEICULO_SO_CAMINHOES := 2

static var _todas: Dictionary = {}

@export var nome: String = ""
@export_multiline var descricao: String = ""
## Uma de CATEGORIAS.
@export var categoria: String = ""
## 1 = Rua, 2 = Esportiva, 3 = Competição, 4 = Exclusiva.
@export_range(1, 4) var nivel: int = 1
## Preço antes da marca, em R$.
@export var preco_base: int = 0
## Pontos do potencial do carro que a peça consome.
@export var potencial: int = 0
## Alimentação do motor em que a peça serve: 0 = qualquer, 1 = só carburador,
## 2 = só injeção, 3 = só diesel.
@export_enum("Qualquer", "Carburador", "Injeção", "Diesel") var alimentacao: int = 0
## Veículo em que a peça serve: 0 = carros e caminhões, 1 = só carros, 2 = só
## caminhões (docs/caminhoes.md: o nitro, por exemplo, não serve em caminhão).
@export_enum("Carros e caminhões", "Só carros", "Só caminhões") var veiculo: int = 0
## {campo da Preparacao (um de EFEITOS): multiplicador}.
@export var efeitos: Dictionary = {}
## {campo da Preparacao (um de SOMAS): valor somado}, escalado pelo fator. Para
## o que de fábrica é zero (o travamento do autoblocante, o nitro, o controle
## de largada).
@export var somas: Dictionary = {}
## Só pneus: o composto que a peça monta no carro.
@export var composto: CompostoPneu

@export_group("Aerodinâmica")
## Pressão que a peça soma em cada eixo a 150 km/h, em kg.
@export var pressao_dianteira_kg: float = 0.0
@export var pressao_traseira_kg: float = 0.0
## Arrasto que a peça soma, em fração do arrasto do carro. Negativo tira
## arrasto (o defletor de teto do caminhão).
@export var arrasto: float = 0.0

@export_group("Turbo")
## Só turbo: segundos para a pressão encher acelerando (0 = compressor, que
## entrega na hora). A marca melhor enche mais rápido (atraso ÷ fator).
@export var atraso_turbo: float = 0.0


## Identificador estável (o nome do arquivo .tres), usado no save.
func id() -> String:
	return resource_path.get_file().get_basename()


func nome_nivel() -> String:
	return NOMES_NIVEL.get(nivel, "")


func serve_em(modelo: ModeloCarro) -> bool:
	if modelo == null:
		return true
	if veiculo == VEICULO_SO_CARROS and modelo.eh_caminhao():
		return false
	if veiculo == VEICULO_SO_CAMINHOES and not modelo.eh_caminhao():
		return false
	match alimentacao:
		1:
			return modelo.alimentacao == ModeloCarro.Alimentacao.CARBURADOR
		2:
			return modelo.alimentacao == ModeloCarro.Alimentacao.INJECAO
		3:
			return modelo.alimentacao == ModeloCarro.Alimentacao.DIESEL
	return true


func preco_com(marca: MarcaPeca) -> int:
	return roundi(preco_base * (marca.preco if marca != null else 1.0))


## Aplica a peça ao acerto. fator = quanto do ganho entra (rendimento da marca,
## já reduzido se a eletrônica não acompanha).
func aplicar(p: Preparacao, fator: float) -> void:
	if composto != null:
		p.aderencia = composto.aderencia * (1.0 + (fator - 1.0) * EFEITO_MARCA_NO_PNEU)
		p.aderencia_por_piso = composto.aderencia_por_piso.duplicate()
		p.aderencia_freio_de_mao = composto.aderencia_freio_de_mao
	p.pressao_dianteira += Preparacao.pressao_de_kg(pressao_dianteira_kg) * fator
	p.pressao_traseira += Preparacao.pressao_de_kg(pressao_traseira_kg) * fator
	p.arrasto_extra += arrasto
	for campo: String in somas:
		if campo == "ganho_turbo":
			_aplicar_turbo(p, float(somas[campo]) * fator, fator)
		elif campo in SOMAS:
			p.set(campo, float(p.get(campo)) + float(somas[campo]) * fator)
		else:
			push_warning("PecaDesempenho %s: soma desconhecida '%s'." % [id(), campo])
	p.travamento = minf(p.travamento, 1.0)
	for campo: String in efeitos:
		var m := 1.0 + (float(efeitos[campo]) - 1.0) * fator
		match campo:
			"velocidade_maxima":
				p.velocidade_maxima *= m
				var novas := PackedFloat32Array()
				for v in p.marchas:
					novas.append(v * m)
				p.marchas = novas
			"aderencia_fora_de_estrada":
				var por_piso := p.aderencia_por_piso.duplicate()
				for piso: String in Preparacao.PISOS_FORA_DE_ESTRADA:
					if por_piso.has(piso):
						por_piso[piso] = float(por_piso[piso]) * m
				p.aderencia_por_piso = por_piso
			_:
				if campo in EFEITOS:
					p.set(campo, float(p.get(campo)) * m)
				else:
					push_warning("PecaDesempenho %s: efeito desconhecido '%s'." % [id(), campo])


## Turbo ou compressor: um motor tem uma sobrealimentação só. A peça substitui
## a de série (ModeloCarro.turbo) quando rende mais, com o atraso dela (que a
## marca encurta); senão, fica o turbo de série. Sem turbo de série, é só somar.
func _aplicar_turbo(p: Preparacao, ganho: float, fator: float) -> void:
	if ganho <= p.ganho_turbo:
		return
	p.ganho_turbo = ganho
	p.atraso_turbo = atraso_turbo / maxf(fator, 0.1)


## Todas as peças: {id: PecaDesempenho}, de todas as pastas de categoria.
static func carregar_todas(pasta := PASTA) -> Dictionary:
	var todas := {}
	for cat: String in CATEGORIAS:
		var dir := pasta.path_join(cat)
		for arquivo: String in ResourceLoader.list_directory(dir):
			if arquivo.ends_with(".tres") or arquivo.ends_with(".res"):
				var p := load(dir.path_join(arquivo)) as PecaDesempenho
				if p != null:
					todas[p.id()] = p
	return todas


## Catálogo carregado uma vez e guardado.
static func todas() -> Dictionary:
	if _todas.is_empty():
		_todas = carregar_todas()
	return _todas


## Peças de uma categoria, por nível e nome.
static func da_categoria(categoria_peca: String) -> Array[PecaDesempenho]:
	var lista: Array[PecaDesempenho] = []
	for p: PecaDesempenho in todas().values():
		if p.categoria == categoria_peca:
			lista.append(p)
	lista.sort_custom(func(a: PecaDesempenho, b: PecaDesempenho) -> bool:
		return a.nivel < b.nivel if a.nivel != b.nivel else a.nome < b.nome)
	return lista
