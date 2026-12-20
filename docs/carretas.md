# Island Heat — plano das carretas

Quarta leva do plano dos caminhões ([caminhoes.md](caminhoes.md)), iniciada em 19 de dezembro de 2026. Plano aprovado por Thomas no mesmo dia. Andamento: etapas 1 a 7 feitas; na 8, os bitrens graneleiro e tanque estão prontos; faltam o baú e o florestal.

## Decidido por Thomas

- Seis tipos novos, além da cegonha: **baú, graneleiro, tanque, prancha rebaixada, porta-contêiner e florestal**.
- **Carregar e descarregar já nesta leva**, com pontos de carga no mapa, antes dos fretes.
- **Bitrem já nesta leva**, para graneleiro, tanque, baú e florestal.
- **Só cavalos 6x4 puxam bitrem**: hoje o Harlan Grizzly, e os 6x4 que vierem.
- Tanque: só o peso. Sem líquido balançando, vazamento ou fogo.

## Marcas

| Marca | Perfil | Carretas |
|---|---|---|
| **Transilha** (já existe) | transporte em geral | cegonha, baú, prancha |
| **Araponga** (nova) | do interior, robusta e simples | graneleiro, florestal |
| **Portomar** (nova) | do litoral, aço e solda | tanque, porta-contêiner |

## Carretas simples

Fichas para calibrar na física.

| Carreta | Eixos | Vazia | Carga até | Peculiaridade |
|---|---|---|---|---|
| Baú | 3 | 7,0 t | 22 t | alta e fechada: a que mais segura no ar e a que mais inclina |
| Graneleiro | 3 | 7,5 t | 26 t | a mais pesada cheia; lona por cima |
| Tanque | 3 | 7,5 t | 25 t | cilíndrico, pouco arrasto; pesado e previsível |
| Prancha | 3 | 9,0 t | 25 t | centro de massa baixo; passa perto do chão em lombadas e cristas |
| Porta-contêiner | 3 | 5,5 t | 24 t, com o contêiner | a mais leve vazia; o contêiner é um objeto à parte |
| Florestal | 3 | 6,5 t | 25 t | carga alta, tomba fácil; vazia, leve e arisca |

## Carregar e descarregar

Um **pátio de cargas** perto da garagem, como o pátio de obras. Porto, zona rural e serraria entram quando a ilha for o mundo do jogo.

| Carreta | Carrega | Descarrega |
|---|---|---|
| Baú | de ré na baia de embarque da doca, com as portas abertas (K) | na baia de desembarque |
| Graneleiro | embaixo do silo, como o Jatobá | K abre as bocas do fundo, sobre a moega |
| Tanque | embaixo do braço de enchimento | K liga a mangueira, na descarga do Posto do Trevo |
| Prancha | o veículo sobe dirigindo pela rampa (K abre) e trava (F), como na cegonha; leva também um caminhão, carregado ou não | F volta para ele, e ele desce de ré |
| Porta-contêiner | parada embaixo do pórtico, K | K no pórtico |
| Florestal | ao lado da grua do depósito, que põe os feixes | ao lado da grua da serraria, que os tira |

A carga é visual, com peso, sem simular cada item (a simplificação do Jatobá). O contêiner fica onde foi deixado e entra no save, como a caçamba de entulho.

## Bitrem

- Duas carretas mais curtas, de dois eixos cada. A da frente tem uma **quinta roda atrás**, onde a outra engata. Cada uma é uma `Carreta` própria, com a mesma articulação do engate de sempre.
- Versões: graneleiro, tanque, baú e florestal. Conjunto de uns 11 t vazio e até 38 t de carga; com o Grizzly, uns 57 t.
- **Engate (T):** com a primeira engatada, dê ré até a segunda e T a engata; T de novo a solta. Para soltar a primeira, avance uns metros antes. No assistido, a segunda se alinha sozinha.
- Um cavalo 4x2 que tente puxar o conjunto recebe o aviso "Este conjunto pede um cavalo 6x4". A primeira carreta sozinha, qualquer cavalo puxa.

## Ordem de entrega

Cada etapa é uma branch curta com pull request; cada modelo tem prévia aprovada por Thomas antes do próximo.

1. ✅ **Base e teste de peso** (19 de dezembro de 2026, PR #128), com caixas no lugar dos modelos:
   - **Carga a granel:** `ModeloCarreta.carga_maxima`, `carga_base` e `carga_altura`; `Carreta.definir_peso_carga(kg)` soma a massa e sobe o centro de massa conforme enche. Fica no save (`peso_carga`).
   - **Freio por carreta, com válvula sensível à carga:** a força da ficha vale cheia e, vazia, não passa de 0,55 do peso, para as rodas não travarem. A cegonha freia igual.
   - **Bitrem:** `ModeloCarreta.quinta_roda` e `serve_de_segunda`; `Carreta.engatar_na_carreta()`, `dianteira`, `segunda` e as medidas do conjunto (massa, freio, estabilidade, ângulo, comprimento), que a IA, o tráfego e a câmera usam. O conjunto engatado fica no save (`segunda`).
   - **6x4:** `ModeloCarro.eixos_motrizes` (2 no Grizzly e no Jatobá).
   - **Sem rampas:** `ModeloCarreta.tem_rampas` desliga K e F nas carretas que não levam carros.
   - **Dois defeitos que só o peso mostrou,** corrigidos no `Carro`:
     - As rodas do cavalo tentavam segurar de lado massa demais, e ele tremia: o Kabuto com 33 t não chegava a 60 km/h em 40 s. Agora há um teto (`MASSA_NAS_RODAS_MAXIMA`, 1,8 vez a massa do cavalo).
     - A traseira do cavalo abaixava 24 cm com a carreta cheia. A mola de trás endurece com o peso (`AFUNDA_MAXIMO`), como uma suspensão a ar: 5 a 7 cm.
   - **Teste novo** (`testes/peso.tscn`): os quatro cavalos com 33,5 t e o Grizzly com o bitrem, e as regras do engate.

| Conjunto | Total | 60 km/h em | Para de 60 km/h em | Subida de 8% |
|---|---|---|---|---|
| Älg + 33,5 t | 40,7 t | 17,3 s | 46,1 m | 36 km/h |
| Amboss + 33,5 t | 40,3 t | 19,2 s | 41,2 m | 33 km/h |
| Kabuto + 33,5 t | 39,7 t | 19,7 s | 48,2 m | 32 km/h |
| Grizzly + 33,5 t | 42,1 t | 16,2 s | 51,1 m | 38 km/h |
| Grizzly + bitrem | 57,6 t | 22,0 s | 58,2 m | 30 km/h |

   Na Estrada antiga, com 33,5 t, os cavalos fazem de 117,21 s (Grizzly) a 122,83 s (Amboss), e o bitrem cheio faz 119,58 s. Ele **passa nos grampos** e dobra menos que a cegonha (36°, contra até 75°), porque as carretas são curtas. Os tempos da cegonha com quatro carros mudaram pouco (Kabuto, de 94,71 para 94,16 s); os outros são os de antes.
2. ✅ **Graneleiro Araponga e o pátio de cargas** (19 de dezembro de 2026, PR #130), com a prévia aprovada por Thomas:
   - **Modelo:** tábuas creme com faixas verdes entre fueiros de aço, ARAPONGA pintado dos dois lados, emblema do pássaro na frente, lona sobre arcos amarrada com corda, caixa de cozinha, barril d'água, estepe e a frase "DEVAGAR TAMBÉM É LONGE". 21,7 mil triângulos. Gerador em `ferramentas/blender/carretas/gerar_graneleiro.py`; as peças comuns às próximas carretas (chassi, eixos, para-lamas, pés, traseira, colisão) ficam em `carreta.py`.
   - **Pátio de cargas** (`mundo/cargas/patio_cargas.gd`), a noroeste da garagem, com uma rua de acesso que não passa pela cegonha. Divide com o pátio de obras a base `Patio`.
   - **Carregar:** parado embaixo da tulha (até 1,6 m ao longo e 1 m de lado), a lona enrola em 1,4 s e as quatro bicas enchem as 26 t em 15 s, sem ele andar. A lona fecha sozinha acima de 5 km/h.
   - **Descarregar:** com as duas bocas do fundo em cima da grade da moega, K as abre e a soja escoa em 15 s. Fora da moega elas não abrem, e saindo com elas abertas, fecham.
   - **Material:** `soja` (720 kg/m³), um `MaterialCarga` como a terra e a areia. A carreta diz o que aceita (`ModeloCarreta.materiais`) e por onde esvazia (`bocas`).
   - **Save:** a carga e o material, na seção `carretas`. Um save de antes ganha o graneleiro na vaga dele (`Trecho.carretas_iniciais()`).
   - **Medido, Estrada antiga** (vazio e cheio): Älg 86,58 e 116,66 s; Amboss 88,18 e 121,19 s; Kabuto 85,61 e 120,65 s; Grizzly 86,86 e 115,11 s.
   - **Teste novo** (`testes/graneleiro.tscn`): o Grizzly faz o circuito inteiro dirigindo (engata, tulha, volta pelo fundo do pátio, moega), dobrando no máximo 60°.

   ![Graneleiro Araponga](imagens/carretas/graneleiro.png)
3. ✅ **Baú Transilha** e a doca (19 de dezembro de 2026, PR #131), com a prévia aprovada por Thomas:
   - **Modelo:** furgão branco de chapas rebitadas, 4,1 m de altura, cantos arredondados na frente, saia de alumínio frisado e chassi no azul da cegonha. As faixas azul-escura, azul e laranja contornam a frente, correm a lateral e sobem em diagonal; TRANSILHA dos dois lados e o emblema da ilha. 21,3 mil triângulos. Gerador em `ferramentas/blender/carretas/gerar_bau.py`.
   - **Portas e paletes:** o assoalho fica a 1,50 m do chão; as portas (`porta_e`, `porta_d`) giram 267° e encostam na lateral; a carga são 22 paletes de 1 t, em 11 fileiras (`paletes_1` a `paletes_11`), de papelão, sacos, engradados e tambores. Quem os move é a `CargaPaletes` (`veiculos/carreta/`).
   - **A doca:** um armazém no sudoeste do pátio de cargas, com uma baia de **embarque** e outra de **desembarque**. A vaga do baú já fica alinhada com a de embarque.
   - **Encostar:** até 0,7 m da doca, 0,5 m de lado e 6° (no engate assistido, 1,5 m, 0,9 m e 12°). O sinal da baia fica verde e a chapa niveladora sai. Uma fileira passa a cada 1,5 s: 17 s para encher. Funciona com a carreta solta do cavalo.
   - **K abre e fecha as portas,** parado e com uns 2 m livres atrás; encostado, elas não giram. Andando para a frente a mais de 8 km/h, fecham sozinhas.
   - **Peso:** carrega da frente para trás, e o centro de massa acompanha: pela metade, o peso fica sobre o cavalo.
   - **Save:** a carga e as portas, na seção `carretas`. Um save de antes ganha o baú na vaga dele.
   - **Medido, Estrada antiga** (vazio e cheio): Älg 92,16 e 116,29 s; Amboss 93,77 e 120,04 s; Kabuto 91,65 e 119,33 s; Grizzly 92,75 e 115,03 s. Vazio, é uns 5 a 6 s mais lento que o graneleiro, por causa do ar (`arrasto` 5,0 contra 3,6).
   - **Teste novo** (`testes/bau.tscn`): o Grizzly engata o baú e dá ré até a doca dirigindo.

   ![Baú Transilha](imagens/carretas/bau.png)
4. ✅ **Tanque Portomar** e o abastecimento do posto (19 de dezembro de 2026, PR #132), com a prévia aprovada por Thomas:
   - **Modelo:** tanque oval de aço com cordões de solda, pintado como casco de navio: zarcão embaixo da linha-d'água e aço claro em cima. PORTOMAR em letras de estêncil e a âncora da marca. Em cima, quatro bocas de visita, passarela com corrimão e escada; embaixo, os tubos dos mangotes, a descarga com quatro engates (à direita), extintores, e o losango e o painel 33/1203 de gasolina. 17 mil triângulos. Gerador em `ferramentas/blender/carretas/gerar_tanque.py`.
   - **Encher:** o braço de enchimento (`mundo/cargas/braco_enchimento.gd`), na pista ao sul da moega. Parado embaixo dele (até 1,2 m ao longo, 0,8 m de lado e 8°), virado para qualquer lado, as tampas (`tampa_1` a `tampa_4`) abrem, cada braço vai à sua boca e desce, e as 25 t entram em 15 s. Andando, as tampas fecham.
   - **Via de serviço:** nova, de 7,5 m, entre a parada de caminhões e o posto (`Trecho.VIA_SERVICO`). Passa pela descarga, contorna a parada por trás e volta à avenida. O pátio da frente do posto ficou livre, porque é onde param os carros do encontro.
   - **Descarregar:** a descarga (`mundo/cargas/descarga_posto.gd`) fica à direita da via. Com os engates a até 5 m das bocas e 3 m da linha vermelha, K liga a mangueira em 2 s e o tanque esvazia em 15 s. Saindo com ela ligada, ela é recolhida.
   - **Save:** a carga, na seção `carretas`. Um save de antes ganha o tanque na vaga dele.
   - **Medido, Estrada antiga** (vazio e cheio): Älg 85,10 e 114,59 s; Amboss 86,76 e 118,73 s; Kabuto 84,37 e 117,63 s; Grizzly 85,57 e 113,22 s. Cheia, é a mais rápida das simples (`arrasto` 2,6 e centro de massa baixo).
   - **Teste novo** (`testes/tanque.tscn`): o Grizzly enche no pátio, descarrega no posto e dá a volta na via de serviço dirigindo; do pátio à avenida ele é posto no lugar.

   ![Tanque Portomar](imagens/carretas/tanque.png)
5. ✅ **Florestal Araponga** e as gruas (19 de dezembro de 2026), com a prévia aprovada por Thomas:
   - **Modelo:** esqueleto verde sem assoalho, com oito mesas de fueiros de ponta amarela (3,7 m do chão), painel de tela atrás da cabine com o emblema do pássaro, ARAPONGA em tábuas de proteção dos dois lados e a frase "SÓ PARO NA SERRARIA". 307 toras de eucalipto, assentadas uma a uma, presas por cintas. 21,7 mil triângulos. Gerador em `ferramentas/blender/carretas/gerar_florestal.py`; a marca, comum ao graneleiro, em `araponga.py`.
   - **Carga:** oito feixes (`feixe_1` a `feixe_8`) de 3.125 kg, em quatro baias de duas camadas: 1 a 4 embaixo, 5 a 8 em cima. As cintas (`cinta_1` a `cinta_4`) prendem só as baias cheias, e soltam para a grua trabalhar. Quem os mostra é a `CargaFeixes` (`veiculos/carreta/`).
   - **Gruas** (`mundo/cargas/grua_toras.gd`), na pista entre a tulha e a moega: a do **depósito** carrega e a da **serraria** descarrega. Parada ao lado (até 1,5 m ao longo, 1,4 m de lado e 10°), virada para qualquer lado, com ou sem cavalo, a carreta recebe um feixe a cada 3,5 s, uns 30 s para encher. Uma mesa de roletes traz ou leva os feixes. Se a carreta sai no meio, a grua devolve o que tem na garra.
   - **Peso:** entra quando a garra solta. A camada de cima sobe o centro de massa: o fator de estabilidade cai de 0,85 vazia para 0,48 cheia.
   - **Save:** a carga, na seção `carretas`. Um save de antes ganha a florestal na vaga dela.
   - **Medido, Estrada antiga** (vazia e cheia): Älg 84,75 e 119,53 s; Amboss 86,38 e 123,46 s; Kabuto 83,59 e 123,31 s; Grizzly 85,23 e 118,06 s. Cheia, é a mais lenta: a IA alivia nas curvas para não tombar.
   - **Teste novo** (`testes/florestal.tscn`): o Grizzly para nas duas gruas dirigindo.

   ![Florestal Araponga, cheia e vazia](imagens/carretas/florestal.png)
6. ✅ **Porta-contêiner Portomar,** o contêiner e o pórtico (19 de dezembro de 2026), com a prévia aprovada por Thomas:
   - **Carreta:** só o esqueleto, de longarinas cor de zarcão com reforços soldados e mesas azul-marinho, a 1,43 m do chão. Quatro travas giratórias de punho amarelo, guias na frente, PORTOMAR em estêncil com a âncora nos protetores laterais e a frase "MAR CALMO NÃO FAZ MARINHEIRO". 11,1 mil triângulos. Gerador em `ferramentas/blender/carretas/gerar_porta_conteiner.py`; a marca, comum ao tanque, em `portomar.py`.
   - **Contêiner:** um objeto à parte, de 40 pés (12,19 × 2,44 × 2,59 m), com as ondas da chapa em geometria, cantoneiras furadas e duas portas com varões. Quatro armadores inventados, cada um com a sua cor: Portomar (zarcão), Alísios (azul), Salinas (mostarda) e Maranta (verde). 6,3 mil triângulos. Gerador em `gerar_conteiner.py`.
   - **Um de cada:** Portomar, 24 t; Alísios, 18,5 t; Salinas, 12 t; Maranta, vazio, 3,8 t. Cada um é um `ModeloConteiner` (`veiculos/dados/conteineres/`): o jogo tinge os materiais `pintura_*` e mostra um dos `armador_1` a `armador_4`. Na carreta, ele soma o peso, a caixa de colisão e o arrasto (de 2,2 para 4,8).
   - **Terminal** (`mundo/cargas/portico_conteineres.gd`): um terreno novo, colado ao norte do pátio de cargas, com a pista do pórtico, a pilha de três colunas e dois andares e a vaga da carreta.
   - **K embaixo do pórtico:** até 1,5 m ao longo, 1 m de lado e 8°, virada para qualquer lado, com ou sem cavalo; o sinal da perna fica verde. As travas (`trava_1` a `trava_4`) giram 90°, o quadro de garras se alinha com a carreta e o contêiner assenta em 12 s. As travas fecham sozinhas. Com um na carreta, K o devolve em 18 s.
   - **Qual sai:** o que está na pilha há mais tempo, entre os de cima. O que chega vai para a coluna mais baixa, sem enterrar o próximo.
   - **Saindo no meio,** o pórtico desiste e o contêiner volta para a pilha. Ele não tem corpo enquanto está na garra.
   - **Estabilidade:** 1,10 vazia, 0,65 com o Maranta e 0,46 com o Portomar, parecida com a florestal cheia.
   - **Save:** o da carreta, na seção `carretas`; a pilha, na seção `conteineres`. O da garra conta na pilha. Um save de antes ganha a carreta na vaga dela e a pilha inicial.
   - **Medido, Estrada antiga** (vazio e com 24 t): Älg 84,05 e 117,76 s; Amboss 85,46 e 121,68 s; Kabuto 82,92 e 121,21 s; Grizzly 84,77 e 116,54 s. Vazia, é a mais rápida das simples.
   - **Teste novo** (`testes/conteiner.tscn`): o Grizzly vai da vaga ao pórtico, carrega, sai e, virado para o outro lado, devolve. Nele, nenhum contêiner some ou se repete.

   ![Porta-contêiner Portomar e os contêineres](imagens/carretas/porta_conteiner.png)
   **Corrigido depois da etapa 6:** solta do cavalo e carregada, a carreta andava sozinha uns 10 cm por minuto, porque o pneu só respondia à velocidade e o corpo fica um pouco inclinado sobre os pés; e todas balançavam sem parar, pouco para se ver. Agora, parada, cada roda e cada pé se agarram ao ponto do chão em que estão (`RodaVeiculo`, `Quadro.parado`). Em 5 minutos, a que mais anda muda 1 cm. Teste: `testes/parada.tscn`.
7. ✅ **Prancha rebaixada Transilha** (19 de dezembro de 2026), com a prévia aprovada por Thomas:
   - **Modelo:** azul da cegonha, com o assoalho de tábuas a 62 cm do chão, 6,5 m de comprimento e 2,6 m de largura. Na frente, o pescoço alto, mais estreito para livrar a cabine nas curvas, com o estepe, a caixa das correntes, dois giroflex, TRANSILHA e o emblema da ilha. Atrás, uma ladeira curta sobe à plataforma de chapa xadrez sobre as três rodas baixas. A placa CARGA ESPECIAL aparece com as rampas fechadas, e a frase é "LEVO ATÉ QUEM LEVA". 11,3 mil triângulos. Gerador em `ferramentas/blender/carretas/gerar_prancha.py`; a marca, comum ao baú, em `transilha.py`.
   - **Rampas:** `rampa_traseira` é o mesmo pivô da cegonha, com duas rampas de 3,1 m: -90° fecha, 19,2° chega ao chão.
   - **Vão livre:** 33 cm. Na Estrada antiga, ela raspa o assoalho na beira de dentro de um grampo, sem ficar presa.
   - **Um andar só:** `ModeloCarreta.tem_andar_de_cima` falso, e K só abre e fecha as rampas. `perfil_piso` diz a altura do piso ao longo dela (assoalho, ladeira e plataforma), para pôr as rodas no lugar certo no engate assistido.
   - **Leva caminhões** (`leva_caminhoes`): qualquer veículo do catálogo que não esteja puxando uma carreta. A carga dele (a areia do Jatobá, a caçamba do Angico) vai junto e conta no peso. A cegonha continua só para carros.
   - **K atrás dela:** com um basculante ou um poliguindaste, K perto da prancha mexe nas rampas dela, não na caçamba, desde que o implemento esteja recolhido.
   - **O corpo dos caminhões** agora sobe nas pontas (para-choque e traseira), para não raspar ao entrar na rampa. Em cima de uma carreta, eles usam uma **marcha reduzida**, para a frente e de ré, até 16 km/h: sem ela, o Jatobá com 21 t parava no meio da rampa. Fora dali, nada muda.
   - **Vaga:** no pátio de obras, junto da mureta sul, virada para a saída, com espaço atrás para subir. Um save de antes ganha a prancha nessa vaga.
   - **Estabilidade:** 1,85 vazia, a maior de todas, e 0,67 com o Jatobá de 21,4 t em cima.
   - **Medido, Estrada antiga** (vazia e com 25 t): Älg 88,60 e 108,94 s; Amboss 90,84 e 112,28 s; Kabuto 89,68 e 110,74 s; Grizzly 88,82 e 106,75 s. Vazia e comprida, ela balança a traseira nos grampos: com o Kabuto, dobra até 77°, como a cegonha. Com o centro de massa 90 cm mais atrás, fechava em L, e por isso ele fica em 6,5 m.
   - **Corrigido no caminho:** travar um veículo podia arremessar o conjunto, se a troca viesse antes da física da carreta no quadro. O lugar novo agora chega à física na hora.
   - **Peso dos carros travados:** contava na origem de cada um, mais alta que o centro de massa. Agora conta no lugar certo, e a cegonha com quatro carros fica mais firme e de 1 a 2,5 s mais rápida na Estrada antiga: Älg 90,48 s, Amboss 94,19 s, Kabuto 93,15 s e Grizzly 89,62 s. Os outros tempos não mudaram.
   - **Teste novo** (`testes/prancha.tscn`): o Jatobá com 13 t de areia sobe, trava, viaja com o Grizzly e desce de ré, com ela engatada e solta. Outros três caminhões, o Älg e o Sabiá também sobem e descem. Todo veículo do catálogo acha vaga no assistido, e o save guarda quem está em cima.

   ![Prancha rebaixada Transilha](imagens/carretas/prancha.png)

   ![Jatobá com areia subindo na prancha](imagens/prancha-embarque.jpg)
8. ✅ **Bitrem:** graneleiro primeiro, depois tanque, baú e florestal.
   - ✅ **Graneleiro Araponga** (20 de dezembro de 2026), com a prévia aprovada por Thomas: o contrário do simples, de tábuas verdes com faixas e fueiros creme. O nome só se lê inteiro com as duas engatadas: ARA e PONGA à esquerda, ARAPO e NGA à direita. O pássaro vai no primeiro vão. Atrás, a placa VEÍCULO LONGO e a frase "QUEM MANDA É A DA FRENTE".
   - **Medidas:** caixas de 5,4 m (a da frente) e 7,0 m, mais altas que a do simples (4,0 m do chão, contra 3,7). Cabem 17 t na da frente e 21 t na de trás, as 38 t do plano. Atrás da caixa, o chassi da frente desce e leva a quinta roda entre os dois eixos.
   - **Folga:** as duas dobram até 90° sem se tocar, também com 3° de inclinação entre elas. Na cabine do Grizzly, igual ao graneleiro simples: só as mangueiras, a partir de 54°.
   - 15,8 e 16,6 mil triângulos. Gerador em `ferramentas/blender/carretas/gerar_bitrem_graneleiro.py`, com as peças do `gerar_graneleiro.py`.
   - **Formar:** as duas esperam em fila no terminal de contêineres, com 4,5 m entre elas. T engata a da frente; de ré até a de trás, T forma o bitrem. T solta a de trás e, avançando, a da frente. Um save de antes ganha as duas nas vagas delas.
   - **Tulha:** com o meio do conjunto embaixo dela (até 1,6 m), as duas enchem juntas em 15 s. Só despejam as bicas que estão em cima de uma caixa (`ModeloCarreta.caixa_carga`). Também dá para encher uma de cada vez, com o meio dela embaixo da tulha.
   - **Moega:** cada carreta tem uma boca, a 6,45 m uma da outra. A grade cresceu de 6,8 para 8,4 m, e as duas cabem em cima dela: K abre as duas (`Carreta.usar_bocas_do_conjunto()`) e as 38 t escoam em 15 s. Com uma só em cima da grade, abre só essa.
   - **O prato segura de lado** (`ModeloCarreta.apoio_lateral`): a da frente leva mais da metade do peso na quinta roda, e só as rodas dela não a seguravam: cheia e sozinha com o Kabuto ou o Amboss, tombava numa curva. O fator de estabilidade conta essa parte, e a IA alivia. Nas outras carretas, nada muda.
   - **Os pés endurecem com o peso** (`AFUNDA_PES`, 8 cm): cheia e solta, a da frente ficava de nariz no chão. Vale para todas.
   - **K a pé do ponto de carga:** um caminhão sem carreta mexe primeiro na que está no pórtico, na moega ou na doca, e não numa estacionada mais perto.
   - **Estabilidade:** 0,71 vazio e 0,41 com 38 t; a da frente sozinha, 0,38 cheia. É o conjunto que mais pede calma nas curvas.
   - **Medido, Estrada antiga** (vazio e cheio): Grizzly com as duas, 86,13 e 126,48 s, com 49 t de carreta e carga e dobra de até 36°. Só com a da frente: Grizzly 83,69 e 110,58 s; Älg 82,36 e 110,68 s; Amboss 82,94 e 112,38 s; Kabuto 81,83 e 111,09 s.
   - **Teste novo** (`testes/bitrem.tscn`): o Grizzly forma o bitrem de ré, dá a volta até a tulha, enche, vai à moega e esvazia, dobrando no máximo 46°. O conjunto e a carga voltam do save, e um 4x2 não puxa as duas.

   ![Bitrem graneleiro Araponga](imagens/carretas/bitrem_graneleiro.png)

   ![Bitrem graneleiro no pátio de cargas](imagens/bitrem-graneleiro-patio.jpg)
   - ✅ **Tanque Portomar** (20 de dezembro de 2026), com a prévia aprovada por Thomas: pintado como um cargueiro, azul-marinho em cima, zarcão embaixo e a linha-d'água branca. O nome se parte em PORTO e MAR, nos dois lados, e só se completa com as duas engatadas; a âncora vai do lado do MAR e nas pontas. Atrás, a placa VEÍCULO LONGO, o painel 33/1203 e a frase "DOIS CASCOS E UM CAPITÃO".
   - **Medidas:** tanques de 5,5 m (o da frente) e 7,0 m, com o oval mais alto que o do simples (2,0 m, contra 1,64). Cabem 17 t de gasolina no da frente e 21 t no de trás. Cada um tem duas bocas de visita em cima e dois engates de descarga à direita; as quatro bocas, juntas, ficam perto dos quatro braços de enchimento.
   - **Folga:** as duas dobram até 90° sem se tocar, também com 3° de inclinação entre elas. Na cabine do Grizzly, só encostam a partir de 80°, como o tanque simples.
   - 12,8 e 11,8 mil triângulos. Gerador em `ferramentas/blender/carretas/gerar_bitrem_tanque.py`, com as peças do `gerar_tanque.py`; o que é comum aos bitrens (quinta roda, chassi da frente, eixos) fica em `bitrem.py`.
   - **Encher:** com o meio das quatro bocas no meio da pista (até 1,2 m), os quatro braços descem, um em cada boca, e os dois tanques enchem juntos em 15 s. Também dá para encher um de cada vez, com o meio dele no meio da pista: descem só os dois braços mais perto.
   - **Posto do Trevo:** cada tanque tem a sua mangueira, o de trás na primeira boca e o da frente na última (`DescargaPosto.Saida`). Uma linha azul nova na via marca onde param os engates do da frente; a vermelha continua a do tanque simples. K liga as duas e as 38 t descem em 15 s. Com um só ao alcance, liga só a dele.
   - **Vagas:** no terminal, ao norte do bitrem graneleiro, com 4,5 m entre os dois. Um save de antes ganha os dois nelas.
   - **Estabilidade:** 0,71 vazio e 0,43 com 38 t; o da frente sozinho, 0,40 cheio. Um pouco mais firme que o graneleiro.
   - **Medido, Estrada antiga** (vazio e cheio): Grizzly com os dois, 85,96 e 124,15 s. Só com o da frente: Grizzly 83,66 e 108,74 s; Älg 82,28 e 108,93 s; Amboss 82,88 e 110,82 s; Kabuto 81,75 e 109,73 s. Cheio, é uns 2 s mais rápido que o graneleiro, pelo ar e pelo centro de massa.
   - **Teste novo** (`testes/bitrem_tanque.tscn`): o Grizzly forma o bitrem de ré, enche no pátio, descarrega no posto e dá a volta na via de serviço dirigindo; do pátio à avenida ele é posto no lugar.

   ![Bitrem tanque Portomar](imagens/carretas/bitrem_tanque.png)

   ![Bitrem tanque no pátio e no posto](imagens/bitrem-tanque-posto.jpg)
   - ✅ **Baú Transilha** (20 de dezembro de 2026), com a prévia aprovada por Thomas: as faixas do baú simples correm as duas carretas e sobem no fim da de trás, que dali em diante é toda azul-escura, com as portas. O nome se parte em TRANS e ILHA, nos dois lados, e só se completa com as duas engatadas; o emblema vai depois de ILHA. Atrás, a placa VEÍCULO LONGO.
   - **Medidas:** baús de 5,4 m (o da frente) e 7,0 m, da altura do simples (4,1 m do chão). Cabem 10 paletes em 5 fileiras no da frente e 12 em 6 no de trás: 22, como no simples, mas pesados, perto de 1,75 t cada, para as 17 e 21 t do plano.
   - **A passagem:** o da frente nunca encostaria na doca, porque tem 3 m de chassi atrás do baú. Então ele tem uma porta de enrolar atrás, o de trás tem outra na frente, e uma chapa desce entre os dois assoalhos. K abre as portas do de trás; encostado, parado e reto (até 5° entre os dois, 10° no engate assistido), a passagem abre sozinha em 2 s. Saindo, tudo fecha.
   - **Na doca:** os paletes atravessam o de trás. Primeiro enche o da frente, depois o de trás, 38 t em uns 25 s; para descarregar, o contrário. Com paletes no de trás, o da frente não enche: a passagem está tomada, e o aviso diz. O da frente sozinho não usa a doca; o de trás sozinho usa, como um baú curto.
   - **Ré firme:** de ré, um bitrem dobra nas duas articulações, e nem um piloto automático o mantinha na linha até a doca. Agora, andando de ré, a de trás endireita aos poucos e fica firme com a da frente, e o conjunto se guia como uma carreta só (`Carreta._firmar_de_re()`). Vale para os três bitrens, no realista e no assistido; para a frente, nada muda.
   - **Vagas:** no terminal, ao norte do bitrem tanque, com 4,5 m entre os dois. A vaga do baú simples foi 32 m para leste, ainda alinhada com a baia de embarque, para o bitrem ter uma reta livre de 58 m até a doca. Um save de antes ganha os dois, e um baú parado na vaga antiga vai para a nova, com a carga.
   - **Os pés seguram a frente:** solta com paletes só na frente, uma carreta curta tombaria para a frente sobre os pés; o centro de massa conta pelo menos 30 cm atrás deles.
   - **Estabilidade:** 0,61 vazio e 0,42 com 38 t. Vazio, é o mais alto dos três.
   - **Medido, Estrada antiga** (vazio e cheio): Grizzly com os dois, 91,25 e 126,25 s. Só com o da frente: Grizzly 88,88 e 110,01 s; Älg 87,48 e 110,13 s; Amboss 87,76 e 111,90 s; Kabuto 86,79 e 110,84 s. Vazio, é uns 5 s mais lento que os outros bitrens, por causa do ar.
   - **Teste novo** (`testes/bitrem_bau.tscn`): o Grizzly forma o bitrem de ré, dá a volta pela pista da moega, endireita na linha do embarque e encosta de ré, dirigindo, a 40 cm do meio da baia. No desembarque, ele é posto na linha e dá ré 24 m.
   - **Folga:** as duas dobram até 90° sem se tocar, também com 3° de inclinação entre elas. Na cabine do Grizzly, igual ao baú simples: só as mangueiras, a partir de 53°.
   - 10,6 e 12,9 mil triângulos. Gerador em `ferramentas/blender/carretas/gerar_bitrem_bau.py`, com as peças do `gerar_bau.py`.

   ![Bitrem baú Transilha](imagens/carretas/bitrem_bau.png)

   ![Bitrem baú na doca, com a passagem aberta](imagens/bitrem-bau-doca.jpg)
   - ✅ **Florestal Araponga** (20 de dezembro de 2026), com a prévia aprovada por Thomas: o contrário da simples, de fueiros creme e tábuas verdes embaixo das toras. O nome só se lê inteiro com as duas engatadas, partido como no graneleiro: ARA e PONGA à esquerda, ARAPO e NGA à direita, com o pássaro na ponta da frente. Atrás, a placa VEÍCULO LONGO e a frase "UMA PUXA A OUTRA".
   - **Medidas:** 5,4 m de mesas na da frente e 7,0 m na de trás, com fueiros a 3,8 m do chão (os da simples, 3,7). Cada uma leva quatro feixes, em duas baias de duas camadas: 4,25 t cada na da frente e 5,25 t na de trás, para as 17 e 21 t do plano. 326 toras.
   - **As gruas:** com o meio do conjunto ao lado dela (até 1,5 m), a mesma grua atende as duas sem ele andar. No depósito, enche primeiro a da frente e depois a de trás, oito feixes em 29 s; na serraria, esvazia primeiro a de trás. Com o meio de uma delas ao lado, atende só essa. A garra e a mesa levam o feixe do comprimento da carreta da vez; se o que espera na mesa não serve, ele volta para dentro e vem o certo.
   - **Vagas:** no canto oeste do terminal, ao lado do bitrem graneleiro, com 4,5 m entre as duas. Um save de antes ganha as duas nelas.
   - **Estabilidade:** 0,72 vazio e 0,39 com 38 t: cheio, é o bitrem que mais pede calma nas curvas.
   - **Medido, Estrada antiga** (vazio e cheio): Grizzly com as duas, 84,18 e 127,42 s. Só com a da frente: Grizzly 82,16 e 112,28 s; Älg 80,82 e 112,40 s; Amboss 81,30 e 114,07 s; Kabuto 80,01 e 112,85 s. Vazio, é o mais rápido dos quatro bitrens; cheio, o mais lento, porque a IA alivia para não tombar.
   - **Teste novo** (`testes/bitrem_florestal.tscn`): o Grizzly forma o bitrem de ré, dá a volta pelo lado de fora do pátio e para nas duas gruas, dirigindo. Saindo no meio, ficam os feixes que entraram, também no save.
   - **Folga:** as duas dobram até 90° sem se tocar, também com 3° de inclinação entre elas. Na cabine do Grizzly, igual à florestal simples: só as mangueiras, a partir de 56°. Na simples, dois esquadros da primeira mesa atravessavam a quinta roda do cavalo; saíram do modelo.
   - 14,1 mil triângulos cada. Gerador em `ferramentas/blender/carretas/gerar_bitrem_florestal.py`, com as peças do `gerar_florestal.py`.

   ![Bitrem florestal Araponga](imagens/carretas/bitrem_florestal.png)

   ![Bitrem florestal na grua do depósito](imagens/bitrem-florestal-grua.jpg)
9. ✅ **Tráfego e IA** (20 de dezembro de 2026):
   - **Sorteio:** as onze carretas do catálogo rodam pela rodovia, cada uma com a sua frequência (`ModeloCarreta.frequencia`): graneleiro e baú, muito comuns; tanque e porta-contêiner, comuns; cegonha, florestal e os bitrens graneleiro e tanque, pouco comuns; prancha e os bitrens baú e florestal, raros. Uma carreta nova entra sozinha (`ModeloCarreta.carregar_todos()`).
   - **Bitrem:** sai inteiro, com o par dele (`ModeloCarreta.par`), e só com um cavalo 6x4.
   - **Carga:** 30% rodam vazias, 50% cheias e o resto com uma parte: grãos, paletes, gasolina, toras, um contêiner, carros na cegonha, um caminhão ou carro na prancha.
   - **Mais variedade:** duas carretas por faixa, e não uma. No fim da faixa, voltam outro cavalo e outra carreta; se o jogador pôs algo dele nela, é a mesma que volta. A troca pesa até 8 ms num quadro.
   - **Parada de caminhões:** uma segunda vaga, com uma carreta sorteada, ao lado da cegonha.
   - **O motorista freia a tempo:** ele olhava 45 m à frente, e um bitrem cheio precisa de quase 60 m para parar. Agora olha e freia conforme a velocidade, na inclinação da pista (a carga levanta o bico do cavalo, e ele olhava por cima dos carros). Todas param a uns 18 m da origem do carro parado, sem encostar.
   - **Corrigido no caminho:** parado e cheio, um bitrem engatado dobrava sozinho, até 32° em 15 s no do tanque, também com o jogador. O cavalo parado agora segura o lugar com a carreta (`Carro.segurando`), como as soltas já faziam: em 20 s, muda no máximo 0,2°.
   - **Custo:** uns 0,2 ms a mais por quadro de física, dos 8,3 disponíveis.
   - **Testes:** `testes/trafego_carretas.tscn`, novo, roda as onze cheias, com a parada atrás de um carro e a troca no fim da faixa; `testes/trafego.tscn` confere o sorteio; `testes/parada.tscn`, os bitrens engatados.
   - **Na ilha:** o tráfego dela ainda não tem caminhões nem carretas; entram quando o desenho de longe deles for mais leve.

   ![Bitrem tanque e graneleiro no tráfego da rodovia](imagens/trafego-carretas.jpg)

## Fica para depois

Fretes e pagamento (com a economia), peças da carreta, líquido e fogo no tanque, e o próximo cavalo 6x4.
