# Island Heat

Jogo de corrida de rua numa ilha brasileira fictícia, feito na Godot. Este repositório traz o protótipo do primeiro trecho jogável e os documentos de planejamento.

- [Planejamento do jogo](docs/planejamento.md) (também em [.docx](docs/Island-Heat-planejamento.docx))
- [Plano de desenvolvimento e organização](docs/desenvolvimento.md): arquitetura, convenções e fases
- [Mapa da ilha](docs/mapa-ilha.png)
- [Área do primeiro trecho jogável](docs/trecho-jogavel.png)

![Mapa da ilha](docs/mapa-ilha.png)

## Protótipo do primeiro trecho jogável

Feito para a **Godot 4.7** (testado na 4.7.1), com o renderizador Forward+ e a física **Jolt**.

### Como abrir

1. Abra a Godot 4.7, clique em **Importar** e escolha o arquivo `project.godot` desta pasta.
2. Aperte **F5** para jogar.

### Menu inicial e showroom

O jogo abre no **menu inicial**, com o seu carro (o último escolhido na garagem) girando num palco ao fundo:

- **Iniciar** leva ao trecho, na garagem.
- **Showroom** mostra os 24 carros como saem de fábrica, um de cada vez, com marca, massa, preparação, cor e descrição. Setas para os lados trocam de carro, para cima e para baixo pulam de marca, N alterna dia e noite (à noite os faróis escamoteáveis abrem), arrastar com o mouse gira a câmera, a roda aproxima e Esc volta ao menu. Os botões na tela fazem o mesmo.
- **Sair** fecha o jogo.

Teclado, controle (direcional e A) e mouse funcionam no menu.

### O que tem no trecho

O trecho fica na borda sudeste da capital, em blocos simples (graybox):

- **Garagem**, no fim de uma rua de bairro, com prédios e postes.
- **Rodovia da serra** em viaduto. As ruas passam por baixo, sem acesso a ela.
- **Trevo**: a avenida ao norte da garagem segue para leste até uma alça que sobe para a rodovia. Pelas regras da ilha, só avenidas têm acesso às rodovias. A rodovia ainda termina em barreiras nas duas pontas.
- **Posto do trevo**, ao lado da alça: cobertura, bombas e loja. À noite é o ponto de encontro.
- **Estrada antiga** (asfalto): segue em frente pela rua da garagem, passa sob a rodovia e sobe a serra em curvas, com um cotovelo fechado perto do fim.
- **Atalho de terra**: desce pela avenida ao sul, vira terra, passa sob a rodovia e sobe por um caminho mais direto.
- **Mirante**: o ponto de chegada das duas rotas.

O **sprint** começa quando o carro sai da garagem e termina no mirante. O jogo registra o melhor tempo de cada combinação de rota e preparação.

**Relógio:** a hora anda sozinha (um dia do jogo dura 24 minutos) e muda o céu, o sol, a lua e os postes. A sessão começa às 18h30. Parado na garagem, H passa uma hora.

**Encontro e rival:** entre 19h e 2h, o pessoal se encontra no posto do trevo. Lá está o Dimas, encostado num Montana Tropeiro azul. Pare perto dele e aperte E: ele desafia você e passa a esperar na sua garagem. Daí em diante ele larga ao seu lado e vai sempre pela Estrada antiga, chegando ao mirante em cerca de 60 s; para ganhar dele é preciso escolher bem a rota e a preparação. O desafio fica salvo. O painel de chegada mostra a colocação. Os carros batem uns nos outros.

### Controles

| Ação | Teclado | Controle |
|---|---|---|
| Acelerar / frear e ré | W / S ou setas | RT / LT |
| Direção | A / D ou setas | Analógico esquerdo |
| Freio de mão | Espaço | A |
| Garagem: carro, pintura, peças e preparação (parado na garagem) | M | Start |
| Trocar preparação (parado na garagem) | T | X |
| Reposicionar na estrada | R | Y |
| Voltar à garagem | G | Back |
| Trocar câmera | C | RB |
| Acender / apagar faróis | L | Direcional para cima |
| Falar (parado num encontro) | E | B |
| Esperar uma hora (parado na garagem) | H | LB |

**Faróis:** L / direcional para cima liga e desliga as luzes e abre/fecha os faróis escamoteáveis. Antes do primeiro toque, acompanham o horário do jogo; depois, a escolha manual permanece nesta sessão, inclusive ao trocar carro ou peças. As luzes de freio continuam funcionando ao frear.

**Câmeras:** C / RB alterna entre perseguição, interna, frontal (olhando a dianteira), capô junto ao para-brisa e livre. Na livre, W/S/A/D ou setas / analógico esquerdo movem a câmera; Espaço e Shift / RT e LT sobem e descem. Arraste com o botão direito do mouse / use o analógico direito para olhar. O carro fica sem comandos de direção e aceleração até sair da câmera livre; a simulação continua.

**Garagem:** parado na vaga, aperte M para abrir o menu. Setas para cima e para baixo escolhem a linha (Carro, Pintura, Aerofólio, Aros, Faróis, Lanternas, Preparação), e setas para os lados mudam o valor na hora, com a câmera girando em volta do carro. Enter ou Esc saem. Os 24 carros estão livres por enquanto. Cada carro guarda a sua pintura (paleta de 15 cores de época ou a de fábrica) e as suas peças, e o carro escolhido fica salvo.

**Peças de estilo** (só aparência): dois aerofólios, dois conjuntos de faróis e dois de lanternas para cada carro (a Seriema usa os faróis do Sabiá), e quatro aros que servem em todos. Cada peça é um `PecaVisual` em `veiculos/dados/pecas_visuais/<categoria>/`, apontando para o `.glb` em `assets/modelos/personalizacao/`; uma peça nova é um `.tres` novo. A montagem de cada categoria segue `docs/aros-personalizados.md`, `docs/farois-personalizados.md` e `docs/lanternas-personalizadas.md`.

**Freio e ré:** segurando S em movimento, o carro freia até parar. Se você continuar segurando, a ré engata 1 segundo depois. Se soltar e apertar S de novo com o carro parado, a ré engata na hora. W andando de ré freia antes de ir para a frente. O tempo de espera fica em `ATRASO_RE`, no `veiculos/carro/carro.gd`.

### Preparações

| | Asfalto | Terra |
|---|---|---|
| Suspensão | Baixa e firme | Alta e macia |
| Pneu | De rua | Misto |
| Marchas | Longas, 195 km/h | Curtas, 165 km/h |
| Tração | Traseira | 65% traseira / 35% dianteira |

Elas ficam em `veiculos/dados/preparacoes/*.tres`. Dá para editar no Inspetor da Godot ou criar novas, como uma para drift ou uma do Halvorsen: basta salvar um novo `.tres` nessa pasta, e ele entra no ciclo da tecla T em ordem alfabética.

### Os carros

![Vetra Sabiá](docs/vetra-sabia.png)

**Vetra Sabiá**, o carro do jogador: hatch de duas portas inspirado nos populares brasileiros dos anos 80 e 90.

![Montana Tropeiro](docs/montana-tropeiro.png)

**Montana Tropeiro**, o carro do Dimas: cupê sem coluna dos anos 70, com capô longo de bossa e faixas pretas, teto de vinil, quatro faróis redondos na grade e para-choques cromados.

![Kaizen Hayate](docs/kaizen-hayate.png)

**Kaizen Hayate**, o esportivo japonês da serra, estacionado no encontro: cupê de 3 portas dos anos 80, com nariz em cunha, pintura em dois tons (branco em cima, preto embaixo), vidro traseiro longo, aerofólio e rodas de 8 raios. Os **faróis escamoteáveis** sobem quando os postes acendem (das 18h15 às 6h15) e descem de manhã.

![Vetra Carcará](docs/vetra-carcara.png)

**Vetra Carcará**, o sedã esportivo da Vetra: irmão do Sabiá, no espírito dos sedãs esportivos de duas portas do começo dos anos 90, derivados de hatches. Mesma frente e mesmas portas do hatch, com três volumes e porta-malas saliente. Mais baixo e mais leve que o Sabiá, com para-choques na cor do carro e defletor preto, faróis duplos, faróis de neblina, tomadas de ar no capô, paralamas alargados, saias laterais, friso com filete vermelho, painel traseiro fumê, escape duplo e rodas de liga de seis furos.

![Vetra Seriema](docs/vetra-seriema.png)

**Vetra Seriema**, a picape compacta da Vetra: derivada do Sabiá, com a mesma frente, cabine simples, caçamba com VETRA estampado na tampa, santantônio preto, protetores de caçamba, para-barros e rodas de aço pretas. Os faróis personalizados do Sabiá servem nela.

![Montana Boiadeiro](docs/montana-boiadeiro.png)

**Montana Boiadeiro**, a picape grande da Montana: tração traseira e V8, no espírito das picapes brasileiras do fim dos anos 70 e dos anos 80. Frente alta com grade cromada larga e um farol redondo de cada lado, capô comprido com nervura, cabine simples de para-brisa em pé, caçamba funda com MONTANA estampado na tampa, lanternas verticais nas colunas, para-choques cromados, retrovisores grandes e rodas de aço brancas com calota.

![Montana Capataz](docs/montana-capataz.png)

**Montana Capataz**, o sedã de frota da Montana: quatro portas e tração traseira dos anos 80, na versão simples que a polícia e os taxistas compram. Três volumes, faróis retangulares largos com a grade entre eles, para-choques cromados com faixa de borracha, lanternas que atravessam a traseira, antena no para-lama e rodas de aço com calotinha. Na garagem, a linha Aerofólio tem o **giroflex de polícia** (com POLÍCIA e faixa azul nas portas) e o **luminoso de táxi** (com faixa xadrez nas portas).

![Kaizen Arashi](docs/kaizen-arashi.png)

**Kaizen Arashi**, o roadster da Kaizen: conversível japonês de dois lugares e tração traseira do começo dos anos 90. Nariz baixo e arredondado com faróis fixos finos e boca oval, para-brisa com moldura preta, cockpit aberto com bancos, painel e volante, capota de lona recolhida, lanternas horizontais com KAIZEN no meio, escape duplo e rodas de liga de sete raios. Na linha Aerofólio, ganha um **hardtop** na cor do carro ou uma **aba de porta-malas**.

![Kaizen Kumo](docs/kaizen-kumo.png)

**Kaizen Kumo**, a van kei da Kaizen: furgãozinho japonês dos anos 90 de cabine avançada, com frente curta e quase reta, para-brisa grande, caixa alta e estreita, porta corrediça com trilho aparente, janelas em toda a lateral, lanternas verticais nas quinas e rodas de aço brancas. Na linha Aerofólio, ganha um **bagageiro com malas e escada** ou o **kit de entregas** (caixa no teto e faixa laranja com ENTREGAS nas laterais).

![Lucienne Brise](docs/lucienne-brise.png)

**Lucienne Brise**, o primeiro carro da Lucienne: compacto popular francês dos anos 70, de teto alto e muita área de vidro. Dois faróis redondos grandes com a grade fina entre eles, para-choques cromados finos com garras, tampa traseira quase em pé, lanternas verticais pequenas, frisos cromados e rodas de aço com calota inteira. Na linha Aerofólio, ganha um **teto solar de lona** ou um **bagageiro cromado com mala**; nos faróis, os **amarelos** à francesa.

![Lucienne Velours](docs/lucienne-velours.png)

**Lucienne Velours**, o sedã médio da Lucienne: quatro portas, anos 90, feito para o conforto. Linhas arredondadas com a cintura subindo em cunha para trás, nariz baixo com faróis finos e largos e grade estreita, para-choques na cor do carro com faixa cinza de proteção, lanternas largas com LUCIENNE entre elas e calotas de plástico. Na linha Aerofólio, ganha um **teto solar de vidro** ou uma **aba de porta-malas**.

![Lucienne Escapade](docs/lucienne-escapade.png)

**Lucienne Escapade**, a perua da Lucienne: break francesa dos anos 80, comprida e prática, com quatro portas, teto longo com barras de bagageiro de fábrica, tampa traseira quase em pé, faróis retangulares com a grade de barras entre eles, para-choques e faixas laterais de plástico preto, lanternas verticais nas colunas e calotas com furinhos. Na linha Aerofólio, leva **duas bicicletas** ou uma **caixa de teto** sobre as barras.

![Steiner Granit](docs/steiner-granit.png)

**Steiner Granit**, o primeiro carro da Steiner: sedã alemão de quatro portas do fim dos anos 80, na versão de homologação para o campeonato de turismo. Linhas retas e firmes, paralamas quadrados alargados na cor do carro, defletor dianteiro fundo com faróis de neblina, faróis duplos retangulares com a grade de lâminas e o emblema redondo, saias, aba de porta-malas, lanternas fumê com STEINER no meio e rodas de raios cruzados. Na linha Aerofólio, ganha a **asa de campeonato** ou o **kit de corrida** (número 23 nas portas, faixas tricolores e STEINER no para-brisa).

![Steiner Marmor](docs/steiner-marmor.png)

**Steiner Marmor**, o cupê GT da Steiner: duas portas, fim dos anos 70, comprido e de motor dianteiro. Capô longo com nariz de tubarão, quatro faróis redondos com a grade cromada no meio, para-choques cromados com friso de borracha, janelas sem coluna com molduras cromadas, friso cromado na lateral, lanternas largas com STEINER entre elas, escape duplo e rodas de raios finos polidos. Sai de fábrica vinho metálico. Na linha Aerofólio, ganha o **teto de vinil** ou o **kit esportivo** (aba de borracha no porta-malas e defletor dianteiro).

![Steiner Basalt](docs/steiner-basalt.png)

**Steiner Basalt**, a perua executiva da Steiner: quatro portas, começo dos anos 90, rápida e discreta, um sleeper de luxo. Linhas lisas e retas, faróis largos de lente única com a grade estreita de moldura cromada, para-choques na cor do carro com a parte de baixo e o revestimento das portas em cinza, colunas pretas, barras de teto, tampa traseira quase em pé, lanternas largas, escape duplo discreto e rodas de disco com furos. Sai de fábrica antracite. Na linha Aerofólio, ganha a **aba de teto** ou o **kit aerodinâmico** (saias na cor do carro e lábios pretos na frente e atrás).

![Halvorsen Rattler](docs/halvorsen-rattler.png)

**Halvorsen Rattler**, o primeiro carro da Halvorsen: muscle car fastback de duas portas do fim dos anos 60, de V8 grande. Capô comprido com tomada de ar, grade preta de ponta a ponta com um farol redondo em cada canto, para-choques cromados finos, teto que desce inteiro até a traseira curta com aba integrada, tomada falsa no paralama traseiro, painel traseiro com três lanternas de cada lado, escape quádruplo e rodas de cinco raios com pneus largos de letras brancas. Sai de fábrica laranja queimado. Na linha Aerofólio, ganha as **faixas de corrida** ou o **kit de arrancada** (blower saindo do capô).

![Halvorsen Kingsnake](docs/halvorsen-kingsnake.png)

**Halvorsen Kingsnake**, o cupê de luxo da Halvorsen: duas portas, meio dos anos 70, enorme e pesado, um "barco". Capô longo e plano com mascote, grade cromada alta em cascata, dois faróis quadrados de cada lado, para-choques cromados grossos com protetores de borracha, teto landau de vinil com janelinha de ópera, saias nas rodas de trás, frisos cromados, lanternas largas e calotas raiadas com pneus de faixa branca. Sai de fábrica champanhe. Na linha Aerofólio, ganha o **estepe continental** ou os **chifres texanos** no capô.

![Halvorsen Sidewinder](docs/halvorsen-sidewinder.png)

**Halvorsen Sidewinder**, o muscle hatch da Halvorsen: três portas, fim dos anos 80, baixo e em cunha. Nariz fino com faróis estreitos, capô com bossa, para-brisa bem deitado, teto T com dois painéis de vidro escuro, vidro traseiro grande até a tampa curta com aba integrada, saias e defletor pretos, lanternas em faixa de ponta a ponta com o nome no meio, escape quádruplo e rodas de cinco raios fundos com pneus largos. Sai de fábrica azul-elétrico. Na linha Aerofólio, ganha a **asa alta** ou as **faixas laterais** em três cores.

![Castellani Torre](docs/castellani-torre.png)

**Castellani Torre**, o primeiro carro da Castellani: GT italiano de duas portas do começo dos anos 60, com V12 na frente. Nariz baixo e afinado, faróis redondos em nichos com moldura cromada, grade oval de colmeia com o escudo da marca, capô longo com tomada de ar, três saídas de ar atrás da roda dianteira, cabine pequena e recuada, fastback curto até a traseira cortada com aba integrada, lanternas redondas, para-choquinhos cromados, escape quádruplo e rodas raiadas com porca central. Sai de fábrica vermelho de corrida. Na linha Aerofólio, ganha o **número de corrida** (o 7 nas portas e no capô) ou o **bagageiro de viagem** com mala de couro.

![Castellani Bastione](docs/castellani-bastione.png)

**Castellani Bastione**, o supercarro em cunha da Castellani: duas portas, meio dos anos 70, V12 central. Baixíssimo e anguloso, com faróis escamoteáveis que sobem à noite (como os do Hayate), para-brisa quase deitado, tomada NACA na porta, entradas de ar com aletas atrás das portas, tomadas elevadas sobre os ombros, tampa do motor com venezianas, grade preta entre as lanternas, escape quádruplo e rodas de cinco furos com pneus largos. Sai de fábrica amarelo. Na linha Aerofólio, ganha a **asa em V** ou os **paralamas alargados** com lábio dianteiro.

![Castellani Rocca](docs/castellani-rocca.png)

**Castellani Rocca**, o supercarro de motor central da Castellani: duas portas, fim dos anos 80, V12 central. Largo e chato, mais largo atrás, com faróis escamoteáveis que sobem à noite (como os do Hayate), fenda de grade e faróis de neblina no para-choque, retrovisor alto só do lado do motorista, entradas de ar enormes nas laterais cortadas por cinco aletas na cor do carro, tampa do motor com venezianas, grade preta sobre as lanternas redondas, escape duplo e rodas de cinco raios com pneus largos. Sai de fábrica branco. Na linha Aerofólio, ganha a **asa baixa** ou o **kit de competição** (splitter, saias, difusor e gancho de reboque).

![Brava Jaguatirica](docs/brava-jaguatirica.png)

**Brava Jaguatirica**, o primeiro carro da Brava: fora-de-série brasileiro do começo dos anos 70, com carroceria de fibra feita à mão sobre mecânica de carro popular e motor a ar atrás. Pequeno, baixíssimo e mais estreito que a bitola, com frente lisa (sem grade), faróis redondos nos cantos, para-choques cromados finos, fastback curto, tomadas de ar atrás das portas, tampa do motor com venezianas, grade de arrefecimento com BRAVA entre as lanternas, escape duplo no meio e rodas de quatro furos. Sai de fábrica verde. Na linha Aerofólio, ganha as **faixas GT** ou o **kit esporte** (aba na tampa do motor e defletor).

![Brava Onça](docs/brava-onca.png)

**Brava Onça**, o esportivo de luxo da Brava: fora-de-série do meio dos anos 80, em cunha, com seis cilindros de sedã grande na frente. Capô comprido com bossa, faróis escamoteáveis que sobem à noite (como os do Hayate), grade preta larga com o emblema dourado, para-choques na cor do carro com friso de borracha e faróis de neblina, teto solar de vidro fumê, filete dourado na lateral, lanternas largas com BRAVA dourado entre elas e rodas douradas de aletas. Sai de fábrica preto. Na linha Aerofólio, ganha a **persiana traseira** ou o **kit turbo** (aba, lábio e TURBO dourado nas portas).

![Brava Maracajá](docs/brava-maracaja.png)

**Brava Maracajá**, o buggy de praia da Brava: fibra, fim dos anos 70, sobre mecânica de carro popular com o motor a ar atrás, à mostra. Banheira aberta sem portas nem teto, nariz curto com faróis redondos, paralamas altos sobre as rodas, para-brisa baixo com moldura, santantônio, bancos concha, volante, motor com filtro de ar e escapamentos, lanternas redondas e rodas brancas com o pneu largo do Tropeiro. Sai de fábrica verde-água. Na linha Aerofólio, ganha a **capota de lona** ou a **prancha de surfe com estepe**.

Todos seguem o estilo dos jogos de PS2: cerca de 3 mil triângulos, arestas chanfradas e detalhes (faróis, grade, lanternas, placa e rodas) em texturas pequenas. Os modelos (`assets/modelos/carros/*.glb`) são gerados por scripts do Blender. Para mudar alguma coisa, edite o script e rode de novo:

```
blender --background --python ferramentas/blender/gerar_vetra_sabia.py
blender --background --python ferramentas/blender/gerar_vetra_carcara.py
blender --background --python ferramentas/blender/gerar_vetra_seriema.py
blender --background --python ferramentas/blender/gerar_montana_tropeiro.py
blender --background --python ferramentas/blender/gerar_montana_boiadeiro.py
blender --background --python ferramentas/blender/gerar_montana_capataz.py
blender --background --python ferramentas/blender/gerar_kaizen_arashi.py
blender --background --python ferramentas/blender/gerar_kaizen_kumo.py
blender --background --python ferramentas/blender/gerar_lucienne_brise.py
blender --background --python ferramentas/blender/gerar_lucienne_velours.py
blender --background --python ferramentas/blender/gerar_lucienne_escapade.py
blender --background --python ferramentas/blender/gerar_steiner_granit.py
blender --background --python ferramentas/blender/gerar_steiner_marmor.py
blender --background --python ferramentas/blender/gerar_steiner_basalt.py
blender --background --python ferramentas/blender/gerar_halvorsen_rattler.py
blender --background --python ferramentas/blender/gerar_halvorsen_kingsnake.py
blender --background --python ferramentas/blender/gerar_halvorsen_sidewinder.py
blender --background --python ferramentas/blender/gerar_castellani_torre.py
blender --background --python ferramentas/blender/gerar_castellani_bastione.py
blender --background --python ferramentas/blender/gerar_castellani_rocca.py
blender --background --python ferramentas/blender/gerar_brava_jaguatirica.py
blender --background --python ferramentas/blender/gerar_brava_onca.py
blender --background --python ferramentas/blender/gerar_brava_maracaja.py
blender --background --python ferramentas/blender/gerar_kaizen_hayate.py -- --previa   # também renderiza imagens em ferramentas/blender/previa/
```

- `ferramentas/blender/comum.py` tem as peças comuns (texturas, carroceria extrudada, cabine e vidros, rodas, exportação). Um carro novo é um script novo que usa essas peças.
- As medidas seguem a física de `veiculos/carro/carro.gd`: entre-eixos de 2,55 m e roda de 0,33 m, iguais para todos os carros por enquanto. Se mudar `POSICOES` ou `RAIO_RODA`, ajuste `EIXO_DIANT`, `EIXO_TRAS` e `RAIO_RODA` em `comum.py`.
- O jogo procura no modelo os nós `roda_de`, `roda_dd`, `roda_te` e `roda_td` (dianteira/traseira, esquerda/direita) e os põe na suspensão. O nó `lanternas` acende ao frear. Os nós opcionais `escamoteavel_e` e `escamoteavel_d` (faróis escamoteáveis, com a origem na dobradiça) giram 80° em X à noite.
- A cor do carro é aplicada ao material `pintura`, a partir da cor do `ModeloCarro` ou do `Piloto`.
- O `.glb` é ligado ao carro no `.tres` do modelo, em `veiculos/dados/modelos/`. Um modelo sem `.glb` é desenhado com caixas.

### Estrutura

O código é dividido por sistema. Cada pasta tem um dono e conversa com as outras por sinais e dados; a arquitetura completa está no [plano de desenvolvimento](docs/desenvolvimento.md).

```
main.tscn / main.gd           monta a sessão e liga os sistemas
core/                         autoloads: Controles, Eventos (sinais globais), Salvamento, Relogio
veiculos/carro/               física do carro, visual, comando do piloto, resgate
veiculos/controladores/       quem dirige: jogador (teclado/controle) e IA
veiculos/dados/               ModeloCarro, Preparacao, Personalizacao, PaletaPintura, PecaVisual e os .tres
garagem/                      GaragemJogador: carro em uso e personalização de cada carro (salvas)
mundo/                        pisos, ciclo de dia e noite e trechos (sudeste_capital: graybox gerado em código)
corridas/                     gerenciador, checkpoints, recordes e eventos/*.tres
pilotos/                      Piloto e elenco/*.tres (rivais)
encontros/                    Encontro, PontoEncontro e dados/*.tres
camera/                       câmera de perseguição
ui/                           menu inicial, showroom, palco de vitrine, HUD, painel de resultado e menu da garagem
testes/                       piloto automático, rival, garagem, menu e showroom, trevo, fluxo da corrida e ferramentas
assets/modelos/carros/        modelos 3D dos carros (.glb) e suas texturas
ferramentas/blender/          scripts do Blender que geram os modelos (fora do projeto Godot)
```

**Como ajustar o trecho:** as rotas são listas de pontos `Vector3(x, altura, z)` em `mundo/trechos/sudeste_capital/gerador.gd` (`ROTA_ASFALTO` e `ROTA_TERRA`). Mude os pontos e rode de novo. O terreno se adapta sozinho às estradas.

**Como ajustar a prova:** largada, chegada, rotas e mensagens ficam em `corridas/eventos/sprint_garagem_mirante.tres`, apontando para marcadores do trecho (`garagem`, `mirante`, `meio_estrada_antiga`, `meio_atalho_terra`).

**Pisos:** cada estrada é um `StaticBody3D` com o metadado `piso` (constantes em `mundo/pisos.gd`: `asfalto`, `terra`, `grama` ou `paralelepipedo`). O carro lê esse metadado em cada roda. Para o paralelepípedo da vila da serra, basta criar uma estrada com `piso = Pisos.PARALELEPIPEDO`.

**Encontros** são dados (`encontros/dados/*.tres`, recurso `Encontro`): marcador do trecho, horário, desafiante, carros figurantes e falas.

**Recordes e progresso** ficam salvos em `user://save.json` (no Windows, `%APPDATA%\Godot\app_userdata\Island Heat - Prototipo\`).

### Carros e pilotos

Os carros são dados (`veiculos/dados/modelos/*.tres`, recurso `ModeloCarro`): nome, marca, massa, preparação de fábrica, cor, colisão e, se houver, o modelo 3D. Por enquanto há 24:

| Modelo | Massa | Modelo 3D |
|---|---|---|
| Vetra Sabiá | 1150 kg | sim |
| Montana Tropeiro | 1380 kg | sim |
| Kaizen Hayate | 1040 kg | sim |
| Vetra Carcará | 1110 kg | sim |
| Vetra Seriema | 1080 kg | sim |
| Montana Boiadeiro | 1650 kg | sim |
| Montana Capataz | 1420 kg | sim |
| Kaizen Arashi | 980 kg | sim |
| Kaizen Kumo | 990 kg | sim |
| Lucienne Brise | 850 kg | sim |
| Lucienne Velours | 1250 kg | sim |
| Lucienne Escapade | 1220 kg | sim |
| Steiner Granit | 1300 kg | sim |
| Steiner Marmor | 1480 kg | sim |
| Steiner Basalt | 1560 kg | sim |
| Halvorsen Rattler | 1520 kg | sim |
| Halvorsen Kingsnake | 1820 kg | sim |
| Halvorsen Sidewinder | 1440 kg | sim |
| Castellani Torre | 1150 kg | sim |
| Castellani Bastione | 1290 kg | sim |
| Castellani Rocca | 1420 kg | sim |
| Brava Jaguatirica | 780 kg | sim |
| Brava Onça | 1250 kg | sim |
| Brava Maracajá | 650 kg | sim |

Os rivais ficam em `pilotos/elenco/*.tres` (recurso `Piloto`): carro, preparação, cor, rota preferida e `ritmo`. O ritmo deixa a IA mais lenta: 1,0 é o piloto automático dos testes e 0,6 é o do Dimas.

### Tempos medidos pelo piloto automático

| Rota | Prep. asfalto | Prep. terra |
|---|---|---|
| Estrada antiga | **50,08 s** | 56,85 s |
| Atalho de terra | 66,38 s | **46,84 s** |

Medidos com o Jolt e a colisão do Vetra Sabiá.

Cada preparação vence na sua rota, e a melhor rota depende da preparação, que é o que o protótipo quer testar. Um jogador humano deve levar entre 1 e 1,5 minuto.

### Testes

Para rodar todos os testes (piloto automático nas quatro combinações, corrida com o rival, garagem, menu e showroom, trevo, fluxo da corrida com o encontro, e freio e ré) e comparar com os tempos de referência:

```
GODOT=/caminho/para/godot testes/rodar_todos.sh
```

Os testes não gravam nada no save do jogo.

No Windows, pelo Git Bash, use o executável `_console.exe` da Godot. Para um teste só:

```
godot --headless --path . --fixed-fps 120 res://testes/autopiloto.tscn -- rota=terra prep=1
```

### Próximos passos sugeridos

- Testar com jogadores de fora: eles percebem a mudança de aderência e querem experimentar a outra rota?
- Trocar os blocos do cenário por modelos e usar o Terrain3D quando o traçado estiver aprovado.
- Ciclo de dia e noite com o relógio do jogo.
