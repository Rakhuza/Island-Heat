class_name Formato
## Formatação de valores para exibição.


## 83.456 -> "1:23.46"
static func tempo(segundos: float) -> String:
	var m := int(segundos) / 60
	var r := fmod(segundos, 60.0)
	return "%d:%05.2f" % [m, r]


## 12500 -> "R$ 12.500"
static func dinheiro(reais: int) -> String:
	var digitos := str(absi(reais))
	var partes: Array[String] = []
	while digitos.length() > 3:
		partes.push_front(digitos.substr(digitos.length() - 3))
		digitos = digitos.substr(0, digitos.length() - 3)
	partes.push_front(digitos)
	return ("-R$ %s" if reais < 0 else "R$ %s") % ".".join(partes)


## 1.456 -> "1,46" (vírgula decimal).
static func decimal(valor: float, casas := 2) -> String:
	return (("%." + str(casas) + "f") % valor).replace(".", ",")
