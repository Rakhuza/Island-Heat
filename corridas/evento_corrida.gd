class_name EventoCorrida
extends Resource
## Descrição de uma prova, em dados. O GerenciadorCorrida monta largada,
## chegada e checkpoints a partir dos marcadores do trecho.

enum Tipo { SPRINT, CIRCUITO }

## Identificador único, usado nos recordes e no salvamento.
@export var id: String = ""
@export var nome: String = ""
@export var tipo := Tipo.SPRINT
## Prova legal: o nitro não passa na vistoria e fica desligado durante a prova.
@export var proibe_nitro := false

@export_group("Largada")
## Marcador do trecho onde fica a área de largada.
@export var marcador_largada: String = ""
@export var tamanho_largada := Vector3(20, 6, 14)
## true: o cronômetro começa ao SAIR da área de largada (sprint da garagem).
@export var larga_ao_sair := true
@export_multiline var mensagem_largada: String = ""

@export_group("Chegada")
@export var marcador_chegada: String = ""
@export var tamanho_chegada := Vector3(40, 8, 40)
@export var titulo_chegada: String = "CHEGADA"

@export_group("Rotas")
## Rotas alternativas. Vazio = prova de rota única.
@export var rotas: Array[RotaCorrida] = []


func nome_da_rota(id_rota: String) -> String:
	for r in rotas:
		if r.id == id_rota:
			return r.nome
	return "—" if id_rota == "" else id_rota
