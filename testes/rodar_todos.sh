#!/usr/bin/env bash
# Roda todos os testes automáticos sem abrir janela.
# A ilha usa o Terrain3D (addons/terrain_3d), que precisa das bibliotecas do
# seu sistema em addons/terrain_3d/bin (o repositório traz Windows e Linux).
# Uso: GODOT=/caminho/para/godot testes/rodar_todos.sh
# (no Windows, rode pelo Git Bash: GODOT="/c/Godot/Godot_v4.7.1-stable_win64_console.exe" testes/rodar_todos.sh)
#
# Tempos de referência do piloto automático (Jolt, Godot 4.7.1, 120 fps fixos),
# com os carros como saem de fábrica (o Vetra Sabiá, de pneu de rua, e a Vetra
# Seriema, de pneu misto e suspensão alta, cada um nas duas rotas) e com duas
# montagens de teste do Sabiá (testes/dados/): pneu misto na terra, tudo de
# competição no asfalto e o mesmo com ajustes (altura, firmeza, relação final
# limitada pela faixa de fábrica e freio puxado para trás); e um Kaizen Hayate
# com a asa GT e a aerodinâmica de competição; e o Sabiá só com rodas de
# magnésio e embreagem de competição (massa girante), e só com autoblocante e
# barras de competição, equilíbrio para trás (chassi), e só com o nitro
# esportivo da Dustbowl, que a IA liga nas retas, só com o controle de
# largada no giro do asfalto, só com o turbo esportivo (e a ignição que o
# destrava) e só com o alívio de competição; e o primeiro caminhão, a Imbuia
# Peroba, de fábrica nas duas rotas e preparado (bomba injetora e turbo
# esportivos da Sertão Diesel, admissão e escape esportivos da Fúria, carenagem
# e freios); e os outros três caminhões (Harlan Coyote, Norrvik Älg, com turbo
# de série, e Tetsuyama Kame) e os cavalos Harlan Grizzly (6x4), Eisenhardt
# Amboss e Tetsuyama Kabuto, o basculante Imbuia Jatobá (vazio), o poliguindaste
# Imbuia Angico (vazio), o pipa Imbuia Ingá (vazio) e os baús refrigerados Tetsuyama
# Raichō e Harlan Caribou (vazios), e as viaturas, a ambulância Montana
# Vaqueano e o caminhão de bombeiros Eisenhardt Löschtrog (vazio), de fábrica
# nas duas rotas. "-" = de fábrica.
# A cegonha cheia leva quatro carros sorteados (semente fixa) entre todos os
# carros do jogo, pela frequência de cada um: um carro novo ou uma frequência
# mudada muda o sorteio e esse tempo, que deve ser medido de novo.
# Se uma mudança que não era de física alterar um tempo além da tolerância,
# alguma coisa quebrou. Se a mudança ERA de física, meça e atualize a tabela.
set -u
cd "$(dirname "$0")/.."
GODOT="${GODOT:-godot}"
TOLERANCIA=1.0
# Cada teste tem um limite de tempo, para um erro de script não travar tudo.
LIMITE=240
# Colunas: rota, carro, montagem, aerofólio (peça da linha Aerofólio), tempo e,
# se houver, a carreta engatada e quantos carros ela leva (cegonha:4) ou
# "cheia", com a carga a granel no máximo; "a+b" é um bitrem. As carretas de
# caixas (simples_33t e as do bitrem) ficam em testes/dados/carretas/.
REFERENCIAS=(
	"asfalto vetra_sabia - - 51.95"
	"terra vetra_sabia - - 58.77"
	"asfalto vetra_seriema - - 58.01"
	"terra vetra_seriema - - 48.01"
	"terra vetra_sabia sabia_terra - 48.15"
	"asfalto vetra_sabia sabia_competicao - 47.45"
	"asfalto vetra_sabia sabia_ajustada - 47.17"
	"asfalto kaizen_hayate so_aero kaizen_hayate_asa_gt 47.07"
	"asfalto vetra_sabia sabia_leve - 51.57"
	"asfalto vetra_sabia sabia_chassi - 51.10"
	"asfalto vetra_sabia sabia_nitro - 51.27"
	"asfalto vetra_sabia sabia_largada - 51.91"
	"asfalto vetra_sabia sabia_turbo - 50.86"
	"asfalto vetra_sabia sabia_alivio - 51.34"
	"asfalto imbuia_peroba - - 70.52"
	"terra imbuia_peroba - - 74.59"
	"asfalto imbuia_peroba peroba_preparada - 66.55"
	"asfalto harlan_coyote - - 64.27"
	"terra harlan_coyote - - 68.23"
	"asfalto norrvik_alg - - 63.70"
	"terra norrvik_alg - - 70.83"
	"asfalto tetsuyama_kame - - 66.99"
	"terra tetsuyama_kame - - 71.68"
	"asfalto norrvik_alg - - 86.52 cegonha:0"
	"asfalto norrvik_alg - - 89.63 cegonha:4"
	"asfalto harlan_grizzly - - 63.64"
	"terra harlan_grizzly - - 69.22"
	"asfalto harlan_grizzly - - 87.07 cegonha:0"
	"asfalto harlan_grizzly - - 88.96 cegonha:4"
	"asfalto eisenhardt_amboss - - 63.71"
	"terra eisenhardt_amboss - - 68.68"
	"asfalto eisenhardt_amboss - - 88.61 cegonha:0"
	"asfalto eisenhardt_amboss - - 93.08 cegonha:4"
	"asfalto tetsuyama_kabuto - - 63.00"
	"terra tetsuyama_kabuto - - 69.07"
	"asfalto tetsuyama_kabuto - - 87.13 cegonha:0"
	"asfalto tetsuyama_kabuto - - 92.00 cegonha:4"
	"asfalto harlan_grizzly - - 117.18 simples_33t:cheia"
	"asfalto tetsuyama_kabuto - - 122.58 simples_33t:cheia"
	"asfalto harlan_grizzly - - 115.10 graneleiro:cheia"
	"asfalto harlan_grizzly - - 92.78 bau:0"
	"asfalto harlan_grizzly - - 114.99 bau:cheia"
	"asfalto harlan_grizzly - - 85.56 tanque:0"
	"asfalto harlan_grizzly - - 113.20 tanque:cheia"
	"asfalto harlan_grizzly - - 85.23 florestal:0"
	"asfalto harlan_grizzly - - 118.08 florestal:cheia"
	"asfalto harlan_grizzly - - 84.78 porta_conteiner:0"
	"asfalto harlan_grizzly - - 116.54 porta_conteiner:cheia"
	"asfalto harlan_grizzly - - 88.82 prancha:0"
	"asfalto harlan_grizzly - - 106.75 prancha:cheia"
	"asfalto tetsuyama_kabuto - - 89.68 prancha:0"
	"asfalto harlan_grizzly - - 119.56 bitrem_dianteira+bitrem_traseira:cheia"
	"asfalto harlan_grizzly - - 86.13 bitrem_graneleiro_dianteira+bitrem_graneleiro_traseira:0"
	"asfalto harlan_grizzly - - 126.48 bitrem_graneleiro_dianteira+bitrem_graneleiro_traseira:cheia"
	"asfalto tetsuyama_kabuto - - 111.09 bitrem_graneleiro_dianteira:cheia"
	"asfalto harlan_grizzly - - 85.96 bitrem_tanque_dianteira+bitrem_tanque_traseira:0"
	"asfalto harlan_grizzly - - 124.15 bitrem_tanque_dianteira+bitrem_tanque_traseira:cheia"
	"asfalto tetsuyama_kabuto - - 109.73 bitrem_tanque_dianteira:cheia"
	"asfalto harlan_grizzly - - 91.25 bitrem_bau_dianteira+bitrem_bau_traseira:0"
	"asfalto harlan_grizzly - - 126.25 bitrem_bau_dianteira+bitrem_bau_traseira:cheia"
	"asfalto tetsuyama_kabuto - - 110.84 bitrem_bau_dianteira:cheia"
	"asfalto harlan_grizzly - - 84.18 bitrem_florestal_dianteira+bitrem_florestal_traseira:0"
	"asfalto harlan_grizzly - - 127.42 bitrem_florestal_dianteira+bitrem_florestal_traseira:cheia"
	"asfalto tetsuyama_kabuto - - 112.85 bitrem_florestal_dianteira:cheia"
	"asfalto imbuia_jatoba - - 75.83"
	"terra imbuia_jatoba - - 71.50"
	"asfalto imbuia_angico - - 71.60"
	"terra imbuia_angico - - 76.01"
	"asfalto imbuia_inga - - 72.63"
	"terra imbuia_inga - - 77.84"
	"asfalto tetsuyama_raicho - - 66.39"
	"terra tetsuyama_raicho - - 69.83"
	"asfalto harlan_caribou - - 67.50"
	"terra harlan_caribou - - 72.83"
	"asfalto montana_vaqueano - - 53.88"
	"terra montana_vaqueano - - 60.73"
	"asfalto eisenhardt_loschtrog - - 70.75"
	"terra eisenhardt_loschtrog - - 76.28"
)
# Tempo do rival (Dimas) com o jogador indo pela terra, sem cruzar com ele.
REFERENCIA_RIVAL=61.40
falhas=0

timeout "$LIMITE" "$GODOT" --headless --path . --import >/dev/null 2>&1

for linha in "${REFERENCIAS[@]}"; do
	read -r rota modelo montagem aerofolio ref carreta <<<"$linha"
	args=(rota="$rota" modelo="$modelo")
	nome="$modelo/$rota"
	if [[ "$montagem" != "-" ]]; then
		args+=(montagem="res://testes/dados/$montagem.tres")
		nome="$modelo+$montagem/$rota"
	fi
	if [[ "$aerofolio" != "-" ]]; then
		args+=(aerofolio="$aerofolio")
		nome="$nome (com $aerofolio)"
	fi
	if [[ -n "$carreta" ]]; then
		ids="${carreta%%:*}"
		args+=(carreta="${ids%%+*}")
		[[ "$ids" == *+* ]] && args+=(segunda="${ids##*+}")
		if [[ "${carreta##*:}" == "cheia" ]]; then
			args+=(cheia=1)
			nome="$nome com $ids (cheia)"
		else
			args+=(carga="${carreta##*:}")
			nome="$nome com $ids (${carreta##*:} carros)"
		fi
	fi
	saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/autopiloto.tscn -- "${args[@]}" 2>&1)
	tempo=$(grep -o "tempo=[0-9.]*" <<<"$saida" | cut -d= -f2)
	if [[ -z "$tempo" ]]; then
		echo "FALHA  autopiloto $nome: não terminou"
		grep -E "TIMEOUT|TOMBOU|ERROR" <<<"$saida" | head -5
		falhas=$((falhas + 1))
		continue
	fi
	if awk -v t="$tempo" -v r="$ref" -v tol="$TOLERANCIA" 'BEGIN { d = t - r; if (d < 0) d = -d; exit !(d <= tol) }'; then
		echo "ok     autopiloto $nome: $tempo s (referência $ref s)"
	else
		echo "FALHA  autopiloto $nome: $tempo s (referência $ref s, tolerância $TOLERANCIA s)"
		falhas=$((falhas + 1))
	fi
done

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/corrida_rival.tscn -- rota=terra 2>&1)
tempo_rival=$(grep -o "PLACAR [0-9]º Dimas [0-9.]*" <<<"$saida" | awk '{print $4}')
if grep -q "RIVAL OK" <<<"$saida" && awk -v t="$tempo_rival" -v r="$REFERENCIA_RIVAL" -v tol="$TOLERANCIA" 'BEGIN { d = t - r; if (d < 0) d = -d; exit !(d <= tol) }'; then
	echo "ok     corrida com rival: Dimas em $tempo_rival s (referência $REFERENCIA_RIVAL s)"
else
	echo "FALHA  corrida com rival"
	grep -E "PLACAR|RIVAL|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . res://testes/pecas.tscn 2>&1)
if grep -q "PECAS OK" <<<"$saida"; then
	echo "ok     peças de desempenho: catálogo, marcas e regras da montagem"
else
	echo "FALHA  peças de desempenho"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/nitro.tscn 2>&1)
if grep -q "NITRO OK" <<<"$saida"; then
	echo "ok     nitro: aceleração, garrafa, chama, prova legal, garagem e recarga"
else
	echo "FALHA  nitro"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/largada.tscn 2>&1)
if grep -q "LARGADA OK" <<<"$saida"; then
	echo "ok     largada: patinar sem controle e o giro do controle de largada"
else
	echo "FALHA  largada"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/turbo.tscn 2>&1)
if grep -q "TURBO OK" <<<"$saida"; then
	echo "ok     turbo, compressor e redução de peso"
else
	echo "FALHA  turbo, compressor e redução de peso"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/caminhao.tscn 2>&1)
if grep -q "CAMINHAO OK" <<<"$saida"; then
	echo "ok     física de caminhão: tipo, centro de massa, freio motor, marchas e turbo de série"
else
	echo "FALHA  física de caminhão"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/basculante.tscn 2>&1)
if grep -q "BASCULANTE OK" <<<"$saida"; then
	echo "ok     basculante: carga, erguer, despejar e descer a caçamba, frear cheio e tombar no terreno torto"
else
	echo "FALHA  basculante"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/poliguindaste.tscn 2>&1)
if grep -q "POLIGUINDASTE OK" <<<"$saida"; then
	echo "ok     poliguindaste: pegar e largar a caçamba de entulho (realista e assistido), garagem e save"
else
	echo "FALHA  poliguindaste"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/obras.tscn 2>&1)
if grep -q "OBRAS OK" <<<"$saida"; then
	echo "ok     pátio de obras: carregar, despejar num monte, trocar de veículo e reabrir com a carga"
else
	echo "FALHA  pátio de obras"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/pipa.tscn 2>&1)
if grep -q "PIPA OK" <<<"$saida"; then
	echo "ok     pipa: encher na caixa d'água, molhar o chão andando, ficar mais leve e secar"
else
	echo "FALHA  pipa"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/bau_caminhao.tscn 2>&1)
if grep -q "BAU CAMINHAO OK" <<<"$saida"; then
	echo "ok     baú de caminhão (Raichō e Caribou): portas, ré até a doca, chapa inclinada, carregar, descarregar e a garagem"
else
	echo "FALHA  baú de caminhão"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/viaturas.tscn 2>&1)
if grep -q "VIATURAS OK" <<<"$saida"; then
	echo "ok     viaturas: giroflex piscando, e o canhão do Löschtrog enche, joga água à frente e esvazia"
else
	echo "FALHA  viaturas"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/roda.tscn 2>&1)
if grep -q "RODA OK" <<<"$saida"; then
	echo "ok     roda fora do carro: seis rodas sem motor, assentar, rolar e frear"
else
	echo "FALHA  roda fora do carro"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/carreta.tscn 2>&1)
if grep -q "CARRETA OK" <<<"$saida"; then
	echo "ok     cegonha: engate realista e assistido, puxar, desengatar e carros nos dois andares"
else
	echo "FALHA  cegonha e engate"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/carga.tscn 2>&1)
if grep -q "CARGA OK" <<<"$saida"; then
	echo "ok     carga na cegonha: travar, puxar, descer, assistido, save e garagem"
else
	echo "FALHA  carga na cegonha"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/peso.tscn 2>&1)
if grep -q "PESO OK" <<<"$saida"; then
	echo "ok     peso: os cavalos com 33,5 t, o bitrem de 49 t e as regras do engate dele"
else
	echo "FALHA  peso das carretas"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/graneleiro.tscn 2>&1)
if grep -q "GRANELEIRO OK" <<<"$saida"; then
	echo "ok     graneleiro: engatar, encher na tulha, esvaziar na moega, dirigindo, e reabrir com a carga"
else
	echo "FALHA  graneleiro e pátio de cargas"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/bau.tscn 2>&1)
if grep -q "BAU OK" <<<"$saida"; then
	echo "ok     baú: abrir as portas, encostar de ré na doca, embarcar e desembarcar paletes, e reabrir com a carga"
else
	echo "FALHA  baú e doca"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/tanque.tscn 2>&1)
if grep -q "TANQUE OK" <<<"$saida"; then
	echo "ok     tanque: encher no braço, descarregar no posto pela mangueira, a via de serviço e reabrir com a carga"
else
	echo "FALHA  tanque, braço de enchimento e posto"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/florestal.tscn 2>&1)
if grep -q "FLORESTAL OK" <<<"$saida"; then
	echo "ok     florestal: a grua põe os oito feixes, a da serraria tira, sair no meio e reabrir com a carga"
else
	echo "FALHA  florestal e gruas de toras"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/conteiner.tscn 2>&1)
if grep -q "CONTEINER OK" <<<"$saida"; then
	echo "ok     porta-contêiner: o pórtico põe e tira, sair no meio, a pilha e reabrir com a carga"
else
	echo "FALHA  porta-contêiner e pórtico"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/prancha.tscn 2>&1)
if grep -q "PRANCHA OK (engatada" <<<"$saida"; then
	echo "ok     prancha: caminhões sobem, travam, viajam e descem, engatada e solta"
else
	echo "FALHA  prancha rebaixada e embarque"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/bitrem.tscn 2>&1)
if grep -q "BITREM OK (embaixo" <<<"$saida"; then
	echo "ok     bitrem graneleiro: formar de ré, encher e esvaziar as duas juntas, o save e o 4x2"
else
	echo "FALHA  bitrem graneleiro"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/bitrem_tanque.tscn 2>&1)
if grep -q "BITREM TANQUE OK (embaixo" <<<"$saida"; then
	echo "ok     bitrem tanque: formar de ré, encher pelas quatro bocas, as duas mangueiras no posto e o save"
else
	echo "FALHA  bitrem tanque"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/bitrem_bau.tscn 2>&1)
if grep -q "BITREM BAU OK (volta" <<<"$saida"; then
	echo "ok     bitrem baú: formar e encostar de ré, a passagem entre os dois, embarcar, desembarcar e o save"
else
	echo "FALHA  bitrem baú"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/bitrem_florestal.tscn 2>&1)
if grep -q "BITREM FLORESTAL OK (na grua" <<<"$saida"; then
	echo "ok     bitrem florestal: formar de ré, a grua enche e esvazia as duas, uma de cada vez e o save"
else
	echo "FALHA  bitrem florestal"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/parada.tscn 2>&1)
if grep -q "PARADA OK" <<<"$saida"; then
	echo "ok     carretas paradas: soltas, ficam onde foram deixadas, e os bitrens engatados não dobram"
else
	echo "FALHA  carretas paradas"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/trafego.tscn 2>&1)
if grep -q "TRAFEGO OK" <<<"$saida"; then
	echo "ok     veículos do mundo: frequência das marcas, parada de caminhões e tráfego na rodovia"
else
	echo "FALHA  veículos do mundo"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/trafego_carretas.tscn 2>&1)
if grep -q "TRAFEGO CARRETAS OK" <<<"$saida"; then
	echo "ok     carretas no tráfego: todas andam cheias, param atrás de um carro e são trocadas no fim da faixa"
else
	echo "FALHA  carretas no tráfego"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
	falhas=$((falhas + 1))
fi

saida=$(timeout "$LIMITE" "$GODOT" --headless --path . --fixed-fps 120 res://testes/trafego_ilha.tscn 2>&1)
if grep -q "TRAFEGO ILHA OK" <<<"$saida"; then
	echo "ok     tráfego da ilha: rede das vias, mão da rodovia e carros rodando pelas ruas"
else
	echo "FALHA  tráfego da ilha"
	grep -E "FALHA|ERROR" <<<"$saida" | head -5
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
	echo "ok     ilha: relevo no Terrain3D, vias, construções, postes, pisos e colisão"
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
