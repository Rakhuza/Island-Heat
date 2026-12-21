# Os carros do Island Heat

São 35 carros de 14 marcas, todos com modelo 3D (Bridger, Ashcombe, Ricci e Vernay têm por enquanto um carro cada; os outros oito estão no [planejamento](planejamento.md)). Cada um é um `ModeloCarro` em `veiculos/dados/modelos/<id>.tres` (nome, marca, ano, massa, ficha de desempenho, acerto de fábrica, cor, colisão e o `.glb`). No jogo, todos estão livres na garagem e aparecem no showroom do menu inicial. Os caminhões usam o mesmo `ModeloCarro` e estão no fim, em [Caminhões](#caminhões); o plano deles é o [caminhoes.md](caminhoes.md).

Cada carro tem uma ficha de desempenho no seu `ModeloCarro` (grupo Desempenho): potência, velocidade máxima, tração e multiplicadores de aderência, aderência na terra, agilidade (ângulo de esterço) e freios. O grupo De fábrica é o acerto de série: alimentação do motor (carburador ou injeção), pneu (`veiculos/dados/pneus/`: rua ou misto), altura, mola, amortecimento e relação do câmbio. O carro parte desse acerto (`Preparacao.de_fabrica()`), a `Montagem` do dono vai somar peças e ajustes ([tunagem.md](tunagem.md)) e a ficha é aplicada por `Preparacao.ajustada_para()`; é essa versão que a física usa (`Carro.preparacao_final`).

Quase todos saem de fábrica com pneu de rua e suspensão baixa e firme. Os três carros do interior, a Vetra Seriema, o Brava Maracajá e o Bridger Mesa, e o jipe Hongxing Kunlun saem com pneu misto e suspensão alta e macia: vencem no Atalho de terra, perdem no asfalto e freiam mais longe. Os carros de injeção são os importados a partir de 1985 e os nacionais a partir de 1990 (Hayate, Izoard, Sidewinder, Granit, Rocca, Arashi, Carcará, Basalt, Kumo, Velours, Kitsune, Taka e Ookami); os outros são de carburador. O Morikawa Ookami é o único carro com turbo de série.

Como cada número age na pilotagem:

- **Potência:** o motor entrega potência, então a força nas rodas é potência ÷ velocidade. Abaixo de uma certa velocidade, quem limita são os pneus; acima, a potência. Um carro forte patina mais e por mais tempo na arrancada, e puxa muito mais na retomada.
- **Velocidade máxima:** é a que o carro alcança numa reta longa com o câmbio de referência, relação 1,0 (em 45 s, chega a uns 97% dela). O arrasto do ar de cada carro é calculado para isso: com pouca potência e velocidade alta, o carro é aerodinâmico; com muita potência e velocidade baixa (o Kingsnake), é um tijolo. Um câmbio mais curto acelera um pouco mais e chega menos longe.
- **Tração:** traseira, dianteira ou integral. A integral usa as quatro rodas e sai melhor de todas na arrancada. Acelerar e frear não passam peso de um eixo para o outro (a força dos pneus é aplicada na altura do centro de massa): no chão, como num carro de verdade, os carros potentes ficavam instáveis.
- **Aderência, terra, agilidade e freios** multiplicam os números do acerto (o do pneu, o da direção e o do freio).
- **Potencial:** quantos pontos de peças de desempenho o carro aguenta ([tunagem.md](tunagem.md)). Acima dele, o carro fica instável e perde 2% de aderência por ponto a mais (até 30%). A Vetra e a Montana aceitam muito; a Lucienne, o Ricci e os Castellani, que já saem fortes de fábrica, pouco.

| Marca | Modelo | Ano | Massa | Potência | Vel. máx. | Tração | Aderência | Terra | Agilidade | Freios | Potencial |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Vetra | Sabiá | 1986 | 1150 kg | 80 cv | 160 km/h | traseira | 1,00 | 1,00 | 1,00 | 1,00 | 30 |
| Vetra | Carcará | 1991 | 1110 kg | 105 cv | 180 km/h | traseira | 1,05 | 0,95 | 1,05 | 1,05 | 26 |
| Vetra | Seriema | 1988 | 1080 kg | 75 cv | 150 km/h | traseira | 0,95 | 1,10 | 0,95 | 0,95 | 28 |
| Montana | Tropeiro | 1972 | 1380 kg | 150 cv | 190 km/h | traseira | 0,95 | 1,00 | 0,90 | 0,90 | 28 |
| Montana | Boiadeiro | 1979 | 1650 kg | 165 cv | 165 km/h | traseira | 0,90 | 1,15 | 0,85 | 0,85 | 28 |
| Montana | Capataz | 1984 | 1420 kg | 130 cv | 175 km/h | traseira | 0,95 | 1,00 | 0,90 | 0,95 | 26 |
| Montana | Vaqueano | 1980 | 1800 kg | 135 cv | 150 km/h | traseira | 0,90 | 1,05 | 0,85 | 0,90 | 24 |
| Kaizen | Hayate | 1985 | 1040 kg | 130 cv | 200 km/h | traseira | 1,10 | 0,95 | 1,15 | 1,05 | 26 |
| Kaizen | Arashi | 1990 | 980 kg | 120 cv | 190 km/h | traseira | 1,10 | 0,90 | 1,20 | 1,05 | 24 |
| Kaizen | Kumo | 1993 | 990 kg | 60 cv | 130 km/h | traseira | 0,90 | 1,05 | 1,10 | 0,90 | 18 |
| Lucienne | Brise | 1974 | 850 kg | 55 cv | 140 km/h | dianteira | 1,10 | 1,05 | 1,05 | 1,00 | 12 |
| Lucienne | Velours | 1994 | 1250 kg | 110 cv | 185 km/h | dianteira | 1,10 | 1,00 | 1,00 | 1,00 | 10 |
| Lucienne | Escapade | 1983 | 1220 kg | 95 cv | 175 km/h | dianteira | 1,05 | 1,05 | 0,95 | 1,00 | 14 |
| Steiner | Granit | 1988 | 1300 kg | 195 cv | 225 km/h | traseira | 1,15 | 0,90 | 1,05 | 1,15 | 20 |
| Steiner | Marmor | 1978 | 1480 kg | 200 cv | 220 km/h | traseira | 1,05 | 0,90 | 0,95 | 1,10 | 22 |
| Steiner | Basalt | 1992 | 1560 kg | 190 cv | 235 km/h | integral | 1,10 | 1,00 | 0,95 | 1,10 | 20 |
| Halvorsen | Rattler | 1969 | 1520 kg | 320 cv | 235 km/h | traseira | 0,90 | 0,90 | 0,85 | 0,85 | 24 |
| Halvorsen | Kingsnake | 1975 | 1820 kg | 280 cv | 200 km/h | traseira | 0,85 | 0,90 | 0,75 | 0,80 | 20 |
| Halvorsen | Sidewinder | 1987 | 1440 kg | 290 cv | 245 km/h | traseira | 0,95 | 0,90 | 0,90 | 0,90 | 22 |
| Castellani | Torre | 1962 | 1150 kg | 240 cv | 240 km/h | traseira | 1,00 | 0,85 | 1,00 | 1,00 | 16 |
| Castellani | Bastione | 1975 | 1290 kg | 330 cv | 270 km/h | traseira | 1,05 | 0,80 | 1,00 | 1,10 | 14 |
| Castellani | Rocca | 1988 | 1420 kg | 360 cv | 290 km/h | traseira | 1,10 | 0,85 | 1,00 | 1,15 | 12 |
| Brava | Jaguatirica | 1971 | 780 kg | 85 cv | 165 km/h | traseira | 1,00 | 1,05 | 1,10 | 0,95 | 20 |
| Brava | Onça | 1985 | 1250 kg | 170 cv | 215 km/h | traseira | 1,00 | 0,95 | 1,00 | 1,00 | 18 |
| Brava | Maracajá | 1978 | 650 kg | 60 cv | 130 km/h | traseira | 0,95 | 1,30 | 1,15 | 0,90 | 20 |
| Bridger | Mesa | 1972 | 1450 kg | 135 cv | 145 km/h | integral | 0,85 | 1,30 | 0,95 | 0,85 | 22 |
| Ricci | Grillo | 1965 | 540 kg | 25 cv | 105 km/h | traseira | 0,95 | 0,95 | 1,25 | 0,95 | 8 |
| Ashcombe | Wren | 1963 | 600 kg | 95 cv | 170 km/h | traseira | 1,10 | 0,85 | 1,20 | 1,15 | 14 |
| Vernay | Izoard | 1985 | 880 kg | 110 cv | 190 km/h | dianteira | 1,05 | 1,00 | 1,10 | 1,00 | 20 |
| Hongxing | Huashan | 1983 | 1180 kg | 85 cv | 155 km/h | traseira | 0,95 | 1,05 | 0,95 | 0,90 | 12 |
| Hongxing | Kunlun | 1979 | 1450 kg | 75 cv | 115 km/h | integral | 0,90 | 1,35 | 0,90 | 0,90 | 10 |
| Hongxing | Taishan | 1972 | 2050 kg | 200 cv | 180 km/h | traseira | 0,85 | 0,85 | 0,70 | 0,75 | 12 |
| Morikawa | Kitsune | 1988 | 900 kg | 115 cv | 195 km/h | dianteira | 1,10 | 0,95 | 1,15 | 1,05 | 24 |
| Morikawa | Ookami | 1992 | 1250 kg | 230 cv | 225 km/h | integral | 1,10 | 1,15 | 1,05 | 1,10 | 22 |
| Morikawa | Taka | 1989 | 1050 kg | 145 cv | 210 km/h | traseira | 1,10 | 0,85 | 1,15 | 1,10 | 22 |

Medidas na reta plana de asfalto (`testes/ferramentas/ficha.tscn`) e tempos do piloto automático no sprint do trecho, pela Estrada antiga e pelo Atalho de terra (`testes/autopiloto.tscn -- rota=<rota> modelo=<id>`), sempre com o carro como sai de fábrica. O piloto automático não tira tudo de cada carro, então os tempos servem para comparar, não como recorde. "—" = o piloto automático não termina: com pneu de rua, ele sai da pista na grama do atalho e encalha; um jogador cuidadoso passa, mas devagar.

| Carro | 0–100 km/h | 60–120 km/h | 400 m | Vel. alcançada | 100–0 km/h | Estrada antiga | Atalho de terra |
|---|---|---|---|---|---|---|---|
| Vetra Sabiá | 7,1 s | 8,2 s | 15,4 s | 158 km/h | 25,5 m | 51,95 s | 58,77 s |
| Vetra Carcará | 5,4 s | 5,4 s | 14,1 s | 178 km/h | 24,2 m | 49,56 s | 66,84 s |
| Vetra Seriema | 7,9 s | 9,0 s | 16,1 s | 148 km/h | 34,6 m | 58,01 s | 48,01 s |
| Montana Tropeiro | 5,2 s | 4,5 s | 13,8 s | 188 km/h | 27,8 m | 50,73 s | 60,56 s |
| Montana Boiadeiro | 5,7 s | 5,4 s | 14,5 s | 164 km/h | 29,0 m | 52,26 s | 57,52 s |
| Montana Capataz | 5,8 s | 5,7 s | 14,4 s | 173 km/h | 26,9 m | 51,43 s | 68,90 s |
| Montana Vaqueano | 7,0 s | 8,1 s | 15,5 s | 149 km/h | 28,5 m | 53,88 s | 60,73 s |
| Kaizen Hayate | 4,5 s | 3,9 s | 13,0 s | 198 km/h | 23,8 m | 47,64 s | 57,57 s |
| Kaizen Arashi | 4,5 s | 4,0 s | 13,2 s | 189 km/h | 23,6 m | 47,96 s | 59,51 s |
| Kaizen Kumo | 9,1 s | 14,3 s | 16,7 s | 129 km/h | 28,0 m | 55,42 s | 61,56 s |
| Lucienne Brise | 8,1 s | 10,8 s | 16,1 s | 139 km/h | 23,9 m | 52,61 s | 56,77 s |
| Lucienne Velours | 5,8 s | 5,7 s | 14,4 s | 182 km/h | 24,4 m | 49,72 s | 58,06 s |
| Lucienne Escapade | 6,5 s | 6,7 s | 14,9 s | 172 km/h | 25,0 m | 51,22 s | 57,67 s |
| Steiner Granit | 3,9 s | 3,1 s | 12,3 s | 223 km/h | 22,4 m | 45,96 s | 58,57 s |
| Steiner Marmor | 4,4 s | 3,4 s | 12,8 s | 217 km/h | 24,5 m | 48,08 s | 61,48 s |
| Steiner Basalt | 3,6 s | 3,8 s | 12,2 s | 229 km/h | 23,7 m | 47,23 s | 54,61 s |
| Halvorsen Rattler | 4,5 s | 2,7 s | 12,3 s | 234 km/h | 29,2 m | 51,37 s | 67,62 s |
| Halvorsen Kingsnake | 4,9 s | 3,3 s | 13,2 s | 199 km/h | 31,1 m | 52,64 s | 69,42 s |
| Halvorsen Sidewinder | 4,3 s | 2,6 s | 12,1 s | 243 km/h | 27,8 m | 50,08 s | 65,75 s |
| Castellani Torre | 4,0 s | 2,4 s | 11,9 s | 239 km/h | 25,7 m | 49,10 s | — |
| Castellani Bastione | 3,8 s | 2,2 s | 11,3 s | 268 km/h | 24,4 m | 47,19 s | 71,61 s |
| Castellani Rocca | 3,6 s | 2,1 s | 11,1 s | 287 km/h | 23,4 m | 46,32 s | 66,22 s |
| Brava Jaguatirica | 5,2 s | 5,0 s | 14,0 s | 164 km/h | 25,6 m | 50,13 s | 57,07 s |
| Brava Onça | 4,5 s | 3,5 s | 12,9 s | 213 km/h | 25,6 m | 49,17 s | 60,85 s |
| Brava Maracajá | 7,1 s | 9,4 s | 15,9 s | 129 km/h | 33,1 m | 57,43 s | 46,33 s |
| Bridger Mesa | 5,8 s | 7,2 s | 14,7 s | 143 km/h | 38,3 m | 59,63 s | 46,15 s |
| Ricci Grillo | 18,6 s | — | 18,7 s | 104 km/h | 26,3 m | 58,02 s | 65,17 s |
| Ashcombe Wren | 4,1 s | 3,4 s | 12,9 s | 170 km/h | 22,4 m | 47,27 s | 61,56 s |
| Vernay Izoard | 4,8 s | 4,0 s | 13,4 s | 189 km/h | 24,9 m | 49,14 s | — |
| Hongxing Huashan | 7,1 s | 8,1 s | 15,5 s | 153 km/h | 27,5 m | 52,67 s | 58,92 s |
| Hongxing Kunlun | 12,2 s | — | 17,6 s | 113 km/h | 35,6 m | 62,08 s | 52,24 s |
| Hongxing Taishan | 5,9 s | 5,2 s | 14,5 s | 178 km/h | 32,3 m | 53,58 s | 71,96 s |
| Morikawa Kitsune | 4,7 s | 3,8 s | 13,3 s | 194 km/h | 23,4 m | 48,54 s | 60,36 s |
| Morikawa Ookami | 2,7 s | 2,5 s | 11,0 s | 224 km/h | 23,3 m | 46,14 s | — |
| Morikawa Taka | 4,2 s | 3,4 s | 12,7 s | 208 km/h | 23,2 m | 47,42 s | 62,32 s |

No trecho, que é cheio de curvas, os carros ágeis e de boa aderência (Steiner Granit, Castellani, Kaizen) andam na frente; os Halvorsen, mais rápidos na reta, perdem nas curvas e nas freadas. O Morikawa Ookami, de turbo e tração integral, faz o 0–100 mais rápido do jogo e anda na Estrada antiga junto com o Granit e o Rocca; no atalho, com pneu de rua, o piloto automático encalha (—). Os Hongxing ficam entre os mais lentos: o Kunlun tem a melhor aderência na terra do jogo, mas com 75 cv não passa de 113 km/h nem chega aos 120 km/h da retomada (—), e o Taishan, de pneu de rua e 2050 kg, sofre no atalho.

O mais leve é o Ricci Grillo (540 kg), que também é o mais lento (o Grillo não chega a 120 km/h, por isso não tem retomada de 60 a 120); o mais pesado, o Hongxing Taishan (2050 kg). O Ashcombe Wren, com 95 cv e 600 kg, anda na Estrada antiga junto com o Kaizen Hayate.

No Atalho de terra, de fábrica, mandam os carros de pneu misto (Maracajá, Mesa e Seriema, na casa dos 46 a 48 s); entre os de pneu de rua, os que andam melhor ficam na casa dos 55 a 58 s (Steiner Basalt, os Lucienne, de tração dianteira, o Brava Jaguatirica e o Montana Boiadeiro). Uma roda na grama muda o tempo em vários segundos, então nesse trecho os tempos variam mais de um carro para outro. Os esportivos de pneu de rua perdem muito, e alguns nem terminam com o piloto automático. É a diferença que os pneus de loja vão desfazer.

## Vetra (Brasil)

Hatches leves e baratos, fáceis de preparar. Marca do carro inicial.

![Vetra Sabiá](imagens/carros/vetra-sabia.png)

**Vetra Sabiá**, o carro do jogador: hatch de duas portas inspirado nos populares brasileiros dos anos 80 e 90. Faróis retangulares de lente prismática em aro cromado, juntas de porta, capô e tampa marcadas na lataria, borracha nos vidros, repetidor de seta no paralama e pneus Asfaltec.

![Vetra Carcará](imagens/carros/vetra-carcara.png)

**Vetra Carcará**, o sedã esportivo da Vetra: irmão do Sabiá, no espírito dos sedãs esportivos de duas portas do começo dos anos 90, derivados de hatches. Mesma frente e mesmas portas do hatch, com três volumes e porta-malas saliente. Mais baixo e mais leve que o Sabiá, com para-choques na cor do carro e defletor preto, faróis duplos, faróis de neblina, tomadas de ar no capô, paralamas alargados, saias laterais, friso com filete vermelho, painel traseiro fumê, escape duplo e rodas de liga de seis furos. As tomadas do capô têm moldura saliente e grelha de aletas no fundo, e os pneus são Asfaltec Sport.

![Vetra Seriema](imagens/carros/vetra-seriema.png)

**Vetra Seriema**, a picape compacta da Vetra: derivada do Sabiá, com a mesma frente, cabine simples, caçamba com VETRA estampado na tampa, santantônio preto, protetores de caçamba, para-barros e rodas de aço pretas. Os faróis personalizados do Sabiá servem nela. Tem a junta entre a cabine e a caçamba, ganchos de amarração cromados por dentro da caçamba e pneus mistos Caiçara.

## Montana Motores (Brasil)

Sedãs e cupês de tração traseira e motor grande, fortes na arrancada.

![Montana Tropeiro](imagens/carros/montana-tropeiro.png)

**Montana Tropeiro**, o carro do Dimas: cupê sem coluna dos anos 70, com capô longo de bossa e faixas pretas, teto de vinil, quatro faróis redondos com aro cromado na grade, para-choques cromados com garras, contorno cromado nas janelas, tampa do tanque redonda e pneus de letras brancas Asfaltec GT.

![Montana Boiadeiro](imagens/carros/montana-boiadeiro.png)

**Montana Boiadeiro**, a picape grande da Montana: tração traseira e V8, no espírito das picapes brasileiras do fim dos anos 70 e dos anos 80. Frente alta com grade cromada larga e um farol redondo de cada lado, capô comprido com nervura, cabine simples de para-brisa em pé, caçamba funda com MONTANA estampado na tampa, lanternas verticais nas colunas, para-choques cromados, retrovisores grandes, ganchos de amarração na caçamba e rodas de aço brancas com calota, com pneus Asfaltec Carga.

![Montana Capataz](imagens/carros/montana-capataz.png)

**Montana Capataz**, o sedã de frota da Montana: quatro portas e tração traseira dos anos 80, na versão simples que a polícia e os taxistas compram. Três volumes, faróis retangulares largos com a grade entre eles, para-choques cromados com faixa de borracha, lanternas que atravessam a traseira, antena no para-lama e rodas de aço com calotinha, com pneus Caiçara. Na garagem, a linha Aerofólio tem o **giroflex de polícia** (com POLÍCIA e faixa azul nas portas) e o **luminoso de táxi** (com faixa xadrez nas portas).

![Montana Vaqueano](imagens/carros/montana-vaqueano.png)

**Montana Vaqueano** (o vaqueano é o guia que conhece os caminhos do sertão), a perua grande de quatro portas de 1980, na versão de ambulância: a frente alta do Boiadeiro, com a grade cromada larga e um farol redondo de cada lado, seis cilindros e tração traseira, teto alto de fibra da coluna do meio para trás, vidros de trás jateados e duas portas atrás com degrau. Branca, com a faixa vermelha dos lados, AMBULÂNCIA no teto alto, na porta de trás e espelhado no capô (para quem vai na frente ler no retrovisor) e HOSPITAL DA ILHA na porta. Na frente do teto alto, dois domos vermelhos com a sirene no meio, e uma luz em cada canto de trás: **J** liga o giroflex, que pisca alternando ([caminhoes.md](caminhoes.md#as-viaturas)). É o carro mais alto da ilha e um dos mais pesados (1800 kg), de mola mole: anda bem na reta e inclina nas curvas. Entre-eixos de 2,90 m e roda de 0,35 m. Na linha Aerofólio, ganha o **quebra-mato** de tubo cromado com dois faróis de milha (+3% de arrasto) ou as **faixas de resgate** quadriculadas; nos faróis, **retangulares duplos** ou **amarelos**; nas lanternas, **blocos** ou **redondas**.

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

**Halvorsen Rattler**, o primeiro carro da Halvorsen: muscle car fastback de duas portas do fim dos anos 60, de V8 grande. Capô comprido com tomada de ar, grade preta de ponta a ponta com um farol redondo em cada canto, para-choques cromados finos, teto que desce inteiro até a traseira curta com aba integrada, tomada falsa no paralama traseiro, painel traseiro com três lanternas de cada lado, escape quádruplo e rodas de cinco raios com pneus largos de friso vermelho. Sai de fábrica laranja queimado. Na linha Aerofólio, ganha as **faixas de corrida** ou o **kit de arrancada** (blower saindo do capô).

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

## Bridger (EUA)

Jipes, picapes e utilitários de tração 4x4, fortes na terra e lentos e inclinados nas curvas do asfalto.

![Bridger Mesa](imagens/carros/bridger-mesa.png)

**Bridger Mesa**, o primeiro carro da Bridger: jipe americano de duas portas do começo dos anos 70, curto e quadrado, com tração 4x4. Grade de fendas verticais com BRIDGER em cima e um farol redondo em cada ponta, para-brisa em pé com moldura, capota de lona com janelas de plástico, meias portas com dobradiças à mostra, alargadores pretos, para-choques de aço com ganchos, estepe pendurado na traseira e rodas de aço brancas com pneus grandes de cravo. Sai de fábrica cáqui. Entre-eixos de 2,25 m e roda de 0,38 m. Na linha Aerofólio, ganha o **guincho com quebra-mato** ou o **rack de teto com quatro faróis de milha**, que acendem com os faróis.

## Ashcombe (Inglaterra)

Esportivos pequenos de fibra, feitos por uma fábrica pequena: levíssimos, ótimos de curva e de freio. A parte elétrica caprichosa depende do sistema de dano, que ainda não existe.

![Ashcombe Wren](imagens/carros/ashcombe-wren.png)

**Ashcombe Wren**, o primeiro carro da Ashcombe: roadster inglês de dois lugares dos anos 60, quase só chassi e motor. Corpo estreito com nariz de alumínio sem pintura, grade pequena de colmeia e o emblema amarelo, rodas de fora com braços de suspensão à mostra, paralamas de moto na frente e abaulados atrás, faróis em cuias cromadas sobre hastes, cockpit aberto com bancos de couro e volante de madeira, para-brisa baixinho, santantônio, escape lateral e estepe na traseira. Sai de fábrica verde inglês. Entre-eixos de 2,25 m, bitola de 1,32 m e roda de 0,30 m. Na linha Aerofólio, ganha a **capota de lona** ou o **kit de corrida** (número 3 nas laterais e tiras de couro no capô).

## Ricci (Itália)

Populares de motor pequeno, leves e baratos, que cabem em qualquer viela.

![Ricci Grillo](imagens/carros/ricci-grillo.png)

**Ricci Grillo**, o primeiro carro da Ricci: microcarro italiano de duas portas dos anos 60, minúsculo e arredondado, com dois cilindros a ar atrás. Frente lisa sem grade com o bigode cromado da marca, faróis redondos saltados, teto de lona enrolado, tampa do motor com venezianas, para-choques finos com garras e rodas pequeninhas com calota. Sai de fábrica azul de praia. Entre-eixos de 1,85 m, bitola de 1,12 m e roda de 0,28 m. Na linha Aerofólio, ganha a **tampa do motor entreaberta** ou o **bagageiro com mala**.

## Vernay (França)

Esportivos de rali, leves e de traseira nervosa, fortes na terra e no paralelepípedo.

![Vernay Izoard](imagens/carros/vernay-izoard.png)

**Vernay Izoard**, o primeiro carro da Vernay: hot hatch francês de três portas e tração dianteira do meio dos anos 80. Linhas retas, faróis retangulares finos com a grade estreita e o losango da marca, para-choques pretos com filete vermelho, saias e bordas de paralama pretas, aba no fim do teto, tampa traseira inclinada, lanternas largas e rodas de chapa furada. Sai de fábrica branco. Entre-eixos de 2,40 m e roda de 0,30 m. Na linha Aerofólio, ganha o **teto solar** basculado ou os **adesivos de rali** (faixas tricolores, número 12 nas portas e VERNAY no para-brisa).

## Hongxing (China)

"Estrela Vermelha": fábrica estatal de projetos antigos. Carros pesados, lentos e simples, duros de quebrar e de conserto barato. Os modelos têm nomes de montanhas chinesas.

![Hongxing Huashan](imagens/carros/hongxing-huashan.png)

**Hongxing Huashan**, o sedã popular da Hongxing: quatro portas e tração traseira dos anos 80, feito sobre um projeto europeu antigo. Três volumes quadrados, estreito e alto, com muito vidro e quebra-ventos nas portas da frente, dois faróis redondos de cada lado em moldura cromada, grade de barras com a estrela vermelha no meio, para-choques cromados finos com garras de borracha, piscas âmbar no para-choque, lanternas verticais nas quinas, frisos cromados, para-barros e calotas cromadas com a estrela. Sai de fábrica creme. Na linha Aerofólio, ganha o **kit de rali** (barra com quatro faróis no teto e o número 83 nas portas) ou o **bagageiro de feira** (caixa de papelão, galão e fardo de lona).

![Hongxing Kunlun](imagens/carros/hongxing-kunlun.png)

**Hongxing Kunlun**, o jipe 4x4 da Hongxing: militar, de quatro portas e tração integral, dos anos 70 e 80. Caixa alta e reta, capô plano, para-brisa quase em pé de duas folhas, capota de lona com janelas de plástico, grade de fendas com a estrela entre dois faróis redondos, abas largas nos para-lamas, para-choque de barra preta com ganchos vermelhos, estribos, estepe na tampa traseira, antena de rádio alta, chassi e eixos à mostra e pneus de cravos. Sai de fábrica verde-oliva. Na linha Aerofólio, ganha o **quebra-mato com guincho** ou o **kit de expedição** (snorkel, dois galões atrás e uma pá no capô).

![Hongxing Taishan](imagens/carros/hongxing-taishan.png)

**Hongxing Taishan**, a limusine oficial da Hongxing: quatro portas, anos 70, V8 e tração traseira. Enorme, alta e solene, com balanços longos, grade grande em leque com a estrela no alto, dois faróis redondos de cada lado, mascote com bandeirinha vermelha no capô, retrovisores nos para-lamas, para-choques cromados maciços com garras, friso cromado de ponta a ponta, cortinas creme nas janelas de trás, pequenas barbatanas com lanternas verticais "de palácio", escape duplo e calotas cromadas com pneus de faixa branca. Sai de fábrica preto. Na linha Aerofólio, ganha as **bandeirinhas** nos para-lamas ou os **alto-falantes de comitiva** com giroflex no teto.

## Morikawa (Japão)

O contraponto da Kaizen: engenharia ousada, com turbo, tração integral e motor girando alto. Forte no rali e na terra. Os modelos têm nomes de animais em japonês; o emblema é um M de três picos.

![Morikawa Kitsune](imagens/carros/morikawa-kitsune.png)

**Morikawa Kitsune**, o hatch esportivo da Morikawa: três portas e tração dianteira, fim dos anos 80, baixo e de giro alto. Capô curto e baixo, faróis finos e largos rentes à carroceria, fenda de grade com o emblema, cintura em cunha, teto longo que desce num vidro traseiro bem deitado até a aba integrada, a janelinha vertical na traseira entre a aba e as lanternas, para-choques e saias cinza-grafite, DOHC 16V nas portas e rodas de liga tipo turbina. Sai de fábrica vermelho. Na linha Aerofólio, ganha a **aba de teto** ou o **kit de pista** (splitter, gancho de reboque vermelho e MORIKAWA no para-brisa).

![Morikawa Ookami](imagens/carros/morikawa-ookami.png)

**Morikawa Ookami**, o sedã de rali da Morikawa: quatro portas, começo dos anos 90, na versão de homologação, com turbo e tração integral. Capô com a tomada do intercooler e duas saídas de ar, faróis retangulares largos, para-choque com a boca grande do intercooler e faróis de neblina, abas alargadas nos para-lamas, saias, asa alta de dois pés, para-barros de rali, escape grosso, TURBO 4WD na traseira e rodas douradas de cinco raios. O turbo é de série: a potência da ficha é com a pressão cheia, e ele leva 1 s para encher. Sai de fábrica azul-escuro. Na linha Aerofólio, ganha o **kit de rali** (quatro faróis na ponta do capô e tomada de ar no teto) ou a **pintura de equipe** (faixas brancas e vermelhas, o número 5 nas portas e MORIKAWA no para-brisa).

![Morikawa Taka](imagens/carros/morikawa-taka.png)

**Morikawa Taka**, o cupê de motor central da Morikawa: dois lugares, fim dos anos 80, pequeno, baixo e em cunha. Faróis escamoteáveis que sobem à noite (como os do Hayate), fenda com piscas e neblinas no para-choque, para-brisa deitado, tomada de ar preta no flanco atrás da porta, janelinha lateral traseira, tampa do motor com venezianas, aba integrada, painel traseiro preto de ponta a ponta com as lanternas, pintura em dois tons (prata em cima, grafite embaixo, com filete vermelho) e rodas de liga em malha. Sai de fábrica prata. Na linha Aerofólio, ganha o **teto T** (dois painéis de vidro fumê) ou a **asa de pista**.

## Caminhões

Os caminhões são `ModeloCarro` com `tipo` caminhão: a mesma garagem, a mesma tunagem (com o que serve num diesel, [caminhoes.md](caminhoes.md)) e o mesmo showroom. Ao contrário dos carros, são realistas: o centro de massa é alto, o freio motor segura a descida da serra, freiam longe e têm muitas marchas. A câmera se afasta e sobe para a carroceria não tapar a vista (e mais, com carreta). O Norrvik Älg, o Harlan Grizzly, o Eisenhardt Amboss e o Tetsuyama Kabuto têm quinta roda e puxam a cegonha Transilha, a primeira carreta ([caminhoes.md](caminhoes.md#carretas)). No mundo, cada modelo aparece conforme a frequência (`frequencia`): a Imbuia Peroba é muito comum, o Harlan Coyote e o Grizzly comuns, o Norrvik Älg e o Eisenhardt Amboss pouco comuns e o Tetsuyama Kame e o Kabuto raros; nos carros, os populares são muito comuns (Vetra Sabiá e Seriema, Kaizen Kumo, Lucienne Brise, Montana Capataz e Hongxing Kunlun), os esportivos caros pouco comuns (Steiner Granit e Marmor, os Halvorsen, Morikawa Taka e Ookami, Vernay Izoard e Brava Maracajá) e os Castellani, a Brava Onça e Jaguatirica, o Ashcombe Wren e o Hongxing Taishan raros; o resto é comum.

| Marca | Modelo | Ano | Massa | Potência | Vel. máx. | Tração | Aderência | Terra | Agilidade | Freios | Potencial |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Imbuia Diesel | Peroba | 1976 | 5400 kg | 145 cv | 90 km/h | traseira | 0,85 | 1,05 | 0,90 | 0,45 | 28 |
| Imbuia Diesel | Jatobá | 1978 | 8900 kg (21.900 kg cheio) | 215 cv | 80 km/h | traseira | 0,86 | 1,10 | 0,85 | 0,55 | 24 |
| Imbuia Diesel | Ingá | 1980 | 7400 kg (19.400 kg cheio) | 175 cv | 85 km/h | traseira | 0,86 | 1,02 | 0,86 | 0,48 | 25 |
| Harlan | Coyote | 1978 | 3600 kg | 120 cv | 110 km/h | traseira | 0,88 | 1,05 | 0,95 | 0,55 | 24 |
| Harlan | Grizzly | 1979 | 8600 kg | 430 cv (turbo) | 130 km/h | traseira | 0,88 | 1,00 | 0,70 | 0,35 | 26 |
| Harlan | Caribou | 1984 | 6400 kg (14.400 kg cheio) | 190 cv (turbo) | 105 km/h | traseira | 0,86 | 1,00 | 0,85 | 0,50 | 25 |
| Norrvik | Älg | 1981 | 7200 kg | 375 cv (turbo) | 120 km/h | traseira | 0,88 | 1,00 | 0,85 | 0,50 | 18 |
| Eisenhardt | Amboss | 1985 | 6800 kg | 330 cv (turbo) | 115 km/h | traseira | 0,88 | 1,00 | 0,92 | 0,62 | 12 |
| Eisenhardt | Löschtrog | 1983 | 8200 kg (12.200 kg cheio) | 190 cv (turbo) | 95 km/h | traseira | 0,86 | 1,00 | 0,90 | 0,55 | 14 |
| Tetsuyama | Kame | 1987 | 3300 kg | 100 cv | 105 km/h | traseira | 0,85 | 1,00 | 1,00 | 0,55 | 14 |
| Tetsuyama | Kabuto | 1989 | 6200 kg | 310 cv | 112 km/h | traseira | 0,88 | 1,00 | 1,00 | 0,58 | 22 |
| Tetsuyama | Raichō | 1988 | 3100 kg (6100 kg cheio) | 105 cv (turbo) | 110 km/h | traseira | 0,86 | 1,00 | 1,00 | 0,55 | 16 |

| Caminhão | 0–100 km/h | 400 m | Vel. alcançada | Frenagem até parar | Estrada antiga | Atalho de terra |
|---|---|---|---|---|---|---|
| Imbuia Peroba | — | 21,7 s | 90 km/h | 38,3 m (de 90) | 70,52 s | 74,59 s |
| Imbuia Jatobá (vazio) | — | 23,4 s | 80 km/h | 28,0 m (de 80) | 75,83 s | 71,50 s |
| Imbuia Angico (vazio) | — | 22,1 s | 90 km/h | 16,2 m (de 60) | 71,60 s | 76,01 s |
| Imbuia Ingá (vazio) | — | 22,7 s | 84 km/h | 29,1 m (de 84) | 72,63 s | 77,84 s |
| Harlan Coyote | 19,2 s | 19,6 s | 110 km/h | 44,1 m (de 100) | 64,27 s | 68,23 s |
| Harlan Grizzly | 10,4 s | 17,3 s | 130 km/h | 50,2 m (de 100) | 63,64 s | 69,22 s |
| Harlan Caribou (vazio) | 25,7 s | 20,4 s | 105 km/h | 42,4 m (de 100) | 67,50 s | 72,83 s |
| Norrvik Älg | 10,9 s | 17,6 s | 120 km/h | 48,7 m (de 100) | 63,70 s | 70,83 s |
| Eisenhardt Amboss | 12,2 s | 17,8 s | 115 km/h | 42,9 m (de 100) | 63,71 s | 68,68 s |
| Eisenhardt Löschtrog (vazio) | — | 22,0 s | 95 km/h | 37,5 m (de 95) | 70,75 s | 76,28 s |
| Tetsuyama Kame | 27,3 s | 20,3 s | 104 km/h | 43,3 m (de 100) | 66,99 s | 71,68 s |
| Tetsuyama Kabuto | 12,4 s | 17,8 s | 112 km/h | 48,5 m (de 100) | 63,00 s | 69,07 s |
| Tetsuyama Raichō (vazio) | 19,2 s | 19,5 s | 110 km/h | 46,7 m (de 100) | 66,39 s | 69,83 s |

Desde a etapa 8 dos caminhões, a força lateral dos pneus dos caminhões age mais baixo (0,25 m, contra 0,4 nos carros), e eles inclinam mais e podem tombar; o piloto automático respeita o tombamento nas curvas. Com a cegonha engatada, o Älg faz a Estrada antiga em 86,53 s vazia e em 89,63 s com quatro carros (sorteados entre todos os carros pela frequência, então o tempo muda quando entram carros novos ou muda a frequência de algum).

O Älg, com 375 cv e turbo de série (25% com a pressão cheia, enchendo em 1,5 s), é rápido em tudo sem ser o melhor em nada; o Grizzly, mais pesado e com mais motor, passa dele na reta e perde nas curvas, e é o que mais demora a parar; o Amboss é o que mais freia e o que mais segura a carreta no freio motor; o Kabuto, com o menor motor dos cavalos, é o que vira mais fechado (14,4 m de diâmetro, contra 23,6 do Älg) e o que retoma mais rápido, por não esperar turbo: é o mais rápido sozinho na Estrada antiga, mas perde fôlego com a cegonha cheia; o Coyote, leve e ágil, vem logo atrás nas curvas; o Kame, cara-chata de guincho, manobra fácil e não corre.

Preparada (bomba injetora e turbo esportivos da Sertão Diesel, admissão e escape esportivos da Fúria, defletor e carenagens da Vento Sul e freios da Ferradura, `testes/dados/peroba_preparada.tres`), a Peroba faz 66,55 s na Estrada antiga.

## Imbuia Diesel (Brasil)

Estatal do Paraná, a marca de caminhão mais comum da ilha: robusta, simples e barata, o caminhão das frotas. Os modelos têm nomes de árvores.

![Imbuia Peroba](imagens/carros/imbuia-peroba.png)

**Imbuia Peroba**, o primeiro caminhão: médio bicudo de dois eixos ("toco") dos anos 70, diesel de seis cilindros e dez marchas. Capô comprido com grade de barras verticais e IMBUIA no alto, para-lamas redondos separados do capô com um farol em cada, cabine alta de para-brisa dividido com três luzes de teto, retrovisores de braço, tanque ao lado do chassi, rodas de aço vermelhas com rodado duplo atrás (só visual: a física usa dois eixos), carroceria de madeira com fueiros e taipal alto, para-choque traseiro zebrado e para-barros. Sai de fábrica azul de frota. Entre-eixos de 4,40 m (2,40 m à frente do centro e 2,00 m atrás), meia bitola de 0,96 m e roda de 0,50 m. Na linha Aerofólio, ganha o **defletor de teto** (−4% de arrasto) ou a **lona amarrada** sobre a carroceria (−2%); nos faróis, **milha** ou **grade protetora**; nas lanternas, **redondas** ou **tripla**.

![Imbuia Jatobá](imagens/carros/imbuia-jatoba.png)

**Imbuia Jatobá**, o basculante pesado 6x4 do fim dos anos 70, de obra e de pedreira: cabine cara-chata curta e de cantos redondos, laranja com o teto, a pala, a cinta e o para-choque creme, friso em V, grade larga de barras em relevo com IMBUIA em cima, faróis redondos, pneus borrachudos e a caçamba de meia-cana (fundo redondo) com nervuras, degraus, ganchos de lona, proteção sobre a cabine e tampa pendurada em cima, com MANTENHA DISTÂNCIA. Parado, **K** ergue e desce a caçamba, com o pistão e a tampa ([caminhoes.md](caminhoes.md#caminhões-de-obra)). Leva até 13 t de terra, areia ou pedra, que carrega no pátio de obras. Entre-eixos de 4,00 m (até o meio dos dois eixos de trás) e roda de 0,53 m. Na linha Aerofólio, ganha o **kit de pedreira** (quebra-mato com dois faróis, tela na grade, giroflex e a bandeirola alta; +4% de arrasto) ou o **kit estradeiro** (lábio e saias entre os eixos com a faixa creme; −4%): defletor de teto não cabe, porque a proteção da caçamba passa por cima da cabine. Nos faróis, **retangulares duplos** ou **amarelos com grade**; nas lanternas, **redondas com grade** ou **blocos**.

![Imbuia Angico](imagens/carros/imbuia-angico.png)

**Imbuia Angico**, o poliguindaste 4x2 de 1982, sucessor quadrado do Peroba: capô largo numa peça só com os para-lamas, grade preta de barras em relevo com IMBUIA, faróis retangulares com o pisca na ponta, para-brisa inteiro com pala, alargadores e para-choque pretos, com faróis de milha, e três faixas dos anos 80 (marrom, laranja e amarela) sobre o bege. Atrás, assoalho de chapa xadrez, grade de proteção da cabine, de tubo, com giroflex, dois braços hidráulicos amarelos com correntes, as mangueiras de óleo e as sapatas. Parado, **K** pega ou larga a caçamba de entulho ([caminhoes.md](caminhoes.md#caminhões-de-obra)). Entre-eixos de 4,10 m e roda de 0,50 m. Na linha Aerofólio, ganha o **defletor de teto** (−4% de arrasto) ou o **kit de serviço** (barra de giroflex, faróis de trabalho virados para a caçamba, cones, caixas de ferramentas e para-choque zebrado; +3%); nos faróis, **quatro redondos** ou **amarelos**; nas lanternas, **redondas** ou **frisos cromados**.

![Imbuia Ingá](imagens/carros/imbuia-inga.png)

**Imbuia Ingá**, o caminhão-pipa trucado (6x2) de 1980, da família do Peroba: a mesma frente de capô comprido, grade de barras com IMBUIA e para-lamas redondos com um farol em cada, cabine de para-brisa dividido, branca com a faixa azul da frota. Atrás, o tanque oval de 12 mil litros sobre contrachassi e berços azuis, com cintas, a faixa ÁGUA NÃO POTÁVEL dos dois lados, boca de visita, passarela de grade e corrimão em cima e a escada atrás; do lado direito, o porta-mangote; do esquerdo, a bomba d'água. Embaixo da traseira, o registro de volante vermelho e a barra galvanizada com sete bicos em leque. Dos dois eixos de trás, só o da frente tem diferencial (o outro só carrega peso, e é visual: a física usa um eixo no meio dos dois). Enche na caixa d'água do pátio de obras, e **K** abre e fecha a barra, parado ou andando: o chão fica molhado e ele, mais leve ([caminhoes.md](caminhoes.md#o-pipa-e-os-refrigerados)). Entre-eixos de 4,55 m (até o meio dos dois eixos de trás) e roda de 0,50 m. Na linha Aerofólio, ganha o **kit estradeiro** (lábio, saias e abas atrás da cabine, −4% de arrasto) ou o **canhão d'água** com plataforma e guarda-corpo sobre o tanque (+3%); faróis duplos redondos ou amarelos de neblina, lanternas redondas cromadas ou em blocos.

## Harlan (EUA)

Americana montada no Brasil, de bicudos com motores grandes a gasolina e diesel. Comum na ilha. Os modelos têm nomes de bichos americanos.

![Harlan Coyote](imagens/carros/harlan-coyote.png)

**Harlan Coyote**, o caminhão leve ("três-quartos") da Harlan, do fim dos anos 70: frente larga e quadrada, inteiriça com os para-lamas, grade horizontal com HARLAN no meio e um farol redondo em cada ponta, capô baixo e chato, cabine simples de para-brisa largo, retrovisores altos de braço, para-choque cromado, rodas de aço brancas com rodado duplo atrás e carroceria de madeira. Sai de fábrica verde-garrafa. Entre-eixos de 3,60 m e roda de 0,42 m. Na linha Aerofólio, ganha o **defletor de teto** (−3% de arrasto) ou o **toldo de lona** alto em arcos (+3%).

![Harlan Grizzly](imagens/carros/harlan-grizzly.png)

**Harlan Grizzly**, o cavalo mecânico 6x4 da Harlan, do fim dos anos 70: nariz longo com radiador alto de moldura cromada, um urso de bronze em cima e HARLAN em creme sobre vermelho, para-lamas soltos de linha corrida, faróis redondos duplos em suportes, para-choque cromado alto, filtros de ar cromados ao lado do capô, cabine estreita de para-brisa dividido com pala, cinco luzes e buzinas no teto, leito separado, duas chaminés, tanques polidos e dois eixos atrás com rodado duplo (o segundo é só visual). Seis cilindros turbodiesel de 430 cv, com turbo de série (35%, enche em 2,2 s) e treze marchas. Sai de fábrica marrom, com faixas creme e laranja. Entre-eixos de 4,90 m (até o meio dos dois eixos de trás) e roda de 0,53 m. Na linha Aerofólio, ganha a **carenagem alta** (−5% de arrasto) ou o **kit comboio** (quebra-mato cromado, fileiras de luzes âmbar e antenas de rádio: +3%); nos faróis, **retangulares** ou **milha**; nas lanternas, **redondas** ou **aletas**.

![Harlan Caribou](imagens/carros/harlan-caribou.png)

**Harlan Caribou**, o baú refrigerado médio de 1984, toco 4x2 de nariz longo: capô de fibra numa peça só com os para-lamas, grade larga preta de barras cromadas com HARLAN em vermelho, quatro faróis retangulares em molduras cromadas, para-choque cromado, cabine simples de para-brisa dividido com pala, cinco luzes no teto, chaminé cromada, filtro de ar e tanque polido. Sai de fábrica vermelho, com as faixas creme. Atrás, o baú frigorífico branco alto, de cantoneiras de alumínio, a faixa azul-marinho com TRANSPORTE FRIGORÍFICO e o filete vermelho, a galhada do caribu na porta, a máquina de frio sobre o teto da cabine e duas portas de inox com varões. Leva dez paletes, até 8 t, que carrega de ré na doca do pátio de cargas: parado, **K** abre e fecha as portas ([caminhoes.md](caminhoes.md#o-pipa-e-os-refrigerados)). Seis cilindros com turbo de série e dez marchas. Vazio, os leves (Coyote e Raichō) arrancam mais; carregado, é o mais forte dos caminhões de entrega. Entre-eixos de 5,60 m e roda de 0,50 m. Na linha Aerofólio, ganha as **saias laterais** sob o baú (−4% de arrasto; o defletor de teto taparia a máquina de frio) ou o **kit comboio**, com quebra-mato cromado e luzes âmbar (+4%); quatro faróis redondos ou amarelos, lanternas redondas grandes ou em faixa cromada.

## Norrvik (Suécia)

A "rainha da estrada": cavalos mecânicos V8 de cabine confortável. Cara e pouco comum na ilha. Os modelos têm nomes de bichos nórdicos.

![Norrvik Älg](imagens/carros/norrvik-alg.png)

**Norrvik Älg** (*älg* é alce em sueco), o cavalo mecânico 4x2 do começo dos anos 80: capô comprido e quadrado com grade cromada alta e NORRVIK no alto, para-lamas largos, faróis retangulares no para-choque, cabine leito com pala de sol, luzes e buzinas a ar no teto, chaminé de escape cromada, filtro de ar, tanques dos dois lados, passarela e tanques de ar atrás da cabine, quinta roda sobre o eixo de trás, para-lamas de quarto e a barra de luzes no fim do chassi. V8 turbodiesel de 375 cv com turbo de série e dez marchas. Sai de fábrica vermelho. Entre-eixos de 4,65 m e roda de 0,53 m. Na linha Aerofólio, ganha o **defletor alto** (−5% de arrasto) ou o **kit do campeonato** (lábio, saias, aba no teto e o número 7 nas portas: 40 kg de pressão na frente e 20 atrás, +3% de arrasto). A colisão cobre o capô, a cabine e a frente do chassi; a traseira fica livre para a carreta encaixar na quinta roda.

## Eisenhardt (Alemanha)

Cara-chatas precisos, de freios e freio motor de referência. Cara e pouco comum na ilha. Os modelos têm nomes de ferramentas de forja.

![Eisenhardt Amboss](imagens/carros/eisenhardt-amboss.png)

**Eisenhardt Amboss** (*Amboss* é bigorna em alemão), o cavalo mecânico 4x2 de meados dos anos 80: cabine leito alta, reta e lisa sobre o eixo da frente, para-brisa de uma peça com pala escura, grade preta larga de lâminas em relevo com EISENHARDT, o emblema da bigorna num hexágono, para-choque de plástico cinza com faróis retangulares e degraus, defletores nos cantos, tomada de ar alta, mangueiras de ar coloridas em espiral atrás da cabine, tanque de alumínio de cantos redondos, silencioso do outro lado e para-lamas de plástico inteiros atrás. Seis cilindros turbodiesel de 330 cv, com turbo de série (20%, enche em 1 s) e dezesseis marchas. Sai de fábrica verde-petróleo, com duas faixas prateadas. Entre-eixos de 3,35 m e roda de 0,53 m. Na linha Aerofólio, ganha o **defletor alto** (−5% de arrasto) ou as **saias e extensores** (−4%); nos faróis, **projetores** ou **amarelos**; nas lanternas, **blocos** ou **redondas**.

![Eisenhardt Löschtrog](imagens/carros/eisenhardt-loschtrog.png)

**Eisenhardt Löschtrog** (a tina de água da forja, onde o ferreiro tempera o ferro; *löschen* também é apagar fogo), o auto bomba tanque 4x2 de 1983, o caminhão de bombeiros da ilha: cabine dupla cara-chata da guarnição, mais baixa que a do Amboss e da mesma família (grade preta de lâminas com EISENHARDT, faróis retangulares, defletores nos cantos), vermelha, com o para-choque e as faixas brancas, BOMBEIROS na frente e 193 nas portas. No teto da cabine, o giroflex com o luminoso BOMBEIROS no meio e as cornetas da sirene; atrás, a carroceria com o tanque de 4 mil litros por dentro, três armários de persiana de alumínio de cada lado, a escada, o carretel de mangueira e o canhão monitor de latão, virado para a frente por cima da cabine; na traseira, o painel da bomba e o estribo da guarnição. Enche na caixa d'água do pátio de obras, e **K** liga o canhão, parado ou andando: o jato cai uns 16 m à frente e molha o chão; **J** liga o giroflex ([caminhoes.md](caminhoes.md#as-viaturas)). Seis cilindros turbodiesel de 190 cv e oito marchas. Cheio, leva a água no alto e balança nas curvas. Entre-eixos de 4,15 m e roda de 0,50 m. Na linha Aerofólio, ganha a **torre de holofotes** de cena (+2% de arrasto) ou o **kit desfile**, com sino de bronze e frisos cromados (+1%); nos faróis, **redondos** ou **amarelos**; nas lanternas, **blocos** ou **redondas**.

## Tetsuyama (Japão)

Cara-chatas econômicos e confiáveis, importados e raros na ilha. Os modelos têm nomes de bichos japoneses.

![Tetsuyama Kame](imagens/carros/tetsuyama-kame.png)

**Tetsuyama Kame** (*kame* é tartaruga em japonês, que leva a casa nas costas), o caminhão leve de cabine avançada do fim dos anos 80, na versão de guincho de plataforma: cabine quadrada e alta sobre o eixo da frente, para-brisa grande e reto, faróis quadrados embaixo, painel com TETSUYAMA, para-choque preto e a plataforma amarela de chapa xadrez, com a ponta rebaixada, a cabeceira com o guincho, caixas de ferramentas e a asa de reboque embaixo. Sai de fábrica branco. Entre-eixos de 3,30 m e roda de 0,38 m. Na linha Aerofólio, ganha o **giroflex âmbar** (+2% de arrasto) ou o **defletor de teto** (−3%).

![Tetsuyama Kabuto](imagens/carros/tetsuyama-kabuto.png)

**Tetsuyama Kabuto** (*kabuto* é o besouro-rinoceronte, em japonês), o cavalo mecânico 4x2 do fim dos anos 80: cabine leito de cantos arredondados, janela da porta que desce para a frente e janelinha de segurança no pé dela, três luzes verdes no teto, pala cromada curva, cinta cromada na cintura, máscara cromada de barras em relevo com quatro faróis retangulares, TETSUYAMA e o chifre do besouro na frente, para-choque cromado alto, espelho de manobra num braço curvo, armação de tubos de aço com luzes, mangueiras de ar em espiral e escape vertical atrás da cabine, grades laterais de tubo, luzes âmbar ao longo do chassi e para-lamas de inox. V8 diesel aspirado de 310 cv e dez marchas. Sai de fábrica amarelo-ouro, com faixa branca e vermelha. Entre-eixos de 3,15 m e roda de 0,53 m. Na linha Aerofólio, ganha o **defletor de teto** (−5% de arrasto) ou o **kit dekotora**, o caminhão japonês enfeitado: para-choque de proa, viseira e painéis cromados, letreiro luminoso KABUTO no teto e fileiras de luzes coloridas que acendem com os faróis (+6%); nos faróis, **redondos** ou **amarelos**; nas lanternas, **fileira** ou **blocos**.

![Tetsuyama Raichō](imagens/carros/tetsuyama-raicho.png)

**Tetsuyama Raichō** (*raichō* é o lagópode dos Alpes japoneses, o pássaro que fica branco no inverno), o baú refrigerado pequeno de 1988, o caminhão de entrega da cidade: cabine avançada estreita, de cantos arredondados, azul-gelo, com o painel preto de TETSUYAMA entre os faróis retangulares, espelhos de ponta nos cantos e o para-choque preto. Atrás, o baú frigorífico branco de paredes grossas, com cantoneiras de alumínio, a faixa celeste, REFRIGERADO e um floco de neve em cada ponta, a máquina de frio em cima da cabine (a hélice gira) e duas portas de inox com varões. Leva quatro paletes, até 3 t, que carrega de ré na doca do pátio de cargas: parado, **K** abre e fecha as portas ([caminhoes.md](caminhoes.md#o-pipa-e-os-refrigerados)). Diesel de quatro cilindros com turbo de série e cinco marchas. Com 4,8 m, é o menor caminhão da ilha e o que vira mais fechado: 12,8 m de diâmetro a 20 km/h (o Kabuto, 14,4). Entre-eixos de 2,85 m e roda de 0,35 m. Na linha Aerofólio, ganha as **saias laterais** de fibra com a faixa azul (−3% de arrasto) ou o **quebra-mato** de tubo preto com dois faróis de milha (+3%); quatro faróis retangulares ou amarelos, lanternas em blocos ou redondas.

## Como os modelos são feitos

Todos seguem o estilo dos jogos de PS2: cerca de 3 mil triângulos, arestas chanfradas e detalhes (faróis, grade, lanternas, placa e rodas) em texturas pequenas. Os modelos (`assets/modelos/carros/<id>.glb`) são gerados por scripts do Blender, um por carro, em `ferramentas/blender/carros/gerar_<id>.py`. Para mudar alguma coisa, edite o script e rode de novo na raiz do projeto:

```sh
blender --background --python ferramentas/blender/carros/gerar_vetra_sabia.py
# com -- --previa, também renderiza imagens em ferramentas/blender/previa/<id>/
blender --background --python ferramentas/blender/carros/gerar_kaizen_hayate.py -- --previa
# todos os carros de uma vez
for s in ferramentas/blender/carros/gerar_*.py; do blender --background --python "$s"; done
```

Alguns scripts reaproveitam outros: a Seriema parte do Sabiá, o Boiadeiro e o Capataz do Tropeiro, e o Bastione, o Rocca, o Onça e o Taka usam o farol escamoteável do Hayate. O Kunlun e o Taishan usam a estrela desenhada no gerador do Huashan, e o Ookami e o Taka, o emblema da Morikawa do gerador do Kitsune (o Ookami também usa as abas de para-lama do Kunlun). As peças de estilo têm os seus geradores em `ferramentas/blender/pecas/` (ver [personalizacao.md](personalizacao.md)).

- Os caminhões usam também `ferramentas/blender/carros/caminhao.py` (rodas com rodado duplo atrás, só visual, e texturas de roda de aço, madeira, zebrado e lanterna). A prévia de um veículo alto mira mais para cima com `executar(..., alvo_z=…)`.
- `ferramentas/blender/comum.py` tem as peças comuns (texturas, carroceria extrudada, cabine e vidros, rodas, exportação). Um carro novo é um script novo que usa essas peças.
- Detalhes refinados (todos os carros e caminhões, refeitos assim em dezembro de 2026, passaram a uns 5 a 7 mil triângulos; os caminhões novos, refinados a partir de 18 de dezembro, vão a uns 10 a 15 mil): `Superficie(lataria)` lança raios contra a carroceria pronta e cola nela juntas de porta, capô e tampa (`friso_lateral`, `friso_topo`, `friso_traseiro`), tampas e repetidores (`placa_lateral`) e peças pequenas como maçanetas (`peca_lateral`), acompanhando chanfros e flancos inclinados em vez de ficarem soltos como caixas retas. `cabine_moldura_lateral` e `cabine_moldura_inclinada` põem a borracha em volta dos vidros, `aro_retangular` e `anel_redondo` fazem o aro de faróis, lanternas e grade (por dentro da máscara das peças personalizadas), `placa_lateral(..., legivel=True)` cola um letreiro que se lê dos dois lados e `roda(..., mat_flanco=…)` dá ao pneu o ombro arredondado e o flanco com letras (`tex_flanco`, brancas com `cor_letras`).
- As rodas seguem a geometria do `ModeloCarro` (grupo Rodas: `eixo_dianteiro`, `eixo_traseiro`, `meia_bitola` e `raio_roda`). O padrão, usado pelos 24 primeiros carros, é entre-eixos de 2,55 m (1,30 m à frente do centro e 1,25 m atrás), meia bitola de 0,82 m e roda de 0,33 m, os mesmos de `EIXO_DIANT`, `EIXO_TRAS` e `RAIO_RODA` em `comum.py`. Um carro fora do padrão chama `comum.geometria(eixo_diant=…, eixo_tras=…, raio_roda=…)` antes do `from comum import *` e repete os valores no `.tres`. Os aros personalizados crescem na proporção do raio.
- O jogo procura no modelo os nós `roda_de`, `roda_dd`, `roda_te` e `roda_td` (dianteira/traseira, esquerda/direita) e os põe na suspensão. O nó `lanternas` acende ao frear. Os nós opcionais `escamoteavel_e` e `escamoteavel_d` (faróis escamoteáveis, com a origem na dobradiça) giram 80° em X à noite.
- A cor do carro é aplicada ao material `pintura`, a partir da cor do `ModeloCarro` ou do `Piloto`.
- O `.glb` é ligado ao carro no `.tres` do modelo, em `veiculos/dados/modelos/`. Um modelo sem `.glb` é desenhado com caixas.
