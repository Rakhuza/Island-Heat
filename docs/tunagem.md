# Island Heat: tunagem e troca de peças

Plano fechado em 7 de dezembro de 2026. É desenvolvido na branch `fase2/tunagem`, que só volta para a `main` quando o plano estiver completo (ver "Como o trabalho é organizado", no fim).

## Princípios

- Saem as preparações Asfalto e Terra. Não há preparação pronta para escolher: o jogador monta a sua.
- Cada carro sai de fábrica com desempenho próprio. O jogador o adapta com **peças** (o que compra) e **ajustes** (como regula).
- A peça define o teto; o ajuste escolhe onde ficar dentro dele. O carro de fábrica tem faixa estreita de ajuste, e cada peça alarga a faixa do ajuste dela.

## Estrutura

- `ModeloCarro` ganha o grupo "De fábrica" (altura, firmeza, pneu e relação do câmbio de série) e o campo `alimentacao` (carburador ou injeção).
- `Montagem` (Resource novo, por carro): peças instaladas (categoria → id) e ajustes. Usada pelo jogador (`GaragemJogador`) e pelos rivais (`Piloto`). A `Personalizacao` continua só visual.
- Cálculo: fábrica do modelo + peças + ajustes → `Preparacao` final → `ajustada_para(modelo)`. A `Preparacao` vira só o resultado calculado, sem `.tres` nem escolha na tela.
- Peça retirada vai para o estoque da garagem e pode ir para outro carro compatível.
- Saem a tecla T e a linha "Preparação" do menu da garagem e do HUD. Recordes passam a ser por rota + carro. Novos tempos de referência: o Vetra Sabiá (pneu de rua) e a Vetra Seriema (pneu misto), de fábrica, nas duas rotas.

## Ajustes

Altura, firmeza, relação do câmbio, balanço de freio, tração (só integrais), ponto de ignição (carburados), mapa do módulo (injetados), corte de giro, ângulo do aerofólio (asa regulável), vazão do nitro, giro de largada, travamento do autoblocante, rigidez das barras.

Como está no jogo (classe `Ajustes`, valores em `Montagem.ajustes`):

| Ajuste | Pontas | Destravado por | O que muda |
|---|---|---|---|
| Altura | Baixa ↔ Alta | suspensão | curso; mais baixo agarra mais no asfalto e menos na terra |
| Firmeza | Macia ↔ Firme | suspensão | mola e amortecedor; firme agarra um pouco mais no asfalto, macia passa melhor no paralelepípedo e na terra |
| Relação final | Curta ↔ Longa | câmbio | velocidade final e força (curta acelera mais) |
| Balanço de freio | Traseira ↔ Dianteira | freios | fração da frenagem em cada eixo (de 38% a 62% na frente) |
| Tração | Traseira ↔ Dianteira | autoblocante | só nos integrais: fração da força em cada eixo (de 30% a 70% na frente) |
| Equilíbrio das barras | Frente ↔ Trás | barras estabilizadoras | aderência de cada eixo (até 4% para um lado); mais atrás, o carro sai de traseira |
| Travamento | Fraco ↔ Forte | autoblocante | quanto o autoblocante trava (só com ele instalado) |
| Ângulo da asa | Baixo ↔ Alto | aerodinâmica | pressão atrás e arrasto (só com asa ou aba) |
| Vazão do nitro | Fraca ↔ Forte | nitro | forte: até 40% mais força e 35% menos garrafa; fraca, o contrário (só com nitro) |
| Giro de largada | Baixo ↔ Alto | controle de largada | ganho de aderência na largada: baixo para o asfalto, alto para a terra e a grama (só com o controle) |

Cada ajuste vai de -1 a 1 em passos de 0,25 (0 = fábrica). De fábrica, a faixa é ±0,25; com a peça de Rua, ±0,5; Esportiva, ±0,75; Competição, ±1. Trocar por uma peça mais fraca não apaga o ajuste: ele passa a valer só até onde a peça nova deixa. Ponto de ignição, mapa do módulo e corte de giro ficam para quando o dano entrar: sem desgaste, seriam potência de graça.

## Peças

| Grupo | Peças |
|---|---|
| Motor | admissão, escape, cabeçote e comando, forjado, turbo ou compressor ⚙, arrefecimento |
| Eletrônica | ignição (carburados), módulo de injeção ou chip (injetados), bomba injetora (diesel), limitador de giro, controle de largada ⚙ (nível Competição), instrumentos |
| Transmissão | câmbio, embreagem e volante leve ⚙, autoblocante ⚙ |
| Chassi | molas e amortecedores, barras estabilizadoras ⚙, caixa de direção, redução de peso ⚙ |
| Rodas, pneus e freios | pneus por composto (rua, esportivo, semi-slick, misto, drift), freios, freio de mão hidráulico, rodas leves ⚙ (os aros ganham peso) |
| Aerodinâmica ⚙ | aerofólio (as peças visuais ganham valores de pressão), para-choque com defletor, saias e assoalho |
| Nitro ⚙ | kit e garrafa; ajuste de vazão |

⚙ = precisa de física nova no `Carro`.

**Eletrônica.** Destrava o motor: sem ignição ou módulo do mesmo nível, admissão, escape, cabeçote e turbo ou compressor de nível Esportiva ou Competição rendem só parte do ganho. Mapa agressivo dá potência e desgasta mais (com nitro, mais risco de pane quando o dano entrar). Instrumentos não dão desempenho: mostram giro, temperatura e pressão no HUD.

**Aerodinâmica.** A pressão para baixo cresce com a velocidade: mais aderência em alta, menos velocidade final. O equilíbrio entre frente e trás muda o comportamento em alta. A peça que se vê é a que funciona.

**Nitro.** Potência extra enquanto ligado; gasta o motor e consome potencial; proibido na vistoria dos eventos legais. Recarga mista: a garrafa enche na garagem ou na oficina (pago), e dirigir bem (drift, vácuo, quase-batida) devolve um pouco. Tecla própria, barra no HUD, chama no escape e campo de visão maior.

## Níveis

| Nível | Ganho (motor completo) | Preço por peça | Onde |
|---|---|---|---|
| 0 · Fábrica | — | — | vem no carro |
| 1 · Rua | +5 a 8% | R$ 300–1.200 | qualquer loja |
| 2 · Esportiva | +12 a 18% | R$ 1.500–5.000 | preparadoras, reputação mínima |
| 3 · Competição | +25 a 35% | R$ 6.000–20.000 | preparadoras de ponta, reputação alta |
| 4 · Exclusiva | especial | sem preço fixo | leilão, celeiro, rival, prêmio |

Potencial consumido: 1, 2 e 4 pontos (níveis 1 a 3). Passar do potencial do carro o deixa instável. Pneus são escolha de composto, não de nível. Os valores em R$ são calibrados quando a economia entrar.

## Marcas (fictícias)

O nível diz quanto a peça rende; a marca diz por quanto e com que qualidade. Cada tipo de peça tem pelo menos três marcas, uma por faixa, além da Paralela.

### Faixas de marca

| Faixa | Preço | Rendimento (do teto do nível) | Desgaste |
|---|---|---|---|
| Paralela | ×0,5 | 75% | alto |
| Econômica | ×0,6–0,8 | 85–90% | acima da média |
| Intermediária | ×0,9–1,1 | 95–100% | normal |
| Premium | ×1,3–1,7 | 103–110% | baixo (exceto onde o perfil diz o contrário) |

Uma Esportiva premium pode render perto de uma Competição econômica e custar parecido: escolha real entre marca e nível. Padrão temático: as nacionais tendem a ser baratas, as importadas caras.

### Marcas por tipo de peça

| Peça | Econômica | Intermediária | Premium |
|---|---|---|---|
| Admissão e carburação | Fúria | Dustbowl | Fratelli Rovere |
| Escape | Fúria | Dustbowl | Fratelli Rovere |
| Cabeçote e comando | Fúria | Tengu Racing | Fratelli Rovere |
| Forjados | Fúria | Dustbowl | Fratelli Rovere |
| Arrefecimento | Geleira | Ferradura | Nordkühl |
| Ignição e módulo | Faísca | Tengu Racing | Ohmberg Elektronik |
| Bomba injetora (diesel) | Sertão Diesel | Ferradura | Ohmberg Elektronik |
| Limitador e controle de largada | Faísca | Dustbowl | Ohmberg Elektronik |
| Instrumentos | Faísca | Tengu Racing | Ohmberg Elektronik |
| Câmbio e embreagem | Marcha Forte | Tengu Racing | Fratelli Rovere |
| Autoblocante | Marcha Forte | Dustbowl | Waldner Technik |
| Suspensão e barras | Molabrás | Ferradura | Maison Arceau, Waldner Technik |
| Caixa de direção | Molabrás | Ferradura | Maison Arceau |
| Freios e freio de mão | Âncora | Ferradura | Waldner Technik |
| Pneus | Caiçara | Asfaltec | Valcorsa |
| Rodas leves | Raio de Ouro | Kumori | Corsini |
| Aerodinâmica | Vento Sul | Kazeyama | Corsini |
| Nitro | Foguete | Dustbowl | Relâmpago |
| Turbo ou compressor | Fúria, Sertão Diesel | Dustbowl, Tengu Racing | Fratelli Rovere |
| Redução de peso | Vento Sul | Kazeyama | Corsini |

### Elenco de marcas

| Marca | Origem | Perfil |
|---|---|---|
| Paralela | — | sem marca, em todas as categorias |
| Fúria Preparações | Brasil | potência por real, barulhenta, desgasta |
| Faísca | Brasil | eletrônica simples e barata |
| Geleira | Brasil | radiadores baratos |
| Marcha Forte | Brasil | câmbio e diferencial baratos e duros |
| Molabrás | Brasil | molas baratas, carro mais áspero |
| Âncora | Brasil | freios baratos |
| Caiçara | Brasil | pneus baratos, fortes em terra e paralelepípedo |
| Raio de Ouro | Brasil | rodas de liga baratas e mais pesadas |
| Vento Sul | Brasil | aero de fibra barata |
| Foguete | Brasil | nitro barato e arriscado |
| Ferradura | Brasil | robusta e durável, média em tudo |
| Asfaltec | Brasil | pneus de rua equilibrados |
| Relâmpago | Brasil | nitro especialista, premium |
| Sertão Diesel | Brasil | bombas injetoras e turbos de diesel, baratos e fumacentos |
| Tengu Racing | Japão | giro alto, serra |
| Kumori | Japão | rodas leves |
| Kazeyama | Japão | aerodinâmica |
| Dustbowl Speed Shop | EUA | força bruta, reta e arrancada; nitro forte |
| Waldner Technik | Alemanha | precisa, durável, cara |
| Ohmberg Elektronik | Alemanha | eletrônica de ponta |
| Nordkühl | Alemanha | arrefecimento de ponta |
| Fratelli Rovere | Itália | melhor rendimento, manutenção cara |
| Valcorsa | Itália | pneus de ponta |
| Corsini | Itália | aero e rodas de ponta |
| Maison Arceau | França | curva excelente, frágil no limite |

Traços de marca: rendimento, durabilidade, caráter e consumo de potencial. Preço = preço base da peça (que já reflete a categoria e o nível) × marca. Lojas por região: Dustbowl e Fúria no distrito industrial, Tengu e Arceau na serra, Waldner e Rovere perto do autódromo, Caiçara na zona rural e no litoral. As marcas são os patrocinadores do planejamento: o adesivo da marca no carro dá desconto nas peças dela.

Cada marca fica numa faixa só (o mesmo rendimento e o mesmo multiplicador de preço em tudo o que fabrica). Por isso os forjados premium são da Fratelli Rovere e o nitro premium é da Relâmpago, a especialista; a Dustbowl fica na intermediária.

### Como está nos dados

- `PecaDesempenho` (`.tres` em `veiculos/dados/pecas/<categoria>/`, id `<categoria>_<nível>`, como `escape_esportiva`): categoria, nível, preço base, potencial, alimentação em que serve (ignição só em carburador, módulo só em injeção) e `efeitos`, multiplicadores sobre a `Preparacao` (`forca_motor`, `velocidade_maxima`, `corte_giro`, suspensão, aderência, aderência fora de estrada, freio de mão, direção, freio). Os pneus apontam para um `CompostoPneu` (`veiculos/dados/pneus/`: rua, esportivo, semi-slick, misto, drift).
- A peça não tem marca: o que o jogador compra é a peça de uma marca. `MarcaPeca` (`.tres` em `veiculos/dados/pecas/marcas/`): faixa, rendimento, multiplicador de preço, durabilidade e categorias que fabrica. Preço = preço base × marca. O ganho de cada efeito é multiplicado pelo rendimento (um escape de 1,04 da Paralela, 0,75, dá 1,03). Nos pneus, a marca muda só um quarto disso: quem manda é o composto.
- `Montagem.pecas` guarda `{categoria: {"peca": id, "marca": id}}`. Ordem: fábrica → pneus → as outras peças. Peça inexistente, marca que não fabrica a categoria ou peça que não serve no carro são ignoradas.
- A eletrônica destrava o motor: admissão, escape, cabeçote e turbo ou compressor de nível Esportiva ou Competição, acima do nível da ignição ou do módulo, rendem 60% do ganho.
- O limitador mexe no `corte_giro`: estica a velocidade em que o motor corta sem mudar a potência; de fábrica o ar segura o carro na velocidade máxima da ficha, então o limitador só rende com potência a mais. O câmbio encurta as marchas: mais força, menos final.
- `somas` soma ao que de fábrica é zero (travamento do autoblocante, potência e duração do nitro, controle de largada, ganho do turbo), escalado pelo rendimento da marca.
- A peça diz em que alimentação serve (`alimentacao`: qualquer, carburador, injeção ou diesel) e em que veículo (`veiculo`: carros e caminhões, só carros ou só caminhões). Nitro, controle de largada, freio de mão hidráulico, pneus de drift e esportivos, a aerodinâmica dos carros e o compressor são só de carro; a aerodinâmica de caminhão (defletor de teto, carenagens), que tira arrasto, é só de caminhão. O que serve num caminhão está em [caminhoes.md](caminhoes.md).
- Marca ou peça nova é um arquivo novo, sem mexer em script.

## Ordem de entrega

Primeira leva (sem física nova):

1. ✅ **Carros de fábrica:** grupo "De fábrica" e `alimentacao` no `ModeloCarro`, `Montagem` vazia, remoção das preparações, novos tempos de referência. Feito em 7 de dezembro de 2026: o pneu de série é um `CompostoPneu` (`veiculos/dados/pneus/`: rua e misto); a Vetra Seriema, o Brava Maracajá e o Bridger Mesa saem com pneu misto e suspensão alta, os outros com o acerto que era a preparação Asfalto (os tempos deles no asfalto não mudaram). Referências: Sabiá e Seriema nas duas rotas. Com pneu de rua, o piloto automático não termina o Atalho de terra com quatro carros (Tropeiro, Torre, Basalt, Wren): sai da pista na grama e encalha. A IA não considera o pneu ao escolher a linha; anotar para quando os pneus de loja entrarem.
2. ✅ **Peças como dados:** `PecaDesempenho`, `MarcaPeca` e as peças das categorias sem ⚙ (inclui ignição, módulo, limitador e instrumentos). Feito em 7 de dezembro de 2026: 47 peças (14 categorias em três níveis e cinco pneus) e as 25 marcas; a `Montagem` aplica as peças. Arrefecimento e instrumentos ainda não têm efeito (esperam o dano e a tela de instrumentos). O potencial é somado (`Montagem.potencial_usado()`), mas o carro ainda não tem limite nem fica instável: falta o `potencial` de cada `ModeloCarro`. Referências novas: o Sabiá com pneu misto (Caiçara) faz 47,73 s no Atalho de terra, e com tudo de competição, 47,37 s na Estrada antiga, o tempo de um Kaizen Hayate de fábrica.
3. ✅ **Instalar e trocar:** estoque da garagem e save. Feito em 7 de dezembro de 2026: a `GaragemJogador` guarda a `Montagem` de cada carro (chave `desempenho` de cada carro no save) e o estoque (`estoque`, lista de peça e marca). Como as chaves são novas e opcionais, o save não mudou de versão: saves antigos carregam com os carros de fábrica e o estoque vazio. O menu da garagem ganhou uma linha por categoria de desempenho (a lista rola). As setas escolhem o nível (ou o composto) e a marca sem instalar, e Enter instala: assim, quando houver dinheiro, ninguém compra o que só passou olhando. A peça que sai vai para o estoque; a que entra sai dele, se estiver lá. O detalhe mostra a peça, a marca, o rendimento, o preço e o potencial. Tudo está liberado e ninguém paga: preço e loja entram com o dinheiro.
4. ✅ **Ajustes:** faixas abertas pelas peças, no menu da garagem, com a ficha mostrando antes e depois. Feito em 7 de dezembro de 2026: altura, firmeza, relação final, balanço de freio e tração (integrais), como na tabela dos ajustes; o `Carro` passou a dividir a frenagem por eixo (`Preparacao.balanco_freio`) e os integrais a dividir a força por `Preparacao.divisao_integral`, os dois em 0,5 de fábrica (tempos iguais). No menu, uma linha por ajuste (em verde), com uma barra que só mostra as posições que a peça deixa alcançar; o ajuste vale na hora. O detalhe das peças e dos ajustes mostra a ficha antes e depois (potência, final, aderência no asfalto e na terra, freio) e avisa quando uma peça de motor rende só parte por falta de eletrônica. Referência nova: o Sabiá de competição ajustado (baixo, firme, freio para trás) faz 46,89 s na Estrada antiga.

Primeira leva concluída.

- ✅ **Potencial por carro** (7 de dezembro de 2026): cada `ModeloCarro` tem `potencial`, de 8 (Ricci Grillo) a 30 (Vetra Sabiá); os valores estão em [carros.md](carros.md). Acima dele, o carro perde 2% de aderência por ponto a mais, até 30% (`Montagem.PERDA_POR_PONTO` e `PERDA_MAXIMA`). Só a aderência por enquanto; com o dano, a instabilidade também vai gastar as peças mais rápido. A garagem mostra o potencial usado antes e depois de cada peça e avisa quando passa; o showroom mostra o potencial de cada carro. A montagem de competição de teste do Sabiá usa 29 de 30, então os tempos não mudaram.

Pendências da primeira leva: arrefecimento, instrumentos, ignição, mapa e corte de giro como ajustes, que esperam o dano; preço e loja, que esperam o dinheiro; a IA que não considera o pneu ao escolher a linha.

Segunda leva (física nova, com tempos de referência medidos de novo a cada entrega): aerodinâmica, nitro, rodas leves, embreagem, autoblocante, barras e controle de largada. Concluída.

5. ✅ **Aerodinâmica** (7 de dezembro de 2026):
   - **Física:** `Preparacao` ganhou `pressao_dianteira` e `pressao_traseira` (N por (m/s)²) e `arrasto_extra` (fração do arrasto do carro). O `Carro` empurra cada eixo para baixo com o quadrado da velocidade; a mola carrega mais peso e o pneu agarra mais. O arrasto extra multiplica o do ar. Nos dados, a pressão é escrita em kg a 150 km/h.
   - **A peça que se vê é a que funciona:** as 56 peças da linha Aerofólio ganharam pressão e arrasto (`PecaVisual`). Asas dão pressão atrás (Asa GT do Hayate: 60 kg e 5% de arrasto; Asa em V do Bastione: 80 kg); abas e spoilers, um pouco; kits, na frente e atrás; o que fica para fora do carro sem ser asa (bagageiros, giroflex, caixa de teto, bicicletas, guincho) dá só arrasto; faixas, adesivos, tetos e capotas não mudam nada. A `Montagem` recebe a `Personalizacao` para contar o aerofólio.
   - **Peças de aerodinâmica** (categoria nova, marcas Vento Sul, Kazeyama e Corsini): defletor dianteiro, defletor e saias, e splitter com saias e assoalho, que somam pressão sobretudo na frente, para equilibrar a asa.
   - **Ajuste "Ângulo da asa"**, destravado pela peça de aerodinâmica: mais ângulo, mais pressão atrás e mais arrasto.
   - **Arrasto e velocidade final:** a ficha da garagem mostra a final de verdade (`Preparacao.velocidade_final()`, onde a força do motor, com o corte, empata com o ar). Desde a etapa 9, o ar segura o carro de fábrica na velocidade da ficha, então o arrasto extra tira velocidade final em qualquer carro.
   - **IA:** calcula a velocidade de curva com a pressão aerodinâmica (v² = μgr / (1 − μkr/m)).
   - **Medidas:** o Kaizen Hayate faz 47,51 s na Estrada antiga de fábrica, 47,35 s com a Asa GT e 46,94 s com a asa e a aerodinâmica de competição (referência nova). O Lucienne Escapade com bicicletas no teto: 51,07 s contra 51,04 s. Nenhum carro sai de fábrica com pressão, então os outros tempos não mudaram.
6. ✅ **Rodas leves e embreagem** (7 de dezembro de 2026):
   - **Física:** a massa girante. `Preparacao` ganhou `massa_rotativa_rodas` e `massa_rotativa_motor`, em kg equivalentes, com a referência de fábrica de 120 kg nas rodas e 80 kg no motor. A força do motor é multiplicada por (massa + girante de fábrica) / (massa + girante do carro), e o freio, pela mesma conta só com as rodas. De fábrica o fator é exatamente 1.
   - **Peças:** rodas leves (liga leve, forjadas, magnésio; marcas Raio de Ouro, Kumori e Corsini) e embreagem e volante (volante aliviado, embreagem e volante leves, multidisco de competição; Marcha Forte, Tengu e Fratelli Rovere).
   - **A peça que se vê é a que funciona:** os aros de estilo têm peso (`PecaVisual.peso_roda`). O Rali Branco é de aço, 8% mais pesado que a roda de série; os de liga são de 4% a 6% mais leves.
   - **Troca de marcha:** a física não tem troca de marcha (as marchas são só do HUD), então a embreagem não encurta trocas: ela tira massa girando do lado do motor. Se um dia a troca entrar, a embreagem passa a encurtá-la também.
   - **Medidas:** o Sabiá com rodas de magnésio e embreagem de competição faz 51,43 s na Estrada antiga, contra 51,79 s de fábrica (referência nova). Com o aro de aço, 51,81 s; com um de liga, 51,76 s. O trecho é cheio de curvas e quem manda é o pneu, então o ganho é modesto, parecido com o de uma peça de motor barata.
7. ✅ **Autoblocante e barras estabilizadoras** (7 de dezembro de 2026):
   - **Autoblocante (física nova):** `Preparacao.travamento` (0 = diferencial aberto, de fábrica). A força do motor que uma roda motriz não consegue passar ao chão (patina) passa, nessa fração, para a outra roda do eixo, no quadro seguinte. Peças de Rua, Esportiva e Competição (travamento 0,3, 0,5 e 0,7; marcas Marcha Forte, Dustbowl e Waldner). Destrava o ajuste de travamento e o de tração dos integrais.
   - **Barras estabilizadoras:** o modelo de pneu do jogo agarra em linha reta com a carga, então passar carga de uma roda para a outra (o que uma barra faz) não mudaria nada, e uma barra de verdade deixou o carro mais lento no teste. As barras entram pelo efeito: curva mais plana (mais aderência no asfalto, menos no piso irregular) e o equilíbrio entre os eixos, `Preparacao.aderencia_frente` e `aderencia_tras`, pelo ajuste "Equilíbrio das barras". Marcas Molabrás, Ferradura, Maison Arceau e Waldner.
   - **Medidas:** o autoblocante de competição tira 0,27 s do Sabiá e 0,20 s do Halvorsen Rattler na Estrada antiga. O Sabiá com autoblocante e barras de competição, equilíbrio meio para trás, faz 51,04 s (referência nova); com o equilíbrio meio para a frente, 51,86 s (sai de frente). De fábrica, nada muda.

8. ✅ **Nitro** (7 de dezembro de 2026):
   - **Física:** `Preparacao.nitro_potencia` (fração de potência a mais) e `nitro_duracao` (segundos de garrafa cheia); 0 de fábrica. Com o comando ligado, acelerando para a frente e com carga, o `Carro` multiplica a potência e deixa o motor passar do corte na raiz cúbica do ganho (o que a potência a mais daria de final contra o ar). A garrafa gasta 1 / duração por segundo.
   - **Peças:** kit de rua (25% por 6 s), esportivo (35% por 8 s) e de competição (50% por 10 s), consumindo 2, 3 e 4 do potencial; marcas Foguete, Dustbowl e Relâmpago (e a Paralela). A marca escala potência e duração. Destrava o ajuste "Vazão do nitro".
   - **Recarga mista:** a garrafa enche ao voltar à garagem (de graça por enquanto; a oficina paga entra com o dinheiro). Dirigindo bem, acima de 60 km/h, volta um pouco (`RecargaNitro`): 3% por segundo derrapando, 2% por segundo no vácuo de outro carro (até 18 m atrás) e 8% a cada quase-batida (outro carro passa a menos de 1,2 m, 30 km/h mais rápido ou mais lento, e sai sem encostar).
   - **Comando e tela:** Shift no teclado, X no controle (`ComandoPiloto.nitro`). Barra no HUD (só com nitro), chama azul na traseira e campo de visão 8° mais aberto na câmera de perseguição. A ficha da garagem mostra a potência a mais e a garrafa.
   - **Prova legal:** `EventoCorrida.proibe_nitro` lacra o nitro de todos da largada até a chegada do jogador (a barra fica cinza). A única prova de hoje é um racha, então ainda não há prova legal. O desgaste do motor espera o dano.
   - **IA:** liga o nitro só nas retas de verdade (nenhuma curva no alcance da freada) e faltando 25 km/h ou mais para a velocidade-alvo. Ligando em qualquer trecho, ela chegava rápido demais à entrada do atalho de terra e saía da pista.
   - **Medidas:** o Sabiá com o nitro esportivo da Dustbowl faz 51,05 s na Estrada antiga (referência nova; 51,79 s de fábrica) e 58,62 s no Atalho de terra (58,67 s), que quase não tem reta. Parado na largada, 2,5 s acelerando dão 63 km/h com nitro e 57 sem: na saída, quem limita é o pneu.

9. ✅ **Velocidade final e versão do save** (7 de dezembro de 2026):
   - **O ar segura o carro na velocidade da ficha:** antes, o arrasto era calibrado para o ar segurar o carro 6% acima da velocidade máxima, e o corte do motor tirava a força nos últimos 4% abaixo dela. O carro parava uns 3% abaixo da ficha (o Sabiá, de 160 km/h, chegava a 155) e o arrasto extra quase não mudava a final. Agora o arrasto é calibrado para a própria velocidade da ficha (`Preparacao.FOLGA_ARRASTO` = 1) e o corte fica logo acima dela (de 0 a 4% acima, `Carro.FAIXA_CORTE`).
   - **O que muda no jogo:** o carro de fábrica chega à velocidade da ficha (o Sabiá, a 158 km/h em 45 s). A Asa GT tira uns 3 km/h do Hayate. Com potência a mais (peças de motor, nitro), o carro passa da ficha até o corte; para ir além, limitador ou relação longa. De fábrica, relação longa e limitador não dão nada: o ar já segura o carro. Como o ar pesa mais em velocidade média, os tempos ficaram de 0,05 s a 0,4 s mais lentos.
   - **Save na versão 3:** marca a garagem com desempenho e estoque. Os saves da versão 2 carregam sem conversão (sem as chaves, os carros saem de fábrica).
   - **Medidas:** todas as referências medidas de novo (tabela em [carros.md](carros.md) e em `testes/rodar_todos.sh`). Sabiá de fábrica: 51,92 s na Estrada antiga e 58,72 s no Atalho de terra; Seriema, 57,97 s e 47,91 s; Dimas, 61,22 s. No Atalho de terra, que é sensível a uma roda na grama, o piloto automático deixou de terminar com o Castellani Torre, o Kaizen Arashi e o Vetra Carcará e passou a terminar com o Montana Tropeiro, o Steiner Basalt e o Ashcombe Wren.

10. ✅ **Controle de largada** (7 de dezembro de 2026):
    - **Física nova, a largada:** saindo parado, até 50 km/h ou até soltar o acelerador (`Carro.largando`), a roda motriz que recebe do motor mais de 5% acima do que o pneu passa ao chão patina e perde 12% da aderência (`Carro.patinando`; o HUD mostra "patinando"). Vale para todos os carros: acelerador no fundo sai pior do que dosado, e os potentes patinam mais. Fora da largada, nada muda (nas curvas a IA não perde nada).
    - **Peça:** controle de largada, só de Competição (marcas Faísca, Dustbowl e Ohmberg), 1 ponto de potencial. Na largada, segura a força do motor no limite do pneu (não patina) e, com o giro certo para o piso, tira até 8% a mais dele (`Preparacao.controle_largada`, `ganho_largada()`).
    - **Ajuste "Giro de largada":** o ganho é cheio com o giro ideal do piso (`Preparacao.GIRO_IDEAL`: baixo, -0,5, no asfalto; 0 no paralelepípedo; alto, 0,5, na terra e na grama) e cai até zero a uma unidade dele. A ficha da garagem mostra o ganho no asfalto e na terra.
    - **Medidas:** em 2 s parado na reta da garagem, o Castellani Rocca chega a 58,6 km/h sem controle (patinando), 65,2 km/h com o controle no giro da terra e 68,7 km/h no giro do asfalto (`testes/largada.tscn`). No sprint, o cronômetro só começa ao sair da garagem, com o carro já andando, então a largada pesa pouco no tempo: de fábrica, de 0,1 a 0,3 s a mais no 0 a 100 km/h e, no sprint, de 0,3 s a menos a 0,6 s a mais (a linha muda um pouco depois da largada). Tudo medido de novo; tabela em [carros.md](carros.md). No Atalho de terra, o piloto automático encalha com o Castellani Torre (não termina) e com o Vernay Izoard (termina em 159 s, depois de encalhar); o Kaizen Arashi e o Vetra Carcará voltaram a terminar.

Segunda leva concluída.

11. ✅ **Turbo, compressor e redução de peso** (7 de dezembro de 2026):
    - **Turbo ou compressor (física nova):** `Preparacao.ganho_turbo` (potência a mais com a pressão cheia) e `atraso_turbo` (segundos para encher). No `Carro`, a pressão (`pressao_turbo`) enche acelerando no tempo do atraso e cai em 0,4 s ao soltar; o compressor (atraso 0) entrega na hora. Peças: turbo de rua (12%, enche em 0,7 s), compressor (18%, na hora) e turbo esportivo (25%, 1,2 s), os dois de nível Esportiva, e turbo de competição (40%, 2 s); consomem 2, 3, 3 e 5 do potencial. A marca escala o ganho e encurta o atraso (atraso ÷ rendimento). A eletrônica destrava a sobrealimentação como destrava admissão, escape e cabeçote: sem ignição ou módulo do nível, rende 60% e demora mais a encher. Marcas: Fúria, Dustbowl e Tengu, Fratelli Rovere.
    - **Velocidade final:** com o turbo cheio, o carro passa da velocidade da ficha até o corte do motor, 4% acima dela; para ir além, limitador ou relação longa. A ficha mostra a potência com o turbo cheio, o ganho e o tempo para encher.
    - **Redução de peso (física nova):** `Preparacao.fator_massa` multiplica a massa do modelo (`Preparacao.massa`); o `Carro` usa essa massa. Alívio de rua (−3%), esportivo (−7%) e de competição (−12%), 1, 2 e 3 do potencial; marcas Vento Sul, Kazeyama e Corsini. Mais leve, o carro acelera mais; freio e curva ficam iguais (o pneu agarra com o peso). A ficha mostra a massa.
    - **Medidas:** o Sabiá com o turbo esportivo e a ignição esportiva da Tengu faz 50,86 s na Estrada antiga (51,95 s de fábrica); com o alívio de competição da Corsini, 51,34 s. De fábrica, nada muda.

Depois: o que espera o dano (arrefecimento, instrumentos, ignição, mapa e corte como ajustes, o desgaste do nitro e do turbo) e o dinheiro (preços e loja).

## Como o trabalho é organizado

- `fase2/tunagem` é a branch de integração do plano, criada a partir da `main`. Ela só é mesclada na `main` quando o plano estiver completo.
- Cada etapa é uma branch curta saída dela (`fase2/tunagem-fabrica`, `fase2/tunagem-pecas`…), com pull request para `fase2/tunagem`, e não para a `main`.
- `fase2/tunagem` recebe a `main` de tempos em tempos, para não se afastar dela.
- A regra da `main` sempre jogável vale também aqui: cada etapa mesclada deixa a branch jogável e com `testes/rodar_todos.sh` passando.
