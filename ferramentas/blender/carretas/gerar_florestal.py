"""Gera a florestal Araponga: o semirreboque de três eixos que leva toras.

Esqueleto verde, sem assoalho: duas longarinas com oito mesas (uma travessa e
dois fueiros altos cada), painel de tela atrás da cabine com o emblema da
Araponga e tábuas de proteção lateral com o nome. A carga são oito feixes de
eucalipto, em quatro baias de duas camadas, presos por catracas. As toras são
assentadas uma a uma sobre as de baixo, então cada baia é diferente. Estilo PS2.

O jogo mexe em alguns objetos do .glb:
  feixe_1 … feixe_8     os feixes, com a origem no meio do fundo deles: 1 a 4
                        são a camada de baixo, da frente para trás; 5 a 8, a de
                        cima. Aparecem conforme a grua os põe
  cinta_1 … cinta_4     as cintas de cada baia, para quando ela está cheia
  pes, lanternas, roda_<eixo><e|d>  como na cegonha

Gera também a colisão (veiculos/dados/carretas/florestal_colisao.tscn).

    python3 ferramentas/blender/carretas/gerar_florestal.py [-- --previa]
    blender --background --python ferramentas/blender/carretas/gerar_florestal.py [-- --previa]

Saída: assets/modelos/carretas/florestal.glb e a colisão.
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
from araponga import CREME, VERDE, sombra, tex_emblema, tex_nome  # noqa: E402
from carreta import W, bl, caixa_corpo, cilindro_corpo, dos_dois_lados, perfil, tubo_corpo  # noqa: E402
import caminhao  # noqa: E402

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

NOME = "florestal"
EIXOS = (8.3, 9.55, 10.8)
Y_RODA = -0.80
Z_F, Z_T = -0.55, 12.05
Y_VIGA = -0.28                      # fundo das longarinas
Y_QUADRO = 0.06                     # topo das longarinas
Y_MESA = 0.22                       # topo das mesas: onde as toras assentam
Y_FUEIRO = 2.42                     # ponta dos fueiros (3,7 m do chão)
X_FUEIRO = 1.135                    # face de dentro dos fueiros
L_PAINEL = 1.16                     # meia largura do painel: cobre as toras e não encosta na cabine
BAIAS = 4                           # cada uma com uma pilha de toras
Z0 = -0.28                          # começo da primeira baia
ALTURA_BAIXO = 1.02                 # até onde vai a camada de baixo
ALTURA_CIMA = 2.02                  # e a de cima, nos lados (no meio, abaulada)


def medir(**novas):
    """Troca as medidas acima, pelo nome, e refaz as que saem delas: o passo e o
    meio das baias, o comprimento das toras, as mesas e as cintas (MESAS e
    CINTAS, em Z, também podem ser dadas)."""
    g = globals()
    for nome, valor in novas.items():
        assert nome in g or nome in ("MESAS", "CINTAS"), nome
        g[nome] = valor
    g["PASSO"] = (Z_T - 0.05 - Z0) / BAIAS
    g["TORA"] = PASSO - 0.10
    g["CENTROS"] = [Z0 + PASSO * (i + 0.5) for i in range(BAIAS)]
    g["MESAS"] = novas.get("MESAS") or [c + d for c in CENTROS for d in (-0.88, 0.88)]
    g["CINTAS"] = novas.get("CINTAS") or CENTROS


medir()


# ================================================================ texturas

def tex_casca():
    """Casca de eucalipto: lisa, creme-acinzentada, com tiras soltas escuras.
    U é o comprimento da tora, V é a volta."""
    w, h = 256, 128
    rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:h, 0:w]
    img = nova_img(w, h, (0.64, 0.55, 0.44))
    veio = np.sin(yy * 0.42 + 1.8 * np.sin(xx * 0.030 + yy * 0.05)) * 0.5 + np.sin(yy * 1.1 + xx * 0.02) * 0.3
    img[..., :3] *= (1.0 + 0.07 * veio)[..., None]
    for _ in range(34):
        x, y = rng.integers(0, w), rng.integers(0, h)
        c, g = rng.integers(40, 170), rng.integers(1, 6)
        tom = np.array([(0.36, 0.26, 0.19), (0.47, 0.37, 0.29), (0.76, 0.68, 0.56)][rng.integers(0, 3)])
        for k in range(c):
            px = (x + k) % w
            e = max(1, int(g * math.sin(math.pi * (k + 1) / (c + 1)) + 0.5))
            for q in range(e):
                py = (y + q + int(1.5 * math.sin(k * 0.06))) % h
                img[py, px, :3] = img[py, px, :3] * 0.35 + tom * 0.65
    return np.clip(img, 0, 1)


def tex_topos():
    """Quatro topos de tora cortada (2 × 2): anéis, rachaduras e a casca."""
    n = 128
    rng = np.random.default_rng(9)
    img = nova_img(2 * n, 2 * n, (0.30, 0.22, 0.16))
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for k in range(4):
        cx, cy = n / 2 + rng.uniform(-7, 7), n / 2 + rng.uniform(-7, 7)
        x, y = (xx + 0.5 - cx) / (n / 2), (yy + 0.5 - cy) / (n / 2)
        r, g = np.hypot(x, y), np.arctan2(y, x)
        rr = r * (1 + 0.05 * np.sin(3 * g + k) + 0.03 * np.sin(5 * g + 2 * k))
        borda = np.hypot(xx + 0.5 - n / 2, yy + 0.5 - n / 2) / (n / 2)
        claro, cerne = np.array((0.86, 0.71, 0.50)), np.array((0.70, 0.44, 0.29))
        t = np.clip((0.62 - rr) / 0.16, 0, 1)[..., None]
        cor = claro * (1 - t) + cerne * t
        cor = cor * (1 + 0.075 * np.sin(rr * 46 + k))[..., None]
        for _ in range(4):
            a = rng.uniform(-math.pi, math.pi)
            dif = np.abs((g - a + math.pi) % (2 * math.pi) - math.pi)
            racha = (dif * r < 0.016 * (1.1 - r)) & (r < rng.uniform(0.45, 0.85))
            cor[racha] *= 0.45
        cor[borda > 0.90] = (0.36, 0.27, 0.20)
        i, j = divmod(k, 2)
        img[i * n:(i + 1) * n, j * n:(j + 1) * n, :3] = cor
    return np.clip(img, 0, 1)


def tex_tela():
    """Tela de aço do painel da frente, em losangos."""
    n = 128
    yy, xx = np.mgrid[0:n, 0:n]
    img = np.zeros((n, n, 4), dtype=np.float32)
    fio = (((xx + yy) % 16) < 3) | (((xx - yy) % 16) < 3)
    img[fio] = (*sombra(tuple(c * 0.8 for c in VERDE)), 1)
    return img


def tex_tabua_nome(fundo=CREME, borda=VERDE, risco=(0.58, 0.49, 0.37)):
    """A tábua do nome, com as bordas de outra cor e uns riscos."""
    w, h = 512, 64
    rng = np.random.default_rng(2)
    img = nova_img(w, h, sombra(fundo))
    yy, xx = np.mgrid[0:h, 0:w]
    img[..., :3] *= (0.985 + 0.02 * np.sin(yy * 0.7 + 1.3 * np.sin(xx * 0.02)))[..., None]
    ret(img, 0, 0, w, 7, sombra(borda))
    ret(img, 0, h - 7, w, h, sombra(borda))
    img[h // 2 - 1:h // 2 + 1, :, :3] *= 0.55
    for _ in range(16):
        x, y = rng.integers(0, w), rng.integers(8, h - 10)
        ret(img, x, y, min(x + rng.integers(3, 18), w), y + 2, risco)
    return np.clip(img, 0, 1)


def tex_frase():
    txt, e = "SO PARO NA SERRARIA", 4
    img = np.zeros((11 * e, largura_texto(txt, e) + 2 * e, 4), dtype=np.float32)
    texto(img, txt, e, 3 * e, e, sombra(CREME))
    acento_agudo(img, 1, e, (*sombra(CREME), 1))
    img[e:2 * e, e + 6 * e + 2 * e:e + 6 * e + 3 * e] = (*sombra(CREME), 1)
    return img


def materiais(placa="IHF-1984", mesa=VERDE, letras=VERDE, frase=None):
    """`mesa` é a cor das mesas e dos fueiros; `letras`, a do nome; `frase`, a
    textura da frase de trás."""
    pasta = pasta_temporaria()
    png = lambda n, t: salvar_png("florestal_" + n, t, pasta)
    M = materiais_basicos(VERDE, metal_pintura=0.08, aspereza_pintura=0.42)
    M.update({
        "chassi_pintado": material("chassi_verde", tuple(c * 0.62 for c in VERDE), 0.05, 0.60),
        "aco": material("aco_cinza", (0.34, 0.34, 0.36), 0.6, 0.45),
        "aco_escuro": material("aco_escuro", (0.07, 0.07, 0.075), 0.4, 0.6),
        "amarelo": material("ponta_amarela", (0.82, 0.50, 0.03), 0.05, 0.5),
        "creme": material("creme_liso", CREME, 0.0, 0.55),
        "casca": material("casca", (1, 1, 1), 0.0, 0.88, png("casca", tex_casca())),
        "topo": material("topo_tora", (1, 1, 1), 0.0, 0.85, png("topos", tex_topos())),
        "tela": material("tela", (1, 1, 1), 0.2, 0.6, png("tela", tex_tela()), recorte=True),
        "cinta": material("cinta", (0.72, 0.30, 0.03), 0.0, 0.75),
        "tabua_nome": material("tabua_nome", (1, 1, 1), 0.0, 0.6, png("tabua", tex_tabua_nome())),
        "letreiro": material("letreiro_florestal", (1, 1, 1), 0.0, 0.55, png("letreiro", tex_nome(cor=letras)), recorte=True),
        "emblema": material("emblema", (1, 1, 1), 0.0, 0.5, png("emblema", tex_emblema()), recorte=True),
        "frase": material("frase", (1, 1, 1), 0.0, 0.55, png("frase", tex_frase() if frase is None else frase), recorte=True),
        "parabarro": material("parabarro", (1, 1, 1), 0.0, 0.8, png("parabarro", tex_letreiro("ARAPONGA", 4, (0.80, 0.80, 0.76))), recorte=True),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, png("zebrado", caminhao.tex_zebrado())),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, png("lanterna", caminhao.tex_lanterna()), emissao=0.3),
        "ambar": material("ambar", (0.92, 0.36, 0.03), 0.1, 0.2, emissao=0.4),
        "vermelho": material("luz_vermelha", (0.60, 0.02, 0.02), 0.1, 0.2, emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, png("placa", tex_placa(placa))),
        "roda": material("roda", (1, 1, 1), 0.3, 0.45, png("roda", caminhao.tex_roda(sombra(CREME), 0.30, 6, fina=True))),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, png("pneu", tex_pneu())),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, png("flanco", tex_flanco("CAICARA CARGA 1100-22"))),
    })
    M["mesa"] = M["pintura"] if mesa == VERDE else material("mesa", mesa, 0.05, 0.50)
    return M


# ================================================================ toras

def empilhar(semente):
    """Assenta toras de grossura sorteada, cada uma no ponto mais baixo em que
    cabe, entre os fueiros. Devolve as duas camadas, como (x, y, raio)."""
    rng = np.random.default_rng(semente)
    lado = X_FUEIRO - 0.008
    postas, camadas = [], ([], [])
    for camada, teto in enumerate((ALTURA_BAIXO, ALTURA_CIMA)):
        falhas = 0
        while falhas < 14:
            r = float(rng.uniform(0.088, 0.155))
            melhor = None
            for x in np.linspace(-lado + r, lado - r, 90):
                y = r
                for xb, yb, rb in postas:
                    d = (r + rb) ** 2 - (x - xb) ** 2
                    if d > 0:
                        y = max(y, yb + math.sqrt(d))
                if melhor is None or y < melhor[1] - 1e-6:
                    melhor = (float(x), y)
            x, y = melhor
            limite = teto + (0.20 * (1 - (x / lado) ** 2) if camada == 1 else 0.0)
            if y + r > limite:
                falhas += 1
                continue
            falhas = 0
            postas.append((x, y, r))
            camadas[camada].append((x, y, r))
    return camadas


def tora(malha, M, x, y, z, r, rng, lados=8):
    """Uma tora ao longo de Z, um pouco mais fina numa ponta e fora de prumo."""
    meio = TORA / 2
    dz = float(rng.uniform(-0.045, 0.045))
    g0 = float(rng.uniform(0, 2 * math.pi))
    fina = 1 if rng.random() < 0.5 else -1
    aneis = []
    for s in (-1, 1):
        raio = r * (0.93 if s == fina else 1.0)
        aneis.append([(x + raio * math.cos(g0 + 2 * math.pi * k / lados), y + raio * math.sin(g0 + 2 * math.pi * k / lados), z + dz + s * meio) for k in range(lados)])
    u0, v0 = float(rng.random()), float(rng.random())
    voltas = 1.0 if r > 0.12 else 0.75
    for k in range(lados):
        j = (k + 1) % lados
        q = [aneis[1][k], aneis[0][k], aneis[0][j], aneis[1][j]]
        va, vb = v0 + voltas * k / lados, v0 + voltas * (k + 1) / lados
        malha.face([bl(*p) for p in q], M["casca"], [(u0 + 1.6, va), (u0, va), (u0, vb), (u0 + 1.6, vb)])
    for s, anel in ((-1, aneis[0]), (1, aneis[1])):
        i, j = rng.integers(0, 2, 2)
        pts = anel if s == 1 else anel[::-1]
        uv = []
        for p in pts:
            raio = math.hypot(p[0] - x, p[1] - y)
            uv.append(((j + 0.5 + 0.49 * (p[0] - x) / raio) / 2, (i + 0.5 + 0.49 * (p[1] - y) / raio) / 2))
        malha.face([bl(*p) for p in pts], M["topo"], uv)


def contorno_de_cima(toras):
    """A linha esticada por cima das toras, da esquerda para a direita."""
    pts = [(x + (r + 0.006) * math.cos(g), y + (r + 0.006) * math.sin(g)) for x, y, r in toras for g in np.linspace(0, math.pi, 13)]
    pts = sorted(set((round(a, 4), round(b, 4)) for a, b in pts))
    casco = []
    for p in pts:
        while len(casco) > 1 and (casco[-1][0] - casco[-2][0]) * (p[1] - casco[-2][1]) - (casco[-1][1] - casco[-2][1]) * (p[0] - casco[-2][0]) >= 0:
            casco.pop()
        casco.append(p)
    return casco


def fita(malha, pts, z, meia, grossura, m):
    """Fita chata que segue a linha de pontos (x, y), com a face para fora."""
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        malha.face([bl(*p) for p in ((xa, ya, z + meia), (xb, yb, z + meia), (xb, yb, z - meia), (xa, ya, z - meia))], m)
        c = math.hypot(xb - xa, yb - ya) or 1.0
        nx, ny = (yb - ya) / c * grossura, -(xb - xa) / c * grossura
        for s in (1, -1):
            q = [(xa + nx, ya + ny, z + s * meia), (xb + nx, yb + ny, z + s * meia), (xb, yb, z + s * meia), (xa, ya, z + s * meia)]
            malha.face([bl(*p) for p in (q if s == 1 else q[::-1])], m)


def carga(M, semente=0):
    """Os feixes, dois por baia, e a cinta de cada uma."""
    total = 0
    for i, zc in enumerate(CENTROS):
        baixo, cima = empilhar(40 + i + semente)
        rng = np.random.default_rng(70 + i + semente)
        for camada, toras in enumerate((baixo, cima)):
            m = Malha("feixe")
            for x, y, r in toras:
                tora(m, M, x, Y_MESA + y, zc, r, rng)
            ob = m.objeto(angulo_suave=50)
            ob.name = "feixe_%d" % (i + 1 + camada * BAIAS)
            origem = bl(0, Y_MESA + (0 if camada == 0 else ALTURA_BAIXO), zc)
            ob.data.transform(Matrix.Translation((-origem[0], -origem[1], -origem[2])))
            ob.location = origem
            total += len(toras)
        # Uma cinta por baia, por cima de tudo, até as catracas do chassi.
        linha = [(x, Y_MESA + y) for x, y in contorno_de_cima(baixo + cima)]
        x_lado = X_FUEIRO + 0.004
        meio = [p for p in linha if abs(p[0]) < x_lado - 0.02]
        pts = [(-x_lado, 0.0), (-x_lado, min(meio[0][1], linha[0][1]))] + meio + [(x_lado, min(meio[-1][1], linha[-1][1])), (x_lado, 0.0)]
        c = Malha("cinta")
        fita(c, pts, CINTAS[i], 0.032, 0.008, M["cinta"])
        c.objeto().name = "cinta_%d" % (i + 1)
    print("toras:", total)


# ================================================================ o esqueleto

def mesas(M):
    """As travessas com os fueiros, afinados para a ponta."""
    partes = []
    for z in MESAS:
        partes.append(caixa_corpo("mesa", (-W + 0.02, Y_QUADRO - 0.005, z - 0.075), (W - 0.02, Y_MESA - 0.012, z + 0.075), M["mesa"], 0.012, 2))
        partes.append(caixa_corpo("dente_mesa", (-X_FUEIRO, Y_MESA - 0.014, z - 0.02), (X_FUEIRO, Y_MESA, z + 0.02), M["aco_escuro"]))
        for lado in (1, -1):
            # Fueiro: perfil que afina para cima, no plano X-Y.
            pts = [(X_FUEIRO, Y_MESA - 0.10), (W - 0.004, Y_MESA - 0.10), (W - 0.018, 1.2), (X_FUEIRO + 0.062, Y_FUEIRO - 0.10), (X_FUEIRO, Y_FUEIRO - 0.10)]
            partes.append(prisma_z("fueiro", [(lado * x, y) for x, y in pts], z - 0.055, z + 0.055, M["mesa"]))
            ponta = [(X_FUEIRO, Y_FUEIRO - 0.10), (X_FUEIRO + 0.062, Y_FUEIRO - 0.10), (X_FUEIRO + 0.055, Y_FUEIRO), (X_FUEIRO + 0.012, Y_FUEIRO)]
            partes.append(prisma_z("ponta_fueiro", [(lado * x, y) for x, y in ponta], z - 0.055, z + 0.055, M["amarelo"]))
            # Esquadro entre a mesa e o chassi; em cima da quinta roda não cabe.
            if z < 1.4:
                continue
            partes.append(prisma_z("esquadro", [(lado * x, y) for x, y in ((0.50, Y_QUADRO), (0.50, -0.20), (1.05, Y_QUADRO))], z - 0.012, z + 0.012, M["chassi_pintado"]))
    return partes


def prisma_z(nome, pts, za, zb, m):
    """Placa de perfil (x, y), de za a zb."""
    import bmesh
    ml = Malha(nome)
    ml.face([bl(x, y, zb) for x, y in pts], m)
    ml.face([bl(x, y, za) for x, y in reversed(pts)], m)
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
        ml.face([bl(xa, ya, za), bl(xb, yb, za), bl(xb, yb, zb), bl(xa, ya, zb)], m)
    ob = ml.objeto()
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def painel_da_frente(M, det):
    """O malhal: protege a cabine se uma tora correr para a frente."""
    partes = []
    L = L_PAINEL
    za, zb = Z_F + 0.02, Z_F + 0.10
    topo = Y_FUEIRO
    for lado in (1, -1):
        a, b = sorted((lado * (L - 0.10), lado * (L - 0.01)))
        partes.append(caixa_corpo("coluna_painel", (a, Y_QUADRO, za), (b, topo, zb), M["pintura"], 0.012, 2))
        a, b = sorted((lado * 0.44, lado * 0.50))
        partes.append(caixa_corpo("montante_painel", (a, Y_QUADRO, za + 0.01), (b, topo - 0.03, zb - 0.01), M["pintura"], 0.008))
        # Escora para trás, até o chassi.
        x = lado * 0.47
        partes.append(tubo_corpo("escora_painel", [(x, 1.00, zb - 0.02), (x, Y_QUADRO + 0.02, zb + 0.13)], 0.026, M["pintura"], 6))
    for y in (Y_QUADRO + 0.02, 1.16, topo - 0.08):
        partes.append(caixa_corpo("barra_painel", (-L + 0.015, y, za + 0.004), (L - 0.015, y + 0.085, zb - 0.004), M["pintura"], 0.008))
    tela = Malha("tela")
    for x0, x1 in ((-L + 0.10, -0.50), (-0.44, 0.44), (0.50, L - 0.10)):
        for y0, y1 in ((Y_QUADRO + 0.10, 1.16), (1.245, topo - 0.08)):
            for z, s in ((za + 0.034, -1), (za + 0.036, 1)):
                q = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
                uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
                tela.face([bl(*p) for p in (q if s == 1 else q[::-1])], M["tela"], uv if s == 1 else uv[::-1])
    partes.append(tela.objeto())
    # O emblema, numa chapa redonda, e o nome na barra do meio.
    partes.append(cilindro_corpo("chapa_emblema", (0, 1.74, za - 0.006), 0.36, 0.02, "Z", M["pintura"], 28))
    a, b = bl(-0.35, 1.39, za - 0.020), bl(0.35, 2.09, za - 0.020)
    det.quad_frontal(a[0], b[0], a[2], b[2], a[1], M["emblema"])
    for x in (-0.95, 0.95):
        partes.append(caixa_corpo("luz_frente", (x - 0.05, topo - 0.065, za - 0.026), (x + 0.05, topo - 0.015, za + 0.005), M["ambar"], 0.006))
    return partes


def protecao_lateral(M, det):
    """As tábuas com o nome, entre os pés e as rodas, e o que elas escondem."""
    partes = []
    za, zb, y0, y1 = 3.05, 7.25, -0.56, -0.08
    for lado in (1, -1):
        a, b = sorted((lado * (W - 0.065), lado * (W - 0.030)))
        partes.append(caixa_corpo("tabua_base", (a, y0, za), (b, y1, zb), M["pintura"], 0.006))
        x = lado * (W - 0.027)
        q = [(x, y0 + 0.01, zb - 0.01), (x, y0 + 0.01, za + 0.01), (x, y1 - 0.01, za + 0.01), (x, y1 - 0.01, zb - 0.01)]
        if lado < 0:
            q = [q[1], q[0], q[3], q[2]]
        det.face([bl(*p) for p in q], M["tabua_nome"], [(0, 0), (1, 0), (1, 1), (0, 1)])
        # Oito letras, uma célula quadrada cada.
        alt = 0.36
        passo = (zb - za - 0.5) / 8
        zc, yc = (za + zb) / 2, (y0 + y1) / 2
        x = lado * (W - 0.024)
        for k in range(8):
            # Da esquerda para a direita de quem olha de fora.
            c = zc - lado * (k - 3.5) * passo
            e, d = c + lado * alt / 2, c - lado * alt / 2
            q = [(x, yc - alt / 2, e), (x, yc - alt / 2, d), (x, yc + alt / 2, d), (x, yc + alt / 2, e)]
            det.face([bl(*p) for p in q], M["letreiro"], [(k / 8, 0), ((k + 1) / 8, 0), ((k + 1) / 8, 1), (k / 8, 1)])
        for z in (za + 0.25, zc, zb - 0.25):
            a, b = sorted((lado * 1.10, lado * (W - 0.06)))
            partes.append(caixa_corpo("haste_tabua", (a, y0 + 0.03, z - 0.035), (b, 0.03, z + 0.035), M["chassi_pintado"], 0.004))
            a, b = sorted((lado * 0.50, lado * (W - 0.07)))
            partes.append(caixa_corpo("mao_tabua", (a, -0.035, z - 0.03), (b, 0.025, z + 0.03), M["chassi_pintado"]))
    return partes


def catracas(M):
    """As catracas das cintas, dos dois lados."""
    partes = []
    for z in CINTAS:
        for lado in (1, -1):
            a, b = sorted((lado * 0.50, lado * (X_FUEIRO + 0.02)))
            partes.append(caixa_corpo("mao_catraca", (a, -0.02, z - 0.035), (b, 0.035, z + 0.035), M["chassi_pintado"], 0.004))
            partes.append(cilindro_corpo("catraca", (lado * (X_FUEIRO + 0.005), -0.02, z), 0.048, 0.10, "Z", M["aco"], 10))
            partes.append(cilindro_corpo("roda_catraca", (lado * (X_FUEIRO + 0.005), -0.02, z + 0.06), 0.062, 0.014, "Z", M["aco_escuro"], 10))
    return partes


def caixa_de_correntes(M, za, zb):
    zc = (za + zb) / 2
    return [caixa_corpo("caixa_correntes", (0.60, -0.50, za), (1.15, -0.04, zb), M["pintura"], 0.02, 2),
            caixa_corpo("fecho_correntes", (1.145, -0.16, zc - 0.03), (1.168, -0.10, zc + 0.03), M["aco"], 0.004),
            caixa_corpo("suporte_correntes", (0.50, -0.06, zc - 0.10), (1.05, 0.02, zc + 0.10), M["chassi_pintado"])]


def tanques_de_ar(M, zs):
    partes = []
    for z in zs:
        partes.append(cilindro_corpo("tanque_ar", (-0.82, -0.24, z), 0.125, 0.70, "Z", M["aco_escuro"], 16))
        partes.append(caixa_corpo("suporte_ar", (-0.85, -0.14, z - 0.02), (-0.79, -0.01, z + 0.02), M["chassi_pintado"]))
    return partes


def estepe(M, z):
    """O estepe deitado embaixo das longarinas, num berço de tubo."""
    ob = comum.roda("estepe", Vector((0, 0, 0)), 1, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                    mat_interno=M["chassi"], largura=0.24, raio_aro=0.30, lados=20, mat_flanco=M["flanco"])
    ob.rotation_euler = (0, math.radians(90), 0)
    ob.location = bl(0.0, -0.44, z)
    partes = [ob]
    for dz in (-0.22, 0.22):
        partes.append(tubo_corpo("berco_estepe", [(-0.46, Y_VIGA, z + dz), (-0.46, -0.585, z + dz), (0.46, -0.585, z + dz), (0.46, Y_VIGA, z + dz)], 0.016, M["aco_escuro"], 6, plano=(0, 1, 0)))
    return partes


def travessas(M, n):
    """As travessas entre as longarinas, da frente até perto do fim."""
    partes = []
    for i in range(n):
        z = Z_F + 0.30 + (Z_T - Z_F - 0.55) * i / (n - 1)
        partes.append(caixa_corpo("travessa", (-0.42, Y_QUADRO - 0.13, z - 0.035), (0.42, Y_QUADRO - 0.012, z + 0.035), M["chassi_pintado"]))
    return partes


def travessa_de_tras(M, det):
    """A travessa do fim, com a frase, a placa e as luzes."""
    partes = [caixa_corpo("travessa_tras", (-1.18, Y_QUADRO - 0.10, Z_T - 0.16), (1.18, Y_QUADRO + 0.05, Z_T - 0.04), M["pintura"], 0.012, 2),
              caixa_corpo("tabua_frase", (-0.56, -0.235, Z_T - 0.09), (0.56, -0.05, Z_T - 0.05), M["pintura"], 0.012, 2)]
    a, b = bl(-0.50, -0.21, Z_T - 0.047), bl(0.50, -0.07, Z_T - 0.047)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["frase"])
    partes.append(caixa_corpo("suporte_placa", (-0.21, -0.415, Z_T - 0.085), (0.21, -0.255, Z_T - 0.065), M["chassi"], 0.004))
    a, b = bl(-0.20, -0.405, Z_T - 0.061), bl(0.20, -0.27, Z_T - 0.061)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["placa"])
    for x in (-1.08, 1.08):
        partes.append(caixa_corpo("luz_tras", (x - 0.05, Y_QUADRO - 0.055, Z_T - 0.045), (x + 0.05, Y_QUADRO + 0.005, Z_T - 0.018), M["vermelho"], 0.006))
    return partes


def luzes_laterais(M, zs):
    """Âmbar, na ponta das mesas."""
    partes = []
    for z in zs:
        partes += dos_dois_lados("luz_lateral", W - 0.022, W + 0.004, Y_QUADRO + 0.02, Y_QUADRO + 0.08, z - 0.045, z + 0.045, M["ambar"], 0.006)
    return partes


def tomadas(M):
    """As tomadas de ar e de luz na frente."""
    return [cilindro_corpo("tomada", (x, 0.125, Z_F), 0.028, 0.05, "Z", M[m], 10)
            for x, m in ((-0.28, "vermelho"), (-0.16, "amarelo"), (0.22, "aco"))]


def colisao_da_carga():
    """As mesas, o painel e as duas fileiras de fueiros."""
    carreta.colisao("mesas", (-W, Y_QUADRO, Z_F), (W, Y_MESA, Z_T))
    carreta.colisao("painel", (-L_PAINEL, Y_MESA, Z_F), (L_PAINEL, Y_FUEIRO, Z_F + 0.12))
    carreta.colisao("fueiros_d", (X_FUEIRO, Y_MESA, Z_F + 0.12), (W, Y_FUEIRO, Z_T))
    carreta.colisao("fueiros_e", (-W, Y_MESA, Z_F + 0.12), (-X_FUEIRO, Y_FUEIRO, Z_T))


def construir():
    M = materiais()
    det = Malha("detalhes")
    partes = []
    partes += carreta.longarinas(M, Z_F + 0.05, Z_T - 0.10, Y_QUADRO, 0.0, Y_VIGA)
    partes += carreta.pino_rei(M, Z_F + 0.06)
    partes += travessas(M, 12)
    partes += mesas(M)
    partes += painel_da_frente(M, det)
    partes += protecao_lateral(M, det) + catracas(M)
    partes += caixa_de_correntes(M, 2.62, 2.98) + tanques_de_ar(M, (4.0, 4.85)) + estepe(M, 6.2)
    partes += carreta.eixos(M, EIXOS, Y_RODA, Y_VIGA)
    partes += carreta.para_lamas(M, EIXOS, Y_RODA)
    partes += carreta.traseira(M, det, Z_T, Y_QUADRO)
    partes += travessa_de_tras(M, det)
    partes += luzes_laterais(M, MESAS[1:-1:2]) + tomadas(M)

    partes.append(det.objeto())
    unir("carroceria", partes)
    carga(M)
    carreta.pes_de_apoio(M, 2.2, y_topo=0.02)
    carreta.rodas(M, EIXOS, Y_RODA)
    colisao_da_carga()
    carreta.colisao("chassi", (-0.52, Y_VIGA, 1.9), (0.52, Y_QUADRO, Z_T - 0.1))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    carreta.exportar(NOME)
    if "--previa" in args:
        carreta.deslocar(dy=(Z_F + Z_T) / 2)
        comum.previa(NOME, 14.0, alvo_z=1.8)
