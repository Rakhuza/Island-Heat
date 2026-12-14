"""Gera os prédios da ilha (graybox) a partir do mapa e das vias.

Lê o desenho (regiões), o relevo e as vias já gerados por gerar_relevo.py e
produz:

  assets/terreno/predios.json   uma caixa por construção: centro, rumo,
                                largura, profundidade, base e altura
  docs/imagens/predios-ilha.png prévia: os prédios sobre o mapa de cores

As construções nascem ao longo das vias, de frente para elas, com o tipo da
região (constantes ZONAS): prédios na capital, mais altos no centro;
galpões no distrito industrial e no bairro do porto; casas na vila da serra
e nos núcleos do litoral; sítios espalhados na zona rural. Nenhuma fica sobre
uma via, um viaduto, o mar, um barranco ou os lugares reservados (autódromos,
aeroporto, porto, mirante), nem encosta em outra.

Uso, na raiz do repositório, depois de gerar_relevo.py:
    python3 ferramentas/mapa/gerar_predios.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_relevo as gr  # noqa: E402

SAIDA = gr.SAIDA_DADOS / "predios.json"
PREVIA = gr.RAIZ / "docs/imagens/predios-ilha.png"
SEMENTE = 11

# Lugares do desenho (pixels do desenho, 1536 × 1024) e o raio em metros.
# Os reservados ficam sem construções; os núcleos definem as zonas especiais.
RESERVADOS = {
    "autodromo_capital": ((413, 273), 420.0),
    "aeroporto": ((643, 270), 450.0),
    "porto": ((1120, 657), 220.0),
    "autodromo_ponta": ((1412, 117), 380.0),
    "mirante": ((920, 537), 120.0),
}
CENTRO_CAPITAL = (330, 420)
VILA_DA_SERRA = ((1040, 255), 1000.0)
BAIRRO_DO_PORTO = ((1150, 630), 650.0)
NUCLEOS_LITORAL = [((730, 850), 1300.0), ((1180, 560), 1300.0), ((1270, 300), 1400.0)]

# Tipos gravados no JSON (iguais aos de mundo/ilha/predios_ilha.gd).
PREDIO, GALPAO, CASA, SITIO = 0, 1, 2, 3
NOMES_TIPO = ["predio", "galpao", "casa", "sitio"]

# Cada zona: tipo, vias onde nasce, frente (largura) e fundo (profundidade)
# mínimos e máximos, altura, recuo da borda da pista, vão entre vizinhos,
# fileiras (a segunda fica atrás da primeira), chance de ocupar cada lote e o
# desnível máximo sob a construção (a base desce até o ponto mais baixo).
ZONAS = {
    "capital": {"tipo": PREDIO, "vias": {"rua", "avenida", "paralelepipedo"}, "frente": (12, 26), "fundo": (14, 26),
                "altura": (7, 18), "recuo": 4.0, "vao": (2, 7), "fileiras": 2, "chance": 0.92, "desnivel": 5.0},
    "distrito": {"tipo": GALPAO, "vias": {"rua", "avenida", "paralelepipedo"}, "frente": (30, 70), "fundo": (30, 60),
                 "altura": (8, 14), "recuo": 8.0, "vao": (8, 18), "fileiras": 1, "chance": 0.9, "desnivel": 5.0},
    "porto": {"tipo": GALPAO, "vias": {"rua", "avenida"}, "frente": (30, 60), "fundo": (25, 45),
              "altura": (8, 13), "recuo": 8.0, "vao": (8, 15), "fileiras": 1, "chance": 0.9, "desnivel": 4.0},
    "vila": {"tipo": CASA, "vias": {"rua", "terra", "paralelepipedo"}, "frente": (10, 16), "fundo": (10, 14),
             "altura": (4, 7), "recuo": 7.0, "vao": (12, 28), "fileiras": 1, "chance": 0.8, "desnivel": 4.0},
    "litoral": {"tipo": CASA, "vias": {"rua", "avenida"}, "frente": (10, 20), "fundo": (12, 18),
                "altura": (4, 12), "recuo": 4.0, "vao": (3, 10), "fileiras": 1, "chance": 0.85, "desnivel": 4.0},
    "rural": {"tipo": SITIO, "vias": {"terra", "paralelepipedo"}, "frente": (10, 24), "fundo": (8, 16),
              "altura": (4, 8), "recuo": 10.0, "vao": (150, 400), "fileiras": 1, "chance": 0.35, "desnivel": 3.0},
}
# Miolo dos quarteirões: depois das construções de frente para as vias, uma
# grade (passo em metros) preenche o que sobrou, alinhada à via mais próxima.
# Passo da grade e alcance: só a menos dessa distância de uma via da zona
# (longe dela é campo ou mata).
MIOLO = {"capital": (30.0, 220.0), "distrito": (75.0, 200.0), "litoral": (34.0, 70.0)}
# Na capital, a altura cresce até ALTURA_CENTRO_X vezes perto do centro e nas avenidas.
ALTURA_CENTRO_X = 3.2
RAIO_CENTRO_M = 2200.0
ALTURA_AVENIDA_X = 1.6

FOLGA_VIA_M = 2.5          # distância mínima da borda de qualquer pista
FOLGA_RODOVIA_M = 12.0     # da borda da rodovia, das alças e dos viadutos
FOLGA_PREDIO_M = 1.5       # entre construções
ALTURA_MIN_TERRENO_M = 2.0  # nada na praia nem no mar
VAO_FILEIRAS_M = 2.0
PASSO_TENTATIVA_M = 4.0
CELULA_M = 64.0            # células da busca de vizinhos


class Indice:
    """Busca de vizinhos por células: segmentos (vias) ou retângulos (prédios)."""

    def __init__(self, celula: float):
        self.celula = celula
        self.cel = {}

    def _chaves(self, xmin, ymin, xmax, ymax):
        c = self.celula
        for i in range(int(np.floor(xmin / c)), int(np.floor(xmax / c)) + 1):
            for j in range(int(np.floor(ymin / c)), int(np.floor(ymax / c)) + 1):
                yield i, j

    def inserir(self, item, xmin, ymin, xmax, ymax):
        for k in self._chaves(xmin, ymin, xmax, ymax):
            self.cel.setdefault(k, []).append(item)

    def perto(self, xmin, ymin, xmax, ymax):
        vistos = set()
        for k in self._chaves(xmin, ymin, xmax, ymax):
            for item in self.cel.get(k, ()):
                if id(item) not in vistos:
                    vistos.add(id(item))
                    yield item


def cantos(cx, cy, ux, uy, frente, fundo):
    """Cantos do retângulo com centro (cx, cy), frente ao longo de u e fundo na normal."""
    nx, ny = -uy, ux
    a, b = frente / 2.0, fundo / 2.0
    return np.array([[cx + ux * a + nx * b, cy + uy * a + ny * b], [cx - ux * a + nx * b, cy - uy * a + ny * b],
                     [cx - ux * a - nx * b, cy - uy * a - ny * b], [cx + ux * a - nx * b, cy + uy * a - ny * b]])


def se_sobrepoem(p, q, folga):
    """Teste de eixos separados entre dois retângulos (cantos em ordem), com folga."""
    for poli in (p, q):
        for k in range(4):
            e = poli[(k + 1) % 4] - poli[k]
            n = np.array([-e[1], e[0]])
            n /= np.hypot(*n) + 1e-12
            a, b = p @ n, q @ n
            if a.max() + folga <= b.min() or b.max() + folga <= a.min():
                return False
    return True


def dist_segmento(px, py, seg):
    ax, ay, bx, by = seg[:4]
    dx, dy = bx - ax, by - ay
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy + 1e-12), 0.0, 1.0)
    return np.hypot(px - (ax + t * dx), py - (ay + t * dy))


def amostras(c):
    """Cantos, meios dos lados e centro de um retângulo, para medir distâncias."""
    meio = c.mean(axis=0)
    lados = (c + np.roll(c, -1, axis=0)) / 2.0
    return np.vstack([c, lados, meio, (c + meio) / 2.0])


def main() -> None:
    rng = np.random.default_rng(SEMENTE)
    info = json.loads((gr.SAIDA_DADOS / "relevo_ilha.json").read_text())
    mpp = float(info["metros_por_pixel"])
    largura_px, altura_px = int(info["largura_px"]), int(info["altura_px"])
    u = np.fromfile(gr.SAIDA_DADOS / "relevo_ilha.r16", "<u2").reshape(altura_px, largura_px)
    h = info["altura_min_m"] + u / 65535.0 * (info["altura_max_m"] - info["altura_min_m"])
    vias = json.loads((gr.SAIDA_DADOS / "vias.json").read_text())
    viadutos = json.loads((gr.SAIDA_DADOS / "viadutos.json").read_text())
    img = gr.ler_desenho()
    terra, reg = gr.regioes(img)
    nomes_reg = list(reg)
    id_reg = np.full(terra.shape, -1, np.int8)
    for i, n in enumerate(nomes_reg):
        id_reg[reg[n]] = i
    fator = gr.FATOR  # pixels do relevo por pixel do desenho
    desenho_m = lambda p: (np.array(p, float) * fator - [largura_px / 2, altura_px / 2]) * mpp  # noqa: E731

    # Tudo em metros, com a origem no centro do relevo (como na Godot: x leste, y = z sul).
    def para_m(px, py):
        return (px - largura_px / 2) * mpp, (py - altura_px / 2) * mpp

    def altura_em(xs, ys):
        cols = np.asarray(xs) / mpp + largura_px / 2
        lins = np.asarray(ys) / mpp + altura_px / 2
        return ndimage.map_coordinates(h, [lins, cols], order=1, mode="nearest")

    def regiao_em(x, y):
        c = int(round(x / mpp + largura_px / 2))
        r = int(round(y / mpp + altura_px / 2))
        if not (0 <= c < largura_px and 0 <= r < altura_px):
            return None
        i = id_reg[r, c]
        return nomes_reg[i] if i >= 0 else None

    # Vias como segmentos em metros, com a meia largura e a folga de cada uma.
    segs = Indice(CELULA_M)
    polilinhas = []
    for v in vias["vias"]:
        tipo = v["tipo"]
        p = np.array(v["pontos"], float)
        xy = np.column_stack(para_m(p[:, 0], p[:, 1]))
        meia = vias["tipos"][tipo]["largura_m"] / 2.0
        folga = FOLGA_RODOVIA_M if tipo in ("rodovia", "ligacao") else FOLGA_VIA_M
        for a, b in zip(xy[:-1], xy[1:]):
            item = (a[0], a[1], b[0], b[1], meia + folga, tipo)
            segs.inserir(item, min(a[0], b[0]) - 40, min(a[1], b[1]) - 40, max(a[0], b[0]) + 40, max(a[1], b[1]) + 40)
        polilinhas.append((tipo, xy, v["cruzamento"], meia))
    for t in viadutos["tabuleiros"]:
        a = np.array(para_m(t["de"][0], t["de"][1]))
        b = np.array(para_m(t["ate"][0], t["ate"][1]))
        item = (a[0], a[1], b[0], b[1], viadutos["largura_m"] / 2.0 + FOLGA_RODOVIA_M, "rodovia")
        segs.inserir(item, min(a[0], b[0]) - 40, min(a[1], b[1]) - 40, max(a[0], b[0]) + 40, max(a[1], b[1]) + 40)

    reservados = [(desenho_m(c), r) for c, r in RESERVADOS.values()]
    centro_capital = desenho_m(CENTRO_CAPITAL)
    vila_c, vila_r = desenho_m(VILA_DA_SERRA[0]), VILA_DA_SERRA[1]
    porto_c, porto_r = desenho_m(BAIRRO_DO_PORTO[0]), BAIRRO_DO_PORTO[1]
    nucleos = [(desenho_m(c), r) for c, r in NUCLEOS_LITORAL]

    def zona_em(x, y):
        p = np.array([x, y])
        if any(np.hypot(*(p - c)) < r for c, r in reservados):
            return None
        regiao = regiao_em(x, y)
        if regiao == "capital":
            return "capital"
        if regiao == "distrito":
            return "distrito"
        if regiao == "rural":
            return "rural"
        if regiao == "serra":
            return "vila" if np.hypot(*(p - vila_c)) < vila_r else None
        if regiao == "baixada":
            if np.hypot(*(p - porto_c)) < porto_r:
                return "porto"
            if any(np.hypot(*(p - c)) < r for c, r in nucleos):
                return "litoral"
        return None

    def longe_das_vias(c):
        pts = amostras(c)
        xmin, ymin = pts.min(axis=0)
        xmax, ymax = pts.max(axis=0)
        for s in segs.perto(xmin, ymin, xmax, ymax):
            if (dist_segmento(pts[:, 0], pts[:, 1], s) < s[4]).any():
                return False
        # Um segmento pode atravessar o retângulo sem passar perto das amostras.
        for s in segs.perto(xmin, ymin, xmax, ymax):
            for k in range(4):
                if _cruzam(c[k], c[(k + 1) % 4], (s[0], s[1]), (s[2], s[3])):
                    return False
        return True

    def altura_capital(cx, cy, na_avenida):
        """Multiplicador da altura na capital: maior no centro e nas avenidas."""
        perto = 1.0 - gr.suave(np.array(np.hypot(cx - centro_capital[0], cy - centro_capital[1]) / RAIO_CENTRO_M))
        x = 1.0 + (ALTURA_CENTRO_X - 1.0) * float(perto) * rng.uniform(0.3, 1.0)
        return x * ALTURA_AVENIDA_X if na_avenida else x

    def rumo_da_via(cx, cy, tipos, alcance):
        """Direção da via mais próxima entre as dos tipos dados, a menos de alcance, ou None."""
        melhor, rumo = alcance, None
        r = alcance
        for sg in segs.perto(cx - r, cy - r, cx + r, cy + r):
            if sg[5] not in tipos:
                continue
            d = float(dist_segmento(np.array([cx]), np.array([cy]), sg)[0])
            if d < melhor:
                dx, dy = sg[2] - sg[0], sg[3] - sg[1]
                n = np.hypot(dx, dy)
                if n > 1e-6:
                    melhor, rumo = d, (dx / n, dy / n)
        return rumo

    predios = Indice(CELULA_M)
    lista = []
    rejeitados = {"via": 0, "predio": 0, "terreno": 0}

    def tentar(cx, cy, ux, uy, frente, fundo, zona_nome, z, altura_x):
        c = cantos(cx, cy, ux, uy, frente, fundo)
        pts = amostras(c)
        hs = altura_em(pts[:, 0], pts[:, 1])
        if hs.min() < ALTURA_MIN_TERRENO_M or hs.max() - hs.min() > z["desnivel"]:
            rejeitados["terreno"] += 1
            return False
        if not terra_em(c):
            rejeitados["terreno"] += 1
            return False
        xmin, ymin = c.min(axis=0)
        xmax, ymax = c.max(axis=0)
        for outro in predios.perto(xmin - 2, ymin - 2, xmax + 2, ymax + 2):
            if se_sobrepoem(c, outro, FOLGA_PREDIO_M):
                rejeitados["predio"] += 1
                return False
        if not longe_das_vias(c):
            rejeitados["via"] += 1
            return False
        altura = rng.uniform(*z["altura"]) * altura_x
        base = float(hs.min()) - 0.5
        topo = float(hs.max()) + altura
        predios.inserir(c, xmin, ymin, xmax, ymax)
        lista.append([round(float(cx / mpp + largura_px / 2), 2), round(float(cy / mpp + altura_px / 2), 2),
                      round(float(np.degrees(np.arctan2(uy, ux))), 1), round(frente, 1), round(fundo, 1),
                      round(base, 2), round(topo - base, 2), z["tipo"]])
        return True

    def terra_em(c):
        for x, y in np.vstack([c, c.mean(axis=0)]):
            if regiao_em(x, y) is None:
                return False
        return True

    # Vias da mais larga para a mais estreita: avenidas escolhem os lotes primeiro.
    ordem = {"avenida": 0, "rua": 1, "paralelepipedo": 2, "terra": 3}
    polilinhas.sort(key=lambda p: ordem.get(p[0], 9))
    for tipo, xy, cruz, meia in polilinhas:
        if tipo not in ordem:
            continue
        seg = np.diff(xy, axis=0)
        comp_seg = np.hypot(seg[:, 0], seg[:, 1])
        dist = np.concatenate([[0.0], np.cumsum(comp_seg)])
        total = dist[-1]
        for lado in (-1.0, 1.0):
            for fileira in range(2):
                s = cruz[0] + 3.0
                fundos_frente = []
                while s < total - cruz[1] - 3.0:
                    i = min(int(np.searchsorted(dist, s, side="right")), len(xy) - 1)
                    t = (s - dist[i - 1]) / max(comp_seg[i - 1], 1e-6)
                    p = xy[i - 1] + (xy[i] - xy[i - 1]) * t
                    ux, uy = (xy[i] - xy[i - 1]) / max(comp_seg[i - 1], 1e-6)
                    nx, ny = -uy * lado, ux * lado
                    zona_nome = zona_em(p[0] + nx * (meia + 15), p[1] + ny * (meia + 15))
                    z = ZONAS.get(zona_nome) if zona_nome else None
                    if z is None or tipo not in z["vias"] or fileira >= z["fileiras"]:
                        s += PASSO_TENTATIVA_M * 2
                        continue
                    frente = rng.uniform(*z["frente"])
                    fundo = rng.uniform(*z["fundo"])
                    recuo = meia + z["recuo"]
                    if fileira == 1:
                        recuo += (max(fundos_frente) if fundos_frente else z["fundo"][1]) + VAO_FILEIRAS_M
                    centro_s = s + frente / 2.0
                    if centro_s > total - cruz[1]:
                        break
                    i = min(int(np.searchsorted(dist, centro_s, side="right")), len(xy) - 1)
                    t = (centro_s - dist[i - 1]) / max(comp_seg[i - 1], 1e-6)
                    pc = xy[i - 1] + (xy[i] - xy[i - 1]) * t
                    ux, uy = (xy[i] - xy[i - 1]) / max(comp_seg[i - 1], 1e-6)
                    nx, ny = -uy * lado, ux * lado
                    cx, cy = pc[0] + nx * (recuo + fundo / 2.0), pc[1] + ny * (recuo + fundo / 2.0)
                    altura_x = altura_capital(cx, cy, tipo == "avenida") if zona_nome == "capital" else 1.0
                    if rng.random() < z["chance"] and tentar(cx, cy, ux, uy, frente, fundo, zona_nome, z, altura_x):
                        if fileira == 0:
                            fundos_frente.append(fundo)
                        s += frente + rng.uniform(*z["vao"])
                    else:
                        s += PASSO_TENTATIVA_M

    # Miolo dos quarteirões.
    xmin_m, ymin_m = para_m(0, 0)
    xmax_m, ymax_m = para_m(largura_px, altura_px)
    for zona_nome, (passo, alcance) in MIOLO.items():
        z = ZONAS[zona_nome]
        for gy in np.arange(ymin_m, ymax_m, passo):
            for gx in np.arange(xmin_m, xmax_m, passo):
                cx = gx + rng.uniform(-0.25, 0.25) * passo
                cy = gy + rng.uniform(-0.25, 0.25) * passo
                if zona_em(cx, cy) != zona_nome or rng.random() > z["chance"]:
                    continue
                rumo = rumo_da_via(cx, cy, z["vias"], alcance)
                if rumo is None:
                    continue
                frente = rng.uniform(*z["frente"])
                fundo = rng.uniform(*z["fundo"])
                altura_x = altura_capital(cx, cy, False) if zona_nome == "capital" else 1.0
                tentar(cx, cy, rumo[0], rumo[1], frente, fundo, zona_nome, z, altura_x)

    dados = {
        "descricao": "Construções da ilha em graybox, geradas por ferramentas/mapa/gerar_predios.py. Cada item: "
                     "[coluna, linha, rumo_graus, frente_m, fundo_m, base_m, altura_m, tipo], com o centro em "
                     "pixels das imagens do relevo; rumo é o ângulo da frente (ao longo da via) a partir do eixo x "
                     "(leste) em direção ao y (sul); a caixa vai da base até base + altura.",
        "tipos": NOMES_TIPO,
        "predios": lista,
    }
    texto = json.dumps(dados, ensure_ascii=False, separators=(",", ":"))
    texto = texto.replace("],[", "],\n[")
    SAIDA.write_text(texto + "\n")
    previa(lista, largura_px, altura_px, mpp)

    tipos = np.array([p[7] for p in lista])
    print(f"{len(lista)} construções: " + ", ".join(f"{NOMES_TIPO[t]} {(tipos == t).sum()}" for t in range(len(NOMES_TIPO))))
    alturas = np.array([p[6] for p in lista])
    print(f"  altura: p50 {np.median(alturas):.0f} m, p95 {np.percentile(alturas, 95):.0f} m, máx {alturas.max():.0f} m")
    print(f"  tentativas recusadas: {rejeitados}")


def _cruzam(p1, p2, q1, q2):
    def lado(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2 = lado(q1, q2, p1), lado(q1, q2, p2)
    d3, d4 = lado(p1, p2, q1), lado(p1, p2, q2)
    return (d1 > 0) != (d2 > 0) and (d3 > 0) != (d4 > 0)


def previa(lista, largura_px, altura_px, mpp):
    base = Image.open(gr.SAIDA_DADOS / "cores_ilha.png").convert("RGB")
    d = ImageDraw.Draw(base)
    cores = {PREDIO: (230, 225, 215), GALPAO: (120, 140, 170), CASA: (220, 150, 110), SITIO: (200, 60, 50)}
    for x, y, rumo, frente, fundo, _, _, tipo in lista:
        a = np.radians(rumo)
        c = cantos(x, y, np.cos(a), np.sin(a), frente / mpp, fundo / mpp)
        d.polygon([tuple(p) for p in c], fill=cores[tipo])
    base = base.resize((largura_px // gr.FATOR, altura_px // gr.FATOR), Image.LANCZOS)
    base.save(PREVIA, optimize=True)


if __name__ == "__main__":
    main()
