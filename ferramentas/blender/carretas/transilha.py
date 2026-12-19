"""A marca Transilha nas carretas dela (baú e prancha): as cores e o emblema da
ilha. O nome é o carreta.tex_nome("TRANSILHA", cor, inclina=0.20).

Importe depois de chamar comum.geometria(raio_roda=...).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from comum import np  # noqa: E402
from carreta import srgb  # noqa: E402

AZUL = (0.18, 0.32, 0.58)           # o da cegonha
AZUL_ESCURO = (0.022, 0.065, 0.22)
LARANJA = (0.80, 0.24, 0.025)
BRANCO = (0.80, 0.80, 0.77)


def tex_emblema(n=512):
    """O emblema da Transilha: a ilha de dois picos ao pôr do sol, com a
    estrada que desce a serra até o mar."""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx + 0.5) / n * 2 - 1, 1 - (yy + 0.5) / n * 2
    r = np.hypot(x, y)
    img = np.zeros((n, n, 4), dtype=np.float32)
    img[r < 0.97] = (*srgb(AZUL_ESCURO), 1)
    img[r < 0.88] = (*srgb(BRANCO), 1)
    d = r < 0.83
    t = np.clip((y + 0.2) / 1.0, 0, 1)[..., None]
    ceu = np.array(srgb((0.90, 0.50, 0.08))) * (1 - t) + np.array(srgb(LARANJA)) * t
    img[d, :3] = ceu[d]
    img[d & (np.hypot(x - 0.30, y - 0.26) < 0.24), :3] = (1.0, 0.90, 0.62)
    # Os dois picos, o de trás mais claro.
    fundo = y < np.maximum(0.40 - 1.05 * np.abs(x - 0.36), 0.12 - 0.5 * np.abs(x - 0.1))
    frente = y < np.maximum(0.60 - 1.15 * np.abs(x + 0.20), 0.10 - 0.45 * np.abs(x))
    img[d & fundo & (y > -0.42), :3] = srgb(AZUL)
    img[d & frente & (y > -0.42), :3] = srgb(AZUL_ESCURO)
    # A estrada, mais larga conforme chega perto.
    s = np.clip((0.40 - y) / 0.76, 0, 1)
    eixo = -0.20 + 0.20 * np.sin(s * 8.2) * (0.25 + s)
    img[d & (np.abs(x - eixo) < 0.012 + 0.075 * s ** 1.4) & (y < 0.40) & (y > -0.42), :3] = srgb(BRANCO)
    # O mar, com duas ondas.
    mar = y < -0.36 + 0.02 * np.sin(x * 14)
    img[d & mar, :3] = srgb(AZUL)
    for y0 in (-0.52, -0.67):
        img[d & (np.abs(y - y0 - 0.025 * np.sin(x * 16 + y0 * 20)) < 0.018), :3] = srgb(BRANCO)
    return img.reshape(n // 2, 2, n // 2, 2, 4).mean(axis=(1, 3))
