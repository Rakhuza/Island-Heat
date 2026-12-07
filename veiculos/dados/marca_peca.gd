class_name MarcaPeca
extends Resource
## Uma marca (fictícia) de peças de desempenho. O nível da peça diz quanto ela
## rende; a marca diz por quanto e com que qualidade. Cada marca fica numa
## faixa de preço e entrega uma fração do ganho da peça (rendimento). Marca
## nova: salve um .tres em veiculos/dados/pecas/marcas/. A lista completa e as
## regras estão em docs/tunagem.md.
##
## Contrato: a Montagem multiplica o ganho de cada peça pelo rendimento da
## marca (PecaDesempenho.aplicar()); o preço da peça é preco_base × preco
## (PecaDesempenho.preco_com()). A durabilidade só vale quando o dano entrar.

enum Faixa { PARALELA, ECONOMICA, INTERMEDIARIA, PREMIUM }

const NOMES_FAIXA := {
	Faixa.PARALELA: "Paralela",
	Faixa.ECONOMICA: "Econômica",
	Faixa.INTERMEDIARIA: "Intermediária",
	Faixa.PREMIUM: "Premium",
}
const PASTA := "res://veiculos/dados/pecas/marcas"

static var _todas: Dictionary = {}

@export var nome: String = ""
## País de origem ("" = sem marca).
@export var origem: String = ""
@export_multiline var perfil: String = ""
@export var faixa: Faixa = Faixa.INTERMEDIARIA
## Fração do ganho da peça que a marca entrega (1,0 = todo; 0,75 = três quartos).
@export_range(0.5, 1.2, 0.01) var rendimento: float = 1.0
## Multiplicador do preço base da peça.
@export_range(0.3, 2.0, 0.05) var preco: float = 1.0
## Quanto a peça aguenta antes de gastar (1,0 = normal; mais = dura mais).
## Vale quando o dano entrar.
@export_range(0.5, 2.0, 0.05) var durabilidade: float = 1.0
## Categorias de PecaDesempenho que a marca fabrica. Vazio = todas.
@export var categorias: PackedStringArray = []


## Identificador estável (o nome do arquivo .tres), usado no save.
func id() -> String:
	return resource_path.get_file().get_basename()


func fabrica(categoria: String) -> bool:
	return categorias.is_empty() or categorias.has(categoria)


func nome_faixa() -> String:
	return NOMES_FAIXA.get(faixa, "")


## Todas as marcas da pasta: {id: MarcaPeca}.
static func carregar_todas(pasta := PASTA) -> Dictionary:
	var todas := {}
	for arquivo: String in ResourceLoader.list_directory(pasta):
		if arquivo.ends_with(".tres") or arquivo.ends_with(".res"):
			var m := load(pasta.path_join(arquivo)) as MarcaPeca
			if m != null:
				todas[m.id()] = m
	return todas


## Catálogo carregado uma vez e guardado.
static func todas() -> Dictionary:
	if _todas.is_empty():
		_todas = carregar_todas()
	return _todas
