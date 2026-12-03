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

### O que tem no trecho

O trecho fica na borda sudeste da capital, em blocos simples (graybox):

- **Garagem**, no fim de uma rua de bairro, com prédios e postes.
- **Rodovia da serra** em viaduto. As ruas passam por baixo, sem acesso a ela.
- **Estrada antiga** (asfalto): segue em frente pela rua da garagem, passa sob a rodovia e sobe a serra em curvas, com um cotovelo fechado perto do fim.
- **Atalho de terra**: desce pela avenida ao sul, vira terra, passa sob a rodovia e sobe por um caminho mais direto.
- **Mirante**: o ponto de chegada das duas rotas.

O **sprint** começa quando o carro sai da garagem e termina no mirante. O jogo registra o melhor tempo de cada combinação de rota e preparação.

O **rival**, num Montana Tufão amarelo, espera encostado na rua da garagem. Por enquanto ele só fica parado; a corrida contra ele é o próximo passo da fase 1.

### Os carros

![Vetra Sabiá](docs/vetra-sabia.png)

**Vetra Sabiá**, o carro do jogador: hatch de duas portas inspirado nos populares brasileiros dos anos 80 e 90.

![Montana Tufão](docs/montana-tufao.png)

**Montana Tufão**, o carro do primeiro rival: cupê sem coluna dos anos 70, de capô longo com bossa e faixas, teto de vinil, quatro faróis redondos e para-choques cromados.

Os dois seguem o estilo dos jogos de PS2: cerca de 3 mil triângulos, arestas chanfradas e detalhes (faróis, grade, lanternas, placa e rodas) em texturas pequenas. Cada carro é:

- um **modelo 3D** gerado por script do Blender, em `assets/modelos/carros/<carro>/`;
- um **`ModeloCarro`** em `veiculos/dados/modelos/<carro>.tres`, com nome, marca, cor da pintura e tamanho da colisão. O `CarroVisual` desenha o modelo indicado ali: põe as rodas na suspensão, aplica a cor e acende as lanternas ao frear. Sem modelo 3D, volta ao graybox.

Para mudar um carro, edite o script e rode de novo:

```
blender --background --python ferramentas/blender/gerar_vetra_sabia.py
blender --background --python ferramentas/blender/gerar_montana_tufao.py -- --previa   # também renderiza imagens em ferramentas/blender/previa/
```

- `ferramentas/blender/comum.py` tem as peças comuns (texturas, carroceria extrudada, cabine, vidros, rodas, exportação). Um carro novo é um script novo que usa essas peças.
- As medidas seguem a física de `veiculos/carro/carro.gd`: entre-eixos de 2,55 m e roda de 0,33 m, iguais para todos os carros por enquanto. Se mudar `POSICOES` ou `RAIO_RODA`, ajuste `EIXO_DIANT`, `EIXO_TRAS` e `RAIO_RODA` em `comum.py`.
- Contrato do modelo: chão em y = 0, frente em -Z, nós `roda_de`, `roda_dd`, `roda_te` e `roda_td` com a origem no centro da roda, nó `lanternas` e material `pintura`.

### Controles

| Ação | Teclado | Controle |
|---|---|---|
| Acelerar / frear e ré | W / S ou setas | RT / LT |
| Direção | A / D ou setas | Analógico esquerdo |
| Freio de mão | Espaço | A |
| Trocar preparação (parado na garagem) | T | X |
| Reposicionar na estrada | R | Y |
| Voltar à garagem | G | Back |
| Trocar câmera | C | RB |

**Freio e ré:** segurando S em movimento, o carro freia até parar. Se você continuar segurando, a ré engata 1 segundo depois. Se soltar e apertar S de novo com o carro parado, a ré engata na hora. W andando de ré freia antes de ir para a frente. O tempo de espera fica em `ATRASO_RE`, no `veiculos/carro/carro.gd`.

### Preparações

| | Asfalto | Terra |
|---|---|---|
| Suspensão | Baixa e firme | Alta e macia |
| Pneu | De rua | Misto |
| Marchas | Longas, 195 km/h | Curtas, 165 km/h |
| Tração | Traseira | 65% traseira / 35% dianteira |

Elas ficam em `veiculos/dados/preparacoes/*.tres`. Dá para editar no Inspetor da Godot ou criar novas, como uma para drift ou uma do Halvorsen: basta salvar um novo `.tres` nessa pasta, e ele entra no ciclo da tecla T em ordem alfabética.

### Estrutura

O código é dividido por sistema. Cada pasta tem um dono e conversa com as outras por sinais e dados; a arquitetura completa está no [plano de desenvolvimento](docs/desenvolvimento.md).

```
main.tscn / main.gd           monta a sessão e liga os sistemas
core/                         autoloads: Controles, Eventos (sinais globais), Salvamento
veiculos/carro/               física do carro, visual, comando do piloto, resgate
veiculos/controladores/       quem dirige: jogador (teclado/controle), IA e estacionado
veiculos/dados/               Preparacao, ModeloCarro, preparacoes/*.tres e modelos/*.tres
mundo/                        pisos e trechos (sudeste_capital: graybox gerado em código)
corridas/                     gerenciador, checkpoints, recordes e eventos/*.tres
camera/                       câmera de perseguição
ui/                           HUD e painel de resultado
testes/                       piloto automático, fluxo da corrida e ferramentas
assets/modelos/carros/        modelos 3D dos carros (.glb) e suas texturas
ferramentas/blender/          scripts do Blender que geram os modelos
```

**Como ajustar o trecho:** as rotas são listas de pontos `Vector3(x, altura, z)` em `mundo/trechos/sudeste_capital/gerador.gd` (`ROTA_ASFALTO` e `ROTA_TERRA`). Mude os pontos e rode de novo. O terreno se adapta sozinho às estradas.

**Como ajustar a prova:** largada, chegada, rotas e mensagens ficam em `corridas/eventos/sprint_garagem_mirante.tres`, apontando para marcadores do trecho (`garagem`, `mirante`, `meio_estrada_antiga`, `meio_atalho_terra`).

**Pisos:** cada estrada é um `StaticBody3D` com o metadado `piso` (constantes em `mundo/pisos.gd`: `asfalto`, `terra`, `grama` ou `paralelepipedo`). O carro lê esse metadado em cada roda. Para o paralelepípedo da vila da serra, basta criar uma estrada com `piso = Pisos.PARALELEPIPEDO`.

**Recordes** ficam salvos em `user://save.json` (no Windows, `%APPDATA%\Godot\app_userdata\Island Heat - Prototipo\`).

### Tempos medidos pelo piloto automático

| Rota | Prep. asfalto | Prep. terra |
|---|---|---|
| Estrada antiga | **50,56 s** | 57,09 s |
| Atalho de terra | 66,47 s | **46,86 s** |

Medidos com o Jolt. Com a física antiga da Godot a diferença foi de no máximo 0,2 s.

Cada preparação vence na sua rota, e a melhor rota depende da preparação, que é o que o protótipo quer testar. Um jogador humano deve levar entre 1 e 1,5 minuto.

### Testes

Para rodar todos os testes (piloto automático nas quatro combinações, fluxo da corrida e freio e ré) e comparar com os tempos de referência:

```
GODOT=/caminho/para/godot testes/rodar_todos.sh
```

No Windows, pelo Git Bash, use o executável `_console.exe` da Godot. Para um teste só:

```
godot --headless --path . --fixed-fps 120 res://testes/autopiloto.tscn -- rota=terra prep=1
```

### Próximos passos sugeridos

- Encontro perto do trevo e corrida contra o rival do Montana Tufão (com o `ControladorIA`).
- Trevo de acesso à rodovia pela avenida.
- Trocar os blocos do cenário por modelos e usar o Terrain3D quando o traçado estiver aprovado.
- Ciclo de dia e noite com o relógio do jogo.
