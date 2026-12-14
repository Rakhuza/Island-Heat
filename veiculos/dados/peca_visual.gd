class_name PecaVisual
extends Resource
## Peça de estilo que se instala no carro: aerofólio, aros, faróis ou
## lanternas. Só muda a aparência, com uma exceção: a peça da linha Aerofólio
## que se vê é a que funciona, e os aros pesam (peso_roda). Asas e kits dão
## pressão aerodinâmica; bagageiros,
## giroflex, caixas de teto e o que mais fica para fora do carro dão só arrasto;
## faixas e adesivos não mudam nada (ver docs/tunagem.md). Cada peça é um .tres em
## veiculos/dados/pecas_visuais/<categoria>/ apontando para o .glb em
## assets/modelos/personalizacao/<categoria>/.
##
## Como o CarroVisual monta cada categoria (ver docs/personalizacao.md):
##   aerofolio  filho da raiz do modelo, transformação identidade;
##   aros       um em cada roda, em X = ±ModeloCarro.deslocamento_aro, girado
##              180° em Y nas rodas da esquerda;
##   farois     filho da raiz do modelo; se o carro tem faróis escamoteáveis,
##              os nós lente_e e lente_d vão para dentro das tampas;
##   lanternas  substitui o nó "lanternas" do modelo (a luz de freio continua).

const CATEGORIAS := ["aerofolio", "aros", "farois", "lanternas"]
const NOMES_CATEGORIAS := {
	"aerofolio": "Aerofólio",
	"aros": "Aros",
	"farois": "Faróis",
	"lanternas": "Lanternas",
}
const PASTA := "res://veiculos/dados/pecas_visuais"

static var _todas: Dictionary = {}

@export var nome: String = ""
## Uma de CATEGORIAS.
@export var categoria: String = ""
@export var cena: PackedScene
## Carros em que a peça serve (ids de ModeloCarro). Vazio = todos.
@export var carros: PackedStringArray = []

@export_group("Rodas")
## Só aros: peso da roda em relação à de fábrica (1,0 = igual; 0,95 = 5% mais
## leve). Conta na massa girante.
@export var peso_roda: float = 1.0

@export_group("Aerodinâmica")
## Pressão em cada eixo a 150 km/h, em kg (só a linha Aerofólio).
@export var pressao_dianteira_kg: float = 0.0
@export var pressao_traseira_kg: float = 0.0
## Arrasto a mais, em fração do arrasto do carro (0,03 = 3%). Negativo tira
## arrasto (o defletor de teto e a lona do caminhão).
@export var arrasto: float = 0.0


## Soma a pressão e o arrasto da peça ao acerto.
func aplicar_aero(p: Preparacao) -> void:
	p.pressao_dianteira += Preparacao.pressao_de_kg(pressao_dianteira_kg)
	p.pressao_traseira += Preparacao.pressao_de_kg(pressao_traseira_kg)
	p.arrasto_extra += arrasto


func tem_aero() -> bool:
	return pressao_dianteira_kg > 0.0 or pressao_traseira_kg > 0.0 or not is_zero_approx(arrasto)


## Identificador estável (o nome do arquivo .tres), usado no save.
func id() -> String:
	return resource_path.get_file().get_basename()


func serve_em(modelo: ModeloCarro) -> bool:
	return carros.is_empty() or (modelo != null and carros.has(modelo.id()))


## Todas as peças, por categoria: {"aros": [PecaVisual, ...], ...}, em ordem de arquivo.
static func carregar_todas(pasta := PASTA) -> Dictionary:
	var todas := {}
	for cat: String in CATEGORIAS:
		var lista: Array[PecaVisual] = []
		var dir := pasta.path_join(cat)
		for arquivo: String in ResourceLoader.list_directory(dir):
			if arquivo.ends_with(".tres") or arquivo.ends_with(".res"):
				var p := load(dir.path_join(arquivo)) as PecaVisual
				if p != null:
					lista.append(p)
		lista.sort_custom(func(a: PecaVisual, b: PecaVisual) -> bool: return a.id() < b.id())
		todas[cat] = lista
	return todas


## Catálogo carregado uma vez e guardado (para o CarroVisual de cada carro).
static func todas() -> Dictionary:
	if _todas.is_empty():
		_todas = carregar_todas()
	return _todas


## A peça com esse id, ou null.
static func buscar(todas: Dictionary, categoria_peca: String, id_peca: String) -> PecaVisual:
	for p: PecaVisual in todas.get(categoria_peca, []):
		if p.id() == id_peca:
			return p
	return null
