# Island Heat — caminhões e carretas

Plano fechado com Thomas em 7 de dezembro de 2026, desenvolvido na branch `fase2/caminhoes`.

## Princípios

- **Todo veículo é jogável e pode aparecer no mundo.** Caminhões e carretas ficam na garagem como os carros, e também no tráfego, no porto, no distrito industrial e nos postos de rodovia.
- **Caminhões realistas, carros arcade.** Os caminhões têm um perfil de condução próprio: aceleração que depende do peso, freio que fica mais longo com carga, freio motor forte e muitas marchas. Os carros continuam como estão, com os mesmos tempos de referência.
- **A carreta é um veículo próprio.** Ela tem corpo físico, rodas e modelo 3D, fica onde foi deixada e pode ser engatada de novo. O caminhão anda com ou sem ela.
- Caminhões brasileiros dos anos 70 a 90, do bicudo (com capô) ao cara-chata (cabine sobre o motor).

## Marcas

Quatro marcas fictícias, só de caminhões, uma de cada origem. Algumas são mais comuns que outras: a frequência pesa no tráfego e nas lojas de usados.

| Marca | Origem | Frequência | Perfil | Nomes dos modelos |
|---|---|---|---|---|
| **Imbuia Diesel** | Brasil, estatal do Paraná | muito comum | robusta, simples e barata; o caminhão das frotas | árvores |
| **Harlan** | EUA, montada no Brasil | comum | motores grandes a gasolina e diesel, bicudos | bichos americanos |
| **Norrvik** | Suécia | pouco comum, cara | V8, cabine confortável, a "rainha da estrada" | bichos nórdicos |
| **Tetsuyama** | Japão | rara, importada | cara-chata, econômica e confiável | bichos japoneses |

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

## Carretas

A primeira é a **cegonha**. Depois vêm o baú, o graneleiro e o tanque, junto com os fretes, quando a economia entrar.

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
- **Realista ou assistido, à escolha do jogador** (opção nas configurações). No realista, o jogador dá ré e alinha na mão e sobe os carros na cegonha dirigindo. No assistido, basta parar perto: o jogo alinha o engate e põe o carro na vaga.
- **Comportamento:** a carreta empurra o cavalo nas descidas da serra. Uma freada forte em curva pode fazer o "L" (efeito canivete). Dar ré com a carreta é difícil, como na vida real.

## O que muda na física e no código

O `Carro` de hoje foi feito para carros de 540 a 1.820 kg:

- **Molas:** `rigidez_mola` e `amortecimento` vêm da preparação e não mudam com a massa. Um caminhão de 5 t afundaria até o batente. O `ModeloCarro` ganha um multiplicador de mola (1,0 nos carros, para os tempos não mudarem).
- **Centro de massa:** fixo em (0; −0,4; 0,05) para todos. O `ModeloCarro` passa a definir o dele: o caminhão é mais alto, inclina mais e pode tombar numa curva rápida demais. O `Resgate` já põe de pé o veículo capotado.
- **Perfil de condução** no `ModeloCarro`: arcade (os carros, como hoje) ou realista (os caminhões). No realista, a força máxima de freio vem da ficha e não cresce com a massa, então a carga alonga a frenagem; o freio motor é mais forte; há mais marchas.
- **Roda reutilizável:** a suspensão, a aderência e o freio das 4 rodas saem do `Carro` para um componente de roda, que a carreta também usa (6 rodas, sem tração, com freio).
- **Carreta:** cena e script novos (`veiculos/carreta/`), com rodas, pés de apoio, pino-rei, carga e massa; dados em `veiculos/dados/carretas/`.
- **Engate:** a articulação, a tecla e o aviso no HUD ("Engatar carreta").
- **Câmera** mais afastada com carreta engatada.
- **Save** (`VERSAO` + migração): posição, tipo e carga de cada carreta deixada no mundo e dos carros em cima da cegonha.
- **Frequência:** cada modelo (carro, caminhão, carreta) ganha um peso de aparição no mundo: comum, médio ou raro.
- **Tunagem:** a `alimentacao` ganha o valor **diesel**, com bomba injetora no lugar de ignição e módulo. O turbo, que estava em "Depois" no plano de tunagem, ganha um motivo forte para entrar. Isso só entra depois que a tunagem chegar à `main`.

## Ordem de entrega

1. **Física de caminhão:** multiplicador de mola, centro de massa e perfil de condução no `ModeloCarro`, com os tempos de referência dos carros iguais.
2. **Roda reutilizável:** o código das rodas sai do `Carro`, com os tempos iguais.
3. **Caminhões sem carreta,** um por vez: Peroba, Coyote, Kame e Älg. Cada um com tempos de referência próprios, medidos no piloto automático.
4. **Carreta cegonha e engate,** com as duas opções (realista e assistido) e o save.
5. **Carros na cegonha:** subir, travar, descer, e o save dos carros em cima.
6. **No mundo, primeira parte:** carretas paradas (porto, distrito, postos) e caminhões sem carreta no tráfego, com a frequência de cada marca.
7. **No mundo, segunda parte:** a IA aprende a puxar carreta (frear antes, abrir a curva, não fazer o "L") e os caminhões com carreta entram no tráfego.

Depois: as outras carretas e os fretes (com a economia), o guincho do Kame nas panes e no pátio, a arrancada de caminhão no distrito industrial e o campeonato de caminhões no autódromo da ponta.

## Como o trabalho é organizado

- `fase2/caminhoes` é a branch de integração do plano, criada a partir da `main`. Ela só é mesclada na `main` quando o plano estiver completo.
- Cada etapa é uma branch curta saída dela (`fase2/caminhoes-fisica`, `fase2/caminhoes-roda`…), com pull request para `fase2/caminhoes`.
- `fase2/caminhoes` recebe a `main` de tempos em tempos. A física mexe no `Carro`, como a tunagem; quem chegar à `main` depois resolve o encontro das duas.
- Cada etapa mesclada deixa a branch jogável e com `testes/rodar_todos.sh` passando.
