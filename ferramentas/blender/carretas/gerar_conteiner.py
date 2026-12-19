"""Gera o contêiner de 40 pés que o porta-contêiner leva.

Um objeto à parte da carreta: aço corrugado de verdade (as ondas são
geometria), colunas e cantoneiras com os furos das travas, as duas portas
atrás com quatro varões, e a marca do armador pintada por cima das ondas.
Estilo PS2.

O jogo escolhe a cor e o armador:
  materiais "pintura_chapa" e "pintura_lisa"   cinza-claros: o jogo multiplica
                        pela cor do contêiner
  armador_1 … armador_4 as marcas (PORTOMAR, ALISIOS, SALINAS e MARANTA), em
                        branco; só uma aparece por vez

A origem é o centro do fundo, com o comprimento em Z e as portas em +Z, como a
traseira da carreta.

    python3 ferramentas/blender/carretas/gerar_conteiner.py

Saída: assets/modelos/carretas/conteiner.glb
"""

import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, ".."))
import comum  # noqa: E402

comum.geometria(raio_roda=0.5)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import carreta  # noqa: E402
from carreta import caixa_corpo, cilindro_corpo, srgb, tubo_corpo  # noqa: E402
from portomar import BRANCO  # noqa: E402

import bpy  # noqa: E402

NOME = "conteiner"
X, H, Z = 1.219, 2.591, 6.096       # meia largura, altura e meio comprimento
ARMADORES = ("PORTOMAR", "ALISIOS", "SALINAS", "MARANTA")
Y0, Y1 = 0.16, 2.49                 # a chapa da lateral, entre as travessas
# As ondas da lateral: plano de fora, rampa, plano de dentro, rampa.
X_CHAPA, FUNDO = 1.206, 0.036
ONDAS = 43
ZC = Z - 0.16                       # a chapa vai de coluna a coluna
PASSO = 2 * ZC / ONDAS
CANTO = (0.162, 0.118, 0.178)       # cantoneira: largura, altura, comprimento


# O kit da carreta põe o chão em -ALTURA_PINO; aqui o fundo é y = 0.
def cx(nome, a, b, m, chanfro=0.0, segmentos=1):
    d = carreta.ALTURA_PINO
    return caixa_corpo(nome, (a[0], a[1] - d, a[2]), (b[0], b[1] - d, b[2]), m, chanfro, segmentos)


def cil(nome, c, raio, comp, eixo, m, lados=12):
    return cilindro_corpo(nome, (c[0], c[1] - carreta.ALTURA_PINO, c[2]), raio, comp, eixo, m, lados)


def tb(nome, pts, raio, m, lados=6, plano=None):
    return tubo_corpo(nome, [(x, y - carreta.ALTURA_PINO, z) for x, y, z in pts], raio, m, lados, plano)


def p(x, y, z):
    return (x, -z, y)


# ================================================================ texturas

def tex_chapa():
    """A chapa pintada, em cinza-claro para o jogo tingir: uma volta de 2,2 m
    em U, e do fundo ao topo em V. Batidas, riscos, ferrugem embaixo e nas
    soldas."""
    w, h = 512, 512
    rng = np.random.default_rng(11)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    alto = 1 - yy / h                # 0 no fundo, 1 no topo
    img = nova_img(w, h, (0.93, 0.93, 0.93))
    mancha = np.zeros((h, w), dtype=np.float32)
    for _ in range(14):
        a, b = rng.integers(1, 5), rng.integers(1, 5)
        mancha += np.sin(2 * math.pi * (a * xx / w + b * yy / h) + rng.uniform(0, 6.28)) / (a + b)
    img[..., :3] *= (1 + 0.018 * mancha)[..., None]
    # Poeira e escorrido, mais forte embaixo.
    img[..., :3] *= (1 - 0.20 * np.clip(1 - alto / 0.30, 0, 1) ** 1.6)[..., None]
    for _ in range(90):
        x, c = rng.integers(0, w), rng.integers(40, 230)
        y = rng.integers(0, h - c) if rng.random() < 0.5 else 0
        forca = rng.uniform(0.03, 0.11) * (1 - np.arange(c) / c)
        img[y:y + c, x, :3] *= (1 - forca)[:, None]
    # Riscos claros de manobra, na altura da garra e da empilhadeira.
    for _ in range(16):
        x, y, c = rng.integers(0, w), int(h * rng.uniform(0.35, 0.95)), rng.integers(12, 60)
        for k in range(c):
            img[min(y + k // 9, h - 1), (x + k) % w, :3] *= 1.07
    # Ferrugem: pontos com halo, concentrados no fundo.
    for _ in range(46):
        x = rng.integers(0, w)
        y = h * (1 - abs(rng.normal(0, 0.10))) if rng.random() < 0.7 else h * rng.random()
        r = rng.uniform(1.0, 4.2)
        dx = np.minimum(np.abs(xx - x), w - np.abs(xx - x))
        d = np.hypot(dx, (yy - y) * 0.8)
        t = np.clip(1.35 - d / r, 0, 1)[..., None]
        img[..., :3] = img[..., :3] * (1 - t) + np.array((0.46, 0.30, 0.20)) * t
        col = (dx < r * 0.45) & (yy > y) & (yy < y + r * 9)
        img[col, :3] *= np.array((0.93, 0.87, 0.82))
    return np.clip(img, 0, 1)


def tex_codigo():
    """O número do contêiner e o tipo, como no canto de cima das laterais."""
    e = 8
    linhas = ("IHTU 198512 7", "45G1")
    w, h = largura_texto(linhas[0], e) + 2 * e, 18 * e
    img = np.zeros((h, w, 4), dtype=np.float32)
    texto(img, linhas[0], e, e, e, srgb(BRANCO))
    texto(img, linhas[1], w - e - largura_texto(linhas[1], e), 10 * e, e, srgb(BRANCO))
    return img


def tex_pesos():
    """A tabela de pesos da porta."""
    e = 4
    linhas = ("MAX.  24.000 KG", "TARA   3.800 KG", "CARGA 20.200 KG", "VOL.    67.6 M3")
    w, h = largura_texto(linhas[0], e) + 2 * e, 11 * e * len(linhas)
    img = np.zeros((h, w, 4), dtype=np.float32)
    for i, t in enumerate(linhas):
        texto(img, t, e, (2 + 11 * i) * e, e, srgb(BRANCO))
    return img


def materiais():
    pasta = pasta_temporaria()
    png = lambda n, t: salvar_png("conteiner_" + n, t, pasta)
    M = {
        "chapa": material("pintura_chapa", (1, 1, 1), 0.05, 0.55, png("chapa", tex_chapa())),
        "lisa": material("pintura_lisa", (0.80, 0.80, 0.80), 0.05, 0.55),
        "aco": material("aco_cinza", (0.36, 0.37, 0.39), 0.6, 0.45),
        "furo": material("furo", (0.012, 0.012, 0.013), 0.0, 0.9),
        "borracha": material("borracha", (0.025, 0.025, 0.028), 0.0, 0.8),
        "madeira": material("fundo", (0.10, 0.075, 0.055), 0.0, 0.9),
        "placa": material("placa_csc", (0.55, 0.56, 0.57), 0.7, 0.35),
        "codigo": material("codigo", (1, 1, 1), 0.0, 0.5, png("codigo", tex_codigo()), recorte=True),
        "pesos": material("pesos", (1, 1, 1), 0.0, 0.5, png("pesos", tex_pesos()), recorte=True),
    }
    M["nomes"] = []
    for i, n in enumerate(ARMADORES):
        img, prop = carreta.tex_nome(n, BRANCO, inclina=0.0 if i == 0 else 0.16, estencil=i == 0, h=192)
        M["nomes"].append((material("armador_%d" % (i + 1), (1, 1, 1), 0.0, 0.5, png("armador_%d" % (i + 1), img), recorte=True), prop))
    return M


# ================================================================ as ondas

def onda(s):
    """Quanto a chapa entra a s metros do começo, e os pontos em que dobra."""
    plano, rampa = PASSO * 0.26, PASSO * 0.24
    t = s % PASSO
    if t < plano / 2 or t >= PASSO - plano / 2:
        return 0.0
    t -= plano / 2
    if t < rampa:
        return FUNDO * t / rampa
    t -= rampa
    if t < PASSO - plano - 2 * rampa:
        return FUNDO
    return FUNDO * (1 - (t - (PASSO - plano - 2 * rampa)) / rampa)


def dobras(total):
    plano, rampa = PASSO * 0.26, PASSO * 0.24
    pts = {0.0, round(total, 6)}
    for k in range(int(total / PASSO) + 2):
        for d in (plano / 2, plano / 2 + rampa, PASSO - plano / 2 - rampa, PASSO - plano / 2):
            s = k * PASSO + d
            if 0 < s < total:
                pts.add(round(s, 6))
    return sorted(pts)


DOBRAS = dobras(2 * ZC)


def lateral(malha, lado, za, zb, ya, yb, m, sai=0.0, uv=None):
    """Um trecho da lateral, colado nas ondas. uv(z, y) dá a textura; sem ele,
    o trecho inteiro é um quadro lido de fora."""
    zs = [za] + [s - ZC for s in DOBRAS if za + 1e-4 < s - ZC < zb - 1e-4] + [zb]
    for a, b in zip(zs, zs[1:]):
        xa, xb = [lado * (X_CHAPA - onda(z + ZC) + sai) for z in (a, b)]
        q = [(xb, ya, b), (xa, ya, a), (xa, yb, a), (xb, yb, b)]
        if lado < 0:
            q = [q[1], q[0], q[3], q[2]]
        if uv is None:
            u = lambda z: (zb - z) / (zb - za) if lado > 0 else (z - za) / (zb - za)
            t = [(u(z), (y - ya) / (yb - ya)) for _, y, z in q]
        else:
            t = [uv(z, y) for _, y, z in q]
        malha.face([p(*c) for c in q], m, t)


def paredes(M):
    uv = lambda s, y: (s / 2.2, y / H)
    m = Malha("chapas")
    for lado in (1, -1):
        lateral(m, lado, -ZC, ZC, Y0, Y1, M["chapa"], uv=uv)
    # A frente, com as mesmas ondas, um pouco recuada.
    n = 7
    larg = 2 * (X - 0.14)
    esc = n * PASSO / larg
    ss = dobras(n * PASSO)
    zf = lambda s: -(Z - 0.035 - onda(s) * 1.2)
    for a, b in zip(ss, ss[1:]):
        xa, xb = a / esc - larg / 2, b / esc - larg / 2
        q = [(xb, Y0, zf(b)), (xa, Y0, zf(a)), (xa, Y1, zf(a)), (xb, Y1, zf(b))]
        m.face([p(*c) for c in q], M["chapa"], [uv(c[0] + 1.0, c[1]) for c in q])
    # O teto: ondas rasas, atravessadas.
    k = ONDAS
    xt = X - 0.055
    ss = dobras(2 * ZC)
    yt = lambda s: H - 0.030 - onda(s) * 0.5
    for a, b in zip(ss, ss[1:]):
        q = [(-xt, yt(b), b - ZC), (xt, yt(b), b - ZC), (xt, yt(a), a - ZC), (-xt, yt(a), a - ZC)]
        m.face([p(*c) for c in q], M["chapa"], [(c[2] / 2.2, 0.55 + c[0] * 0.3) for c in q])
    # O fundo, que se vê por baixo do esqueleto da carreta.
    q = [(-X + 0.05, 0.10, -Z + 0.1), (X - 0.05, 0.10, -Z + 0.1), (X - 0.05, 0.10, Z - 0.1), (-X + 0.05, 0.10, Z - 0.1)]
    m.face([p(*c) for c in q], M["madeira"])
    return [m.objeto(angulo_suave=12)]


def estrutura(M):
    """Cantoneiras, colunas, travessas e as vigas do fundo."""
    partes = []
    lx, ly, lz = CANTO
    furos = Malha("furos")
    def oval(c, u, v, ru, rv):
        pts = [tuple(c[i] + ru * math.cos(g) * u[i] + rv * math.sin(g) * v[i] for i in range(3))
               for g in np.linspace(0, 2 * math.pi, 13)[:-1]]
        furos.face([p(*q) for q in pts], M["furo"])
    for sx in (1, -1):
        for sz in (1, -1):
            for y in (0.0, H - ly):
                a, b = sorted((sx * (X - lx), sx * X))
                c, d = sorted((sz * (Z - lz), sz * Z))
                partes.append(cx("cantoneira", (a, y, c), (b, y + ly, d), M["lisa"], 0.010))
                meio = (sx * (X - lx / 2), y + ly / 2, sz * (Z - lz / 2))
                # Furo do lado, da ponta e o de cima (ou o de baixo, da trava).
                oval((sx * (X + 0.0015), meio[1], meio[2]), (0, 0, -sx), (0, 1, 0), 0.040, 0.028)
                oval((meio[0], meio[1], sz * (Z + 0.0015)), (sz, 0, 0), (0, 1, 0), 0.034, 0.028)
                if y > 0:
                    oval((meio[0], H + 0.0015, meio[2]), (1, 0, 0), (0, 0, -1), 0.032, 0.062)
                else:
                    oval((meio[0], -0.0015, meio[2]), (1, 0, 0), (0, 0, 1), 0.032, 0.062)
            # Colunas.
            a, b = sorted((sx * (X - 0.145), sx * (X - 0.004)))
            c, d = sorted((sz * (Z - 0.165), sz * (Z - 0.010)))
            partes.append(cx("coluna", (a, ly - 0.01, c), (b, H - ly + 0.01, d), M["lisa"], 0.012))
        # Travessas de baixo e de cima, ao longo da lateral.
        a, b = sorted((sx * (X - 0.055), sx * (X - 0.002)))
        partes.append(cx("travessa_baixo", (a, 0.020, -Z + lz - 0.01), (b, Y0 + 0.006, Z - lz + 0.01), M["lisa"], 0.006))
        a, b = sorted((sx * (X - 0.065), sx * (X - 0.004)))
        partes.append(cx("travessa_cima", (a, Y1 - 0.006, -Z + lz - 0.01), (b, H - 0.018, Z - lz + 0.01), M["lisa"], 0.006))
    for sz in (1, -1):
        c, d = sorted((sz * (Z - 0.10), sz * (Z - 0.008)))
        partes.append(cx("soleira", (-X + lx - 0.01, 0.015, c), (X - lx + 0.01, Y0 + 0.004, d), M["lisa"], 0.006))
        partes.append(cx("verga", (-X + lx - 0.01, Y1 - 0.02, c), (X - lx + 0.01, H - 0.012, d), M["lisa"], 0.006))
    for z in np.linspace(-Z + 0.55, Z - 0.55, 14):
        partes.append(cx("viga_fundo", (-X + 0.05, 0.022, z - 0.03), (X - 0.05, 0.11, z + 0.03), M["lisa"]))
    partes.append(furos.objeto())
    return partes


def portas(M, det):
    """As duas folhas, com quatro varões, manoplas, dobradiças e a vedação."""
    partes = []
    zp = Z - 0.055                   # face das folhas
    ya, yb = Y0 + 0.015, Y1 - 0.030
    meia = X - 0.150
    partes.append(cx("vedacao", (-meia, ya - 0.01, Z - 0.12), (meia, yb + 0.01, zp - 0.030), M["borracha"]))
    for lado in (1, -1):
        x0, x1 = 0.010, meia - 0.012
        def folha(nome, xa, xb, y0, y1, z0, z1, m, ch=0.0):
            a, b = sorted((lado * xa, lado * xb))
            partes.append(cx(nome, (a, y0, z0), (b, y1, z1), m, ch))
        # Quadro da folha e a chapa, com três frisos deitados que saltam.
        folha("folha", x0, x1, ya, yb, zp - 0.05, zp - 0.022, M["lisa"])
        for xa, xb in ((x0, x0 + 0.07), (x1 - 0.07, x1)):
            folha("quadro", xa, xb, ya, yb, zp - 0.04, zp, M["lisa"], 0.005)
        for y0 in (ya, yb - 0.08):
            folha("quadro", x0, x1, y0, y0 + 0.08, zp - 0.04, zp - 0.001, M["lisa"], 0.005)
        alt = (yb - ya - 0.16) / 5
        for k in range(5):
            y = ya + 0.08 + alt * k
            a, b = sorted((lado * (x0 + 0.07), lado * (x1 - 0.07)))
            # Almofada: sobe em rampa, plana no meio.
            q = [(y + 0.02, zp - 0.022), (y + 0.075, zp - 0.002), (y + alt - 0.075, zp - 0.002), (y + alt - 0.02, zp - 0.022)]
            for (y0, z0), (y1, z1) in zip(q, q[1:]):
                det.face([p(a, y0, z0), p(b, y0, z0), p(b, y1, z1), p(a, y1, z1)], M["chapa"],
                         [(a / 2.2, y0 / H), (b / 2.2, y0 / H), (b / 2.2, y1 / H), (a / 2.2, y1 / H)])
        # Varões: dois por folha, com guias, came em cima e embaixo, e a manopla.
        for i, x in enumerate((0.235, 0.800)):
            v = lado * x
            partes.append(cil("varao", (v, (Y0 + Y1) / 2 - 0.01, zp + 0.026), 0.017, Y1 - Y0 + 0.10, "Y", M["aco"], 8))
            for y in (Y0 - 0.03, Y1 + 0.005):
                partes.append(cx("came", (v - 0.045, y - 0.03, zp + 0.004), (v + 0.045, y + 0.03, zp + 0.046), M["aco"], 0.006))
            for y in (0.55, 1.05, 1.65, 2.12):
                partes.append(cx("guia", (v - 0.04, y - 0.022, zp - 0.004), (v + 0.04, y + 0.022, zp + 0.044), M["lisa"], 0.005))
            # As manoplas de cada folha apontam uma para a outra.
            y, s = 1.14 + 0.16 * i, lado * (1 - 2 * i)
            partes.append(tb("manopla", [(v, y, zp + 0.030), (v + s * 0.05, y, zp + 0.046), (v + s * 0.40, y - 0.02, zp + 0.046)], 0.012, M["aco"], 5, plano=(0, 1, 0)))
            partes.append(cx("trinco", (v + s * 0.36 - 0.03, y - 0.06, zp - 0.004), (v + s * 0.36 + 0.03, y + 0.02, zp + 0.040), M["lisa"], 0.005))
        for y in (0.36, 0.95, 1.62, 2.25):
            folha("dobradica", x1 - 0.05, x1 + 0.055, y - 0.055, y + 0.055, zp - 0.02, zp + 0.020, M["aco"], 0.004)
    # Placa de inspeção, na folha da esquerda.
    partes.append(cx("placa_csc", (-0.66, 0.60, zp - 0.004), (-0.40, 0.80, zp + 0.006), M["placa"]))
    def quadro(xa, xb, y0, y1, m):
        det.face([p(xa, y0, zp + 0.003), p(xb, y0, zp + 0.003), p(xb, y1, zp + 0.003), p(xa, y1, zp + 0.003)], m, [(0, 0), (1, 0), (1, 1), (0, 1)])
    quadro(0.29, 0.76, 2.06, 2.06 + 0.47 * 18 / 79, M["codigo"])
    quadro(0.30, 0.76, 1.50, 1.50 + 0.46 * 44 / 91, M["pesos"])
    return partes


def marcas(M):
    """Código nas laterais, comum a todos, e o armador, um objeto por marca."""
    cod = Malha("codigos")
    for lado in (1, -1):
        c = -lado * (ZC - 1.15)      # no alto, à direita de quem olha
        lateral(cod, lado, c - 0.85, c + 0.85, 2.00, 2.00 + 1.70 * 18 / 79, M["codigo"], sai=0.003)
    for i, (m, prop) in enumerate(M["nomes"]):
        alt = 1.12
        comp = alt * prop
        ml = Malha("armador_%d" % (i + 1))
        for lado in (1, -1):
            c = lado * 0.9           # um pouco para a esquerda, livre do código
            lateral(ml, lado, c - comp / 2, c + comp / 2, 0.72, 0.72 + alt, m, sai=0.003)
        ml.objeto(angulo_suave=12).name = "armador_%d" % (i + 1)
    return cod.objeto(angulo_suave=12)


def construir():
    M = materiais()
    det = Malha("detalhes")
    partes = paredes(M) + estrutura(M) + portas(M, det) + [marcas(M), det.objeto(angulo_suave=12)]
    unir("caixa", partes)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    tris = 0
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            tris += len(o.data.loop_triangles)
    print("%s: %d triângulos" % (NOME, tris))
    saida = os.path.join(comum.RAIZ, "assets", "modelos", "carretas", NOME + ".glb")
    bpy.ops.export_scene.gltf(filepath=saida, export_format="GLB", export_yup=True, export_apply=True, export_image_format="AUTO")
    print("Exportado:", saida)
