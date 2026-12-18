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

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix  # noqa: E402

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


def tex_entulho():
    """Caliça: cinza e bege, com cacos de tijolo."""
    n = 128
    rng = np.random.default_rng(11)
    img = nova_img(n, n, (0.50, 0.46, 0.41))
    grosso = rng.random((16, 16)).repeat(8, 0).repeat(8, 1)
    img[..., :3] *= (0.62 + 0.45 * grosso + 0.22 * rng.random((n, n)))[..., None]
    for _ in range(26):
        x, y = rng.integers(0, n - 14, 2)
        l, a = rng.integers(6, 14), rng.integers(4, 8)
        cor = ((0.52, 0.21, 0.12), (0.74, 0.72, 0.68), (0.30, 0.29, 0.28))[rng.integers(0, 3)]
        ret(img, x, y, x + l, y + a, cor)
        ret(img, x, y + a, x + l, y + a + 1, (0.16, 0.14, 0.12))
    return np.clip(img, 0, 1)


def construir():
    pasta = pasta_temporaria()
    tinta = material("cacamba_tinta", COR, 0.15, 0.55)
    dentro = material("cacamba_dentro", (0.24, 0.17, 0.11), 0.5, 0.65)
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
    casca.face(fd, tinta)
    casca.face(fe[::-1], tinta)
    casca.face(dd[::-1], dentro)
    casca.face(de, dentro)
    for i in (0, 1, 3):       # fundo, frente e traseira
        j = (i + 1) % 4
        casca.face([fe[i], fe[j], fd[j], fd[i]], tinta)
        casca.face([dd[i], dd[j], de[j], de[i]], dentro)
    partes.append(casca.objeto())
    # borda de tubo
    for x in (w - 0.01, -w + 0.01):
        partes.append(caixa("borda", (x - 0.045, -MEIO_TOPO - 0.03, Z_BORDA - 0.035), (x + 0.045, MEIO_TOPO + 0.03, Z_BORDA + 0.045), tinta, 0.012))
    for y in (-MEIO_TOPO, MEIO_TOPO):
        partes.append(caixa("borda_f", (-w, y - 0.045, Z_BORDA - 0.035), (w, y + 0.045, Z_BORDA + 0.045), tinta, 0.012))
    # nervuras das laterais, chapa e pino das correntes
    for lado in (1, -1):
        for y in (-PINO_Y, 0.0, PINO_Y):
            a, b = sorted((lado * (w - 0.005), lado * (w + 0.04)))
            partes.append(caixa("nervura", (a, y - 0.04, Z_FUNDO + 0.02), (b, y + 0.04, Z_BORDA - 0.03), tinta, 0.0))
        for y in (-PINO_Y, PINO_Y):
            a, b = sorted((lado * w, lado * (w + 0.05)))
            partes.append(caixa("chapa_pino", (a, y - 0.10, PINO_Z - 0.10), (b, y + 0.10, PINO_Z + 0.10), aco, 0.0))
            partes.append(cilindro("pino", (lado * (w + 0.08), y, PINO_Z), 0.035, 0.12, "X", aco, 10))
            partes.append(cilindro("cabeca_pino", (lado * (w + 0.135), y, PINO_Z), 0.055, 0.02, "X", aco, 10))
        partes.append(caixa("patim", (lado * 0.55 - 0.06, -MEIO_FUNDO + 0.04, 0.0), (lado * 0.55 + 0.06, MEIO_FUNDO - 0.04, Z_FUNDO + 0.005), aco, 0.0))
    # nervuras da frente e da traseira, inclinadas
    for s in (1, -1):
        for x in (-0.45, 0.45):
            perfil = [(s * MEIO_FUNDO, Z_FUNDO + 0.02), (s * (MEIO_FUNDO + 0.05), Z_FUNDO + 0.02),
                      (s * (MEIO_TOPO + 0.03), Z_BORDA - 0.03), (s * (MEIO_TOPO - 0.02), Z_BORDA - 0.03)]
            partes.append(solido_extrudado("nervura_f", perfil if s > 0 else perfil[::-1], x - 0.04, x + 0.04, tinta, chanfro=0.0))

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
        for y0, y1, z0, z1, m in ((-0.72, -0.07, 0.62, 0.74, nome), (0.07, 0.72, 0.62, 0.74, nome),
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
    nx, ny = 8, 12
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
    for k in range(20):
        i, j = int(rng.integers(1, nx)), int(rng.integers(1, ny))
        tipo = k % 5
        if tipo < 2:
            meia, mt = Vector((0.10, 0.05, 0.045)), tijolo
        elif tipo < 4:
            s = 0.07 + 0.07 * rng.random()
            meia, mt = Vector((s * 1.3, s, s * 0.6)), concreto
        else:
            meia, mt = Vector((0.45, 0.045, 0.018)), madeira
        ob = caixa("caco", -meia, meia, mt, 0.0)
        giro = Matrix.Rotation(rng.random() * 6.28, 4, "Z") @ Matrix.Rotation((rng.random() - 0.5) * 0.9, 4, "Y")
        x = xs[i] * (0.45 if tipo == 4 else 0.85)
        ob.data.transform(Matrix.Translation((x, ys[j] * 0.85, alto(i, j) + 0.01)) @ giro)
        pecas.append(ob)
    ent = unir("entulho", pecas)
    ent.data.transform(Matrix.Translation(-base))
    ent.location = base


if __name__ == "__main__":
    comum.PASTA_MODELOS = os.path.join(comum.RAIZ, "assets", "modelos", "obras")
    executar(NOME, construir, comprimento=4.0, alvo_z=0.7)
