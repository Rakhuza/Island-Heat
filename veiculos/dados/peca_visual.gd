class_name PecaVisual
extends Resource
## Peça de estilo que se instala no carro: aerofólio, aros, faróis ou
## lanternas. Só muda a aparência; a física não muda. Cada peça é um .tres em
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
