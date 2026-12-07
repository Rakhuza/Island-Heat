# Island Heat — instruções para o Claude

Jogo de corrida de rua na Godot 4.7 (GDScript, Forward+, física Jolt). O plano completo, com arquitetura, contratos entre sistemas e fases, está em `docs/desenvolvimento.md`; o design do jogo, em `docs/planejamento.md`. Leia os dois antes de mudanças grandes. O catálogo dos carros está em `docs/carros.md`, as regras das peças de estilo em `docs/personalizacao.md` o plano de tunagem (peças de desempenho, níveis, marcas e ajustes) em `docs/tunagem.md` e o dos caminhões e carretas em `docs/caminhoes.md`; imagens em `docs/imagens/`.

## Arquitetura (resumo)

- Uma pasta por sistema: `core/`, `veiculos/`, `mundo/`, `corridas/`, `pilotos/`, `encontros/`, `garagem/`, `camera/`, `ui/`. Modelos 3D em `assets/modelos/carros/` e `assets/modelos/personalizacao/<categoria>/`; geradores do Blender em `ferramentas/blender/` (`comum.py`, `carros/gerar_<id>.py`, `pecas/gerar_<categoria>.py`; fora do projeto Godot). A cena de abertura é o menu inicial (`ui/menus/menu_inicial.tscn`); os testes instanciam o `main.tscn` direto. A ilha inteira (fase 4) fica em `mundo/ilha/`, sobre o plugin Terrain3D (`addons/terrain_3d/`, não edite), e o passeio por ela em `passeio_ilha.tscn`; os arquivos de `assets/terreno/` são gerados por `ferramentas/mapa/gerar_relevo.py` e, depois dele, `gerar_predios.py` (as construções), não à mão. `main.gd` só monta a sessão e liga os sistemas.
- Dependências: `veiculos/` e `mundo/` nunca usam `corridas/`, `ui/`, `camera/` nem `carreira/`. Todos podem usar `core/`.
- A física de cada roda (suspensão por raycast, pneu, freio, autoblocante, patinagem na largada) fica em `RodaVeiculo` (`veiculos/roda/`): o `Carro` monta um `RodaVeiculo.Quadro` por quadro de física e chama `simular()` nas quatro rodas; a carreta vai usar as mesmas rodas, sem tração.
- O carro não lê `Input`. Quem dirige é um `ControladorPiloto` (jogador, IA, teste); o carro chama `controlador.preencher(comando, carro, delta)` no início de cada quadro de física. Só `ControladorJogador` lê o `Input`.
- Sistemas conversam por sinais. Sinais globais só no autoload `Eventos` e só para o que atravessa o jogo (aviso, corrida_iniciada, corrida_terminada, hora_mudou…). A hora do jogo fica no autoload `Relogio`.
- Dados em `Resource` (`.tres`): modelos de carro em `veiculos/dados/modelos/`, paletas de pintura em `veiculos/dados/paletas/`, peças de estilo em `veiculos/dados/pecas_visuais/<categoria>/`, compostos de pneu em `veiculos/dados/pneus/`, peças de desempenho em `veiculos/dados/pecas/<categoria>/` e as marcas delas em `veiculos/dados/pecas/marcas/`, rivais em `pilotos/elenco/`, eventos em `corridas/eventos/`, encontros em `encontros/dados/`. Adicionar conteúdo deve ser criar um arquivo, não editar um script.
- Desempenho: não há preparação para escolher. O `ModeloCarro` tem a ficha e o acerto de fábrica (grupo De fábrica); a `Montagem` (peças e ajustes; vazia = de fábrica) dá o acerto (`Montagem.preparacao_para()`, que parte de `Preparacao.de_fabrica()`) e `Preparacao.ajustada_para()` aplica a ficha. Troque a montagem com `Carro.montar()`. Uma peça é `PecaDesempenho` + `MarcaPeca` (`Montagem.instalar()`). O jogador troca peças pela `GaragemJogador` (`instalar_desempenho()`, que guarda a montagem de cada carro e manda a peça que sai para o estoque) e aplica com `Carro.montar(garagem.montagem_atual())`. Os ajustes (altura, firmeza, equilíbrio das barras, relação, balanço de freio, travamento, tração, ângulo da asa, vazão do nitro, giro de largada) ficam em `Montagem.ajustes`, de -1 a 1, limitados pela peça que os destrava (`Ajustes`). A peça da linha Aerofólio (pressão e arrasto) e os aros (peso) contam na física, pelos campos do `PecaVisual`: por isso `Montagem.preparacao_para(modelo, personalizacao)` recebe a personalização, e `Carro.personalizar()` recalcula o acerto. O nitro (`ComandoPiloto.nitro`) gasta `Carro.nitro_carga`, que enche com `Carro.encher_nitro()` (garagem) e um pouco dirigindo bem (`RecargaNitro`); `nitro_bloqueado` lacra o nitro numa prova legal (`EventoCorrida.proibe_nitro`). Na largada (`Carro.largando`, saindo parado até 50 km/h), a roda motriz com força demais patina; o controle de largada evita e, com o giro certo para o piso, ganha aderência. O turbo enche `Carro.pressao_turbo` acelerando (`Preparacao.atraso_turbo`; o compressor, na hora), e a redução de peso muda a massa (`Preparacao.massa`, que o `Carro` usa). O plano está em `docs/tunagem.md`.
- O carro do jogador não é recriado para trocar de modelo: use `Carro.trocar_modelo()` e `Carro.personalizar()`; o `CarroVisual` se remonta ou repinta pelos sinais. Itens novos de personalização entram em `Personalizacao` (com a conversão para o save); peças novas de uma categoria existente são só um `PecaVisual` (`.tres`), e uma categoria nova precisa da regra de montagem em `CarroVisual._instalar_pecas()`.
- Salvamento: `Salvamento.ler(secao)` / `Salvamento.gravar(secao, dados)`. Ao mudar o formato, aumente `VERSAO` e migre em `_migrar()`.

## Convenções

- Identificadores em português, sem acento nem cedilha (`direcao`, `aderencia`). Textos de tela com acentuação.
- `snake_case` para arquivos, funções e variáveis; `PascalCase` em `class_name`; `MAIUSCULAS` em constantes; `_` no que é interno.
- Tipagem estática em tudo.
- Comentário `##` no topo de cada script com o que ele faz e o seu contrato.
- Ao mover arquivos, mova junto o `.uid` e atualize os caminhos `res://` nas cenas e recursos.

## Verificação

Rode `GODOT=<executável> testes/rodar_todos.sh` antes de cada commit. Os tempos de referência do piloto automático (Vetra Sabiá e Vetra Seriema, de fábrica, nas duas rotas, e duas montagens de teste do Sabiá em `testes/dados/`) e do rival estão no script (tolerância ±1 s). O teste do piloto automático roda sem o rival (`main.com_rival = false`). Todo teste chama `Salvamento.modo_teste()` antes de instanciar `main.tscn`, para não tocar no save do jogador; testes que precisam do rival usam `main.forcar_rivais = true`. Se uma mudança que não era de física alterou um tempo, algo quebrou. Se era de física, meça de novo e atualize a tabela no script e no README.

## Git

- `main` sempre jogável. Trabalhe em branches curtas (`fase1/rival`, `fix/...`) e abra pull request.
- Mensagens de commit em português, dizendo o que muda para quem joga ou programa.
