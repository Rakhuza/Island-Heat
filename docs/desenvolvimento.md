# Island Heat: plano de desenvolvimento e organização

Godot 4.7 • GDScript • PC • 2 de dezembro de 2026

Este documento complementa o planejamento do jogo. O planejamento diz **o que** o jogo é; este diz **como** o código, os dados e o trabalho se organizam para que o jogo cresça sem que uma mudança quebre outra parte.

# 1. Onde o projeto está

A fase 0 foi concluída em 2 de dezembro de 2026: o código foi reorganizado em sistemas separados, o carro não lê mais o teclado, a corrida é descrita em dados, os recordes são salvos e há uma bateria de testes automáticos (`testes/rodar_todos.sh`).

A fase 1 está quase concluída. Já entraram o modelo 3D do Vetra Sabiá, os carros como dados (`ModeloCarro`), o relógio com ciclo de dia e noite, o trevo de acesso à rodovia e o encontro noturno no posto do trevo, onde o primeiro rival, o Dimas, desafia o jogador e passa a correr o sprint ao lado dele. Falta o teste com jogadores de fora.

Antes da fase 0, o `main.gd` fazia tudo (corrida, câmera, HUD, recordes, reposicionamento), o carro lia o `Input` direto, preparações e áreas da corrida estavam escritas no código e nada era salvo.

# 2. Princípios de arquitetura

Seis regras que valem para todo o código daqui em diante.

**1. Um sistema, uma pasta, um dono.** Carro, corrida, câmera, HUD, carreira e polícia ficam separados. Cada pasta tem um script principal que é a "porta de entrada" do sistema; o resto é interno.

**2. Sistemas conversam por sinais e dados, não por referências diretas.** A corrida não chama o HUD; ela emite `corrida_terminada(resultado)` e quem quiser escuta. A carreira escuta o mesmo sinal para dar dinheiro e reputação sem saber nada de física.

**3. Dados fora do código.** Tudo que um designer ajustaria vira `Resource` (`.tres`): modelos de carro, peças, preparações, eventos de corrida, pilotos, regiões. Adicionar um carro novo deve ser criar um arquivo, não editar um script.

**4. Quem dirige é separado do carro.** O carro recebe um `ComandoPiloto` (acelerar, frear, direção, freio de mão) a cada quadro de física. Quem preenche esse comando é um controlador: jogador, IA do rival, piloto automático de teste, replay ou, no futuro, a rede.

**5. Simulação separada de apresentação.** A física do carro não sabe qual modelo 3D está sendo desenhado; HUD e câmera só leem estado. Assim dá para trocar o graybox por modelos, ou mudar a câmera, sem tocar na pilotagem.

**6. O jogo sempre roda.** A branch `main` é sempre jogável e os tempos do piloto automático são o termômetro: se uma mudança que não era de física alterou os tempos, alguma coisa quebrou.

# 3. Estrutura de pastas

```
res://
  core/                    autoloads e peças compartilhadas
    eventos.gd             barramento de sinais globais (Eventos)
    salvamento.gd          salvar/carregar em user:// (Salvamento)
    relogio.gd             hora do jogo (Relogio)
    formato.gd             formatação de tempos para a tela
    controles.gd           ações de teclado e controle
    jogo.gd                estado da sessão: carro atual, dinheiro, reputação (Jogo) — fase 2

  veiculos/
    carro/
      carro.tscn
      carro.gd             física: suspensão, pneus, câmbio
      carro_visual.gd      graybox hoje, modelo amanhã
      comando_piloto.gd    acelerar, frear, direcao, freio_de_mao
      resgate.gd           reposiciona o carro capotado ou caído
    controladores/
      controlador_piloto.gd  base de quem dirige
      controlador_jogador.gd
      controlador_ia.gd    segue uma linha de corrida (nasce do autopiloto)
    dados/
      preparacao.gd        Resource de preparação (setup)
      modelo_carro.gd      Resource de modelo: massa, colisão, cor, modelo 3D
      personalizacao.gd    Resource do que o jogador mudou no carro (pintura; depois rodas, vidros…)
      paleta_pintura.gd    Resource com as cores que se pode escolher
      paletas/             pintura.tres
      peca_visual.gd       Resource de peça de estilo: categoria, .glb, carros em que serve
      pecas_visuais/       aerofolio/, aros/, farois/, lanternas/ (um .tres por peça)
      modelos/             vetra_sabia.tres, vetra_carcara.tres, montana_tropeiro.tres, kaizen_hayate.tres
      modelos/             vetra_sabia.tres, vetra_seriema.tres, montana_tropeiro.tres, kaizen_hayate.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, montana_boiadeiro.tres, kaizen_hayate.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, montana_capataz.tres, kaizen_hayate.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, kaizen_arashi.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, kaizen_kumo.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, lucienne_brise.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, lucienne_velours.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, lucienne_escapade.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, steiner_granit.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, steiner_marmor.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, steiner_basalt.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, halvorsen_rattler.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, halvorsen_kingsnake.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, halvorsen_sidewinder.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, castellani_torre.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, castellani_bastione.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, castellani_rocca.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, brava_jaguatirica.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, brava_onca.tres
      modelos/             vetra_sabia.tres, montana_tropeiro.tres, kaizen_hayate.tres, brava_maracaja.tres
      preparacoes/         asfalto.tres, terra.tres
      pecas/               fase 2
      marcas/              fase 2

  mundo/
    pisos.gd               lista única de pisos e nomes de exibição
    ciclo_dia_noite.gd     céu, sol ou lua, luz ambiente e postes conforme a hora
    estrada.gd             estrada com piso, a partir de pontos — quando houver o 2º trecho
    trechos/
      sudeste_capital/
        sudeste_capital.tscn
        gerador.gd         monta o trecho em graybox e expõe marcadores
        rotas.tres         pontos das rotas em dados — quando o traçado for editado no editor
    ilha/                  fase 4

  corridas/
    evento_corrida.gd      Resource: tipo, largada, checkpoints, chegada, regras
    rota_corrida.gd        Resource: rota alternativa dentro de um evento
    gerenciador_corrida.gd estado da prova, cronômetro, colocações
    checkpoint.gd          Area3D que avisa a passagem
    recordes.gd
    eventos/               sprint_garagem_mirante.tres …

  encontros/
    encontro.gd            Resource: lugar, horário, desafiante, figurantes, falas
    ponto_encontro.gd      estaciona os carros, avisa a chegada, lança o desafio
    dados/                 posto_do_trevo.tres …

  pilotos/
    piloto.gd              Resource Piloto: carro, preparação, cor, rota preferida, ritmo
    elenco/                dimas.tres …
  garagem/
    garagem_jogador.gd     carro em uso e personalização de cada carro, no save ("garagem")
  carreira/                reputação, equipes, economia — fases 2 e 3
  policia/                 calor por região — fase 4

  camera/
    camera_perseguicao.gd
  ui/
    hud/                   velocímetro, cronômetro, avisos
    resultado/             painel de chegada
    garagem/               menu da garagem: carro, pintura, preparação
    menus/
    celular/               fase 4

  assets/                  modelos/carros/ (.glb e texturas), texturas/, sons/, fontes/
  ferramentas/blender/     scripts que geram os modelos (fora do projeto Godot, .gdignore)
  main.tscn, main.gd       monta a sessão e liga os sistemas

  testes/
    rodar_todos.sh         roda tudo e compara com os tempos de referência
    autopiloto.*           regressão de física (tempos)
    corrida_rival.*        prova com o rival: placar e tempo do rival
    fluxo_corrida.*        largada, rota, chegada, painel, garagem, encontro e desafio
    trevo.*                a IA sobe a alça e entra na rodovia
    unidade/               testes de regras: economia, reputação, aposta
    ferramentas/           fotos.*, teste_re.*
  docs/                    planejamento.md, desenvolvimento.md, decisoes/
```

**Regra de dependência:** qualquer pasta pode usar `core/`, e corridas, carreira e interface podem usar `veiculos/` e `mundo/`, mas `veiculos/` e `mundo/` não conhecem `corridas/`, `carreira/` nem `ui/`. Na prática: o carro e o mapa nunca importam nada de corrida, carreira ou interface.

# 4. Contratos entre sistemas

O que cada sistema oferece e do que depende. Mudar o interior de um sistema é livre; mudar o contrato exige revisar quem o usa.

| Sistema | Recebe | Oferece |
|---|---|---|
| Carro | um `ModeloCarro`, uma `Preparacao`, um `ControladorPiloto` | velocidade, marcha, piso atual, rodas no chão, `teleportar()`; sinais `piso_mudou`, `bateu` (fase 2) |
| Controladores | estado do carro, linha de corrida (IA) | `preencher(comando)`, chamado pelo carro no início de cada quadro de física |
| Mundo / trecho | — | estradas com piso, `transform_largada(vaga)`, `marcador(nome)`, `linha_de_corrida(rota, vaga)` para a IA, sol, ambiente e luzes noturnas |
| Relógio | — | `hora`, `texto()`, `esta_entre()`, `adiantar()`; sinal global `hora_mudou` |
| Encontros | `Encontro`, `Trecho`, carro do jogador, se o desafio já foi aceito | `pode_interagir()`, `interagir()`; sinal `desafio_aceito(piloto)` |
| Corrida | `EventoCorrida`, `Trecho`, carro do jogador e carros rivais | `estado`, `tempo`, `rota`, `classificacao()`; resultado com posição; sinais `iniciou`, `terminou(resultado)`, `voltou_largada`; globais `corrida_iniciada` e `corrida_terminada` |
| Carreira / economia | `corrida_terminada`, multas, compras | dinheiro, reputação de rua e oficial, prestígio |
| Câmera, HUD | estado do carro e da corrida (só leitura) | nada |
| Salvamento | cada sistema grava a sua seção: `Salvamento.gravar("recordes", dados)` | `Salvamento.ler(secao)`; arquivo `user://save.json` com versão; `modo_teste()` para os testes não tocarem no save |

**Sinais globais** (no autoload `Eventos`) são reservados para o que atravessa o jogo inteiro. Hoje: `aviso`, `corrida_iniciada`, `corrida_terminada`, `hora_mudou`. Nas próximas fases: `dinheiro_mudou`, `reputacao_mudou`. O resto usa sinais locais, ligados por quem monta a cena.

**Save versionado:** o arquivo tem um campo `versao`. Quando o formato mudar, uma função de migração converte saves antigos em vez de quebrá-los.

# 5. Convenções

- **Idioma:** identificadores em português, sem acento nem cedilha (`direcao`, `aderencia`). Textos de tela com acentuação correta, passados por `tr()` a partir da fase 2 para permitir tradução.
- **Nomes:** arquivos e funções em `snake_case`, `class_name` em `PascalCase`, constantes em `MAIUSCULAS`. Funções e variáveis internas começam com `_`.
- **Tipagem estática** em tudo (`var x: float`, `-> void`), como o código já faz. Ative o aviso de variáveis sem tipo nas configurações do projeto.
- **Cenas montadas no editor** quando forem estáveis (carro, HUD, painel de resultado); código gerando nós só para o que é procedural (terreno, estradas a partir de pontos).
- **Comentário `##`** no topo de cada script dizendo o que ele faz e qual é o seu contrato.
- **Números mágicos** viram `@export` ou constante com nome.

# 6. Roteiro por fases

Cada fase termina com o jogo rodando e um critério de "pronto" que dá para verificar.

## Fase 0: fundação ✅ concluída

Reorganizou o código sem mudar o jogo:

- Pastas por sistema; `main.gd` só monta a sessão e liga os sistemas.
- `ComandoPiloto` e controladores: o carro chama `controlador.preencher()` no início de cada quadro de física. Só o `ControladorJogador` lê o `Input`.
- O piloto automático virou `ControladorIA`, base dos rivais.
- `GerenciadorCorrida`, `Checkpoint`, `EventoCorrida` e `RotaCorrida`: o sprint é descrito em `corridas/eventos/sprint_garagem_mirante.tres`, e o trecho só oferece marcadores.
- `CameraPerseguicao`, `Hud`, `PainelResultado`, `Resgate` e `CarroVisual` separados.
- Preparações carregadas da pasta; recordes salvos em `user://save.json`.
- `esterco_*` renomeado para `direcao_*`.
- Testes: `testes/rodar_todos.sh` roda o piloto automático nas quatro combinações, o fluxo da corrida e o freio e ré.

**Resultado:** tempos idênticos aos de antes, ao centésimo (50,56 / 57,09 / 66,47 / 46,86 s).

**Ficou para quando for necessário:** rotas do trecho em `.tres`, `estrada.gd` separado, autoload `Jogo`, e HUD e painel montados como cenas no editor.

## Fase 1: protótipo completo do trecho 🚧 quase concluída

Responder às perguntas do planejamento: o jogador percebe a mudança de aderência e quer experimentar a outra rota?

Feito:

- Modelos 3D do Vetra Sabiá, do Montana Tropeiro e do Kaizen Hayate (com faróis escamoteáveis que abrem à noite), ligados pelo `CarroVisual`; a colisão de cada carro acompanha o seu formato. Geradores do Blender em `ferramentas/blender/` (`comum.py` e um script por carro).
- Carros como dados (`ModeloCarro`): Vetra Sabiá, Montana Tropeiro e Kaizen Hayate, com massa própria. Os três com modelo 3D.
- Primeiro rival (Dimas, `Piloto` em `pilotos/elenco/`), usando o `ControladorIA` com um `ritmo` que o deixa batível (≈ 60 s pela Estrada antiga). Corre com o Montana Tropeiro; o Kaizen fica estacionado no encontro.
- Prova com colocação: `GerenciadorCorrida` aceita rivais, e o painel mostra a posição e o placar. Carros colidem entre si.
- Relógio do jogo (autoload `Relogio`) e ciclo de dia e noite; H na garagem passa uma hora.
- Trevo: avenida até uma alça que sobe para a rodovia, com abertura no guarda-corpo e barreiras nas pontas da rodovia.
- Encontro no posto do trevo, das 19h às 2h (`Encontro` em `encontros/dados/`). O Dimas desafia o jogador com E e passa a esperar na garagem; o desafio fica salvo na seção `progresso`.

Falta:

- Teste com jogadores de fora (o critério de pronto abaixo).

**Pronto quando:** um jogador de fora completa as duas rotas contra o rival e consegue dizer qual preparação prefere em cada uma.

## Fase 2: garagem, peças e dano

Já adiantado: **menu da garagem** (M), com troca entre os carros, pintura numa paleta de época e peças de estilo (aerofólio, aros, faróis e lanternas), tudo salvo por carro em `GaragemJogador`. O carro troca de modelo sem ser recriado (`Carro.trocar_modelo()`); o `CarroVisual` monta as peças da `Personalizacao` sobre o modelo e só se remonta quando as peças mudam.

- Quarto carro: **Vetra Carcará**, sedã esportivo de duas portas irmão do Sabiá (1110 kg), com modelo 3D (`gerar_vetra_carcara.py`) e duas opções de aerofólio, faróis e lanternas. Por enquanto fica liberado na garagem como os outros.
- Mais um carro: **Vetra Seriema**, picape compacta derivada do Sabiá (1080 kg), com modelo 3D (`gerar_vetra_seriema.py`), rack com faróis de milha e capota marítima (categoria aerofólio), duas lanternas próprias, e os faróis do Sabiá. Por enquanto fica liberada na garagem como os outros.
- Mais um carro: **Montana Boiadeiro**, picape grande de tração traseira (1650 kg), com modelo 3D (`gerar_montana_boiadeiro.py`), santantônio cromado e capota alta (categoria aerofólio) e duas opções de faróis e lanternas. Por enquanto fica liberada na garagem como os outros.
- Mais um carro: **Montana Capataz**, sedã de frota de 4 portas (1420 kg), com modelo 3D (`gerar_montana_capataz.py`), giroflex de polícia e luminoso de táxi (categoria aerofólio, com as faixas das portas) e duas opções de faróis e lanternas. Por enquanto fica liberado na garagem como os outros; é candidato a viatura quando a polícia entrar (fase 4).
- Mais um carro: **Kaizen Arashi**, roadster de dois lugares (980 kg), com modelo 3D (`gerar_kaizen_arashi.py`) de cockpit aberto, hardtop e aba de porta-malas (categoria aerofólio) e duas opções de faróis e lanternas. Por enquanto fica liberado na garagem como os outros.
- Mais um carro: **Kaizen Kumo**, van kei de cabine avançada (990 kg), com modelo 3D (`gerar_kaizen_kumo.py`) mais estreito que a bitola da física, bagageiro e kit de entregas (categoria aerofólio, com as faixas laterais) e duas opções de faróis e lanternas. Por enquanto fica liberada na garagem como os outros.
- Primeiro carro da Lucienne: **Lucienne Brise**, compacto popular dos anos 70 (850 kg), com modelo 3D (`gerar_lucienne_brise.py`) mais estreito que a bitola da física, teto solar de lona e bagageiro cromado (categoria aerofólio), faróis amarelos e com grade de pedra, e duas lanternas. Por enquanto fica liberado na garagem como os outros.
- Mais um carro: **Lucienne Velours**, sedã médio de 4 portas dos anos 90 (1250 kg), com modelo 3D (`gerar_lucienne_velours.py`), teto solar de vidro e aba de porta-malas (categoria aerofólio) e duas opções de faróis e lanternas. Por enquanto fica liberado na garagem como os outros.
- Mais um carro: **Lucienne Escapade**, perua de 4 portas dos anos 80 (1220 kg), com modelo 3D (`gerar_lucienne_escapade.py`) e barras de teto de fábrica, bicicletas e caixa de teto (categoria aerofólio) e duas opções de faróis e lanternas. Por enquanto fica liberada na garagem como os outros.
- Primeiro carro da Steiner: **Steiner Granit**, sedã de turismo de 4 portas do fim dos anos 80 (1300 kg), com modelo 3D (`gerar_steiner_granit.py`), asa de campeonato e kit de corrida (categoria aerofólio, com números e faixas) e duas opções de faróis e lanternas. Por enquanto só o peso o diferencia na pilotagem; a estabilidade da marca depende de uma preparação base por modelo, que hoje é global.
- Cupê GT da Steiner: **Steiner Marmor**, duas portas do fim dos anos 70 (1480 kg), com modelo 3D (`gerar_steiner_marmor.py`), teto de vinil e kit esportivo (categoria aerofólio) e duas opções de faróis e lanternas. Por enquanto só o peso o diferencia na pilotagem; a estabilidade da marca depende de uma preparação base por modelo, que hoje é global.
- Perua executiva da Steiner: **Steiner Basalt**, quatro portas do começo dos anos 90 (1560 kg), com modelo 3D (`gerar_steiner_basalt.py`), aba de teto e kit aerodinâmico (categoria aerofólio) e duas opções de faróis e lanternas. Por enquanto só o peso a diferencia na pilotagem; a estabilidade da marca depende de uma preparação base por modelo, que hoje é global.
- Primeiro carro da Halvorsen: **Halvorsen Rattler**, muscle car fastback de 2 portas do fim dos anos 60 (1520 kg), com modelo 3D (`gerar_halvorsen_rattler.py`) e o pneu largo do Tropeiro, faixas de corrida e kit de arrancada (categoria aerofólio) e duas opções de faróis e lanternas. Por enquanto só o peso o diferencia na pilotagem; a força na reta da marca depende de uma preparação base por modelo, que hoje é global.
- Cupê de luxo da Halvorsen: **Halvorsen Kingsnake**, 2 portas do meio dos anos 70 (1820 kg, o mais pesado), com modelo 3D (`gerar_halvorsen_kingsnake.py`), estepe continental e chifres texanos (categoria aerofólio) e duas opções de faróis (uma com tampas na cor do carro) e lanternas. Por enquanto só o peso o diferencia na pilotagem; a força na reta da marca depende de uma preparação base por modelo, que hoje é global.
- Muscle hatch da Halvorsen: **Halvorsen Sidewinder**, 3 portas do fim dos anos 80 (1440 kg), com modelo 3D (`gerar_halvorsen_sidewinder.py`) com teto T e o pneu largo do Tropeiro, asa alta e faixas laterais (categoria aerofólio) e duas opções de faróis e lanternas. Por enquanto só o peso o diferencia na pilotagem; a força na reta da marca depende de uma preparação base por modelo, que hoje é global.
- Primeiro carro da Castellani: **Castellani Torre**, GT de 2 portas do começo dos anos 60 com V12 dianteiro (1150 kg), com modelo 3D (`gerar_castellani_torre.py`), número de corrida e bagageiro de viagem (categoria aerofólio) e duas opções de faróis e lanternas. Por enquanto só o peso o diferencia na pilotagem; a potência da marca depende de uma preparação base por modelo, que hoje é global.
- Supercarro em cunha da Castellani: **Castellani Bastione**, 2 portas do meio dos anos 70 com V12 central (1290 kg), com modelo 3D (`gerar_castellani_bastione.py`, que reaproveita o farol escamoteável do Hayate), asa em V e paralamas alargados (categoria aerofólio), duas opções de faróis móveis e duas de lanternas. Por enquanto só o peso o diferencia na pilotagem; a potência da marca depende de uma preparação base por modelo, que hoje é global.
- Supercarro de motor central da Castellani: **Castellani Rocca**, 2 portas do fim dos anos 80 com V12 central (1420 kg), com modelo 3D (`gerar_castellani_rocca.py`, que reaproveita o farol escamoteável do Hayate), asa baixa e kit de competição (categoria aerofólio), duas opções de faróis móveis e duas de lanternas. Por enquanto só o peso o diferencia na pilotagem; a potência da marca depende de uma preparação base por modelo, que hoje é global.
- Primeiro carro da Brava: **Brava Jaguatirica**, cupê de fibra do começo dos anos 70 com motor traseiro (780 kg, o mais leve), com modelo 3D (`gerar_brava_jaguatirica.py`) mais estreito que a bitola da física, faixas GT e kit esporte (categoria aerofólio) e duas opções de faróis e lanternas. Por enquanto fica liberado na garagem como os outros; a raridade (celeiro, leilão) depende da economia e do mercado.
- Esportivo de luxo da Brava: **Brava Onça**, cupê do meio dos anos 80 com seis cilindros dianteiro (1250 kg), com modelo 3D (`gerar_brava_onca.py`, que reaproveita o farol escamoteável do Hayate), persiana traseira e kit turbo (categoria aerofólio), duas opções de faróis móveis e duas de lanternas. Por enquanto fica liberado na garagem como os outros; a raridade depende da economia e do mercado.
- Buggy da Brava: **Brava Maracajá**, buggy de fibra do fim dos anos 70 com motor traseiro exposto (650 kg, o mais leve), com modelo 3D (`gerar_brava_maracaja.py`) de banheira aberta, santantônio e o pneu largo do Tropeiro, capota de lona e prancha com estepe (categoria aerofólio) e duas opções de faróis e lanternas. Por enquanto fica liberado na garagem como os outros.
- Peças como `Resource` que modificam a preparação: preparação final = base do modelo + peças instaladas.
- Dinheiro, prêmio por corrida e uma loja simples. Comprar carros e pintura passa a custar (hoje está tudo liberado).
- Mais itens de personalização: vidros, altura, adesivos.
- Dano mecânico básico (pneus, suspensão) e reparo em oficina.
- Textos de tela com `tr()`.
- Testes de unidade para as regras de economia.

## Fase 3: pilotos e equipe

- `Piloto` como dado: carro, especialidade, condição de recrutamento.
- Recrutar um piloto e a disputa em dupla, com escalação e soma de colocações.
- As regras da disputa ficam em dados e independem de quem controla cada carro, já preparando o multiplayer.

## Fase 4: a ilha

- Terrain3D e modelos no lugar dos blocos, quando o traçado do trecho estiver aprovado.
- Divisão do mapa em regiões carregadas sob demanda.
- Polícia com calor por região, calendário e celular.

## Fase 5: carreira

- Os três atos da história, reputação de rua e oficial, equipes rivais, leilões, aposta de carro e recompra.

**Multiplayer** fica depois da fase 5. O que se faz antes para não fechar a porta: controladores separados (fase 0), regras de disputa em dados (fase 3) e corrida que não assume que só há um jogador humano.

# 7. Fluxo de trabalho no Git

- `main` sempre jogável. Cada tarefa numa branch curta: `fase0/comando-piloto`, `fix/re-no-morro`.
- Commits pequenos, com mensagem em português dizendo o que muda para quem joga ou para quem programa.
- Uma tag por fase concluída: `v0.1-fundacao`, `v0.2-prototipo`.
- Tarefas como issues no GitHub, agrupadas por fase num quadro (GitHub Projects).
- Assets grandes (modelos, texturas, áudio) entram com Git LFS a partir da fase 1; o `.gitattributes` já existe e só precisa das novas extensões.
- Um só documento de design: manter `docs/planejamento.md` como fonte e gerar o `.docx` quando for preciso, em vez de versionar os dois.

# 8. Testes e verificação

- **Regressão de física:** o piloto automático roda as quatro combinações de rota e preparação e compara com uma tabela de tempos de referência. Um script `testes/rodar_todos` faz isso pela linha de comando, sem janela.
- **Testes de regras:** economia, reputação, aposta e recompra são lógica pura, sem física, e ganham testes de unidade (GUT ou gdUnit4) a partir da fase 2.
- **Ferramentas:** `fotos` e `teste_re` continuam como utilitários.
- **Integração contínua (opcional):** uma Action do GitHub com a Godot em modo headless roda os testes a cada push.

# 9. Desempenho

O alvo de referência é o PC de desenvolvimento: FX-8300 e RX 580 8 GB, a 60 fps em 1080p com Forward+.

- A física roda a 120 Hz e o FX-8300 é fraco por núcleo. Cada carro com IA custa quatro raycasts e um corpo rígido por quadro, então rivais distantes devem usar uma simulação simplificada.
- Medir com o profiler da Godot ao fim de cada fase, antes de adicionar mais carros ou região.
- Para a ilha inteira: carregamento por região, níveis de detalhe e iluminação planejada para a noite, que é onde o jogo passa mais tempo.

# 10. Decisões tomadas

- **Encontro libera o rival** (3 de dezembro de 2026). O rival não aparece na prova até o jogador falar com ele no encontro, à noite. Isso dá motivo para explorar e usar o relógio, e o progresso fica salvo. A largada continua na garagem.
- **Rival batível pelo ritmo** (3 de dezembro de 2026). A IA do rival é a mesma do piloto automático, com as velocidades multiplicadas por `ritmo` (0,6 no Dimas). Assim um rival novo é só um `.tres`, e a dificuldade é um número.
- **Motor de física: Jolt** (2 de dezembro de 2026). Fixado no `project.godot`. O projeto usava a física antiga da Godot, que ainda é o padrão na 4.7. Com o Jolt, os tempos do piloto automático mudaram no máximo 0,2 s: 50,56 e 57,09 s na Estrada antiga, 66,47 e 46,86 s no Atalho de terra. Motivos: desempenho com muitos carros, menos solavancos nas emendas das estradas e do terreno, e é o motor que a Godot vai priorizar.

# 11. Decisões em aberto

- **Ferramenta de testes de unidade:** GUT ou gdUnit4.
- **Quando adotar o Terrain3D:** depois de aprovar o traçado do trecho (proposta: fase 4) ou já na fase 1.
- **Registro de decisões:** cada decisão importante vira uma nota curta em `docs/decisoes/` (contexto, decisão, consequência), para lembrar o porquê depois.
