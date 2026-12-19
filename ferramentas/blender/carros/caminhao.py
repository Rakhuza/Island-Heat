"""Peças comuns dos caminhões (docs/caminhoes.md), por cima do comum.py.

Rodas de caminhão (rodado duplo atrás, só visual: o pneu de dentro faz parte
do objeto da roda de fora e gira junto) e texturas que se repetem: roda de aço,
madeira de carroceria, para-choque zebrado e lanterna retangular.

Importe depois de chamar comum.geometria(...) no script do caminhão: as rodas
usam EIXO_DIANT, EIXO_TRAS e RAIO_RODA do comum.py.
"""

import math

import bpy
import numpy as np
from mathutils import Vector

import comum
from comum import nova_img, ret


def rodas(M, roda_x, dupla, largura, raio_aro, lados=20, tandem=0.0):
    """Quatro objetos de roda: roda_de, roda_dd e, atrás com rodado duplo,
    roda_te e roda_td (o pneu de dentro, a `dupla` metros para dentro, vai
    junto com o de fora). M precisa de roda, pneu, borracha e chassi; com
    M["flanco"], o pneu ganha ombro e letras no flanco.

    Com `tandem` (6x4), são dois eixos atrás, a essa distância um do outro e
    com EIXO_TRAS no meio: roda_te e roda_td no da frente, roda_te2 e roda_td2
    no de trás. A física continua com um eixo só, em EIXO_TRAS; o CarroVisual
    faz os dois girarem e subirem juntos."""
    kw = dict(mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
              mat_interno=M["chassi"], largura=largura, raio_aro=raio_aro, lados=lados,
              mat_flanco=M.get("flanco"))
    r = comum.RAIO_RODA
    for nome, lado in (("roda_de", -1), ("roda_dd", 1)):
        comum.roda(nome, Vector((lado * roda_x, comum.EIXO_DIANT, r)), lado, **kw)
    tras = [("roda_te", -1, tandem / 2), ("roda_td", 1, tandem / 2)]
    if tandem > 0:
        tras += [("roda_te2", -1, -tandem / 2), ("roda_td2", 1, -tandem / 2)]
    for nome, lado, dy in tras:
        y = comum.EIXO_TRAS + dy
        fora = comum.roda(nome, Vector((lado * roda_x, y, r)), lado, **kw)
        dentro = comum.roda(nome + "_dupla", Vector((lado * (roda_x - dupla), y, r)), lado, **kw)
        bpy.ops.object.select_all(action="DESELECT")
        fora.select_set(True)
        dentro.select_set(True)
        bpy.context.view_layer.objects.active = fora
        bpy.ops.object.join()
        fora.name = nome


def quinta_roda(M, det, y, z, meia_base=0.40):
    """O prato da quinta roda com o pino-rei em (0, y, z): as duas rampas que
    descem para trás e a boca em V no meio. Devolve as peças e põe a boca em
    `det`. `meia_base` é onde começam os mancais, dos lados."""
    partes = [comum.cilindro("quinta_roda", (0, y, z - 0.03), 0.48, 0.06, "Z", M["aco"], 36, suave=True)]
    for lado in (1, -1):
        a, b = sorted((lado * 0.10, lado * 0.36))
        partes.append(comum.solido_extrudado("rampa_quinta", [(y - 0.20, z - 0.055), (y - 0.20, z - 0.002), (y - 0.44, z - 0.002),
                                             (y - 0.76, z - 0.115), (y - 0.76, z - 0.145), (y - 0.42, z - 0.065)], a, b, M["aco"], chanfro=0.0))
        a, b = sorted((lado * meia_base, lado * (meia_base + 0.10)))
        partes.append(comum.caixa("mancal_quinta", (a, y - 0.12, z - 0.23), (b, y + 0.12, z - 0.05), M["chassi"], 0.008))
    boca = [(-0.11, y - 0.465), (0.11, y - 0.465), (0.045, y - 0.05), (0.045, y + 0.03), (-0.045, y + 0.03), (-0.045, y - 0.05)]
    det.face([(x, yy, z + 0.002) for x, yy in boca], M["chassi"])
    return partes


def mola_de_ar(nome, x, y, z0, z1, m, raio=0.055, voltas=6, grossura=0.013):
    """Mangueira de ar em espiral, pendurada de z1 (em cima) até z0."""
    n = voltas * 8
    pontos = [(x + raio * math.cos(2 * math.pi * k / 8), y + raio * math.sin(2 * math.pi * k / 8), z1 + (z0 - z1) * k / n)
              for k in range(n + 1)]
    return comum.tubo(nome, pontos, grossura, m, 4)


def cinta_cabine(x, y0, y1, raio, z, m, sobe=0.020, desce=0.022, largura=0.065):
    """Cinta em volta da cabine (cantos redondos, planta X, Y), que cobre o vão
    entre a metade de baixo e a de cima, na altura z."""
    def volta(x, y0, y1, raio, n=5):
        pts = []
        for cx, cy, g0 in ((x - raio, y1 - raio, 0), (-x + raio, y1 - raio, 90), (-x + raio, y0 + raio, 180), (x - raio, y0 + raio, 270)):
            for k in range(n):
                g = math.radians(g0 + 90 * k / (n - 1))
                pts.append((cx + raio * math.cos(g), cy + raio * math.sin(g)))
        return pts
    cinta = comum.Malha("cinta_cabine")
    fora = volta(x, y0, y1, raio)
    miolo = volta(x - largura, y0 + largura, y1 - largura - 0.003, max(raio - 0.04, 0.01))
    z0, z1 = z - desce, z + sobe
    for i in range(len(fora)):
        (xa, ya), (xb, yb) = fora[i], fora[(i + 1) % len(fora)]
        (xc, yc), (xd, yd) = miolo[i], miolo[(i + 1) % len(fora)]
        cinta.face([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], m)
        cinta.face([(xa, ya, z1), (xb, yb, z1), (xd, yd, z1 + 0.012), (xc, yc, z1 + 0.012)], m)
        cinta.face([(xb, yb, z0), (xa, ya, z0), (xc, yc, z0 - 0.012), (xd, yd, z0 - 0.012)], m)
    return cinta.objeto(40)


def cinta_tanque(det, x0, x1, z0, z1, raio, y, m, meia=0.025, sai=0.008):
    """Cinta que abraça um tanque de cantos redondos (seção X, Z), na altura y."""
    contorno = []
    for cx, cz, g0 in ((x1 - raio, z1 - raio, 0), (x0 + raio, z1 - raio, 90), (x0 + raio, z0 + raio, 180), (x1 - raio, z0 + raio, 270)):
        for k in range(4):
            g = math.radians(g0 + 30 * k)
            contorno.append((cx + (raio + sai) * math.cos(g), cz + (raio + sai) * math.sin(g)))
    n = len(contorno)
    for i in range(n):
        (xa, za), (xb, zb) = contorno[i], contorno[(i + 1) % n]
        det.face([(xa, y - meia, za), (xa, y + meia, za), (xb, y + meia, zb), (xb, y - meia, zb)], m)


def tex_roda(cor_disco, raio_aro, furos=5, fina=False):
    """Roda de aço de caminhão: disco pintado com furos de ventilação e cubo.
    Com `fina`, o desenho é feito com o dobro da resolução e suavizado: furos
    e parafusos saem redondos, sem serrilhado."""
    if fina:
        img = _tex_roda(cor_disco, raio_aro, furos, 1024)
        return img.reshape(256, 4, 256, 4, 4).mean(axis=(1, 3))
    return _tex_roda(cor_disco, raio_aro, furos, 128)


def _tex_roda(cor_disco, raio_aro, furos, n):
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    aro_rel = raio_aro / (comum.RAIO_RODA - 0.005)
    aro = r < aro_rel
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[aro, :3] = cor_disco
    img[aro & (r > aro_rel - 0.05), :3] = np.array(cor_disco) * 0.72
    buracos = (r > 0.36) & (r < 0.48) & (np.cos(ang * furos) > 0.55)
    img[buracos, :3] = (0.03, 0.03, 0.03)
    img[r < 0.24, :3] = (0.30, 0.30, 0.32)
    img[r < 0.10, :3] = (0.55, 0.55, 0.57)
    if n > 128:
        # Rebordo do disco, sulco em volta do cubo e os furos com a borda clara.
        img[(r > aro_rel - 0.075) & (r < aro_rel - 0.055), :3] = np.minimum(np.array(cor_disco) * 1.15, 1.0)
        img[(r > 0.24) & (r < 0.262), :3] = np.array(cor_disco) * 0.45
        img[(r > 0.335) & (r < 0.36), :3] = np.array(cor_disco) * 0.85
    for i in range(8):
        a = i * math.pi / 4
        px, py = c + math.cos(a) * 0.18 * c, c + math.sin(a) * 0.18 * c
        img[np.hypot(xx - px, yy - py) < 2.2 * n / 128, :3] = (0.75, 0.75, 0.77)
    return img


def tex_madeira(cor=(0.55, 0.37, 0.20), tabuas=5, semente=7):
    """Tábuas de madeira com frestas e veios."""
    w, h = 256, 64
    img = nova_img(w, h, cor)
    rng = np.random.default_rng(semente)
    passo = h / tabuas
    for i in range(tabuas):
        y0 = int(i * passo)
        img[y0:int(y0 + passo), :, :3] *= 0.85 + 0.25 * rng.random()
        ret(img, 0, y0, w, y0 + 2, (0.16, 0.10, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    veio = 0.94 + 0.06 * np.sin(xx * 0.21 + np.sin(yy * 0.7) * 3.0)
    img[..., :3] *= veio[..., None]
    return np.clip(img, 0, 1)


def tex_zebrado(cor=(0.70, 0.06, 0.05), fundo=(0.85, 0.85, 0.83)):
    """Faixas inclinadas (para-choque traseiro, plataforma de guincho)."""
    w, h = 256, 32
    img = nova_img(w, h, fundo)
    yy, xx = np.mgrid[0:h, 0:w]
    img[((xx + yy) // 16) % 2 == 0, :3] = cor
    return img


def tex_lanterna():
    """Lanterna retangular direita: freio, seta e ré."""
    w, h = 96, 40
    img = nova_img(w, h, (0.05, 0.05, 0.05))
    ret(img, 3, 3, 46, h - 3, (0.72, 0.04, 0.03))
    ret(img, 49, 3, 72, h - 3, (0.92, 0.42, 0.05))
    ret(img, 75, 3, w - 3, h - 3, (0.82, 0.82, 0.80))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((yy % 6) == 0) & (xx < 46), :3] *= 0.6
    return img


def tex_ambar():
    img = nova_img(32, 16, (0.92, 0.42, 0.05))
    ret(img, 0, 0, 32, 3, (0.95, 0.65, 0.30))
    return img
