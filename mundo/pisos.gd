class_name Pisos
## Tipos de piso. Cada estrada é um StaticBody3D com o metadado "piso"
## igual a uma destas constantes; o carro lê esse metadado em cada roda.
## Um corpo que cobre vários pisos (o terreno da ilha) oferece, em vez do
## metadado, o método piso_em(posicao: Vector3) -> String.

const ASFALTO := "asfalto"
const TERRA := "terra"
const GRAMA := "grama"
const PARALELEPIPEDO := "paralelepipedo"

const NOMES := {
	ASFALTO: "Asfalto",
	TERRA: "Terra",
	GRAMA: "Grama / fora da estrada",
	PARALELEPIPEDO: "Paralelepípedo",
}


static func nome(piso: String) -> String:
	return NOMES.get(piso, piso)
