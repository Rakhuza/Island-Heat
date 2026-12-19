"""Gera a caçamba de entulho de 5 m³ que o poliguindaste (Imbuia Angico) leva.

Caçamba de chapa em forma de barco: fundo curto, frente e traseira inclinadas,
laterais retas com nervuras, borda de tubo, quatro pinos onde prendem as
correntes, dois patins embaixo e faixas refletivas. Origem no centro do fundo,
no chão; comprida em Y. O nó "entulho" é o monte (origem no fundo), que o jogo
mostra conforme a carga. Estilo PS2.

    blender --background --python ferramentas/blender/obras/gerar_cacamba_entulho.py [-- --previa]

Saída: assets/modelos/obras/cacamba_entulho.glb
"""

import math
import os
import sys
from functools import partial

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix  # noqa: E402

cilindro = partial(comum.cilindro, suave=True)   # tudo o que é redondo, sem facetas

NOME = "cacamba_entulho"
COR = (0.78, 0.46, 0.02)       # amarelo de obra
# Medidas que o ModeloPoliguindaste copia.
MEIA_LARGURA = 0.86
MEIO_FUNDO = 0.84              # meio comprimento embaixo
MEIO_TOPO = 1.44               # e na borda
Z_FUNDO = 0.08
Z_BORDA = 1.24
PINO_Y, PINO_Z = 0.80, 0.98    # onde as correntes prendem
PINO_X = 0.97


def tex_faixa():
    """Faixa refletiva vermelha e branca."""
    w, h = 256, 24
    img = nova_img(w, h, (0.88, 0.88, 0.86))
    for x in range(0, w, 64):
        ret(img, x, 0, x + 32, h, (0.72, 0.05, 0.04))
    return img


def tex_nome():
    return tex_letreiro("ENTULHO 5 M3", 4, (0.05, 0.05, 0.06))


def tex_numero():
    return tex_letreiro("27", 6, (0.05, 0.05, 0.06))


def ruido(rng, n, k):
    """Ruído macio de k x k pontos numa imagem n x n, que emenda nas bordas."""
    g = rng.random((k, k))
    t = np.arange(n) * k / n
    i, f = t.astype(int), t % 1.0
    f = f * f * (3 - 2 * f)
    j = (i + 1) % k
    linhas = g[:, i] * (1 - f) + g[:, j] * f
    return linhas[i] * (1 - f)[:, None] + linhas[j] * f[:, None]


def tex_tinta():
    """Pintura de caçamba batida: riscos, e ferrugem embaixo e junto da borda."""
    n = 256
    rng = np.random.default_rng(21)
    img = nova_img(n, n, tuple(c ** (1 / 2.2) for c in COR))     # a figura é sRGB; COR, linear
    img[..., :3] *= (0.90 + 0.16 * ruido(rng, n, 5) + 0.04 * ruido(rng, n, 40))[..., None]
    v = 1 - np.arange(n)[:, None] / n          # 0 embaixo, 1 na borda
    mancha = 0.55 * ruido(rng, n, 9) + 0.30 * ruido(rng, n, 24) + 0.15 * ruido(rng, n, 70)
    gasto = mancha + 0.26 * np.clip(1 - v / 0.14, 0, 1) + 0.12 * np.clip((v - 0.86) / 0.14, 0, 1)
    img[gasto > 0.725, :3] = (0.72, 0.50, 0.16)
    img[gasto > 0.745, :3] = (0.40, 0.23, 0.13)
    for _ in range(26):                        # riscos de pá e de corrente
        x, y, c = rng.integers(0, n - 50), rng.integers(40, n - 12), rng.integers(8, 44)
        ang = (rng.random() - 0.5) * 0.9
        for k in range(c):
            img[int(y + k * ang) % n, x + k, :3] = (0.74, 0.55, 0.16)
    return np.clip(img, 0, 1)


def tex_dentro():
    """Chapa por dentro: ferrugem, pó e riscos claros."""
    n = 128
    rng = np.random.default_rng(22)
    img = nova_img(n, n, (0.27, 0.18, 0.11))
    img[..., :3] *= (0.60 + 0.55 * ruido(rng, n, 7) + 0.25 * ruido(rng, n, 30))[..., None]
    for _ in range(24):
        x, y, c = rng.integers(0, n), rng.integers(0, n - 40), rng.integers(10, 40)
        img[y:y + c, x, :3] *= 1.5
    return np.clip(img, 0, 1)


def tex_entulho():
    """Caliça: pó cinza e bege com pedrinhas, e cacos de tijolo e de reboco."""
    n = 256
    rng = np.random.default_rng(11)
    img = nova_img(n, n, (0.47, 0.43, 0.38))
    img[..., :3] *= (0.62 + 0.40 * ruido(rng, n, 7) + 0.26 * ruido(rng, n, 34) + 0.16 * rng.random((n, n)))[..., None]
    yy, xx = np.mgrid[0:n, 0:n]
    for k in range(230):
        x, y = rng.random(2) * n
        grande = k < 60
        a, b = (rng.uniform(4, 8), rng.uniform(3, 5)) if grande else (rng.uniform(1.5, 3.2), rng.uniform(1.2, 2.6))
        cor = np.array(((0.46, 0.18, 0.10), (0.68, 0.66, 0.61), (0.30, 0.29, 0.28), (0.52, 0.24, 0.15))[rng.integers(0, 4)]) * rng.uniform(0.8, 1.1)
        g = rng.random() * 3.14
        dx, dy = (xx - x + n / 2) % n - n / 2, (yy - y + n / 2) % n - n / 2
        u, v = dx * np.cos(g) + dy * np.sin(g), -dx * np.sin(g) + dy * np.cos(g)
        sombra = (np.abs(u - 0.8) < a + 0.6) & (np.abs(v + 1.0) < b + 0.6)
        caco = (np.abs(u) < a) & (np.abs(v) < b) & (np.abs(u) / a + np.abs(v) / b < 1.5)
        img[sombra, :3] *= 0.55
        img[caco, :3] = cor
    return np.clip(img, 0, 1)


def construir():
    pasta = pasta_temporaria()
    tinta = material("cacamba_tinta", COR, 0.15, 0.55)
    chapa = material("cacamba_chapa", (1, 1, 1), 0.15, 0.58, salvar_png("entulho_tinta", tex_tinta(), pasta))
    dentro = material("cacamba_dentro", (1, 1, 1), 0.4, 0.70, salvar_png("entulho_dentro", tex_dentro(), pasta))
    aco = material("aco_escuro", (0.10, 0.10, 0.11), 0.6, 0.5)
    faixa = material("refletivo", (1, 1, 1), 0.1, 0.35, salvar_png("entulho_faixa", tex_faixa(), pasta))
    nome = material("letreiro_entulho", (1, 1, 1), 0.0, 0.6, salvar_png("entulho_nome", tex_nome(), pasta), recorte=True)
    numero = material("numero_entulho", (1, 1, 1), 0.0, 0.6, salvar_png("entulho_numero", tex_numero(), pasta), recorte=True)
    monte = material("entulho", (1, 1, 1), 0.0, 1.0, salvar_png("entulho_monte", tex_entulho(), pasta))
    tijolo = material("tijolo", (0.42, 0.13, 0.06), 0.0, 0.95)
    concreto = material("concreto", (0.42, 0.41, 0.39), 0.0, 0.95)
    madeira = material("madeira_velha", (0.36, 0.23, 0.12), 0.0, 0.9)

    partes = []
    w, e = MEIA_LARGURA, 0.04

    def secao(x, folga, z0):
        """Trapézio da lateral (Y, Z), no plano x."""
        return [Vector((x, -(MEIO_FUNDO - folga), z0)), Vector((x, MEIO_FUNDO - folga, z0)),
                Vector((x, MEIO_TOPO - folga, Z_BORDA)), Vector((x, -(MEIO_TOPO - folga), Z_BORDA))]

    casca = Malha("casca")
    fd, fe = secao(w, 0.0, Z_FUNDO), secao(-w, 0.0, Z_FUNDO)
    dd, de = secao(w - e, e, Z_FUNDO + e), secao(-w + e, e, Z_FUNDO + e)
    ao_longo = lambda q: [((p.y + MEIO_TOPO) / (2 * MEIO_TOPO), (p.z - Z_FUNDO) / (Z_BORDA - Z_FUNDO)) for p in q]
    de_frente = lambda q: [((p.x + w) / (2 * w), (p.z - Z_FUNDO) / (Z_BORDA - Z_FUNDO)) for p in q]
    deitado = lambda q: [((p.x + w) / (2 * w), (p.y + MEIO_TOPO) / (2 * MEIO_TOPO)) for p in q]

    def lado_da_casca(q, m, uv):
        casca.face(q, m, uv(q))
    lado_da_casca(fd, chapa, ao_longo)
    lado_da_casca(fe[::-1], chapa, ao_longo)
    lado_da_casca(dd[::-1], dentro, ao_longo)
    lado_da_casca(de, dentro, ao_longo)
    for i in (0, 1, 3):       # fundo, frente e traseira
        j = (i + 1) % 4
        uv = deitado if i == 0 else de_frente
        lado_da_casca([fe[i], fe[j], fd[j], fd[i]], chapa, uv)
        lado_da_casca([dd[i], dd[j], de[j], de[i]], dentro, uv)
    partes.append(casca.objeto())
    # borda de tubo
    for x in (w - 0.01, -w + 0.01):
        partes.append(solido_extrudado("borda", [(-MEIO_TOPO - 0.045, Z_BORDA - 0.035), (MEIO_TOPO + 0.045, Z_BORDA - 0.035), (MEIO_TOPO + 0.045, Z_BORDA + 0.045), (-MEIO_TOPO - 0.045, Z_BORDA + 0.045)],
                                       x - 0.045, x + 0.045, tinta, chanfro=0.022, segmentos=2))
    for y in (-MEIO_TOPO, MEIO_TOPO):
        partes.append(solido_extrudado("borda_f", [(y - 0.041, Z_BORDA - 0.032), (y + 0.041, Z_BORDA - 0.032), (y + 0.041, Z_BORDA + 0.041), (y - 0.041, Z_BORDA + 0.041)],
                                       -w + 0.005, w - 0.005, tinta, chanfro=0.020, segmentos=2))
        # reforço dos cantos, por cima da solda
        for x in (-w + 0.01, w - 0.01):
            partes.append(caixa("canto", (x - 0.052, y - 0.052 if y < 0 else y - 0.09, Z_BORDA - 0.045), (x + 0.052, y + 0.09 if y < 0 else y + 0.052, Z_BORDA + 0.050), tinta, 0.014))
    # quina de aço embaixo, em volta do fundo
    for lado in (1, -1):
        a, b = sorted((lado * (w - 0.03), lado * (w + 0.008)))
        partes.append(caixa("quina", (a, -MEIO_FUNDO - 0.012, Z_FUNDO - 0.006), (b, MEIO_FUNDO + 0.012, Z_FUNDO + 0.030), tinta, 0.004))
    # nervuras das laterais, chapa e pino das correntes
    for lado in (1, -1):
        for y in (-PINO_Y, 0.0, PINO_Y):
            a, b = sorted((lado * (w - 0.005), lado * (w + 0.04)))
            partes.append(caixa("nervura", (a, y - 0.04, Z_FUNDO + 0.02), (b, y + 0.04, Z_BORDA - 0.03), tinta, 0.010))
        for y in (-PINO_Y, PINO_Y):
            a, b = sorted((lado * w, lado * (w + 0.05)))
            partes.append(caixa("chapa_pino", (a, y - 0.10, PINO_Z - 0.10), (b, y + 0.10, PINO_Z + 0.10), aco, 0.010))
            for dy in (-0.075, 0.075):
                for dz in (-0.075, 0.075):
                    partes.append(cilindro("parafuso", (lado * (w + 0.054), y + dy, PINO_Z + dz), 0.013, 0.012, "X", tinta, 6))
            partes.append(cilindro("pino", (lado * (w + 0.08), y, PINO_Z), 0.035, 0.12, "X", aco, 16))
            partes.append(cilindro("cabeca_pino", (lado * (w + 0.135), y, PINO_Z), 0.055, 0.02, "X", aco, 18))
        # patim de pontas viradas, para arrastar no chão
        x, f = lado * 0.55, MEIO_FUNDO
        partes.append(solido_extrudado("patim", [(-f + 0.10, 0.0), (f - 0.10, 0.0), (f - 0.02, 0.045), (f - 0.02, Z_FUNDO + 0.005), (-f + 0.02, Z_FUNDO + 0.005), (-f + 0.02, 0.045)],
                                       x - 0.06, x + 0.06, aco, chanfro=0.006, segmentos=1))
    # nervuras da frente e da traseira, inclinadas
    for s in (1, -1):
        for x in (-0.45, 0.45):
            perfil = [(s * MEIO_FUNDO, Z_FUNDO + 0.02), (s * (MEIO_FUNDO + 0.05), Z_FUNDO + 0.02),
                      (s * (MEIO_TOPO + 0.03), Z_BORDA - 0.03), (s * (MEIO_TOPO - 0.02), Z_BORDA - 0.03)]
            partes.append(solido_extrudado("nervura_f", perfil if s > 0 else perfil[::-1], x - 0.04, x + 0.04, tinta, chanfro=0.010, segmentos=1))

    det = Malha("detalhes")

    def na_ponta(s, x0, x1, z0, z1, m, sai=0.004):
        """Retângulo colado na chapa inclinada da frente (s=1) ou de trás."""
        incl = (MEIO_TOPO - MEIO_FUNDO) / (Z_BORDA - Z_FUNDO)
        y = lambda z: s * (MEIO_FUNDO + incl * (z - Z_FUNDO) + sai)
        q = [(x0, y(z0), z0), (x1, y(z0), z0), (x1, y(z1), z1), (x0, y(z1), z1)]
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if s > 0:
            det.face(q[::-1], m, [(1 - u, v) for u, v in uv][::-1])
        else:
            det.face(q, m, uv)
    for s in (1, -1):
        na_ponta(s, -0.40, 0.40, 1.04, 1.13, faixa)
        na_ponta(s, -0.82, -0.50, 1.04, 1.13, faixa)
        na_ponta(s, 0.50, 0.82, 1.04, 1.13, faixa)
        na_ponta(s, -0.17, 0.17, 0.60, 0.88, numero)
    for lado in (1, -1):
        x = lado * (w + 0.004)
        for y0, y1, z0, z1, m in ((-0.70, -0.10, 0.62, 0.73, nome), (0.10, 0.70, 0.62, 0.73, nome),
                                  (-0.72, -0.07, 0.24, 0.32, faixa), (0.07, 0.72, 0.24, 0.32, faixa)):
            q = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
            if lado > 0:
                det.face(q, m, uv)
            else:
                det.face(q[::-1], m, [(1 - u, v) for u, v in uv][::-1])
    partes.append(det.objeto())
    unir("cacamba_entulho", partes)

    # ---------------------------------------------- o monte
    rng = np.random.default_rng(8)
    base = Vector((0, 0, Z_FUNDO + e))
    nx, ny = 10, 16
    xs = np.linspace(-(w - e - 0.005), w - e - 0.005, nx + 1)
    ys = np.linspace(-(MEIO_TOPO - 0.10), MEIO_TOPO - 0.10, ny + 1)
    sobra = rng.random((nx + 1, ny + 1)) * 0.10

    def alto(i, j):
        u, v = xs[i] / w, ys[j] / MEIO_TOPO
        borda = i in (0, nx) or j in (0, ny)
        return 1.10 + 0.36 * (1 - u * u) * (1 - v * v) + (0 if borda else sobra[i, j])
    m = Malha("monte")
    for i in range(nx):
        for j in range(ny):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            m.face([(xs[a], ys[b], alto(a, b)) for a, b in q], monte, [(xs[a] * 0.9, ys[b] * 0.9) for a, b in q])
    pecas = [m.objeto(20)]
    for k in range(30):
        i, j = int(rng.integers(1, nx)), int(rng.integers(1, ny))
        tipo = k % 5
        if tipo < 2:
            meia, mt = Vector((0.10, 0.05, 0.045)), tijolo
        elif tipo < 4:
            s = 0.05 + 0.07 * rng.random()
            meia, mt = Vector((s * 1.3, s, s * 0.6)), concreto
        else:
            meia, mt = Vector((0.40, 0.045, 0.018)), madeira
        ob = caixa("caco", -meia, meia, mt, 0.0)
        if tipo in (2, 3):      # caco de concreto: quebrado, não uma caixa
            for v in ob.data.vertices:
                v.co += Vector([(rng.random() - 0.5) * 0.7 * c for c in meia])
        elif k % 10 == 1:       # meio tijolo
            for v in ob.data.vertices:
                if v.co.x > 0:
                    v.co.x = 0.02 + 0.03 * rng.random()
        # a madeira vai mais ao comprido, para não atravessar a chapa
        z = math.pi / 2 + (rng.random() - 0.5) * 1.3 if tipo == 4 else rng.random() * 6.28
        giro = Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation((rng.random() - 0.5) * (0.5 if tipo == 4 else 0.9), 4, "Y")
        x, y = xs[i] * (0.50 if tipo == 4 else 0.82), ys[j] * (0.55 if tipo == 4 else 0.85)
        i, j = int(np.abs(xs - x).argmin()), int(np.abs(ys - y).argmin())
        ob.data.transform(Matrix.Translation((x, y, alto(i, j) + 0.015)) @ giro)
        pecas.append(ob)
    # vergalhões tortos
    for x, y, g in ((-0.30, 0.45, 0.6), (0.38, -0.35, 2.3)):
        d = Vector((math.cos(g), math.sin(g), 0))
        c = Vector((x, y, alto(int(np.abs(xs - x).argmin()), int(np.abs(ys - y).argmin())) - 0.03))
        pecas.append(tubo("vergalhao", [c - 0.22 * d, c + Vector((0, 0, 0.09)), c + 0.20 * d + Vector((0, 0, 0.15)), c + 0.36 * d + Vector((0, 0, 0.10))], 0.009, aco, 5))
    ent = unir("entulho", pecas)
    ent.data.transform(Matrix.Translation(-base))
    ent.location = base


if __name__ == "__main__":
    comum.PASTA_MODELOS = os.path.join(comum.RAIZ, "assets", "modelos", "obras")
    executar(NOME, construir, comprimento=4.0, alvo_z=0.7)
