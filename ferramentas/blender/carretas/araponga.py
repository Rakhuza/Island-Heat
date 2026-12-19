"""A marca Araponga nas carretas dela (graneleiro e florestal): as cores, o
emblema do pássaro e o nome em letras de pintor.

Importe depois de chamar comum.geometria(raio_roda=...).
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from comum import np  # noqa: E402

VERDE = (0.030, 0.125, 0.065)
CREME = (0.74, 0.68, 0.52)


def sombra(c):
    """Cor de material (linear) → cor de textura (sRGB)."""
    return tuple(v ** (1 / 2.2) for v in c)


def _dentro(pts, x, y):
    d = np.zeros(x.shape, dtype=bool)
    n = len(pts)
    for i in range(n):
        (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
        if ya == yb:
            continue
        corta = (ya > y) != (yb > y)
        d ^= corta & (x < (xb - xa) * (y - ya) / (yb - ya) + xa)
    return d


def tex_emblema():
    """O emblema da Araponga: a cabeça branca do pássaro, de bico aberto, num
    disco verde com aro creme."""
    n = 512
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx + 0.5) / n * 2 - 1, 1 - (yy + 0.5) / n * 2
    img = np.zeros((n, n, 4), dtype=np.float32)
    r = np.hypot(x, y)
    img[r < 0.97] = (*sombra(CREME), 1)
    img[r < 0.87] = (*sombra(VERDE), 1)
    branco, pele, preto = (0.94, 0.94, 0.90), (0.34, 0.62, 0.52), (0.05, 0.06, 0.06)
    dentro = r < 0.87
    peito = _dentro([(-0.75, -0.95), (-0.62, -0.30), (-0.44, 0.10), (0.16, 0.06), (0.22, -0.30), (0.42, -0.95)], x, y)
    cabeca = np.hypot(x + 0.14, (y - 0.24) * 1.05) < 0.40
    img[(peito | cabeca) & dentro] = (*branco, 1)
    # A pele nua, verde-azulada, em volta do olho e na garganta.
    face = (np.hypot((x - 0.10) * 1.1, y - 0.20) < 0.23) | _dentro([(0.00, 0.10), (0.24, 0.10), (0.20, -0.26), (0.04, -0.20)], x, y)
    img[face & dentro] = (*pele, 1)
    img[_dentro([(0.16, 0.36), (0.70, 0.50), (0.24, 0.17)], x, y) & dentro] = (*preto, 1)
    img[_dentro([(0.20, 0.13), (0.60, -0.10), (0.14, -0.02)], x, y) & dentro] = (*preto, 1)
    img[(np.hypot(x - 0.06, y - 0.29) < 0.055)] = (*preto, 1)
    img[(np.hypot(x - 0.075, y - 0.305) < 0.017)] = (*branco, 1)
    return img.reshape(n // 4, 4, n // 4, 4, 4).mean(axis=(1, 3))


def tex_nome(txt="ARAPONGA", cor=VERDE, n=256):
    """O nome em letras de pintor: traço grosso de pontas retas, inclinado de
    leve e com sombra, para o tamanho da carreta inteira (a fonte em pixels do
    comum.py só serve para letreiro pequeno). Cada letra ocupa uma célula."""
    arco = lambda cx, cy, rx, ry, g0, g1: [(cx + rx * math.cos(math.radians(g)), cy + ry * math.sin(math.radians(g)))
                                           for g in np.linspace(g0, g1, 15)]
    tracos = {
        "A": [[(0.14, 0.0), (0.50, 1.0), (0.86, 0.0)], [(0.27, 0.32), (0.73, 0.32)]],
        "R": [[(0.18, 0.0), (0.18, 1.0)], [(0.18, 1.0), (0.52, 1.0)] + arco(0.52, 0.74, 0.30, 0.26, 90, -90) + [(0.18, 0.48)], [(0.50, 0.48), (0.84, 0.0)]],
        "P": [[(0.18, 0.0), (0.18, 1.0)], [(0.18, 1.0), (0.52, 1.0)] + arco(0.52, 0.72, 0.30, 0.28, 90, -90) + [(0.18, 0.44)]],
        "O": [arco(0.50, 0.50, 0.35, 0.50, 0, 360)],
        "N": [[(0.17, 0.0), (0.17, 1.0)], [(0.17, 1.0), (0.83, 0.0)], [(0.83, 0.0), (0.83, 1.0)]],
        "G": [arco(0.50, 0.50, 0.35, 0.50, 48, 360) + [(0.85, 0.46)], [(0.85, 0.46), (0.54, 0.46)]],
    }
    margem, meio = 0.13, 0.092      # em alturas de letra
    img = np.zeros((n, n * len(txt), 4), dtype=np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    escala = n / (1 + 2 * margem)
    aspecto = 1.02                  # largura da letra ÷ altura

    def mascara(letra, dx=0.0, dy=0.0):
        y = 1 + margem - (yy + 0.5) / escala + dy
        x = ((xx + 0.5) / escala - 0.5 / escala * n + dx) / aspecto + 0.5
        dist = np.full(x.shape, 9.0)
        for linha in tracos[letra]:
            for (xa, ya), (xb, yb) in zip(linha, linha[1:]):
                ax, bx = xa * aspecto, xb * aspecto
                vx, vy = bx - ax, yb - ya
                q = np.clip(((x * aspecto - ax) * vx + (y - ya) * vy) / max(vx * vx + vy * vy, 1e-9), 0, 1)
                dist = np.minimum(dist, np.hypot(x * aspecto - ax - q * vx, y - ya - q * vy))
        # Pontas retas em cima e embaixo.
        return (dist < meio) & (y > -meio * 0.55) & (y < 1 + meio * 0.55)
    for i, letra in enumerate(txt):
        celula = img[:, i * n:(i + 1) * n]
        sombra_ = mascara(letra, -0.045, 0.045)
        celula[sombra_] = (*sombra((0.36, 0.24, 0.06)), 1)
        celula[mascara(letra)] = (*sombra(cor), 1)
    return img
