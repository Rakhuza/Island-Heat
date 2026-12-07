#!/usr/bin/env bash
# Roda todos os testes automáticos sem abrir janela.
# A ilha usa o Terrain3D (addons/terrain_3d), que precisa das bibliotecas do
# seu sistema em addons/terrain_3d/bin (o repositório traz Windows e Linux).
# Uso: GODOT=/caminho/para/godot testes/rodar_todos.sh
# (no Windows, rode pelo Git Bash: GODOT="/c/Godot/Godot_v4.7.1-stable_win64_console.exe" testes/rodar_todos.sh)
#
# Tempos de referência do piloto automático (Jolt, Godot 4.7.1, 120 fps fixos).
# Se uma mudança que não era de física alterar um tempo além da tolerância,
# alguma coisa quebrou. Se a mudança ERA de física, meça e atualize a tabela.
set -u
cd "$(dirname "$0")/.."
GODOT="${GODOT:-godot}"
TOLERANCIA=1.0
# Cada teste tem um limite de tempo, para um erro de script não travar tudo.
LIMITE=240
REFERENCIAS=(
	"asfalto 0 51.79"
	"asfalto 1 56.67"
	"terra 0 58.67"
	"terra 1 47.44"
)
# Tempo do rival (Dimas) com o jogador indo pela terra, sem cruzar com ele.
REFERENCIA_RIVAL=61.14
falhas=0

timeout "$LIMITE" "$GODOT" --headless --path . --import >/dev/null 2>&1

for linha in "${REFERENCIAS[@]}"; do
	read -r rota prep ref <<<"$linha"
	saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/autopiloto.tscn -- rota="$rota" prep="$prep" 2>&1)
	tempo=$(grep -o "tempo=[0-9.]*" <<<"$saida" | cut -d= -f2)
	if [[ -z "$tempo" ]]; then
		echo "FALHA  autopiloto $rota/prep $prep: não terminou"
		grep -E "TIMEOUT|ERROR" <<<"$saida" | head -5
		falhas=$((falhas + 1))
		continue
	fi
	if awk -v t="$tempo" -v r="$ref" -v tol="$TOLERANCIA" 'BEGIN { d = t - r; if (d < 0) d = -d; exit !(d <= tol) }'; then
		echo "ok     autopiloto $rota/prep $prep: $tempo s (referência $ref s)"
	else
		echo "FALHA  autopiloto $rota/prep $prep: $tempo s (referência $ref s, tolerância $TOLERANCIA s)"
		falhas=$((falhas + 1))
	fi
done

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/corrida_rival.tscn -- rota=terra prep=1 2>&1)
tempo_rival=$(grep -o "PLACAR [0-9]º Dimas [0-9.]*" <<<"$saida" | awk '{print $4}')
if grep -q "RIVAL OK" <<<"$saida" && awk -v t="$tempo_rival" -v r="$REFERENCIA_RIVAL" -v tol="$TOLERANCIA" 'BEGIN { d = t - r; if (d < 0) d = -d; exit !(d <= tol) }'; then
	echo "ok     corrida com rival: Dimas em $tempo_rival s (referência $REFERENCIA_RIVAL s)"
else
	echo "FALHA  corrida com rival"
	grep -E "PLACAR|RIVAL|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

if timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/garagem.tscn 2>&1 | grep -q "GARAGEM OK"; then
	echo "ok     garagem: trocar de carro e pintura"
else
	echo "FALHA  garagem: trocar de carro e pintura"
	falhas=$((falhas + 1))
fi

if timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/menu.tscn 2>&1 | grep -q "MENU OK"; then
	echo "ok     menu inicial e showroom"
else
	echo "FALHA  menu inicial e showroom"
	falhas=$((falhas + 1))
fi

if timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/trevo.tscn 2>&1 | grep -q "TREVO OK"; then
	echo "ok     trevo e alça até a rodovia"
else
	echo "FALHA  trevo e alça até a rodovia"
	falhas=$((falhas + 1))
fi

if timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/fluxo_corrida.tscn 2>&1 | grep -q "FLUXO OK"; then
	echo "ok     fluxo da corrida"
else
	echo "FALHA  fluxo da corrida"
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/ferramentas/teste_re.tscn 2>&1)
if grep -q "FALHA" <<<"$saida" || ! grep -q "ré engatou" <<<"$saida"; then
	echo "FALHA  freio e ré"
	falhas=$((falhas + 1))
else
	echo "ok     freio e ré"
fi

if timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/camera.tscn 2>&1 | grep -q "CAMERA OK"; then
	echo "ok     câmeras: modos, enquadramento e comandos livres"
else
	echo "FALHA  câmeras"
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/ilha.tscn 2>&1)
if grep -q "ILHA OK" <<<"$saida"; then
	echo "ok     ilha: relevo no Terrain3D, vias, construções, pisos e colisão"
else
	echo "FALHA  ilha"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

echo
if [[ $falhas -eq 0 ]]; then
	echo "Todos os testes passaram."
else
	echo "$falhas teste(s) falharam."
fi
exit $falhas
