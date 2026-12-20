class_name ModeloCarreta
extends Resource
## Um modelo de carreta (semirreboque): massa, freio, arrasto, rodas, pés de
## apoio, colisão e aparência. O plano está em docs/caminhoes.md.
##
## Coordenadas no corpo da carreta, com a origem no pino-rei (onde ela encaixa
## na quinta roda do cavalo) e a frente em -Z, como nos carros: as rodas e a
## traseira ficam em +Z.
##
## A colisão vem de cena_colisao: uma cena com CollisionShape3D soltos (partes
## fixas) e, opcionalmente, os pivôs "rampa_traseira" e "secao_superior"
## (Node3D com CollisionShape3D dentro), que giram em X entre as posições de
## RAMPAS (recolhidas, andar de cima, andar de baixo). O .glb tem os mesmos
## pivôs, com a origem na dobradiça, e as rodas roda_<eixo><e|d> (roda_1e,
## roda_1d…), na ordem de eixos.
##
## A carga a granel (grãos, líquido, toras…) é um peso só, até carga_maxima,
## que enche de carga_base para cima (Carreta.definir_peso_carga()); os carros
## da cegonha contam à parte. No .glb, "carga" é a superfície dela (sobe até
## carga_altura), "lona" e "lona_enrolada" a cobertura, e boca_1, boca_2… as
## gavetas das bocas. Num baú, a carga são fileiras de paletes: "porta_e" e
## "porta_d" são as portas, com a origem na dobradiça, e paletes_1, paletes_2…
## cada fileira, da frente para trás (ver CargaPaletes). Num tanque, tampa_1,
## tampa_2… são as tampas das bocas de cima, com a origem na dobradiça. Numa
## florestal, feixe_1, feixe_2… são os feixes de toras e cinta_1… as cintas de
## cada baia (ver CargaFeixes). Um porta-contêiner tem trava_1…, que giram 90
## graus em Y para soltar, e leva um ModeloConteiner inteiro, com o centro do
## fundo em carga_base. Um bitrem são duas carretas: a da frente tem uma
## quinta roda atrás (quinta_roda) e a de trás engata nela (serve_de_segunda).

## Posições das rampas. RECOLHIDAS: para andar na estrada. CIMA: rampa
## traseira no chão e a seção de trás do andar de cima abaixada até o de
## baixo, para subir ao andar de cima. BAIXO: rampa traseira no chão e o andar
## de cima no lugar, para entrar no andar de baixo.
enum Rampas { RECOLHIDAS, CIMA, BAIXO }
## Andares da carga.
enum Andar { BAIXO, CIMA }

const NOMES_RAMPAS := {
	Rampas.RECOLHIDAS: "recolhidas",
	Rampas.CIMA: "abertas para o andar de cima",
	Rampas.BAIXO: "abertas para o andar de baixo",
}

@export var nome: String = ""
@export var fabricante: String = ""
@export_multiline var descricao: String = ""
## Massa vazia, em kg.
@export var massa: float = 8000.0
## Força total de freio, em N, carregada. Não cresce com a carga: cheia, a
## carreta freia mais longe. Vazia, a válvula sensível à carga a limita
## (Carreta.LIMITE_FREIO), para as rodas não travarem.
@export var freio: float = 40000.0
## Arrasto do ar: força = arrasto × v², em N (v em m/s).
@export var arrasto: float = 3.0
## Centro de massa no corpo, em metros.
@export var centro_massa: Vector3 = Vector3(0, -0.1, 6.5)
## Inércia (kg·m², nos eixos do corpo), para quando a colisão não representa a
## massa: o esqueleto do porta-contêiner é estreito, mas as rodas pesam longe do
## meio. Zero = calculada da colisão, como também com um contêiner em cima.
@export var inercia: Vector3 = Vector3.ZERO
## Onde a carreta termina atrás (+Z), em metros: afasta a câmera do cavalo.
@export var traseira: float = 13.5

@export_group("Rodas")
## Posição de cada eixo em Z (para trás do pino-rei), em metros.
@export var eixos: PackedFloat32Array = PackedFloat32Array([8.8, 10.1, 11.4])
@export var meia_bitola: float = 0.95
## Altura acima do chão (m) onde a força lateral dos pneus age (ver ModeloCarro).
@export var altura_forca_lateral: float = 0.4
@export var raio_roda: float = 0.45
## Altura do ponto de fixação das rodas, no corpo.
@export var altura_rodas: float = -0.65
@export var curso: float = 0.25
@export var rigidez_mola: float = 200000.0
@export var amortecimento: float = 15000.0

@export_group("Bitrem")
## Centro da quinta roda de trás no corpo, em metros (zero = não tem): é onde
## engata a segunda carreta de um bitrem.
@export var quinta_roda: Vector3 = Vector3.ZERO
## Pode ser a segunda carreta de um bitrem (engata na quinta roda de outra).
@export var serve_de_segunda: bool = false
## Meia largura do prato da quinta roda que segura esta carreta de lado (m): o
## peso apoiado nele, vezes isto, é o quanto quem puxa a ajuda a não tombar.
## 0 = só as rodas dela a seguram.
@export var apoio_lateral: float = 0.0

@export_group("Pés de apoio")
## Distância do pino-rei aos pés (para trás), meia distância entre eles e a
## altura onde ficam presos, em metros. Desengatada, a frente da carreta fica
## sobre eles, na altura da quinta roda.
@export var pes_z: float = 1.6
@export var pes_x: float = 1.0
@export var pes_altura: float = -0.45
@export var pes_curso: float = 0.8

@export_group("Rampas")
## Tem rampas (K) e leva carros. Sem elas, os ângulos e os andares não contam.
@export var tem_rampas: bool = true
## Ângulo em X (graus) de cada pivô em cada posição de Rampas: [recolhidas,
## cima, baixo].
@export var angulos_rampa_traseira: PackedFloat32Array = PackedFloat32Array([-90.0, 20.5, 20.5])
@export var angulos_secao_superior: PackedFloat32Array = PackedFloat32Array([0.0, 18.1, 0.0])

## Quanto aparece no mundo (na parada e no tráfego): Frequencia.Nivel. Num
## bitrem, vale a da carreta da frente.
@export var frequencia: Frequencia.Nivel = Frequencia.Nivel.COMUM
## Na carreta da frente de um bitrem, a que vai atrás dela no mundo.
@export var par: ModeloCarreta

@export_group("Carga a granel")
## Peso máximo, em kg (0 = não leva).
@export var carga_maxima: float = 0.0
## Materiais que ela aceita (ids de MaterialCarga); vazio = qualquer peso, sem
## material (as carretas de teste).
@export var materiais: PackedStringArray = PackedStringArray()
## Bocas de descarga no fundo: o meio de cada uma em Z, a altura da saída e
## quanto a gaveta corre para trás, em metros. Vazio = não tem.
@export var bocas: PackedFloat32Array = PackedFloat32Array()
@export var altura_bocas: float = -0.42
@export var curso_bocas: float = 0.42
## Quilos por segundo com as bocas abertas (ou a mangueira ligada).
@export var vazao: float = 1600.0
## Centro do fundo da carga no corpo, e a altura dela cheia, em metros: pela
## metade, o centro de massa fica mais baixo.
@export var carga_base: Vector3 = Vector3(0, 0.1, 5.5)
@export var carga_altura: float = 1.6
## Onde a caixa aberta em cima começa e acaba por dentro, em Z: só as bicas em
## cima dela despejam (igual = todas).
@export var caixa_carga: Vector2 = Vector2.ZERO

@export_group("Baú")
## Quanto cada porta de trás gira para abrir, em graus (0 = não tem portas).
@export var abertura_portas: float = 0.0
## Fileiras de paletes que cabem, carregadas da frente para trás, e a distância
## entre elas, em metros. Cheias, o meio delas fica em carga_base.
@export var fileiras: int = 0
@export var passo_fileira: float = 1.1
## Num bitrem baú, as duas têm uma porta de enrolar ("porta_enrolar", com a
## origem em cima) de frente uma para a outra, e a da frente uma chapa ("ponte")
## que liga os assoalhos: os paletes dela passam por dentro da de trás, que é a
## que encosta na doca.
@export var tem_passagem: bool = false

@export_group("Tanque")
## O meio de cada boca de cima, por onde enche, e quanto as tampas giram (graus).
@export var tampas: PackedVector3Array = PackedVector3Array()
@export var abertura_tampas: float = 110.0
## Onde a mangueira da descarga engata, do lado direito (zero = não tem).
@export var engate_descarga: Vector3 = Vector3.ZERO

@export_group("Florestal")
## Feixes de toras que cabem: primeiro a camada de baixo, da frente para trás,
## depois a de cima. Quantas baias há, a distância entre elas e a altura de uma
## camada, em metros. O meio do fundo da carga fica em carga_base.
@export var feixes: int = 0
@export var baias: int = 4
@export var passo_baia: float = 3.0
@export var altura_camada: float = 1.0

@export_group("Porta-contêiner")
## Leva um contêiner de 40 pés, que assenta em carga_base e prende nas travas.
@export var leva_conteiner: bool = false
## Arrasto do ar que o contêiner soma ao da carreta vazia.
@export var arrasto_conteiner: float = 0.0

@export_group("Carga")
## Piso de cada andar, no corpo: (altura do piso, onde começa em Z, onde
## termina em Z). Os carros travados ficam um atrás do outro; quantos cabem
## depende do comprimento deles.
@export var andar_baixo: Vector3 = Vector3(-0.25, 1.4, 13.2)
@export var andar_cima: Vector3 = Vector3(1.35, 0.5, 13.2)
## Tem os dois andares da cegonha. Sem o de cima, K só abre e fecha as rampas.
@export var tem_andar_de_cima: bool = true
## Caminhões também sobem, dirigindo, e travam nela.
@export var leva_caminhoes: bool = false
## O piso do andar de baixo quando ele não é plano: pontos (Z, altura), da
## frente para trás. Vazio = plano, na altura de andar_baixo.
@export var perfil_piso: PackedVector2Array = PackedVector2Array()
## Dobradiça da seção basculante do andar de cima, em Z: um carro travado
## depois dela sobe e desce com a seção.
@export var inicio_secao: float = 8.2

@export_group("Aparência")
@export var cena_modelo: PackedScene
@export var cena_colisao: PackedScene
@export var cor := Color(0.85, 0.85, 0.83)


## Identificador estável (o nome do arquivo .tres), usado no save.
func id() -> String:
	return resource_path.get_file().get_basename()


## As carretas que aparecem no mundo, sozinhas ou puxando o par: todas as da
## pasta, menos as que só vão atrás de outra.
static func carregar_todos(pasta := "res://veiculos/dados/carretas") -> Array[ModeloCarreta]:
	var lista: Array[ModeloCarreta] = []
	for arquivo: String in ResourceLoader.list_directory(pasta):
		if not arquivo.ends_with(".tres") and not arquivo.ends_with(".res"):
			continue
		var m := load(pasta.path_join(arquivo)) as ModeloCarreta
		if m != null and not m.serve_de_segunda:
			lista.append(m)
	return lista


## Do pino-rei à traseira, com o par.
func comprimento_com_par() -> float:
	return quinta_roda.z + par.traseira if par != null else traseira


## Posições das rodas no corpo, eixo a eixo, esquerda e direita.
func posicoes_rodas() -> Array[Vector3]:
	var lista: Array[Vector3] = []
	for z in eixos:
		lista.append(Vector3(-meia_bitola, altura_rodas, z))
		lista.append(Vector3(meia_bitola, altura_rodas, z))
	return lista


func tem_quinta_roda() -> bool:
	return quinta_roda != Vector3.ZERO


func tem_bocas() -> bool:
	return not bocas.is_empty()


func tem_portas() -> bool:
	return abertura_portas != 0.0


func tem_mangueira() -> bool:
	return engate_descarga != Vector3.ZERO


## Tem algo que o K mexe: rampas, bocas, portas, a mangueira ou o pórtico.
func tem_comando() -> bool:
	return tem_rampas or tem_bocas() or tem_portas() or tem_mangueira() or leva_conteiner


## Meio da fileira de paletes `i` (a partir de 0), em Z.
func lugar_da_fileira(i: int) -> float:
	return carga_base.z + passo_fileira * (i - (fileiras - 1) * 0.5)


## O fundo do feixe `i` (a partir de 0), no meio dele.
func lugar_do_feixe(i: int) -> Vector3:
	@warning_ignore("integer_division")
	var camada := i / baias
	return carga_base + Vector3(0.0, altura_camada * camada, passo_baia * (i % baias - (baias - 1) * 0.5))


func peso_do_feixe() -> float:
	return carga_maxima / feixes


## Centro de uma carga deste peso (kg), no corpo. A granel ela enche por igual,
## de baixo para cima; os paletes têm sempre a mesma altura e, pela metade,
## ficam na frente.
func centro_da_carga(kg: float) -> Vector3:
	var cheia := clampf(kg / carga_maxima, 0.0, 1.0) if carga_maxima > 0.0 else 0.0
	if fileiras > 0:
		return carga_base + Vector3(0.0, carga_altura * 0.5, -passo_fileira * fileiras * (1.0 - cheia) * 0.5)
	if feixes > 0:
		var postos := clampi(roundi(feixes * cheia), 1, feixes)
		var soma := Vector3.ZERO
		for i in postos:
			soma += lugar_do_feixe(i)
		return soma / postos + Vector3.UP * altura_camada * 0.5
	if leva_conteiner:
		# A caixa é sempre da mesma altura, com a carga mais para baixo.
		return carga_base + Vector3.UP * carga_altura * 0.5
	return carga_base + Vector3.UP * carga_altura * cheia * 0.5


## O meio dos eixos, em Z: onde as rodas seguram o peso.
func apoio_das_rodas() -> float:
	var soma := 0.0
	for z in eixos:
		soma += z
	return soma / eixos.size() if not eixos.is_empty() else 0.0


## A altura do piso do andar em `z`.
func altura_do_piso(andar: Andar, z: float) -> float:
	if andar == Andar.CIMA or perfil_piso.is_empty():
		return piso_do_andar(andar).x
	var antes := perfil_piso[0]
	for p in perfil_piso:
		if z <= p.x:
			return lerpf(antes.y, p.y, inverse_lerp(antes.x, p.x, z)) if p.x > antes.x and z > antes.x else p.y
		antes = p
	return antes.y


func nome_rampas(estado: Rampas) -> String:
	if not tem_andar_de_cima and estado == Rampas.BAIXO:
		return "abertas"
	return NOMES_RAMPAS.get(estado, "")


func piso_do_andar(andar: Andar) -> Vector3:
	return andar_cima if andar == Andar.CIMA else andar_baixo
