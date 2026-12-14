"""Gera o relevo da ilha a partir do desenho do mapa.

Lê docs/imagens/mapa-ilha-vias.png (o mapa entregue, de onde saem as vias)
e docs/imagens/mapa-ilha-desenho.png (regiões por cor, mar, lugares e
viadutos; e as vias sob os viadutos e sob os nomes escritos no mapa) e produz:

  assets/terreno/relevo_ilha.png    mapa de alturas em 16 bits (tons de cinza)
  assets/terreno/relevo_ilha.r16    as mesmas alturas em bruto (uint16, little-endian)
  assets/terreno/relevo_ilha.json   escala: metros por pixel e altura mínima e máxima
  assets/terreno/pisos_ilha.png     piso de cada pixel (0 grama, 1 asfalto, 2 terra,
                                    3 paralelepípedo), com a largura de cada via
  assets/terreno/cores_ilha.png     cores do graybox (mapa de cores do Terrain3D):
                                    vegetação, praia, rocha e vias
  assets/terreno/viadutos.json      tabuleiros dos viadutos e pontes da rodovia
  assets/terreno/vias.json          eixo de cada via (polilinha com altura), que a
                                    Godot monta como malhas com faixas e meio-fio
  docs/imagens/relevo-ilha.png      prévia colorida, com sombreado, curvas e vias

Escala: 40 km de rodovia no desenho (ver docs/desenvolvimento.md), cerca de
9 m por pixel no desenho. A saída tem FATOR vezes mais pixels por lado.

Ideia do relevo, ajustável nas constantes abaixo:
  - Planalto (capital, distrito e zona rural) mais alto junto à serra e
    inclinado para oeste e para o sul, até a costa.
  - Serra: sobe da borda do planalto até a crista e cai em escarpa até a
    baixada, com vales e espigões.
  - Baixada: planície costeira baixa, subindo um pouco no pé da serra.
  - Vias: o terreno é alisado sob as estradas e depois ajustado para que
    nenhuma via passe da rampa máxima do seu tipo (RAMPA_MAX). Onde o
    terreno é mais íngreme que isso, a via ganha corte ou aterro, com
    taludes que voltam ao terreno natural.
  - Malhas: o eixo das vias vai para vias.json e o terreno fica um pouco
    abaixo dele, para a pista (uma malha na Godot) não ser furada.
  - Viadutos: onde o desenho marca um viaduto ou ponte (traços pretos dos
    dois lados da rodovia), a rodovia sai do terreno e vira um tabuleiro
    (viadutos.json). O terreno embaixo segue a via de baixo, e a rodovia
    sobe em aterro para passar com ALTURA_LIVRE_M de folga.

Uso, na raiz do repositório:
    python3 ferramentas/mapa/gerar_relevo.py

Precisa de numpy, scipy, scikit-image e Pillow.
"""

from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

RAIZ = Path(__file__).resolve().parents[2]
DESENHO = RAIZ / "docs/imagens/mapa-ilha-desenho.png"
# Mapa das vias entregue (estilo GPS, as cores de gerar_gps.py): é dele que
# saem as vias. Cobre o mesmo retângulo do desenho, em qualquer resolução.
MAPA_VIAS = RAIZ / "docs/imagens/mapa-ilha-vias.png"
SAIDA_DADOS = RAIZ / "assets/terreno"
SAIDA_PREVIA = RAIZ / "docs/imagens/relevo-ilha.png"
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Escala do desenho: 40 km de rodovia medidos em 4453 px de linha.
METROS_POR_PIXEL_DESENHO = 40000.0 / 4453.0
FATOR = 2  # a saída tem 2× a resolução do desenho (≈ 4,5 m por pixel)
SEMENTE = 7

# Alturas, em metros.
PLANALTO_JUNTO_SERRA = 300.0   # borda do planalto, onde começa a serra
PLANALTO_LONGE = 100.0         # planalto a uns 6 km da serra (costa oeste)
QUEDA_PLANALTO_M = 3500.0      # quanto o planalto leva para cair para PLANALTO_LONGE
RURAL_QUEDA_EXTRA = 0.35       # a zona rural cai mais que a capital
CRISTA_SERRA = 350.0           # topo da serra
POSICAO_CRISTA = 0.22          # onde fica a crista, de 0 (planalto) a 1 (baixada)
PE_DA_SERRA = 30.0             # altura onde a serra encontra a baixada
BAIXADA_MAX = 40.0             # baixada junto ao pé da serra
BAIXADA_COSTA = 3.0            # baixada junto ao mar
FUNDO_MAR = -25.0

# Morros longe das vias (altura máxima, em metros) por região.
MORROS = {"capital": 15.0, "distrito": 5.0, "serra": 120.0, "rural": 35.0, "baixada": 45.0}

# Rugosidade (amplitude do ruído, em metros) por região.
RUIDO = {"capital": 10.0, "distrito": 4.0, "serra": 45.0, "rural": 28.0, "baixada": 6.0}

CORES_REGIAO = {
    "capital": (237, 28, 36),
    "distrito": (63, 72, 204),
    "serra": (34, 177, 76),
    "rural": (153, 217, 234),
    "baixada": (255, 242, 0),
}
CORES_VIA = {
    "rodovia": (127, 127, 127),
    "avenida": (255, 127, 39),
    "rua": (195, 195, 195),
    "estrada_antiga": (255, 174, 201),
    "paralelepipedo": (195, 45, 136),
    "terra": (181, 230, 29),
    "ligacao": (163, 73, 164),
}
# Rampa máxima ao longo de cada tipo de via (0,06 = 6%).
RAMPA_MAX = {
    "rodovia": 0.07, "ligacao": 0.08, "avenida": 0.08, "rua": 0.12,
    "estrada_antiga": 0.10, "paralelepipedo": 0.12, "terra": 0.14,
}
DEFORMACAO_RAIOS_M = (600.0, 300.0, 150.0)  # passes de deformação da paisagem
MEIA_PISTA_M = 8.0      # faixa plana de cada lado do eixo da via
TALUDE = 0.5            # inclinação dos taludes de corte e aterro (1:2)

# Viadutos e pontes: folga mínima entre o tabuleiro e a via de baixo, até
# onde o aterro de acesso sobe junto com o tabuleiro e a espessura do tabuleiro.
ALTURA_LIVRE_M = 7.0
ACESSO_VIADUTO_M = 150.0
ESPESSURA_TABULEIRO_M = 1.2
SUBIDA_MAX_M = 14.0     # o quanto a rodovia pode subir em aterro para um viaduto
DESCIDA_MAX_M = 25.0    # o quanto a via de baixo pode descer em trincheira
FOLGA_PASSES = 24      # rodadas de ajuste da folga dos viadutos
RAMO_MAX_PX = 10.0       # distância máxima de uma pista sem par até o tabuleiro em que ela entra
DECK_RETO_MAX_M = 450.0  # vão máximo de um tabuleiro reto entre pontas que o eixo não liga

# Largura de cada tipo de via (em metros) e o piso dela no jogo. A rodovia é
# desenhada com uma linha por sentido; a largura é a de uma pista.
LARGURA_VIA = {
    "rodovia": 11.0, "ligacao": 10.0, "avenida": 14.0, "rua": 9.0,
    "estrada_antiga": 8.0, "paralelepipedo": 7.0, "terra": 7.0,
}
# Índices gravados em pisos_ilha.png (iguais aos de mundo/ilha/terreno_ilha.gd).
PISO_GRAMA, PISO_ASFALTO, PISO_TERRA, PISO_PARALELEPIPEDO = 0, 1, 2, 3
PISO_VIA = {
    "rodovia": PISO_ASFALTO, "ligacao": PISO_ASFALTO, "avenida": PISO_ASFALTO, "rua": PISO_ASFALTO,
    "estrada_antiga": PISO_ASFALTO, "paralelepipedo": PISO_PARALELEPIPEDO, "terra": PISO_TERRA,
}
# Cor do acostamento em volta das vias no mapa de cores do graybox (multiplica
# a textura clara do terreno) e até onde ele vai além da borda da pista.
COR_ACOSTAMENTO = (128, 112, 84)
ACOSTAMENTO_M = 4.0

# Traçado das vias (vias.json), que a Godot monta como malhas.
GALHO_MAX_PX = 6             # galhos do esqueleto mais curtos que isso são podados
GALHO_RODOVIA_MAX_PX = 10    # o mesmo, para galhos de rodovia e alça
PEDACO_SOLTO_MAX_PX = 18     # pedaços de eixo soltos com até isso (80 m) são descartados
TROCA_TIPO_MIN_PX = 7        # trecho mínimo de um tipo de via dentro de uma cadeia
ALISAR_TRACADO_PX = {"rodovia": 4.0, "ligacao": 3.0, "avenida": 2.5, "estrada_antiga": 2.0}  # padrão 2
ALISAR_ALTURA_PX = 2.0
TOL_TRACADO_M = 0.12         # quanto a polilinha simplificada pode se afastar da alisada
TOL_ALTURA_M = 0.04          # o mesmo, na altura
SOBRA_CRUZAMENTO_M = 1.5     # além da meia largura da via mais larga do cruzamento
JUNTAR_CRUZAMENTO_PX = 5      # nós de cruzamento ligados por até isso viram um só (linhas finas do mapa)
OLHO_MAX_PX = 8              # laço que volta ao mesmo cruzamento com até isso some
CHEGADA_PX = (4.0, 16.0)     # trecho de cada via usado para a reta de chegada ao cruzamento
DESVIO_CRUZAMENTO_MAX_PX = 6.0  # o ponto do cruzamento não se afasta mais que isso dos nós
MESMO_CRUZAMENTO_PX = 4.0   # pontos de cruzamento mais perto que isso (18 m) viram um só
APARAR_CRUZAMENTO_PX = 3.0   # além do nó mais distante, a via chega reta ao cruzamento
# Hierarquia das vias nos cruzamentos (menor = mais importante): a mais
# importante segue reta e as outras é que se dobram para chegar a ela.
HIERARQUIA = {"rodovia": 0, "ligacao": 1, "avenida": 2, "estrada_antiga": 3, "rua": 4,
              "paralelepipedo": 5, "terra": 6}
PLANO_AMOSTRA_M = 25.0       # até onde, além do raio, a via principal dá a rampa do plano do cruzamento
PLANO_TRANSICAO_M = 14.0     # além do raio, as vias que chegam passam do plano para o próprio perfil
PLANO_RAMPA_MAX = 0.15       # rampa máxima do plano de um cruzamento (e a da via principal)
NIVELAR_RAIO_M = 8.0         # raio típico de um cruzamento, ao nivelar dois vizinhos
NIVELAR_FOLGA = 0.85         # entre dois cruzamentos, a rampa fica em até isso da rampa máxima da via
RETA_CONTINUA_MAX_GRAUS = 35.0  # duas chegadas da via principal com até isso de desvio são a mesma reta
ABAIXO_DAS_VIAS_M = 0.4      # o terreno fica esse tanto abaixo da pista
ABAIXO_DAS_VIAS_TRANSICAO_M = 5.0  # e volta ao normal nessa distância além da borda

# Quanto alisar o terreno sob cada tipo de via (raio do alisamento, em metros).
ALISAR_VIA = {
    "rodovia": 120.0, "ligacao": 90.0, "avenida": 70.0, "rua": 45.0,
    "estrada_antiga": 40.0, "paralelepipedo": 40.0, "terra": 30.0,
}


def mascara_cor(img: np.ndarray, cor, tol: int = 12) -> np.ndarray:
    return np.abs(img - np.array(cor)).sum(axis=2) <= tol


def ruido_fractal(forma, rng, escalas_m, mpp) -> np.ndarray:
    """Soma de oitavas de ruído suave, normalizada para cerca de -1..1."""
    total = np.zeros(forma)
    peso_total = 0.0
    for i, escala in enumerate(escalas_m):
        sigma = max(escala / mpp, 0.5)
        camada = ndimage.gaussian_filter(rng.standard_normal(forma), sigma)
        camada /= camada.std() + 1e-9
        peso = 0.55 ** i
        total += peso * camada
        peso_total += peso
    return total / peso_total / 2.0


def suave(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def ler_desenho():
    img = np.array(Image.open(DESENHO).convert("RGB")).astype(int)
    if FATOR != 1:
        h, w = img.shape[:2]
        img = np.array(Image.fromarray(img.astype(np.uint8)).resize((w * FATOR, h * FATOR), Image.NEAREST)).astype(int)
    return img


def regioes(img: np.ndarray):
    mar_tom = np.array([160, 207, 242])
    mar = np.abs(img - mar_tom).sum(axis=2) <= 15
    # O mar é o que toca a borda da imagem.
    rotulos, _ = ndimage.label(mar)
    bordas = set(np.unique(np.concatenate([rotulos[0], rotulos[-1], rotulos[:, 0], rotulos[:, -1]]))) - {0}
    mar = np.isin(rotulos, list(bordas))
    terra = ndimage.binary_fill_holes(~mar)
    terra = ndimage.binary_opening(terra, iterations=2)

    nomes = list(CORES_REGIAO)
    ids = np.zeros(img.shape[:2], dtype=np.int8) - 1
    for i, n in enumerate(nomes):
        m = mascara_cor(img, CORES_REGIAO[n], 6) & terra
        # Descarta manchas pequenas (círculos, marcações) e fica com as grandes.
        rot, qtd = ndimage.label(m)
        if qtd:
            tam = ndimage.sum(m, rot, range(1, qtd + 1))
            grandes = np.isin(rot, np.nonzero(tam > tam.max() * 0.05)[0] + 1)
            ids[grandes] = i
    # Pixels de via e de divisa recebem a região mais próxima.
    _, (iy, ix) = ndimage.distance_transform_edt(ids < 0, return_indices=True)
    ids = ids[iy, ix]
    ids[~terra] = -1
    return terra, {n: ids == i for i, n in enumerate(nomes)}


def zonas_viaduto(forma) -> np.ndarray:
    """Áreas dos viadutos e pontes, na resolução da saída. Com o mapa
    entregue, são as que `viadutos_do_mapa` achou nele.

    No desenho, um viaduto são traços pretos curtos encostados na rodovia (as
    muretas). Ficam de fora o contorno da ilha e as divisas das regiões, que
    são linhas pretas compridas."""
    if ZONAS_MAPA is not None:
        return ZONAS_MAPA[: forma[0], : forma[1]]
    img = np.array(Image.open(DESENHO).convert("RGB")).astype(int)
    preto = img.sum(axis=2) < 120
    rodovia = mascara_cor(img, CORES_VIA["rodovia"], 20)
    rot, qtd = ndimage.label(preto, structure=np.ones((3, 3)))
    ids = np.arange(1, qtd + 1)
    tam = ndimage.sum(preto, rot, ids)
    linhas = ndimage.binary_dilation(np.isin(rot, ids[tam >= 150]), iterations=4)
    muretas = []
    for fatia, i in zip(ndimage.find_objects(rot), ids):
        if tam[i - 1] >= 150:
            continue
        f = (slice(max(fatia[0].start - 3, 0), fatia[0].stop + 3), slice(max(fatia[1].start - 3, 0), fatia[1].stop + 3))
        traco = rot[f] == i
        if (linhas[f] & traco).any():
            continue
        volta = ndimage.binary_dilation(traco, iterations=2) & ~traco
        if (rodovia[f] & volta).sum() >= 0.25 * volta.sum():
            muretas.append(i)
    zonas = ndimage.binary_dilation(np.isin(rot, muretas), iterations=6)
    if FATOR != 1:
        zonas = np.kron(zonas, np.ones((FATOR, FATOR), bool))
    return zonas[: forma[0], : forma[1]]


# Cor de cada tipo de via no mapa entregue (as de gerar_gps.py; o roxo é uma
# ligação desenhada com a cor das ligações do desenho).
CORES_MAPA = {
    "rodovia": [(244, 128, 48)],
    "ligacao": [(240, 150, 70), (163, 73, 164)],
    "avenida": [(240, 208, 96)],
    "rua": [(196, 198, 204)],
    "estrada_antiga": [(226, 196, 130)],
    "paralelepipedo": [(150, 140, 138)],
    "terra": [(138, 112, 76)],
}
TOL_COR_MAPA = 70            # distância (soma dos canais) até a cor do tipo
COBERTURA_MAPA = 0.3         # fração do pixel da saída coberta pela via para contar
COR_ROTULO = (255, 220, 140)  # nomes e pontos dos lugares no mapa entregue
ROTULO_MARGEM_PX = 10        # em volta de um rótulo, no mapa entregue


def vias_do_mapa(forma, terra: np.ndarray, malha_desenho: dict) -> dict:
    """As vias de cada tipo, lidas do mapa entregue (MAPA_VIAS), na
    resolução da saída. Cada pixel do mapa vai para o tipo da cor mais
    próxima; as bordas suavizadas das linhas, que imitam outras cores, saem
    com uma abertura e, nas vias de terra, paralelepípedo e Estrada antiga,
    longe das vias principais. Sob os nomes e pontos dos lugares (texto
    claro ou amarelo) e nos viadutos marcados no desenho (onde o mapa corta
    a rodovia para mostrar a via de baixo) valem as vias do desenho."""
    mapa = np.array(Image.open(MAPA_VIAS).convert("RGB")).astype(np.int16)
    nomes = list(CORES_MAPA)
    melhor = np.full(mapa.shape[:2], 10 ** 4, np.int16)
    tipo = np.full(mapa.shape[:2], -1, np.int8)
    for i, n in enumerate(nomes):
        for cor in CORES_MAPA[n]:
            d = np.abs(mapa - np.array(cor, np.int16)).sum(axis=2, dtype=np.int16)
            m = d < melhor
            melhor[m] = d[m]
            tipo[m] = i
    tipo[melhor > TOL_COR_MAPA] = -1
    rotulo = (mapa.min(axis=2) >= 225) | (np.abs(mapa - np.array(COR_ROTULO, np.int16)).sum(axis=2) <= 45)
    rotulo = ndimage.binary_dilation(rotulo, iterations=ROTULO_MARGEM_PX)
    del mapa, melhor

    mascaras = {}
    for i, n in enumerate(nomes):
        mascaras[n] = ndimage.binary_opening(tipo == i, structure=np.ones((3, 3))) & ~rotulo
    principais = ndimage.binary_dilation(mascaras["rodovia"] | mascaras["avenida"] | mascaras["rua"], iterations=4)
    for n in ("estrada_antiga", "paralelepipedo", "terra"):
        mascaras[n] &= ~principais

    def reduzir(m):
        return cv2.resize(m.astype(np.float32), (forma[1], forma[0]), interpolation=cv2.INTER_AREA)

    sob_rotulo = reduzir(rotulo) > 0.0
    malha = {}
    for n in CORES_VIA:
        m = reduzir(mascaras[n]) >= COBERTURA_MAPA
        m |= sob_rotulo & malha_desenho[n]
        malha[n] = m & terra
    global ZONAS_MAPA
    ZONAS_MAPA = viadutos_do_mapa(malha)
    return malha


ZONAS_MAPA = None             # viadutos achados no mapa entregue (vias_do_mapa)
VIADUTO_RAIO_PX = 9           # raio da área de um viaduto em volta do cruzamento, na saída
VIADUTO_CORTE_PX = 2          # sob a rodovia, a via de baixo some nessa folga em volta dela
VIADUTO_CONTATO_PX = 5        # a via de baixo para até isso antes da rodovia (o contorno dela a esconde)
VIADUTO_PAR_MAX_PX = 30       # distância máxima entre as duas pontas da via que passa por baixo


def viadutos_do_mapa(malha: dict) -> np.ndarray:
    """Áreas dos viadutos no mapa entregue, que não os marca: cada lugar em
    que a rodovia cruza uma via que não é alça (a regra: sem ligação, é ponte
    ou viaduto, com a rodovia por cima). O mapa desenha a rodovia por cima,
    então a outra via chega a ela dos dois lados e some sob ela (as duas
    pontas soltas, de frente uma para a outra, com a rodovia no meio); onde
    a outra via foi desenhada por cima, ela atravessa a faixa da rodovia.
    Dentro dessas áreas a via de baixo é cortada junto da rodovia, para
    ficar com as pontas soltas que `vias_de_baixo` liga por baixo do
    tabuleiro. Muda `malha` no lugar."""
    from skimage.morphology import skeletonize
    rodovia = malha["rodovia"]
    outras = np.zeros_like(rodovia)
    for n in CORES_VIA:
        if n not in ("rodovia", "ligacao"):
            outras |= malha[n]
    perto = ndimage.binary_dilation(rodovia, iterations=VIADUTO_CORTE_PX)
    encosta = ndimage.binary_dilation(rodovia, iterations=VIADUTO_CONTATO_PX)

    def atravessa(a, b):
        n = int(np.hypot(*(a - b))) + 2
        yy = np.linspace(a[0], b[0], n).round().astype(int)
        xx = np.linspace(a[1], b[1], n).round().astype(int)
        return rodovia[yy, xx].any()

    centros = []
    # Outra via desenhada por cima: um pedaço dela atravessa a faixa da rodovia.
    rot, _ = ndimage.label(outras & perto, structure=np.ones((3, 3)))
    for k, fatia in enumerate(ndimage.find_objects(rot), start=1):
        m = VIADUTO_CONTATO_PX + 6
        f = (slice(max(fatia[0].start - m, 0), fatia[0].stop + m), slice(max(fatia[1].start - m, 0), fatia[1].stop + m))
        c = rot[f] == k
        lados, q = ndimage.label(ndimage.binary_dilation(c, iterations=m) & outras[f] & ~encosta[f], structure=np.ones((3, 3)))
        pts = [np.argwhere(lados == i).mean(axis=0) for i in range(1, q + 1)]
        if any(atravessa(pts[a], pts[b]) for a in range(q) for b in range(a + 1, q)):
            yx = np.argwhere(c).mean(axis=0)
            centros.append((int(yx[0]) + f[0].start, int(yx[1]) + f[1].start))
    # Outra via escondida sob a rodovia: pontas soltas de frente, com ela no meio.
    esq = skeletonize(outras)
    viz = ndimage.convolve(esq.astype(np.uint8), np.ones((3, 3), np.uint8), mode="constant") - esq
    pontas = np.argwhere(esq & (viz == 1) & ndimage.binary_dilation(encosta, iterations=2)).astype(float)
    if len(pontas):
        arvore = cKDTree(pontas)
        pares = sorted((float(np.hypot(*(pontas[a] - pontas[b]))), a, b)
                       for a, b in arvore.query_pairs(VIADUTO_PAR_MAX_PX))
        usadas = set()
        for dist, a, b in pares:
            if a in usadas or b in usadas or not atravessa(pontas[a], pontas[b]):
                continue
            usadas.update((a, b))
            meio = (pontas[a] + pontas[b]) / 2.0
            centros.append((int(meio[0]), int(meio[1])))
    zonas = np.zeros_like(rodovia)
    for y, x in centros:
        zonas[y, x] = True
    zonas = ndimage.binary_dilation(zonas, structure=np.hypot(*np.mgrid[-VIADUTO_RAIO_PX:VIADUTO_RAIO_PX + 1,
                                                                        -VIADUTO_RAIO_PX:VIADUTO_RAIO_PX + 1]) <= VIADUTO_RAIO_PX)
    # A via de baixo some sob a rodovia dentro dos viadutos.
    for n in CORES_VIA:
        if n not in ("rodovia", "ligacao"):
            malha[n] &= ~(zonas & perto)
    return zonas


def vias(img: np.ndarray, terra: np.ndarray):
    malha = {n: mascara_cor(img, c, 20) & terra for n, c in CORES_VIA.items()}
    if MAPA_VIAS.exists():
        malha = vias_do_mapa(img.shape[:2], terra, malha)
    # O círculo do porto tem a cor das ligações; ligação de verdade encosta na rodovia.
    rot, qtd = ndimage.label(malha["ligacao"], structure=np.ones((3, 3)))
    perto = ndimage.binary_dilation(malha["rodovia"], iterations=6 * FATOR)
    encostam = np.unique(rot[perto & (rot > 0)])
    malha["ligacao"] = np.isin(rot, encostam[encostam > 0])
    return malha


def calcular_alturas(img, terra, reg, mpp, rng):
    dist = lambda m: ndimage.distance_transform_edt(~m) * mpp  # noqa: E731
    d_costa = ndimage.distance_transform_edt(terra) * mpp
    d_mar = ndimage.distance_transform_edt(~terra) * mpp
    planalto = reg["capital"] | reg["distrito"] | reg["rural"]
    d_serra = dist(reg["serra"])
    d_planalto = dist(planalto)
    d_baixada = dist(reg["baixada"])

    # Planalto: alto junto à serra, cai para oeste e para o sul.
    p = PLANALTO_LONGE + (PLANALTO_JUNTO_SERRA - PLANALTO_LONGE) * np.exp(-d_serra / QUEDA_PLANALTO_M)
    h_capital = p
    h_distrito = p * 0.97
    h_rural = p * (1 - RURAL_QUEDA_EXTRA * suave(d_serra / 2500.0))

    # Serra: posição entre o planalto (0) e a baixada (1).
    t = d_planalto / (d_planalto + d_baixada + 1e-6)
    borda = PLANALTO_JUNTO_SERRA
    subida = borda + (CRISTA_SERRA - borda) * suave(t / POSICAO_CRISTA)
    s = np.clip((t - POSICAO_CRISTA) / (1 - POSICAO_CRISTA), 0, 1)
    descida = PE_DA_SERRA + (CRISTA_SERRA - PE_DA_SERRA) * (1 - s) ** 1.35
    h_serra = np.where(t < POSICAO_CRISTA, subida, descida)

    # Baixada: sobe um pouco no pé da serra.
    h_baixada = BAIXADA_COSTA + (BAIXADA_MAX - BAIXADA_COSTA) * np.exp(-d_serra / 700.0)

    # Mistura suave entre regiões, para não haver degraus nas divisas.
    sigma = 110.0 / mpp
    pesos = {n: ndimage.gaussian_filter(reg[n].astype(float), sigma) for n in reg}
    soma = sum(pesos.values()) + 1e-9
    base = (pesos["capital"] * h_capital + pesos["distrito"] * h_distrito + pesos["rural"] * h_rural
            + pesos["serra"] * h_serra + pesos["baixada"] * h_baixada) / soma

    # Rugosidade: ruído fractal, com espigões e vales na serra.
    ruido = ruido_fractal(base.shape, rng, [1600, 700, 300, 120], mpp)
    ridge = 1 - np.abs(ruido_fractal(base.shape, rng, [900, 400, 160], mpp)) * 2.2
    amp = sum(pesos[n] * RUIDO[n] for n in reg) / soma
    serra_peso = pesos["serra"] / soma
    # Na serra, o ruído cresce no meio da encosta e some na crista e no pé.
    meio_encosta = np.sin(np.clip(t, 0, 1) * np.pi)
    rug = amp * ((1 - serra_peso) * ruido + serra_peso * meio_encosta * (0.55 * ruido + 0.45 * ridge))
    h = base + rug

    # Costa: a terra desce até a praia; o mar afunda aos poucos.
    rampa = 120.0 + np.maximum(h, 0) * 1.2
    h = 1.5 + (h - 1.5) * suave(d_costa / rampa)
    h = np.where(terra, h, -2.0 + (FUNDO_MAR + 2.0) * suave(d_mar / 600.0))
    return h


def alisar_vias(h, malha_vias, mpp):
    for nome, raio in ALISAR_VIA.items():
        m = malha_vias[nome]
        if not m.any():
            continue
        sigma = raio / mpp / 2.0
        liso = ndimage.gaussian_filter(h, sigma)
        faixa = ndimage.gaussian_filter(ndimage.binary_dilation(m, iterations=2).astype(float), sigma / 2)
        faixa = np.clip(faixa * 2.5, 0, 1)
        h = h * (1 - faixa) + liso * faixa
    return h


def eixo_vias(malha_vias):
    """Esqueleto de todas as vias e o tipo (índice em LARGURA_VIA) de cada pixel dele.

    O fechamento tapa as falhas do traço das outras vias, mas não entra na
    rodovia: ela é desenhada com uma linha por sentido, separadas por um
    canteiro de um pixel, e o fechamento colava as duas numa via só, que
    zigue-zagueava de uma pista para a outra."""
    outras = np.zeros_like(malha_vias["rodovia"])
    for n, m in malha_vias.items():
        if n != "rodovia":
            outras |= m
    eixo = skeletonize(ndimage.binary_closing(outras, iterations=2) | malha_vias["rodovia"])
    nomes = list(LARGURA_VIA)
    tipo_px = -np.ones(eixo.shape, np.int8)
    for i, n in enumerate(nomes):
        tipo_px[malha_vias[n]] = i
    _, (iy, ix) = ndimage.distance_transform_edt(tipo_px < 0, return_indices=True)
    tipo = np.where(eixo, tipo_px[iy, ix], -1).astype(np.int8)
    return eixo, tipo


def grafo_vias(malha_vias, fora=None, extra=None):
    """Eixo das vias (esqueleto) como grafo de pixels, com a rampa máxima de cada nó.
    Pixels marcados em `fora` ficam fora do grafo (a rodovia sobre os viadutos) e
    os de `extra` entram (a via de baixo, que no desenho some sob a rodovia)."""
    eixo, tipo = eixo_vias(malha_vias)
    if fora is not None:
        eixo = eixo & ~fora
    if extra is not None:
        eixo = eixo | extra
    ys, xs = np.nonzero(eixo)
    indice = -np.ones(eixo.shape, dtype=np.int64)
    indice[ys, xs] = np.arange(len(ys))
    # Rampa do nó: a do tipo mais restrito que passa por ali (o tipo mais próximo).
    rampa = np.full(len(ys), max(RAMPA_MAX.values()))
    for nome, g in RAMPA_MAX.items():
        m = ndimage.binary_dilation(malha_vias[nome], iterations=2)
        dentro = m[ys, xs]
        rampa[dentro] = np.minimum(rampa[dentro], g)
    vizinhos = []
    for dy, dx in [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]:
        ny, nx = ys + dy, xs + dx
        ok = (ny >= 0) & (ny < eixo.shape[0]) & (nx >= 0) & (nx < eixo.shape[1])
        j = np.full(len(ys), -1)
        j[ok] = indice[ny[ok], nx[ok]]
        if extra is not None:
            # A via de baixo não se liga à rodovia que passa por cima dela.
            rodovia = (tipo == list(LARGURA_VIA).index("rodovia")) & ~extra
            de_baixo = extra[ys, xs]
            em_cima = rodovia[ys, xs]
            ok_j = j >= 0
            corta = np.zeros(len(ys), bool)
            corta[ok_j] = (de_baixo[ok_j] & em_cima[j[ok_j]]) | (em_cima[ok_j] & de_baixo[j[ok_j]])
            j[corta] = -1
        vizinhos.append((j, np.hypot(dy, dx)))
    return ys, xs, rampa, vizinhos


def envelope(valores, rampa, vizinhos, mpp):
    """min_q (valor(q) + distância ao longo da via × rampa): o maior perfil abaixo
    dos valores que respeita a rampa máxima (Dijkstra com várias origens)."""
    import heapq
    melhor = valores.copy()
    fila = [(v, i) for i, v in enumerate(valores)]
    heapq.heapify(fila)
    feito = np.zeros(len(valores), bool)
    while fila:
        v, i = heapq.heappop(fila)
        if feito[i]:
            continue
        feito[i] = True
        for j_arr, passo in vizinhos:
            j = j_arr[i]
            if j < 0 or feito[j]:
                continue
            p = passo if np.isscalar(passo) else passo[i]
            nv = v + p * mpp * min(rampa[i], rampa[j])
            if nv < melhor[j]:
                melhor[j] = nv
                heapq.heappush(fila, (nv, j))
    return melhor


def perfil_vias(h, grafo, mpp, ajuste=None):
    ys, xs, rampa, vizinhos = grafo
    natural = h[ys, xs] + (0.0 if ajuste is None else ajuste)
    baixo = envelope(natural, rampa, vizinhos, mpp)
    alto = -envelope(-natural, rampa, vizinhos, mpp)
    return (baixo + alto) / 2.0


def projetar(pos, linha):
    """Posição de cada ponto (N × 2) em relação a uma polilinha (M × 2): t, a
    fração do comprimento dela até o ponto mais próximo (menor que 0 ou maior
    que 1 além das pontas, na direção do primeiro e do último trecho), lado, a
    distância com sinal (positiva à esquerda de quem anda de linha[0] para
    linha[-1], no sentido de x para y), e dist, a distância sem sinal."""
    a, b = linha[:-1], linha[1:]
    seg = b - a
    comp = np.hypot(seg[:, 0], seg[:, 1])
    comp = np.maximum(comp, 1e-9)
    acum = np.concatenate([[0.0], np.cumsum(comp)])
    rel = pos[:, None, :] - a[None, :, :]
    u = (rel * seg[None]).sum(axis=2) / comp ** 2
    uc = np.clip(u, 0.0, 1.0)
    perto = a[None] + uc[..., None] * seg[None]
    dist = np.hypot(*(pos[:, None, :] - perto).transpose(2, 0, 1))
    k = np.argmin(dist, axis=1)
    i = np.arange(len(pos))
    uk = u[i, k]
    # Além das pontas, segue a direção do primeiro e do último trecho.
    uk = np.where((k == 0) & (uk < 0), uk, np.where((k == len(seg) - 1) & (uk > 1), uk, uc[i, k]))
    t = (acum[k] + uk * comp[k]) / acum[-1]
    lado = (rel[i, k, 0] * seg[k, 1] - rel[i, k, 1] * seg[k, 0]) / comp[k]
    return t, lado, dist[i, k]


def comprimento(linha):
    return float(np.hypot(*np.diff(linha, axis=0).T).sum())


def _caminho_no_eixo(pixels, inicio, alvo):
    """Menor caminho (8 vizinhos) entre dois conjuntos de pixels (linha, coluna)
    andando só por `pixels`. Devolve a lista de pixels, ou None."""
    from collections import deque
    pai = {q: None for q in inicio}
    fila = deque(inicio)
    while fila:
        q = fila.popleft()
        if q in alvo:
            caminho = []
            while q is not None:
                caminho.append(q)
                q = pai[q]
            return caminho[::-1]
        y, x = q
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                r = (y + dy, x + dx)
                if r in pixels and r not in pai:
                    pai[r] = q
                    fila.append(r)
    return None


def _linha_do_caminho(ca, caminho, cb=None):
    """Polilinha (coluna, linha) de ca pelo caminho de pixels (até cb, se
    houver), alisada e simplificada."""
    pts = [ca] + [np.array([x, y], float) for y, x in caminho] + ([cb] if cb is not None else [])
    v = alisar_cadeia(np.array(pts), 2.0)
    manter = simplificar(np.column_stack([v, np.zeros(len(v))]), 0.35)
    return v[manter]


def _emparelhar(candidatos):
    """Pares sem repetir ponta com o menor custo somado (candidatos: custo, i, j).
    Exato até 10 pontas; acima disso, guloso."""
    pontas = sorted({i for _, i, _ in candidatos} | {j for _, _, j in candidatos})
    if len(pontas) > 10:
        usadas, pares = set(), []
        for c, i, j in sorted(candidatos):
            if i not in usadas and j not in usadas:
                usadas.update((i, j))
                pares.append((i, j))
        return pares
    custo = {}
    for c, i, j in candidatos:
        custo[(i, j)] = custo[(j, i)] = c
    # Cada par vale o quanto economiza; uma ponta sem par não custa nada.
    melhor = {}

    def resolver(restantes):
        if len(restantes) < 2:
            return 0.0, ()
        chave = restantes
        if chave in melhor:
            return melhor[chave]
        i, resto = restantes[0], restantes[1:]
        res = resolver(resto)  # i fica sem par
        res = (res[0], res[1])
        for k, j in enumerate(resto):
            if (i, j) in custo:
                sub = resolver(resto[:k] + resto[k + 1:])
                ganho = sub[0] + (10000.0 - custo[(i, j)])
                if ganho > res[0]:
                    res = (ganho, sub[1] + ((i, j),))
        melhor[chave] = res
        return res

    return list(resolver(tuple(pontas))[1])


def preparar_viadutos(malha_vias, zonas, mpp):
    """Tira do grafo a rodovia sobre os viadutos e monta os tabuleiros.

    Em cada viaduto, as pontas da rodovia que chegam a ele são ligadas duas a
    duas. Primeiro pelo próprio desenho: duas pontas ligadas pelo eixo da
    rodovia dentro do viaduto viram um tabuleiro que segue esse eixo (reto ou
    em curva). Onde o eixo junta mais de duas pontas (uma alça que entra na
    pista sobre o viaduto), as pistas que seguem retas são pareadas e a que
    sobra vira um tabuleiro que termina na pista em que entra (um ramo).
    Depois, as pontas que sobram são pareadas pela direção em que cada pista
    entra, com tabuleiros retos. Para cada tabuleiro ficam guardados a
    polilinha, os nós das pontas, os da rodovia que chega a elas (o aterro de
    acesso) e os da via que passa por baixo."""
    SEM_PAR.clear()
    DEVOLVIDOS.clear()
    eixo, tipo = eixo_vias(malha_vias)
    i_rod = list(LARGURA_VIA).index("rodovia")
    rodovia_eixo = eixo & (tipo == i_rod)
    fora = rodovia_eixo & zonas
    grafo = grafo_vias(malha_vias, fora)
    ys, xs, _, _ = grafo
    no_px = -np.ones(fora.shape, np.int64)
    no_px[ys, xs] = np.arange(len(ys))
    eh_rodovia = rodovia_eixo[ys, xs]
    pos = np.stack([xs, ys], axis=1).astype(float)
    perto_fora = ndimage.binary_dilation(fora, structure=np.ones((3, 3)))
    rot_fora, _ = ndimage.label(fora, structure=np.ones((3, 3)))
    rot_z, _ = ndimage.label(ndimage.binary_dilation(fora, iterations=12))
    alcance = ACESSO_VIADUTO_M / mpp
    decks = []

    def acesso_de(c, rumo):
        rc = pos - c
        dist_c = np.hypot(rc[:, 0], rc[:, 1])
        sel = np.nonzero(eh_rodovia & (dist_c < alcance) & ((rc @ rumo) <= 0))[0]
        return sel, 1.0 - suave(dist_c[sel] / alcance)

    def novo_deck(linha, i, j, pontas, pai=None):
        ca, na, ra = pontas[i]
        acesso, peso = acesso_de(ca, ra)
        d = {"linha": linha, "a": na, "b": None, "pai": pai, "baixo": np.zeros(0, np.int64), "t": np.zeros(0)}
        if j is not None:
            cb, nb, rb = pontas[j]
            ac_b, pe_b = acesso_de(cb, rb)
            acesso, peso = np.concatenate([acesso, ac_b]), np.concatenate([peso, pe_b])
            d["b"] = nb
        d["acesso"], d["peso"] = acesso, peso
        decks.append(d)
        return len(decks) - 1

    def sai_na_direcao(linha, rumo):
        """A pista sai da ponta para dentro do viaduto (não volta para trás)."""
        alvo = linha[min(len(linha) - 1, 1)] if len(linha) > 2 else linha[-1]
        v = alvo - linha[0]
        n = np.hypot(*v)
        return n < 1e-6 or float(v @ rumo) / n > 0.3

    for k, fatia in enumerate(ndimage.find_objects(rot_z), start=1):
        f = (slice(max(fatia[0].start - 12, 0), fatia[0].stop + 12), slice(max(fatia[1].start - 12, 0), fatia[1].stop + 12))
        zona = rot_z[f] == k
        borda = perto_fora[f] & zona & (no_px[f] >= 0) & ~fora[f] & rodovia_eixo[f]
        rot_p, qtd_p = ndimage.label(borda, structure=np.ones((3, 3)))
        pontas = []
        for r in range(1, qtd_p + 1):
            py, px = np.nonzero(rot_p == r)
            nos = no_px[f][py, px]
            c = np.array([px.mean() + f[1].start, py.mean() + f[0].start])
            # Direção da pista: dos nós da rodovia logo antes da ponta até a ponta.
            j0, j1 = max(int(c[1]) - 10, 0), int(c[1]) + 11
            i0, i1 = max(int(c[0]) - 10, 0), int(c[0]) + 11
            vy, vx = np.nonzero(rodovia_eixo[j0:j1, i0:i1] & (no_px[j0:j1, i0:i1] >= 0) & ~perto_fora[j0:j1, i0:i1])
            if len(vy) < 3:
                continue
            rumo = c - np.array([vx.mean() + i0, vy.mean() + j0])
            n = np.hypot(*rumo)
            if n < 1e-6:
                continue
            # Pixels do eixo da rodovia dentro do viaduto encostados na ponta.
            enc = set()
            for no in nos:
                y, x = int(ys[no]), int(xs[no])
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if fora[y + dy, x + dx]:
                            enc.add((y + dy, x + dx))
            pontas.append((c, nos, rumo / n, enc))

        usadas = set()
        n_antes = len(decks)
        so_pontas = [(c, nos, r) for c, nos, r, _ in pontas]
        # 1. Pelo eixo desenhado: pontas ligadas pelo mesmo pedaço de eixo.
        grupos = {}
        for i, p in enumerate(pontas):
            for lab in {int(rot_fora[q]) for q in p[3]}:
                grupos.setdefault(lab, []).append(i)
        for lab, idx in sorted(grupos.items()):
            idx = [i for i in idx if i not in usadas]
            if len(idx) < 2:
                continue
            pys, pxs = np.nonzero(rot_fora[f] == lab)
            pixels = {(int(y) + f[0].start, int(x) + f[1].start) for y, x in zip(pys, pxs)}
            caminhos = {}
            candidatos = []
            for a_i in range(len(idx)):
                for b_i in range(a_i + 1, len(idx)):
                    i, j = idx[a_i], idx[b_i]
                    cam = _caminho_no_eixo(pixels, pontas[i][3], pontas[j][3])
                    if cam is None:
                        continue
                    linha = _linha_do_caminho(pontas[i][0], cam, pontas[j][0])
                    if not (sai_na_direcao(linha, pontas[i][2]) and sai_na_direcao(linha[::-1], pontas[j][2])):
                        continue
                    corda = pontas[j][0] - pontas[i][0]
                    dc = np.hypot(*corda)
                    alinhado = min(float(pontas[i][2] @ corda), float(pontas[j][2] @ -corda)) / max(dc, 1e-6)
                    caminhos[(i, j)] = linha
                    candidatos.append((comprimento(linha) * (2.0 - alinhado), i, j))
            feitos = []
            for i, j in _emparelhar(candidatos):
                usadas.update((i, j))
                feitos.append(novo_deck(caminhos[(i, j)], i, j, so_pontas))
            # Ramos: a ponta que sobra entra numa pista já feita neste pedaço de eixo.
            if feitos:
                for i in idx:
                    if i in usadas:
                        continue
                    linhas = [(kd, decks[kd]["linha"]) for kd in feitos]
                    # Pixels do eixo a menos de 1,5 px de uma pista feita.
                    pts = np.array([[x, y] for y, x in pixels], float)
                    alvo = {}
                    for kd, ln in linhas:
                        t, _, dist = projetar(pts, ln)
                        for q, tq, dq in zip(pts, t, dist):
                            if dq < 1.5 and -0.02 <= tq <= 1.02:
                                alvo[(int(q[1]), int(q[0]))] = (kd, float(np.clip(tq, 0.0, 1.0)))
                    cam = _caminho_no_eixo(pixels, pontas[i][3], set(alvo))
                    if cam is None or len(cam) < 2:
                        continue
                    linha = _linha_do_caminho(pontas[i][0], cam)
                    if not sai_na_direcao(linha, pontas[i][2]):
                        continue
                    usadas.add(i)
                    novo_deck(linha, i, None, so_pontas, pai=alvo[cam[-1]])

        # 2. As que sobram: pela direção em que cada pista entra, em linha reta.
        candidatos = []
        for i in range(len(pontas)):
            for j in range(i + 1, len(pontas)):
                if i in usadas or j in usadas:
                    continue
                d = pontas[j][0] - pontas[i][0]
                dist = np.hypot(*d)
                if dist < 2 or dist * mpp > DECK_RETO_MAX_M:
                    continue
                u = d / dist
                alinhado = min(float(pontas[i][2] @ u), float(pontas[j][2] @ -u))
                if alinhado > 0.6:
                    candidatos.append((dist * (2.0 - alinhado), i, j))
        for i, j in _emparelhar(candidatos):
            usadas.update((i, j))
            novo_deck(np.array([pontas[i][0], pontas[j][0]]), i, j, so_pontas)
        # 3. Pista que entra noutra sobre o viaduto sem o traço encostar: vira
        #    um ramo reto até o tabuleiro mais próximo à frente dela.
        da_zona = [kd for kd in range(n_antes, len(decks)) if decks[kd]["b"] is not None]
        for i, p in enumerate(pontas):
            if i in usadas or not da_zona:
                continue
            melhor = None
            for kd in da_zona:
                ln = decks[kd]["linha"]
                acum = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(ln, axis=0).T))])
                tt = np.linspace(0.0, acum[-1], max(int(acum[-1]) * 2, 2))
                q = np.column_stack([np.interp(tt, acum, ln[:, 0]), np.interp(tt, acum, ln[:, 1])])
                v = q - p[0]
                dist = np.hypot(v[:, 0], v[:, 1])
                frente = (v @ p[2]) > 0.5 * dist
                ok = np.nonzero(frente & (dist <= RAMO_MAX_PX) & (dist > 0.5))[0]
                if len(ok):
                    k = ok[np.argmin(dist[ok])]
                    if melhor is None or dist[k] < melhor[0]:
                        melhor = (dist[k], kd, float(tt[k] / acum[-1]), q[k])
            if melhor is not None:
                usadas.add(i)
                novo_deck(np.array([p[0], melhor[3]]), i, None, so_pontas, pai=(melhor[1], melhor[2]))
        for i, p in enumerate(pontas):
            if i not in usadas:
                SEM_PAR.append((p[0], {int(rot_fora[q]) for q in p[3]}))

    # Pedaços do eixo da rodovia dentro dos viadutos que nenhum tabuleiro usa
    # (um toco de 1 px que cortava a pista, ou uma pista que só passa perto
    # das muretas) voltam para o chão: a pista continua, sem buraco.
    usado = np.zeros(rot_fora.max() + 1, bool)
    for d in decks:
        ln = d["linha"]
        n = max(int(np.ceil(comprimento(ln))) * 2, 2)
        acum = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(ln, axis=0).T))])
        tt = np.linspace(0.0, acum[-1], n)
        for x, y in zip(np.interp(tt, acum, ln[:, 0]), np.interp(tt, acum, ln[:, 1])):
            y0, x0 = int(round(y)), int(round(x))
            v = rot_fora[max(y0 - 1, 0):y0 + 2, max(x0 - 1, 0):x0 + 2]
            usado[v[v > 0]] = True
    usado[0] = True
    sobra = ~usado[rot_fora] & fora
    if sobra.any():
        _, qtd_sobra = ndimage.label(sobra, structure=np.ones((3, 3)))
        DEVOLVIDOS.append(qtd_sobra)
        fora = fora & ~sobra
        grafo2 = grafo_vias(malha_vias, fora)
        no2 = -np.ones(fora.shape, np.int64)
        no2[grafo2[0], grafo2[1]] = np.arange(len(grafo2[0]))
        for d in decks:
            for chave in ("a", "b", "acesso"):
                if d[chave] is not None:
                    d[chave] = no2[ys[d[chave]], xs[d[chave]]]
        grafo = grafo2
    # Sobram para o relatório as pontas sem par que chegam a um pedaço de eixo
    # usado por outro tabuleiro (os de 1 a 3 px são a mesma ponta repetida).
    tam = np.bincount(rot_fora.ravel())
    SEM_PAR[:] = [c for c, labs in SEM_PAR if any(usado[l] and tam[l] > 3 for l in labs)]
    for d in decks:
        d["ca"], d["cb"] = d["linha"][0], d["linha"][-1]
    return grafo, fora, decks


# Pontas de rodovia que chegam a um viaduto e ficam sem tabuleiro (relatório).
SEM_PAR = []
# Pedaços do eixo da rodovia devolvidos ao chão (relatório).
DEVOLVIDOS = []


def vias_de_baixo(grafo, decks, mpp, forma, malha_vias, sem_atalho=frozenset()):
    """Liga, por baixo de cada tabuleiro, as duas pontas da via que o cruza
    (no desenho, o traço dela some sob a rodovia). Devolve os pixels novos.
    Pontas de rodovia e de alça não contam: uma alça que termina encostada
    no viaduto não passa por baixo dele.

    Quando do outro lado não há ponta solta (a via emenda ali noutra, como
    a avenida que vira estrada antiga logo depois do viaduto), a ponta que
    sobrou é ligada ao nó mais próximo de uma via do mesmo tipo do outro lado
    (um atalho). Devolve também os atalhos: a ponta (linha, coluna) e os
    pixels de cada um. As pontas em `sem_atalho` ficam sem atalho."""
    ys, xs, _, vizinhos = grafo
    _, tipo = eixo_vias(malha_vias)
    nomes = list(LARGURA_VIA)
    tipo_no = tipo[ys, xs]
    de_cima = np.isin(tipo_no, [nomes.index("rodovia"), nomes.index("ligacao")])
    grau = sum((j >= 0).astype(int) for j, _ in vizinhos)
    pos = np.stack([xs, ys], axis=1).astype(float)
    extra = np.zeros(forma, bool)

    def ligar(i, j):
        n = int(np.ceil(np.hypot(*(pos[i] - pos[j])))) + 1
        lx = np.round(np.linspace(xs[i], xs[j], n)).astype(int)
        ly = np.round(np.linspace(ys[i], ys[j], n)).astype(int)
        extra[ly, lx] = True
        return ly, lx

    geometria = []
    usados = set()
    for d in decks:
        t, lado, _ = projetar(pos, d["linha"])
        rodovia = np.zeros(len(ys), bool)
        rodovia[d["acesso"]] = True
        sob = (t > 0.05) & (t < 0.95) & (np.abs(lado) * mpp < 80.0) & ~rodovia & ~de_cima
        geometria.append((lado, sob))
        pontas = np.nonzero(sob & (grau <= 1))[0]
        de_um, do_outro = pontas[lado[pontas] > 0], pontas[lado[pontas] < 0]
        pares = sorted((np.hypot(*(pos[i] - pos[j])), i, j) for i in de_um for j in do_outro)
        neste = set()
        for dist, i, j in pares:
            if i in neste or j in neste or dist * mpp > 160.0:
                continue
            neste.update((i, j))
            ligar(i, j)
        usados |= neste

    # Pontas que ficaram sem par: o nó mais próximo da mesma via do outro lado,
    # desde que não se chegue a ele andando pelas vias (seria voltar para a
    # própria via e fechar um triângulo).
    caminho = np.zeros(forma, bool)
    caminho[ys, xs] = True
    caminho |= extra

    def passos_ate(i, limite):
        """Distância em pixels, andando pelo eixo, de i até cada pixel a menos de `limite`."""
        from collections import deque
        dist = {(int(ys[i]), int(xs[i])): 0}
        fila = deque(dist)
        while fila:
            y, x = fila.popleft()
            d0 = dist[(y, x)]
            if d0 >= limite:
                continue
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    q = (y + dy, x + dx)
                    if q not in dist and 0 <= q[0] < forma[0] and 0 <= q[1] < forma[1] and caminho[q]:
                        dist[q] = d0 + 1
                        fila.append(q)
        return dist

    atalhos = []
    for lado, sob in geometria:
        pontas = [i for i in np.nonzero(sob & (grau <= 1))[0] if i not in usados]
        for i in pontas:
            if i in usados or (int(ys[i]), int(xs[i])) in sem_atalho:
                continue
            alvo = np.nonzero(sob & (tipo_no == tipo_no[i]) & (np.sign(lado) == -np.sign(lado[i])))[0]
            if len(alvo) == 0 or lado[i] == 0:
                continue
            dist = np.hypot(*(pos[alvo] - pos[i]).T)
            perto = np.argsort(dist)
            perto = perto[dist[perto] * mpp <= 160.0]
            if len(perto) == 0:
                continue
            andando = passos_ate(i, int(3 * dist[perto[-1]]) + 10)
            for k in perto:
                j = int(alvo[k])
                if andando.get((int(ys[j]), int(xs[j])), np.inf) <= 3 * dist[k] + 10:
                    continue
                usados.update((i, j))
                atalhos.append({"ponta": (int(ys[i]), int(xs[i])), "pixels": ligar(i, j)})
                break
    return extra, atalhos


def ligar_tabuleiros(grafo, decks):
    """Liga no grafo as duas pontas de cada tabuleiro, com o comprimento dele:
    assim o perfil respeita a rampa máxima da rodovia também em cima do viaduto."""
    ys, xs, rampa, vizinhos = grafo
    n = len(ys)
    arestas = []

    def no_da_ponta(nos, c):
        return nos[np.argmin(np.hypot(xs[nos] - c[0], ys[nos] - c[1]))]

    for d in decks:
        a = no_da_ponta(d["a"], d["linha"][0])
        if d["b"] is not None:
            b = no_da_ponta(d["b"], d["linha"][-1])
            dist = comprimento(d["linha"])
            arestas += [(a, b, dist), (b, a, dist)]
        else:
            # Ramo: liga a ponta às duas pontas da pista em que ele entra.
            kp, tp = d["pai"]
            pai = decks[kp]
            comp_pai = comprimento(pai["linha"])
            for nos, c, frac in ((pai["a"], pai["linha"][0], tp), (pai["b"], pai["linha"][-1], 1.0 - tp)):
                b = no_da_ponta(nos, c)
                dist = comprimento(d["linha"]) + frac * comp_pai
                arestas += [(a, b, dist), (b, a, dist)]
    extras = []
    for a, b, dist in arestas:
        for j_arr, passo in extras:
            if j_arr[a] < 0:
                j_arr[a], passo[a] = b, dist
                break
        else:
            j_arr, passo = np.full(n, -1), np.ones(n)
            j_arr[a], passo[a] = b, dist
            extras.append((j_arr, passo))
    return ys, xs, rampa, vizinhos + extras


def marcar_baixo(grafo, decks, extra):
    """Guarda em cada tabuleiro os nós da via de baixo (os pixels ligados por
    vias_de_baixo) e a posição de cada um ao longo do tabuleiro."""
    ys, xs, _, _ = grafo
    no_extra = extra[ys, xs]
    pos = np.stack([xs, ys], axis=1).astype(float)
    for d in decks:
        t, _, lado = projetar(pos, d["linha"])
        sel = np.nonzero(no_extra & (t > 0.0) & (t < 1.0) & (lado < 3.0))[0]
        d["baixo"], d["t"] = sel, t[sel]


def trechos_de_baixo(grafo, decks, livre, mpp):
    """Para cada tabuleiro, a via de baixo dos dois lados dele, até
    ACESSO_VIADUTO_M de distância: é o trecho que desce em trincheira.
    `livre` marca os nós por onde se pode andar (nem rodovia nem alça)."""
    from collections import deque
    ys, xs, _, vizinhos = grafo
    for d in decks:
        if len(d["baixo"]) == 0:
            d["trecho"], d["peso_trecho"] = d["baixo"], np.ones(0)
            continue
        dist = {int(i): 0.0 for i in d["baixo"]}
        fila = deque(dist)
        while fila:
            i = fila.popleft()
            for j_arr, passo in vizinhos[:8]:
                j = int(j_arr[i])
                if j < 0 or not livre[j]:
                    continue
                nd = dist[i] + passo * mpp
                if nd <= ACESSO_VIADUTO_M and nd < dist.get(j, np.inf):
                    dist[j] = nd
                    fila.append(j)
        nos = np.array(list(dist), np.int64)
        d["trecho"] = nos
        d["peso_trecho"] = 1.0 - suave(np.array([dist[int(i)] for i in nos]) / ACESSO_VIADUTO_M)


def folga_viadutos(h, grafo, mpp, decks, ajuste=None):
    """Ajuste dos valores de partida do perfil para que cada tabuleiro passe
    ALTURA_LIVRE_M acima da via de baixo: a rodovia sobe em aterro (até
    SUBIDA_MAX_M) e a via de baixo desce um pouco (até DESCIDA_MAX_M)."""
    ajuste = np.zeros(len(grafo[0])) if ajuste is None else ajuste.copy()
    for _ in range(FOLGA_PASSES):
        perfil = perfil_vias(h, grafo, mpp, ajuste)
        pior = 0.0
        for d in decks:
            if len(d["baixo"]) == 0:
                continue
            falta = ALTURA_LIVRE_M - folga_deck(perfil, d, decks).min()
            if falta > 0.2:
                ajuste[d["acesso"]] = np.minimum(ajuste[d["acesso"]] + falta * 0.8 * d["peso"], SUBIDA_MAX_M)
                tr, pt = d["trecho"], d["peso_trecho"]
                ajuste[tr] = np.maximum(ajuste[tr] - falta * 0.4 * pt, -DESCIDA_MAX_M)
                pior = max(pior, falta)
        if pior <= 0.2:
            break
    return ajuste


def alturas_deck(perfil, d, decks):
    """Altura do topo do tabuleiro nas duas pontas. A ponta de um ramo tem a
    altura da pista em que ele entra, naquele ponto."""
    ha = float(perfil[d["a"]].mean())
    if d["b"] is not None:
        return ha, float(perfil[d["b"]].mean())
    kp, tp = d["pai"]
    pa, pb = alturas_deck(perfil, decks[kp], decks)
    return ha, pa + (pb - pa) * tp


def impor_folga(perfil, grafo, mpp, decks, passes=8):
    """Garante a folga dos viadutos no perfil já calculado: onde falta, a via
    de baixo ganha um teto e as pontas do tabuleiro um piso, metade da falta
    para cada lado (até SUBIDA_MAX_M de aterro e DESCIDA_MAX_M de trincheira
    no total). O teto e o piso se espalham pelas vias com a rampa máxima de
    cada uma, então o perfil continua respeitando as rampas."""
    _, _, rampa, vizinhos = grafo
    inicial = perfil.copy()
    for _ in range(passes):
        teto = np.full(len(perfil), np.inf)
        piso = np.full(len(perfil), -np.inf)
        pior = 0.0
        for d in decks:
            if len(d["baixo"]) == 0:
                continue
            falta = ALTURA_LIVRE_M - folga_deck(perfil, d, decks).min()
            if falta <= 0.05:
                continue
            pior = max(pior, falta)
            pontas = [d["a"]] + ([d["b"]] if d["b"] is not None else [])
            sobe_max = max(0.0, SUBIDA_MAX_M - max(float((perfil[n] - inicial[n]).max()) for n in pontas))
            sobe = min(falta * 0.5, sobe_max)
            desce = falta - sobe + 0.1
            for n in pontas:
                piso[n] = np.maximum(piso[n], perfil[n] + sobe + 0.1)
            b = d["baixo"]
            teto[b] = np.minimum(teto[b], np.maximum(perfil[b] - desce, inicial[b] - DESCIDA_MAX_M))
        if pior <= 0.05:
            break
        if np.isfinite(teto).any():
            perfil = np.minimum(perfil, _envelope_finito(teto, rampa, vizinhos, mpp))
        if np.isfinite(piso).any():
            perfil = np.maximum(perfil, -_envelope_finito(-piso, rampa, vizinhos, mpp))
    return perfil


def _envelope_finito(valores, rampa, vizinhos, mpp):
    """envelope() só a partir dos nós com valor finito (os outros ficam +inf
    até serem alcançados)."""
    import heapq
    melhor = valores.copy()
    fila = [(v, i) for i, v in enumerate(valores) if np.isfinite(v)]
    heapq.heapify(fila)
    feito = np.zeros(len(valores), bool)
    while fila:
        v, i = heapq.heappop(fila)
        if feito[i]:
            continue
        feito[i] = True
        for j_arr, passo in vizinhos:
            j = j_arr[i]
            if j < 0 or feito[j]:
                continue
            p = passo if np.isscalar(passo) else passo[i]
            nv = v + p * mpp * min(rampa[i], rampa[j])
            if nv < melhor[j]:
                melhor[j] = nv
                heapq.heappush(fila, (nv, j))
    return melhor


def folga_deck(perfil, d, decks):
    ha, hb = alturas_deck(perfil, d, decks)
    return ha + (hb - ha) * d["t"] - perfil[d["baixo"]]


def tabuleiros(perfil, decks):
    """Um tabuleiro reto por trecho da polilinha de cada viaduto, com a altura
    variando por igual ao longo dela."""
    lista = []
    for d in decks:
        ha, hb = alturas_deck(perfil, d, decks)
        ln = d["linha"]
        acum = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(ln, axis=0).T))])
        alt = ha + (hb - ha) * acum / acum[-1]
        pts = [[round(float(x), 2), round(float(y), 2), round(float(z), 2)] for (x, y), z in zip(ln, alt)]
        for p, q in zip(pts[:-1], pts[1:]):
            lista.append({"de": p, "ate": q})
    return lista


def ajustar_vias(h, malha_vias, mpp, terra, zonas, sem_atalho=frozenset()):
    """Ajusta o perfil das vias à rampa máxima e assenta o terreno sobre elas.

    Primeiro a paisagem inteira é deformada aos poucos na direção do perfil das
    vias (morros descem, vales sobem), para que o corte e o aterro que sobram
    sejam pequenos. Depois o terreno é assentado sobre o perfil final. Nos
    viadutos, a rodovia fica fora do terreno e ganha folga sobre a via de baixo.
    Devolve também os atalhos de vias_de_baixo (sem os de `sem_atalho`)."""
    grafo, fora, decks = preparar_viadutos(malha_vias, zonas, mpp)
    extra, atalhos = vias_de_baixo(grafo, decks, mpp, h.shape, malha_vias, sem_atalho)
    grafo2 = grafo_vias(malha_vias, fora, extra)
    # Os nós do primeiro grafo continuam nos mesmos pixels; renumera para o novo.
    ys0, xs0 = grafo[0], grafo[1]
    no_px = -np.ones(h.shape, np.int64)
    no_px[grafo2[0], grafo2[1]] = np.arange(len(grafo2[0]))
    for d in decks:
        for chave in ("a", "b", "acesso"):
            if d[chave] is not None:
                d[chave] = no_px[ys0[d[chave]], xs0[d[chave]]]
    grafo = ligar_tabuleiros(grafo2, decks)
    marcar_baixo(grafo, decks, extra)
    _, tipo = eixo_vias(malha_vias)
    nomes = list(LARGURA_VIA)
    tipo_no = tipo[grafo[0], grafo[1]]
    livre = (tipo_no != nomes.index("rodovia")) & (tipo_no != nomes.index("ligacao"))
    trechos_de_baixo(grafo, decks, livre, mpp)
    ys, xs, rampa, vizinhos = grafo
    ajuste = folga_viadutos(h, grafo, mpp, decks)
    for raio in DEFORMACAO_RAIOS_M:
        perfil = impor_folga(perfil_vias(h, grafo, mpp, ajuste), grafo, mpp, decks)
        dif = np.zeros(h.shape)
        peso = np.zeros(h.shape)
        dif[ys, xs] = perfil - h[ys, xs]
        peso[ys, xs] = 1.0
        sigma = raio / mpp
        campo = ndimage.gaussian_filter(dif, sigma) / (ndimage.gaussian_filter(peso, sigma) + 1e-4)
        alcance = suave(ndimage.gaussian_filter(peso, sigma) / (ndimage.gaussian_filter(peso, sigma).max() * 0.02))
        h = np.where(terra, h + campo * alcance, h)
    natural = h[ys, xs].copy()
    ajuste = folga_viadutos(h, grafo, mpp, decks, ajuste)
    perfil = impor_folga(perfil_vias(h, grafo, mpp, ajuste), grafo, mpp, decks)
    lista_tabuleiros = tabuleiros(perfil, decks)
    folgas = [(float(folga_deck(perfil, d, decks).min()), d["linha"]) for d in decks if len(d["baixo"])]
    # Pontas dos tabuleiros (nó do grafo → coluna, linha e altura), para as vias encaixarem nelas.
    pontas_deck = {}
    for d in decks:
        ha, hb = alturas_deck(perfil, d, decks)
        for nos, (x, y), z in ((d["a"], d["linha"][0], ha), (d["b"], d["linha"][-1], hb)):
            if nos is not None:
                for n in nos:
                    pontas_deck[int(n)] = (float(x), float(y), float(z))

    eixo = np.zeros(h.shape, bool)
    eixo[ys, xs] = True
    mapa_perfil = np.zeros(h.shape)
    mapa_perfil[ys, xs] = perfil
    dist, (iy, ix) = ndimage.distance_transform_edt(~eixo, return_indices=True)
    dist = dist * mpp
    alvo = mapa_perfil[iy, ix]
    diferenca = alvo - h
    largura = MEIA_PISTA_M + np.abs(diferenca) / TALUDE
    peso = 1 - suave((dist - MEIA_PISTA_M) / (largura - MEIA_PISTA_M + 1e-6))
    h = h + diferenca * peso
    corte_aterro = perfil - natural
    return h, grafo, corte_aterro, lista_tabuleiros, folgas, extra, atalhos, pontas_deck


def atalhos_sem_folga(folgas, atalhos, mpp):
    """Pontas dos atalhos a menos de ACESSO_VIADUTO_M de um tabuleiro sem a
    folga mínima: o atalho mudou o perfil da via de baixo dele."""
    pontas = set()
    for f, linha in folgas:
        if f >= ALTURA_LIVRE_M - 0.5:
            continue
        for a in atalhos:
            ly, lx = a["pixels"]
            _, _, dist = projetar(np.stack([lx, ly], axis=1).astype(float), linha)
            if (dist * mpp < ACESSO_VIADUTO_M).any():
                pontas.add(a["ponta"])
    return pontas


def rampas_finais(h, grafo, mpp):
    ys, xs, rampa, vizinhos = grafo
    hv = h[ys, xs]
    maior = np.zeros(len(ys))
    for j_arr, passo in vizinhos:
        ok = j_arr >= 0
        g = np.zeros(len(ys))
        p = passo if np.isscalar(passo) else passo[ok]
        g[ok] = np.abs(hv[j_arr[ok]] - hv[ok]) / (p * mpp)
        maior = np.maximum(maior, g)
    return maior


def relevo_longe_das_vias(h, reg, malha_vias, terra, mpp, rng):
    """Morros e espigões onde não há via, para a paisagem não ficar lisa demais."""
    todas = np.zeros(h.shape, bool)
    for m in malha_vias.values():
        todas |= m
    d_via = ndimage.distance_transform_edt(~todas) * mpp
    amp = sum(ndimage.gaussian_filter(reg[n].astype(float), 200.0 / mpp) * MORROS[n] for n in reg)
    crista = 1 - np.abs(ruido_fractal(h.shape, rng, [700, 300, 120], mpp)) * 2.0
    morros = np.clip(crista, 0, None) ** 1.5 * amp * suave((d_via - 40.0) / 300.0)
    h = np.where(terra, h + morros, h)
    # Nenhum pedaço de terra abaixo do mar.
    return np.where(terra, np.maximum(h, 1.0), h)


def superficies(h, faixa, terra, mpp):
    """Piso e cor de cada pixel. As vias saem do eixo (esqueleto) com a largura
    do seu tipo, para não herdarem a grossura do traço do desenho.

    As vias em si são malhas (vias.json); no mapa de cores fica só um
    acostamento de terra batida em volta delas, que a pista cobre."""
    dist, meia, tipo, _ = faixa
    nomes = list(LARGURA_VIA)
    # No mínimo 1 pixel para cada lado do eixo, para a via não ter falhas na diagonal.
    na_via = (dist <= np.maximum(meia, mpp * 1.01)) & terra

    pisos = np.full(h.shape, PISO_GRAMA, np.uint8)
    pisos[na_via] = np.array([PISO_VIA[n] for n in nomes], np.uint8)[tipo[na_via]]

    # Terreno: fundo do mar, praia, campo, mata mais escura no alto e rocha no íngreme.
    paradas = [(-25, (150, 140, 105)), (0, (200, 188, 140)), (2.5, (214, 200, 150)), (5, (120, 152, 78)),
               (80, (98, 138, 64)), (200, (88, 124, 60)), (360, (104, 120, 72))]
    xs_p = np.array([p[0] for p in paradas], float)
    cor = np.stack([np.interp(h, xs_p, [p[1][c] for p in paradas]) for c in range(3)], axis=2)
    rocha = suave((declividade(h, mpp) - 45.0) / 40.0)[..., None]
    cor = cor * (1 - rocha) + np.array((122, 116, 106)) * rocha
    acostamento = (1.0 - suave((dist - meia) / ACOSTAMENTO_M))[..., None] * terra[..., None]
    cor = cor * (1 - 0.8 * acostamento) + np.array(COR_ACOSTAMENTO) * 0.8 * acostamento
    rgba = np.dstack([np.clip(cor, 0, 255).astype(np.uint8), np.full(h.shape, 128, np.uint8)])
    return pisos, rgba


def tipo_dos_nos(malha_vias, grafo, forma, extra=None):
    """Tipo (índice em LARGURA_VIA) de cada nó do grafo: o da via desenhada
    mais próxima. Na via de baixo dos viadutos (extra), que no desenho some sob
    a rodovia, é o da via desenhada mais próxima que não seja a rodovia nem
    uma alça."""
    ys, xs, _, _ = grafo
    tipo_px = -np.ones(forma, np.int8)
    for i, n in enumerate(LARGURA_VIA):
        tipo_px[malha_vias[n]] = i
    _, (iy, ix) = ndimage.distance_transform_edt(tipo_px < 0, return_indices=True)
    tipo = tipo_px[iy[ys, xs], ix[ys, xs]]
    if extra is not None:
        de_baixo = extra[ys, xs]
        if de_baixo.any():
            sem_rodovia = tipo_px.copy()
            sem_rodovia[np.isin(sem_rodovia, [list(LARGURA_VIA).index("rodovia"), list(LARGURA_VIA).index("ligacao")])] = -1
            _, (by, bx) = ndimage.distance_transform_edt(sem_rodovia < 0, return_indices=True)
            tipo[de_baixo] = sem_rodovia[by[ys[de_baixo], xs[de_baixo]], bx[ys[de_baixo], xs[de_baixo]]]
    return tipo


def adjacencia_eixo(grafo):
    """Vizinhos de cada nó do eixo, sem as ligações dos tabuleiros e sem as
    diagonais que cortam um canto (num esqueleto de 8 vizinhos, um canto em L
    faz três pixels se tocarem e parecer um cruzamento)."""
    ys, xs, _, vizinhos = grafo
    n = len(ys)
    no_px = {(int(y), int(x)): i for i, (y, x) in enumerate(zip(ys, xs))}
    adj = [set() for _ in range(n)]
    passos = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    for (dy, dx), (j_arr, _) in zip(passos, vizinhos[:8]):
        for i in np.nonzero(j_arr >= 0)[0]:
            j = int(j_arr[i])
            if dy and dx and ((int(ys[i]) + dy, int(xs[i])) in no_px or (int(ys[i]), int(xs[i]) + dx) in no_px):
                continue
            adj[i].add(j)
            adj[j].add(int(i))
    return adj


def podar_galhos(adj, tamanho_max, protegidos=frozenset(), so=None):
    """Tira os galhos curtos do esqueleto: pontas soltas que chegam a um
    cruzamento em menos de tamanho_max pixels (sobras da grossura do traço).
    Um galho com nó `protegido` (a ponta de um viaduto) fica. Com `so`
    (máscara dos nós), só são podados os galhos feitos desses nós."""
    for _ in range(3):
        mudou = False
        for i in range(len(adj)):
            if len(adj[i]) != 1:
                continue
            caminho, ant, cur = [i], -1, i
            while len(adj[cur]) <= 2 and len(caminho) <= tamanho_max:
                prox = [j for j in adj[cur] if j != ant]
                if not prox:
                    break
                ant, cur = cur, prox[0]
                caminho.append(cur)
            if len(adj[cur]) >= 3 and len(caminho) <= tamanho_max:
                if any(a in protegidos for a in caminho[:-1]):
                    continue
                if so is not None and not all(so[a] for a in caminho[:-1]):
                    continue
                for a in caminho[:-1]:
                    for b in list(adj[a]):
                        adj[b].discard(a)
                    adj[a].clear()
                mudou = True
        if not mudou:
            break


def tirar_pedacos_soltos(adj, tamanho_max, protegidos=frozenset()):
    """Tira os pedaços de eixo soltos (sem ligação com nenhuma outra via) com
    até tamanho_max pixels: pixels perdidos do desenho, que viravam vias de
    poucos metros na praia, e sobras do vão entre duas pistas coladas. Um
    pedaço com nó `protegido` (a ponta de um viaduto) não está solto."""
    visto = np.zeros(len(adj), bool)
    for i in range(len(adj)):
        if visto[i] or not adj[i]:
            continue
        grupo, fila = [i], [i]
        visto[i] = True
        while fila:
            a = fila.pop()
            for b in adj[a]:
                if not visto[b]:
                    visto[b] = True
                    grupo.append(b)
                    fila.append(b)
        if len(grupo) <= tamanho_max and not any(a in protegidos for a in grupo):
            for a in grupo:
                adj[a].clear()


def cadeias(adj):
    """Percorre o eixo de nó em nó (pontas e cruzamentos) e devolve as cadeias
    de pixels entre eles; os anéis sem cruzamento saem fechados."""
    no = np.array([len(a) != 2 and len(a) > 0 for a in adj])
    usado = set()
    lista = []
    for u in np.nonzero(no)[0]:
        for v in adj[u]:
            if (u, v) in usado:
                continue
            cadeia, ant, cur = [int(u), v], int(u), v
            usado.update(((u, v), (v, u)))
            while not no[cur]:
                prox = [j for j in adj[cur] if j != ant][0]
                usado.update(((cur, prox), (prox, cur)))
                ant, cur = cur, prox
                cadeia.append(cur)
            lista.append(cadeia)
    for u in range(len(adj)):
        if no[u] or len(adj[u]) != 2 or any((u, v) in usado for v in adj[u]):
            continue
        cadeia, ant, cur = [u], -1, u
        while True:
            prox = [j for j in adj[cur] if j != ant and (cur, j) not in usado]
            if not prox:
                break
            usado.update(((cur, prox[0]), (prox[0], cur)))
            ant, cur = cur, prox[0]
            cadeia.append(cur)
            if cur == u:
                break
        lista.append(cadeia)
    return lista


def _adensar(xy, alt, passo):
    """A polilinha com pontos a cada `passo` pixels, no máximo (altura interpolada)."""
    if len(xy) < 2:
        return xy, alt
    acum = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
    if np.max(np.diff(acum)) <= passo:
        return xy, alt
    novos = np.unique(np.concatenate([acum, np.arange(0.0, acum[-1], passo)]))
    return (np.column_stack([np.interp(novos, acum, xy[:, 0]), np.interp(novos, acum, xy[:, 1])]),
            np.interp(novos, acum, alt))


def alisar_cadeia(v, sigma):
    """Média gaussiana ao longo da cadeia, com as pontas presas (é ali que as
    cadeias se encontram)."""
    if len(v) < 3 or sigma <= 0:
        return v.astype(float)
    liso = ndimage.gaussian_filter1d(v.astype(float), sigma, axis=0, mode="nearest")
    k = np.arange(len(v), dtype=float)
    preso = np.clip(np.minimum(k, k[::-1]) / (2.0 * sigma), 0.0, 1.0)
    preso = preso.reshape((-1,) + (1,) * (v.ndim - 1))
    return v * (1 - preso) + liso * preso


def simplificar(p, tol):
    """Douglas-Peucker em 3D (p em metros): tira os pontos que ficam a menos de
    tol da reta entre os vizinhos que sobram."""
    manter = np.zeros(len(p), bool)
    manter[[0, -1]] = True
    pilha = [(0, len(p) - 1)]
    while pilha:
        a, b = pilha.pop()
        if b <= a + 1:
            continue
        seg = p[b] - p[a]
        comp = np.linalg.norm(seg)
        rel = p[a + 1:b] - p[a]
        if comp < 1e-9:
            d = np.linalg.norm(rel, axis=1)
        else:
            d = np.linalg.norm(np.cross(rel, seg / comp), axis=1)
        k = int(np.argmax(d))
        if d[k] > tol:
            m = a + 1 + k
            manter[m] = True
            pilha += [(a, m), (m, b)]
    return manter


def _juntar_cruzamentos(adj, lista):
    """Junta os nós de cruzamento ligados por uma cadeia curta (até
    JUNTAR_CRUZAMENTO_PX): o esqueleto de dois traços grossos que se cruzam
    sai com dois ou três nós a alguns pixels um do outro, e as vias
    entortavam para chegar a cada um. Também tira os olhos (duas cadeias
    curtas entre os mesmos cruzamentos) e os laços curtos. Devolve as cadeias
    que ficam e o grupo de cada nó de cruzamento."""
    pai = {}

    def raiz(u):
        while pai.setdefault(u, u) != u:
            pai[u] = pai[pai[u]]
            u = pai[u]
        return u

    cruz = lambda u: len(adj[u]) >= 3  # noqa: E731
    curtas = set()
    for k, c in enumerate(lista):
        if len(c) - 1 <= JUNTAR_CRUZAMENTO_PX and c[0] != c[-1] and cruz(c[0]) and cruz(c[-1]):
            pai[raiz(c[0])] = raiz(c[-1])
            curtas.add(k)
    ficam = []
    for k, c in enumerate(lista):
        if k in curtas:
            continue
        if cruz(c[0]) and cruz(c[-1]) and raiz(c[0]) == raiz(c[-1]) and len(c) - 1 <= OLHO_MAX_PX:
            continue  # olho ou laço curto que volta ao mesmo cruzamento
        ficam.append(c)
    grupo = {u: raiz(u) for u in range(len(adj)) if len(adj[u]) >= 3}
    return ficam, grupo


def _reta_de_chegada(pts, centro=None, raio=0.0):
    """Ponto médio e direção (para longe do cruzamento) do trecho de chegada
    de uma via, ou None se ela for curta demais. O trecho começa fora da
    mancha do cruzamento (raio em volta do centro dos nós), onde o esqueleto
    do traço grosso já não entorta para as outras vias."""
    acum = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    r1 = min(CHEGADA_PX[1] + raio, acum[-1] * 0.6)
    sel = (acum >= CHEGADA_PX[0]) & (acum <= r1)
    if centro is not None:
        longe = np.hypot(*(pts - centro).T) >= raio + CHEGADA_PX[0]
        if (sel & longe).sum() >= 3:
            sel &= longe
    if sel.sum() < 3:
        return None
    q = pts[sel]
    m = q.mean(axis=0)
    _, _, vt = np.linalg.svd(q - m)
    d = vt[0]
    if np.dot(q[-1] - q[0], d) < 0:
        d = -d
    return q, m, d


def _ponto_do_cruzamento(pontas, centro, postos=None, raio=0.0):
    """Ponto de encontro das vias que chegam a um cruzamento.

    Só a via mais importante que chega a ele (menor posto em HIERARQUIA)
    decide o ponto: se ela atravessa o cruzamento (duas chegadas quase em
    linha), o ponto fica sobre a reta dela, onde as outras vias a cruzam, e
    ela segue sem dobra; senão, é o mais perto das retas de chegada dela
    (mínimos quadrados). As vias menores se dobram para chegar ao ponto.
    Tudo puxado de leve para o centro dos nós; se cair longe dele, fica o
    centro."""
    retas = [_reta_de_chegada(p, centro, raio) for p in pontas]
    postos = postos if postos is not None else [0] * len(pontas)
    validas = [(r, k) for r, k in zip(retas, postos) if r is not None]
    if not validas:
        return centro

    def minimos_quadrados(lst, peso_centro=0.15):
        A = np.eye(2) * peso_centro * max(len(lst), 1)
        b = A @ centro
        for _, m, d in lst:
            M = np.eye(2) - np.outer(d, d)
            A += M
            b += M @ m
        return np.linalg.solve(A, b)

    topo = min(k for _, k in validas)
    principais = [r for r, k in validas if k == topo]
    p = minimos_quadrados([r for r, _ in validas])
    reta = None  # reta da via principal que atravessa o cruzamento
    if len(principais) == 2:
        (q1, _, d1), (q2, _, d2) = principais
        # Chegadas opostas (direções para longe do cruzamento quase contrárias).
        if np.degrees(np.arccos(np.clip(-np.dot(d1, d2), -1.0, 1.0))) <= RETA_CONTINUA_MAX_GRAUS:
            q = np.vstack([q1, q2])
            m = q.mean(axis=0)
            _, _, vt = np.linalg.svd(q - m)
            d = vt[0]
            reta = (m, d)
            p = m + d * np.dot(p - m, d)
        else:
            p = minimos_quadrados(principais)
    elif len(principais) >= 3:
        p = minimos_quadrados(principais)
    limite = DESVIO_CRUZAMENTO_MAX_PX + raio
    if np.hypot(*(p - centro)) <= limite:
        return p
    if reta is not None:
        # Longe demais: o ponto da reta principal mais perto do centro, para
        # ela continuar sem dobra.
        m, d = reta
        q = m + d * np.dot(centro - m, d)
        if np.hypot(*(q - centro)) <= limite:
            return q
    return centro


def tracado_vias(h, malha_vias, grafo, mpp, de_baixo=None, pontas_deck=None):
    """Eixo de cada via como polilinha suave, com a altura do perfil em cada
    ponto, para a Godot montar as vias como malhas (vias.json).

    O esqueleto vira cadeias de pixels entre cruzamentos e pontas. Os nós de
    um mesmo cruzamento são juntados num ponto só, onde as retas de chegada
    das vias se encontram, e cada via chega reta a ele (o trecho dela dentro
    do traço grosso do cruzamento é trocado por uma reta). Cada cadeia é
    cortada onde muda o tipo da via, alisada e simplificada. Em cada ponta
    fica o raio do cruzamento (0 numa ponta solta ou numa troca de tipo), até
    onde as faixas e o meio-fio são cortados. A via que chega a um viaduto
    termina exatamente na ponta do tabuleiro (`pontas_deck`: nó → coluna,
    linha e altura da ponta), para não sobrar vão entre os dois."""
    ys, xs, _, _ = grafo
    nomes = list(LARGURA_VIA)
    pontas_deck = pontas_deck or {}
    protegidos = frozenset(pontas_deck)
    tipo_no = tipo_dos_nos(malha_vias, grafo, h.shape, de_baixo)
    adj = adjacencia_eixo(grafo)
    podar_galhos(adj, GALHO_MAX_PX, protegidos)
    # Rodovia e alça não têm toco sem saída: os galhos delas podem ser maiores.
    de_cima = np.isin(tipo_no, [nomes.index("rodovia"), nomes.index("ligacao")])
    podar_galhos(adj, GALHO_RODOVIA_MAX_PX, protegidos, de_cima)
    tirar_pedacos_soltos(adj, PEDACO_SOLTO_MAX_PX, protegidos)
    lista, grupo = _juntar_cruzamentos(adj, cadeias(adj))

    # Ponto e altura de cada cruzamento.
    chegam, postos = {}, {}
    for c in lista:
        for ponta in (0, -1):
            u = c[ponta]
            if u in grupo:
                pts = np.stack([xs[c], ys[c]], axis=1).astype(float)
                ordem = c if ponta == 0 else c[::-1]
                perto = tipo_no[ordem[: int(CHEGADA_PX[1]) + 1]]
                perto = perto[perto >= 0]
                tipo = int(np.bincount(perto).argmax()) if len(perto) else nomes.index("rua")
                chegam.setdefault(grupo[u], []).append(pts if ponta == 0 else pts[::-1])
                postos.setdefault(grupo[u], []).append(HIERARQUIA[nomes[tipo]])
    membros = {}
    for u, g in grupo.items():
        membros.setdefault(g, []).append(u)
    ponto, altura = {}, {}
    for g, lst in chegam.items():
        nos = np.array(membros[g])
        centro = np.array([xs[nos].mean(), ys[nos].mean()], float)
        raio_nos = float(np.hypot(xs[nos] - centro[0], ys[nos] - centro[1]).max())
        ponto[g] = _ponto_do_cruzamento(lst, centro, postos[g], raio_nos)
        altura[g] = float(h[ys[nos], xs[nos]].mean())

    # Cruzamentos que caem no mesmo lugar (dois Ts, um de cada lado da via
    # principal, vão para o mesmo ponto da reta dela) viram um só, com uma
    # altura só: cada um tinha a sua, e as vias chegavam com um degrau entre si.
    ids = list(ponto)
    pai_g = {g: g for g in ids}

    def raiz_g(g):
        while pai_g[g] != g:
            pai_g[g] = pai_g[pai_g[g]]
            g = pai_g[g]
        return g

    if ids:
        pts_g = np.array([ponto[g] for g in ids])
        arvore = cKDTree(pts_g)
        for i, j in arvore.query_pairs(MESMO_CRUZAMENTO_PX):
            pai_g[raiz_g(ids[i])] = raiz_g(ids[j])
        juntos = {}
        for g in ids:
            juntos.setdefault(raiz_g(g), []).append(g)
        for lst_g in juntos.values():
            if len(lst_g) < 2:
                continue
            peso = np.array([len(membros[g]) for g in lst_g], float)
            p_m = (np.array([ponto[g] for g in lst_g]) * peso[:, None]).sum(axis=0) / peso.sum()
            a_m = float((np.array([altura[g] for g in lst_g]) * peso).sum() / peso.sum())
            for g in lst_g:
                ponto[g], altura[g] = p_m, a_m
        # As cadeias passam a apontar para o grupo que ficou.
        for u in list(grupo):
            grupo[u] = raiz_g(grupo[u])
        for g in ids:
            if raiz_g(g) != g:
                ponto.pop(g, None)
                altura.pop(g, None)

    # Dois cruzamentos ligados por uma via curta não podem ter mais desnível
    # do que a rampa da via permite no trecho entre eles (fora dos dois
    # raios e das transições): as alturas se aproximam, metade para cada lado,
    # até caber. Sem isso, a via entre os dois virava uma rampa íngreme.
    ligacoes = []
    for c in lista:
        ga, gb = grupo.get(c[0]), grupo.get(c[-1])
        if ga is None or gb is None or ga == gb or ga not in altura or gb not in altura:
            continue
        comp = len(c) * mpp
        livre = comp - 2 * NIVELAR_RAIO_M
        if livre > 2 * PLANO_TRANSICAO_M + 40.0:
            continue
        t = tipo_no[c]
        t = t[t >= 0]
        nome_t = nomes[int(np.bincount(t).argmax())] if len(t) else "rua"
        ligacoes.append((ga, gb, max(livre, 2.0) * RAMPA_MAX[nome_t] * NIVELAR_FOLGA))
    for _ in range(60):
        mexeu = False
        for ga, gb, limite in ligacoes:
            dz = altura[ga] - altura[gb]
            if abs(dz) > limite + 0.01:
                corr = (abs(dz) - limite) / 2.0 * np.sign(dz)
                altura[ga] -= corr
                altura[gb] += corr
                mexeu = True
        if not mexeu:
            break

    def refazer_ponta(xy, alt, tp, g):
        """Troca o trecho da via dentro do cruzamento g (o começo de xy) por
        uma reta até o ponto dele."""
        p = ponto[g]
        nos = np.array(membros.get(g, []), int)
        # O nó da própria cadeia pode ser de um cruzamento que foi juntado a g.
        longe = max(np.hypot(xs[nos] - p[0], ys[nos] - p[1]).max() if len(nos) else 0.0,
                    float(np.hypot(*(xy[0] - p))))
        alcance = longe + APARAR_CRUZAMENTO_PX
        dentro = np.hypot(xy[:, 0] - p[0], xy[:, 1] - p[1]) < alcance
        k = 0
        while k < len(xy) - 1 and dentro[k]:
            k += 1
        return (np.vstack([p, xy[k:]]), np.concatenate([[altura[g]], alt[k:]]),
                np.concatenate([[tp[k]], tp[k:]]))

    # Cada cadeia como pontos (com altura e tipo), com as pontas refeitas nos cruzamentos.
    pedacos = []
    for c in lista:
        xy = np.stack([xs[c], ys[c]], axis=1).astype(float)
        alt = h[ys[c], xs[c]].astype(float)
        tp = tipo_no[c].astype(int)
        g_ini = grupo.get(c[0]) if c[0] != c[-1] else None
        g_fim = grupo.get(c[-1]) if c[0] != c[-1] else None
        if g_ini is not None and len(xy) > 2:
            xy, alt, tp = refazer_ponta(xy, alt, tp, g_ini)
        if g_fim is not None and len(xy) > 2:
            xy, alt, tp = (v[::-1] for v in refazer_ponta(xy[::-1], alt[::-1], tp[::-1], g_fim))
        elif g_fim is not None:
            xy = np.vstack([xy[:-1], ponto[g_fim]])

        # Tipo da cadeia, trecho a trecho: filtro de maioria e trechos curtos absorvidos.
        t = tp
        if len(t) >= TROCA_TIPO_MIN_PX:
            votos = np.stack([ndimage.uniform_filter1d((t == k).astype(float), TROCA_TIPO_MIN_PX, mode="nearest")
                              for k in range(len(nomes))])
            t = np.argmax(votos, axis=0)
        cortes = [0] + [i for i in range(1, len(t)) if t[i] != t[i - 1]] + [len(t)]
        trechos = [[cortes[k], cortes[k + 1], int(t[cortes[k]])] for k in range(len(cortes) - 1)]
        k = 0
        while len(trechos) > 1 and k < len(trechos):
            a, b, _ = trechos[k]
            if b - a < TROCA_TIPO_MIN_PX:
                viz = k - 1 if k > 0 else k + 1
                lo, hi = min(trechos[viz][0], a), max(trechos[viz][1], b)
                trechos[viz][0], trechos[viz][1] = lo, hi
                del trechos[k]
                k = 0
                continue
            k += 1
        fechada = c[0] == c[-1] and len(c) > 3
        for k, (a, b, tipo) in enumerate(trechos):
            # Os trechos dividem o ponto da troca, para ficarem emendados.
            ini, fim = (a - 1 if k > 0 else a), b
            gi = g_ini if k == 0 and not fechada else None
            gf = g_fim if k == len(trechos) - 1 and not fechada else None
            ni = c[0] if k == 0 and not fechada else None
            nf = c[-1] if k == len(trechos) - 1 and not fechada else None
            pedacos.append((xy[ini:fim].copy(), alt[ini:fim].copy(), tipo, gi, gf, ni, nf))

    # Raio de cada cruzamento: meia largura da via mais larga que chega a ele, mais uma sobra.
    raio = {}
    for _, _, tipo, gi, gf, _, _ in pedacos:
        for g in (gi, gf):
            if g is not None:
                raio[g] = max(raio.get(g, 0.0), LARGURA_VIA[nomes[tipo]] / 2.0 + SOBRA_CRUZAMENTO_M)
    # Só é cruzamento onde chegam três vias ou mais (dois pedaços são a mesma via seguindo).
    vias_no = {}
    for _, _, _, gi, gf, _, _ in pedacos:
        for g in (gi, gf):
            if g is not None:
                vias_no[g] = vias_no.get(g, 0) + 1

    # Plano de cada cruzamento: a altura do ponto e a rampa da via principal
    # (a de menor posto em HIERARQUIA), sem inclinação para os lados dela. A
    # placa do cruzamento e o trecho das vias dentro dele ficam nesse plano,
    # para não haver degrau entre uma via e outra.
    planos = {}
    for g in raio:
        if vias_no.get(g, 0) < 3:
            continue
        chegadas = [(xy0, alt0, tipo, ponta) for xy0, alt0, tipo, gi, gf, _, _ in pedacos
                    for ponta, gg in ((0, gi), (-1, gf)) if gg == g and len(xy0) >= 2]
        if not chegadas:
            continue
        topo = min(HIERARQUIA[nomes[t]] for _, _, t, _ in chegadas)
        c = np.asarray(ponto[g], float)
        A, b = [], []
        for xy0, alt0, tipo, ponta in chegadas:
            if HIERARQUIA[nomes[tipo]] != topo:
                continue
            q, z = (xy0, alt0) if ponta == 0 else (xy0[::-1], alt0[::-1])
            # Amostras a cada 3 m ao longo da via, da borda do cruzamento até
            # PLANO_AMOSTRA_M além (o trecho junto ao ponto é uma reta só).
            acum = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]) * mpp
            for sm in np.arange(raio[g] + 2.0, raio[g] + PLANO_AMOSTRA_M, 3.0):
                if sm > acum[-1]:
                    break
                x, y = np.interp(sm, acum, q[:, 0]), np.interp(sm, acum, q[:, 1])
                A.append([(x - c[0]) * mpp, (y - c[1]) * mpp])
                b.append(float(np.interp(sm, acum, z)) - altura[g])
        grad = np.zeros(2)
        if len(A) >= 1:
            A, b = np.array(A), np.array(b)
            _, sv, vt = np.linalg.svd(A, full_matrices=False)
            if len(sv) < 2 or sv[1] < 0.3 * sv[0]:
                # A via principal passa reta (ou chega por um lado só): a
                # rampa fica só ao longo dela, sem inclinar para os lados.
                d = vt[0]
                s_ = A @ d
                grad = d * float(s_ @ b / max(s_ @ s_, 1e-6))
            else:
                grad = np.linalg.lstsq(A, b, rcond=None)[0]
            n = np.hypot(*grad)
            nome_topo = next(n_ for n_, k_ in HIERARQUIA.items() if k_ == topo)
            teto_rampa = min(PLANO_RAMPA_MAX, RAMPA_MAX[nome_topo])
            if n > teto_rampa:
                grad *= teto_rampa / n
        planos[g] = (c, altura[g], grad)

    def no_plano(xy, alt, gs):
        """Põe o eixo no plano do cruzamento de cada ponta (gs) dentro do raio
        dele e passa aos poucos para o perfil próprio até PLANO_TRANSICAO_M
        além. Numa via curta entre dois cruzamentos, dentro do raio de um vale
        só o plano dele, e entre os dois os pesos são divididos."""
        alvos, pesos, dentro = [], [], []
        for g in gs:
            c, z0, grad = planos[g]
            rel = (xy - c) * mpp
            d = np.hypot(rel[:, 0], rel[:, 1])
            alvos.append(z0 + rel @ grad)
            pesos.append(1.0 - suave((d - raio[g]) / PLANO_TRANSICAO_M))
            dentro.append(d - raio[g])
        alvos, pesos, dentro = np.array(alvos), np.array(pesos), np.array(dentro)
        soma = pesos.sum(axis=0)
        escala = np.maximum(soma, 1.0)
        z = alt * (1 - np.minimum(soma, 1.0)) + (pesos * alvos).sum(axis=0) / escala
        # Dentro do raio de um cruzamento, só o plano dele (o mais fundo, se dois).
        mais = np.argmin(dentro, axis=0)
        no_raio = dentro[mais, np.arange(len(alt))] <= 0.0
        z[no_raio] = alvos[mais, np.arange(len(alt))][no_raio]
        return z

    def limitar_rampa_no_plano(xy, alt, gs, rampa):
        """Na saída dos cruzamentos, a via não sobe nem desce mais que a rampa
        máxima do tipo: a partir do trecho que ficou no plano (dentro do raio),
        cada ponto fica a no máximo `rampa` × distância do anterior, numa
        varredura para fora de cada ponta. Sem isso, a passagem do plano para o
        perfil ficava íngreme. Entre dois cruzamentos perto, com muito
        desnível, a segunda varredura prevalece."""
        acum = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]) * mpp
        z = alt.copy()
        fixos = {}
        for g in gs:
            c = planos[g][0]
            fixos[g] = np.hypot(xy[:, 0] - c[0], xy[:, 1] - c[1]) * mpp <= raio[g]
        qualquer_fixo = np.any(list(fixos.values()), axis=0)
        for g in gs:
            fixo = fixos[g]
            if not fixo.any():
                continue
            idx = np.nonzero(fixo)[0]
            # Varre do trecho fixo para o lado de fora (o cruzamento está numa ponta).
            if idx[0] == 0:
                ordem = range(idx[-1] + 1, len(z))
                passo = -1
            else:
                ordem = range(idx[0] - 1, -1, -1)
                passo = 1
            for i in ordem:
                if qualquer_fixo[i]:
                    break  # chegou ao trecho fixo do outro cruzamento
                j = i + passo
                lim = rampa * abs(acum[i] - acum[j])
                novo = np.clip(z[i], z[j] - lim, z[j] + lim)
                if novo == z[i] and abs(acum[i] - acum[idx[-1] if passo == -1 else idx[0]]) > PLANO_TRANSICAO_M:
                    break  # já está dentro da rampa, longe do cruzamento
                z[i] = novo
        return z

    vias_json = []
    for xy0, alt0, tipo, gi, gf, ni, nf in pedacos:
        if len(xy0) < 2:
            continue
        # Encaixa na ponta do viaduto.
        for n, i, g in ((ni, 0, gi), (nf, -1, gf)):
            if n is not None and g is None and n in pontas_deck:
                x, y, z = pontas_deck[n]
                xy0[i] = (x, y)
                alt0[i] = z
        nome = nomes[tipo]
        # Pontos a cada pixel, no máximo: perto do cruzamento a via é uma reta
        # só até o ponto dele, e sem pontos no meio não daria para pô-la no
        # plano do cruzamento e depois voltar ao perfil.
        xy0, alt0 = _adensar(xy0, alt0, 1.0)
        sigma = ALISAR_TRACADO_PX.get(nome, 2.0)
        xy = alisar_cadeia(xy0, sigma)
        alt = alisar_cadeia(alt0, ALISAR_ALTURA_PX)
        gs = [g for g in dict.fromkeys((gi, gf)) if g in planos]
        if gs:
            alt = no_plano(xy, alt, gs)
            alt = limitar_rampa_no_plano(xy, alt, gs, RAMPA_MAX[nome])
        p_m = np.column_stack([xy * mpp, alt])
        # Na altura a tolerância é menor: 12 cm de erro numa janela de poucos
        # metros viram vários por cento de rampa (a pista de um cruzamento
        # passa do plano para o perfil em poucos metros).
        manter = simplificar(p_m * np.array([1.0, 1.0, TOL_TRACADO_M / TOL_ALTURA_M]), TOL_TRACADO_M)
        pts = [[round(float(x), 2), round(float(y), 2), round(float(z), 2)]
               for (x, y), z, m in zip(xy, alt, manter) if m]
        r_ini = raio[gi] if gi is not None and vias_no[gi] >= 3 else 0.0
        r_fim = raio[gf] if gf is not None and vias_no[gf] >= 3 else 0.0
        comp = float(np.sum(np.linalg.norm(np.diff(p_m[:, :2], axis=0), axis=1)))
        if comp < 1.0:
            continue
        def plano_json(g):
            if g not in planos or (raio.get(g, 0.0) <= 0.0) or vias_no.get(g, 0) < 3:
                return None
            c, z0, grad = planos[g]
            return [round(float(c[0]), 2), round(float(c[1]), 2), round(float(z0), 3),
                    round(float(grad[0]), 5), round(float(grad[1]), 5)]
        vias_json.append({"tipo": nome, "cruzamento": [round(r_ini, 1), round(r_fim, 1)],
                          "planos": [plano_json(gi), plano_json(gf)], "pontos": pts})
    return vias_json


def faixa_das_vias(lista_vias, forma, mpp):
    """Distância (m) de cada pixel ao eixo mais próximo, a meia largura da via
    desse eixo, o tipo dela e a altura da pista nele. O eixo é o das polilinhas
    de vias.json (o mesmo das malhas na Godot), riscado nas imagens do relevo;
    nos cruzamentos vale a via mais larga."""
    nomes = list(LARGURA_VIA)
    eixo = -np.ones(forma, np.int8)
    alt = np.zeros(forma)
    for v in sorted(lista_vias, key=lambda v: LARGURA_VIA[v["tipo"]]):
        p = np.array(v["pontos"], float)
        acum = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))])
        tt = np.linspace(0.0, acum[-1], max(int(acum[-1] * 3), 2))
        x = np.round(np.interp(tt, acum, p[:, 0])).astype(int)
        y = np.round(np.interp(tt, acum, p[:, 1])).astype(int)
        z = np.interp(tt, acum, p[:, 2])
        ok = (x >= 0) & (x < forma[1]) & (y >= 0) & (y < forma[0])
        eixo[y[ok], x[ok]] = nomes.index(v["tipo"])
        alt[y[ok], x[ok]] = z[ok]
    dist, (ey, ex) = ndimage.distance_transform_edt(eixo < 0, return_indices=True)
    meia = np.array([LARGURA_VIA[n] / 2.0 for n in LARGURA_VIA])[eixo[ey, ex]]
    return dist * mpp, meia, eixo[ey, ex], alt[ey, ex]


def rebaixar_sob_vias(h, faixa, terra):
    """Abaixa o terreno sob as vias (que são malhas na Godot), para o relevo,
    que só tem um vértice a cada 4,5 m, não furar a pista entre um vértice e
    outro. A borda da pista fica um pouco acima do terreno, como um acostamento."""
    dist, meia, _, alt = faixa
    peso = 1.0 - suave((dist - meia) / ABAIXO_DAS_VIAS_TRANSICAO_M)
    # Sob a via o relevo é uma escada (cada pixel tem a altura do ponto do eixo
    # mais próximo, e na rampa ela muda de um pixel para o outro), e a pista
    # passa entre os degraus: cada pixel desce até o menor vizinho. E nunca
    # fica acima da própria pista (nos cruzamentos ela foi endireitada e pode
    # passar fora do esqueleto de onde o relevo saiu).
    baixo = np.minimum(ndimage.minimum_filter(h, size=3), ndimage.minimum_filter(alt, size=3)) - ABAIXO_DAS_VIAS_M
    return np.where(terra, h * (1 - peso) + np.minimum(h, baixo) * peso, h)


def assentar_sob_tabuleiros(h, lista_tabuleiros, mpp, faixa):
    """Abaixa o terreno sob os viadutos: onde o tabuleiro passa num morro, o
    terreno não pode ficar acima dele. Sob o tabuleiro (meia largura mais o
    acostamento) o terreno fica até ABAIXO_DAS_VIAS_M abaixo do topo, e além
    disso sobe em talude (corte). O chão das outras vias (`faixa`) não muda,
    para nenhuma pista ficar no ar, salvo sob a pista do próprio tabuleiro."""
    meia = LARGURA_VIA["rodovia"] / 2.0 + ACOSTAMENTO_M
    dist_via, meia_via, _, _ = faixa
    livre = dist_via > meia_via + ACOSTAMENTO_M
    h = h.copy()
    for t in lista_tabuleiros:
        a = np.array(t["de"], float)
        b = np.array(t["ate"], float)
        alcance = (meia + 40.0) / mpp
        x0, x1 = int(max(min(a[0], b[0]) - alcance, 0)), int(min(max(a[0], b[0]) + alcance, h.shape[1] - 1)) + 1
        y0, y1 = int(max(min(a[1], b[1]) - alcance, 0)), int(min(max(a[1], b[1]) + alcance, h.shape[0] - 1)) + 1
        gy, gx = np.mgrid[y0:y1, x0:x1]
        seg = b[:2] - a[:2]
        u = np.clip(((gx - a[0]) * seg[0] + (gy - a[1]) * seg[1]) / max(seg @ seg, 1e-9), 0.0, 1.0)
        dist = np.hypot(gx - (a[0] + u * seg[0]), gy - (a[1] + u * seg[1])) * mpp
        topo = a[2] + u * (b[2] - a[2])
        teto = topo - ABAIXO_DAS_VIAS_M + np.maximum(dist - meia, 0.0) * TALUDE
        janela = h[y0:y1, x0:x1]
        # Sob a própria pista do tabuleiro o terreno sempre desce: uma alça
        # que chega encostada nele não pode deixar o chão acima do viaduto.
        pode = livre[y0:y1, x0:x1] | (dist <= LARGURA_VIA["rodovia"] / 2.0)
        h[y0:y1, x0:x1] = np.where(pode, np.minimum(janela, teto), janela)
    return h


def declividade(h, mpp):
    gy, gx = np.gradient(h, mpp)
    return np.hypot(gx, gy) * 100.0  # em %


def previa(h, malha_vias, terra, mpp, caminho):
    alt = np.clip(h, -40, 700)
    # Cores hipsométricas.
    paradas = [(-40, (70, 130, 190)), (0, (150, 200, 235)), (1, (205, 220, 165)), (25, (150, 190, 115)),
               (75, (120, 165, 95)), (150, (175, 185, 115)), (250, (205, 185, 130)), (350, (170, 130, 90)),
               (450, (140, 100, 75)), (700, (235, 230, 225))]
    xs = np.array([p[0] for p in paradas], float)
    cor = np.stack([np.interp(alt, xs, [p[1][c] for p in paradas]) for c in range(3)], axis=2)
    # Sombreado.
    gy, gx = np.gradient(h, mpp)
    az, el = np.radians(315), np.radians(40)
    inc = np.arctan(np.hypot(gx, gy) * 1.6)
    asp = np.arctan2(-gx, gy)
    sombra = np.sin(el) * np.cos(inc) + np.cos(el) * np.sin(inc) * np.cos(az - asp)
    sombra = np.clip(sombra, 0, 1)
    cor = cor * (0.55 + 0.6 * sombra[..., None])
    cor[~terra] = np.stack([np.interp(alt, xs, [p[1][c] for p in paradas]) for c in range(3)], axis=2)[~terra]
    # Curvas de nível a cada 50 m.
    nivel = np.floor(np.maximum(h, 0) / 50.0)
    curva = (np.abs(np.diff(nivel, axis=0, prepend=nivel[:1])) + np.abs(np.diff(nivel, axis=1, prepend=nivel[:, :1]))) > 0
    curva &= terra
    cor[curva] = cor[curva] * 0.6
    # Vias por cima, finas.
    for nome in ["terra", "paralelepipedo", "rua", "avenida", "estrada_antiga", "rodovia"]:
        m = malha_vias[nome]
        c = np.array(CORES_VIA[nome] if nome != "rua" else (245, 245, 245))
        cor[m] = cor[m] * 0.25 + c * 0.75
    img = Image.fromarray(np.clip(cor, 0, 255).astype(np.uint8))
    img = img.resize((img.width // FATOR, img.height // FATOR), Image.LANCZOS)
    legenda_previa(img, mpp * FATOR)
    img.save(caminho, optimize=True)


def legenda_previa(img, mpp):
    d = ImageDraw.Draw(img)
    f = lambda n: ImageFont.truetype(FONTE, n)  # noqa: E731
    d.text((40, 40), "Island Heat — relevo da ilha", font=f(24), fill=(20, 20, 20), anchor="lm",
           stroke_width=3, stroke_fill="white")
    x0, y0 = 1300, 648
    d.rounded_rectangle((x0, y0, x0 + 226, y0 + 356), radius=10, fill="white", outline=(40, 40, 40), width=2)
    d.text((x0 + 14, y0 + 20), "Altitude", font=f(17), fill=(20, 20, 20), anchor="lm")
    faixas = [(350, (170, 130, 90)), (250, (205, 185, 130)), (150, (175, 185, 115)),
              (75, (120, 165, 95)), (25, (150, 190, 115)), (1, (205, 220, 165))]
    y = y0 + 50
    for alt, c in faixas:
        d.rectangle((x0 + 14, y - 9, x0 + 44, y + 9), fill=c, outline=(60, 60, 60))
        d.text((x0 + 56, y), f"{alt} m", font=f(14), fill=(20, 20, 20), anchor="lm")
        y += 30
    d.text((x0 + 14, y + 4), "Curvas a cada 50 m", font=f(12), fill=(70, 70, 70), anchor="lm")
    y += 32
    km = 1000.0 / mpp
    d.line((x0 + 14, y, x0 + 14 + km, y), fill=(20, 20, 20), width=4)
    d.text((x0 + 14 + km / 2, y + 16), "1 km", font=f(13), fill=(20, 20, 20), anchor="mm")
    y += 44
    for nome, cor in [("Rodovia", CORES_VIA["rodovia"]), ("Estrada antiga", CORES_VIA["estrada_antiga"])]:
        d.line((x0 + 14, y, x0 + 44, y), fill=cor, width=4)
        d.text((x0 + 56, y), nome, font=f(13), fill=(20, 20, 20), anchor="lm")
        y += 26


def main() -> None:
    rng = np.random.default_rng(SEMENTE)
    mpp = METROS_POR_PIXEL_DESENHO / FATOR
    img = ler_desenho()
    terra, reg = regioes(img)
    malha_vias = vias(img, terra)
    h = calcular_alturas(img, terra, reg, mpp, rng)
    h = alisar_vias(h, malha_vias, mpp)
    zonas = zonas_viaduto(h.shape)
    # Um atalho sob o viaduto que não ganha folga (a via de baixo não consegue
    # descer o bastante) é desfeito, e o perfil é refeito sem ele.
    sem_atalho = set()
    while True:
        h_ajustado, grafo, corte_aterro, lista_tabuleiros, folgas, de_baixo, atalhos, pontas_deck = ajustar_vias(
            h, malha_vias, mpp, terra, zonas, frozenset(sem_atalho))
        sem_folga = atalhos_sem_folga(folgas, atalhos, mpp)
        if not sem_folga:
            break
        for y, x in sorted(sem_folga):
            print(f"  atalho sob viaduto desfeito (sem folga): ponta no pixel ({x / FATOR:.0f}, {y / FATOR:.0f}) do desenho")
        sem_atalho |= sem_folga
    h = h_ajustado
    h = relevo_longe_das_vias(h, reg, malha_vias, terra, mpp, rng)
    lista_vias = tracado_vias(h, malha_vias, grafo, mpp, de_baixo, pontas_deck)
    faixa = faixa_das_vias(lista_vias, h.shape, mpp)
    h_previa = h
    h = rebaixar_sob_vias(h, faixa, terra)
    h = assentar_sob_tabuleiros(h, lista_tabuleiros, mpp, faixa)

    SAIDA_DADOS.mkdir(parents=True, exist_ok=True)
    h_min, h_max = float(np.floor(h.min())), float(np.ceil(h.max()))
    u16 = np.round((h - h_min) / (h_max - h_min) * 65535).astype(np.uint16)
    Image.fromarray(u16).save(SAIDA_DADOS / "relevo_ilha.png")
    u16.astype("<u2").tofile(SAIDA_DADOS / "relevo_ilha.r16")
    info = {
        "largura_px": int(h.shape[1]), "altura_px": int(h.shape[0]),
        "metros_por_pixel": round(mpp, 4),
        "altura_min_m": h_min, "altura_max_m": h_max,
        "conversao": "altura_m = altura_min_m + valor / 65535 * (altura_max_m - altura_min_m)",
        "origem": "docs/imagens/mapa-ilha-desenho.png, gerado por ferramentas/mapa/gerar_relevo.py",
    }
    pisos, cores = superficies(h, faixa, terra, mpp)
    Image.fromarray(pisos).save(SAIDA_DADOS / "pisos_ilha.png", optimize=True)
    Image.fromarray(cores).save(SAIDA_DADOS / "cores_ilha.png", optimize=True)
    info["pisos"] = "pisos_ilha.png: 0 grama, 1 asfalto, 2 terra, 3 paralelepipedo"
    info["cores"] = "cores_ilha.png: RGBA, alfa 128 (rugosidade sem mudança no Terrain3D)"
    (SAIDA_DADOS / "relevo_ilha.json").write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n")
    viadutos_info = {
        "descricao": "Tabuleiros dos viadutos e pontes da rodovia. de/ate: [coluna, linha, altura_m] "
                     "do topo do tabuleiro, em pixels das imagens do relevo.",
        "largura_m": LARGURA_VIA["rodovia"], "espessura_m": ESPESSURA_TABULEIRO_M,
        "tabuleiros": lista_tabuleiros,
    }
    (SAIDA_DADOS / "viadutos.json").write_text(json.dumps(viadutos_info, indent=1, ensure_ascii=False) + "\n")
    vias_info = {
        "descricao": "Eixo de cada via, de cruzamento a cruzamento. pontos: [coluna, linha, altura_m] da pista "
                     "no eixo, em pixels das imagens do relevo. cruzamento: raio (m) do cruzamento em cada "
                     "ponta (0 numa ponta solta), onde as faixas e o meio-fio param. planos: em cada ponta que dá "
                     "num cruzamento, [coluna, linha, altura_m, rampa_x, rampa_y] do plano dele (rampa em m por m, "
                     "x para leste e y para o sul); a pista fica nele dentro do raio e passa aos poucos para o "
                     f"próprio perfil até {PLANO_TRANSICAO_M} m além. O terreno fica "
                     f"{ABAIXO_DAS_VIAS_M} m abaixo da pista.",
        "tipos": {n: {"largura_m": LARGURA_VIA[n], "piso": ["grama", "asfalto", "terra", "paralelepipedo"][PISO_VIA[n]]}
                  for n in LARGURA_VIA},
        "vias": lista_vias,
    }
    texto = json.dumps(vias_info, ensure_ascii=False, separators=(",", ":"))
    # Uma via por linha, para o diff do Git ficar legível.
    texto = texto.replace(',{"tipo"', ',\n{"tipo"').replace('"vias":[{', '"vias":[\n{')
    (SAIDA_DADOS / "vias.json").write_text(texto + "\n")
    previa(h_previa, malha_vias, terra, mpp, SAIDA_PREVIA)

    # Conferência: altura por região, rampa ao longo das vias e corte ou aterro.
    print(f"{h.shape[1]}×{h.shape[0]} px, {mpp:.2f} m/px, altura {h_min:.0f} a {h_max:.0f} m")
    _, qtd_z = ndimage.label(zonas)
    sem_folga = [(f, ln) for f, ln in folgas if f < ALTURA_LIVRE_M - 0.5]
    folgas = np.array([f for f, _ in folgas])
    print(f"  {qtd_z} viadutos, {len(lista_tabuleiros)} tabuleiros, {len(folgas)} viadutos sobre outra via; "
          f"folga: mín {folgas.min():.1f} m, mediana {np.median(folgas):.1f} m, "
          f"{(folgas >= ALTURA_LIVRE_M - 0.5).sum()} com {ALTURA_LIVRE_M:.0f} m ou mais")
    for f, ln in sem_folga:
        meio = ln.mean(axis=0) / FATOR
        print(f"    sem folga: {f:5.1f} m no pixel ({meio[0]:.0f}, {meio[1]:.0f}) do desenho")
    for c in SEM_PAR:
        print(f"    pista sem tabuleiro: ponta no pixel ({c[0] / FATOR:.0f}, {c[1] / FATOR:.0f}) do desenho")
    for n, m in reg.items():
        print(f"  {n:10s} altura média {h[m].mean():5.0f} m  (p5 {np.percentile(h[m], 5):4.0f}, p95 {np.percentile(h[m], 95):4.0f})")
    comp_tipo = {}
    for v in lista_vias:
        p = np.array(v["pontos"])[:, :2] * mpp
        comp_tipo[v["tipo"]] = comp_tipo.get(v["tipo"], 0.0) + float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())
    n_pontos = sum(len(v["pontos"]) for v in lista_vias)
    print(f"  {len(lista_vias)} vias, {n_pontos} pontos, {sum(comp_tipo.values()) / 1000:.0f} km: "
          + ", ".join(f"{n} {c / 1000:.1f}" for n, c in sorted(comp_tipo.items(), key=lambda x: -x[1])))
    ys, xs, rampa, _ = grafo
    final = rampas_finais(h_previa, grafo, mpp)
    for nome, g in RAMPA_MAX.items():
        sel = np.isclose(rampa, g) & ndimage.binary_dilation(malha_vias[nome], iterations=2)[ys, xs]
        if sel.any():
            r = final[sel] * 100
            ca = np.abs(corte_aterro[sel])
            print(f"  via {nome:15s} rampa máx {g*100:4.0f}%: p50 {np.percentile(r, 50):4.1f}%  p99 {np.percentile(r, 99):4.1f}%"
                  f"  | corte/aterro p50 {np.percentile(ca, 50):4.0f} m  p95 {np.percentile(ca, 95):4.0f} m  máx {ca.max():4.0f} m")


if __name__ == "__main__":
    main()
