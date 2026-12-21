# Island Heat

Jogo de corrida de rua numa ilha brasileira fictícia, feito na Godot. Este repositório traz o protótipo do primeiro trecho jogável e os documentos de planejamento.

- [Planejamento do jogo](docs/planejamento.md): história, ilha, marcas, carreira
- [Plano de desenvolvimento](docs/desenvolvimento.md): arquitetura, convenções e fases
- [Os carros](docs/carros.md): os 35 carros, por marca, e como os modelos são feitos
- [Personalização](docs/personalizacao.md): pintura e peças de estilo
- [Mapa da ilha](docs/imagens/mapa-ilha.png)

![Mapa da ilha](docs/imagens/mapa-ilha.png)

## Protótipo do primeiro trecho jogável

Feito para a **Godot 4.7** (testado na 4.7.1), com o renderizador Forward+ e a física **Jolt**.

### Como abrir

1. Abra a Godot 4.7, clique em **Importar** e escolha o arquivo `project.godot` desta pasta.
2. Aperte **F5** para jogar.

### Menu inicial e showroom

O jogo abre no **menu inicial**, com o seu carro (o último escolhido na garagem) girando num palco ao fundo:

- **Iniciar** leva ao trecho, na garagem.
- **Showroom** mostra os 35 carros como saem de fábrica, um de cada vez e agrupados por marca (dentro de cada marca, do mais antigo ao mais novo; os caminhões no fim), com marca, massa, alimentação, pneu de fábrica, potencial de preparação, cor e descrição. Setas para os lados trocam de carro, para cima e para baixo pulam para o primeiro carro da marca anterior ou seguinte, o painel diz qual carro da marca e qual marca está à vista, N alterna dia e noite (à noite os faróis escamoteáveis abrem), arrastar com o mouse gira a câmera, a roda aproxima e Esc volta ao menu. Os botões na tela fazem o mesmo.
- **Ilha (prévia)** é um passeio livre pela ilha inteira, com o seu carro (veja abaixo).
- **Engate: realista / assistido** escolhe como a carreta engata (veja **Carreta** abaixo). Fica salvo.
- **Sair** fecha o jogo.

Teclado, controle (direcional e A) e mouse funcionam no menu.

### O que tem no trecho

O trecho fica na borda sudeste da capital, em blocos simples (graybox):

- **Garagem**, no fim de uma rua de bairro, com prédios e postes.
- **Rodovia da serra** em viaduto. As ruas passam por baixo, sem acesso a ela.
- **Trevo**: a avenida ao norte da garagem segue para leste até uma alça que sobe para a rodovia. Pelas regras da ilha, só avenidas têm acesso às rodovias. A rodovia ainda termina em barreiras nas duas pontas.
- **Posto do trevo**, ao lado da alça: cobertura, bombas e loja. À noite é o ponto de encontro.
- **Parada de caminhões**, a oeste do posto: uma cegonha com três carros dos outros e dois caminhões estacionados, sorteados a cada sessão (as marcas mais comuns aparecem mais: Imbuia, depois Harlan, Norrvik e, rara, a Tetsuyama). Dá para engatar essa cegonha com o Älg, mas os carros nela não são seus.
- **Caminhões na rodovia:** seis caminhões sem carreta andam no viaduto, três em cada sentido (a oeste para o norte, na mão da alça do trevo), freiam para quem está à frente e, no fim da rodovia, dão lugar a outros.
- **Pátio de obras**, no fim das ruas a oeste da garagem: chão de terra, três silos (terra, areia e pedra), espaço para despejar a caçamba do basculante e as caçambas de entulho, junto da mureta norte. A prancha Transilha espera junto da mureta sul.
- **Pátio de cargas**, a noroeste da garagem, no fim da rua ao norte dela e de uma rua de acesso própria: a tulha de soja com quatro bicas, três silos, a moega coberta, o armazém com a doca de duas baias, o braço de enchimento de combustível com dois tanques de armazenagem, as duas gruas de toras, o terminal de contêineres com o pórtico, ao norte, e o graneleiro, o baú, o tanque, a florestal, o porta-contêiner e, no terminal, os bitrens graneleiro e tanque, que esperam nas vagas deles.
- **Via de serviço e descarga do Posto do Trevo:** sai da avenida entre a parada de caminhões e o posto, passa pelas bocas dos tanques dele e contorna a parada, de volta à avenida.
- **Estrada antiga** (asfalto): segue em frente pela rua da garagem, passa sob a rodovia e sobe a serra em curvas, com um cotovelo fechado perto do fim.
- **Atalho de terra**: desce pela avenida ao sul, vira terra, passa sob a rodovia e sobe por um caminho mais direto.
- **Mirante**: o ponto de chegada das duas rotas.

O **sprint** começa quando o carro sai da garagem e termina no mirante. O jogo registra o melhor tempo de cada carro em cada rota.

**Relógio:** a hora anda sozinha (um dia do jogo dura 24 minutos) e muda o céu, o sol, a lua e os postes. A sessão começa às 18h30. Parado na garagem, H passa uma hora.

**Encontro e rival:** entre 19h e 2h, o pessoal se encontra no posto do trevo. Lá está o Dimas, encostado num Montana Tropeiro azul. Pare perto dele e aperte E: ele desafia você e passa a esperar na sua garagem. Daí em diante ele larga ao seu lado e vai sempre pela Estrada antiga, chegando ao mirante em cerca de 60 s; para ganhar dele é preciso escolher bem a rota e o carro. O desafio fica salvo. O painel de chegada mostra a colocação. Os carros batem uns nos outros.

### A ilha (prévia)

A ilha inteira, 14 × 9 km, com o relevo gerado a partir do mapa (`ferramentas/mapa/gerar_relevo.py`) e montada no plugin **Terrain3D** (incluído em `addons/terrain_3d/`, para Windows e Linux). É graybox, sem placas: as vias são malhas com a largura do seu tipo, faixas pintadas e meio-fio nas ruas e avenidas, calçadas e postes nas ruas e avenidas (a luz acende à noite, com janelas acesas nos prédios), e as construções são caixas (prédios na capital, mais altos no centro e nas avenidas, galpões no distrito e no porto, casas na vila da serra e no litoral, sítios na zona rural). Servem para sentir as distâncias, as rampas e a serra. O carro sai de uma rua da capital, perto da serra. O piso muda de verdade: asfalto nas rodovias, avenidas, ruas e Estrada antiga, paralelepípedo e terra nas vias da serra, grama fora delas. Nos viadutos e pontes marcados no mapa, a rodovia passa num tabuleiro com mureta, uns 7 m acima da via de baixo.

Não há corrida nem encontros. R reposiciona, G volta à largada, H passa uma hora e Esc volta ao menu. Cair no mar devolve o carro à última via por onde passou.

Para mudar o relevo, as cores ou a largura das vias, edite as constantes do `gerar_relevo.py` e rode `python3 ferramentas/mapa/gerar_relevo.py` (precisa de numpy, scipy, scikit-image e Pillow); depois, rode `python3 ferramentas/mapa/gerar_predios.py`, que espalha as construções ao longo das vias novas (as regras de cada região ficam nas constantes dele), e `python3 ferramentas/mapa/gerar_gps.py`, que desenha o mapa do mini mapa e do mapa grande (Tab) e grava os nomes dos lugares. O jogo lê os arquivos novos de `assets/terreno/` na próxima vez que abrir a ilha.

![Relevo da ilha](docs/imagens/relevo-ilha.png)

### Controles

| Ação | Teclado | Controle |
|---|---|---|
| Acelerar / frear e ré | W / S ou setas | RT / LT |
| Direção | A / D ou setas | Analógico esquerdo |
| Freio de mão | Espaço | A |
| Nitro (com o kit instalado) | Shift | X |
| Garagem: carro, pintura e peças (parado na garagem) | M | Start |
| Reposicionar na estrada | R | Y |
| Voltar à garagem | G | Back |
| Trocar câmera | C | RB |
| Acender / apagar faróis | L | Direcional para cima |
| Ligar / desligar o giroflex (ambulância e bombeiros) | J | Analógico esquerdo (apertar, L3) |
| Falar (parado num encontro) | E | B |
| Esperar uma hora (parado na garagem) | H | LB |
| Engatar / desengatar a carreta (caminhão com quinta roda) | T | Analógico direito (apertar, R3) |
| Rampas da carreta (parado perto dela) caçamba do basculante ou braços do poliguindaste (parado) | K | Direcional para a direita |
| Trocar de veículo (parado perto de outro seu) | F | Direcional para a esquerda |

**Faróis:** L / direcional para cima liga e desliga as luzes e abre/fecha os faróis escamoteáveis. Antes do primeiro toque, acompanham o horário do jogo; depois, a escolha manual permanece nesta sessão, inclusive ao trocar carro ou peças. As luzes de freio continuam funcionando ao frear.

**Câmeras:** C / RB alterna entre perseguição, interna, frontal (olhando a dianteira), capô junto ao para-brisa e livre. Na livre, W/S/A/D ou setas / analógico esquerdo movem a câmera; Espaço e Shift / RT e LT sobem e descem. Arraste com o botão direito do mouse / use o analógico direito para olhar. O carro fica sem comandos de direção e aceleração até sair da câmera livre; a simulação continua.

**Garagem:** parado na vaga, aperte M para abrir o menu. Setas para cima e para baixo escolhem a linha (Carro, Pintura, Aerofólio, Aros, Faróis, Lanternas e, em azul, as 24 categorias de peças de desempenho; a lista rola), e setas para os lados mudam o valor, com a câmera girando em volta do carro. Carro, pintura e peças de estilo mudam na hora. Nas peças de desempenho, as setas escolhem o nível (ou o composto, nos pneus) e a marca, o detalhe mostra a peça, o rendimento da marca, o preço e o potencial que ela consome (cada carro aguenta um tanto; acima disso fica instável e perde aderência), e Enter instala; a peça que sai vai para o estoque da garagem e pode voltar a qualquer carro em que sirva. No fim, em verde, os ajustes (altura, firmeza, equilíbrio das barras, relação final, balanço de freio, travamento do autoblocante, ângulo da asa, vazão do nitro, giro de largada e, nos integrais, tração): as setas mudam na hora, até onde a peça que os destrava deixa. O detalhe mostra a ficha do carro antes e depois de cada peça ou ajuste. Esc sai. Os 35 carros e todas as peças estão livres por enquanto (os preços aparecem, mas ninguém cobra). Cada carro guarda a sua pintura (paleta de 15 cores de época ou a de fábrica), as suas peças de estilo e de desempenho, e o carro escolhido e o estoque ficam salvos.

**Peças de estilo** (só aparência, menos a linha Aerofólio, em que asas e kits dão pressão aerodinâmica e o que fica para fora do carro dá arrasto, e os aros, que pesam mais ou menos que a roda de série): dois aerofólios, dois conjuntos de faróis e dois de lanternas para cada carro (a Seriema usa os faróis do Sabiá), e quatro aros que servem em todos. Uma peça nova é só um `.tres` em `veiculos/dados/pecas_visuais/<categoria>/` e o seu `.glb`; os detalhes estão em [docs/personalizacao.md](docs/personalizacao.md).

**Carreta:** a cegonha Transilha fica estacionada no pátio a oeste da garagem, sobre os pés de apoio. Com um cavalo mecânico (Norrvik Älg, Harlan Grizzly, Eisenhardt Amboss ou Tetsuyama Kabuto), dê ré até o pino-rei da carreta ficar sobre a quinta roda (no engate realista, a menos de meio metro e alinhado; no assistido, basta parar a uns 3 m) e aperte T. Engatada, a carreta segue o caminhão e freia junto. Parado, T desengata: os pés descem e ela fica onde foi deixada. Com qualquer carro parado perto da cegonha, K passa pelas posições das rampas (recolhidas, para o andar de cima, para o andar de baixo); com as rampas abertas, os carros sobem dirigindo e andam nos dois andares. Andando, as rampas recolhem sozinhas. Onde ficou a carreta e as rampas ficam salvos.

**Trocar de veículo e levar carros na cegonha:** parado, F passa para o veículo seu mais perto (até uns 10 m), e o que você deixa fica estacionado ali, com o freio de mão (um cavalo fica com a carreta engatada). Para levar um carro: estacione o Älg engatado na cegonha, pegue o carro na garagem, abra as rampas (K), suba dirigindo, pare e aperte F. O carro fica travado na cegonha (a massa dele soma na carreta) e você vai para o caminhão. Para tirar: parado, abra as rampas e aperte F no caminhão; você entra no carro travado mais atrás do andar aberto e desce de ré. No engate assistido, basta parar atrás da cegonha com as rampas abertas e apertar F: o carro vai para a primeira vaga livre do andar aberto; e, ao tirar, ele aparece no chão atrás da carreta. Quantos carros cabem depende do comprimento deles. Cada carro é um só: escolher na garagem um que ficou no mundo o traz de volta. Trocar de veículo no meio do sprint cancela a prova. Os veículos estacionados e os carros na cegonha ficam salvos; ao abrir o jogo, você está na garagem com o último veículo que dirigiu.

![Cegonha Transilha](docs/imagens/carretas/cegonha.png)

**Basculante e pátio de obras:** o Imbuia Jatobá carrega terra, areia e pedra no pátio de obras, no fim das ruas a oeste da garagem. Pare com a caçamba embaixo da bica de um silo, dentro das faixas amarelas: ela enche em 9 segundos, e dá para sair antes. Cheio, o caminhão pesa 2,5 vezes mais, demora a embalar e freia mais longe. Parado em qualquer lugar plano, K ergue a caçamba e o material cai num monte, que fica no mundo; K de novo desce. Num terreno torto, erguer a caçamba cheia tomba o caminhão. A carga e os montes ficam salvos.

![Imbuia Jatobá despejando areia no pátio de obras](docs/imagens/patio-obras.jpg)

**Graneleiro e pátio de cargas:** o graneleiro Araponga leva até 26 t de soja. Engate-o no pátio de cargas (T, com um cavalo mecânico), vá para o oeste pela pista do norte e pare com ele embaixo da tulha: a lona enrola e ele enche em 15 segundos, de ponta a ponta, e dá para sair antes. Andando, a lona fecha. Cheio, o conjunto passa de 40 t: demora a embalar, sobe a serra devagar e freia longe. Para descarregar, pare com as bocas do fundo em cima da grade da moega, na pista do meio, e aperte K. Se você sair com elas abertas, elas fecham. A carga aparece no painel e fica salva. Um save antigo ganha o graneleiro na vaga dele.

![Graneleiro Araponga na tulha e na moega](docs/imagens/patio-cargas.jpg)

**Baú e doca:** o baú Transilha leva 22 paletes de uma tonelada. Ele espera no pátio de cargas já alinhado com a baia de embarque do armazém. Engate-o (T), abra as portas (K, parado) e dê ré até encostar: o sinal fica verde e os paletes entram, duas toneladas por vez, em uns 17 segundos. Dá para sair antes. Na baia de desembarque eles saem. As portas precisam de uns 2 m livres atrás para girar, então abra antes de encostar; saindo, elas fecham sozinhas. A carreta também carrega e descarrega solta do cavalo. Alto e fechado, o baú é a carreta que o ar mais segura. Um save antigo ganha o baú na vaga dele.

![Baú Transilha na doca](docs/imagens/doca-bau.jpg)

**Tanque e posto:** o tanque Portomar leva 25 t de gasolina do pátio de cargas ao Posto do Trevo. Engate-o (T) e pare embaixo do braço de enchimento: as tampas abrem, os braços descem e ele enche em 15 segundos; dá para sair antes. No posto, entre pela via de serviço, pare com os engates (do lado direito) na linha vermelha da descarga e aperte K para ligar a mangueira. Se você sair com ela ligada, ela é recolhida e o resto da carga fica. A via contorna a parada de caminhões e volta à avenida. Um save antigo ganha o tanque na vaga dele.

![Tanque Portomar no braço de enchimento e no posto](docs/imagens/tanque-posto.jpg)

**Florestal e gruas:** a florestal Araponga leva 25 t de toras de eucalipto, em oito feixes. Pare ao lado da grua do depósito, no pátio de cargas, virado para qualquer lado: ela pega os feixes na mesa de roletes e os põe um a um, em uns 30 segundos. A grua da serraria, na mesma pista, tira. Elas trabalham sozinhas, com ou sem o cavalo, e dá para sair antes: a carreta fica com os feixes que entraram. Cheia, a carga é alta e ela tomba fácil, então alivie antes da curva. Um save antigo ganha a florestal na vaga dela.

![Florestal Araponga nas gruas de toras](docs/imagens/gruas-toras.jpg)

**Porta-contêiner e pórtico:** o porta-contêiner Portomar leva um contêiner de 40 pés. Pare embaixo do pórtico do terminal, virado para qualquer lado, até o sinal da perna ficar verde, e aperte K: ele pega o contêiner que está na pilha há mais tempo e o põe na carreta em uns 12 segundos. Com um na carreta, K o devolve. São quatro, cada um com a sua cor e o seu peso: Portomar (24 t), Alísios (18,5 t), Salinas (12 t) e Maranta (vazio, 3,8 t). O contêiner fica onde você o deixar, na carreta ou na pilha, e entra no save. Um save antigo ganha a carreta e a pilha.

![Porta-contêiner Portomar no pórtico do terminal](docs/imagens/portico-conteineres.jpg)

**Prancha rebaixada:** a prancha Transilha, no pátio de obras, leva um caminhão, mesmo carregado, ou um carro. Engate um cavalo nela, volte com o veículo que vai em cima, aperte K para baixar as rampas e suba dirigindo, devagar, até o assoalho de tábuas. Parado, F trava o veículo e põe você no cavalo; K fecha as rampas. Para descer, abra as rampas, aperte F e saia de ré. Ela passa perto do chão e, vazia, balança a traseira nos grampos. Um save antigo ganha a prancha na vaga dela.

![Jatobá com areia subindo na prancha](docs/imagens/prancha-embarque.jpg)

**Bitrem graneleiro:** duas carretas Araponga que, juntas, levam 38 t de soja e completam o nome da marca. Só um cavalo 6x4 (hoje, o Harlan Grizzly) puxa as duas. Elas esperam em fila no terminal de contêineres: engate a da frente com T, dê ré uns 4 m até a de trás e aperte T de novo. Na tulha, pare com o meio do conjunto embaixo dela, e as duas enchem juntas; na moega, K abre as bocas das duas. T solta a de trás, e, avançando um pouco, T solta a da frente. A da frente sozinha, qualquer cavalo puxa. Um save antigo ganha as duas nas vagas delas.

![Bitrem graneleiro no pátio de cargas](docs/imagens/bitrem-graneleiro-patio.jpg)

**Bitrem tanque:** dois tanques Portomar, PORTO e MAR, que juntos levam 38 t de gasolina. Esperam no terminal, ao lado do bitrem graneleiro, e se formam e se soltam do mesmo jeito. No braço de enchimento, pare com o meio do conjunto no meio da pista: os quatro braços descem nas quatro bocas, e os dois tanques enchem juntos. No Posto do Trevo, pare com os engates do tanque da frente na linha azul (a vermelha é a do tanque sozinho) e aperte K: cada tanque liga a sua mangueira. Um save antigo ganha os dois nas vagas deles.

![Bitrem tanque no pátio e no posto](docs/imagens/bitrem-tanque-posto.jpg)

**Bitrem baú:** dois baús Transilha, TRANS e ILHA, que juntos levam 38 t em 22 paletes pesados. Esperam no terminal, ao lado do bitrem tanque, e se formam e se soltam do mesmo jeito. Para usar a doca, dê a volta no pátio, endireite o conjunto na linha da baia, abra as portas do baú de trás (K, parado) e dê ré até encostar. De ré, as duas carretas ficam firmes uma com a outra, e você as guia como uma só. Parado e reto, uma passagem abre entre os dois baús, e os paletes atravessam o de trás: enche primeiro o da frente e esvazia primeiro o de trás. Um save antigo ganha os dois nas vagas deles.

![Bitrem baú na doca, com a passagem aberta](docs/imagens/bitrem-bau-doca.jpg)

**Bitrem florestal:** duas carretas Araponga de fueiros creme, que juntas levam 38 t de toras em oito feixes. Esperam no canto oeste do terminal, ao lado do bitrem graneleiro, e se formam e se soltam como as outras. Na grua do depósito, pare com o meio do conjunto ao lado dela, na marca verde: ela enche as duas sem você andar, primeiro a da frente, em uns 30 segundos. A grua da serraria descarrega, primeiro a de trás. Cheio e alto, é o bitrem que tomba mais fácil. Um save antigo ganha as duas nas vagas delas.

![Bitrem florestal na grua do depósito](docs/imagens/bitrem-florestal-grua.jpg)

**No mundo:** todas as carretas também rodam pela rodovia, com caminhões dos outros, vazias ou com carga, umas mais comuns que outras. Os bitrens só aparecem com cavalos 6x4. Na parada de caminhões, ao lado da cegonha, há sempre uma carreta sorteada, que você pode engatar; ela não fica no save.

![Bitrem tanque e graneleiro no tráfego da rodovia](docs/imagens/trafego-carretas.jpg)

**Poliguindaste e caçambas de entulho:** o Imbuia Angico pega caçambas de entulho do chão e as larga onde você quiser. Um jogo novo tem três no pátio de obras, uma vazia e duas com entulho. Dê ré até a caçamba ficar sob os braços e aperte K: o aviso diz quanto falta e para que lado. Com o **Engate** assistido (menu inicial), basta parar perto, e ela se alinha. A manobra leva uns 12 segundos, com o caminhão travado nas sapatas. K de novo larga a caçamba, se houver espaço atrás. Com ela cheia, o caminhão pesa quase o dobro. As caçambas ficam salvas onde você as deixar.

![Imbuia Angico pegando uma caçamba de entulho](docs/imagens/poliguindaste.jpg)

**Caminhão-pipa:** o Imbuia Ingá leva 12 mil litros de água. Para encher, pare com a boca do tanque (em cima, logo atrás da cabine) embaixo da bica da caixa d'água, ao norte dos silos do pátio de obras: ele enche em uns 15 segundos, e dá para sair antes. K abre e fecha a barra de trás, parado ou andando: a água sai em leque, o chão fica molhado (e seca sozinho em pouco mais de um minuto) e o caminhão fica mais leve a cada metro. O tanque cheio se esvazia em um minuto. A água fica salva no caminhão.

![Imbuia Ingá molhando o pátio de obras](docs/imagens/pipa.jpg)

**Baú refrigerado pequeno:** o Tetsuyama Raichō leva quatro paletes, até 3 t, como o baú da carreta. Parado, com uns 2 m livres atrás, K abre as portas; dê ré até a doca de embarque do pátio de cargas e os paletes entram, uma fileira por vez. A chapa da doca desce inclinada até o assoalho dele, que é mais baixo. Na baia de desembarque, eles saem. Andando para a frente, as portas fecham sozinhas. Com 4,8 m, é o menor caminhão da ilha e o que vira mais fechado; cheio, cuidado com as curvas fechadas, que ele tomba.

**Baú refrigerado médio:** o Harlan Caribou leva dez paletes, até 8 t, e usa a doca do mesmo jeito que o Raichō. Vazio, os caminhões leves arrancam mais que ele; carregado, é o mais forte dos caminhões de entrega.

**Viaturas:** a ambulância Montana Vaqueano (uma perua de teto alto, que é carro) e o caminhão de bombeiros Eisenhardt Löschtrog têm giroflex: J liga e desliga, e as luzes da frente e de trás piscam alternando (o jogo ainda não tem som, então a sirene fica muda). O Löschtrog leva 4 mil litros de água e enche na caixa d'água do pátio de obras, como o pipa; K liga o canhão do teto, parado ou andando, e o jato cai uns 16 m à frente, molhando o chão. O tanque cheio se esvazia em dois minutos, e a água fica salva no caminhão.

**Freio e ré:** segurando S em movimento, o carro freia até parar. Se você continuar segurando, a ré engata 1 segundo depois. Se soltar e apertar S de novo com o carro parado, a ré engata na hora. W andando de ré freia antes de ir para a frente. O tempo de espera fica em `ATRASO_RE`, no `veiculos/carro/carro.gd`.

### Acerto de fábrica e tunagem

Cada carro sai de fábrica com o seu acerto (grupo De fábrica do `ModeloCarro`): alimentação (carburador ou injeção), pneu, altura, mola, amortecimento e relação do câmbio. Quase todos vêm com pneu de rua e suspensão baixa e firme; a Vetra Seriema, o Brava Maracajá e o Bridger Mesa vêm com pneu misto e suspensão alta e macia, e são os mais rápidos no Atalho de terra. Os pneus ficam em `veiculos/dados/pneus/*.tres`.

As preparações prontas (Asfalto e Terra) saíram. O jogador vai adaptar o carro com peças de desempenho e ajustes: o plano está em [docs/tunagem.md](docs/tunagem.md) e é desenvolvido na branch `fase2/tunagem`. As peças são dados (47 peças em 14 categorias e três níveis, e 25 marcas fictícias, em `veiculos/dados/pecas/`), e os ajustes ficam na classe `Ajustes`; a `Montagem` aplica os dois, e a garagem mostra tudo (veja abaixo).

### Os carros

São 35 carros de 14 marcas, todos com modelo 3D e livres na garagem: Vetra, Montana (quatro, com a ambulância Vaqueano), Kaizen, Lucienne, Steiner, Halvorsen, Castellani, Brava, Hongxing e Morikawa, três de cada, e as novas Bridger, Ashcombe, Ricci e Vernay, com um carro cada por enquanto. O Vetra Sabiá é o carro do jogador e o Montana Tropeiro, o do Dimas. Cada um tem a sua ficha de desempenho (potência, velocidade máxima, tração, aderência, agilidade e freios), e o seu acerto de fábrica. O catálogo com fotos, as fichas, as medidas de cada carro e como os modelos são gerados no Blender estão em [docs/carros.md](docs/carros.md). Também estão na garagem e no showroom os quatro primeiros caminhões, um de cada marca de caminhão: a Imbuia Peroba (médio bicudo de carroceria de madeira), o Harlan Coyote (leve bicudo), o Norrvik Älg (cavalo mecânico V8) e o Tetsuyama Kame (cara-chata de guincho); os caminhões e as carretas estão planejados em [docs/caminhoes.md](docs/caminhoes.md).

![Vetra Sabiá](docs/imagens/carros/vetra-sabia.png)

### Estrutura

O código é dividido por sistema. Cada pasta tem um dono e conversa com as outras por sinais e dados; a arquitetura completa está no [plano de desenvolvimento](docs/desenvolvimento.md).

```
main.tscn / main.gd           monta a sessão e liga os sistemas
core/                         autoloads: Controles, Eventos (sinais globais), Salvamento, Relogio
veiculos/carro/               física do carro, visual, comando do piloto, resgate
veiculos/roda/                RodaVeiculo: uma roda (suspensão e pneu), do carro e da carreta
veiculos/carreta/             Carreta: semirreboque, engate na quinta roda e rampas
veiculos/controladores/       quem dirige: jogador (teclado/controle) e IA
veiculos/simples/             VeiculoSimples: carro do tráfego comum, só modelo e colisão, sem física de carro
veiculos/dados/               ModeloCarro, ModeloCarreta, Frequencia, CompostoPneu, PecaDesempenho, MarcaPeca, Montagem, Preparacao, Personalizacao, PaletaPintura, PecaVisual e os .tres
garagem/                      GaragemJogador: carro em uso e personalização de cada carro (salvas); FrotaJogador: veículos deixados no mundo e a troca de veículo
mundo/                        pisos, ciclo de dia e noite, trechos (sudeste_capital: graybox gerado em código), ilha/ (Terrain3D, com a RedeVias, o tráfego comum e os corredores), VeiculosMundo (veículos dos outros), Trafego, Patio (a base dos pátios), obras/ (pátio de obras e os montes despejados) e cargas/ (pátio de cargas)
corridas/                     gerenciador, checkpoints, recordes e eventos/*.tres
pilotos/                      Piloto e elenco/*.tres (rivais)
encontros/                    Encontro, PontoEncontro e dados/*.tres
camera/                       câmeras: perseguição, interna, frontal, capô e livre
ui/                           menu inicial, showroom, palco de vitrine, HUD, painel de resultado e menu da garagem
passeio_ilha.tscn / .gd       passeio livre pela ilha inteira, com tráfego comum e corredores
addons/terrain_3d/            plugin Terrain3D 1.1.0
testes/                       piloto automático, rival, peças, nitro, largada, turbo, garagem, menu e showroom, cegonha e engate, carga na cegonha, peso das carretas, graneleiro e pátio de cargas, baú e doca, tanque, braço de enchimento e descarga no posto, florestal e gruas de toras, porta-contêiner e pórtico, prancha e embarque de caminhões, bitrem graneleiro, bitrem tanque e mangueiras, bitrem baú e a passagem na doca, bitrem florestal, carretas paradas, a IA puxando a cegonha, veículos do mundo, cada carreta no tráfego, câmeras, trevo, fluxo da corrida, ilha, tráfego da ilha e ferramentas
assets/modelos/               carros/ (um .glb por carro) e personalizacao/<categoria>/ (peças de estilo)
assets/terreno/               relevo, pisos, cores, vias, viadutos e construções da ilha (gerados por ferramentas/mapa/)
ferramentas/blender/          geradores do Blender: comum.py, carros/ e pecas/ (fora do projeto Godot)
docs/                         planejamento, desenvolvimento, carros, personalização, tunagem e imagens/
```

**Como ajustar o trecho:** as rotas são listas de pontos `Vector3(x, altura, z)` em `mundo/trechos/sudeste_capital/gerador.gd` (`ROTA_ASFALTO` e `ROTA_TERRA`). Mude os pontos e rode de novo. O terreno se adapta sozinho às estradas.

**Como ajustar a prova:** largada, chegada, rotas e mensagens ficam em `corridas/eventos/sprint_garagem_mirante.tres`, apontando para marcadores do trecho (`garagem`, `mirante`, `meio_estrada_antiga`, `meio_atalho_terra`).

**Pisos:** cada estrada é um `StaticBody3D` com o metadado `piso` (constantes em `mundo/pisos.gd`: `asfalto`, `terra`, `grama` ou `paralelepipedo`). O carro lê esse metadado em cada roda. Para o paralelepípedo da vila da serra, basta criar uma estrada com `piso = Pisos.PARALELEPIPEDO`.

**Encontros** são dados (`encontros/dados/*.tres`, recurso `Encontro`): marcador do trecho, horário, desafiante, carros figurantes e falas.

**Recordes e progresso** ficam salvos em `user://save.json` (no Windows, `%APPDATA%\Godot\app_userdata\Island Heat - Prototipo\`).

### Carros e pilotos

Os carros são dados (`veiculos/dados/modelos/*.tres`, recurso `ModeloCarro`): nome, marca, massa, ficha de desempenho (com o potencial de preparação), acerto de fábrica, cor, colisão e o modelo 3D. A física parte do acerto de fábrica (`Preparacao.de_fabrica()`), passa pela `Montagem` do dono (peças e ajustes, nas próximas etapas) e aplica a ficha (`Preparacao.ajustada_para()`): o motor entrega a potência do carro (força = potência ÷ velocidade, até o limite dos pneus), e o arrasto de cada carro é calculado para ele chegar à velocidade máxima da ficha. Um carro novo é um `.tres` novo e o seu `.glb`; as fichas estão em [docs/carros.md](docs/carros.md), e `testes/ferramentas/ficha.tscn` mede todos os carros numa reta.

Os rivais ficam em `pilotos/elenco/*.tres` (recurso `Piloto`): carro, montagem (vazia = de fábrica), cor, rota preferida e `ritmo`. O ritmo deixa a IA mais lenta: 1,0 é o piloto automático dos testes e 0,8 é o do Dimas. A IA mede o raio das curvas e das lombadas da linha de corrida e freia antes delas conforme a aderência do carro, então serve para qualquer carro.

### Tempos medidos pelo piloto automático

| Rota | Vetra Sabiá (pneu de rua) | Vetra Seriema (pneu misto) |
|---|---|---|
| Estrada antiga | **51,95 s** | 58,01 s |
| Atalho de terra | 58,77 s | **48,01 s** |

Medidos com o Jolt e os carros como saem de fábrica. O Kaizen Hayate com a Asa GT e a aerodinâmica de competição faz 47,07 s na Estrada antiga (47,64 s de fábrica). Com peças (montagens de teste em `testes/dados/`), o Sabiá faz 51,57 s na Estrada antiga só com rodas de magnésio e embreagem de competição, 51,10 s só com autoblocante e barras de competição, 51,27 s só com o nitro esportivo, 51,91 s só com o controle de largada, 50,86 s só com o turbo esportivo (e a ignição que o destrava), 51,34 s só com o alívio de competição, 48,15 s no Atalho de terra só com pneus mistos, 47,45 s na Estrada antiga com tudo de competição e 47,17 s com essas peças e ajustes (baixo, firme, freio para trás). Os caminhões, de fábrica, fazem na Estrada antiga e no Atalho de terra: Imbuia Peroba, 68,80 s e 74,38 s (65,03 s preparada na Estrada antiga); Harlan Coyote, 63,02 s e 67,97 s; Norrvik Älg, 60,80 s e 69,24 s; Tetsuyama Kame, 65,73 s e 71,43 s. O Dimas, com o Montana Tropeiro e ritmo 0,8, faz 61,40 s. Os tempos dos outros carros estão em [docs/carros.md](docs/carros.md); para medir um, passe `modelo=<id>` ao `testes/autopiloto.tscn`.

Os caminhões (tabela em [docs/carros.md](docs/carros.md#caminhões)) vão de 63,00 s (Tetsuyama Kabuto) a 70,52 s (Imbuia Peroba) na Estrada antiga; o Älg puxando a cegonha faz 86,53 s vazia e 89,63 s com quatro carros, sem tombar nem dobrar em L.

Cada acerto vence na sua rota, e a melhor rota depende do carro, que é o que o protótipo quer testar. Um jogador humano deve levar entre 1 e 1,5 minuto.

### Testes

Para rodar todos os testes (piloto automático com o Sabiá e a Seriema nas duas rotas e com o Sabiá montado, peças de desempenho, corrida com o rival, garagem, menu e showroom, cegonha e engate, carga na cegonha, a IA puxando a cegonha, veículos do mundo, cada carreta no tráfego, câmeras, trevo, fluxo da corrida com o encontro, freio e ré, as viaturas (giroflex e canhão) e a ilha) e comparar com os tempos de referência:

```
GODOT=/caminho/para/godot testes/rodar_todos.sh
```

Os testes não gravam nada no save do jogo.

No Windows, pelo Git Bash, use o executável `_console.exe` da Godot. Para um teste só:

```
godot --headless --path . --fixed-fps 120 res://testes/autopiloto.tscn -- rota=terra modelo=vetra_seriema
```

### Próximos passos sugeridos

- Testar com jogadores de fora: eles percebem a diferença entre os carros e querem experimentar a outra rota?
- Planejar o dano e o dinheiro, que destravam o que falta da tunagem ([docs/tunagem.md](docs/tunagem.md)).
- Trocar os blocos do cenário por modelos; na ilha, trocar os tabuleiros retos dos viadutos por pontes de verdade e pôr calçadas na capital.
- Experimentar os carros com jogadores e ajustar as fichas (`veiculos/dados/modelos/*.tres`) pelo que eles sentirem.
- Tela de pausa com "Voltar ao menu".
