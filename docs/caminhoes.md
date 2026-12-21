# Island Heat — caminhões e carretas

Plano fechado com Thomas em 7 de dezembro de 2026 e adequado à tunagem já pronta na `main` ([tunagem.md](tunagem.md)). Desenvolvido na branch `fase2/caminhoes`.

## Princípios

- **Todo veículo é jogável e pode aparecer no mundo.** Caminhões e carretas ficam na garagem como os carros, e também no tráfego, no porto, no distrito industrial e nos postos de rodovia.
- **Caminhões realistas, carros arcade.** Os caminhões têm um perfil de condução próprio: aceleração que depende do peso, freio que fica mais longo com carga, freio motor forte e muitas marchas. Os carros continuam como estão, com os mesmos tempos de referência.
- **A carreta é um veículo próprio.** Ela tem corpo físico, rodas e modelo 3D, fica onde foi deixada e pode ser engatada de novo. O caminhão anda com ou sem ela.
- Caminhões brasileiros dos anos 70 a 90, do bicudo (com capô) ao cara-chata (cabine sobre o motor).

## Marcas

Cinco marcas fictícias, só de caminhões, uma de cada origem. Algumas são mais comuns que outras: a frequência pesa no tráfego e nas lojas de usados.

| Marca | Origem | Frequência | Perfil | Nomes dos modelos |
|---|---|---|---|---|
| **Imbuia Diesel** | Brasil, estatal do Paraná | muito comum | robusta, simples e barata; o caminhão das frotas | árvores |
| **Harlan** | EUA, montada no Brasil | comum | motores grandes a gasolina e diesel, bicudos | bichos americanos |
| **Norrvik** | Suécia | pouco comum, cara | V8, cabine confortável, a "rainha da estrada" | bichos nórdicos |
| **Tetsuyama** | Japão | rara, importada | cara-chata, econômica e confiável | bichos japoneses |
| **Eisenhardt** | Alemanha | pouco comum, cara | cara-chata, precisa, freios e freio motor de referência | ferramentas de forja |

Com o tempo, cada marca ganha um leve, um médio e um pesado, e daí saem as rivalidades de marca, como nos carros.

## Primeiros caminhões

Fichas propostas, para medir e calibrar quando a física de caminhão estiver pronta.

| Caminhão | Ano | Tipo | Massa (vazio) | Motor | Vel. máx. | Papel |
|---|---|---|---|---|---|---|
| **Imbuia Peroba** | 1976 | médio bicudo, toco, carroceria de madeira | 5.400 kg | diesel 6 cil., 145 cv | 90 km/h | o caminhão de carga mais comum da ilha |
| **Harlan Coyote** | 1978 | leve bicudo ¾, carroceria de madeira | 3.600 kg | diesel 6 cil., 120 cv | 110 km/h | entregas no interior e na zona rural |
| **Norrvik Älg** | 1981 | cavalo mecânico bicudo 4x2 | 7.200 kg | V8 turbodiesel, 375 cv | 120 km/h sozinho | puxa as carretas; rei da arrancada sem carreta |
| **Tetsuyama Kame** | 1987 | leve cara-chata, plataforma de guincho | 3.300 kg | diesel 4 cil., 100 cv | 105 km/h | o guincho da ilha (panes, pátio da polícia) |

*Älg* é alce em sueco; *kame* é tartaruga em japonês, que leva a casa nas costas. Outros caminhões entram conforme o plano avança (basculante, tanque, um pesado da Imbuia, um cara-chata europeu…).

Cada caminhão segue o padrão dos carros: gerador do Blender, `.glb`, `ModeloCarro` (`.tres`), foto e peças de estilo. As rodas duplas são só visuais; a física usa dois eixos.

## Cavalos mecânicos

Aprovados por Thomas em 17 de dezembro de 2026: uma marca nova, a alemã **Eisenhardt** (só cara-chata, precisa, cara, pouco comum; modelos com nome de ferramenta de forja), e mais três cavalos que puxam carreta, cada um com uma peculiaridade. Fichas propostas, para calibrar na física; a do Grizzly já é a medida.

| | Harlan Grizzly | Eisenhardt Amboss | Tetsuyama Kabuto | Norrvik Älg |
|---|---|---|---|---|
| Nome | urso-pardo | bigorna | besouro-rinoceronte | alce |
| Ano | 1979 | 1985 | 1989 | 1981 |
| Cabine | bicudo de nariz longo, leito | cara-chata, leito | cara-chata, leito | bicudo, leito |
| Eixos | 6x4 | 4x2 | 4x2 | 4x2 |
| Motor | 6 cil. turbo, 430 cv | 6 cil. turbo, 330 cv | V8 aspirado, 310 cv | V8 turbo, 375 cv |
| Massa | 8.600 kg | 6.800 kg | 6.200 kg | 7.200 kg |
| Vel. máx. | 130 km/h | 115 km/h | 112 km/h | 120 km/h |
| Marchas | 13 | 16 | 10 | 10 |
| Freios | 0,35 | 0,62 | 0,58 | 0,50 |
| Freio motor | 0,28 | 0,42 | 0,25 | 0,30 |
| Agilidade | 0,70 | 0,92 | 1,00 | 0,85 |
| Potencial | 26 | 12 | 22 | 18 |
| Frequência | comum | pouco comum | rara | pouco comum |
| Peculiaridade | a força: o mais rápido na rodovia; turbo demorado, freia longe, sofre nos grampos | o controle: o que mais freia e o que melhor segura a carreta na descida; aceita pouca tunagem | a agilidade: o mais leve e fácil de manobrar, responde na hora; perde fôlego na subida carregado; kit *dekotora* | a rainha da estrada |
| Estado | pronto | pronto | pronto | pronto |

**Rivalidades:** Grizzly × Älg (bicudos) e Amboss × Kabuto (cara-chatas).

**6x4.** O segundo eixo de trás é só visual: a física usa um eixo no meio dos dois. O modelo traz `roda_te2` e `roda_td2` (`caminhao.rodas(..., tandem=…)`), e o `CarroVisual` faz os dois eixos girarem e subirem juntos.

**Inércia.** A colisão de um cavalo deixa a traseira livre para a carreta, e a inércia calculada por ela sai menor que a real. No Grizzly, com o eixo de trás longe, isso fazia o corpo tremer de lado a cada quadro e comia a força do motor (parava em 117 km/h, com 0 a 100 em 15,5 s). O `ModeloCarro.comprimento_inercia` (zero = pelas caixas de colisão, como em todos os outros) dá a inércia do comprimento inteiro: 130 km/h e 10,4 s.

**Grizzly, medido:** 0 a 100 km/h em 10,4 s, 400 m em 17,3 s, 130 km/h, para de 100 km/h em 50,2 m; Estrada antiga em 63,64 s, Atalho de terra em 69,22 s; com a cegonha, 87,05 s vazia e 92,10 s com quatro carros. Os freios baixaram de 0,45 para 0,35, porque com 0,45 ele parava antes do Älg.

**Amboss, medido:** 0 a 100 km/h em 12,2 s, 400 m em 17,8 s, 115 km/h, para de 100 km/h em 42,9 m (o que menos precisa entre os caminhões); Estrada antiga em 63,71 s, Atalho de terra em 68,68 s; com a cegonha, 88,59 s vazia e 95,92 s com quatro carros. Solto a 45 km/h com a cegonha cheia, perde 5,0 km/h em 2 s no freio motor; o Älg e o Grizzly, 4,0. Usa `comprimento_inercia` (5,5 m), como o Grizzly.

**Kabuto, medido:** 0 a 100 km/h em 12,4 s, 400 m em 17,8 s, 112 km/h, para de 100 km/h em 48,5 m; Estrada antiga em 63,00 s (o mais rápido dos cavalos, sozinho), Atalho de terra em 69,07 s; com a cegonha, 87,14 s vazia e 94,16 s com quatro carros. Vira em 14,4 m de diâmetro a 20 km/h (Amboss 16,3, Älg 23,6, Grizzly 29,6) e retoma de 40 a 60 km/h em 1,71 s (Älg 1,75, Amboss 1,84, Grizzly 1,94). Os freios subiram de 0,52 para 0,58, porque com 0,52 ele parava depois do Grizzly. Usa `comprimento_inercia` (5,3 m).

Cada um tem seis peças de estilo (duas de aerofólio, duas de faróis e duas de lanternas). As do Grizzly: carenagem alta (−5% de arrasto) e kit comboio (+3%), faróis retangulares e de milha, lanternas redondas e em aletas. As do Amboss: defletor alto (−5%) e saias e extensores (−4%), faróis de projetores e amarelos, lanternas em blocos e redondas. As do Kabuto: defletor de teto (−5%) e kit dekotora (+6%, com luzes `lente_*` que acendem com os faróis), faróis redondos e amarelos, lanternas em fileira e em blocos.

**Älg, chassi mais longo (19 de dezembro de 2026):** a quinta roda ficava a 0,71 m da cabine, e a quina da frente de qualquer carreta entrava nela em quase toda curva (a da cegonha, a partir de 5°). O engate recuou 75 cm, e o eixo de trás e o fim do chassi com ele (entre-eixos de 3,90 para 4,65 m); no vão entraram uma passarela e dois tanques de ar. Agora nenhuma carreta entra na cabine; só o escapamento toca a quina do graneleiro e a do baú, e a partir de 76°. Ele vira mais aberto (de 19,9 para 23,6 m), perde um pouco sozinho (Estrada antiga de 63,30 para 63,70 s, Atalho de terra de 69,64 para 70,83 s) e ganha com carreta (cegonha vazia de 87,09 para 86,53 s; com quatro carros, de 93,13 para 92,58 s). Usa `comprimento_inercia` (7,0 m).

## Caminhões de obra

Aprovados por Thomas em 17 de dezembro de 2026, os dois da Imbuia Diesel. As carretas novas têm o plano delas, em [carretas.md](carretas.md).

| | Imbuia Jatobá | Imbuia Angico |
|---|---|---|
| Tipo | basculante de meia-cana | poliguindaste (leva caçambas de entulho) |
| Ano | 1978 | 1982 |
| Cabine | cara-chata pesada | bicuda, da família do Peroba |
| Eixos | 6x4 | 4x2 |
| Motor | diesel 6 cil., 215 cv | diesel 6 cil., 160 cv |
| Peso vazio | 8.900 kg | 6.600 kg |
| Carga | até 13 t de terra, areia ou pedra | caçamba: 0,5 t vazia, até 6 t cheia |
| Vel. máx. | 80 km/h | 90 km/h |
| Potencial | 24 | 26 |
| Frequência | comum | comum |
| Peculiaridade | o mais pesado da ilha; vai bem na terra | pega e larga a carga sozinho |
| Estado | modelo aprovado; pronto: carrega e despeja no pátio de obras | pronto: pega, leva e larga a caçamba |

**Jatobá.** Para no ponto de carga e a caçamba enche aos poucos; o material aparece dentro dela e cada um tem o seu peso. Parado, K ergue a caçamba, a tampa abre e o material escorre num monte no chão. Subir a caçamba cheia num terreno torto tomba o caminhão.

**Angico.** A caçamba de entulho é um objeto próprio, que fica onde foi deixado e entra no save, como a cegonha. O jogador dá ré até ela e aperta K: os braços giram para trás, prendem as correntes e a põem em cima do caminhão; K de novo a larga. O alinhamento segue a opção Engate (realista ou assistido).

**Simplificação:** terra, areia e pedra são só visuais, com peso, sem simular cada grão. Os pontos de carga ficam primeiro num pátio de obras perto da garagem; a pedreira e o areal entram no mapa da ilha depois.

**Ordem:**
1. ✅ **Base comum** (17 de dezembro de 2026): `ModeloCarro.implemento` (um `ModeloImplemento`: dados) e `Carro.implemento` (um `Implemento`: estado e regras, em `veiculos/implemento/`). K, num caminhão com implemento, mexe nele. A carga soma na massa, no centro de massa e na inércia, mas não no freio, no freio motor nem no motor. O primeiro tipo é o `Basculante` (`ModeloBasculante`): ângulo, dobradiça, caixa de colisão que gira junto. O `CarroVisual` move os nós `cacamba`, `tampa`, `carga`, `pistao` e `pistao_topo` do `.glb`.
2. ✅ **Modelo do Jatobá**, com a prévia aprovada por Thomas em 17 de dezembro de 2026.
3. ✅ **Carregar e despejar** (17 de dezembro de 2026):
   - **Pátio de obras** (`mundo/obras/patio_obras.gd`), no fim das ruas a oeste da garagem: chão de terra e três silos (terra, areia e pedra). Parado com o meio da caçamba embaixo da bica (até 1,5 m ao longo e 1,2 m de lado) e ela deitada, o material cai e enche em 9 s; dá para sair antes. Não mistura materiais.
   - **Materiais** (`MaterialCarga`, `veiculos/dados/materiais/`): peso por metro cúbico e textura. A caçamba tem 8,3 m³: cheia, leva 10,8 t de terra, 12,5 t de areia ou 13,0 t de pedra. Um material novo é só um `.tres`; as texturas saem de `ferramentas/materiais/gerar_materiais.py`.
   - **Despejo:** a partir de 24° o material escorre e, com a caçamba no alto, acaba em uns 3 s (uns 10 s ao todo). `Carro.despejou` leva cada punhado ao `MontesMundo`, que faz crescer um `MonteCarga` com o volume do que caiu (12,5 t de areia dão um monte de 2,4 m de raio). O monte fica sólido quando o caminhão sai de perto, e dá para subir nele; ficam até 14, e o mais antigo some. Funciona em qualquer lugar do mundo, não só no pátio. Com algo logo em cima, a caçamba não sobe.
   - **Save:** a carga e a posição da caçamba de cada caminhão (seção `frota`, `implementos`) e os montes (seção `obras`). A carga segue o caminhão ao trocar de veículo, na garagem e ao reabrir o jogo. Versão 5 do save.
   - O painel mostra a carga ("Carga: 12,5 t de areia"). Teste: `testes/obras.tscn`.
4. ✅ **Caçamba de entulho e Angico**, com a prévia aprovada por Thomas em 17 de dezembro de 2026:
   - **Caçamba** (`CacambaEntulho`, `veiculos/cacamba/`): 5 m³, 0,5 t vazia e até 5,5 t de entulho. No chão é um corpo solto, que um carro empurra se bater. Um jogo novo começa com três no pátio de obras, junto da mureta norte: uma vazia, uma pela metade e uma cheia.
   - **Manobra** (`Poliguindaste`, dados em `ModeloPoliguindaste`): parado, K começa; as sapatas descem, os braços giram para trás, pegam ou largam a caçamba e voltam, em uns 12 s. As rodas ficam travadas, e não dá para trocar de veículo no meio. As sapatas seguram o peso que fica atrás do eixo: sem elas, o caminhão empinaria.
   - **Alinhamento** (opção Engate): no realista, a caçamba tem de estar sob os braços (até 50 cm ao longo, 35 cm de lado e 12°), e o aviso diz quanto falta e para que lado; no assistido, basta parar a até 3 m e 45°, e ela se alinha.
   - **Recusas:** andando, terreno inclinado mais de 10°, algo em cima dos braços ou sem espaço atrás para largar.
   - **Save:** em cima do caminhão, a caçamba é estado dele (seção `frota`, `implementos`); no chão, vai na seção `obras` (`CacambasMundo`). As duas seções são gravadas juntas quando ela passa de um para o outro.
   - O entulho ainda não muda: a caçamba não enche nem esvazia. Isso entra com os fretes. Teste: `testes/poliguindaste.tscn`.
5. ✅ **Peças de estilo dos dois** (18 de dezembro de 2026), seis para cada um ([carros.md](carros.md#imbuia-diesel-brasil)). No tráfego eles já aparecem, pela frequência (o Angico, sem caçamba).

**Jatobá, medido:** vazio, faz a Estrada antiga em 75,83 s e o Atalho de terra em 71,50 s (o único caminhão mais rápido na terra), 400 m em 23,4 s. Cheio de pedra (13 t), pesa 21,9 t, chega a 47 km/h em 12 s (vazio, 70) e de 60 km/h para em 30 m (vazio, 22). O fator de estabilidade cheio cai de 0,85 para 0,54 no pior momento da subida da caçamba, antes de a carga escorrer: num terreno inclinado 24° de lado, fica de pé com ela deitada e tomba ao erguê-la (`testes/basculante.tscn`).

**Angico, medido:** vazio, faz a Estrada antiga em 71,60 s e o Atalho de terra em 76,01 s, 400 m em 22,1 s e 60 km/h em 6,8 s. Com a caçamba cheia, pesa 12,6 t, chega a 60 km/h em 15,5 s, faz 400 m em 27,5 s, passa pouco de 80 km/h e de 60 km/h para em 26 m (vazio, 16). O fator de estabilidade cai de 1,15 para 0,86.

## O pipa e os refrigerados

Quinta leva, aprovada por Thomas em 20 de dezembro de 2026: um caminhão-pipa da Imbuia, um baú refrigerado pequeno da Tetsuyama e um médio da Harlan. Ordem: Ingá, Raichō, Caribou, com uma prévia aprovada por Thomas antes de passar ao próximo.

| | Imbuia Ingá | Tetsuyama Raichō | Harlan Caribou |
|---|---|---|---|
| Nome | árvore da beira dos rios | o pássaro dos Alpes japoneses que fica branco no inverno | o caribu, a rena da América do Norte |
| Tipo | pipa (tanque de água) | baú refrigerado pequeno | baú refrigerado médio |
| Ano | 1980 | 1988 | 1984 |
| Cabine | bicuda, da família do Peroba | cara-chata leve, estreita | bicuda de nariz longo |
| Eixos | 6x2 trucado (o terceiro eixo só carrega peso) | 4x2 | 4x2 toco |
| Motor | diesel 6 cil., 175 cv | diesel 4 cil. turbo, 105 cv | diesel 6 cil. turbo, 190 cv |
| Peso vazio | 7.400 kg | 3.100 kg | 6.400 kg |
| Carga | 12 mil litros (12 t) | 4 paletes, até 3 t | 10 paletes, até 8 t |
| Vel. máx. | 85 km/h | 110 km/h | 105 km/h |
| Potencial | 25 | 16 | 25 |
| Frequência | comum | pouco comum (o Tetsuyama mais visto na cidade) | comum |
| Peculiaridade | fica mais leve conforme molha | o menor caminhão da ilha, faz a curva mais fechada de todos, mas sofre na serra carregado | o mais rápido dos caminhões sem carreta na rodovia; o baú alto pega vento e inclina nas curvas |
| Estado | pronto, no PR #142 | pronto, no PR #143 | modelo em prévia; pronto |

**Rivalidades:** Raichō × Caribou (o refrigerado japonês, pequeno e ágil, contra o americano, grande e forte) e Caribou × Peroba (os médios). O Ingá fica sem rival até chegar outro pipa.

**Decidido por Thomas:**
- O rastro molhado do pipa é **só visual**: não muda a aderência. A aderência no molhado entra com a chuva, se ela entrar no jogo.
- O frio dos refrigerados é **só visual** nesta leva (a máquina de frio gira e faz barulho com o motor ligado). A temperatura da carga entra com os fretes.
- A água do pipa conta só pelo peso, como a gasolina do tanque: não balança.

**Ingá.** Enche na caixa d'água do pátio de obras: parado, com a boca do tanque embaixo da bica, o tanque enche em uns 15 s. K abre a barra de aspersão de trás, parado ou andando, e os 12 t saem em uns 60 s; atrás dele fica um rastro de asfalto ou terra molhada, que seca aos poucos.

**Raichō e Caribou.** O baú leva paletes, como o baú da carreta: K abre as portas de trás, ele encosta de ré na doca do pátio de cargas e carrega ou descarrega. O piso dos dois é mais baixo que a doca, então a chapa niveladora desce inclinada até eles. A máquina de frio fica em cima do baú, na frente.

**Ordem:**
1. ✅ **Pipa** (20 de dezembro de 2026): o implemento `Pipa` (`ModeloPipa`, `veiculos/implemento/pipa.gd`). A água é um `MaterialCarga` líquido (`agua.tres`, `liquido`; a gasolina também passou a ser): ela soma na massa e o centro dela desce com o tanque pela metade. K abre e fecha a barra; aberta, ela sai na vazão do modelo (`segundos_esvaziar`) e cada punhado vai por `Carro.despejou`, um a cada 1,6 m andados ou meio segundo parado. O `MontesMundo` ignora os líquidos, e quem cuida deles é o `RastroMolhado` (`mundo/obras/`): decalques escuros e brilhantes de 2,4 m de largura, que secam a partir de 25 s e somem em 70 s, até 220 ao mesmo tempo, fora do save; ligado também no passeio pela ilha. A água saindo é a `AguaCaindo` (`veiculos/implemento/`), que o `CarroVisual` liga na barra e o pátio de obras na bica.
2. ✅ **Ingá e a caixa d'água** (20 de dezembro de 2026, PR #142), com a prévia aprovada por Thomas:
   - **Modelo:** cabine e frente do Peroba, branca com a faixa azul; tanque oval de 12 m³ (2,36 × 1,48 m) sobre contrachassi e três berços azuis com cintas, a faixa ÁGUA NÃO POTÁVEL dos dois lados, boca de visita, passarela de grade e corrimão em cima, escada atrás. Do lado direito, o porta-mangote; do esquerdo, a bomba d'água tocada pela tomada de força. Atrás, a saída com tampa, o registro de volante vermelho e a barra galvanizada com sete bicos em leque. 6x2: só o eixo da frente tem diferencial. 14,8 mil triângulos. Gerador em `ferramentas/blender/carros/gerar_imbuia_inga.py`.
   - **Caixa d'água** (`PatioObras._caixa_agua()`), ao norte do silo de terra, na mesma fila: tanque azul sobre quatro pés, com a bica em cotovelo a 3,3 m do chão. Parado, com a boca a até 1 m ao longo e 0,8 m de lado da bica, enche em 15 s; dá para sair antes. Um basculante ali não carrega nada.
   - **Medido:** vazio, Estrada antiga em 72,63 s e Atalho de terra em 77,84 s, 400 m em 22,7 s, 84 km/h, de 84 km/h para em 29,1 m, 40 km/h em 3,0 s e 60 em 7,2 s. Cheio (19,4 t), chega a 42 km/h em 12 s (vazio, 71) e a 60 em 37,6 s, e de 60 km/h para em 35 m (vazio, 15). Fator de estabilidade 1,11 vazio e 0,75 cheio (o Jatobá cheio de pedra, 0,84).
   - **Teste novo** (`testes/pipa.tscn`): o basculante não carrega água; o pipa enche na caixa d'água, só no lugar; a água segue pela garagem; andando, a barra abre, a água aparece, ele fica mais leve, o chão molha e não sai monte; pela metade, o centro de massa desce; vazio, a barra fecha sozinha; o chão seca.
3. ✅ **Base do baú de caminhão** (20 de dezembro de 2026): o implemento `BauCaminhao` (`ModeloBauCaminhao`), o baú da carreta num caminhão. K abre e fecha as portas, parado e com espaço atrás; andando para a frente acima de 8 km/h, elas fecham sozinhas. A carga são fileiras de paletes de `carga_geral`, carregadas da frente para trás: pela metade, o peso fica na frente. A `CargaPaletes` ganhou `criar_para()`, para mover as portas e os paletes do modelo de um caminhão, e o `CarroVisual` gira a `ventoinha` da máquina de frio. A doca do `PatioCargas` passou a atender o caminhão do jogador, além das carretas: encostado (`BauCaminhao.na_doca`), as fileiras passam uma a cada 1,5 s, e a chapa niveladora desce inclinada até o assoalho dele (até 30°).
4. ✅ **Raichō** (20 de dezembro de 2026, PR #143), com a prévia aprovada por Thomas:
   - **Modelo:** cabine avançada estreita, azul-gelo, de cantos arredondados, com o painel de TETSUYAMA entre os faróis retangulares e espelhos de ponta. Baú frigorífico branco de 3,0 m, de paredes de 7 cm, com cantoneiras, a faixa celeste, REFRIGERADO e os flocos; a máquina de frio em cima da cabine, com a hélice (`ventoinha`) atrás da grade; portas de inox com varões; dois paletes por fileira, de papelão e de isopor. 8,5 mil triângulos. Gerador em `ferramentas/blender/carros/gerar_tetsuyama_raicho.py`.
   - **Medido:** vazio, Estrada antiga em 66,39 s e Atalho de terra em 69,83 s, 0 a 100 km/h em 19,2 s, 400 m em 19,5 s, 110 km/h; de 100 km/h para em 46,7 m. Vira em 12,8 m de diâmetro a 20 km/h, o mais fechado da ilha (Kabuto 14,4, Kame 14,7, Ingá 23,0). Cheio (6,1 t), chega a 60 km/h em 11,5 s (vazio, 4,8) e de 60 km/h para em 28 m (vazio, 18). Fator de estabilidade 1,04 vazio. Cheio, com a bitola estreita e a carga alta, tomba se virar tudo a 20 km/h; a 15 km/h, não.
   - **A chapa niveladora** desce 23° até o assoalho dele, que fica a 1,00 m do chão (a doca, a 1,48 m).
   - **Som:** a hélice da máquina de frio gira, mas não faz barulho, porque o jogo ainda não tem som.
   - **Teste novo** (`testes/bau_caminhao.tscn`): as portas abrem só parado, a hélice gira, ele dá ré dirigindo até a doca, a chapa desce, as duas fileiras entram (o peso fica na frente com uma só), as portas fecham sozinhas andando, a carga segue pela garagem, a doca avisa das portas fechadas e o desembarque esvazia.
5. ✅ **Caribou** (20 de dezembro de 2026), com a prévia mandada a Thomas:
   - **Modelo:** nariz longo de 1984, com o capô de fibra numa peça só com os para-lamas, grade larga de barras cromadas com HARLAN, quatro faróis retangulares, para-choque cromado, cabine simples com pala e cinco luzes, chaminé, filtro de ar e tanque polido; vermelho com faixas creme. Baú frigorífico de 5,9 m e 2,8 m de altura, com a faixa marinho de TRANSPORTE FRIGORÍFICO, a galhada do caribu na porta, a máquina de frio sobre a cabine e as portas de inox; cinco fileiras de dois paletes, de papelão e engradados de leite. 12 mil triângulos. Gerador em `ferramentas/blender/carros/gerar_harlan_caribou.py`. Usa o `BauCaminhao` do Raichō, sem nada novo no código.
   - **Medido:** vazio, Estrada antiga em 67,50 s e Atalho de terra em 72,83 s, 0 a 100 km/h em 25,7 s, 400 m em 20,4 s, 105 km/h; de 100 km/h para em 42,4 m. Com 3 t, chega a 80 km/h em 16,1 s (o Raichō com as mesmas 3 t, 27,0) e passa de 100 km/h; cheio (8 t, 14,4 t ao todo), 60 km/h em 15,3 s, máximo de 86 km/h, e de 60 km/h para em 30 m. Fator de estabilidade 1,11 vazio e 0,74 cheio.
   - **A peculiaridade, medida:** vazio, os leves arrancam mais (Coyote e Raichō fazem 0 a 100 em 19,2 s); carregado, é o mais rápido dos caminhões sem carreta. O vento no baú alto aparece no arrasto, calibrado pela velocidade máxima; o jogo não tem vento lateral.
   - **A chapa niveladora** desce 10° até o assoalho dele, a 1,26 m do chão.
   - **Teste:** `testes/bau_caminhao.tscn` passou a rodar com os dois, um depois do outro.
6. ✅ **Peças de estilo dos três** (20 de dezembro de 2026), seis para cada um ([carros.md](carros.md)):
   - **Ingá:** kit estradeiro (lábio sob o para-choque, saias entre a cabine e os eixos de trás e abas até o tanque, −4%) e canhão d'água com plataforma, guarda-corpo e o cano de recalque (+3%); faróis duplos redondos e amarelos; lanternas redondas cromadas e em blocos.
   - **Raichō:** saias laterais com a faixa azul (−3%) e quebra-mato de tubo com faróis de milha (+3%); faróis quatro retangulares e amarelos; lanternas em blocos e redondas.
   - **Caribou:** saias sob o baú com o filete vermelho (−4%) e kit comboio (quebra-mato cromado, luzes âmbar no para-choque e régua de luzes sobre a pala, +4%); quatro faróis redondos e amarelos; lanternas redondas grandes e em faixa cromada. Em vez do defletor de teto dos outros caminhões, as saias: o defletor ficaria na frente da máquina de frio e a esconderia.
   - **Tráfego:** os três já entram pela frequência (Ingá e Caribou 2, Raichō 1), sem mudança no código: no tráfego, o pipa não molha o chão e os baús andam de portas fechadas. Na ilha, o tráfego comum continua só de carros.
   - **Teste:** o `testes/garagem.tscn` passou a conferir que todo modelo tem ao menos duas peças próprias de aerofólio, faróis e lanternas.

## As viaturas

Sexta leva, aprovada por Thomas em 21 de dezembro de 2026: uma ambulância da Montana e um caminhão de bombeiros da Eisenhardt. Ordem: Vaqueano, o giroflex, Löschtrog, com uma prévia aprovada por Thomas antes de passar ao próximo.

| | Montana Vaqueano | Eisenhardt Löschtrog |
|---|---|---|
| Nome | o guia que conhece os caminhos do sertão | a tina de têmpera da forja (*löschen* também é apagar fogo) |
| Tipo | ambulância: perua grande de 4 portas e teto alto, com maca | auto bomba tanque (ABT): tanque, bomba, escada no teto, armários de persiana e canhão monitor |
| Veículo | carro (`tipo` carro) | caminhão |
| Ano | 1980 | 1983 |
| Cabine | perua de frente alta, da família do Boiadeiro | cara-chata média, cabine dupla da guarnição |
| Eixos / tração | traseira | 4x2 toco |
| Motor | 6 cil. a gasolina, 135 cv | diesel 6 cil. turbo, 190 cv |
| Massa | 1.800 kg | 8.200 kg vazio, 12.200 kg com 4 mil litros |
| Vel. máx. | 150 km/h | 95 km/h |
| Freios / agilidade | 0,90 / 0,85 | 0,55 / 0,90 |
| Potencial | 24 | 14 |
| Frequência | pouco comum | rara |
| Peculiaridade | o carro mais alto da ilha e um dos mais pesados: rápido na reta, inclina e balança nas curvas | o cara-chata alemão freia bem, mas a água no alto o deixa instável cheio |
| Estado | modelo em prévia; pronto | modelo em prévia; pronto |

**Decidido por Thomas:**
- **Giroflex que pisca:** uma tecla liga as luzes de emergência das duas viaturas, só no visual. O jogo ainda não tem som, então a sirene fica para quando ele tiver; o tráfego ainda não abre caminho.
- **Canhão no teto:** o Löschtrog enche na caixa d'água do pátio de obras, como o pipa, e K liga o jato do canhão monitor, que joga a água para a frente e molha o chão onde ela cai (`RastroMolhado`).

**Ordem:**
1. ✅ **Vaqueano** (21 de dezembro de 2026), com a prévia mandada a Thomas:
   - **Modelo:** a frente do Boiadeiro (grade cromada larga e um farol redondo de cada lado), perua de quatro portas com entre-eixos de 2,90 m e roda de 0,35 m, teto alto de fibra da coluna do meio para trás, vidros de trás jateados e duas portas atrás. Branca, com a faixa vermelha dos lados, AMBULÂNCIA no teto alto, na porta de trás e espelhado no capô, e HOSPITAL DA ILHA / RESGATE 24H na porta da frente (sem a cruz vermelha, que é emblema protegido). 7,1 mil triângulos. Gerador em `ferramentas/blender/carros/gerar_montana_vaqueano.py`.
   - **Ficha:** é um carro (`tipo` carro), com o centro de massa de sempre dos carros e a mola mais mole que a dos sedãs, para a carroceria alta balançar.
   - **Medido:** 0 a 100 km/h em 7,0 s, 60 a 120 em 8,1 s, 400 m em 15,5 s, 149 km/h, de 100 km/h para em 28,5 m; Estrada antiga em 53,88 s e Atalho de terra em 60,73 s (o Boiadeiro, 52,26 e 57,52).
2. ✅ **Giroflex** (21 de dezembro de 2026): J (ou o clique do analógico esquerdo) liga e desliga. O `CarroVisual` acende, alternando a cada 0,3 s, as superfícies dos materiais `giroflex_a` e `giroflex_b` do modelo (as duas fases do pisca, cruzadas entre a frente e a traseira); um veículo sem esses materiais não tem giroflex e a tecla não faz nada. Fica ligado ao remontar o visual e desliga ao trocar por um veículo sem giroflex. Os giroflex das peças de estilo (o de polícia do Capataz, o âmbar do Kame) continuam acendendo com os faróis; passam a piscar se o material deles for renomeado.
3. ✅ **Löschtrog e o canhão** (21 de dezembro de 2026), com a prévia mandada a Thomas:
   - **Modelo:** cabine dupla cara-chata da família do Amboss (grade preta de lâminas com EISENHARDT, faróis retangulares, defletores nos cantos), vermelha com o para-choque e as faixas brancas, BOMBEIROS na frente e 193 / ABT 12 nas portas. No teto da cabine, os dois domos do giroflex com o luminoso BOMBEIROS no meio e as cornetas da sirene. Atrás, a carroceria com três armários de persiana de alumínio de cada lado, o tanque por dentro, a boca de visita, o carretel de mangueira, a escada de alumínio e o canhão monitor de latão, virado para a frente por cima da cabine; na traseira, o painel da bomba com os manômetros, as saídas de latão, o estribo zebrado da guarnição e uma luz do giroflex em cada canto. Entre-eixos de 4,15 m e roda de 0,50 m. 9,5 mil triângulos. Gerador em `ferramentas/blender/carros/gerar_eisenhardt_loschtrog.py`.
   - **Canhão** (`CanhaoAgua`, dados em `ModeloCanhao`): é um `Pipa` que joga a água para a frente. Enche na caixa d'água do pátio de obras como o pipa (o `PatioObras` vê um `Pipa`), em uns 15 s. K liga e desliga o jato, parado ou andando; a água sai em 120 s (uns 33 kg/s) e cai `alcance` metros à frente do bico (16 m no chão plano), onde o `RastroMolhado` molha o chão; o ponto é achado com um raio, para cair no chão de verdade numa subida ou descida. O jato é um `AguaCaindo` com a velocidade e o tempo de voo que o `ModeloCanhao.jato()` calcula para esse alcance. O `Pipa` ganhou `ponto_agua()` e `dica_cheio()`, que o canhão troca.
   - **Medido:** vazio, 400 m em 22,0 s, 95 km/h, de 95 km/h para em 37,5 m; Estrada antiga em 70,75 s e Atalho de terra em 76,28 s (o Ingá, 72,63 e 77,84). Cheio (12,2 t), fator de estabilidade 1,02. A 23 km/h, a água cai 17 m à frente.
   - **Teste novo** (`testes/viaturas.tscn`): o giroflex nos dois e a falta dele no Sabiá; o Löschtrog vazio não liga o canhão; enche na caixa d'água; andando, K liga o jato, que sai do bico, molha o chão bem à frente e deixa o caminhão mais leve; K desliga; vazio, desliga sozinho.
4. ✅ **Peças de estilo dos dois** (21 de dezembro de 2026), seis para cada um ([carros.md](carros.md)):
   - **Vaqueano:** quebra-mato de tubo cromado com dois faróis de milha (+3%) e faixas quadriculadas de resgate (sem efeito); faróis retangulares duplos ou amarelos; lanternas em blocos ou redondas.
   - **Löschtrog:** torre de holofotes de cena atrás (+2%) e kit desfile, com o sino de bronze e frisos cromados (+1%); faróis redondos ou amarelos; lanternas em blocos ou redondas.
   - **Tráfego:** os dois entram pela frequência (o Vaqueano, pouco comum, também nas cegonhas dos outros; o Löschtrog, raro, entre os caminhões), sem mudança no código: no tráfego, o giroflex fica apagado e o canhão, desligado.

## Carretas

A primeira é a **cegonha**. As outras (baú, graneleiro, tanque, prancha, porta-contêiner, florestal e os bitrens) estão em [carretas.md](carretas.md); os fretes vêm quando a economia entrar.

| Carreta | Uso no jogo |
|---|---|
| **Cegonha** | leva os carros do jogador e outros: transporte entre garagens, entrega de carro comprado na concessionária ou no leilão, carros de rivais, fretes |
| Baú | fretes, renda legal |
| Graneleiro | fretes da zona rural até o porto |
| Tanque | frete mais bem pago e perigoso (carga inflamável) |

**Cegonha.** Semirreboque de três eixos e dois andares, com rampa, para 6 carros. Vazia, uns 8.000 kg. Os carros sobem e descem dirigindo pela rampa. Travado na vaga, o carro vira carga: fica preso à carreta, soma o peso dele e volta a ser um carro normal ao descer. Pode ser qualquer carro, do jogador ou não.

## Engate

- **Engatar:** dar ré até o pino-rei da carreta ficar sobre a quinta roda do cavalo e apertar a tecla de engate, com folga de uns 50 cm e uns 30°. No engate, uma articulação do Jolt liga os dois corpos: a carreta gira livre para os lados e tem pouca folga para cima e para baixo.
- **Desengatar:** com o caminhão parado, a mesma tecla. Os pés de apoio descem e o cavalo sai sozinho.
- **Realista ou assistido, à escolha do jogador** (botão **Engate** no menu inicial). No realista, o jogador dá ré e alinha na mão e sobe os carros na cegonha dirigindo. No assistido, basta parar perto: o jogo alinha o engate e põe o carro na vaga.
- **Comportamento:** a carreta empurra o cavalo nas descidas da serra. Uma freada forte em curva pode fazer o "L" (efeito canivete). Dar ré com a carreta é difícil, como na vida real.

## Tunagem dos caminhões

Os caminhões usam o mesmo sistema de tunagem dos carros ([tunagem.md](tunagem.md)), sem nada à parte: saem de fábrica com desempenho próprio, a `Montagem` aplica peças e ajustes, a garagem guarda montagem e estoque, e o potencial limita o quanto aceitam. O que muda é o que serve num caminhão.

**Diesel.** A `alimentacao` do `ModeloCarro` ganha o valor **diesel**, e os quatro caminhões são diesel. Ignição e módulo de injeção não servem nele. No lugar entra uma categoria nova, a **bomba injetora** (só diesel, Rua, Esportiva e Competição), que faz para o diesel o que a ignição e o módulo fazem para os outros: destrava o motor. Admissão, escape, cabeçote e turbo de nível Esportiva ou Competição acima do nível da bomba rendem 60% (`CATEGORIAS_ELETRONICA` passa a incluir a bomba).

**O que serve num caminhão:**

| Grupo | Em caminhão |
|---|---|
| Motor | admissão, escape, cabeçote, forjado e arrefecimento servem; da sobrealimentação, só os turbos (compressor não) |
| Eletrônica | bomba injetora (nova), limitador (o governador do diesel) e instrumentos; ignição, módulo e controle de largada não servem |
| Transmissão | câmbio, embreagem e autoblocante (o bloqueio do diferencial) servem |
| Chassi | suspensão, barras, caixa de direção e redução de peso servem |
| Rodas, pneus e freios | freios e rodas leves (de alumínio) servem; freio de mão hidráulico não (o freio de estacionamento é a ar); pneus: rua, misto e semi-slick (o do campeonato), drift não |
| Aerodinâmica | as peças dos carros não servem; entram as de caminhão (defletor de teto e saias), que **tiram** arrasto em vez de dar pressão: estica a final e economiza motor na estrada |
| Nitro | não serve: os caminhões são realistas |

As peças de estilo dos caminhões seguem a regra da tunagem, a peça que se vê é a que funciona: o defletor de teto de estilo tira arrasto, e o kit do campeonato de caminhões dá pressão e arrasto como os kits dos carros.

Para isso, a `PecaDesempenho` ganha um filtro de veículo ("carros e caminhões", "só carros", "só caminhões"), ao lado do filtro de alimentação que já existe, e a de aerodinâmica aceita `arrasto` negativo (o `Carro` já multiplica o ar por 1 + `arrasto_extra`, então funciona sem mudar a física).

**Marcas das peças.** As que já existem cobrem quase tudo: Ferradura (robusta, média em tudo, a cara do caminhão), Dustbowl (força bruta, o diesel americano), Waldner (freios e suspensão), Ohmberg (bomba injetora premium), Fúria e Fratelli Rovere (motor), Caiçara, Asfaltec e Valcorsa (pneus). Entra uma marca nova, nacional e econômica, especialista em diesel: a **Sertão Diesel** (bombas injetoras e turbos baratos e fumacentos). Na bomba injetora: Sertão Diesel, Ferradura e Ohmberg.

**Turbo de fábrica.** O Norrvik Älg já sai com turbo. Hoje o turbo só existe como peça (`ganho_turbo` 0 de fábrica), então o `ModeloCarro` ganha turbo de fábrica (ganho e atraso), que serve também para carros turbo, como o Morikawa Ookami e o Ashcombe Merlin. A peça de turbo substitui o de fábrica quando rende mais, sem somar os dois.

**Potencial.** Diesel aguenta muito: a Imbuia Peroba, simples e robusta, fica perto do Vetra Sabiá; o Älg, que já sai turbinado, tem menos folga.

| Caminhão | Potencial |
|---|---|
| Imbuia Peroba | 28 |
| Harlan Coyote | 24 |
| Norrvik Älg | 18 |
| Tetsuyama Kame | 14 |

**Ajustes.** Os que servem num caminhão funcionam igual: altura, firmeza, relação final (a "reduzida" do caminhão: curta para a carga e a serra, longa para a rodovia), balanço de freio e travamento. Asa, vazão do nitro e giro de largada não aparecem.

**Carreta.** Na primeira entrega, a carreta não tem peças. Depois ganha uma montagem curta: pneus, freios, suspensão e saias (menos arrasto).

**Ficha da garagem.** O caminhão mostra a ficha sozinho e, com carreta engatada, a massa total e a final com ela.

## O que muda na física e no código

O que a tunagem já trouxe e serve aos caminhões sem mudança: mola e amortecedor por modelo (grupo "De fábrica"), redução de peso (`Preparacao.massa`), arrasto calibrado para a velocidade da ficha, largada com patinagem e potencial com instabilidade. Falta:

- **Centro de massa:** fixo em (0; −0,4; 0,05) para todos. O `ModeloCarro` passa a definir o dele (padrão o de hoje, para os tempos dos carros não mudarem): o caminhão é mais alto, inclina mais e pode tombar numa curva rápida demais. O `Resgate` já põe de pé o veículo capotado.
- **Tipo de veículo** no `ModeloCarro` (carro ou caminhão): filtro das peças, câmera, número de marchas no HUD e o lugar na garagem.
- **Freio motor por modelo:** hoje é uma constante (`FREIO_MOTOR`, 0,08 g). O caminhão tem freio motor mais forte, que segura a descida da serra.
- **Faixas da ficha:** freios e agilidade vão até 0,5; o caminhão precisa de menos (freios uns 0,45).
- **Freio da carreta:** a carreta freia com força fixa, da ficha dela, que não cresce com a carga. Carregada, o conjunto freia mais longe. É aqui que mora o realismo da frenagem: no cavalo, a massa não muda.
- **Roda reutilizável:** a suspensão, a aderência e o freio das 4 rodas saem do `Carro` para um componente de roda, que a carreta também usa (6 rodas, sem tração, com freio). Desde a tunagem, a roda também cuida de autoblocante, balanço de freio, divisão dos integrais, equilíbrio das barras, patinagem na largada e pressão aerodinâmica, e tudo isso tem de continuar igual.
- **Carreta:** cena e script novos (`veiculos/carreta/`), com rodas, pés de apoio, pino-rei, carga, massa e arrasto próprios; dados em `ModeloCarreta` (`veiculos/dados/carretas/`).
- **Engate:** a articulação, a tecla e o aviso no HUD ("Engatar carreta").
- **Câmera** mais afastada com carreta engatada.
- **Save:** os caminhões entram na garagem como os carros, com montagem e estoque (chaves que já existem, sem mudar a versão). As carretas e os carros em cima da cegonha são uma seção nova: a versão vai de 3 para 4, com migração.
- **Recordes:** por rota + veículo, como hoje; com carreta, por rota + caminhão + carreta.
- **IA:** além da aderência e da pressão aerodinâmica, a velocidade de curva passa a respeitar o tombamento (v² ≤ g · r · meia bitola ÷ altura do centro de massa).
- **Frequência:** cada modelo (carro, caminhão, carreta) ganha um peso de aparição no mundo: comum, médio ou raro.

## Ordem de entrega

1. ✅ **Física de caminhão:** centro de massa, tipo de veículo, freio motor, turbo de fábrica e faixas da ficha no `ModeloCarro`, com os tempos de referência dos carros iguais. Feito em 7 de dezembro de 2026:
   - **`ModeloCarro`:** `tipo` (carro ou caminhão, `eh_caminhao()`); grupo "Física" com `centro_massa` e `freio_motor` (fração do peso que o motor segura solto); no grupo "De fábrica", `marchas` (número de marchas) e o turbo de série, `turbo` e `atraso_turbo`. Freios e agilidade descem até 0,3. Os padrões são os valores de sempre dos carros (`CENTRO_MASSA_PADRAO`, `FREIO_MOTOR_PADRAO`, 5 marchas, aspirado).
   - **`Carro`:** usa o centro de massa e o freio motor do modelo (antes, fixos).
   - **Marchas:** com outro número de marchas, `Preparacao.marchas_de_referencia(n)` segue a curva das de referência, (i/n)^0,85, até a velocidade da ficha. Com 5, são as de sempre. Só muda o número da marcha no HUD.
   - **Turbo de série:** a potência da ficha é a com o turbo cheio; sem pressão, o motor rende potência ÷ (1 + turbo), e o arrasto continua calibrado pela ficha. Uma peça de turbo ou compressor substitui o de série quando rende mais (com o atraso dela); senão, fica o de série. Sem turbo de série, a peça entra como antes.
   - **Teste novo** (`testes/caminhao.tscn`): os carros de hoje com os valores de sempre, as 10 marchas, o turbo de série nos dados e com peças, o centro de massa no `Carro`, o freio motor (solto 1 s a uns 90 km/h, o Sabiá perde 3,8 km/h; com o freio motor de caminhão, 0,3, perde 11,2) e o turbo de série enchendo aos poucos. Todos os tempos de referência ficaram iguais.
2. ✅ **Roda reutilizável:** o código das rodas sai do `Carro`, com os tempos iguais. Feito em 7 de dezembro de 2026:
   - **`RodaVeiculo`** (`veiculos/roda/roda_veiculo.gd`): uma roda com suspensão por raycast e pneu. Faz tudo o que o `Carro` fazia em cada roda: mola e amortecedor, piso, aderência por eixo, freio de mão (só nas de trás), patinagem e controle de largada, autoblocante (`excesso_motor`), freio, rolamento, freio motor e círculo de atrito. O veículo preenche um `RodaVeiculo.Quadro` por quadro de física (corpo, eixos, acerto, massa, direção, freio de mão, largada, freio motor) e chama `simular(quadro, forca_motor, forca_freio, excesso_vizinha)` em cada roda; a roda devolve `no_chao`, `distancia`, `piso`, `giro`, `derrapando` e `patinando`.
   - **`Carro`:** tem quatro `RodaVeiculo` (`rodas`), que seguem a geometria do modelo. Continua dividindo motor e freio entre os eixos e oferecendo `rodas_no_chao`, `distancia_rodas`, `giro_rodas`, `piso_atual`, `derrapando` e `patinando`, como antes. As constantes da roda (`ROLAMENTO`, a altura das forças, a patinagem) foram para a `RodaVeiculo`; `Carro.ROLAMENTO` continua valendo.
   - **Teste novo** (`testes/roda.tscn`): um corpo de 8 t com seis rodas sem motor, como será a carreta, assenta nas seis, rola solto (15 m/s depois de 1 s) e, freando a 0,5 g, para em 23,6 m.
   - Todos os tempos de referência ficaram iguais, ao centésimo.
3. ✅ **Diesel na tunagem e o primeiro caminhão:** alimentação diesel, bomba injetora, filtro de veículo nas peças, aerodinâmica de caminhão, Sertão Diesel e a Imbuia Peroba, com tempos de referência de fábrica e com uma montagem de teste. Feito em 7 de dezembro de 2026:
   - **Diesel:** `ModeloCarro.Alimentacao.DIESEL`. Categoria nova, a **bomba injetora** (Rua, Esportiva e Competição; só diesel), que destrava o motor como a ignição e o módulo (`CATEGORIAS_ELETRONICA`). Marcas: Sertão Diesel (nova, econômica: bombas injetoras e turbos), Ferradura e Ohmberg.
   - **Filtro de veículo** (`PecaDesempenho.veiculo`): nitro, controle de largada, freio de mão hidráulico, pneus de drift e esportivos, a aerodinâmica dos carros e o compressor são só de carro. A **aerodinâmica de caminhão** (defletor de teto, defletor e carenagens, carenagem completa: −5%, −9% e −14% de arrasto) é só de caminhão. São 79 peças e 26 marcas.
   - **Imbuia Peroba** (`imbuia_peroba`): gerador do Blender, `.glb`, foto, ficha (5400 kg, 145 cv, 90 km/h, freios 0,45, 10 marchas, centro de massa a uns 1,07 m do chão e 0,55 m à frente do centro, freio motor 0,25, potencial 28) e seis peças de estilo (defletor de teto e lona, que tiram arrasto; faróis de milha e com grade protetora; lanternas redondas e tripla). As peças de estilo com `arrasto` negativo tiram arrasto, e a garagem mostra o sinal.
   - **Câmera:** num caminhão, a de perseguição, a frontal e a vitrine se afastam e sobem na medida do que ele passa de um carro; a interna vai na altura do motorista.
   - **Tempos de referência:** de fábrica, 68,80 s na Estrada antiga e 74,38 s no Atalho de terra; preparada (`testes/dados/peroba_preparada.tres`), 65,03 s na Estrada antiga. Na reta, 400 m em 21,7 s, chega aos 90 km/h e freia de 90 a 0 em 38,3 m.
   - **A calibrar:** com a força lateral dos pneus aplicada acima do chão (para os carros não capotarem à toa), a Peroba ainda não tomba numa curva rápida demais; isso entra com o limite de tombamento da IA, na etapa 8, ou quando a física da carreta pedir.
4. ✅ **Os outros caminhões,** um por vez: Coyote, Kame e Älg (o primeiro com turbo de fábrica). Feito em 7 de dezembro de 2026:
   - **Harlan Coyote** (`harlan_coyote`): leve bicudo de frente larga e carroceria de madeira; 3600 kg, 120 cv, 110 km/h, potencial 24. Peças de estilo: defletor de teto (−3%) e toldo de lona alto (+3%), faróis de milha e duplos, lanternas redondas e em faixa.
   - **Tetsuyama Kame** (`tetsuyama_kame`): cara-chata de guincho de plataforma (chapa xadrez, guincho na cabeceira, asa de reboque); 3300 kg, 100 cv, 105 km/h, potencial 14. Peças de estilo: giroflex âmbar (+2%) e defletor de teto (−3%), faróis de milha e duplos, lanternas em blocos e redondas.
   - **Norrvik Älg** (`norrvik_alg`): cavalo mecânico 4x2 de cabine leito, com quinta roda; 7200 kg, 375 cv com turbo de série (25%, enche em 1,5 s), 120 km/h, dez marchas, potencial 18. A colisão cobre o capô, a cabine e a frente do chassi, e deixa a traseira livre para a carreta. Peças de estilo: defletor alto (−5%) e kit do campeonato (lábio, saias, aba e o número 7: 40 kg de pressão na frente e 20 atrás, +3% de arrasto), faróis de milha e quadrados, lanternas redondas e em barra.
   - **Gerador:** `ferramentas/blender/carros/caminhao.py` junta o que os caminhões repetem (rodas com rodado duplo, texturas de roda, madeira, zebrado e lanterna); a prévia de um veículo alto mira mais para cima (`executar(..., alvo_z=…)`).
   - **Tempos de referência** (Estrada antiga e Atalho de terra, de fábrica): Coyote 63,02 s e 67,97 s; Älg 60,80 s e 69,24 s; Kame 65,73 s e 71,43 s. Na reta, de 0 a 100 km/h: Älg 10,8 s, Coyote 19,2 s e Kame 27,3 s (a Peroba não chega a 100).
   - **Rivalidades:** Coyote × Kame, os leves (o bicudo americano de carroceria contra o cara-chata japonês de guincho); Peroba × Älg, a nacional de frota contra a importada de estrada, até chegar o pesado da Imbuia.
5. ✅ **Carreta cegonha e engate,** com as duas opções (realista e assistido), o freio da carreta, o save na versão 4 e os carros subindo dirigindo. Feito em 7 de dezembro de 2026:
   - **`ModeloCarreta`** (`veiculos/dados/modelo_carreta.gd`) e a **cegonha Transilha** (`veiculos/dados/carretas/cegonha.tres`): 8.000 kg, três eixos (a 8,8, 10,1 e 11,4 m do pino-rei), freio fixo de 40 kN, pés de apoio, dois andares (o de baixo a 1,05 m do chão, o de cima a 2,65 m) e as posições das rampas (recolhidas; para o andar de cima, com a rampa traseira e a seção basculante do andar de cima descidas; para o andar de baixo, só a rampa traseira). Gerador em `ferramentas/blender/carretas/gerar_cegonha.py`, que grava o `.glb` (origem no pino-rei) e a colisão (`cegonha_colisao.tscn`, com as partes que giram em nós `rampa_traseira` e `secao_superior`).
   - **`Carreta`** (`veiculos/carreta/carreta.gd`): `RigidBody3D` com seis `RodaVeiculo` sem tração e dois pés de apoio (rodinhas duras que só valem desengatada). Desengatada, as rodas ficam freadas; engatada, freia com o pedal do cavalo (`Carro.freio_pedido`). Engata com uma `Generic6DOFJoint3D` entre o pino-rei e a quinta roda: gira livre para os lados, 10° para cima e para baixo e 5° de rolagem. As rampas giram em 1,5 s e recolhem sozinhas acima de 5 km/h.
   - **Quinta roda:** `ModeloCarro.quinta_roda` (zero = não tem). Só o Älg tem, a 1,30 m do chão.
   - **Comandos:** T engata e desengata (parado, até 3 km/h), K muda as rampas (da carreta engatada ou da mais perto, até 20 m). Perto de uma carreta solta, o jogador com um cavalo ganha uma dica. Os avisos dizem o que falta: dar ré, alinhar, a altura, parar.
   - **Realista ou assistido:** botão **Engate** no menu inicial (`Carreta.engate_assistido`, salvo na seção `opcoes`). No realista, o pino-rei tem de estar a menos de 0,5 m da quinta roda, com até 30° de diferença; no assistido, a até 3 m e 45°, e a carreta se alinha com o cavalo ao engatar.
   - **Carros na cegonha:** o chão da carreta é cenário (camada 1, piso asfalto), então as rodas dos carros o enxergam. A `RodaVeiculo` passou a usar a velocidade relativa ao chão quando ele é um corpo que se move e a devolver a ele as forças da mola e do pneu: o peso do carro pesa na carreta. O Sabiá sobe pela rampa traseira e anda até a frente do andar de baixo, ou, com as rampas no andar de cima, pela rampa e pela seção basculante até o andar de cima.
   - **Mundo e save:** a cegonha começa no pátio a oeste da garagem (`transform_patio_carreta()`). O save foi para a versão 4: seções `carretas` (modelo, posição, ângulo e rampas de cada uma) e `opcoes`. Trocar de carro ou voltar à garagem desengata a carreta. Com carreta engatada, a câmera de perseguição se afasta mais.
   - **Teste novo** (`testes/carreta.tscn`): a cegonha parada no pátio com o pino-rei a 1,30 m; o Älg dá ré até a quinta roda, engata com T, puxa a 30 km/h sem folga no engate, freia, desengata e sai, e a carreta fica; no assistido, torto e a 1,5 m, engata e alinha; K perto da carreta passa pelas rampas; o Sabiá sobe aos dois andares. Todos os tempos de referência ficaram iguais.

   ![Cegonha Transilha](imagens/carretas/cegonha.png)
6. ✅ **Carros na cegonha:** subir, travar, descer, e o save dos carros em cima. Feito em 7 de dezembro de 2026:
   - **Troca de veículo (F):** os veículos do jogador deixados no mundo ficam na `FrotaJogador` (`garagem/frota_jogador.gd`): estacionados, com o freio de mão (`ControladorEstacionado`; a carreta engatada fica freada junto), ou travados na cegonha. Parado, F passa para o veículo seu mais perto (até 10 m), e o que fica para trás é estacionado ali. A troca não recria o carro do jogador: os dois `Carro` trocam de modelo e de lugar, as carretas desengatam e engatam de novo no mesmo quadro, e a garagem passa a usar o veículo que o jogador dirige. Cada modelo é um carro só: escolher na garagem um que está no mundo o recolhe. A troca acontece entre quadros de física (`call_deferred`) e, no meio do sprint, cancela a prova.
   - **Travar:** parado em cima da cegonha, F trava o carro onde ele está e põe o jogador no cavalo engatado (ou no veículo seu mais perto). Travado (`Carreta.carregar()`), o carro fica congelado (cinemático, sem máscara de colisão: não empurra a carreta, e os outros carros ainda batem nele), a carreta o leva junto quadro a quadro (onde ela vai estar no fim do quadro) e a massa e o centro de massa dela somam os dele. O que está na seção basculante sobe e desce com ela.
   - **Descer:** parado, com as rampas abertas, F no cavalo (ou num carro atrás da cegonha) entra no carro travado mais atrás do andar aberto; ele volta a ser um carro normal e desce de ré.
   - **Assistido:** parado atrás da cegonha com as rampas abertas, F põe o carro na primeira vaga livre do andar aberto (`Carreta.vaga_livre()`: um atrás do outro, com 20 cm de folga; com a seção abaixada, nenhum fica com metade nela: vai inteiro para a seção, inclinado), na altura em que ele estava parado; ao tirar, ele aparece no chão atrás da carreta, virado para a rua. Quantos cabem depende do comprimento: dois carros do tamanho do Sabiá (4,15 m) em cada andar, quatro ao todo; carros curtos, como o Ricci Grillo, cabem três por andar. As seis vagas do plano ficam para carros de até uns 3,7 m.
   - **Rampas:** a seção do andar de cima não desce com um carro travado embaixo dela ("tire-o antes"); `proximas_rampas()` devolve o motivo.
   - **Save:** seção `frota` (veículos estacionados, com a carreta engatada, e os carros travados, com a posição no corpo da carreta). Ao abrir o jogo, o jogador está na garagem com o último veículo que dirigiu; o que ele deixou no mundo está onde ficou.
   - **Correções:** a articulação do engate é liberada na hora ao desengatar (antes, no fim do quadro), e engatar não recolhe mais as rampas (elas recolhem sozinhas ao andar).
   - **Teste novo** (`testes/carga.tscn`): o Sabiá sobe, trava e o jogador vai para o Älg (a cegonha passa a 9150 kg); o Älg puxa a cegonha a 30 km/h e o carro vai junto (desvio de 1 mm); o Sabiá desce de ré; no assistido, vai para a primeira vaga do andar de cima e sai para o chão atrás; o jogo reaberto tem o Älg em uso e o Sabiá na cegonha; escolher o Sabiá na garagem o tira de lá; e o andar de cima não abre com um carro sob a seção. Todos os tempos de referência ficaram iguais.
7. ✅ **No mundo, primeira parte:** carretas paradas (porto, distrito, postos) e caminhões sem carreta no tráfego, com a frequência de cada marca. Feito em 7 de dezembro de 2026, no trecho; o porto e o distrito ficam para quando a ilha for o mundo do jogo:
   - **Frequência** (`veiculos/dados/frequencia.gd`): níveis rara, pouco comum, comum e muito comum, com pesos 1, 3, 6 e 10, no campo `frequencia` de `ModeloCarro` e `ModeloCarreta`; `Frequencia.sortear(lista, rng)` escolhe na proporção. Imbuia Peroba muito comum, Harlan Coyote comum, Norrvik Älg pouco comum, Tetsuyama Kame rara; os carros e a cegonha, comuns. Em 4.000 sorteios entre os caminhões: Peroba 1.981, Coyote 1.237, Älg 588, Kame 194.
   - **`VeiculosMundo`** (`mundo/veiculos_mundo.gd`): os veículos que não são do jogador, fora do save (o mundo os põe de novo a cada sessão, com o modelo e a pintura sorteados). `estacionar()` põe um veículo parado; `estacionar_carreta()` põe uma carreta sobre os pés e, na cegonha, carros dos outros um atrás do outro nos dois andares, que descem no andar, assentam e travam.
   - **Parada de caminhões** ao lado do posto do trevo (`Trecho.vagas_parada()`): um pátio com uma cegonha levando três carros e dois caminhões estacionados. O jogador pode engatar essa cegonha, mas F não tira os carros dos outros ("O carro mais atrás nessa cegonha não é seu"). Um carro do jogador travado nela não fica no save (volta para a garagem).
   - **Tráfego** (`mundo/trafego.gd` e `ControladorTrafego`): seis caminhões sem carreta na rodovia em viaduto, três em cada sentido (`Trecho.faixas_rodovia()`; a oeste, para o norte, na mão da alça do trevo), a 70 km/h. O motorista mira um ponto 14 m à frente na faixa, olha 45 m à frente com uma caixa da largura de um carro e freia para deixar 8 m livres, e para no fim da faixa. Quem chega ao fim, cai, capota ou fica parado 25 s volta ao começo como um caminhão novo (sorteado de novo), assim que o começo estiver livre. Os carros de mentira (caixas) que passavam na rodovia saíram.
   - **Testes:** `main.com_veiculos_mundo` (ligado no jogo) é desligado em todos os testes que instanciam o `main.tscn`, para os tempos não dependerem do sorteio; `main.semente_mundo` fixa o sorteio. Teste novo (`testes/trafego.tscn`): a proporção do sorteio; a cegonha da parada com três carros assentados e travados, que o jogador não tira; dois caminhões estacionados; os seis caminhões andando na faixa (mais de 200 m em 20 s, sem sair dela nem tombar); um caminhão parando a 14 m de um carro parado na faixa, sem encostar; e um caminhão que chega ao fim voltando ao começo. Todos os tempos de referência ficaram iguais.
   - **Na ilha:** a colisão do Terrain3D só existe em volta do carro do jogador, então um veículo parado longe dele cairia pelo terreno. O porto, o pátio de cargas do distrito e o tráfego nas rodovias da ilha entram quando ela for dividida em regiões (fase 4), com os veículos congelados longe do jogador.
8. ✅ **No mundo, segunda parte:** a IA aprende a puxar carreta (frear antes, abrir a curva, não tombar nem fazer o "L") e os caminhões com carreta entram no tráfego. Feito em 7 de dezembro de 2026:
   - **Tombamento:** a altura em que a força lateral dos pneus age passou a ser de cada modelo (`ModeloCarro.altura_forca_lateral` e `ModeloCarreta.altura_forca_lateral`; padrão 0,4 m, a de sempre dos carros). Os caminhões usam 0,25 m: inclinam mais e tombam numa curva rápida demais. No chão (0), tombavam até com a IA na Estrada antiga; com 0,15, o Kame ainda tirava duas rodas do chão. `Carro.estabilidade()` e `Carreta.estabilidade()` dão o fator de estabilidade: meia bitola ÷ braço do tombamento (a altura do centro de massa sobre o chão, medida com um raio, menos a altura da força lateral). A cegonha vazia fica em 1,16; com dois carros no andar de cima, 0,82.
   - **IA** (`ControladorIA`): num caminhão, a velocidade de curva também respeita o tombamento (v² ≤ 0,7 × fator × g × raio; os carros, com a força lateral alta, não precisam). Com carreta: conta a estabilidade mais baixa do conjunto; usa 60% da aderência nas curvas (a carreta empurra a quinta roda para fora, acima do centro de massa do cavalo); conta a desaceleração do conjunto (o cavalo freia na proporção da massa dele, a carreta com a força fixa dela) a 80%; freia mais cedo e com mais pedal, mas menos com o volante virado (até 60%); abre a curva (o ponto de mira vai para fora L² ÷ 2R, até 2 m, com L do pino-rei ao eixo do meio da carreta); e, se a carreta passa de 30° com o cavalo andando, solta o freio e o acelerador para ela se alinhar.
   - **Física com carreta:** as rodas do cavalo seguram de lado também metade da massa da carreta (`Carro.MASSA_CARRETA_NAS_RODAS`); antes, o cavalo escorregava de traseira na curva e o conjunto dobrava. `Carreta.angulo_articulacao()` mede o ângulo entre os dois.
   - **Tempos de referência:** os caminhões ficaram mais lentos na Estrada antiga (Peroba 70,52 s, preparada 66,55 s; Coyote 64,27 s; Älg 63,30 s; Kame 66,99 s) e quase iguais no Atalho de terra (74,59, 68,23, 69,64 e 71,68 s). Novos: o Älg com a cegonha vazia faz a Estrada antiga em 87,09 s, e com quatro carros, em 91,02 s, largando 9 m à frente da vaga (a carreta não cabe atrás dela, por causa da garagem). O piloto automático falha se a carreta tombar, dobrar mais de 100° ou se soltar; o maior ângulo é no grampo perto do mirante (67° vazia, 62° carregada, a uns 30 km/h). No Atalho de terra não há tempo com carreta: largando 9 m à frente da vaga, o conjunto já passou da avenida que desce para a terra e teria de voltar. Os tempos dos carros não mudaram.
   - **Tráfego:** na rodovia, o primeiro caminhão de cada faixa é um cavalo (`VeiculosMundo.sortear("cavalo")`) puxando uma cegonha com dois carros dos outros, a 60 km/h; ele espera a carga travar para sair, deixa 60% mais espaço à frente e freia mais cedo (`ControladorTrafego`); no fim da faixa, o conjunto volta ao começo junto, um pouco mais adiante, para a carreta caber.
   - **Testes:** `testes/autopiloto.tscn` aceita `carreta=cegonha carga=4` (e `rodar_todos.sh`, uma sexta coluna `cegonha:4`); `testes/trafego.tscn` confere as cegonhas do tráfego (engatadas, de pé, alinhadas, com dois carros) e o conjunto parando atrás de um carro na faixa; `testes/carga.tscn` confere a estabilidade da cegonha carregada.

Depois: a montagem da carreta, as outras carretas e os fretes (com a economia), o guincho do Kame nas panes e no pátio, a arrancada de caminhão no distrito industrial e o campeonato de caminhões no autódromo da ponta.

## Como o trabalho é organizado

- `fase2/caminhoes` é a branch de integração do plano, criada a partir da `main`. Ela só é mesclada na `main` quando o plano estiver completo.
- Cada etapa é uma branch curta saída dela (`fase2/caminhoes-fisica`, `fase2/caminhoes-roda`…), com pull request para `fase2/caminhoes`.
- `fase2/caminhoes` recebe a `main` de tempos em tempos, para não se afastar dela.
- Cada etapa mesclada deixa a branch jogável e com `testes/rodar_todos.sh` passando.
