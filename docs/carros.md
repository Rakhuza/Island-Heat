# Os carros do Island Heat

São 24 carros de 8 marcas, todos com modelo 3D. Cada um é um `ModeloCarro` em `veiculos/dados/modelos/<id>.tres` (nome, marca, massa, preparação de fábrica, cor, colisão e o `.glb`). No jogo, todos estão livres na garagem e aparecem no showroom do menu inicial.

Cada carro tem uma ficha de desempenho no seu `ModeloCarro` (grupo Desempenho): potência, velocidade máxima, tração e multiplicadores de aderência, aderência na terra, agilidade (ângulo de esterço) e freios. A preparação escolhida na garagem (asfalto ou terra) é ajustada a essa ficha por `Preparacao.ajustada_para()`: a força do motor cresce com a potência, as marchas e o corte crescem com a velocidade máxima, a aderência, o esterço e o freio são multiplicados, e a preparação de terra aproxima qualquer carro da tração integral. O Vetra Sabiá é o carro de referência (80 cv, 195 km/h, tração traseira, multiplicadores 1,00): com ele, a preparação vale exatamente como está no `.tres`, e os tempos de referência dos testes não mudaram.

| Marca | Modelo | Massa | Potência | Vel. máx. | Tração | Aderência | Terra | Agilidade | Freios |
|---|---|---|---|---|---|---|---|---|---|
| Vetra | Sabiá | 1150 kg | 80 cv | 195 km/h | traseira | 1,00 | 1,00 | 1,00 | 1,00 |
| Vetra | Carcará | 1110 kg | 105 cv | 210 km/h | traseira | 1,05 | 0,95 | 1,05 | 1,05 |
| Vetra | Seriema | 1080 kg | 75 cv | 180 km/h | traseira | 0,95 | 1,10 | 0,95 | 0,95 |
| Montana | Tropeiro | 1380 kg | 150 cv | 205 km/h | traseira | 0,95 | 1,00 | 0,90 | 0,90 |
| Montana | Boiadeiro | 1650 kg | 165 cv | 185 km/h | traseira | 0,90 | 1,15 | 0,85 | 0,85 |
| Montana | Capataz | 1420 kg | 130 cv | 195 km/h | traseira | 0,95 | 1,00 | 0,90 | 0,95 |
| Kaizen | Hayate | 1040 kg | 130 cv | 215 km/h | traseira | 1,10 | 0,95 | 1,15 | 1,05 |
| Kaizen | Arashi | 980 kg | 120 cv | 205 km/h | traseira | 1,10 | 0,90 | 1,20 | 1,05 |
| Kaizen | Kumo | 990 kg | 60 cv | 150 km/h | traseira | 0,90 | 1,05 | 1,10 | 0,90 |
| Lucienne | Brise | 850 kg | 55 cv | 165 km/h | dianteira | 1,10 | 1,05 | 1,05 | 1,00 |
| Lucienne | Velours | 1250 kg | 110 cv | 200 km/h | dianteira | 1,10 | 1,00 | 1,00 | 1,00 |
| Lucienne | Escapade | 1220 kg | 95 cv | 190 km/h | dianteira | 1,05 | 1,05 | 0,95 | 1,00 |
| Steiner | Granit | 1300 kg | 195 cv | 235 km/h | traseira | 1,15 | 0,90 | 1,05 | 1,15 |
| Steiner | Marmor | 1480 kg | 200 cv | 230 km/h | traseira | 1,05 | 0,90 | 0,95 | 1,10 |
| Steiner | Basalt | 1560 kg | 190 cv | 245 km/h | traseira | 1,10 | 1,00 | 0,95 | 1,10 |
| Halvorsen | Rattler | 1520 kg | 320 cv | 260 km/h | traseira | 0,90 | 0,90 | 0,85 | 0,85 |
| Halvorsen | Kingsnake | 1820 kg | 280 cv | 230 km/h | traseira | 0,85 | 0,90 | 0,75 | 0,80 |
| Halvorsen | Sidewinder | 1440 kg | 290 cv | 270 km/h | traseira | 0,95 | 0,90 | 0,90 | 0,90 |
| Castellani | Torre | 1150 kg | 240 cv | 245 km/h | traseira | 1,00 | 0,85 | 1,00 | 1,00 |
| Castellani | Bastione | 1290 kg | 330 cv | 265 km/h | traseira | 1,05 | 0,80 | 1,00 | 1,10 |
| Castellani | Rocca | 1420 kg | 360 cv | 275 km/h | traseira | 1,10 | 0,85 | 1,00 | 1,15 |
| Brava | Jaguatirica | 780 kg | 85 cv | 185 km/h | traseira | 1,00 | 1,05 | 1,10 | 0,95 |
| Brava | Onça | 1250 kg | 170 cv | 225 km/h | traseira | 1,00 | 0,95 | 1,00 | 1,00 |
| Brava | Maracajá | 650 kg | 60 cv | 150 km/h | traseira | 0,95 | 1,30 | 1,15 | 0,90 |

A velocidade máxima da ficha é a do corte do motor. Na pista, o arrasto e o amortecimento do corpo param o carro antes dela.

Medidas com a preparação de asfalto, numa reta plana de asfalto (`testes/ferramentas/ficha.tscn`; "—" quando o carro não chega lá):

| Carro | 0–100 km/h | 60–120 km/h | 400 m | Vel. alcançada | 100–0 km/h |
|---|---|---|---|---|---|
| Vetra Sabiá | 6,0 s | 10,3 s | 15,4 s | 122 km/h | 29,1 m |
| Vetra Carcará | 5,1 s | 4,2 s | 14,2 s | 135 km/h | 27,9 m |
| Vetra Seriema | 6,6 s | — | 16,0 s | 113 km/h | 30,3 m |
| Montana Tropeiro | 5,8 s | 4,5 s | 14,4 s | 143 km/h | 31,7 m |
| Montana Boiadeiro | 6,2 s | 5,1 s | 15,0 s | 134 km/h | 33,3 m |
| Montana Capataz | 5,8 s | 4,8 s | 14,8 s | 132 km/h | 30,3 m |
| Kaizen Hayate | 4,8 s | 3,6 s | 13,4 s | 150 km/h | 27,8 m |
| Kaizen Arashi | 4,8 s | 3,6 s | 13,6 s | 145 km/h | 27,8 m |
| Kaizen Kumo | — | — | 17,6 s | 99 km/h | 30,6 m |
| Lucienne Brise | 7,2 s | — | 16,3 s | 104 km/h | 28,6 m |
| Lucienne Velours | 4,2 s | 4,3 s | 13,9 s | 130 km/h | 29,1 m |
| Lucienne Escapade | 4,8 s | 6,6 s | 14,7 s | 121 km/h | 29,1 m |
| Steiner Granit | 4,6 s | 3,4 s | 12,8 s | 169 km/h | 25,9 m |
| Steiner Marmor | 5,1 s | 3,9 s | 13,4 s | 164 km/h | 27,2 m |
| Steiner Basalt | 4,8 s | 3,6 s | 13,1 s | 163 km/h | 27,1 m |
| Halvorsen Rattler | 6,2 s | 5,0 s | 14,4 s | 191 km/h | 33,4 m |
| Halvorsen Kingsnake | 6,7 s | 5,5 s | 14,8 s | 172 km/h | 35,2 m |
| Halvorsen Sidewinder | 5,8 s | 4,5 s | 13,9 s | 199 km/h | 31,7 m |
| Castellani Torre | 5,4 s | 4,2 s | 13,5 s | 188 km/h | 29,0 m |
| Castellani Bastione | 5,1 s | 3,9 s | 13,2 s | 209 km/h | 27,0 m |
| Castellani Rocca | 4,8 s | 3,6 s | 12,8 s | 214 km/h | 26,2 m |
| Brava Jaguatirica | 5,4 s | 4,7 s | 14,7 s | 130 km/h | 29,8 m |
| Brava Onça | 5,4 s | 4,2 s | 13,7 s | 160 km/h | 29,1 m |
| Brava Maracajá | 6,3 s | — | 16,3 s | 109 km/h | 30,8 m |

**Limite atual da física:** a força do motor do carro de referência já passa do limite dos pneus motrizes até perto de 100 km/h, e um carro mais potente passa ainda mais, até mais alto. Por isso, abaixo de uns 150 km/h a aceleração depende quase só da aderência, da tração e da massa, não da potência: o Hayate, o Arashi, o Basalt e o Rocca, todos com aderência 1,10, fazem a mesma retomada de 3,6 s, e o Rattler, com 0,90, fica atrás de todos eles. A potência hoje aparece na velocidade alcançada e no fim dos 400 m. Os Lucienne, de tração dianteira, saem melhor que os de tração traseira de potência parecida porque o carro transfere peso para a frente ao acelerar, ao contrário de um carro de verdade. O Steiner Basalt, que seria de tração integral, sai com tração traseira até a física da tração ser revista: com tração nas quatro rodas, ele fazia o 0–100 em 2,3 s, muito à frente de todos.

O mais leve é o Brava Maracajá (650 kg); o mais pesado, o Halvorsen Kingsnake (1820 kg).

## Vetra (Brasil)

Hatches leves e baratos, fáceis de preparar. Marca do carro inicial.

![Vetra Sabiá](imagens/carros/vetra-sabia.png)

**Vetra Sabiá**, o carro do jogador: hatch de duas portas inspirado nos populares brasileiros dos anos 80 e 90.

![Vetra Carcará](imagens/carros/vetra-carcara.png)

**Vetra Carcará**, o sedã esportivo da Vetra: irmão do Sabiá, no espírito dos sedãs esportivos de duas portas do começo dos anos 90, derivados de hatches. Mesma frente e mesmas portas do hatch, com três volumes e porta-malas saliente. Mais baixo e mais leve que o Sabiá, com para-choques na cor do carro e defletor preto, faróis duplos, faróis de neblina, tomadas de ar no capô, paralamas alargados, saias laterais, friso com filete vermelho, painel traseiro fumê, escape duplo e rodas de liga de seis furos.

![Vetra Seriema](imagens/carros/vetra-seriema.png)

**Vetra Seriema**, a picape compacta da Vetra: derivada do Sabiá, com a mesma frente, cabine simples, caçamba com VETRA estampado na tampa, santantônio preto, protetores de caçamba, para-barros e rodas de aço pretas. Os faróis personalizados do Sabiá servem nela.

## Montana Motores (Brasil)

Sedãs e cupês de tração traseira e motor grande, fortes na arrancada.

![Montana Tropeiro](imagens/carros/montana-tropeiro.png)

**Montana Tropeiro**, o carro do Dimas: cupê sem coluna dos anos 70, com capô longo de bossa e faixas pretas, teto de vinil, quatro faróis redondos na grade e para-choques cromados.

![Montana Boiadeiro](imagens/carros/montana-boiadeiro.png)

**Montana Boiadeiro**, a picape grande da Montana: tração traseira e V8, no espírito das picapes brasileiras do fim dos anos 70 e dos anos 80. Frente alta com grade cromada larga e um farol redondo de cada lado, capô comprido com nervura, cabine simples de para-brisa em pé, caçamba funda com MONTANA estampado na tampa, lanternas verticais nas colunas, para-choques cromados, retrovisores grandes e rodas de aço brancas com calota.

![Montana Capataz](imagens/carros/montana-capataz.png)

**Montana Capataz**, o sedã de frota da Montana: quatro portas e tração traseira dos anos 80, na versão simples que a polícia e os taxistas compram. Três volumes, faróis retangulares largos com a grade entre eles, para-choques cromados com faixa de borracha, lanternas que atravessam a traseira, antena no para-lama e rodas de aço com calotinha. Na garagem, a linha Aerofólio tem o **giroflex de polícia** (com POLÍCIA e faixa azul nas portas) e o **luminoso de táxi** (com faixa xadrez nas portas).

## Kaizen (Japão)

Ágil e de giro alto, feita para a serra.

![Kaizen Hayate](imagens/carros/kaizen-hayate.png)

**Kaizen Hayate**, o esportivo japonês da serra, estacionado no encontro: cupê de 3 portas dos anos 80, com nariz em cunha, pintura em dois tons (branco em cima, preto embaixo), vidro traseiro longo, aerofólio e rodas de 8 raios. Os **faróis escamoteáveis** sobem quando os postes acendem (das 18h15 às 6h15) e descem de manhã.

![Kaizen Arashi](imagens/carros/kaizen-arashi.png)

**Kaizen Arashi**, o roadster da Kaizen: conversível japonês de dois lugares e tração traseira do começo dos anos 90. Nariz baixo e arredondado com faróis fixos finos e boca oval, para-brisa com moldura preta, cockpit aberto com bancos, painel e volante, capota de lona recolhida, lanternas horizontais com KAIZEN no meio, escape duplo e rodas de liga de sete raios. Na linha Aerofólio, ganha um **hardtop** na cor do carro ou uma **aba de porta-malas**.

![Kaizen Kumo](imagens/carros/kaizen-kumo.png)

**Kaizen Kumo**, a van kei da Kaizen: furgãozinho japonês dos anos 90 de cabine avançada, com frente curta e quase reta, para-brisa grande, caixa alta e estreita, porta corrediça com trilho aparente, janelas em toda a lateral, lanternas verticais nas quinas e rodas de aço brancas. Na linha Aerofólio, ganha um **bagageiro com malas e escada** ou o **kit de entregas** (caixa no teto e faixa laranja com ENTREGAS nas laterais).

## Lucienne (França)

Compactos de suspensão afinada, muito estáveis em curva e frágeis quando preparados demais.

![Lucienne Brise](imagens/carros/lucienne-brise.png)

**Lucienne Brise**, o primeiro carro da Lucienne: compacto popular francês dos anos 70, de teto alto e muita área de vidro. Dois faróis redondos grandes com a grade fina entre eles, para-choques cromados finos com garras, tampa traseira quase em pé, lanternas verticais pequenas, frisos cromados e rodas de aço com calota inteira. Na linha Aerofólio, ganha um **teto solar de lona** ou um **bagageiro cromado com mala**; nos faróis, os **amarelos** à francesa.

![Lucienne Velours](imagens/carros/lucienne-velours.png)

**Lucienne Velours**, o sedã médio da Lucienne: quatro portas, anos 90, feito para o conforto. Linhas arredondadas com a cintura subindo em cunha para trás, nariz baixo com faróis finos e largos e grade estreita, para-choques na cor do carro com faixa cinza de proteção, lanternas largas com LUCIENNE entre elas e calotas de plástico. Na linha Aerofólio, ganha um **teto solar de vidro** ou uma **aba de porta-malas**.

![Lucienne Escapade](imagens/carros/lucienne-escapade.png)

**Lucienne Escapade**, a perua da Lucienne: break francesa dos anos 80, comprida e prática, com quatro portas, teto longo com barras de bagageiro de fábrica, tampa traseira quase em pé, faróis retangulares com a grade de barras entre eles, para-choques e faixas laterais de plástico preto, lanternas verticais nas colunas e calotas com furinhos. Na linha Aerofólio, leva **duas bicicletas** ou uma **caixa de teto** sobre as barras.

## Steiner (Alemanha)

Estável e cara, forte no autódromo.

![Steiner Granit](imagens/carros/steiner-granit.png)

**Steiner Granit**, o primeiro carro da Steiner: sedã alemão de quatro portas do fim dos anos 80, na versão de homologação para o campeonato de turismo. Linhas retas e firmes, paralamas quadrados alargados na cor do carro, defletor dianteiro fundo com faróis de neblina, faróis duplos retangulares com a grade de lâminas e o emblema redondo, saias, aba de porta-malas, lanternas fumê com STEINER no meio e rodas de raios cruzados. Na linha Aerofólio, ganha a **asa de campeonato** ou o **kit de corrida** (número 23 nas portas, faixas tricolores e STEINER no para-brisa).

![Steiner Marmor](imagens/carros/steiner-marmor.png)

**Steiner Marmor**, o cupê GT da Steiner: duas portas, fim dos anos 70, comprido e de motor dianteiro. Capô longo com nariz de tubarão, quatro faróis redondos com a grade cromada no meio, para-choques cromados com friso de borracha, janelas sem coluna com molduras cromadas, friso cromado na lateral, lanternas largas com STEINER entre elas, escape duplo e rodas de raios finos polidos. Sai de fábrica vinho metálico. Na linha Aerofólio, ganha o **teto de vinil** ou o **kit esportivo** (aba de borracha no porta-malas e defletor dianteiro).

![Steiner Basalt](imagens/carros/steiner-basalt.png)

**Steiner Basalt**, a perua executiva da Steiner: quatro portas, começo dos anos 90, rápida e discreta, um sleeper de luxo. Linhas lisas e retas, faróis largos de lente única com a grade estreita de moldura cromada, para-choques na cor do carro com a parte de baixo e o revestimento das portas em cinza, colunas pretas, barras de teto, tampa traseira quase em pé, lanternas largas, escape duplo discreto e rodas de disco com furos. Sai de fábrica antracite. Na linha Aerofólio, ganha a **aba de teto** ou o **kit aerodinâmico** (saias na cor do carro e lábios pretos na frente e atrás).

## Halvorsen (EUA)

Muscle cars de V8 grande, imbatíveis na reta e pesados nas curvas.

![Halvorsen Rattler](imagens/carros/halvorsen-rattler.png)

**Halvorsen Rattler**, o primeiro carro da Halvorsen: muscle car fastback de duas portas do fim dos anos 60, de V8 grande. Capô comprido com tomada de ar, grade preta de ponta a ponta com um farol redondo em cada canto, para-choques cromados finos, teto que desce inteiro até a traseira curta com aba integrada, tomada falsa no paralama traseiro, painel traseiro com três lanternas de cada lado, escape quádruplo e rodas de cinco raios com pneus largos de letras brancas. Sai de fábrica laranja queimado. Na linha Aerofólio, ganha as **faixas de corrida** ou o **kit de arrancada** (blower saindo do capô).

![Halvorsen Kingsnake](imagens/carros/halvorsen-kingsnake.png)

**Halvorsen Kingsnake**, o cupê de luxo da Halvorsen: duas portas, meio dos anos 70, enorme e pesado, um "barco". Capô longo e plano com mascote, grade cromada alta em cascata, dois faróis quadrados de cada lado, para-choques cromados grossos com protetores de borracha, teto landau de vinil com janelinha de ópera, saias nas rodas de trás, frisos cromados, lanternas largas e calotas raiadas com pneus de faixa branca. Sai de fábrica champanhe. Na linha Aerofólio, ganha o **estepe continental** ou os **chifres texanos** no capô.

![Halvorsen Sidewinder](imagens/carros/halvorsen-sidewinder.png)

**Halvorsen Sidewinder**, o muscle hatch da Halvorsen: três portas, fim dos anos 80, baixo e em cunha. Nariz fino com faróis estreitos, capô com bossa, para-brisa bem deitado, teto T com dois painéis de vidro escuro, vidro traseiro grande até a tampa curta com aba integrada, saias e defletor pretos, lanternas em faixa de ponta a ponta com o nome no meio, escape quádruplo e rodas de cinco raios fundos com pneus largos. Sai de fábrica azul-elétrico. Na linha Aerofólio, ganha a **asa alta** ou as **faixas laterais** em três cores.

## Castellani (Itália)

Superesportivos potentes, com manutenção e reparo mais caros que a média.

![Castellani Torre](imagens/carros/castellani-torre.png)

**Castellani Torre**, o primeiro carro da Castellani: GT italiano de duas portas do começo dos anos 60, com V12 na frente. Nariz baixo e afinado, faróis redondos em nichos com moldura cromada, grade oval de colmeia com o escudo da marca, capô longo com tomada de ar, três saídas de ar atrás da roda dianteira, cabine pequena e recuada, fastback curto até a traseira cortada com aba integrada, lanternas redondas, para-choquinhos cromados, escape quádruplo e rodas raiadas com porca central. Sai de fábrica vermelho de corrida. Na linha Aerofólio, ganha o **número de corrida** (o 7 nas portas e no capô) ou o **bagageiro de viagem** com mala de couro.

![Castellani Bastione](imagens/carros/castellani-bastione.png)

**Castellani Bastione**, o supercarro em cunha da Castellani: duas portas, meio dos anos 70, V12 central. Baixíssimo e anguloso, com faróis escamoteáveis que sobem à noite (como os do Hayate), para-brisa quase deitado, tomada NACA na porta, entradas de ar com aletas atrás das portas, tomadas elevadas sobre os ombros, tampa do motor com venezianas, grade preta entre as lanternas, escape quádruplo e rodas de cinco furos com pneus largos. Sai de fábrica amarelo. Na linha Aerofólio, ganha a **asa em V** ou os **paralamas alargados** com lábio dianteiro.

![Castellani Rocca](imagens/carros/castellani-rocca.png)

**Castellani Rocca**, o supercarro de motor central da Castellani: duas portas, fim dos anos 80, V12 central. Largo e chato, mais largo atrás, com faróis escamoteáveis que sobem à noite (como os do Hayate), fenda de grade e faróis de neblina no para-choque, retrovisor alto só do lado do motorista, entradas de ar enormes nas laterais cortadas por cinco aletas na cor do carro, tampa do motor com venezianas, grade preta sobre as lanternas redondas, escape duplo e rodas de cinco raios com pneus largos. Sai de fábrica branco. Na linha Aerofólio, ganha a **asa baixa** ou o **kit de competição** (splitter, saias, difusor e gancho de reboque).

## Brava (Brasil)

Fora-de-série artesanal e raro: carrocerias de fibra sobre mecânica de outras marcas.

![Brava Jaguatirica](imagens/carros/brava-jaguatirica.png)

**Brava Jaguatirica**, o primeiro carro da Brava: fora-de-série brasileiro do começo dos anos 70, com carroceria de fibra feita à mão sobre mecânica de carro popular e motor a ar atrás. Pequeno, baixíssimo e mais estreito que a bitola, com frente lisa (sem grade), faróis redondos nos cantos, para-choques cromados finos, fastback curto, tomadas de ar atrás das portas, tampa do motor com venezianas, grade de arrefecimento com BRAVA entre as lanternas, escape duplo no meio e rodas de quatro furos. Sai de fábrica verde. Na linha Aerofólio, ganha as **faixas GT** ou o **kit esporte** (aba na tampa do motor e defletor).

![Brava Onça](imagens/carros/brava-onca.png)

**Brava Onça**, o esportivo de luxo da Brava: fora-de-série do meio dos anos 80, em cunha, com seis cilindros de sedã grande na frente. Capô comprido com bossa, faróis escamoteáveis que sobem à noite (como os do Hayate), grade preta larga com o emblema dourado, para-choques na cor do carro com friso de borracha e faróis de neblina, teto solar de vidro fumê, filete dourado na lateral, lanternas largas com BRAVA dourado entre elas e rodas douradas de aletas. Sai de fábrica preto. Na linha Aerofólio, ganha a **persiana traseira** ou o **kit turbo** (aba, lábio e TURBO dourado nas portas).

![Brava Maracajá](imagens/carros/brava-maracaja.png)

**Brava Maracajá**, o buggy de praia da Brava: fibra, fim dos anos 70, sobre mecânica de carro popular com o motor a ar atrás, à mostra. Banheira aberta sem portas nem teto, nariz curto com faróis redondos, paralamas altos sobre as rodas, para-brisa baixo com moldura, santantônio, bancos concha, volante, motor com filtro de ar e escapamentos, lanternas redondas e rodas brancas com o pneu largo do Tropeiro. Sai de fábrica verde-água. Na linha Aerofólio, ganha a **capota de lona** ou a **prancha de surfe com estepe**.

## Como os modelos são feitos

Todos seguem o estilo dos jogos de PS2: cerca de 3 mil triângulos, arestas chanfradas e detalhes (faróis, grade, lanternas, placa e rodas) em texturas pequenas. Os modelos (`assets/modelos/carros/<id>.glb`) são gerados por scripts do Blender, um por carro, em `ferramentas/blender/carros/gerar_<id>.py`. Para mudar alguma coisa, edite o script e rode de novo na raiz do projeto:

```sh
blender --background --python ferramentas/blender/carros/gerar_vetra_sabia.py
# com -- --previa, também renderiza imagens em ferramentas/blender/previa/<id>/
blender --background --python ferramentas/blender/carros/gerar_kaizen_hayate.py -- --previa
# todos os carros de uma vez
for s in ferramentas/blender/carros/gerar_*.py; do blender --background --python "$s"; done
```

Alguns scripts reaproveitam outros: a Seriema parte do Sabiá, o Boiadeiro e o Capataz do Tropeiro, e o Bastione, o Rocca e o Onça usam o farol escamoteável do Hayate. As peças de estilo têm os seus geradores em `ferramentas/blender/pecas/` (ver [personalizacao.md](personalizacao.md)).

- `ferramentas/blender/comum.py` tem as peças comuns (texturas, carroceria extrudada, cabine e vidros, rodas, exportação). Um carro novo é um script novo que usa essas peças.
- As medidas seguem a física de `veiculos/carro/carro.gd`: entre-eixos de 2,55 m e roda de 0,33 m, iguais para todos os carros por enquanto. Se mudar `POSICOES` ou `RAIO_RODA`, ajuste `EIXO_DIANT`, `EIXO_TRAS` e `RAIO_RODA` em `comum.py`.
- O jogo procura no modelo os nós `roda_de`, `roda_dd`, `roda_te` e `roda_td` (dianteira/traseira, esquerda/direita) e os põe na suspensão. O nó `lanternas` acende ao frear. Os nós opcionais `escamoteavel_e` e `escamoteavel_d` (faróis escamoteáveis, com a origem na dobradiça) giram 80° em X à noite.
- A cor do carro é aplicada ao material `pintura`, a partir da cor do `ModeloCarro` ou do `Piloto`.
- O `.glb` é ligado ao carro no `.tres` do modelo, em `veiculos/dados/modelos/`. Um modelo sem `.glb` é desenhado com caixas.
