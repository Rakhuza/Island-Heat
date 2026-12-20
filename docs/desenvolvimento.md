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
      carro.gd             física: motor, freio, câmbio e as quatro rodas
      carro_visual.gd      graybox hoje, modelo amanhã
      comando_piloto.gd    acelerar, frear, direcao, freio_de_mao
      resgate.gd           reposiciona o carro capotado ou caído
    roda/
      roda_veiculo.gd      uma roda: suspensão por raycast e pneu (carro e carreta)
    implemento/            o que o caminhão traz atrás e se mexe (Implemento; basculante.gd: a caçamba; poliguindaste.gd: os braços; material_caindo.gd: as partículas)
    cacamba/               CacambaEntulho: a caçamba de entulho no chão, um corpo próprio
    carreta/
      carreta.gd           semirreboque: rodas sem tração, pés de apoio, engate na quinta roda, rampas
      carga_paletes.gd     CargaPaletes: as portas do baú, a passagem do bitrem e os paletes que entram e saem (só visual)
      carga_feixes.gd      CargaFeixes: os feixes de toras e as cintas da florestal (só visual)
    controladores/
      controlador_piloto.gd  base de quem dirige
      controlador_jogador.gd
      controlador_ia.gd    segue uma linha de corrida (nasce do autopiloto)
      controlador_estacionado.gd  ninguém dirige: freio de mão puxado
      controlador_trafego.gd segue uma faixa do tráfego, freando para quem está à frente
      controlador_rota.gd  ControladorRota: tráfego numa rota que cresce, com limite por trecho e freada antes das curvas
    simples/
      veiculo_simples.gd   VeiculoSimples: carro do tráfego comum (modelo 3D e caixa de colisão, sem física de carro)
    dados/
      preparacao.gd        acerto calculado do carro (fábrica + montagem; a ficha é aplicada por ajustada_para())
      montagem.gd          Resource do que o dono fez no desempenho: peças e ajustes (vazia = de fábrica)
      ajustes.gd           os ajustes: pontas, peça que destrava, faixa por nível e efeito
      composto_pneu.gd     Resource de composto de pneu
      pneus/               rua, esportivo, semi_slick, misto, drift
      peca_desempenho.gd   Resource de peça de desempenho: categoria, nível, preço, potencial, efeitos
      marca_peca.gd        Resource de marca de peças: faixa, rendimento, preço, categorias
      material_carga.gd    Resource de material a granel (peso por m³ e textura)
      materiais/           terra, areia, pedra
      modelo_carro.gd      Resource de modelo: massa, ficha de desempenho, acerto de fábrica, colisão, cor, modelo 3D
      personalizacao.gd    Resource do que o jogador mudou no carro (pintura; depois rodas, vidros…)
      paleta_pintura.gd    Resource com as cores que se pode escolher
      paletas/             pintura.tres
      peca_visual.gd       Resource de peça de estilo: categoria, .glb, carros em que serve
      pecas_visuais/       aerofolio/, aros/, farois/, lanternas/ (um .tres por peça)
      modelos/             um .tres por carro, 34 ao todo (vetra_sabia.tres, montana_tropeiro.tres,
                           kaizen_hayate.tres, …; a lista está em docs/carros.md)
      pecas/               uma pasta por categoria (admissao/, escape/, …) e marcas/

  mundo/
    pisos.gd               lista única de pisos e nomes de exibição
    ciclo_dia_noite.gd     céu, sol ou lua, luz ambiente e postes conforme a hora
    veiculos_mundo.gd      veículos que não são do jogador: estacionados e carretas paradas (sorteados pela frequência)
    trafego.gd             veículos andando nas faixas, que voltam ao começo no fim
    estrada.gd             estrada com piso, a partir de pontos — quando houver o 2º trecho
    patio.gd               Patio: base dos pátios de trabalho (chão, mureta, postes, placas)
    cargas/
      patio_cargas.gd      PatioCargas: a tulha que enche a carreta de grãos a moega onde ela esvazia e a doca do baú
      braco_enchimento.gd  BracoEnchimento: os braços que enchem o tanque no pátio de cargas
      descarga_posto.gd    DescargaPosto: as bocas do posto e a mangueira do tanque
      grua_toras.gd        GruaToras: a grua que põe (ou tira) os feixes da florestal, um a um
      portico_conteineres.gd  PorticoConteineres: o terminal, a pilha e o pórtico que põe e tira o contêiner
    obras/
      patio_obras.gd       PatioObras: os silos que carregam a caçamba do jogador
      monte_carga.gd       MonteCarga: um monte de material no chão, que cresce e fica sólido
      montes_mundo.gd      MontesMundo: os montes despejados (seção "obras" do save)
      cacambas_mundo.gd    CacambasMundo: as caçambas de entulho no chão (mesma seção)
    trechos/
      sudeste_capital/
        sudeste_capital.tscn
        gerador.gd         monta o trecho em graybox e expõe marcadores
        rotas.tres         pontos das rotas em dados — quando o traçado for editado no editor
    ilha/                  a ilha inteira (fase 4), em graybox: terreno (Terrain3D), vias, viadutos e construções
      ilha.tscn, ilha.gd   terreno, mar, céu e sol; transform_largada() e marcadores
      terreno_ilha.gd      TerrenoIlha (Terrain3D): importa o relevo, pinta as cores e diz o piso de cada ponto
      vias_ilha.gd         ViasIlha: as vias como malhas (pista, faixas, meio-fio, cruzamentos), com colisão por piso
      viadutos_ilha.gd     ViadutosIlha: os tabuleiros dos viadutos da rodovia, com mureta e piso de asfalto
      predios_ilha.gd      PrediosIlha: as construções (caixas por MultiMesh), com colisão por bloco
      predios_ilha.gdshader  janelas nas paredes, parte delas acesa à noite
      postes_ilha.gd       PostesIlha: postes das ruas e avenidas, luz no asfalto à noite e luzes reais perto da câmera
      rede_vias.gd         RedeVias: cruzamentos e vias como rede de navegação, mão da rodovia, faixas e curvas de ligação
      navegador_rede.gd    NavegadorRede: monta e estende as rotas (escolha nos cruzamentos, limite de cada via)
      trafego_comum.gd     TrafegoComum: o tráfego comum, VeiculoSimples sem física de carro, em volta do jogador
      corredores_ilha.gd   CorredoresIlha: poucos esportivos com a simulação completa, mais rápidos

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
    piloto.gd              Resource Piloto: carro, montagem, cor, rota preferida, ritmo
    elenco/                dimas.tres …
  garagem/
    garagem_jogador.gd     carro em uso, personalização e montagem de cada carro e estoque de peças, no save ("garagem")
    frota_jogador.gd       veículos do jogador deixados no mundo (estacionados ou na cegonha) e a troca de veículo, no save ("frota")
  carreira/                reputação, equipes, economia — fases 2 e 3
  policia/                 calor por região — fase 4

  camera/
    camera_perseguicao.gd  perseguição, interna, frontal, capô e livre
  ui/
    hud/                   velocímetro, cronômetro, avisos e mini mapa (mini_mapa.gd e .gdshader)
    resultado/             painel de chegada
    garagem/               menu da garagem: carro, pintura, peças de estilo e de desempenho
    menus/                 menu inicial (cena de abertura) e o estilo comum dos menus
    mapa/                  mapa grande da ilha (mapa_ilha.gd), aberto com Tab
    showroom/              os carros de fábrica, um de cada vez, com a ficha
    vitrine/               palco de exposição: piso, luzes, carro parado e câmera em órbita
    celular/               fase 4

  assets/
    terreno/               gerados por ferramentas/mapa/gerar_relevo.py: relevo_ilha.r16 (alturas
                           que o jogo lê), relevo_ilha.png (as mesmas, para ver), relevo_ilha.json
                           (escala), pisos_ilha.png (piso por pixel), cores_ilha.png (cores do graybox),
                           viadutos.json (tabuleiros dos viadutos) e vias.json (eixo de cada via, com altura);
                           predios.json (construções) sai de ferramentas/mapa/gerar_predios.py e
                           gps_ilha.png (mapa do mini mapa e do mapa grande) e gps_ilha.json (nomes
                           das regiões e dos lugares, legenda), de ferramentas/mapa/gerar_gps.py
    modelos/carros/        um .glb por carro (e as texturas extraídas na importação)
    modelos/personalizacao/  aerofolio/, aros/, farois/, lanternas/ (um .glb por peça)
                           depois: texturas/, sons/, fontes/
  ferramentas/blender/     geradores dos modelos (fora do projeto Godot, .gdignore)
    comum.py               peças comuns: texturas, carroceria, cabine, rodas, exportação
    carros/                gerar_<id>.py, um por carro
    pecas/                 gerar_aerofolios.py, gerar_aros.py, gerar_farois.py, gerar_lanternas.py
  ferramentas/mapa/        rotular_mapa.py (mapa com legenda), gerar_relevo.py (mapa de alturas e vias)
                           e gerar_predios.py (construções) e gerar_gps.py (mapa do mini mapa), nessa ordem
  addons/terrain_3d/       plugin Terrain3D 1.1.0 (bibliotecas de Windows e Linux x86_64)
  main.tscn, main.gd       monta a sessão e liga os sistemas
  passeio_ilha.tscn, .gd   passeio livre pela ilha inteira (menu inicial → Ilha)

  testes/
    rodar_todos.sh         roda tudo e compara com os tempos de referência
    autopiloto.*           regressão de física (tempos)
    corrida_rival.*        prova com o rival: placar e tempo do rival
    fluxo_corrida.*        largada, rota, chegada, painel, garagem, encontro e desafio
    trevo.*                a IA sobe a alça e entra na rodovia
    menu.*                 menu inicial e showroom: botões, a opção do engate, os carros, dia e noite
    basculante.*           caçamba do Jatobá: carga, erguer, despejar, frear cheio e tombar no terreno torto
    poliguindaste.*        Angico: pegar e largar a caçamba de entulho, realista e assistido, garagem e save
    obras.*                pátio de obras: carregar, despejar num monte, trocar de veículo e reabrir com a carga
    graneleiro.*           graneleiro e pátio de cargas: engatar, encher na tulha, esvaziar na moega, dirigindo, e o save
    bau.*                  baú e doca: portas, encostar de ré, embarcar e desembarcar paletes, e o save
    tanque.*               tanque: encher no braço, descarregar no posto, a via de serviço, dirigindo, e o save
    florestal.*            florestal: as gruas que carregam e descarregam feixes, dirigindo, e o save
    parada.*               carretas soltas, cheias e vazias, que ficam onde foram deixadas
    conteiner.*            porta-contêiner: o pórtico que põe e tira, dirigindo, a pilha e o save
    prancha.*              prancha: caminhões que sobem, travam, viajam e descem, engatada e solta, e o save
    bitrem.*               bitrem graneleiro: formar de ré, encher e esvaziar as duas, dirigindo, o save e o 4x2
    bitrem_tanque.*        bitrem tanque: encher pelas quatro bocas, as duas mangueiras no posto, dirigindo, e o save
    bitrem_bau.*           bitrem baú: encostar de ré na doca, a passagem entre os dois, dirigindo, e o save
    bitrem_florestal.*     bitrem florestal: a grua que enche e esvazia as duas, dirigindo, uma de cada vez e o save
    peso.*                 carretas cheias e bitrem, com caixas no lugar dos modelos
    carreta.*              cegonha: engate realista e assistido, puxar, desengatar e carros nos dois andares
    carga.*                carros travados na cegonha: travar, puxar, descer, assistido, save e garagem
    trafego.*              veículos do mundo: frequência, parada de caminhões e tráfego na rodovia
    trafego_carretas.*     cada carreta do catálogo no tráfego: andar cheia, parar atrás de um carro e ser trocada
    camera.*               modos de câmera, enquadramento e câmera livre
    ilha.*                 relevo no Terrain3D, vias, construções, pisos, colisão e o carro andando na ilha
    trafego_ilha.*         rede das vias, mão da rodovia e o tráfego rodando pela ilha, na pista
    unidade/               testes de regras: economia, reputação, aposta
    ferramentas/           fotos.*, fotos_ilha.*, teste_re.*, ficha.* (mede todos os carros numa reta)
  docs/                    planejamento.md, desenvolvimento.md, carros.md, personalizacao.md
    imagens/               mapa, relevo, construções da ilha, carros/ e personalizacao/
```

**Regra de dependência:** qualquer pasta pode usar `core/`, e corridas, carreira e interface podem usar `veiculos/` e `mundo/`, mas `veiculos/` e `mundo/` não conhecem `corridas/`, `carreira/` nem `ui/`. Na prática: o carro e o mapa nunca importam nada de corrida, carreira ou interface.

# 4. Contratos entre sistemas

O que cada sistema oferece e do que depende. Mudar o interior de um sistema é livre; mudar o contrato exige revisar quem o usa.

| Sistema | Recebe | Oferece |
|---|---|---|
| Carro | um `ModeloCarro` (com a ficha de desempenho e o acerto de fábrica), uma `Montagem` (peças e ajustes; vazia = de fábrica), um `ControladorPiloto` | velocidade, marcha, piso atual, rodas no chão, `teleportar()`; sinais `piso_mudou`, `bateu` (fase 2) |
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
- Primeiro rival (Dimas, `Piloto` em `pilotos/elenco/`), usando o `ControladorIA` com um `ritmo` que o deixa batível (≈ 61 s pela Estrada antiga). Corre com o Montana Tropeiro; o Kaizen fica estacionado no encontro.
- Prova com colocação: `GerenciadorCorrida` aceita rivais, e o painel mostra a posição e o placar. Carros colidem entre si.
- Relógio do jogo (autoload `Relogio`) e ciclo de dia e noite; H na garagem passa uma hora.
- Trevo: avenida até uma alça que sobe para a rodovia, com abertura no guarda-corpo e barreiras nas pontas da rodovia.
- Encontro no posto do trevo, das 19h às 2h (`Encontro` em `encontros/dados/`). O Dimas desafia o jogador com E e passa a esperar na garagem; o desafio fica salvo na seção `progresso`.

Falta:

- Teste com jogadores de fora (o critério de pronto abaixo).

**Pronto quando:** um jogador de fora completa as duas rotas contra o rival e consegue dizer qual carro prefere em cada uma.

## Fase 2: garagem, peças e dano

Já adiantado: **menu da garagem** (M), com troca entre os carros, pintura numa paleta de época e peças de estilo (aerofólio, aros, faróis e lanternas), tudo salvo por carro em `GaragemJogador`. O carro troca de modelo sem ser recriado (`Carro.trocar_modelo()`); o `CarroVisual` monta as peças da `Personalizacao` sobre o modelo e só se remonta quando as peças mudam.

- **21 carros novos**, três por marca nas oito marcas do planejamento (24 ao todo), cada um com modelo 3D gerado no Blender e duas opções de aerofólio, faróis e lanternas. O catálogo está em [carros.md](carros.md). Por enquanto todos ficam liberados na garagem. A raridade da Brava (celeiro, leilão) depende da economia e do mercado.
- **Hongxing** (dezembro de 2026), a nona marca, chinesa: o sedã Huashan, o jipe Kunlun e a limusine Taishan, com modelo 3D e as mesmas duas opções de aerofólio, faróis e lanternas. Ficam depois das quatro marcas novas na ordem da garagem (`ordem` 40 a 42).
- **Morikawa** (dezembro de 2026), a segunda marca japonesa: o hatch Kitsune, o sedã de rali Ookami e o cupê de motor central Taka (`ordem` 43 a 45).
- **Ficha de desempenho por carro** (dezembro de 2026): cada `ModeloCarro` tem potência, velocidade máxima, tração e multiplicadores de aderência, terra, agilidade e freios, e o carro usa a preparação escolhida ajustada a essa ficha (`Preparacao.ajustada_para()`, em `Carro.preparacao_final`). O motor passou a entregar potência e o arrasto de cada carro é calculado pela ficha (ver decisões). A IA mede o raio das curvas e lombadas e freia antes delas, e serve para qualquer carro. O showroom mostra a ficha e barras que comparam o carro com os outros; `testes/ferramentas/ficha.tscn` mede todos numa reta, e `testes/autopiloto.tscn -- modelo=<id>` faz o sprint com qualquer carro.
- **Geometria por carro** (dezembro de 2026): cada `ModeloCarro` tem os seus eixos, bitola e raio de roda (grupo Rodas), que a física e o `CarroVisual` usam; o padrão é o dos 24 primeiros carros.
- **Quatro marcas novas** (planejadas em dezembro de 2026): Bridger (EUA, 4x4), Ashcombe (Inglaterra, esportivos de fibra), Ricci (Itália, populares) e Vernay (França, rali), três carros cada (36 ao todo), descritas no [planejamento](planejamento.md). Ordem: um carro por marca primeiro, o que testa algo novo (Bridger Mesa, Ricci Grillo, Ashcombe Wren e Vernay Izoard, já no jogo), depois os outros, aproveitando geradores (o Turini parte do Izoard, a Timberline divide a frente com a Badlands, o Merlin e o Volpino usam o escamoteável do Hayate). Fichas propostas:

  | Carro | Ano | Massa | Potência | Vel. máx. | Tração | Aderência | Terra | Agilidade | Freios | Entre-eixos | Roda |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | Bridger Mesa | 1972 | 1450 kg | 135 cv | 145 km/h | integral | 0,85 | 1,30 | 0,95 | 0,85 | 2,25 m | 0,38 m |
  | Bridger Badlands | 1985 | 1790 kg | 190 cv | 165 km/h | integral | 0,85 | 1,35 | 0,80 | 0,80 | 2,95 m | 0,40 m |
  | Bridger Timberline | 1988 | 1780 kg | 170 cv | 175 km/h | integral | 0,90 | 1,20 | 0,80 | 0,90 | 2,75 m | 0,37 m |
  | Ashcombe Wren | 1963 | 600 kg | 95 cv | 170 km/h | traseira | 1,10 | 0,85 | 1,20 | 1,15 | 2,25 m | 0,30 m |
  | Ashcombe Lapwing | 1975 | 1150 kg | 140 cv | 205 km/h | traseira | 1,05 | 0,90 | 1,05 | 1,05 | 2,55 m | 0,33 m |
  | Ashcombe Merlin | 1981 | 1050 kg | 210 cv | 240 km/h | traseira | 1,15 | 0,85 | 1,15 | 1,15 | 2,45 m | 0,33 m |
  | Ricci Grillo | 1965 | 540 kg | 25 cv | 105 km/h | traseira | 0,95 | 0,95 | 1,25 | 0,95 | 1,85 m | 0,28 m |
  | Ricci Calabrone | 1988 | 850 kg | 115 cv | 195 km/h | dianteira | 1,00 | 1,00 | 1,10 | 1,00 | 2,35 m | 0,30 m |
  | Ricci Volpino | 1976 | 900 kg | 75 cv | 170 km/h | traseira | 1,10 | 0,90 | 1,15 | 1,05 | 2,20 m | 0,30 m |
  | Vernay Galibier | 1971 | 720 kg | 125 cv | 210 km/h | traseira | 1,00 | 1,20 | 1,20 | 1,05 | 2,10 m | 0,30 m |
  | Vernay Turini | 1982 | 970 kg | 200 cv | 215 km/h | traseira | 1,05 | 1,25 | 1,10 | 1,05 | 2,40 m | 0,31 m |
  | Vernay Izoard | 1985 | 880 kg | 110 cv | 190 km/h | dianteira | 1,05 | 1,00 | 1,10 | 1,00 | 2,40 m | 0,30 m |

  A pane elétrica da Ashcombe e a pouca robustez dos Ricci dependem do dano e do potencial de preparação; até lá, as marcas se distinguem só pela ficha.
- **Câmeras** frontal, de capô e livre, além da de perseguição e da interna, e comando de faróis (L), que também abre e fecha os escamoteáveis.
- **Menu inicial** (cena de abertura) com Iniciar, Showroom e Sair, e o carro do jogador num palco ao fundo. **Showroom** com os carros de fábrica agrupados por marca (as marcas na ordem da garagem, os carros de cada uma por ano; `Showroom.agrupar_por_marca()`), a ficha de cada um e dia e noite para ver os faróis escamoteáveis. O palco (`PalcoVitrine`) para o `Relogio` enquanto existe e devolve a hora ao sair.

Falta:

- Ajustar as fichas dos carros pelo que os jogadores sentirem.
- Tunagem: cada carro sai de fábrica com desempenho próprio e o jogador o adapta com peças de desempenho (níveis e marcas) e ajustes. Plano completo em [tunagem.md](tunagem.md), desenvolvido na branch `fase2/tunagem`. Primeira leva feita (etapas 1 a 4): acerto de fábrica por carro, saíram as preparações Asfalto e Terra e a tecla T; 47 peças de desempenho e 25 marcas como dados, aplicadas pela `Montagem`; peças de desempenho no menu da garagem, com estoque e montagem salvos por carro; ajustes destravados pelas peças, com a ficha antes e depois. Da segunda leva (física nova), já entraram a aerodinâmica (pressão por eixo, arrasto extra, as peças da linha Aerofólio contando na física, a categoria de peças de aerodinâmica e o ajuste do ângulo da asa), a massa girante (rodas leves, embreagem e volante, e o peso dos aros), o autoblocante, as barras estabilizadoras (com o equilíbrio entre os eixos) e o nitro (garrafa que enche na garagem e um pouco dirigindo bem, barra no HUD, chama, proibido em prova legal). Por último, a largada (a roda motriz patina saindo parado com força demais) e o controle de largada, com o giro de largada; a segunda leva está concluída. Depois dela, turbo ou compressor (pressão que enche com atraso) e redução de peso. O ar passou a segurar o carro de fábrica na velocidade da ficha (o arrasto extra tira final), e o save foi para a versão 3.
- Caminhões e carretas: cinco marcas de caminhão (Imbuia, Harlan, Norrvik, Tetsuyama, Eisenhardt), quatro cavalos mecânicos (Norrvik Älg, Harlan Grizzly, Eisenhardt Amboss e Tetsuyama Kabuto), física de caminhão realista, carreta que engata e desengata, cegonha que leva carros, graneleiro que carrega e descarrega soja, baú que carrega e descarrega paletes na doca, tanque que leva gasolina do pátio ao posto, florestal que as gruas carregam de toras, porta-contêiner que o pórtico do terminal carrega, prancha que leva caminhões, bitrens graneleiro, tanque, baú e florestal para cavalo 6x4 (as carretas, em [carretas.md](carretas.md)), e caminhões e carretas no mundo. Plano completo em [caminhoes.md](caminhoes.md), desenvolvido na branch `fase2/caminhoes`.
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

Já adiantado: **a ilha inteira em graybox no Terrain3D** (dezembro de 2026). O relevo gerado a partir do mapa entra num `TerrenoIlha` (`mundo/ilha/`), com cores por altitude e declividade e o piso de cada ponto. O menu inicial tem **Ilha (prévia)**, um passeio livre com o carro da garagem, sem corrida nem encontros (`passeio_ilha.tscn`).

**Vias como malhas** (7 de dezembro de 2026): as 1.302 vias da ilha (356 km) são malhas montadas pelo `ViasIlha` a partir de `assets/terreno/vias.json`, com a largura e a cor do seu tipo, faixas pintadas (bordas e tracejado na rodovia, faixa dupla amarela e faixas brancas na avenida, eixo amarelo na Estrada antiga), meio-fio nas ruas e avenidas, saia até o terreno nas outras e uma placa redonda em cada cruzamento. A colisão é da própria pista, com o piso de cada via (ver decisões).

**Construções** (7 de dezembro de 2026): 22 mil caixas geradas a partir do mapa pelo `gerar_predios.py` e montadas pelo `PrediosIlha`: prédios na capital (mais altos no centro e nas avenidas, até uns 80 m), galpões no distrito industrial e no bairro do porto, casas na vila da serra e nos núcleos do litoral, sítios espalhados na zona rural. Nada na serra fora da vila, e os lugares dos autódromos, do aeroporto, do porto e do mirante ficam livres. Prévia em `docs/imagens/predios-ilha.png`.

**Capital e distrito redesenhados** (11 e 13 de dezembro de 2026): a malha da capital e do distrito industrial foi refeita (ruas mais densas, avenidas em outros lugares e, na segunda versão, a cidade indo até a costa norte e o anel da rodovia fechado em volta dela); o resto da ilha não mudou. O mapa entregue está em `docs/imagens/mapa-ilha-vias.png`, e as vias e os viadutos saem dele (ver decisões). A ilha tem 1.513 vias (445 km), 33 viadutos (38 sobre outra via, todos com 7 m de folga ou mais) e as construções sorteadas sobre elas. A largada do passeio fica na avenida que desce para a rodovia (pixel 1241, 906 do relevo).

**Tráfego na ilha** (17 de dezembro de 2026): dois tipos de carro dos outros rodam pelas vias em volta do jogador no passeio. O **tráfego comum** (120 carros, `TrafegoComum`) não tem física de carro: cada um é um `VeiculoSimples` (o modelo 3D pintado e uma caixa de colisão, num `AnimatableBody3D`) que anda pela rota, acelera e freia até a velocidade que o motorista planejaria (`ControladorRota.planejar()`) e segura distância de quem está à frente na mesma faixa (outro carro, um corredor ou o jogador); as rodas giram pela distância e, à noite, acendem as lentes e as lanternas, sem luz de verdade. O jogador bate nele como num obstáculo que anda. Os populares se repetem, pela frequência de cada modelo. Os **corredores** (6, `CorredoresIlha`) são `Carro` de verdade, esportivos (120 cv ou mais), com a simulação completa e um `ControladorRota` 35% mais rápido; longe do jogador (mais de 110 m) também andam sem física, congelados. A `RedeVias` transforma vias e tabuleiros numa rede (cruzamentos como nós), dá mão à rodovia (cada linha anda no sentido que deixa a outra à esquerda; 287 dos 319 trechos acharam a outra linha) e calcula as faixas, à direita do eixo e cortadas no raio dos cruzamentos, com uma curva que atravessa cada cruzamento; o `NavegadorRede` escolhe a saída em cada cruzamento (de preferência a mesma via e a mais reta), com a velocidade do tipo de via (45 km/h na rua, 65 na avenida, 100 na rodovia, 30 no cruzamento). Os carros nascem entre 80 e 480 m do jogador, fora da vista da câmera, e somem a 620 m; voltar a nascer só muda o lugar (trocar de modelo no meio do jogo travava a tela). Com 40 carros, cada um com física completa, o tráfego custava 4,1 ms por quadro de física e dava picos; agora, com 120 carros comuns e 6 corredores, custam juntos uns 1,8 ms no teste, que roda a tela a 120 Hz (o tráfego comum anda no `_process`, então a 60 fps custa a metade), sem picos depois da abertura (`testes/trafego_ilha.tscn`, na máquina dos testes). Para não comparar cada carro com todos, uma grade de 50 m diz quem está perto de quem; a mais de 220 m do jogador, o carro anda em quadros alternados, e a mais de 90 m da câmera as rodas não giram. Na tela, cada modelo tem umas 37 superfícies (37 chamadas de desenho): a partir de 70 m da câmera, o `VeiculoSimples` troca o modelo por uma versão de longe, uma malha só com duas superfícies (a pintura e o resto, com a cor média de cada material), pelo visibility range da Godot. Os corredores ainda não ultrapassam: no meio do tráfego, andam no ritmo dele.

**Mini mapa estilo GPS** (7 de dezembro de 2026): um círculo no canto do HUD com o mapa em volta do carro, girado para a frente do carro ficar para cima, a seta do carro no meio e o N na borda; o zoom abre com a velocidade (220 m de raio parado, 650 m a 160 km/h). O desenho é `assets/terreno/gps_ilha.png` (3 m por pixel, tema escuro: mar, terra, construções e as vias com a cor do seu tipo, mais largas que de verdade).

**Mapa grande** (7 de dezembro de 2026): Tab (↓ no direcional) abre o mapa da ilha inteira por cima do jogo, que fica pausado, com os nomes das regiões e dos lugares (autódromos, aeroporto, porto, mirante, vila da serra, cidade litorânea, península), a legenda das vias e o carro do jogador (seta com um círculo que pulsa). Roda do mouse, Q/E ou LB/RB aproximam; WASD, setas, analógico ou arrastar movem; Espaço (A) volta ao carro; Tab ou Esc fecham. Usa a mesma imagem do mini mapa, e os nomes vêm de `assets/terreno/gps_ilha.json`.

**Calçadas, postes e a cidade à noite** (7 de dezembro de 2026): as ruas e avenidas têm calçada atrás do meio-fio (2,5 e 3 m, na altura dele). Uns 12,5 mil postes (`PostesIlha`) ficam junto ao meio-fio das ruas (alternando os lados), das avenidas (dos dois lados, desencontrados) e das vias de paralelepípedo, e acendem nas horas do `CicloDiaNoite`: a luminária brilha, uma mancha de luz aparece no asfalto e 24 luzes de verdade vão para os postes mais perto da câmera. Os prédios e as casas têm janelas (shader), e à noite parte delas acende.

- Pontes de verdade no lugar dos tabuleiros retos dos viadutos (os em curva são uma sequência de trechos retos).
- Colisão dos postes (hoje o carro passa por eles), quando houver dano.
- Os lugares especiais: autódromos, aeroporto, porto, pátio e mirante (hoje só reservados, sem nada construído).
- Modelos no lugar dos blocos e prédios na capital, no distrito e nas vilas.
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

- **Regressão de física:** o piloto automático roda o Vetra Sabiá (pneu de rua) e a Vetra Seriema (pneu misto), de fábrica, nas duas rotas, e o Sabiá com duas montagens de teste (`testes/dados/`), e compara com uma tabela de tempos de referência. As regras das peças (catálogo, marcas, montagem) têm um teste sem física, `testes/pecas.tscn`. Um script `testes/rodar_todos` faz isso pela linha de comando, sem janela.
- **Testes de regras:** economia, reputação, aposta e recompra são lógica pura, sem física, e ganham testes de unidade (GUT ou gdUnit4) a partir da fase 2.
- **Ferramentas:** `fotos` e `teste_re` continuam como utilitários. `fotos_ilha` fotografa as vias da ilha (o meio de cada tipo, cruzamentos e um viaduto; `-- so=<nome>` tira só algumas). Sem placa de vídeo, roda com `xvfb-run` e o renderizador de compatibilidade (`--rendering-method gl_compatibility --rendering-driver opengl3`); com o Vulkan por software (lavapipe), o Terrain3D derruba a Godot.
- **Integração contínua (opcional):** uma Action do GitHub com a Godot em modo headless roda os testes a cada push.

# 9. Desempenho

O alvo de referência é o PC de desenvolvimento: FX-8300 e RX 580 8 GB, a 60 fps em 1080p com Forward+.

- A física roda a 120 Hz e o FX-8300 é fraco por núcleo. Cada carro com IA custa quatro raycasts e um corpo rígido por quadro, então rivais distantes devem usar uma simulação simplificada.
- Medir com o profiler da Godot ao fim de cada fase, antes de adicionar mais carros ou região.
- `testes/ferramentas/medir_desenho.tscn` conta triângulos e chamadas de desenho (cada modelo a várias distâncias, o trecho da garagem e a ilha), para comparar antes e depois de mexer nos modelos. Não mede fps.
- **Caminhões refinados** (19 de dezembro de 2026): os cinco novos têm de 9 a 15 mil triângulos (antes, 6 a 10 mil). No trecho da garagem, com os oito caminhões do mundo trocados por eles, a tela vai de 56,5 para 64,7 mil triângulos na parada de caminhões e de 80,3 para 85 mil vista do alto, com 8 a 15 chamadas de desenho a mais. Na ilha nada muda, porque o tráfego de lá só tem carros (uns 600 a 660 mil triângulos e 840 a 940 chamadas). O fps no PC de referência ainda não foi medido.
- A versão de longe do `VeiculoSimples` junta as superfícies, mas guarda todos os triângulos do modelo: antes de pôr caminhões no tráfego da ilha, vale simplificar essa malha.
- Para a ilha inteira: carregamento por região, níveis de detalhe e iluminação planejada para a noite, que é onde o jogo passa mais tempo.

# 10. Decisões tomadas

- **Viadutos achados no mapa entregue** (13 de dezembro de 2026). O mapa no estilo do GPS não marca os viadutos, e as marcas pretas do desenho ficaram nos lugares do anel antigo da rodovia. Agora, com o mapa, o `gerar_relevo.py` acha os viadutos nele (`viadutos_do_mapa`), pela regra do projeto: onde a rodovia cruza uma via que não é alça, é ponte ou viaduto, com a rodovia por cima. O mapa desenha a rodovia por cima, então a outra via some sob ela: duas pontas soltas de frente uma para a outra, até 30 px de distância, com a rodovia no meio, marcam um viaduto; onde a outra via foi desenhada por cima, ela atravessa a faixa da rodovia e também conta. Em volta de cada cruzamento fica uma área de 9 px (40 m) de raio, e dentro dela a via de baixo é cortada junto da rodovia, para o resto (tabuleiros, via por baixo, aterro) seguir como antes. As marcas do desenho só valem sem o mapa.
- **Junções mais suaves e calçada nas esquinas em ângulo** (12 de dezembro de 2026). A passagem do plano do cruzamento para o perfil da via ficou com 14 m (era 8 m) e não passa da rampa máxima do tipo: uma varredura sai de cada cruzamento limitando a rampa ponto a ponto, até o perfil já caber nela ou até o trecho do outro cruzamento. Antes, só a distância até o cruzamento era limitada, e a pista ficava plana e depois despencava. O plano de um cruzamento não passa da rampa máxima da via principal, e dois cruzamentos ligados por uma via curta têm as alturas aproximadas até a rampa entre eles caber (`NIVELAR_*`). A simplificação das vias aceita só 4 cm de erro na altura (`TOL_ALTURA_M`; eram 12 cm, que em poucos metros viravam vários por cento de rampa). Trechos de 4 m perto dos cruzamentos acima da rampa do tipo (+2%): de 1,6% para 0,2%. No `ViasIlha`, o meio-fio e a calçada param onde nenhum ponto da largura deles entra na boca da outra via: num ângulo agudo é a borda de fora da calçada que encosta primeiro, e o corte só olhava a de dentro. Pontas de calçada que entravam na pista de outra via: de 1.008 para 92, entre 3.400.
- **Cruzamentos nivelados** (12 de dezembro de 2026). A placa de cada cruzamento era um disco horizontal na altura do ponto, e a seção de cada via é horizontal: numa rampa, a borda de baixo do disco ficava acima do asfalto, e uma rua que chegava a uma avenida inclinada ficava com as quinas acima ou abaixo dela. Além disso, dois cruzamentos no mesmo lugar (dois Ts, um de cada lado da avenida) tinham alturas diferentes, e uma via curta entre dois cruzamentos tinha a altura de um puxada pelo outro. Agora cada cruzamento tem um plano (`planos` em `vias.json`): a altura do ponto e a rampa da via principal, medida ao longo dela, até 15%. A placa e o trecho de cada via dentro do raio ficam nesse plano (no `ViasIlha`, a seção acompanha a rampa dele), e a via passa aos poucos para o próprio perfil em até 8 m além do raio, sem passar da rampa máxima do tipo onde isso é possível. Cruzamentos a menos de 18 m um do outro viram um só, e as vias ganham pontos a cada pixel antes de serem postas no plano (perto do cruzamento, a via é uma reta só até o ponto dele). Medido na colisão da Godot, com raios a cada 50 cm no miolo de 230 cruzamentos: a maior quina (segunda diferença da altura) caiu de 15 para 5 cm na mediana, e os cruzamentos com quina acima de 20 cm, de 67 para 19. Os que sobram são, na maioria, dois cruzamentos muito perto com muito desnível entre eles, que vêm do perfil do terreno.
- **Vias lidas do mapa entregue** (12 de dezembro de 2026). O desenho tem 1.536 px e traços grossos (uma avenida tem uns 45 m de largura); o esqueleto desses traços entortava nos cruzamentos, e as vias do jogo não seguiam o mapa. Agora o `gerar_relevo.py` lê as vias de `docs/imagens/mapa-ilha-vias.png`, o mapa no estilo do GPS (as cores de `gerar_gps.py`, em qualquer resolução, cobrindo o mesmo retângulo do desenho), e reduz cada tipo para a resolução do relevo, onde as linhas ficam com 2 a 4 px. O desenho continua dando as regiões, o mar, os lugares e os viadutos (os traços pretos). Sob os viadutos e sob os nomes e pontos dos lugares escritos no mapa, valem as vias do desenho: o mapa corta a rodovia para mostrar a via de baixo, e os nomes tapam as vias. Se o mapa não existir, tudo sai do desenho, como antes. Com as linhas finas, os nós de um cruzamento ficam a poucos pixels um do outro (`JUNTAR_CRUZAMENTO_PX` caiu de 12 para 5). Mediana do desvio das avenidas que atravessam um cruzamento: 1,8°. Para mudar as vias, troque o mapa, de preferência sem os nomes por cima.
- **Cruzamentos por hierarquia** (11 de dezembro de 2026). O ponto de cada cruzamento saía do encontro das retas de chegada de todas as vias, com o mesmo peso, e cada rua que encostava numa avenida a puxava para o seu lado: as avenidas andavam em zigue-zague. Agora só a via mais importante que chega ao cruzamento decide o ponto (`HIERARQUIA` em `gerar_relevo.py`: rodovia, alça, avenida, Estrada antiga, rua, paralelepípedo, terra). Se ela atravessa o cruzamento (duas chegadas com até 35° de desvio da reta), o ponto fica sobre a reta dela, ajustada aos dois lados, e ela segue sem dobra; as vias menores é que se dobram para chegar a ele. A direção de chegada é medida fora da mancha do cruzamento, onde o esqueleto do traço grosso já não entorta. Mediana do desvio das avenidas que atravessam um cruzamento: 3,4°; as que passam de 20° são curvas do desenho ou esquinas onde a avenida vira.
- **Traçado das vias e viadutos fiéis ao desenho** (7 de dezembro de 2026). Comparando o mapa gerado com o desenho, havia três defeitos. (1) Cruzamentos tortos: o traço grosso do desenho (uma avenida tem uns 12 px no relevo) fazia o esqueleto de um cruzamento sair com dois ou três nós a alguns pixels um do outro, e as vias entortavam ou davam um degrau para chegar a cada um. Agora os nós de cruzamento ligados por até 12 px (54 m, menos que o traço) viram um só, no ponto onde as retas de chegada das vias se encontram, e cada via chega reta a ele; olhos e laços curtos que voltam ao mesmo cruzamento somem. Trechos de até 60 m entre dois cruzamentos caíram de 270 para 6, e o desvio das avenidas nos últimos metros antes do cruzamento caiu de 12° para 6,5° (mediana). (2) Pistas cortadas nos viadutos: 47 pontas de rodovia ou alça chegavam a um viaduto e não ganhavam tabuleiro (o pareamento só ligava duas pontas alinhadas a menos de 250 m, pegando o par mais barato primeiro, e o tabuleiro era sempre reto). Agora as pontas ligadas pelo eixo desenhado dentro do viaduto viram um tabuleiro que segue esse eixo, em curva se for o caso (gravado como uma sequência de trechos retos); a alça que entra na pista sobre o viaduto vira um ramo que termina nela; as que sobram são pareadas em linha reta até 450 m, sem a escolha gulosa; e os pedaços do eixo da rodovia que nenhum tabuleiro usa voltam para o chão. A via que chega a um viaduto termina exatamente na ponta do tabuleiro, e a poda de galhos não corta mais esse trecho. São 85 viadutos (eram 68), 52 sobre outra via (eram 38), com 7 m de folga mínima. (3) Pedaços soltos: sobras do vão entre duas pistas coladas viravam tracinhos de rodovia; pedaços isolados de até 80 m são descartados e os toquinhos de rodovia e alça de até 45 m, podados. Para a folga, o empurrão nas alturas de partida não bastava (o perfil é a média de dois envelopes e diluía o ajuste; numa ponte da serra faltavam 11 m): depois do perfil, a via de baixo ganha um teto e as pontas do tabuleiro um piso, metade da falta para cada lado, espalhados pelas vias com a rampa máxima de cada uma. O terreno sob os tabuleiros desce até eles com talude (havia trechos de viaduto enterrados no morro), e o terreno sob as vias desce a partir da altura da própria pista (endireitada nos cruzamentos, ela sai alguns metros do esqueleto). Ainda há 11 pontas soltas de rodovia em seis trevos onde o desenho sobrepõe pistas sobre o viaduto (uma delas o gerador acusa como pista sem tabuleiro).

- **Mini mapa a partir de uma imagem gerada** (7 de dezembro de 2026). Desenhar as vias em volta do carro a cada quadro (centenas de segmentos na capital) pesaria no FX-8300, então o `gerar_gps.py` desenha a ilha inteira uma vez numa imagem (4.599 × 3.066 px, 3 m por pixel, com as vias mais largas que de verdade para lerem bem com o zoom aberto), e o HUD só recorta e gira um círculo dela num shader. A imagem entra como textura comprimida na placa de vídeo (S3TC, com mipmaps), uns 14 MB em vez de 56. O mini mapa não sabe nada da ilha: recebe a textura e o retângulo do mundo que ela cobre (`Ilha.mapa_gps()`), então serve para outro mapa no futuro. O traçado das vias passou a descartar pedaços de eixo soltos com até 6 pixels (pixels perdidos do desenho, que viravam vias de poucos metros na praia e apareciam como pontos no mapa).
- **Luz da cidade sem milhares de luzes** (7 de dezembro de 2026). Uma luz de verdade por poste (uns 12,5 mil) não cabe no orçamento de quadro. Cada poste tem uma luminária que brilha (emissão) e uma mancha de luz no chão (um quadrado com degradê, somado à cor da pista), as duas por MultiMesh, e só 24 `OmniLight3D` existem: a cada 0,25 s, vão para os postes mais perto da câmera, para iluminar o carro e o que está em volta dele. As janelas dos prédios são do shader, numa grade em coordenadas do mundo (o tamanho não depende da escala da caixa), e de longe viram o brilho médio da grade, para não cintilarem. A luz depende da hora (`Eventos.hora_mudou`), com as mesmas horas de acender e apagar dos postes do trecho.
- **Construções geradas a partir das vias** (7 de dezembro de 2026). Em vez de recortar quarteirões como polígonos, o `gerar_predios.py` caminha ao longo de cada via e tenta pôr uma construção de cada lado, de frente para ela, com o recuo, a frente, o fundo, a altura e o vão do tipo da região (constantes `ZONAS`); na capital entra uma segunda fileira atrás da primeira. Depois, uma grade preenche o miolo dos quarteirões da capital, do distrito e do litoral, alinhada à via da zona mais próxima. Cada tentativa é recusada se encostar numa pista (2,5 m da borda, 12 m da rodovia, das alças e dos viadutos), em outra construção, no mar, num desnível maior que o do tipo ou num lugar reservado. A zona sai da região do desenho e de alguns pontos marcados no código (vila da serra, bairro do porto, núcleos do litoral, centro da capital), porque o desenho não traz essa informação. A base de cada caixa desce até o ponto mais baixo do terreno sob ela. Na Godot, cada bloco de 512 m é um `MultiMeshInstance3D` (some a 4 km) e um `StaticBody3D` com as faces de todas as caixas. Gerar leva cerca de 1 min; montar, uns 0,2 s.
- **Vias da ilha como malhas** (7 de dezembro de 2026). Pintadas no terreno, as vias tinham a resolução do relevo (4,5 m por pixel), sem faixas nem meio-fio. Agora o `gerar_relevo.py` percorre o eixo das vias (o esqueleto do desenho, já com o perfil que respeita as rampas), poda os galhos curtos, corta as cadeias nos cruzamentos e onde muda o tipo de via, alisa e simplifica cada uma (até 12 cm de desvio) e grava `vias.json`: os pontos de cada via com a altura da pista e o raio do cruzamento em cada ponta, onde faixas e meio-fio param. O `ViasIlha` (`mundo/ilha/`) monta tudo em blocos de 512 m: uma malha por bloco (cores por vértice, um material), que some a 3,5 km, e um `StaticBody3D` por piso com a colisão da pista. Num cruzamento, a via mais importante fica alguns centímetros acima da outra, para não piscar. O meio-fio e a calçada só param do lado por onde chega outra via, e só na boca dela: a via que segue reto fica com a esquina (a calçada vai até o meio-fio da via que chega) e a que chega para onde começa a calçada da principal; o lado sem via fica contínuo (antes, os dois lados eram cortados no raio do cruzamento, e a calçada sumia na frente dos prédios). O terreno sob as vias desce 40 cm e, antes, cada pixel desce até o menor vizinho: sob uma via, o relevo é uma escada (cada pixel copia a altura do eixo mais próximo, que muda até meio metro de um pixel para o outro numa rampa) e a pista suave passava entre os degraus. O mapa de cores deixou de pintar as vias e ganhou um acostamento de terra batida em volta delas; `pisos_ilha.png` continua marcando as vias. Montar as vias leva cerca de 1 s (uns 530 mil triângulos). O esqueleto da rodovia sai sem o fechamento morfológico que tapa as falhas do traço das outras vias: o desenho traz uma linha por sentido, separadas por um canteiro de um pixel, e o fechamento colava as duas pistas numa via só, que zigue-zagueava de uma para a outra e fazia laços (corrigido no mesmo dia). A via que passa sob um viaduto pega o tipo da via desenhada mais próxima que não seja rodovia nem alça.
- **Viadutos da rodovia fora do relevo** (7 de dezembro de 2026). Num mapa de alturas não dá para uma via passar por cima de outra, então onde o desenho marca um viaduto ou ponte (traços pretos dos dois lados da rodovia) o `gerar_relevo.py` tira a rodovia do terreno, liga por baixo a via que a cruza e faz a rodovia subir em aterro até ficar pelo menos 7 m acima dela (até 14 m de aterro; a via de baixo desce em trincheira, num trecho de até 150 m de cada lado). Os trechos tirados viram tabuleiros retos em `assets/terreno/viadutos.json`, que `ViadutosIlha` (`mundo/ilha/`) monta como caixas com mureta e piso de asfalto. As duas pontas de cada tabuleiro ficam ligadas no grafo das vias pelo comprimento dele, para o perfil respeitar a rampa da rodovia também sobre o viaduto (sem isso, alguns tabuleiros saíam com dezenas de metros de desnível). Com o desenho de 7 de dezembro (trevo da serra redesenhado, com alças mais longas e o cruzamento mais para oeste, onde a rodovia está mais alta): 38 viadutos, 68 tabuleiros (um por pista), todos sobre outra via com a folga. Pontas de alça e de rodovia não contam como via de baixo: uma alça que termina encostada no viaduto era ligada à outra por baixo dele, com o "vão" negativo. O gerador lista os viadutos que ficam sem ela; a regra é a rodovia passar por cima, então, quando aparecer algum, o desenho é que muda. A largura da rodovia no relevo passou de 16 para 11 m, porque o desenho agora traz uma linha por sentido. Quando, do outro lado do viaduto, a via de baixo não tem uma ponta solta (ela emenda ali noutra, como a avenida da largada, que vira a Estrada antiga logo depois da rodovia), a ponta que sobrou é ligada ao nó mais próximo da mesma via do outro lado, desde que não se chegue a ele andando pelas vias; sem isso, seis ruas e avenidas terminavam sem saída no canteiro central e o gerador de prédios fechava o vão com construções. Se um desses atalhos deixa um viaduto a menos de 7 m da via de baixo (a via não consegue descer o bastante), ele é desfeito e o perfil é refeito sem ele, e o gerador avisa; com o desenho atual, isso acontece só numa rua que cruza a rodovia junto às alças de um trevo na baixada, que continua sem saída: ficam 41 tabuleiros sobre outra via (eram 38), com folga mínima de 6,8 m.
- **Escala da ilha: 40 km de rodovia** (6 de dezembro de 2026). Medido no desenho do mapa, dá cerca de 9 m por pixel, uma ilha de 13 × 8 km (59 km²) e uns 340 km de vias. Foi comparada com 77 km de rodovia (25 × 16 km, 220 km², 655 km de vias); a escala menor deixa os quarteirões da capital com uns 300 m, os deslocamentos curtos e bem menos mapa para construir. As regiões da fase 4 seguem essa escala.
- **Terrain3D adotado para a ilha** (6 de dezembro de 2026). Versão 1.1.0, em `addons/terrain_3d/`, só com as bibliotecas de Windows e Linux x86_64 (as outras ficam no pacote oficial). O relevo é importado a cada carga a partir de `assets/terreno/relevo_ilha.r16` (menos de 1 s), sem salvar os dados do Terrain3D: a fonte do relevo continua sendo o `gerar_relevo.py`, e o `.r16` passou a ir para o Git. Um pixel do relevo é um vértice (4,49 m). A colisão é dinâmica e acompanha o carro (uns 290 m em volta); a completa levava 5 s para montar. O piso vem de `pisos_ilha.png`: o carro pergunta `piso_em(ponto)` a corpos que cobrem vários pisos, e continua lendo o metadado `piso` nos outros. O trecho do protótipo segue em blocos, como antes. Para exportar o jogo, inclua `assets/terreno/*.r16` e `*.json` no filtro de arquivos que não são recursos.
- **Relevo gerado a partir do mapa** (6 de dezembro de 2026). `ferramentas/mapa/gerar_relevo.py` lê o desenho e gera o mapa de alturas em `assets/terreno/` (PNG de 16 bits, `.r16` e um `.json` com a escala: 4,49 m por pixel, de −25 a 361 m). Cada região tem um perfil (planalto inclinado para oeste, escarpa da serra, baixada), as vias têm rampa máxima por tipo e a paisagem é deformada na direção do perfil das vias, para que sobre pouco corte e aterro (mediana 0 m, 95% abaixo de 15 m nas rodovias). Morros e espigões só aparecem longe das vias. Por causa das rampas, o planalto ficou mais baixo que o de Curitiba: as vias desenhadas não dão comprimento para descer mais de uns 300 m. O `.r16` vai para o Git desde a adoção do Terrain3D (ver abaixo), porque é ele que o jogo lê.
- **O trecho do protótipo não segue o mapa** (6 de dezembro de 2026). O trecho do sudeste da capital foi feito sobre a versão antiga do mapa e sem regra de escala. Ele serve só para testar pilotagem, rotas e preparações; a ilha da fase 4 é construída a partir do mapa atual, sem tentar encaixar o trecho nela.
- **Física por potência** (4 de dezembro de 2026). A força do motor era uma força fixa multiplicada pela marcha, e cada carro ficava preso no limite dos pneus até perto de 150 km/h; a velocidade final era segurada pelo amortecimento padrão do corpo rígido (`linear_damp` 0,1), não pelo ar. Agora o motor entrega potência (força = potência ÷ velocidade, até o limite dos pneus), o carro não tem `linear_damp`, o arrasto de cada carro é calculado para ele chegar à velocidade máxima da ficha, o rolamento caiu de 6 para 1,5 N·s/m por roda, entrou um freio motor e o freio passou de 1,1 para 1,5 g. A força longitudinal dos pneus passou a ser aplicada na altura do centro de massa (era 0,2 m acima, o que afundava a frente ao acelerar e tirava tração dos carros de tração traseira); no chão, os carros potentes ficavam instáveis. A IA passou a frear antes das curvas pela distância e a medir o raio das curvas e lombadas, porque a de antes só funcionava com carros que não passavam de 120 km/h. Os tempos de referência ficaram perto dos de antes (51,79 / 56,67 / 58,67 / 47,44 s), e o Vetra Sabiá passou a ter 160 km/h de velocidade máxima.
- **Encontro libera o rival** (3 de dezembro de 2026). O rival não aparece na prova até o jogador falar com ele no encontro, à noite. Isso dá motivo para explorar e usar o relógio, e o progresso fica salvo. A largada continua na garagem.
- **Rival batível pelo ritmo** (3 de dezembro de 2026). A IA do rival é a mesma do piloto automático, com as velocidades multiplicadas por `ritmo` (0,8 no Dimas desde a física por potência; era 0,6). Assim um rival novo é só um `.tres`, e a dificuldade é um número.
- **Motor de física: Jolt** (2 de dezembro de 2026). Fixado no `project.godot`. O projeto usava a física antiga da Godot, que ainda é o padrão na 4.7. Com o Jolt, os tempos do piloto automático mudaram no máximo 0,2 s: 50,56 e 57,09 s na Estrada antiga, 66,47 e 46,86 s no Atalho de terra. Motivos: desempenho com muitos carros, menos solavancos nas emendas das estradas e do terreno, e é o motor que a Godot vai priorizar.

# 11. Decisões em aberto

- **Ferramenta de testes de unidade:** GUT ou gdUnit4.
- **Registro de decisões:** cada decisão importante vira uma nota curta em `docs/decisoes/` (contexto, decisão, consequência), para lembrar o porquê depois.
