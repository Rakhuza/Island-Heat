# Island Heat

Jogo de corrida de rua numa ilha brasileira fictícia, feito na Godot. Este repositório traz o protótipo do primeiro trecho jogável e os documentos de planejamento.

- [Planejamento do jogo](docs/planejamento.md) (também em [.docx](docs/Island-Heat-planejamento.docx))
- [Mapa da ilha](docs/mapa-ilha.png)
- [Área do primeiro trecho jogável](docs/trecho-jogavel.png)

![Mapa da ilha](docs/mapa-ilha.png)

## Protótipo do primeiro trecho jogável

Feito para a **Godot 4.7** (testado na 4.7.1), com o renderizador Forward+.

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

**Freio e ré:** segurando S em movimento, o carro freia até parar. Se você continuar segurando, a ré engata 1 segundo depois. Se soltar e apertar S de novo com o carro parado, a ré engata na hora. W andando de ré freia antes de ir para a frente. O tempo de espera fica em `ATRASO_RE`, no `scripts/carro.gd`.

### Preparações

| | Asfalto | Terra |
|---|---|---|
| Suspensão | Baixa e firme | Alta e macia |
| Pneu | De rua | Misto |
| Marchas | Longas, 195 km/h | Curtas, 165 km/h |
| Tração | Traseira | 65% traseira / 35% dianteira |

Elas ficam em `preparacoes/*.tres`. Dá para editar no Inspetor da Godot ou criar novas, como uma para drift ou uma do Halvorsen. Basta acrescentá-las à lista `PREPARACOES` em `scripts/main.gd`.

### O carro: Vetra Sabiá

![Vetra Sabiá](docs/vetra-sabia.png)

O carro inicial é o **Vetra Sabiá**, um hatch de duas portas inspirado nos populares brasileiros dos anos 80 e 90, no estilo dos jogos de PS2: cerca de 3 mil triângulos, arestas chanfradas e detalhes (faróis, grade, lanternas, placa e rodas) em texturas pequenas.

O modelo (`modelos/carros/vetra_sabia.glb`) é gerado por um script do Blender. Para mudar alguma coisa, edite o script e rode de novo:

```
blender --background --python ferramentas/blender/gerar_vetra_sabia.py
blender --background --python ferramentas/blender/gerar_vetra_sabia.py -- --previa   # também renderiza imagens em ferramentas/blender/previa/
```

- As medidas seguem a física de `scripts/carro.gd`: entre-eixos de 2,55 m e roda de 0,33 m. Se mudar `POSICOES` ou `RAIO_RODA`, ajuste `EIXO_DIANT`, `EIXO_TRAS` e `RAIO_RODA` no script.
- O jogo procura no modelo os nós `roda_de`, `roda_dd`, `roda_te` e `roda_td` (dianteira/traseira, esquerda/direita) e os põe na suspensão. O nó `lanternas` acende ao frear.
- A cor do carro é o material `pintura`, que pode ser trocado no jogo para a personalização.
- Sem o arquivo `.glb`, o carro volta a ser desenhado com caixas.

### Estrutura

```
scripts/carro.gd       carro: suspensão por raycast, aderência por piso, câmbio automático
modelos/carros/        modelos 3D dos carros (.glb) e suas texturas
ferramentas/blender/   scripts do Blender que geram os modelos
scripts/preparacao.gd  recurso de preparação (setup)
scripts/trecho.gd      nível gerado em código: terreno, bairro, viaduto, rotas, mirante
scripts/main.gd        corrida, câmera, HUD e recordes
scripts/controles.gd   ações de teclado e controle
testes/autopiloto.*    piloto automático para medir tempos
testes/teste_re.*      teste do freio e da ré
testes/fotos.*         tira fotos de pontos do trecho
```

**Como ajustar o trecho:** as rotas são listas de pontos `Vector3(x, altura, z)` em `scripts/trecho.gd` (`ROTA_ASFALTO` e `ROTA_TERRA`). Mude os pontos e rode de novo. O terreno se adapta sozinho às estradas.

**Pisos:** cada estrada é um `StaticBody3D` com o metadado `piso` (`asfalto`, `terra`, `grama` ou `paralelepipedo`). O carro lê esse metadado em cada roda. Para o paralelepípedo da vila da serra, basta criar uma estrada com `piso = "paralelepipedo"`.

### Tempos medidos pelo piloto automático

| Rota | Prep. asfalto | Prep. terra |
|---|---|---|
| Estrada antiga | **≈ 50 s** | ≈ 57 s |
| Atalho de terra | ≈ 66 s | **≈ 47 s** |

Cada preparação vence na sua rota, e a melhor rota depende da preparação, que é o que o protótipo quer testar. Um jogador humano deve levar entre 1 e 1,5 minuto.

Para repetir a medição pela linha de comando:

```
godot --headless --path . --fixed-fps 120 res://testes/autopiloto.tscn -- rota=terra prep=1
```

### Próximos passos sugeridos

- Encontro e rival perto do trevo (o rival pode reaproveitar o piloto automático).
- Trevo de acesso à rodovia pela avenida.
- Trocar os blocos do cenário por modelos e usar o Terrain3D quando o traçado estiver aprovado.
- Ciclo de dia e noite com o relógio do jogo.
