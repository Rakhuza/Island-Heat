"""Gera o graneleiro Araponga: o semirreboque de três eixos que leva grãos.

Chassi verde de duas longarinas, caixa de tábuas creme entre fueiros de aço,
com a faixa verde e o nome pintado nas tábuas, lona ocre sobre arcos, amarrada
com cordas, duas portas de tábua atrás, caixa de cozinha, barril d'água,
estepe e duas bocas de descarga no fundo, entre as longarinas. Estilo PS2.

O jogo mexe em alguns objetos do .glb:
  lona / lona_enrolada  a lona fechada (viajando) ou enrolada no lado esquerdo
                        (carregando); só uma aparece por vez
  carga                 a superfície dos grãos, com a origem no assoalho: sobe
                        conforme enche, até ALTURA_CARGA
  boca_1, boca_2        as gavetas das bocas, que correm CURSO_BOCA para trás
  pes, lanternas, roda_<eixo><e|d>  como na cegonha

Gera também a colisão (veiculos/dados/carretas/graneleiro_colisao.tscn).

    python3 ferramentas/blender/carretas/gerar_graneleiro.py [-- --previa]
    blender --background --python ferramentas/blender/carretas/gerar_graneleiro.py [-- --previa]

Saída: assets/modelos/carretas/graneleiro.glb e a colisão.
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
from carreta import W, bl, caixa_corpo, cilindro_corpo, dos_dois_lados, perfil, tubo_corpo  # noqa: E402
import caminhao  # noqa: E402

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

NOME = "graneleiro"
VERDE = (0.030, 0.125, 0.065)
CREME = (0.74, 0.68, 0.52)
EIXOS = (8.3, 9.55, 10.8)
Y_RODA = -0.80
Z_F, Z_T = -0.55, 12.05
Y_VIGA = -0.28                      # fundo das longarinas
Y_QUADRO = 0.06                     # fundo do quadro do assoalho
Y_PISO = 0.26                       # assoalho
Y_BORDA = 1.90                      # topo das tábuas
VAOS = 6                            # vãos entre os fueiros
TABUAS = 7
FRESTA = 0.012
X_TABUA = (W - 0.075, W - 0.04)     # faces de dentro e de fora das tábuas
ALTURA_CARGA = 1.25                 # grãos cheios, acima do assoalho
BOCAS = (3.2, 6.05)                 # meio de cada boca, em Z
CURSO_BOCA = 0.42
PASSO = (Z_T - Z_F) / VAOS
FUEIROS = [Z_F + PASSO * i for i in range(VAOS + 1)]


def sombra(c):
    """Cor de material (linear) → cor de textura (sRGB)."""
    return tuple(v ** (1 / 2.2) for v in c)


# ================================================================ texturas

def tex_tabua(cor, semente):
    """Tábua pintada: veios fracos, tinta gasta nas bordas e pregos nas pontas."""
    w, h = 512, 32
    rng = np.random.default_rng(semente)
    img = nova_img(w, h, sombra(cor))
    yy, xx = np.mgrid[0:h, 0:w]
    veio = 0.985 + 0.015 * np.sin(yy * 0.9 + 1.6 * np.sin(xx * 0.018 + semente) + xx * 0.006)
    img[..., :3] *= veio[..., None]
    # Sujeira que escorre e madeira aparecendo na borda de baixo.
    img[..., :3] *= (0.90 + 0.10 * np.clip(yy[::-1] / 9.0, 0, 1))[..., None]
    for _ in range(9):
        x, c = rng.integers(0, w), rng.integers(4, 26)
        topo = rng.random() < 0.4
        y = 0 if topo else h - 2
        ret(img, x, y, min(x + c, w), y + 2, (0.60, 0.50, 0.37))
    for x in (10, w - 12):
        for y in (9, 22):
            ret(img, x, y, x + 2, y + 2, (0.30, 0.22, 0.16))
    return np.clip(img, 0, 1)


def tex_lona():
    """Lona encerada: trama, manchas e a costura de um pano ao outro."""
    n = 256
    rng = np.random.default_rng(3)
    img = nova_img(n, n, sombra((0.36, 0.25, 0.10)))
    yy, xx = np.mgrid[0:n, 0:n]
    mancha = np.zeros((n, n))
    for _ in range(26):
        cx, cy, r = rng.integers(0, n), rng.integers(0, n), rng.integers(14, 52)
        dx, dy = np.minimum(abs(xx - cx), n - abs(xx - cx)), np.minimum(abs(yy - cy), n - abs(yy - cy))
        mancha += (rng.random() - 0.5) * np.exp(-(dx ** 2 + dy ** 2) / (r * r))
    img[..., :3] *= (1.0 + 0.10 * np.clip(mancha, -1, 1) + 0.015 * ((xx + yy) % 2))[..., None]
    # A costura dupla corre de um lado ao outro da carreta (U ao longo dela).
    img[:, 0:10, :3] *= 0.90
    for x in (2, 8):
        img[(yy % 6 < 4) & (xx == x), :3] *= 0.68
    return np.clip(img, 0, 1)


def tex_graos():
    """Soja a granel."""
    n = 256
    rng = np.random.default_rng(11)
    img = nova_img(n, n, (0.60, 0.46, 0.24))
    yy, xx = np.mgrid[0:n, 0:n]
    for _ in range(5200):
        cx, cy = rng.integers(0, n, 2)
        tom = np.array((0.78, 0.62, 0.35)) * (0.80 + 0.32 * rng.random())
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) < 2:
                    img[(cy + dy) % n, (cx + dx) % n, :3] = tom * (1.08 if dx + dy < 0 else 0.92 if dx + dy > 0 else 1.0)
    return np.clip(img, 0, 1)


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


def tex_frase():
    """A frase de para-choque, pintada na tábua entre as lanternas."""
    txt, e = "DEVAGAR TAMBEM E LONGE", 4
    img = np.zeros((11 * e, largura_texto(txt, e) + 2 * e, 4), dtype=np.float32)
    texto(img, txt, e, 3 * e, e, sombra(CREME))
    for i in (12, 15):  # É de TAMBÉM e É
        acento_agudo(img, i, e, (*sombra(CREME), 1))
        img[e:2 * e, e + i * 6 * e + 2 * e:e + i * 6 * e + 3 * e] = (*sombra(CREME), 1)
    return img


def materiais():
    pasta = pasta_temporaria()
    png = lambda n, t: salvar_png("graneleiro_" + n, t, pasta)
    M = materiais_basicos(VERDE, metal_pintura=0.08, aspereza_pintura=0.40)
    M.update({
        "chassi_pintado": material("chassi_verde", tuple(c * 0.62 for c in VERDE), 0.05, 0.60),
        "aco": material("aco_cinza", (0.34, 0.34, 0.36), 0.6, 0.45),
        "aco_escuro": material("aco_escuro", (0.07, 0.07, 0.075), 0.4, 0.6),
        "tabua": material("tabua_creme", (1, 1, 1), 0.0, 0.62, png("tabua", tex_tabua(CREME, 1))),
        "faixa": material("tabua_verde", (1, 1, 1), 0.0, 0.58, png("faixa", tex_tabua(VERDE, 2))),
        "piso": material("assoalho", (1, 1, 1), 0.0, 0.8, png("piso", caminhao.tex_madeira((0.42, 0.30, 0.19)))),
        "lona": material("lona", (1, 1, 1), 0.0, 0.78, png("lona", tex_lona())),
        "graos": material("graos", (1, 1, 1), 0.0, 0.85, png("graos", tex_graos())),
        "corda": material("corda", (0.62, 0.56, 0.42), 0.0, 0.9),
        "barril": material("barril", (0.10, 0.22, 0.42), 0.0, 0.45),
        "letreiro": material("letreiro_graneleiro", (1, 1, 1), 0.0, 0.55, png("letreiro", tex_nome()), recorte=True),
        "emblema": material("emblema", (1, 1, 1), 0.0, 0.5, png("emblema", tex_emblema()), recorte=True),
        "frase": material("frase", (1, 1, 1), 0.0, 0.55, png("frase", tex_frase()), recorte=True),
        "parabarro": material("parabarro", (1, 1, 1), 0.0, 0.8, png("parabarro", tex_letreiro("ARAPONGA", 4, (0.80, 0.80, 0.76))), recorte=True),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, png("zebrado", caminhao.tex_zebrado())),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, png("lanterna", caminhao.tex_lanterna()), emissao=0.3),
        "ambar": material("ambar", (0.92, 0.36, 0.03), 0.1, 0.2, emissao=0.4),
        "vermelho": material("luz_vermelha", (0.60, 0.02, 0.02), 0.1, 0.2, emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, png("placa", tex_placa("IHG-1986"))),
        "roda": material("roda", (1, 1, 1), 0.3, 0.45, png("roda", caminhao.tex_roda(sombra(CREME), 0.30, 6, fina=True))),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, png("pneu", tex_pneu())),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, png("flanco", tex_flanco("CAICARA CARGA 1100-22"))),
    })
    return M


# ================================================================ partes

def tabua(malha, a, b, m, eixo):
    """Tábua entre os cantos a e b (no corpo), com a textura ao longo do eixo
    "Z" (laterais) ou "X" (frente e portas)."""
    (xa, ya, za), (xb, yb, zb) = [tuple(f(p) for p in zip(a, b)) for f in (min, max)]
    if eixo == "Z":
        lados = [[(xb, ya, zb), (xb, ya, za), (xb, yb, za), (xb, yb, zb)], [(xa, ya, za), (xa, ya, zb), (xa, yb, zb), (xa, yb, za)]]
        bordas = [[(xa, yb, zb), (xb, yb, zb), (xb, yb, za), (xa, yb, za)], [(xa, ya, za), (xb, ya, za), (xb, ya, zb), (xa, ya, zb)]]
    else:
        lados = [[(xa, ya, zb), (xb, ya, zb), (xb, yb, zb), (xa, yb, zb)], [(xb, ya, za), (xa, ya, za), (xa, yb, za), (xb, yb, za)]]
        bordas = [[(xa, yb, zb), (xb, yb, zb), (xb, yb, za), (xa, yb, za)], [(xa, ya, za), (xb, ya, za), (xb, ya, zb), (xa, ya, zb)]]
    for pts in lados:
        malha.face([bl(*p) for p in pts], m, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for pts in bordas:
        uv = [(0, 0.45), (0, 0.55), (1, 0.55), (1, 0.45)] if eixo == "Z" else [(0, 0.45), (1, 0.45), (1, 0.55), (0, 0.55)]
        malha.face([bl(*p) for p in pts], m, uv)


def alturas_tabuas(y0, y1):
    passo = (y1 - y0 + FRESTA) / TABUAS
    return [(y0 + passo * i, y0 + passo * (i + 1) - FRESTA) for i in range(TABUAS)]


def cor_tabua(M, i):
    """A faixa verde: a segunda tábua de cima e a segunda de baixo."""
    return M["faixa"] if i in (1, TABUAS - 2) else M["tabua"]


def caixa_de_tabuas(M, det):
    partes = []
    mad = Malha("tabuas")
    ys = alturas_tabuas(Y_PISO + 0.03, Y_BORDA)
    for i in range(VAOS):
        z0, z1 = FUEIROS[i] + 0.035, FUEIROS[i + 1] - 0.035
        for k, (y0, y1) in enumerate(ys):
            for lado in (1, -1):
                tabua(mad, (lado * X_TABUA[0], y0, z0), (lado * X_TABUA[1], y1, z1), cor_tabua(M, k), "Z")
    # Frente: as mesmas tábuas, de um canto ao outro.
    for k, (y0, y1) in enumerate(ys):
        tabua(mad, (-W + 0.06, y0, Z_F + 0.04), (W - 0.06, y1, Z_F + 0.075), cor_tabua(M, k), "X")
        # Duas portas atrás.
        for lado in (1, -1):
            tabua(mad, (lado * 0.045, y0, Z_T - 0.075), (lado * (W - 0.085), y1, Z_T - 0.04), cor_tabua(M, k), "X")
    partes.append(mad.objeto())

    # Fueiros laterais, com o gancho e o trinco de cada tampa.
    for i, z in enumerate(FUEIROS):
        canto = i in (0, VAOS)
        za, zb = (z, z + 0.08) if i == 0 else (z - 0.08, z) if canto else (z - 0.04, z + 0.04)
        partes += dos_dois_lados("fueiro", W - 0.085, W, Y_QUADRO + 0.02, Y_BORDA + 0.02, za, zb, M["pintura"], 0.010, 2)
        if not canto:
            partes += dos_dois_lados("base_fueiro", W - 0.06, W + 0.006, Y_QUADRO - 0.04, Y_PISO + 0.12, z - 0.065, z + 0.065, M["pintura"], 0.008)
            partes += dos_dois_lados("trinco", W - 0.01, W + 0.016, 1.06, 1.18, z - 0.018, z + 0.018, M["aco"], 0.005)
    # Travessa do meio de cada tampa, por fora das tábuas.
    for i in range(VAOS):
        zc = (FUEIROS[i] + FUEIROS[i + 1]) / 2
        partes += dos_dois_lados("reforco", X_TABUA[1] - 0.002, X_TABUA[1] + 0.016, Y_PISO + 0.03, Y_BORDA, zc - 0.022, zc + 0.022, M["aco_escuro"], 0.003)
    # Tubo de cima, dos dois lados, na frente e atrás.
    for lado in (1, -1):
        x = lado * (W - 0.045)
        partes.append(cilindro_corpo("tubo_topo", (x, Y_BORDA + 0.035, (Z_F + Z_T) / 2), 0.034, Z_T - Z_F - 0.02, "Z", M["pintura"], 10))
    for z in (Z_F + 0.045, Z_T - 0.045):
        partes.append(cilindro_corpo("tubo_ponta", (0, Y_BORDA + 0.035, z), 0.034, 2 * W - 0.09, "X", M["pintura"], 10))

    # Frente: montantes e o emblema numa chapa.
    for x in (-0.62, 0.0, 0.62):
        partes.append(caixa_corpo("montante_frente", (x - 0.035, Y_PISO + 0.01, Z_F), (x + 0.035, Y_BORDA + 0.02, Z_F + 0.042), M["pintura"], 0.008, 2))
    # Traseira: moldura das portas, dobradiças e varões de fechar.
    for lado in (1, -1):
        a, b = sorted((lado * 0.012, lado * 0.065))
        partes.append(caixa_corpo("moldura_porta", (a, Y_PISO + 0.01, Z_T - 0.085), (b, Y_BORDA + 0.01, Z_T - 0.022), M["pintura"], 0.008, 2))
        x = lado * 0.17
        partes.append(cilindro_corpo("varao", (x, (Y_PISO + Y_BORDA) / 2, Z_T - 0.012), 0.016, Y_BORDA - Y_PISO + 0.06, "Y", M["aco"], 10))
        for y in (0.42, 1.08, 1.74):
            partes.append(caixa_corpo("guia_varao", (x - 0.035, y - 0.025, Z_T - 0.042), (x + 0.035, y + 0.025, Z_T + 0.008), M["aco_escuro"], 0.005))
            a, b = sorted((lado * 0.78, lado * (W - 0.02)))
            partes.append(caixa_corpo("dobradica", (a, y - 0.028, Z_T - 0.042), (b, y + 0.028, Z_T - 0.028), M["pintura"], 0.004))
            partes.append(cilindro_corpo("pino_dobradica", (lado * (W - 0.035), y, Z_T - 0.004), 0.018, 0.10, "Y", M["aco"], 8))
        a, b = sorted((lado * 0.17, lado * 0.50))
        partes.append(caixa_corpo("alavanca", (a, 0.80, Z_T + 0.002), (b, 0.835, Z_T + 0.018), M["aco"], 0.005))
    return partes


def letreiros(M, det):
    """ARAPONGA pintado nas três tábuas creme do meio, dos dois lados; emblema
    na frente e nas portas."""
    ys = alturas_tabuas(Y_PISO + 0.03, Y_BORDA)[2:5]
    y_min, y_max = ys[0][0], ys[-1][1]
    x = X_TABUA[1] + 0.003
    for lado in (1, -1):
        # Uma letra por meio vão, para os fueiros não cortarem o nome.
        n = len("ARAPONGA")
        meio_vao = PASSO / 2
        z_ini = FUEIROS[1]
        for i in range(n):
            k = i if lado == -1 else n - 1 - i  # à direita lê-se de trás para a frente da carreta
            zc = z_ini + meio_vao * (i + 0.5)
            meia = (y_max - y_min) / 2      # a célula da letra é quadrada
            u0, u1 = k / n, (k + 1) / n
            for y0, y1 in ys:
                ya, yb = max(y0, y_min), min(y1, y_max)
                va, vb = [(v - y_min) / (y_max - y_min) for v in (ya, yb)]
                if lado == 1:
                    pts = [(x, ya, zc + meia), (x, ya, zc - meia), (x, yb, zc - meia), (x, yb, zc + meia)]
                else:
                    pts = [(-x, ya, zc - meia), (-x, ya, zc + meia), (-x, yb, zc + meia), (-x, yb, zc - meia)]
                det.face([bl(*p) for p in pts], M["letreiro"], [(u0, va), (u1, va), (u1, vb), (u0, vb)])
    # Frente: só aparece com a carreta solta.
    a, b = bl(-0.30, 0.80, Z_F - 0.012), bl(0.30, 1.40, Z_F - 0.012)
    det.quad_frontal(a[0], b[0], a[2], b[2], a[1], M["emblema"])


def lona(M):
    """A lona fechada sobre os arcos: cede entre um arco e outro, e a aba cai
    sobre as tábuas, amarrada com corda."""
    m = Malha("lona")
    y_aba, y_topo, flecha = 1.52, Y_BORDA + 0.075, 0.40
    meia = W + 0.022
    zs = list(np.linspace(Z_F - 0.015, Z_T + 0.015, VAOS * 6 + 1))
    us = list(np.linspace(-1, 1, 17))

    def secao(i, z):
        t = (i % 3) / 3.0   # um arco a cada três estações
        cede = math.sin(math.pi * t)
        onda = 0.010 * math.sin(i * 2.1) + 0.006 * math.sin(i * 5.3)
        pts = [(-meia - onda * 0.6 - 0.012 * cede, y_aba + 0.030 * cede), (-meia - 0.002, (y_aba + y_topo) / 2)]
        for u in us:
            y = y_topo + flecha * (1 - abs(u) ** 2.3) - 0.045 * cede * (1 - u ** 4)
            pts.append((u * meia, y))
        pts += [(meia + 0.002, (y_aba + y_topo) / 2), (meia + onda * 0.6 + 0.012 * cede, y_aba + 0.030 * cede)]
        return pts
    secoes = [secao(i, z) for i, z in enumerate(zs)]
    for i in range(len(zs) - 1):
        a, b = secoes[i], secoes[i + 1]
        ua, ub = (zs[i] - Z_F) / PASSO * 2, (zs[i + 1] - Z_F) / PASSO * 2
        v = 0.0
        for k in range(len(a) - 1):
            dv = math.hypot(a[k + 1][0] - a[k][0], a[k + 1][1] - a[k][1]) / 1.05
            pts = [(*a[k], zs[i]), (*a[k + 1], zs[i]), (*b[k + 1], zs[i + 1]), (*b[k], zs[i + 1])]
            f = m.face([bl(*p) for p in pts], M["lona"], [(ua, v), (ua, v + dv), (ub, v + dv), (ub, v)])
            v += dv
    # As pontas: o pano desce na frente e atrás, dobrado para dentro da aba.
    for z, sentido in ((zs[0], 1), (zs[-1], -1)):
        s = secoes[0 if sentido == 1 else -1]
        topo = s[2:-2]
        for k in range(len(topo) - 1):
            (xa, ya), (xb, yb) = topo[k], topo[k + 1]
            pts = [(xa, y_aba + 0.02, z), (xb, y_aba + 0.02, z), (xb, yb, z), (xa, ya, z)]
            uv = [((p[0] + 1.3) / 1.05, p[1] / 1.05) for p in pts]
            m.face([bl(*p) for p in (pts if sentido == -1 else pts[::-1])], M["lona"], uv if sentido == -1 else uv[::-1])
    bm = m.bm
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    partes = [m.objeto(angulo_suave=55)]
    # Corda em zigue-zague, dos ilhoses da aba aos ganchos das tábuas.
    n = VAOS * 4
    for lado in (1, -1):
        pts = []
        for i in range(n + 1):
            z = Z_F + 0.12 + (Z_T - Z_F - 0.24) * i / n
            pts.append((lado * (W + 0.030), y_aba + 0.055 if i % 2 == 0 else 1.22, z))
        partes.append(tubo_corpo("corda", pts, 0.0085, M["corda"], 4))
        for p in pts[1::2]:
            partes.append(caixa_corpo("gancho", (min(p[0], p[0] - lado * 0.075), 1.195, p[2] - 0.012), (max(p[0], p[0] - lado * 0.075), 1.225, p[2] + 0.012), M["aco_escuro"]))
    for z, s in ((Z_F - 0.022, 1), (Z_T + 0.022, -1)):
        pts = [(-W + 0.1 + (2 * W - 0.2) * i / 8, y_aba + 0.07 if i % 2 == 0 else 1.26, z) for i in range(9)]
        partes.append(tubo_corpo("corda_ponta", pts, 0.0085, M["corda"], 4))
    return unir("lona", partes)


def lona_enrolada(M):
    """A lona enrolada em cima do lado esquerdo, presa com tiras."""
    x, y, r = -(W - 0.02), Y_BORDA + 0.19, 0.115
    zs = np.linspace(Z_F + 0.05, Z_T - 0.05, 25)
    m = Malha("rolo")
    lados = 12
    def anel(i, z):
        rr = r * (1 + 0.05 * math.sin(i * 1.9) + (0.0 if i % 4 else -0.10))
        return [(x + rr * math.cos(2 * math.pi * k / lados), y + rr * math.sin(2 * math.pi * k / lados), z) for k in range(lados)]
    aneis = [anel(i, z) for i, z in enumerate(zs)]
    for i in range(len(zs) - 1):
        for k in range(lados):
            j = (k + 1) % lados
            m.face([bl(*p) for p in (aneis[i][k], aneis[i + 1][k], aneis[i + 1][j], aneis[i][j])], M["lona"],
                   [(zs[i], k / 6), (zs[i + 1], k / 6), (zs[i + 1], (k + 1) / 6), (zs[i], (k + 1) / 6)])
    m.face([bl(*p) for p in aneis[0]], M["lona"])
    m.face([bl(*p) for p in aneis[-1][::-1]], M["lona"])
    bmesh.ops.remove_doubles(m.bm, verts=m.bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(m.bm, faces=m.bm.faces)
    partes = [m.objeto(angulo_suave=50)]
    for i in range(4, 24, 4):
        partes.append(cilindro_corpo("tira", (x, y, float(zs[i])), r * 0.95, 0.045, "Z", M["aco_escuro"], 12))
    return unir("lona_enrolada", partes)


def arcos(M):
    """Os arcos que seguram a lona, um no meio de cada meio vão."""
    partes = []
    for i in range(VAOS * 2 + 1):
        z = Z_F + 0.05 + (Z_T - Z_F - 0.10) * i / (VAOS * 2)
        pts = []
        for k in range(9):
            u = -1 + 2 * k / 8
            pts.append((u * (W - 0.05), Y_BORDA + 0.05 + 0.38 * (1 - abs(u) ** 2.3), z))
        partes.append(tubo_corpo("arco", pts, 0.015, M["aco"], 4, plano=(0, 1, 0)))
    return partes


def graos(M):
    """A superfície dos grãos, com um morro embaixo de cada bica."""
    m = Malha("carga")
    nx, nz = 10, 44
    x0, z0, z1 = X_TABUA[0] - 0.002, Z_F + 0.075, Z_T - 0.075
    rng = np.random.default_rng(5)
    ruido = rng.random((nz + 1, nx + 1)) * 0.035

    def ponto(i, j):
        x = -x0 + 2 * x0 * j / nx
        z = z0 + (z1 - z0) * i / nz
        u = x / x0
        morro = max(math.exp(-((z - c) / 1.5) ** 2) for c in (1.6, 4.4, 7.2, 10.0))
        return (x, 0.22 * morro * (1 - 0.75 * u * u) - 0.10 + float(ruido[i, j]), z)
    for i in range(nz):
        for j in range(nx):
            q = [ponto(i, j), ponto(i + 1, j), ponto(i + 1, j + 1), ponto(i, j + 1)]
            # bl() soma a altura do pino: a origem do objeto fica no assoalho.
            m.face([bl(p[0], p[1] + Y_PISO, p[2]) for p in q], M["graos"], [(p[0] * 1.1, p[2] * 1.1) for p in q])
    ob = m.objeto(angulo_suave=80)
    ob.name = "carga"
    h = bl(0, Y_PISO, 0)
    ob.data.transform(Matrix.Translation((0, 0, -h[2])))
    ob.location = (0, 0, h[2])
    return ob


def boca(M, i, z):
    """Funil entre as longarinas e a gaveta que o fecha (objeto à parte)."""
    m = Malha("funil")
    y1, y0 = Y_QUADRO, -0.40
    topo = [(-0.36, y1, z - 0.50), (0.36, y1, z - 0.50), (0.36, y1, z + 0.50), (-0.36, y1, z + 0.50)]
    fundo = [(-0.20, y0, z - 0.20), (0.20, y0, z - 0.20), (0.20, y0, z + 0.20), (-0.20, y0, z + 0.20)]
    for k in range(4):
        j = (k + 1) % 4
        m.face([bl(*p) for p in (topo[k], topo[j], fundo[j], fundo[k])], M["pintura"])
        m.face([bl(*p) for p in (fundo[k], fundo[j], topo[j], topo[k])], M["aco"])
    partes = [m.objeto()]
    for lado in (1, -1):
        a, b = sorted((lado * 0.20, lado * 0.245))
        partes.append(caixa_corpo("trilho", (a, y0 - 0.035, z - 0.24), (b, y0 + 0.02, z + 0.24 + CURSO_BOCA), M["aco_escuro"], 0.004))
    # Volante que corre a gaveta, à direita.
    partes.append(cilindro_corpo("eixo_volante", (0.36, y0 - 0.005, z + 0.26), 0.014, 0.72, "X", M["aco"], 8))
    aro = [(0.72, y0 - 0.005 + 0.13 * math.sin(math.radians(g)), z + 0.26 + 0.13 * math.cos(math.radians(g))) for g in range(0, 361, 30)]
    partes.append(tubo_corpo("volante", aro, 0.012, M["aco"], 6, plano=(1, 0, 0)))
    for g in (0, 60, 120):
        dy, dz = 0.125 * math.sin(math.radians(g)), 0.125 * math.cos(math.radians(g))
        partes.append(tubo_corpo("raio", [(0.72, y0 - 0.005 - dy, z + 0.26 - dz), (0.72, y0 - 0.005 + dy, z + 0.26 + dz)], 0.008, M["aco"], 5, plano=(1, 0, 0)))
    gaveta = [caixa_corpo("gaveta", (-0.205, y0 - 0.022, z - 0.21), (0.205, y0 - 0.006, z + 0.21), M["aco"], 0.003),
              caixa_corpo("puxador", (-0.05, y0 - 0.05, z + 0.19), (0.05, y0 - 0.022, z + 0.21), M["aco_escuro"], 0.004)]
    unir("boca_%d" % i, gaveta)
    return partes


def embaixo(M, det):
    """O que vai pendurado no chassi: cozinha, ferramentas, barril d'água,
    tanques de ar e o estepe."""
    partes = []
    # Caixa de cozinha, à direita, com a tampa que vira mesa.
    za, zb = 2.95, 4.35
    partes.append(caixa_corpo("cozinha", (0.60, -0.62, za), (1.20, 0.0, zb), M["pintura"], 0.02, 2))
    partes.append(caixa_corpo("tampa_cozinha", (1.195, -0.57, za + 0.05), (1.215, -0.05, zb - 0.05), M["tabua_lisa"], 0.006, 2))
    for z in (za + 0.30, zb - 0.30):
        partes.append(caixa_corpo("dobradica_cozinha", (1.205, -0.585, z - 0.05), (1.225, -0.53, z + 0.05), M["aco"], 0.003))
    partes.append(caixa_corpo("fecho_cozinha", (1.21, -0.12, (za + zb) / 2 - 0.05), (1.232, -0.07, (za + zb) / 2 + 0.05), M["aco"], 0.004))
    for z in (za + 0.15, zb - 0.15):
        partes.append(caixa_corpo("suporte_cozinha", (0.66, -0.02, z - 0.03), (1.12, Y_QUADRO + 0.02, z + 0.03), M["chassi_pintado"]))
    # Caixa de ferramentas e barril, à esquerda.
    partes.append(caixa_corpo("ferramentas", (-1.18, -0.50, 2.95), (-0.68, -0.02, 3.85), M["pintura"], 0.02, 2))
    partes.append(caixa_corpo("tampa_ferramentas", (-1.195, -0.46, 2.99), (-1.175, -0.06, 3.81), M["pintura"], 0.006, 2))
    partes.append(caixa_corpo("fecho_ferramentas", (-1.212, -0.29, 3.36), (-1.19, -0.23, 3.44), M["aco"], 0.004))
    partes.append(caixa_corpo("suporte_ferramentas", (-1.10, -0.04, 3.05), (-0.74, Y_QUADRO + 0.02, 3.75), M["chassi_pintado"]))
    partes.append(cilindro_corpo("barril", (-0.94, -0.26, 4.65), 0.215, 0.80, "Z", M["barril"], 20))
    for z in (4.42, 4.88):
        partes.append(cilindro_corpo("cinta_barril", (-0.94, -0.26, z), 0.223, 0.04, "Z", M["aco"], 20))
        partes.append(caixa_corpo("suporte_barril", (-0.98, -0.06, z - 0.02), (-0.90, Y_QUADRO + 0.02, z + 0.02), M["chassi_pintado"]))
    partes.append(cilindro_corpo("tampao_barril", (-0.94, -0.30, 4.235), 0.035, 0.04, "Z", M["aco"], 10))
    partes.append(tubo_corpo("torneira", [(-0.94, -0.42, 5.04), (-0.94, -0.42, 5.10), (-0.94, -0.47, 5.12)], 0.014, M["aco"], 6, plano=(1, 0, 0)))
    # Tanques de ar dos freios.
    for z in (5.55, 6.35):
        partes.append(cilindro_corpo("tanque_ar", (-0.86, -0.20, z), 0.125, 0.66, "Z", M["aco_escuro"], 18))
        for dz in (-0.18, 0.18):
            partes.append(caixa_corpo("suporte_ar", (-0.89, -0.10, z + dz - 0.02), (-0.83, Y_QUADRO + 0.02, z + dz + 0.02), M["chassi_pintado"]))
    # Estepe, à direita, deitado sob o quadro num berço de tubo.
    estepe = comum.roda("estepe", Vector(bl(0.0, 0.0, 0.0)), 1, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                        mat_interno=M["chassi"], largura=0.24, raio_aro=0.30, lados=20, mat_flanco=M["flanco"])
    estepe.rotation_euler = (0, math.radians(90), 0)   # a face da roda para baixo
    estepe.location = bl(0.72, -0.18, 5.75)
    partes.append(estepe)
    for dz in (-0.22, 0.22):
        partes.append(tubo_corpo("berco_estepe", [(0.50, Y_QUADRO, 5.75 + dz), (0.50, -0.325, 5.75 + dz), (1.19, -0.325, 5.75 + dz), (1.23, Y_QUADRO, 5.75 + dz)], 0.016, M["aco_escuro"], 6, plano=(0, 1, 0)))
    return partes


def construir():
    M = materiais()
    M["tabua_lisa"] = material("creme_liso", CREME, 0.0, 0.55)
    det = Malha("detalhes")
    partes = []

    partes += carreta.longarinas(M, Z_F + 0.05, Z_T - 0.10, Y_QUADRO, 0.0, Y_VIGA)
    partes += carreta.pino_rei(M, Z_F + 0.06)
    # Travessas e o quadro do assoalho.
    for i in range(VAOS * 4 + 1):
        z = Z_F + 0.08 + (Z_T - Z_F - 0.16) * i / (VAOS * 4)
        partes.append(caixa_corpo("travessa", (-W + 0.05, Y_QUADRO, z - 0.035), (W - 0.05, Y_PISO - 0.05, z + 0.035), M["chassi_pintado"]))
    partes += dos_dois_lados("quadro", W - 0.07, W - 0.005, Y_QUADRO, Y_PISO + 0.02, Z_F, Z_T, M["pintura"], 0.012, 2)
    # Um pouco para fora dos fueiros do canto: no mesmo plano, sairiam manchas.
    for z in ((Z_F - 0.008, Z_F + 0.07), (Z_T - 0.07, Z_T + 0.008)):
        partes.append(caixa_corpo("quadro_ponta", (-W + 0.002, Y_QUADRO - 0.004, z[0]), (W - 0.002, Y_PISO + 0.018, z[1]), M["pintura"], 0.012, 2))
    # Assoalho (a face de baixo também se vê).
    piso = Malha("assoalho")
    for y, inv in ((Y_PISO, False), (Y_PISO - 0.05, True)):
        pts = [(-W + 0.06, y, Z_T - 0.06), (W - 0.06, y, Z_T - 0.06), (W - 0.06, y, Z_F + 0.06), (-W + 0.06, y, Z_F + 0.06)]
        uv = [(0, 0), (0, 3), (5, 3), (5, 0)]
        piso.face([bl(*p) for p in (pts[::-1] if inv else pts)], M["piso"], uv[::-1] if inv else uv)
    partes.append(piso.objeto())

    partes += caixa_de_tabuas(M, det)
    partes += arcos(M)
    letreiros(M, det)
    for i, z in enumerate(BOCAS):
        partes += boca(M, i + 1, z)
    partes += embaixo(M, det)
    partes += carreta.eixos(M, EIXOS, Y_RODA, Y_VIGA)
    partes += carreta.para_lamas(M, EIXOS, Y_RODA)
    partes += carreta.traseira(M, det, Z_T, Y_QUADRO)

    # A frase na tábua entre as lanternas, e a placa embaixo dela.
    partes.append(caixa_corpo("tabua_frase", (-0.56, -0.215, Z_T - 0.09), (0.56, -0.03, Z_T - 0.05), M["pintura"], 0.012, 2))
    a, b = bl(-0.53, -0.19, Z_T - 0.047), bl(0.53, -0.055, Z_T - 0.047)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["frase"])
    partes.append(caixa_corpo("suporte_placa", (-0.21, -0.395, Z_T - 0.085), (0.21, -0.235, Z_T - 0.065), M["chassi"], 0.004))
    a, b = bl(-0.20, -0.385, Z_T - 0.061), bl(0.20, -0.25, Z_T - 0.061)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["placa"])

    # Luzes: âmbar no quadro, em cada fueiro, e as de teto na frente e atrás.
    for z in FUEIROS[1:-1]:
        partes += dos_dois_lados("luz_lateral", W - 0.006, W + 0.016, Y_QUADRO + 0.045, Y_QUADRO + 0.105, z + 0.10, z + 0.20, M["ambar"], 0.006)
    for x in (-0.95, 0.95):
        partes.append(caixa_corpo("luz_frente", (x - 0.05, Y_PISO - 0.12, Z_F - 0.024), (x + 0.05, Y_PISO - 0.06, Z_F + 0.005), M["ambar"], 0.006))
        partes.append(caixa_corpo("luz_tras", (x - 0.05, Y_PISO - 0.12, Z_T - 0.005), (x + 0.05, Y_PISO - 0.06, Z_T + 0.024), M["vermelho"], 0.006))
    # Tomadas de ar e de luz na frente.
    for x, m in ((-0.30, "vermelho"), (-0.18, "barril"), (0.22, "aco")):
        partes.append(cilindro_corpo("tomada", (x, 0.16, Z_F - 0.02), 0.028, 0.05, "Z", M[m], 10))

    partes.append(det.objeto())
    unir("carroceria", partes)
    lona(M)
    lona_enrolada(M)
    graos(M)
    carreta.pes_de_apoio(M, 2.2, y_topo=Y_QUADRO + 0.02)
    carreta.rodas(M, EIXOS, Y_RODA)

    carreta.colisao("caixa", (-W, Y_QUADRO, Z_F), (W, Y_BORDA + 0.05, Z_T))
    carreta.colisao("lona", (-W * 0.75, Y_BORDA + 0.05, Z_F), (W * 0.75, Y_BORDA + 0.42, Z_T))
    carreta.colisao("chassi", (-0.52, Y_VIGA, 1.9), (0.52, Y_QUADRO, Z_T - 0.1))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    carreta.exportar(NOME)
    if "--previa" in args:
        # Viajando: lona fechada, sobre os pés, com o meio da carreta no centro.
        bpy.data.objects["lona_enrolada"].hide_render = True
        carreta.deslocar(dy=(Z_F + Z_T) / 2)
        comum.previa(NOME, 14.0, alvo_z=1.6)
