# Personalização: pintura e peças de estilo

Na garagem (M, parado na vaga), cada carro pode trocar a pintura e quatro peças de estilo: aerofólio, aros, faróis e lanternas. Faróis e lanternas só mudam a aparência. Os aros pesam (`peso_roda`, em relação à roda de série: o Rali Branco, de aço, pesa 8% a mais; os de liga, de 4% a 6% a menos), e isso conta na massa girante do carro. A peça da linha Aerofólio também conta na física: cada `PecaVisual` dessa linha tem `pressao_dianteira_kg` e `pressao_traseira_kg` (pressão aerodinâmica a 150 km/h) e `arrasto` (fração do arrasto do carro). Asas e kits dão pressão; o que fica para fora do carro sem ser asa (bagageiros, giroflex, caixa de teto) dá só arrasto; faixas, adesivos, tetos e capotas não mudam nada. Nos caminhões, defletores de teto e lonas tiram arrasto (`arrasto` negativo). As regras estão em [tunagem.md](tunagem.md). Cada carro guarda as suas escolhas no save (seção `garagem`, por `GaragemJogador`).

## Como uma peça funciona

Cada peça é um `PecaVisual` (`.tres`) em `veiculos/dados/pecas_visuais/<categoria>/`, com o nome de tela, a categoria, a cena (`.glb`) e a lista `carros` dos modelos em que serve (vazia = serve em todos). O `.glb` fica em `assets/modelos/personalizacao/<categoria>/`.

| Categoria | Por carro | Peças | Nome do arquivo |
|---|---|---|---|
| `aerofolio` | 2 | 96 | `<id do carro>_<peça>` |
| `aros` | todos | 4 | `<peça>` (servem em todos) |
| `farois` | 2 | 94 | `<id do carro>_<peça>` (a Seriema usa os do Sabiá) |
| `lanternas` | 2 | 96 | `<id do carro>_<peça>` |

**Peça nova de uma categoria que já existe:** gere o `.glb` e crie o `.tres`; não é preciso mexer em código. **Categoria nova:** precisa da regra de montagem em `CarroVisual._instalar_pecas()` e da linha no menu da garagem.

A categoria "aerofólio" é, na prática, a linha de acessórios da carroceria: além de asas e abas, tem tetos, bagageiros, kits de faixas, giroflex e luminoso de táxi.

**Pintura:** a cor vai para todo material chamado exatamente `pintura`, no carro e nas peças (por isso hardtops e tampas de farol saem na cor do carro). As cores ficam na paleta `veiculos/dados/paletas/pintura.tres`; sem escolha, vale a cor de fábrica do `ModeloCarro`.

## Como o `CarroVisual` monta cada categoria

### Aerofólio

O conjunto entra como filho da raiz do modelo, com transformação identidade. As medidas já estão na origem do carro.

![Aerofólios dos três primeiros carros](imagens/personalizacao/aerofolios-comparativo.jpg)

### Aros

Cada `.glb` em `assets/modelos/personalizacao/aros/` é uma face de roda com a origem no centro e o lado de fora para +X, em escala 1. O mesmo `.glb` entra em `roda_dd`, `roda_td`, `roda_de` e `roda_te`, em X = ±`ModeloCarro.deslocamento_aro` (Y e Z zero); nas duas rodas da esquerda, girado 180° em Y. O pneu e a colisão continuam os do carro.

O deslocamento põe o fundo do aro à frente da face de fábrica e depende do pneu do modelo:

| Pneu | `deslocamento_aro` | Carros |
|---|---|---|
| Do Sabiá | 0,08025 m | Sabiá, Carcará, Seriema, Kumo, Brise, Velours, Escapade, Granit, Marmor, Basalt, Kingsnake, Torre, Jaguatirica, Onça, Huashan, Taishan, Kitsune, Taka |
| Largo, do Tropeiro | 0,0945 m | Tropeiro, Boiadeiro, Capataz, Rattler, Sidewinder, Bastione, Rocca, Maracajá, Kunlun, Ookami |
| Do Hayate | 0,077875 m | Hayate, Arashi |
| De cravo, do Mesa | 0,1183 m | Mesa |
| Do Izoard | 0,085 m | Izoard |
| Do Wren | 0,0708 m | Wren |
| Do Grillo | 0,0565 m | Grillo |
| Da Vaqueano (roda de 0,35 m) | 0,09 m | Vaqueano |

Nos carros de roda maior ou menor que a padrão (0,33 m), o aro cresce ou diminui na proporção do raio.

![Aros personalizados](imagens/personalizacao/aros-personalizados.jpg)

### Faróis

Cada `.glb` em `assets/modelos/personalizacao/farois/` tem as lentes esquerda e direita de uma opção, com as medidas do carro do prefixo. A luz projetada continua nos `SpotLight3D` do `CarroVisual`.

- **Faróis fixos:** o conjunto entra como filho da raiz do modelo, com transformação identidade, e as máscaras novas cobrem os faróis de fábrica.
- **Faróis escamoteáveis** (Hayate, Bastione, Rocca, Onça e Taka): o conjunto entra na origem do modelo e os nós `lente_e` e `lente_d` passam para dentro de `escamoteavel_e` e `escamoteavel_d`, com transformação local identidade. Assim cada lente acompanha a sua tampa ao abrir. Os cinco carros têm tampas do mesmo tamanho e na mesma inclinação, e o gerador faz as peças deles com `movel=True`.

Os materiais que acendem com os faróis (tecla L, ou pelo relógio) são os listados em `CarroVisual.MATERIAIS_FAROL` e os que começam com `lente_`. Os que se chamam `giroflex_a` e `giroflex_b` são as duas fases do giroflex (tecla J), que piscam alternando; hoje só a Vaqueano e o Löschtrog os têm, no modelo de fábrica.

![Faróis personalizados](imagens/personalizacao/farois-personalizados.jpg)

### Lanternas

Cada `.glb` em `assets/modelos/personalizacao/lanternas/` tem o par completo, na origem do carro. A peça substitui o nó `lanternas` de fábrica, sob a raiz do modelo, com transformação identidade, antes de o `CarroVisual` preparar a luz de freio. No modelo montado deve existir um só `MeshInstance3D` chamado `lanternas`.

A malha `lanternas` reúne as lentes vermelhas dos dois lados num material, que brilha mais ao frear. A malha `acabamento` reúne o que não acende: molduras e segmentos âmbar e cristal.

![Lanternas acesas ao frear](imagens/personalizacao/lanternas-freio.jpg)

## Gerar as peças de novo

Os geradores ficam em `ferramentas/blender/pecas/`, um por categoria. Na raiz do projeto:

```sh
blender -b --python-exit-code 1 -P ferramentas/blender/pecas/gerar_aerofolios.py
blender -b --python-exit-code 1 -P ferramentas/blender/pecas/gerar_aros.py
blender -b --python-exit-code 1 -P ferramentas/blender/pecas/gerar_farois.py
blender -b --python-exit-code 1 -P ferramentas/blender/pecas/gerar_lanternas.py
```

Cada gerador refaz todas as peças da sua categoria; com um prefixo depois de `--`, só as de um carro (`... gerar_farois.py -- bridger_mesa_`). A exportação do Blender pode mudar alguns bytes de peças que não foram editadas; antes de fazer o commit, descarte o que não era para mudar (`git checkout -- <arquivo>`).
