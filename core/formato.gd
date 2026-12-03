class_name Formato
## Formatação de valores para exibição.


## 83.456 -> "1:23.46"
static func tempo(segundos: float) -> String:
	var m := int(segundos) / 60
	var r := fmod(segundos, 60.0)
	return "%d:%05.2f" % [m, r]
