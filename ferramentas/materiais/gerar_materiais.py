"""Gera as texturas dos materiais de carga (terra, areia, pedra e soja), que se
repetem sem emenda: assets/materiais/<id>.png.

    python3 ferramentas/materiais/gerar_materiais.py
"""

from pathlib import Path

import numpy as np
from PIL import Image

DESTINO = Path(__file__).resolve().parents[2] / "assets" / "materiais"
N = 128


def ruido(rng, celula):
    """Ruído em blocos suavizado, que emenda nas bordas."""
    n = N // celula
    g = rng.random((n, n))
    i = np.arange(N) / celula
    a, f = i.astype(int) % n, i % 1
    b = (a + 1) % n
    f = f * f * (3 - 2 * f)
    l0 = g[a][:, a] * (1 - f) + g[a][:, b] * f
    l1 = g[b][:, a] * (1 - f) + g[b][:, b] * f
    return l0 * (1 - f[:, None]) + l1 * f[:, None]


def pedras(rng, quantas):
    """Brita: cada ponto é da pedra mais perto, com a sombra entre elas."""
    p = rng.random((quantas, 2)) * N
    tom = 0.65 + 0.5 * rng.random(quantas)
    yy, xx = np.mgrid[0:N, 0:N]
    dx = np.abs(xx[..., None] - p[:, 0])
    dy = np.abs(yy[..., None] - p[:, 1])
    d = np.hypot(np.minimum(dx, N - dx), np.minimum(dy, N - dy))
    ordem = np.argsort(d, axis=2)[..., :2]
    d0, d1 = (np.take_along_axis(d, ordem[..., k:k + 1], 2)[..., 0] for k in (0, 1))
    return tom[ordem[..., 0]] * np.clip((d1 - d0) / 2.2, 0.25, 1.0)


def salvar(nome, cor, fator):
    img = np.clip(np.array(cor)[None, None, :] * fator[..., None], 0, 1)
    Image.fromarray((img * 255).astype(np.uint8)).save(DESTINO / f"{nome}.png")


DESTINO.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(5)
salvar("terra", (0.52, 0.32, 0.19), 0.62 + 0.38 * ruido(rng, 16) + 0.24 * ruido(rng, 4) + 0.10 * rng.random((N, N)))
salvar("areia", (0.86, 0.74, 0.53), 0.84 + 0.14 * ruido(rng, 16) + 0.10 * rng.random((N, N)))
salvar("pedra", (0.60, 0.60, 0.62), pedras(rng, 190))
salvar("soja", (0.80, 0.64, 0.36), pedras(rng, 620))
