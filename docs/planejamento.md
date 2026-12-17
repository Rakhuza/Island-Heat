# Island Heat: planejamento do jogo

Godot • PC • 2 de dezembro de 2026

# Conceito e experiência do jogador

O jogador começa como corredor solo em uma ilha brasileira. Explorar a
cidade e preparar o próprio carro são o centro da experiência. As
rivalidades entre equipes dão continuidade à carreira: um piloto
encontrado em um posto pode se tornar adversário, companheiro ou o
primeiro recruta da futura equipe do jogador.

A série Need for Speed inspira a combinação de exploração,
personalização e rivalidade. Underground 2 é a referência escolhida para
a pilotagem. A proposta para os primeiros testes é uma direção arcade
responsiva, com diferenças perceptíveis de peso, aderência e retomada
entre preparações.

# A ilha e suas regiões

A ilha fictícia se inspira em Curitiba, São José dos Pinhais e na Serra
do Mar. Toda a sua extensão estará aberta desde o início. O contorno e a
divisão em cinco regiões estão definidos no mapa abaixo. A serra
atravessa a ilha em diagonal e separa o planalto do litoral.

**Escala.** As rodovias duplicadas somam 40 km. Com isso, a ilha mede
cerca de 13 × 8 km, com uns 59 km² de terra e cerca de 340 km de vias:
140 km de ruas asfaltadas, 70 km de avenidas, 40 km de estradas de
terra, 40 km de rodovias, 33 km de paralelepípedo, 6,5 km de Estrada
antiga e 11 km de alças. Na capital, os quarteirões têm uns 300 m de
lado. Os valores são medidos no desenho, à razão de 9 m por pixel.

**Relevo.** O planalto fica a uns 250 a 300 m junto à serra e desce
para oeste e para o sul até uns 100 m perto da costa, onde termina em
barrancos sobre o mar. A serra chega a cerca de 360 m nos morros e cai
em escarpa até a baixada, uma planície de 0 a 30 m com alguns morros
isolados. As vias mandam no relevo: nenhuma passa da rampa máxima do
seu tipo (7% nas rodovias, 8% nas avenidas e alças, 10% na Estrada
antiga, 12% nas ruas e no paralelepípedo e 14% na terra). O mapa de
relevo fica em `docs/imagens/relevo-ilha.png`.

**Capital no planalto.** Ocupa o oeste da ilha, cercada por um anel de
rodovia duplicada. Bairros, avenidas iluminadas e oficinas de
personalização. Quarteirões curtos permitem aprender atalhos. Uma
garagem de bairro e um encontro em um posto são candidatos para o início
da carreira. No norte da capital fica o autódromo da capital, um
circuito técnico de curvas lentas e frenagens fortes, sede de
campeonatos de clube e track days.

**Distrito industrial.** Fica ao norte, colado à capital e ligado a ela
por várias avenidas paralelas. Galpões, pátios e preparadoras inspirados
em São José dos Pinhais. Retas longas favorecem arrancadas, enquanto os
retornos entre galpões exigem frenagem e retomada. O aeroporto da ilha
fica no distrito, perto da divisa com a capital.

**Serra.** Faixa diagonal de mata do sudoeste ao norte da ilha, com
estradas sinuosas e mirantes. O mirante principal fica na Estrada
antiga, no fim da descida, já perto da baixada e de frente para o
litoral. Uma subida premia quem conserva velocidade nas curvas. Na
volta, a mesma estrada vira uma prova de descida com outros pontos de
frenagem.

**Vila da serra.** No alto da serra, a nordeste, fica um bairro de
padrão de vida mais alto, cercado de mata e estradas de terra, perto da
rodovia que cruza o norte da serra.

**Baixada e litoral.** Todo o sudeste, com três núcleos: a cidade
litorânea do sul, com o encontro da orla; o bairro portuário em volta do
porto, onde ficam o pátio da polícia e os leilões e por onde os
caminhões chegam ao cais por uma rua própria, saída da avenida do
bairro; e a península do nordeste, que leva ao autódromo da ponta. Esse autódromo é veloz e à
beira-mar, com retas longas, e também recebe a arrancada oficial.

**Zona rural.** O sudoeste, abaixo da capital. Plantações e uma rede de
estradas de terra e de paralelepípedo ligada à capital por uma única
avenida. Pouca vigilância, rachas em vicinais retas e um celeiro onde
pode aparecer um carro raro à venda.


**Vias.** A ilha tem uma hierarquia de vias com regras claras:

**Rodovias duplicadas.** Acesso controlado. O anel envolve a capital e
o distrito industrial. Do canto nordeste do distrito, a rodovia norte
cruza a serra até o entroncamento da baixada, de onde um ramo sobe a
península até o autódromo da ponta e outro segue pela costa até a
cidade litorânea. Do canto sudeste da capital, a rodovia da serra desce
pelo meio da mata até a mesma cidade litorânea. Com isso, as rodovias
formam uma grande volta pela ilha. Cada sentido tem a sua pista,
separada da outra por um canteiro. Os entroncamentos entre rodovias,
no canto sudeste da capital, no nordeste do distrito, no entroncamento
da baixada e na chegada à cidade litorânea, têm alças e não cruzam em
nível. Servem ao deslocamento rápido e à velocidade máxima, e
a polícia rodoviária é mais presente.

**Ligações com a rodovia.** Só se entra ou sai da rodovia pelas
ligações, os trevos e alças desenhados no mapa. Em qualquer outro
cruzamento a rodovia passa por cima, em um viaduto ou ponte, ou a rua
passa por baixo, em uma trincheira. Os viadutos e pontes estão marcados
no mapa com a via de baixo à mostra; neles a rodovia sobe em aterro e
passa a pelo menos 7 m da via de baixo.

**Avenidas.** As ruas principais da capital, do distrito e dos núcleos
do litoral, onde ficam a maior parte das ligações com a rodovia.

**Ruas asfaltadas.** A malha comum dos bairros. Conhecer as ruas que
cruzam a rodovia sem ligação permite despistar quem está nela, já que a
polícia sabe que só se sai da rodovia pelas ligações.

**Estrada antiga da serra.** Asfalto estreito e sinuoso que sai da borda
leste da capital, atravessa a serra pelo meio e desce até perto do
porto. Em um sprint da capital ao porto, o jogador escolhe entre a
rodovia, mais rápida e vigiada, e a estrada antiga, curta e perigosa.

**Estradas de terra.** Cobrem a zona rural e o interior da serra. Uma
delas sobe pela borda oeste da serra, e outra desce até a cidade
litorânea, criando um atalho de terra pouco patrulhado. Favorecem carros
com tração e suspensão alta.

**Paralelepípedo.** Ruas antigas calçadas que formam uma rede própria:
cobrem a zona rural, atravessam a serra em vários pontos até a baixada e
aparecem nas bordas da capital e do distrito. Têm pouca aderência e são
o piso do drift. Os cruzamentos em triângulo do mapa são entroncamentos
dessa rede.

Com isso, há quatro formas de descer a serra até o litoral, cada uma com
a sua preparação ideal: rodovia para potência, estrada antiga para
agilidade e frenagem, terra para tração e paralelepípedo para drift.

# Exploração, calendário e corridas

O relógio do jogo determina quando os eventos acontecem. A reputação
pessoal e o prestígio coletivo influenciam quem recebe convites e pode
competir. Um iniciante pode chegar à serra na primeira noite, assistir a
uma largada e conhecer pilotos que enfrentará mais adiante.

**Encontros abertos.** A proposta é que ocorram em locais e horários
recorrentes. O jogador pode descobrir um encontro seguindo carros
preparados e receber de outro piloto uma indicação para a próxima
oficina.

**Provas locais.** Sprints de ponto a ponto e circuitos de voltas são os
primeiros formatos propostos. As provas de entrada aceitam pilotos solo.
Uma seletiva, como uma subida em dupla, pode apresentar uma equipe antes
da decisão de entrar nela.

**Disputas coletivas.** Uma equipe rival pode propor um evento para
outra noite. Para o calendário, foram sugeridos um celular com os
horários já descobertos, a opção de adiantar o tempo na garagem e datas
alternativas para desafios importantes.

# Eventos legais e ilegais

A ilha terá dois circuitos de competição com regras, prêmios e riscos
diferentes. A proposta é separar a reputação em duas: a reputação de
rua, que abre equipes e rivais, e a reputação oficial, que atrai
patrocinadores. Um piloto pode ser lenda na serra e desconhecido no
autódromo.

**Eventos legais.** Autódromo, arrancada oficial, track days e
campeonatos de clube. O prêmio é menor, mas garantido, e não há risco de
perder o carro. As provas exigem inscrição e vistoria, com categorias
por potência. Patrocinadores oferecem desconto em peças em troca de
adesivos e podem pedir que o piloto evite rachas por um tempo.

**Eventos ilegais.** Rachas de rua, descidas da serra, pegas no porto e
apostas entre pilotos. O prêmio é alto e acontecem nos encontros
noturnos descobertos pelo celular e por indicações. Nos desafios maiores
é possível apostar o próprio carro.

**Polícia.** A proposta é um nível de calor por região. Correr muito em
um lugar o deixa vigiado por algumas noites e empurra os encontros para
outro ponto da ilha. Ser pego gera multa, perda de reputação ou
apreensão do carro, que vai para o pátio e precisa ser retirado mediante
pagamento.

**Aposta de carro e recompra.** O carro perdido em uma aposta vai para a
garagem do rival e pode ser recuperado depois. O jogador pode comprá-lo
do rival por um preço acima do mercado, que cresce com a rivalidade e
pode ser recusado por algumas semanas. Também pode desafiá-lo para uma
revanche, apostando outro carro ou uma quantia, ou disputar o lance se o
rival for pego e o carro for a leilão. Enquanto está com o carro, o
rival pode trocar pintura e peças. Recuperar um carro com história pode
render reputação de rua.

# Garagem e tuning

A proposta de abertura é começar com um carro usado. Prêmios de corrida
financiam peças, e o jogador pode repetir um percurso conhecido para
sentir o que mudou.

**Desempenho.** Cada carro sai de fábrica com o seu acerto, e o jogador
o adapta com peças e ajustes; não há preparação pronta para escolher.
Uma relação de marchas curta pode melhorar a saída das curvas de bairro,
mas fazer o carro atingir seu limite cedo na reta industrial. As peças
(motor, eletrônica, transmissão, chassi, pneus e freios, aerodinâmica e
nitro), os níveis, as marcas e os ajustes estão em `docs/tunagem.md`.

**Identidade visual.** Rodas, altura, pintura, adesivos e peças de
carroceria permitem reconhecer os carros nos encontros. Uma equipe pode
compartilhar um emblema enquanto cada piloto conserva suas cores e seu
estilo.

# O ciclo de uma sessão

Sair da garagem, encontrar uma prova explorando o bairro, disputar o
sprint e voltar com uma ideia de ajuste. Repetir a prova com outra
preparação permite comparar o carro. Seguir uma indicação recebida no
encontro leva a uma nova rota, oficina ou rival.

# Mercado: carros, leilões e garagens

**Venda de carros.** Concessionárias e lojas de usados na capital, além
de classificados no celular com vendedores particulares espalhados pela
ilha. Carros usados têm quilometragem, estado do motor e peças já
instaladas, boas ou ruins.

**Leilões.** O leilão do pátio vende carros apreendidos pela polícia,
inclusive de pilotos rivais. O leilão de colecionador oferece carros
raros em datas do calendário. Como o carro é avaliado apenas por fotos
ou por uma vistoria rápida, há risco de levar um problema escondido.

**Garagens.** Cada garagem tem localização, capacidade e estrutura. A
localização encurta o caminho até os eventos da região e serve como
ponto de partida. A capacidade define quantos carros cabem. A estrutura
comprável inclui elevador, dinamômetro, cabine de pintura e bancada de
motor; sem ela, o serviço é feito em oficina paga. Ao fundar a equipe,
uma garagem pode virar sede.

**Ciclo econômico.** Provas legais dão renda estável e rachas e apostas
dão renda arriscada. O dinheiro vai para peças, carros, leilões e
garagens. Multas, pátio, guincho e reparo são as perdas que equilibram o
lado ilegal.

# Dano e reparo

Bater tem consequência, mas nunca causa perda total. O pior caso é uma
pane com reparo pesado; o único jeito de perder um carro é apostá-lo.

**Dano estético.** Amassados, para-choque solto, vidro trincado, pintura
riscada e farol quebrado, que prejudica a visão à noite. Não afeta o
desempenho, mas chegar com o carro destruído a um encontro custa
reputação de rua, e um carro impecável conta pontos com patrocinadores.

**Dano mecânico.** Suspensão e direção, motor e arrefecimento, câmbio,
freios e pneus têm estado próprio. Com dano, o carro puxa para um lado,
perde potência ou superaquece, troca marchas mais devagar, freia mais
longe ou perde aderência. Preparações agressivas se desgastam mais
rápido.

**Pane.** Com um sistema perto do limite, o carro pode quebrar durante a
prova. Ele não volta rodando: o guincho é obrigatório até uma oficina ou
garagem. O reparo é caro e deixa o carro indisponível por um ou mais
dias do relógio do jogo, o que dá valor a um segundo carro e a garagens
maiores. Em um racha, a pane encerra a corrida e aumenta o risco de
apreensão se a polícia estiver por perto.

**Reparo.** A oficina paga é rápida e cara. Na própria garagem é mais
barato, mas exige a estrutura certa e consome tempo do relógio. Peças
usadas custam menos e já começam com desgaste. Um recruta mecânico reduz
o custo e o tempo de reparo da equipe. No autódromo o reparo está
incluído na inscrição; na rua, ninguém conserta nada pelo jogador.

**Kit de emergência.** Não repara qualquer dano. Resolve apenas o
básico: troca de pneu furado pelo estepe, para-choque amarrado, farol
trocado e reposição do arrefecimento. Motor, câmbio, freios, suspensão,
direção e panes só são resolvidos em oficina ou garagem. O kit é
consumível, cabe um ou dois no carro e é reposto em lojas de peças.

# Carros e marcas

Todos os carros são de marcas fictícias. Cada modelo tem peso, tração e
potencial de preparação, que indica quanto aceita de peças antes de
ficar instável.

**Vetra (Brasil).** Hatches leves e baratos, fáceis de preparar. Marca
do carro inicial.

**Montana Motores (Brasil).** Sedãs e cupês de tração traseira e motor
grande, fortes na arrancada.

**Brava (Brasil).** Fora-de-série artesanal e raro: carrocerias de fibra
sobre mecânica de outras marcas (motor a ar traseiro de origem Vetra, seis
cilindros de origem Montana). Poucas unidades na ilha: o cupê no celeiro
da zona rural, o esportivo de luxo no leilão de colecionador e o buggy na
cidade litorânea.

**Kaizen (Japão).** Ágil e de giro alto, feito para a serra.

**Steiner (Alemanha).** Estável e caro, forte no autódromo.

**Halvorsen (EUA).** Muscle cars de V8 grande, imbatíveis na reta e
pesados nas curvas.

**Bridger (EUA).** Jipes, picapes e utilitários de tração 4x4, fortes na
terra e lentos e inclinados nas curvas do asfalto.

**Ashcombe (Inglaterra).** Esportivos pequenos de fibra, feitos por uma
fábrica pequena: levíssimos, ótimos de curva e de freio, com uma parte
elétrica caprichosa que dá pane mais que a média quando o carro está
gasto.

**Castellani (Itália).** Superesportivos potentes, com manutenção e
reparo mais caros que a média.

**Ricci (Itália).** Populares de motor pequeno, leves e baratos, que
cabem em qualquer viela. As versões esportivas de fábrica têm giro alto
e pouca robustez para preparação forte.

**Lucienne (França).** Compactos de suspensão afinada, muito estáveis em
curva e frágeis quando preparados demais.

**Vernay (França).** Esportivos de rali, leves e de traseira nervosa,
fortes na terra e no paralelepípedo e pouco confortáveis.

**Hongxing (China).** "Estrela Vermelha": fábrica estatal de projetos
antigos. Carros pesados, lentos e simples, duros de quebrar e de conserto
barato, que aceitam pouca preparação. Os modelos têm nomes de montanhas
chinesas: o sedã popular Huashan, o jipe 4x4 Kunlun e a limusine oficial
Taishan.

**Morikawa (Japão).** O contraponto da Kaizen: engenharia ousada, com
turbo, tração integral e motor girando alto. Forte no rali e na terra. Os
modelos têm nomes de animais em japonês: o hatch Kitsune, o sedã de rali
Ookami e o cupê de motor central Taka.

Cada região favorece algumas marcas: Halvorsen e Montana no distrito
industrial, Kaizen, Lucienne e Ashcombe na serra, Steiner e Castellani no
autódromo, Bridger na zona rural e na vila da serra, Vernay nas redes de
terra e de paralelepípedo, Ricci nas ruas da capital e na cidade
litorânea, e Brava e Castellani nos leilões de colecionador. Para o
primeiro protótipo bastam três modelos: um Vetra usado, um Montana e um
Kaizen.

**Rivalidades de marca.** Carros de proposta parecida em marcas
diferentes são de propósito: cada par vira uma rivalidade, com
desempenhos que se equilibram por caminhos diferentes. Elas servem de
base para eventos de marca contra marca, rivais de IA fiéis a uma marca e
conversas nos encontros. As de agora:

- Hongxing Kunlun × Bridger Mesa: jipes 4x4 de lona. O chinês é lento e
  pesado e agarra mais na terra; o americano tem quase o dobro de motor.
- Morikawa Ookami × Vernay Izoard: rali japonês turbo de tração integral
  contra rali francês leve de tração dianteira.
- Morikawa Kitsune × Vernay Izoard e Lucienne Velours: hatches
  esportivos de tração dianteira, o japonês de giro alto contra os
  franceses.
- Morikawa Taka × Kaizen Hayate: a rivalidade de casa, no Japão. Os dois
  têm faróis escamoteáveis e ficam a poucos décimos um do outro na Estrada
  antiga. O Ashcombe Merlin e o Ricci Volpino, de motor central, entram
  nessa briga quando chegarem.
- Hongxing Taishan × Halvorsen Kingsnake: limusine oficial contra barca
  americana, os dois carros mais pesados do jogo.

**Vetra Sabiá (carro inicial).** Hatch de duas portas inspirado nos
populares brasileiros dos anos 80 e 90: linhas retas, faróis
retangulares, para-choques de plástico preto e rodas de aço com calota.
É o carro herdado com que o jogador chega à ilha. O modelo 3D segue o
estilo dos jogos de PS2, com poucos polígonos e detalhes em textura.

**Montana Tropeiro (carro do primeiro rival).** Cupê sem coluna dos anos
70, inspirado nos esportivos brasileiros de tração traseira: capô longo
com bossa e faixas pretas, teto de vinil, quatro faróis redondos na grade
e para-choques cromados. É o carro do Dimas, o primeiro rival.

**Kaizen Hayate (esportivo da serra).** Cupê japonês de três portas dos
anos 80: nariz em cunha com faróis escamoteáveis, que sobem à noite,
pintura em dois tons, vidro traseiro longo e inclinado, aerofólio e rodas
de oito raios. No protótipo, fica estacionado no encontro do posto.

**Vetra Carcará (sedã esportivo).** Irmão esportivo do Sabiá, na mesma
plataforma, inspirado nos sedãs esportivos brasileiros de duas portas do
começo dos anos 90, derivados de hatches: mesma frente e mesmas portas,
três volumes com porta-malas saliente, teto mais baixo e para-brisa mais
deitado, faróis duplos, para-choques na cor do carro com defletor preto e
faróis de neblina, tomadas de ar no capô, paralamas alargados, saias
laterais, friso com filete vermelho, painel traseiro fumê, escape duplo e
rodas de liga. É o carro de racha da Vetra, mais leve que o Sabiá.

**Vetra Seriema (picape compacta).** Derivada do Sabiá, com a mesma
frente, inspirada nas picapes pequenas brasileiras dos anos 80 e 90:
cabine simples, caçamba com o nome da marca estampado na tampa,
santantônio, protetores de caçamba, para-barros e rodas de aço pretas.
É a picape do interior, à vontade na zona rural e nas estradas de terra.

**Montana Boiadeiro (picape grande).** Picape média de tração traseira e
V8, inspirada nas picapes brasileiras do fim dos anos 70 e dos anos 80:
frente alta com grade cromada larga e faróis redondos, capô comprido,
cabine simples, caçamba funda com o nome da marca estampado na tampa,
lanternas verticais e para-choques cromados. Pesada e alta, forte na
reta e na arrancada, casa com o distrito industrial e a zona rural.

**Montana Capataz (sedã de frota).** Sedã de quatro portas e tração
traseira dos anos 80, na versão simples das frotas: três volumes, faróis
retangulares largos, para-choques cromados e rodas de aço com calotinha.
É o carro de polícia e de táxi da ilha: o giroflex com as faixas de
polícia e o luminoso de táxi são peças de estilo. Pode servir de base
para as viaturas da polícia quando ela entrar no jogo.

**Kaizen Arashi (roadster da serra).** Conversível japonês de dois
lugares e tração traseira do começo dos anos 90: nariz baixo com faróis
fixos finos e boca oval, cockpit aberto, capota de lona recolhida atrás
dos bancos e rodas de liga de sete raios. Leve e baixo, feito para as
curvas da serra. O hardtop é uma peça de estilo.

**Kaizen Kumo (van kei).** Furgãozinho japonês dos anos 90 de cabine
avançada: frente curta e quase reta, caixa alta e estreita, porta
corrediça, janelas em toda a lateral e rodas de aço brancas. Lenta e
alta, mas cabe em qualquer viela; serve para entregas. O bagageiro e o
kit de entregas são peças de estilo.

**Lucienne Brise (compacto popular).** Carrinho francês dos anos 70, de
teto alto e muita área de vidro: faróis redondos grandes, grade fina,
para-choques cromados com garras, tampa traseira quase em pé e rodas de
aço com calota inteira. Leve e barato, muito estável em curva e frágil
quando preparado demais. O teto solar de lona, o bagageiro cromado e os
faróis amarelos são peças de estilo.

**Lucienne Velours (sedã médio).** Sedã francês de quatro portas dos anos
90, feito para o conforto: linhas arredondadas, cintura em cunha, faróis
finos e largos, para-choques na cor do carro com faixa cinza e calotas de
plástico. Macio e muito estável em curva, mas pesado demais para levar
preparação forte. O teto solar de vidro e a aba de porta-malas são peças
de estilo.

**Lucienne Escapade (perua).** Break francesa dos anos 80, comprida e
prática: quatro portas, teto longo com barras de bagageiro, tampa
traseira quase em pé, faróis retangulares, para-choques e faixas laterais
de plástico preto. Suspensão macia e estável em curva. As bicicletas e a
caixa de teto são peças de estilo que apoiam nas barras de fábrica.

**Steiner Granit (sedã de turismo).** Sedã alemão de quatro portas do fim
dos anos 80, na versão de homologação para o campeonato de turismo:
paralamas quadrados alargados, defletor fundo, faróis duplos, aba de
porta-malas e rodas de raios cruzados. Firme, estável e caro; o carro do
autódromo. A asa de campeonato e o kit de corrida são peças de estilo.

**Steiner Marmor (cupê GT).** Cupê alemão de duas portas do fim dos anos
70, comprido e de motor dianteiro: capô longo com nariz de tubarão, quatro
faróis redondos, muito cromo (para-choques, molduras das janelas sem coluna,
friso lateral) e rodas de raios finos. Pesado, estável e confortável na
estrada; o carro caro de quem já subiu na vida. O teto de vinil e o kit
esportivo são peças de estilo.

**Steiner Basalt (perua executiva).** Perua alemã de quatro portas do
começo dos anos 90, rápida e discreta: linhas lisas, faróis largos, grade
estreita, revestimento cinza nas portas, barras de teto e rodas de disco.
Por fora, carro de diretor; por baixo do capô, um V8. É o sleeper de luxo
da Steiner. A aba de teto e o kit aerodinâmico são peças de estilo.

**Halvorsen Rattler (muscle car fastback).** Fastback americano de duas
portas do fim dos anos 60, de V8 grande: capô comprido com tomada de ar,
grade preta com faróis redondos nos cantos, teto que desce até a traseira
curta, escape quádruplo e pneus largos. Imbatível na reta e pesado nas
curvas; o carro do distrito industrial. As faixas de corrida e o kit de
arrancada (blower no capô) são peças de estilo.

**Halvorsen Kingsnake (cupê de luxo).** Cupê americano de duas portas do
meio dos anos 70, enorme: capô longo com mascote, grade cromada alta,
faróis quadrados, teto landau de vinil com janelinha de ópera, saias nas
rodas de trás e cromo para todo lado. O carro mais pesado da ilha; voa na
reta e sofre nas curvas. O estepe continental e os chifres texanos são
peças de estilo.

**Halvorsen Sidewinder (muscle hatch).** Muscle car americano de três
portas do fim dos anos 80: baixo e em cunha, faróis estreitos, capô com
bossa, teto T, vidro traseiro grande, saias pretas e lanternas em faixa de
ponta a ponta. A geração mais leve da Halvorsen e o carro de racha da
época. A asa alta e as faixas laterais são peças de estilo.

**Castellani Torre (GT dos anos 60).** Cupê italiano de duas portas do
começo dos anos 60, com V12 na frente e carroceria feita à mão: nariz
afinado, faróis redondos em nichos cromados, grade oval, saídas de ar nos
paralamas, traseira cortada e rodas raiadas. Raro, caro e de manutenção
mais cara ainda; a peça dos leilões de colecionador. O número de corrida
e o bagageiro de viagem são peças de estilo.

**Castellani Bastione (supercarro em cunha).** Supercarro italiano de duas
portas do meio dos anos 70, com V12 central: baixíssimo e anguloso, faróis
escamoteáveis, para-brisa quase deitado, entradas de ar enormes atrás das
portas e tampa do motor com venezianas. O carro de pôster da Castellani,
caro de comprar e mais caro de manter. A asa em V e os paralamas
alargados são peças de estilo.

**Castellani Rocca (supercarro de motor central).** Supercarro italiano
de duas portas do fim dos anos 80, com V12 central: largo e chato, faróis
escamoteáveis, entradas de ar enormes nas laterais cortadas por aletas,
grade preta sobre as lanternas e retrovisor alto de um lado só. O mais
moderno e o mais rápido da Castellani, com manutenção de carro de corrida.
A asa baixa e o kit de competição são peças de estilo.

**Brava Jaguatirica (cupê de fibra).** Fora-de-série brasileiro do começo
dos anos 70: carroceria de fibra feita à mão sobre mecânica de carro
popular, com o motor a ar atrás. Pequeno e baixíssimo, de frente lisa com
faróis redondos, fastback curto e tampa do motor com venezianas. Só o
buggy da marca é mais leve; são poucos, e o primeiro deve aparecer no celeiro da
zona rural. As faixas GT e o kit esporte são peças de estilo.

**Brava Onça (esportivo de luxo).** Fora-de-série brasileiro do meio dos
anos 80, em cunha, com seis cilindros de sedã grande na frente: faróis
escamoteáveis, teto solar, para-choques na cor do carro e dourado nos
detalhes (filete, emblemas e rodas). O carro do novo-rico dos anos 80;
aparece no leilão de colecionador. A persiana traseira e o kit turbo são
peças de estilo.

**Brava Maracajá (buggy de praia).** Buggy de fibra do fim dos anos 70,
sobre mecânica de carro popular com o motor a ar atrás, à mostra:
banheira aberta sem portas nem teto, paralamas altos, para-brisa baixo,
santantônio e pneus largos. Leve e à vontade na areia e na terra; o carro
da cidade litorânea e das estradas de terra até ela. A capota de lona e a
prancha de surfe com estepe são peças de estilo.

**Bridger Mesa (jipe curto).** Utilitário americano de duas portas do
começo dos anos 70, curto e quadrado: grade reta com faróis redondos,
para-brisa que rebate, capota de lona ou teto rígido removível,
para-choques de aço, estepe pendurado na traseira e pneus de cravo.
Tração 4x4 e entre-eixos curto: ágil na terra, mas inclina e sacode nas
curvas rápidas do asfalto. O guincho dianteiro e o rack de teto com
faróis de milha são peças de estilo.

**Bridger Badlands (picape 4x4).** Picape americana de cabine estendida
do meio dos anos 80, com V8 e tração 4x4: frente larga com grade em
grelha e faróis retangulares duplos, suspensão elevada, alargadores nos
paralamas, caçamba com o nome da marca estampado na tampa e pneus
grandes de terra. Mais lenta que a Montana Boiadeiro no asfalto e muito
melhor fora dele; a picape das estradas de terra e da zona rural. A
barra de luzes no teto e o snorkel são peças de estilo.

**Bridger Timberline (utilitário de luxo).** Utilitário americano de
quatro portas do fim dos anos 80, comprido e caro: painéis laterais
imitando madeira, muito cromo, faróis quadrados, barras de teto e rodas
de liga raiadas. Tração 4x4, macio e pesado; o carro dos moradores da
vila da serra, que sobe as estradas de terra sem sujar o couro dos
bancos. O bagageiro de teto e o protetor de grade são peças de estilo.

**Ashcombe Wren (roadster minimalista).** Roadster inglês de dois lugares
dos anos 60, quase só chassi e motor: carroceria de alumínio estreita,
nariz curto com faróis redondos soltos, paralamas de moto separados da
carroceria, sem portas nem teto e para-brisa baixinho. Um dos carros mais
leves da ilha, freia e contorna como poucos, mas os faróis pequenos
iluminam pouco à noite. A capota de lona e o kit de corrida são peças de
estilo.

**Ashcombe Lapwing (shooting brake).** GT inglês de três portas do meio
dos anos 70, de fibra: frente longa e baixa com quatro faróis redondos,
teto comprido que termina numa tampa traseira toda de vidro, cintura alta
e rodas de liga de cinco raios. Seis cilindros na frente; mais pesado que
os irmãos e o mais confortável da marca na estrada, com a mesma elétrica
caprichosa. As faixas laterais e o bagageiro de teto são peças de estilo.

**Ashcombe Merlin (cupê de motor central).** Esportivo inglês de duas
portas do começo dos anos 80, de fibra e em cunha: faróis escamoteáveis,
para-brisa inclinado, aletas pretas nas janelas atrás das portas e
quatro cilindros turbo atrás dos bancos. Um supercarro de bolso: bem
menos potente que um Castellani, mas leve e afiado na Estrada antiga. O
turbo demora a encher. A asa traseira e as faixas com o nome da marca
são peças de estilo.

**Ricci Grillo (microcarro).** Carrinho italiano de duas portas dos anos
60, minúsculo e arredondado: frente lisa sem grade, faróis redondos
saltados, teto de lona que enrola até a traseira, dois cilindros a ar
atrás e rodas pequeninhas. O carro mais lento da ilha e o que melhor
passa nas vielas da capital; preparado, vira uma brincadeira de giro
alto. A tampa do motor entreaberta e o bagageiro sobre ela são peças de
estilo.

**Ricci Calabrone (hatch turbo).** Hatch italiano de três portas do fim
dos anos 80, quadrado e alto, na versão turbo de fábrica: faróis
retangulares, grade com filete vermelho, para-choques pretos com
defletor e faróis de neblina, faixas laterais com o nome da versão e
rodas de liga. Barato, leve e muito rápido para o tamanho, mas o motor
pequeno sofre com preparação forte; o carro de racha das ruas da
capital. O aerofólio de teto e as faixas de rali são peças de estilo.

**Ricci Volpino (targa de motor central).** Pequeno esportivo italiano de
dois lugares do meio dos anos 70: cunha baixa, faróis escamoteáveis,
teto targa que se guarda no capô dianteiro, para-choques pretos e motor
de carro popular atrás dos bancos. O motor central mais barato da ilha:
pouca potência, mas equilíbrio de carro caro. O teto rígido na cor do
carro e o bagageiro sobre a tampa traseira são peças de estilo.

**Vernay Galibier (berlinette de rali).** Cupê francês de duas portas do
começo dos anos 70, pequeno e baixo, de fibra sobre chassi tubular, com
o motor atrás do eixo traseiro: frente arredondada com quatro faróis
redondos, teto curto, traseira caída com tomadas de ar e rodas de liga
estreitas. Leve e nervoso, gira de traseira com facilidade; o carro das
descidas de paralelepípedo. Os faróis de rali extras e o número de prova
são peças de estilo.

**Vernay Turini (hatch de motor central).** Hatch francês de três portas
do começo dos anos 80, na versão de homologação para o rali: carroceria
de compacto popular com o motor turbo no lugar do banco de trás,
paralamas traseiros enormes com entradas de ar, defletor fundo e rodas
largas. Raro e caro, rápido na terra e traiçoeiro no limite. O painel de
faróis de rali e os para-barros são peças de estilo.

**Vernay Izoard (hot hatch).** Hatch francês de três portas e tração
dianteira do meio dos anos 80: linhas retas, faróis retangulares, filete
vermelho nos para-choques, saias pretas e rodas de liga. A porta de
entrada da Vernay, barato e bom em tudo, de traseira solta quando se tira
o pé na curva. O teto solar e os adesivos de rali são peças de estilo.

# Caminhões e carretas

Todo veículo é jogável e pode aparecer no mundo, os caminhões também.
Eles são realistas, e os carros continuam com pegada arcade: o caminhão
acelera conforme o peso, freia mais longe carregado e pode tombar numa
curva rápida demais. O plano completo está em [caminhoes.md](caminhoes.md).

São cinco marcas fictícias, só de caminhões, uma de cada origem e com
frequências diferentes na ilha: **Imbuia Diesel** (Brasil, estatal do
Paraná, a mais comum), **Harlan** (EUA, montada no Brasil, comum),
**Norrvik** (Suécia, pouco comum e cara), **Tetsuyama** (Japão, rara,
importada) e **Eisenhardt** (Alemanha, pouco comum e cara, a caminho). Os primeiros caminhões são o **Imbuia Peroba**, médio bicudo
de carroceria de madeira; o **Harlan Coyote**, leve bicudo; o **Norrvik
Älg**, cavalo mecânico V8; e o **Tetsuyama Kame**, leve cara-chata com
plataforma de guincho. Além do Älg, puxam carreta o **Harlan Grizzly**
(6x4, o mais forte) e, a caminho, o **Eisenhardt Amboss** (o que mais
freia) e o **Tetsuyama Kabuto** (o mais ágil).

A carreta é um veículo próprio: o cavalo engata e desengata, e ela fica
onde foi deixada. A primeira é a **cegonha**, que leva os carros do
jogador e outros, entre garagens, da concessionária e do leilão. O
engate e a subida dos carros na cegonha podem ser realistas ou
assistidos, à escolha do jogador.

Os caminhões usam a mesma tunagem dos carros, com o que serve num
diesel: no lugar da ignição e do módulo entra a bomba injetora, os
turbos servem e o nitro não.

# Carreira, reputação e prestígio

**1. Corredor independente.** O jogador começa solo. Resultados em
provas individuais e desafios constroem sua reputação pessoal. Ele já
pode conhecer as equipes e explorar os locais onde elas se reúnem.

**2. Acesso às equipes.** O primeiro marco de reputação abre convites
para seletivas. O jogador pode representar uma equipe existente,
permanecer nela durante a carreira ou continuar independente.

**3. Fundação da própria equipe.** Com reputação pessoal alta, o jogador
pode fundar uma equipe, vindo da carreira solo ou de outra equipe.
Escolhe nome, cores e emblema, recruta corredores pela ilha e decide
quem disputa cada prova.

A reputação acompanha o piloto quando ele muda de equipe. Cada equipe
conserva o prestígio obtido pelos seus integrantes. Uma equipe
recém-fundada começa seu próprio histórico. Resultados coletivos abrem
convites para disputas maiores e atraem corredores mais experientes.

# Recrutamento e rivalidades

A proposta é dar a cada corredor recorrente um carro reconhecível, uma
especialidade e uma condição de recrutamento. Uma piloto da serra, por
exemplo, pode pedir que o jogador a acompanhe em uma descida antes de
aceitar o convite.

Em uma disputa com duas etapas, o fundador pode assumir a arrancada e
escalar a especialista para o circuito. Uma vitória individual rende
reputação ao piloto. A soma das colocações decide o resultado da equipe
e afeta seu prestígio.

# História do modo carreira

O modo carreira terá uma narrativa com trama criminal, acompanhando os
três estágios da carreira. O carro inicial é herdado de alguém próximo
que corria na ilha, o que dá peso sentimental a arriscá-lo em uma
aposta.

**Ato 1: o novato.** O jogador chega à ilha com o carro herdado. Na
primeira noite na serra, assiste a uma largada e vê de perto a equipe
dominante da ilha. O ato termina quando ele ganha nome nas ruas e recebe
o primeiro convite para uma seletiva.

**Ato 2: a equipe.** O jogador entra em uma equipe ou segue sozinho.
Descobre que a equipe dominante tem ligação com o pátio da polícia e com
os leilões, e usa isso para tomar carros de rivais apreendidos. A
história de quem deixou o carro começa a aparecer: o que aconteceu com
essa pessoa e por que ela parou de correr.

**Ato 3: a própria equipe.** O jogador funda sua equipe, recruta pilotos
pela ilha e disputa território até o desafio final contra a equipe
dominante, uma disputa em várias etapas valendo o principal ponto de
encontro da ilha.

**Antagonista.** O líder da equipe dominante, um ex-piloto lendário que
hoje corre pouco e controla muito, ligado ao passado do carro herdado. A
polícia, o pátio e os leilões fazem parte da trama.

# Primeiro protótipo proposto para PC

O trecho do protótipo foi feito sobre a versão antiga do mapa e não
segue a escala nem o traçado atuais. Ele serve para testar pilotagem,
rotas e preparações, e a ilha definitiva será construída a partir do
mapa atual.

O primeiro trecho jogável representa um bairro na borda da capital,
com uma entrada para a Estrada antiga e um atalho de terra. Em uma área
pequena, ele reúne a saída do bairro, a mudança de aderência ao entrar
na terra e as primeiras curvas da serra, e já representa a identidade
da ilha antes da construção do mapa inteiro.

**Pilotagem.** Um carro, uma garagem e o trecho de bairro do canto
sudeste da capital. Testar retas, frenagens e curvas com teclado e
controle, e a passagem por baixo da Rodovia da serra por uma trincheira.

**Exploração e tuning.** Adicionar um encontro perto do trevo da Rodovia
da serra, um rival e um sprint de 1 a 2 minutos por rota, da garagem até
um mirante na Estrada antiga. Uma rota segue pelo asfalto sinuoso da
Estrada antiga; a outra sai pela avenida até o Atalho de terra e sobe
por uma ligação curta de terra até o mesmo mirante. Os carros de pneu de
rua e suspensão baixa vencem no asfalto, e os de pneu misto e suspensão
alta, como a picape Seriema, na terra. Verificar se o jogador percebe a
mudança de aderência e quer experimentar a outra rota.

**Equipe.** Adicionar um piloto recrutável e uma disputa em dupla para
avaliar se a escalação muda a estratégia.

**Multiplayer.** Fica para uma fase posterior, mas é uma direção
promissora. As disputas em equipe, com escalação e soma de colocações,
devem ter regras claras para que possam virar disputas entre jogadores
sem refazer o sistema.

Ficam em aberto os valores e ganhos de reputação e prestígio e o papel
de território e ranking nas rivalidades entre equipes.
