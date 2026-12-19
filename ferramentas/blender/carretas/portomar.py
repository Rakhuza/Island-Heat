"""A marca Portomar nas carretas dela (tanque e porta-contêiner) e nos
contêineres: as cores de casco de navio e o emblema da âncora. O nome em letras
de estêncil é o carreta.tex_nome("PORTOMAR", cor, estencil=True).

Importe depois de chamar comum.geometria(raio_roda=...).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from comum import np  # noqa: E402
from carreta import srgb  # noqa: E402

ZARCAO = (0.36, 0.055, 0.028)
MARINHO = (0.018, 0.035, 0.070)
ACO_CLARO = (0.56, 0.58, 0.59)
BRANCO = (0.80, 0.80, 0.77)


def tex_ancora(n=512):
    """O emblema da Portomar: a âncora branca num disco de zarcão, com a volta
    de cabo."""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx + 0.5) / n * 2 - 1, 1 - (yy + 0.5) / n * 2
    r, g = np.hypot(x, y), np.degrees(np.arctan2(y, x))
    img = np.zeros((n, n, 4), dtype=np.float32)
    img[r < 0.98] = (*srgb(MARINHO), 1)
    img[r < 0.93] = (*srgb(BRANCO), 1)
    cabo = (r < 0.91) & (r > 0.81) & (((g + (r - 0.86) * 110) % 12) < 2.2)
    img[cabo, :3] = srgb((0.36, 0.30, 0.20))
    img[(r < 0.79)] = (*srgb(ZARCAO), 1)
    yb = -0.14                       # centro do arco dos braços
    haste = (np.abs(x) < 0.062) & (y < 0.40) & (y > -0.60)
    argola = np.abs(np.hypot(x, y - 0.50) - 0.105) < 0.040
    cepo = (np.abs(y - 0.235) < 0.052) & (np.abs(x) < 0.30)
    ponta = np.hypot(np.abs(x) - 0.30, y - 0.235) < 0.072
    ra = np.hypot(x, y - yb)
    bracos = (np.abs(ra - 0.44 - 0.045 * np.clip(-(y - yb), 0, 1)) < 0.058 + 0.03 * np.clip(-(y - yb), 0, 1)) & (y < yb + 0.02)
    ax = np.abs(x)
    unha = (y < yb + 0.17 - np.abs(ax - 0.45) * 1.25) & (y > yb - 0.035) & (np.abs(ax - 0.45) < 0.15)
    img[haste | argola | cepo | ponta | bracos | unha, :3] = srgb(BRANCO)
    return img.reshape(n // 2, 2, n // 2, 2, 4).mean(axis=(1, 3))
