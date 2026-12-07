"""Gera o relevo da ilha a partir do desenho do mapa.

Lê docs/imagens/mapa-ilha-desenho.png (regiões por cor e vias) e produz:

  assets/terreno/relevo_ilha.png    mapa de alturas em 16 bits (tons de cinza)
  assets/terreno/relevo_ilha.r16    as mesmas alturas em bruto (uint16, little-endian)
  assets/terreno/relevo_ilha.json   escala: metros por pixel e altura mínima e máxima
  assets/terreno/pisos_ilha.png     piso de cada pixel (0 grama, 1 asfalto, 2 terra,
                                    3 paralelepípedo), com a largura de cada via
  assets/terreno/cores_ilha.png     cores do graybox (mapa de cores do Terrain3D):
                                    vegetação, praia, rocha e vias
  assets/terreno/viadutos.json      tabuleiros dos viadutos e pontes da rodovia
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

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from skimage.morphology import skeletonize

RAIZ = Path(__file__).resolve().parents[2]
DESENHO = RAIZ / "docs/imagens/mapa-ilha-desenho.png"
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
# Cores do graybox (multiplicam a textura clara do terreno).
COR_PISO = {
    PISO_ASFALTO: (62, 62, 66), PISO_TERRA: (150, 110, 70), PISO_PARALELEPIPEDO: (112, 102, 96),
}
COR_RODOVIA = (50, 50, 54)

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
    """Áreas dos viadutos e pontes, na resolução da saída.

    No desenho, um viaduto são traços pretos curtos encostados na rodovia (as
    muretas). Ficam de fora o contorno da ilha e as divisas das regiões, que
    são linhas pretas compridas."""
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


def vias(img: np.ndarray, terra: np.ndarray):
    malha = {n: mascara_cor(img, c, 20) & terra for n, c in CORES_VIA.items()}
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
    """Esqueleto de todas as vias e o tipo (índice em LARGURA_VIA) de cada pixel dele."""
    todas = np.zeros_like(next(iter(malha_vias.values())))
    for m in malha_vias.values():
        todas |= m
    eixo = skeletonize(ndimage.binary_closing(todas, iterations=2))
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


def preparar_viadutos(malha_vias, zonas, mpp):
    """Tira do grafo a rodovia sobre os viadutos e monta os tabuleiros.

    Em cada viaduto, as pontas da rodovia que chegam a ele são ligadas duas a
    duas pela direção em que cada pista entra; cada par é um tabuleiro reto.
    Para cada tabuleiro ficam guardados os nós das pontas, os da rodovia que
    chega a elas (o aterro de acesso) e os da via que passa por baixo."""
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
    rot_z, _ = ndimage.label(ndimage.binary_dilation(fora, iterations=12))
    alcance = ACESSO_VIADUTO_M / mpp
    decks = []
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
            pontas.append((c, nos, rumo / n))
        candidatos = []
        for i in range(len(pontas)):
            for j in range(i + 1, len(pontas)):
                d = pontas[j][0] - pontas[i][0]
                dist = np.hypot(*d)
                if dist < 2 or dist * mpp > 250:
                    continue
                u = d / dist
                alinhado = min(float(pontas[i][2] @ u), float(pontas[j][2] @ -u))
                if alinhado > 0.6:
                    candidatos.append((dist * (2.0 - alinhado), i, j))
        usadas = set()
        for _, i, j in sorted(candidatos):
            if i in usadas or j in usadas:
                continue
            usadas.update((i, j))
            ca, na, ra = pontas[i]
            cb, nb, rb = pontas[j]
            seg = cb - ca
            comp = np.hypot(*seg)
            u = seg / comp
            baixo = np.zeros(0, np.int64)
            acesso, peso = [], []
            for c, rumo in ((ca, ra), (cb, rb)):
                rc = pos - c
                dist_c = np.hypot(rc[:, 0], rc[:, 1])
                sel = np.nonzero(eh_rodovia & (dist_c < alcance) & ((rc @ rumo) <= 0))[0]
                acesso.append(sel)
                peso.append(1.0 - suave(dist_c[sel] / alcance))
            decks.append({"a": na, "b": nb, "ca": ca, "cb": cb, "baixo": baixo, "t": np.zeros(0),
                          "acesso": np.concatenate(acesso), "peso": np.concatenate(peso)})
    return grafo, fora, decks


def vias_de_baixo(grafo, decks, mpp, forma):
    """Liga, por baixo de cada tabuleiro, as duas pontas da via que o cruza
    (no desenho, o traço dela some sob a rodovia). Devolve os pixels novos."""
    ys, xs, _, vizinhos = grafo
    grau = sum((j >= 0).astype(int) for j, _ in vizinhos)
    pos = np.stack([xs, ys], axis=1).astype(float)
    extra = np.zeros(forma, bool)
    for d in decks:
        ca, cb = d["ca"], d["cb"]
        seg = cb - ca
        comp = np.hypot(*seg)
        u = seg / comp
        rel = pos - ca
        t = (rel @ u) / comp
        lado = rel[:, 0] * u[1] - rel[:, 1] * u[0]
        perto = (t > 0.05) & (t < 0.95) & (np.abs(lado) * mpp < 80.0) & (grau <= 1)
        rodovia = np.zeros(len(ys), bool)
        rodovia[d["acesso"]] = True
        pontas = np.nonzero(perto & ~rodovia)[0]
        de_um, do_outro = pontas[lado[pontas] > 0], pontas[lado[pontas] < 0]
        usados = set()
        pares = sorted((np.hypot(*(pos[i] - pos[j])), i, j) for i in de_um for j in do_outro)
        for dist, i, j in pares:
            if i in usados or j in usados or dist * mpp > 160.0:
                continue
            usados.update((i, j))
            n = int(np.ceil(dist)) + 1
            lx = np.round(np.linspace(xs[i], xs[j], n)).astype(int)
            ly = np.round(np.linspace(ys[i], ys[j], n)).astype(int)
            extra[ly, lx] = True
    return extra


def ligar_tabuleiros(grafo, decks):
    """Liga no grafo as duas pontas de cada tabuleiro, com o comprimento dele:
    assim o perfil respeita a rampa máxima da rodovia também em cima do viaduto."""
    ys, xs, rampa, vizinhos = grafo
    n = len(ys)
    arestas = []
    for d in decks:
        a = d["a"][np.argmin(np.hypot(xs[d["a"]] - d["ca"][0], ys[d["a"]] - d["ca"][1]))]
        b = d["b"][np.argmin(np.hypot(xs[d["b"]] - d["cb"][0], ys[d["b"]] - d["cb"][1]))]
        dist = float(np.hypot(xs[a] - xs[b], ys[a] - ys[b]))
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
        ca, cb = d["ca"], d["cb"]
        seg = cb - ca
        comp = np.hypot(*seg)
        u = seg / comp
        rel = pos - ca
        t = (rel @ u) / comp
        lado = np.abs(rel[:, 0] * u[1] - rel[:, 1] * u[0])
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
            falta = ALTURA_LIVRE_M - folga_deck(perfil, d).min()
            if falta > 0.2:
                ajuste[d["acesso"]] = np.minimum(ajuste[d["acesso"]] + falta * 0.8 * d["peso"], SUBIDA_MAX_M)
                tr, pt = d["trecho"], d["peso_trecho"]
                ajuste[tr] = np.maximum(ajuste[tr] - falta * 0.4 * pt, -DESCIDA_MAX_M)
                pior = max(pior, falta)
        if pior <= 0.2:
            break
    return ajuste


def folga_deck(perfil, d):
    ha, hb = perfil[d["a"]].mean(), perfil[d["b"]].mean()
    return ha + (hb - ha) * d["t"] - perfil[d["baixo"]]


def tabuleiros(perfil, decks):
    lista = []
    for d in decks:
        ha, hb = float(perfil[d["a"]].mean()), float(perfil[d["b"]].mean())
        lista.append({"de": [round(float(d["ca"][0]), 2), round(float(d["ca"][1]), 2), round(ha, 2)],
                      "ate": [round(float(d["cb"][0]), 2), round(float(d["cb"][1]), 2), round(hb, 2)]})
    return lista


def ajustar_vias(h, malha_vias, mpp, terra, zonas):
    """Ajusta o perfil das vias à rampa máxima e assenta o terreno sobre elas.

    Primeiro a paisagem inteira é deformada aos poucos na direção do perfil das
    vias (morros descem, vales sobem), para que o corte e o aterro que sobram
    sejam pequenos. Depois o terreno é assentado sobre o perfil final. Nos
    viadutos, a rodovia fica fora do terreno e ganha folga sobre a via de baixo."""
    grafo, fora, decks = preparar_viadutos(malha_vias, zonas, mpp)
    extra = vias_de_baixo(grafo, decks, mpp, h.shape)
    grafo2 = grafo_vias(malha_vias, fora, extra)
    # Os nós do primeiro grafo continuam nos mesmos pixels; renumera para o novo.
    ys0, xs0 = grafo[0], grafo[1]
    no_px = -np.ones(h.shape, np.int64)
    no_px[grafo2[0], grafo2[1]] = np.arange(len(grafo2[0]))
    for d in decks:
        d["a"] = no_px[ys0[d["a"]], xs0[d["a"]]]
        d["b"] = no_px[ys0[d["b"]], xs0[d["b"]]]
        d["acesso"] = no_px[ys0[d["acesso"]], xs0[d["acesso"]]]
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
        perfil = perfil_vias(h, grafo, mpp, ajuste)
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
    perfil = perfil_vias(h, grafo, mpp, ajuste)
    lista_tabuleiros = tabuleiros(perfil, decks)
    folgas = [(float(folga_deck(perfil, d).min()), d["ca"], d["cb"]) for d in decks if len(d["baixo"])]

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
    return h, grafo, corte_aterro, lista_tabuleiros, folgas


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


def superficies(h, malha_vias, grafo, terra, mpp):
    """Piso e cor de cada pixel. As vias saem do eixo (esqueleto) com a largura
    do seu tipo, para não herdarem a grossura do traço do desenho."""
    ys, xs, _, _ = grafo
    nomes = list(LARGURA_VIA)
    # Tipo de cada ponto do eixo: o da via desenhada mais próxima.
    tipo_px = -np.ones(h.shape, np.int8)
    for i, n in enumerate(nomes):
        tipo_px[malha_vias[n]] = i
    _, (iy, ix) = ndimage.distance_transform_edt(tipo_px < 0, return_indices=True)
    tipo_eixo = tipo_px[iy[ys, xs], ix[ys, xs]]
    eixo = np.zeros(h.shape, np.int8) - 1
    eixo[ys, xs] = tipo_eixo
    dist, (ey, ex) = ndimage.distance_transform_edt(eixo < 0, return_indices=True)
    tipo = eixo[ey, ex]
    meia = np.array([LARGURA_VIA[n] / 2.0 for n in nomes])[tipo]
    # No mínimo 1 pixel para cada lado do eixo, para a via não ter falhas na diagonal.
    na_via = (dist * mpp <= np.maximum(meia, mpp * 1.01)) & terra

    pisos = np.full(h.shape, PISO_GRAMA, np.uint8)
    pisos[na_via] = np.array([PISO_VIA[n] for n in nomes], np.uint8)[tipo[na_via]]

    # Terreno: fundo do mar, praia, campo, mata mais escura no alto e rocha no íngreme.
    paradas = [(-25, (150, 140, 105)), (0, (200, 188, 140)), (2.5, (214, 200, 150)), (5, (120, 152, 78)),
               (80, (98, 138, 64)), (200, (88, 124, 60)), (360, (104, 120, 72))]
    xs_p = np.array([p[0] for p in paradas], float)
    cor = np.stack([np.interp(h, xs_p, [p[1][c] for p in paradas]) for c in range(3)], axis=2)
    rocha = suave((declividade(h, mpp) - 45.0) / 40.0)[..., None]
    cor = cor * (1 - rocha) + np.array((122, 116, 106)) * rocha
    for piso, c in COR_PISO.items():
        cor[pisos == piso] = c
    cor[na_via & (tipo == nomes.index("rodovia"))] = COR_RODOVIA
    rgba = np.dstack([np.clip(cor, 0, 255).astype(np.uint8), np.full(h.shape, 128, np.uint8)])
    return pisos, rgba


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
    h, grafo, corte_aterro, lista_tabuleiros, folgas = ajustar_vias(h, malha_vias, mpp, terra, zonas)
    h = relevo_longe_das_vias(h, reg, malha_vias, terra, mpp, rng)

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
    pisos, cores = superficies(h, malha_vias, grafo, terra, mpp)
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
    previa(h, malha_vias, terra, mpp, SAIDA_PREVIA)

    # Conferência: altura por região, rampa ao longo das vias e corte ou aterro.
    print(f"{h.shape[1]}×{h.shape[0]} px, {mpp:.2f} m/px, altura {h_min:.0f} a {h_max:.0f} m")
    _, qtd_z = ndimage.label(zonas)
    sem_folga = [(f, a, b) for f, a, b in folgas if f < ALTURA_LIVRE_M - 0.5]
    folgas = np.array([f for f, _, _ in folgas])
    print(f"  {qtd_z} viadutos, {len(lista_tabuleiros)} tabuleiros, {len(folgas)} sobre outra via; "
          f"folga: mín {folgas.min():.1f} m, mediana {np.median(folgas):.1f} m, "
          f"{(folgas >= ALTURA_LIVRE_M - 0.5).sum()} com {ALTURA_LIVRE_M:.0f} m ou mais")
    for f, a, b in sem_folga:
        meio = (a + b) / 2 / FATOR
        print(f"    sem folga: {f:5.1f} m no pixel ({meio[0]:.0f}, {meio[1]:.0f}) do desenho")
    for n, m in reg.items():
        print(f"  {n:10s} altura média {h[m].mean():5.0f} m  (p5 {np.percentile(h[m], 5):4.0f}, p95 {np.percentile(h[m], 95):4.0f})")
    ys, xs, rampa, _ = grafo
    final = rampas_finais(h, grafo, mpp)
    for nome, g in RAMPA_MAX.items():
        sel = np.isclose(rampa, g) & ndimage.binary_dilation(malha_vias[nome], iterations=2)[ys, xs]
        if sel.any():
            r = final[sel] * 100
            ca = np.abs(corte_aterro[sel])
            print(f"  via {nome:15s} rampa máx {g*100:4.0f}%: p50 {np.percentile(r, 50):4.1f}%  p99 {np.percentile(r, 99):4.1f}%"
                  f"  | corte/aterro p50 {np.percentile(ca, 50):4.0f} m  p95 {np.percentile(ca, 95):4.0f} m  máx {ca.max():4.0f} m")


if __name__ == "__main__":
    main()
