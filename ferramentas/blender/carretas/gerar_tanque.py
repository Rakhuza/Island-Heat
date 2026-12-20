"""Gera o tanque Portomar: o semirreboque de três eixos que leva combustível.

Tanque oval de aço com cordões de solda e anéis de reforço, pintado como um
casco de navio: zarcão embaixo da linha-d'água e aço claro em cima, o nome em
letras de estêncil e a âncora da Portomar. Em cima, quatro bocas de visita, a
passarela com corrimão e a escada atrás; embaixo, os tubos dos mangotes e o
quadro de descarga, à direita. Estilo PS2.

O jogo mexe em alguns objetos do .glb:
  tampa_1 … tampa_4     as tampas das bocas, com a origem na dobradiça: giram
                        em torno de Z para abrir
  pes, lanternas, roda_<eixo><e|d>  como na cegonha

Gera também a colisão (veiculos/dados/carretas/tanque_colisao.tscn).

    python3 ferramentas/blender/carretas/gerar_tanque.py [-- --previa]
    blender --background --python ferramentas/blender/carretas/gerar_tanque.py [-- --previa]

Saída: assets/modelos/carretas/tanque.glb e a colisão.

As peças servem também ao bitrem (gerar_bitrem_tanque.py), que muda as medidas
com medir() antes de usá-las.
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
from carreta import bl, caixa_corpo, cilindro_corpo, dos_dois_lados, perfil, srgb, tubo_corpo  # noqa: E402
import caminhao  # noqa: E402
from portomar import ACO_CLARO, BRANCO, MARINHO, ZARCAO, tex_ancora  # noqa: E402

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

NOME = "tanque"
EIXOS = (8.3, 9.55, 10.8)
Y_RODA = -0.80
Z_F, Z_T = -0.55, 12.05             # pontas das calotas
Y_VIGA = -0.28                      # fundo das longarinas
Y_QUADRO = 0.06                     # topo das longarinas
A, B, EXP = 1.22, 0.82, 2.4         # meia largura, meia altura e expoente do oval
Y_MEIO = 0.97                       # centro do oval
Y_LINHA = 0.70                      # a linha-d'água
CALOTA = 0.30                       # quanto cada ponta é abaulada
COMPARTIMENTOS = 4                  # entre anéis, cada um com a sua boca
CHAPAS = 8                          # emendas de solda ao longo do casco
VAOS_PASSARELA, VAOS_CORRIMAO = 9, 8
ALTURA_CORRIMAO = 0.62
X_BOCA = 0.16


def medir(**novas):
    """Troca as medidas acima, pelo nome, e refaz as que saem delas: as pontas
    do casco (Z0, Z1), os anéis, as bocas, as chapas e as alturas dos vértices."""
    g = globals()
    for nome, valor in novas.items():
        assert nome in g, nome
        g[nome] = valor
    g["Z0"], g["Z1"] = Z_F + CALOTA, Z_T - CALOTA
    g["ANEIS"] = [Z0 + (Z1 - Z0) * i / COMPARTIMENTOS for i in range(COMPARTIMENTOS + 1)]
    g["BOCAS"] = [(a + b) / 2 for a, b in zip(ANEIS, ANEIS[1:])]
    g["SOLDA"] = (Z1 - Z0) / CHAPAS
    # Os vértices do oval passam exatamente pela linha-d'água.
    g["YS"] = sorted({Y_LINHA} | {Y_MEIO + B * math.copysign(abs(math.sin(a)) ** (2 / EXP), math.sin(a))
                                  for a in np.linspace(-math.pi / 2, math.pi / 2, 17)})


medir()


def meia_largura(y):
    """Meia largura do oval na altura y."""
    return A * (1 - min(abs(y - Y_MEIO) / B, 1.0) ** EXP) ** (1 / EXP)


def topo(x):
    """Altura do oval em x, em cima."""
    return Y_MEIO + B * (1 - min(abs(x) / A, 1.0) ** EXP) ** (1 / EXP)


# ================================================================ texturas

def tex_casco(cor, semente, sujeira):
    """Uma chapa do casco (o comprimento em U, a volta do oval em V): o cordão
    de solda na emenda, com a cor do calor, escovado e escorridos."""
    w, h = 512, 256
    rng = np.random.default_rng(semente)
    yy, xx = np.mgrid[0:h, 0:w]
    img = nova_img(w, h, srgb(cor))
    risco = np.repeat(rng.random((h, 1)), w, axis=1) * 0.5 + np.repeat(rng.random((h, w // 64)), 64, axis=1) * 0.5
    img[..., :3] *= (0.975 + 0.05 * risco)[..., None]
    d = np.minimum(xx, w - xx)
    halo = np.exp(-(d / 13.0) ** 2)[..., None]
    img[..., :3] = img[..., :3] * (1 - 0.22 * halo) + np.array((0.45, 0.36, 0.26)) * 0.10 * halo
    escama = 0.78 + 0.34 * (((yy + (d * 0.9)) % 7) / 7.0)
    cordao = d < 4
    img[cordao, :3] = (np.array(srgb(cor)) * escama[..., None])[cordao]
    for _ in range(26):
        x, y, c = rng.integers(8, w - 8), rng.integers(0, h), rng.integers(18, 90)
        ys = np.arange(c)
        img[(y + ys) % h, x, :3] *= (1 - sujeira * (1 - ys / c))[:, None]
    return np.clip(img, 0, 1)


def tex_risco_fogo(n=256):
    """O losango de líquido inflamável: a chama e a classe 3."""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx + 0.5) / n * 2 - 1, 1 - (yy + 0.5) / n * 2
    d = np.abs(x) + np.abs(y)
    img = np.zeros((n, n, 4), dtype=np.float32)
    img[d < 0.98] = (*srgb((0.62, 0.02, 0.015)), 1)
    img[(d < 0.90) & (d > 0.86), :3] = srgb(BRANCO)
    fy = y - 0.02                    # base da chama
    larg = 0.21 * np.clip(fy / 0.16, 0, 1) ** 0.5 * np.clip((0.52 - fy) / 0.42, 0, 1) ** 0.9
    eixo = 0.05 * np.sin(fy * 11)
    img[(np.abs(x - eixo) < larg) & (fy > 0), :3] = srgb(BRANCO)
    img[(np.abs(x - 0.01) < larg * 0.42) & (fy > 0) & (fy < 0.20), :3] = srgb((0.62, 0.02, 0.015))
    img[(np.abs(x) < 0.26) & (np.abs(y + 0.055) < 0.022), :3] = srgb(BRANCO)
    e = 8
    texto(img, "3", n // 2 - 5 * e // 2, int(n * 0.66), e, srgb(BRANCO))
    return img


def tex_painel_onu():
    """O painel laranja: número de risco e número da ONU da gasolina."""
    e = 8
    w, h = 40 * e, 23 * e
    img = nova_img(w, h, srgb((0.88, 0.28, 0.02)))
    for y0, y1 in ((0, 5), (h // 2 - 2, h // 2 + 3), (h - 5, h)):
        ret(img, 0, y0, w, y1, (0.03, 0.03, 0.03))
    ret(img, 0, 0, 5, h, (0.03, 0.03, 0.03))
    ret(img, w - 5, 0, w, h, (0.03, 0.03, 0.03))
    for i, t in enumerate(("33", "1203")):
        texto(img, t, (w - largura_texto(t, e) + e) // 2, int((2.2 + 11.3 * i) * e), e, (0.03, 0.03, 0.03))
    return img


def tex_grade():
    """Grade da passarela (0,42 × 1,26 m; um recorte não se repete)."""
    w, h = 128, 384
    img = np.zeros((h, w, 4), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    img[((xx % 9) < 4) | ((yy % 32) < 5)] = (0.30, 0.31, 0.33, 1)
    return img


def materiais(placa="IHT-1985"):
    pasta = pasta_temporaria()
    png = lambda n, t: salvar_png("tanque_" + n, t, pasta)
    M = materiais_basicos(ZARCAO, metal_pintura=0.05, aspereza_pintura=0.45)
    nome, M["proporcao_nome"] = carreta.tex_nome("PORTOMAR", ZARCAO, estencil=True)
    M.update({
        "chassi_pintado": material("chassi_marinho", tuple(c * 1.3 for c in MARINHO), 0.05, 0.55),
        "casco_claro": material("casco_aco", (1, 1, 1), 0.35, 0.36, png("casco_claro", tex_casco(ACO_CLARO, 3, 0.05))),
        "casco_zarcao": material("casco_zarcao", (1, 1, 1), 0.05, 0.45, png("casco_zarcao", tex_casco(ZARCAO, 5, 0.10))),
        "linha": material("linha_dagua", MARINHO, 0.05, 0.45),
        "branco": material("branco_liso", BRANCO, 0.05, 0.45),
        "aco": material("aco_cinza", (0.40, 0.41, 0.43), 0.6, 0.42),
        "aco_claro": material("aco_claro", ACO_CLARO, 0.45, 0.36),
        "aco_escuro": material("aco_escuro", (0.07, 0.07, 0.075), 0.4, 0.6),
        "grade": material("grade", (1, 1, 1), 0.4, 0.5, png("grade", tex_grade()), recorte=True),
        "nome": material("letreiro_tanque", (1, 1, 1), 0.05, 0.45, png("letreiro", nome), recorte=True),
        "ancora": material("ancora", (1, 1, 1), 0.0, 0.45, png("ancora", tex_ancora()), recorte=True),
        "fogo": material("losango", (1, 1, 1), 0.0, 0.5, png("losango", tex_risco_fogo()), recorte=True),
        "onu": material("painel_onu", (1, 1, 1), 0.0, 0.5, png("onu", tex_painel_onu())),
        "parabarro": material("parabarro", (1, 1, 1), 0.0, 0.8, png("parabarro", tex_letreiro("PORTOMAR", 4, (0.80, 0.80, 0.78))), recorte=True),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, png("zebrado", caminhao.tex_zebrado())),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, png("lanterna", caminhao.tex_lanterna()), emissao=0.3),
        "ambar": material("ambar", (0.92, 0.36, 0.03), 0.1, 0.2, emissao=0.4),
        "vermelho": material("luz_vermelha", (0.60, 0.02, 0.02), 0.1, 0.2, emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, png("placa", tex_placa(placa))),
        "roda": material("roda", (1, 1, 1), 0.3, 0.45, png("roda", caminhao.tex_roda(srgb(BRANCO), 0.30, 6, fina=True))),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, png("pneu", tex_pneu())),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, png("flanco", tex_flanco("CAICARA CARGA 1100-22"))),
        "extintor": material("extintor", (0.55, 0.02, 0.015), 0.1, 0.35),
        "amarelo": material("tampao_amarelo", (0.80, 0.50, 0.03), 0.05, 0.45),
        "verde": material("tampao_verde", (0.03, 0.26, 0.09), 0.05, 0.45),
        "azul": material("tampao_azul", (0.03, 0.13, 0.40), 0.05, 0.45),
    })
    M["zarcao_liso"] = M["pintura"]
    M["vermelho_liso"] = M["extintor"]
    M["anel"] = M["aco_claro"]      # os do meio, na parte clara do casco
    return M


# ================================================================ o tanque

def contorno():
    """O oval, de baixo para cima pela direita e de cima para baixo pela
    esquerda: (x, y, v)."""
    direita = [(meia_largura(y), y) for y in YS]
    pts = direita + [(-x, y) for x, y in reversed(direita[1:-1])]
    v, saida = 0.0, []
    for i, p in enumerate(pts):
        if i:
            v += math.dist(p, pts[i - 1])
        saida.append((*p, v))
    return saida


def casco(M):
    m = Malha("casco")
    pts = contorno()
    n = len(pts)
    volta = pts[-1][2] + math.dist(pts[-1][:2], pts[0][:2])
    for i in range(n):
        (xa, ya, va), (xb, yb, vb) = pts[i], pts[(i + 1) % n]
        vb = volta if i == n - 1 else vb
        mat = M["casco_zarcao"] if (ya + yb) / 2 < Y_LINHA else M["casco_claro"]
        q = [(xa, ya, Z1), (xa, ya, Z0), (xb, yb, Z0), (xb, yb, Z1)]
        u = (Z1 - Z0) / SOLDA
        m.face([bl(*p) for p in q], mat, [(0, va / 0.75), (u, va / 0.75), (u, vb / 0.75), (0, vb / 0.75)])
    # As calotas, de zarcão, abauladas.
    rs = [1.0, 0.96, 0.88, 0.76, 0.61, 0.43, 0.22]
    for z, s in ((Z0, -1), (Z1, 1)):
        aneis = [[(x * r, Y_MEIO + (y - Y_MEIO) * r, z + s * CALOTA * math.sqrt(1 - r * r)) for x, y, _ in pts] for r in rs]
        for a, b in zip(aneis, aneis[1:]):
            for i in range(n):
                j = (i + 1) % n
                q = [a[i], a[j], b[j], b[i]]
                m.face([bl(*p) for p in (q if s == 1 else q[::-1])], M["pintura"])
        fim = (0, Y_MEIO, z + s * CALOTA)
        for i in range(n):
            q = [aneis[-1][i], aneis[-1][(i + 1) % n], fim]
            m.face([bl(*p) for p in (q if s == 1 else q[::-1])], M["pintura"])
    ob = m.objeto(angulo_suave=48)
    return [ob]


def anel(M, z, meia, sai, mat, mat_baixo=None):
    """Anel de reforço em volta do casco."""
    m = Malha("anel")
    pts = contorno()
    cx = lambda x, y: (x * (1 + sai / A), Y_MEIO + (y - Y_MEIO) * (1 + sai / B))
    n = len(pts)
    for i in range(n):
        a, b = pts[i][:2], pts[(i + 1) % n][:2]
        fa, fb = cx(*a), cx(*b)
        mm = mat_baixo if mat_baixo and (a[1] + b[1]) / 2 < Y_LINHA else mat
        m.face([bl(*p) for p in ((*fa, z + meia), (*fa, z - meia), (*fb, z - meia), (*fb, z + meia))], mm)
        for zz, s in ((z + meia, 1), (z - meia, -1)):
            q = [(*a, zz), (*fa, zz), (*fb, zz), (*b, zz)]
            m.face([bl(*p) for p in (q if s == 1 else q[::-1])], mm)
    return m.objeto(angulo_suave=40)


def no_casco(malha, lado, z0, z1, y0, y1, m, sai=0.0045):
    """Pintura no lado do casco, colada nas faces dele, lida de fora."""
    ys = [y0] + [y for y in YS if y0 < y < y1] + [y1]
    xs = [meia_largura(y) for y in YS]
    for ya, yb in zip(ys, ys[1:]):
        xa, xb = [lado * (float(np.interp(y, YS, xs)) + sai) for y in (ya, yb)]
        va, vb = [(y - y0) / (y1 - y0) for y in (ya, yb)]
        if lado == 1:
            q = [(xa, ya, z1), (xa, ya, z0), (xb, yb, z0), (xb, yb, z1)]
        else:
            q = [(xa, ya, z0), (xa, ya, z1), (xb, yb, z1), (xb, yb, z0)]
        malha.face([bl(*p) for p in q], m, [(0, va), (1, va), (1, vb), (0, vb)])


def na_calota(malha, s, xc, yc, meia, m, sai=0.006, passos=8):
    """Emblema na calota da frente (s = -1) ou de trás (s = 1)."""
    def ponto(i, j):
        x, y = xc + meia * (2 * i / passos - 1), yc + meia * (2 * j / passos - 1)
        r = min(((abs(x) / A) ** EXP + (abs(y - Y_MEIO) / B) ** EXP) ** (1 / EXP), 1.0)
        return (x, y, (Z1 if s == 1 else Z0) + s * (CALOTA * math.sqrt(1 - r * r) + sai))
    for i in range(passos):
        for j in range(passos):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            uv = [(a / passos if s == 1 else 1 - a / passos, b / passos) for a, b in q]
            pts = [bl(*ponto(a, b)) for a, b in q]
            malha.face(pts if s == 1 else pts[::-1], m, uv if s == 1 else uv[::-1])


def em_cima(M):
    """Bocas de visita, calhas, passarela, corrimão e a escada de trás."""
    partes = []
    # As duas calhas que seguram o que respinga.
    for x in (-0.80, 0.80):
        partes.append(caixa_corpo("calha", (x - 0.012, topo(x) - 0.03, Z0 + 0.10), (x + 0.012, topo(0) + 0.05, Z1 - 0.10), M["aco_claro"], 0.0))
    for z in (Z0 + 0.10, Z1 - 0.10):
        pts = [(x, topo(x) - 0.03) for x in np.linspace(-0.80, 0.80, 9)]
        partes.append(solido_extrudado_z("calha_ponta", pts + [(0.80, topo(0) + 0.05), (-0.80, topo(0) + 0.05)], z - 0.012, z + 0.012, M["aco_claro"]))
    # Passarela de grade, à esquerda das bocas.
    xa, xb, y = -0.68, -0.26, topo(0) + 0.075
    g = Malha("grade")
    zs = np.linspace(Z0 + 0.25, Z1 - 0.25, VAOS_PASSARELA + 1)
    for za, zb in zip(zs, zs[1:]):
        g.face([bl(*p) for p in ((xa, y, zb), (xb, y, zb), (xb, y, za), (xa, y, za))], M["grade"], [(0, 0), (1, 0), (1, 1), (0, 1)])
    partes.append(g.objeto())
    for x in (xa, xb):
        partes.append(caixa_corpo("longarina_passarela", (x - 0.015, y - 0.045, Z0 + 0.25), (x + 0.015, y + 0.006, Z1 - 0.25), M["aco"], 0.0))
    for z in np.linspace(Z0 + 0.4, Z1 - 0.4, VAOS_PASSARELA + 1):
        partes.append(caixa_corpo("pe_passarela", (xa, topo(xa) - 0.02, z - 0.015), (xb, y - 0.02, z + 0.015), M["aco"], 0.0))
    # Corrimão, do lado de fora da passarela.
    x, h = xa - 0.03, ALTURA_CORRIMAO
    partes.append(tubo_corpo("corrimao", [(x, y, Z1 - 0.28), (x, y + h - 0.08, Z1 - 0.28), (x, y + h, Z1 - 0.36), (x, y + h, Z0 + 0.36), (x, y + h - 0.08, Z0 + 0.28), (x, y, Z0 + 0.28)], 0.018, M["amarelo"], 6, plano=(1, 0, 0)))
    partes.append(tubo_corpo("corrimao_meio", [(x, y + h * 0.5, Z1 - 0.28), (x, y + h * 0.5, Z0 + 0.28)], 0.012, M["amarelo"], 6))
    for z in np.linspace(Z0 + 0.28, Z1 - 0.28, VAOS_CORRIMAO + 1)[1:-1]:
        partes.append(tubo_corpo("montante", [(x, y - 0.06, z), (x, y + h, z)], 0.013, M["amarelo"], 6))
    # Gargalo de cada boca, com a válvula de alívio ao lado.
    for i, z in enumerate(BOCAS):
        y0 = topo(0) - 0.03
        partes.append(cilindro_corpo("gargalo", (X_BOCA, y0 + 0.07, z), 0.27, 0.14, "Y", M["aco_claro"], 20))
        partes.append(cilindro_corpo("flange", (X_BOCA, y0 + 0.135, z), 0.30, 0.022, "Y", M["aco"], 20))
        partes.append(cilindro_corpo("alivio", (X_BOCA + 0.05, y0 + 0.09, z + 0.52), 0.05, 0.16, "Y", M["aco"], 10))
        partes.append(cilindro_corpo("chapeu_alivio", (X_BOCA + 0.05, y0 + 0.18, z + 0.52), 0.075, 0.03, "Y", M["zarcao_liso"], 10))
        tampa(M, i + 1, z, y0 + 0.148)
    # Tubo de vapor, ligando as bocas.
    partes.append(tubo_corpo("vapor", [(0.58, topo(0.58) + 0.03, BOCAS[0]), (0.58, topo(0.58) + 0.03, BOCAS[-1])], 0.035, M["aco"], 8))
    for z in BOCAS:
        partes.append(tubo_corpo("ramal", [(0.58, topo(0.58) + 0.03, z), (X_BOCA + 0.24, topo(0) + 0.03, z)], 0.028, M["aco"], 6, plano=(0, 0, 1)))
    # Escada atrás, à esquerda, que termina na passarela.
    z = Z_T + 0.10
    for x in (-0.98, -0.62):
        partes.append(tubo_corpo("escada", [(x, -0.42, z), (x, y - 0.18, z), (x, y + 0.02, z - 0.10), (x, y + 0.04, Z1 - 0.28)], 0.018, M["aco"], 6, plano=(1, 0, 0)))
    for yy in np.arange(-0.36, y - 0.15, 0.27):
        partes.append(tubo_corpo("degrau", [(-0.98, yy, z), (-0.62, yy, z)], 0.015, M["aco"], 6))
    for yy in (0.30, 1.45):
        for x in (-0.98, -0.62):
            partes.append(tubo_corpo("fixa_escada", [(x, yy, z), (x, yy, Z1 - 0.02)], 0.013, M["aco"], 5))
    return partes


def solido_extrudado_z(nome, pts, za, zb, m):
    """Placa fina de perfil (x, y), no plano da seção do tanque."""
    ml = Malha(nome)
    ml.face([bl(x, y, zb) for x, y in pts], m)
    ml.face([bl(x, y, za) for x, y in reversed(pts)], m)
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
        ml.face([bl(xa, ya, za), bl(xb, yb, za), bl(xb, yb, zb), bl(xa, ya, zb)], m)
    ob = ml.objeto()
    bm_normais(ob)
    return ob


def bm_normais(ob):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def tampa(M, i, z, y):
    """A tampa de uma boca, com a origem na dobradiça (à direita)."""
    partes = [cilindro_corpo("disco", (X_BOCA, y + 0.016, z), 0.285, 0.026, "Y", M["zarcao_liso"], 20),
              cilindro_corpo("domo", (X_BOCA, y + 0.040, z), 0.17, 0.030, "Y", M["zarcao_liso"], 16),
              caixa_corpo("dobradica", (X_BOCA + 0.20, y + 0.005, z - 0.06), (X_BOCA + 0.33, y + 0.036, z + 0.06), M["aco"], 0.004),
              caixa_corpo("fecho", (X_BOCA - 0.34, y + 0.008, z - 0.03), (X_BOCA - 0.22, y + 0.040, z + 0.03), M["aco"], 0.004),
              tubo_corpo("alca", [(X_BOCA - 0.10, y + 0.05, z - 0.08), (X_BOCA - 0.10, y + 0.10, z - 0.08), (X_BOCA - 0.10, y + 0.10, z + 0.08), (X_BOCA - 0.10, y + 0.05, z + 0.08)], 0.010, M["aco"], 5, plano=(1, 0, 0))]
    ob = unir("tampa_%d" % i, partes)
    h = bl(X_BOCA + 0.32, y + 0.01, z)
    ob.data.transform(Matrix.Translation((-h[0], -h[1], -h[2])))
    ob.location = h
    return ob


def bercos(M, zs):
    """Chapas que abraçam o fundo do casco."""
    partes = []
    for z in zs:
        xs = np.linspace(-0.92, 0.92, 11)
        fundo = [(x, 2 * Y_MEIO - topo(x) + 0.03) for x in xs]
        partes.append(solido_extrudado_z("berco", [(-0.55, Y_QUADRO - 0.06), (0.55, Y_QUADRO - 0.06)] + fundo[::-1], z - 0.035, z + 0.035, M["chassi_pintado"]))
    return partes


def tubos_de_mangote(M, za, zb, suportes):
    """Tubos que guardam os mangotes, dos dois lados, com a tampa nas pontas."""
    partes = []
    for lado in (1, -1):
        x = lado * 0.98
        partes.append(cilindro_corpo("tubo_mangote", (x, 0.13, (za + zb) / 2), 0.115, zb - za, "Z", M["aco_claro"], 16))
        for z in (za - 0.01, zb + 0.01):
            partes.append(cilindro_corpo("tampa_mangote", (x, 0.13, z), 0.125, 0.05, "Z", M["zarcao_liso"], 16))
        for z in suportes:
            a, b = sorted((lado * 0.50, lado * 1.02))
            partes.append(caixa_corpo("suporte_mangote", (a, -0.03, z - 0.03), (b, 0.03, z + 0.03), M["chassi_pintado"]))
    return partes


def descarga(M, za, cores):
    """Descarga, à direita: a calha, um engate com tampão por cor e os canos."""
    partes = []
    zb = za + 0.12 + 0.42 * len(cores)
    partes.append(caixa_corpo("calha_descarga", (0.60, -0.62, za), (1.20, -0.585, zb), M["aco"], 0.006))
    partes.append(caixa_corpo("aba_descarga", (1.185, -0.62, za), (1.205, -0.53, zb), M["aco"], 0.003))
    for z in (za + 0.02, zb - 0.02):
        partes.append(caixa_corpo("lado_descarga", (0.60, -0.60, z - 0.015), (1.19, 0.0, z + 0.015), M["chassi_pintado"], 0.004))
    for i, cor in enumerate(cores):
        z = za + 0.27 + i * 0.42
        partes.append(tubo_corpo("cano", [(0.30, 0.22, z), (0.62, -0.10, z), (0.72, -0.34, z), (0.96, -0.34, z)], 0.052, M["aco_claro"], 10, plano=(0, 0, 1)))
        partes.append(cilindro_corpo("valvula", (0.90, -0.34, z), 0.082, 0.10, "X", M["aco"], 12))
        partes.append(cilindro_corpo("engate", (1.02, -0.34, z), 0.066, 0.14, "X", M["aco"], 14))
        partes.append(cilindro_corpo("tampao", (1.105, -0.34, z), 0.078, 0.045, "X", M[cor], 14))
        partes.append(tubo_corpo("alavanca_valvula", [(0.90, -0.27, z), (0.90, -0.17, z), (0.98, -0.12, z)], 0.011, M[cor], 5, plano=(0, 0, 1)))
    return partes


def barra_lateral(M, lado, z0, z1):
    """Barras de proteção lateral."""
    partes = []
    for y in (-0.36, -0.64):
        a, b = sorted((lado * 1.17, lado * 1.205))
        partes.append(caixa_corpo("barra_lateral", (a, y - 0.045, z0), (b, y + 0.045, z1), M["aco_claro"], 0.006))
    for z in (z0 + 0.25, z1 - 0.25):
        a, b = sorted((lado * 1.12, lado * 1.175))
        partes.append(caixa_corpo("haste_barra", (a, -0.70, z - 0.035), (b, 0.02, z + 0.035), M["chassi_pintado"], 0.004))
        a, b = sorted((lado * 0.50, lado * 1.17))
        partes.append(caixa_corpo("mao_barra", (a, -0.03, z - 0.03), (b, 0.02, z + 0.03), M["chassi_pintado"]))
    return partes


def ferramentas(M, za):
    """Caixa de ferramentas, à esquerda."""
    return [caixa_corpo("ferramentas", (-1.18, -0.60, za), (-0.66, -0.04, za + 0.90), M["pintura"], 0.02, 2),
            caixa_corpo("tampa_ferramentas", (-1.195, -0.55, za + 0.05), (-1.175, -0.09, za + 0.85), M["pintura"], 0.006, 2),
            caixa_corpo("fecho", (-1.212, -0.35, za + 0.40), (-1.19, -0.29, za + 0.50), M["aco"], 0.004),
            caixa_corpo("suporte_ferramentas", (-1.10, -0.06, za + 0.10), (-0.52, 0.02, za + 0.80), M["chassi_pintado"])]


def extintores(M, zs):
    """Extintores em fila, à esquerda."""
    partes = []
    for z in zs:
        partes.append(cilindro_corpo("extintor", (-1.04, -0.33, z), 0.095, 0.46, "Y", M["extintor"], 14))
        partes.append(cilindro_corpo("gola_extintor", (-1.04, -0.08, z), 0.04, 0.07, "Y", M["aco_escuro"], 8))
        partes.append(caixa_corpo("cinta_extintor", (-1.14, -0.36, z - 0.10), (-0.94, -0.31, z + 0.10), M["aco"], 0.0))
    partes.append(caixa_corpo("suporte_extintor", (-0.96, -0.60, zs[0] - 0.14), (-0.90, 0.0, zs[-1] + 0.14), M["chassi_pintado"], 0.004))
    partes.append(caixa_corpo("mao_extintor", (-0.94, -0.04, zs[0] - 0.12), (-0.50, 0.02, zs[-1] + 0.12), M["chassi_pintado"]))
    return partes


def estepe(M, z):
    """Estepe deitado entre as longarinas, num berço de tubo."""
    roda = comum.roda("estepe", Vector((0, 0, 0)), 1, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                      mat_interno=M["chassi"], largura=0.24, raio_aro=0.30, lados=20, mat_flanco=M["flanco"])
    roda.rotation_euler = (0, math.radians(90), 0)
    roda.location = bl(0.0, -0.44, z)
    partes = [roda]
    for dz in (-0.22, 0.22):
        partes.append(tubo_corpo("berco_estepe", [(-0.46, Y_VIGA, z + dz), (-0.46, -0.585, z + dz), (0.46, -0.585, z + dz), (0.46, Y_VIGA, z + dz)], 0.016, M["aco_escuro"], 6, plano=(0, 1, 0)))
    return partes


def embaixo(M):
    """Berços do tanque, tubos dos mangotes, descarga, extintores e estepe."""
    partes = bercos(M, (0.55, 2.45, 4.35, 6.25, 8.0, 9.55, 11.1))
    partes += tubos_de_mangote(M, 1.85, 7.25, (2.45, 4.35, 6.25))
    partes += descarga(M, 4.95, ("vermelho_liso", "amarelo", "verde", "azul"))
    # Entre os pés e a descarga, e até as ferramentas, à esquerda.
    partes += barra_lateral(M, 1, 2.75, 4.75) + barra_lateral(M, -1, 2.75, 4.45)
    partes += ferramentas(M, 4.70) + extintores(M, (5.92, 6.30))
    partes.append(cilindro_corpo("tanque_ar", (-0.78, -0.22, 7.10), 0.125, 0.70, "Z", M["aco_escuro"], 18))
    return partes + estepe(M, 3.55)


def aneis(M):
    """Os anéis de reforço: grossos nas pontas, rentes no meio."""
    partes = []
    for z in ANEIS:
        ponta = z in (ANEIS[0], ANEIS[-1])
        partes.append(anel(M, z, 0.035 if ponta else 0.028, 0.012 if ponta else 0.0022, M["aco_claro"] if ponta else M["anel"], None if ponta else M["pintura"]))
    return partes


def travessa_de_tras(M, det, z_t):
    """A travessa que segura as lanternas, a placa e o painel da ONU."""
    partes = [caixa_corpo("travessa_tras", (-1.18, Y_QUADRO - 0.10, z_t - 0.16), (1.18, Y_QUADRO + 0.05, z_t - 0.03), M["chassi_pintado"], 0.012, 2)]
    partes.append(caixa_corpo("suporte_placa", (-0.21, -0.30, z_t - 0.085), (0.21, -0.13, z_t - 0.065), M["chassi"], 0.004))
    a, b = bl(-0.20, -0.285, z_t - 0.061), bl(0.20, -0.15, z_t - 0.061)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["placa"])
    partes.append(caixa_corpo("chapa_onu", (0.40, 0.125, z_t - 0.075), (0.90, 0.415, z_t - 0.055), M["aco_escuro"], 0.004))
    a, b = bl(0.41, 0.135, z_t - 0.051), bl(0.89, 0.405, z_t - 0.051)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["onu"])
    partes.append(caixa_corpo("haste_onu", (0.62, 0.05, z_t - 0.095), (0.68, 0.30, z_t - 0.072), M["aco"]))
    return partes


def luzes(M, zs):
    """Luzes âmbar nos lados e no alto da frente, vermelhas no alto de trás, e
    as tomadas de ar e de luz na frente, num suporte."""
    partes = []
    for z in zs:
        partes += dos_dois_lados("luz_lateral", meia_largura(0.45) - 0.02, meia_largura(0.45) + 0.022, 0.42, 0.48, z - 0.05, z + 0.05, M["ambar"], 0.006)
    for x in (-0.45, 0.45):
        y = topo(x)
        partes.append(caixa_corpo("luz_frente", (x - 0.05, y - 0.005, Z0 - 0.035), (x + 0.05, y + 0.05, Z0 + 0.01), M["ambar"], 0.006))
        partes.append(caixa_corpo("luz_tras", (x - 0.05, y - 0.005, Z1 - 0.01), (x + 0.05, y + 0.05, Z1 + 0.035), M["vermelho"], 0.006))
    partes.append(caixa_corpo("suporte_tomadas", (-0.36, 0.0, Z_F + 0.13), (0.36, 0.17, Z_F + 0.15), M["chassi_pintado"], 0.006))
    for x, m in ((-0.24, "vermelho"), (-0.10, "azul"), (0.22, "aco")):
        partes.append(cilindro_corpo("tomada", (x, 0.10, Z_F + 0.11), 0.028, 0.05, "Z", M[m], 10))
    return partes


def travessas(M, z_t, n):
    partes = []
    for i in range(n):
        z = Z_F + 0.35 + (z_t - Z_F - 0.55) * i / (n - 1)
        partes.append(caixa_corpo("travessa", (-0.42, Y_QUADRO - 0.12, z - 0.035), (0.42, Y_QUADRO - 0.01, z + 0.035), M["chassi_pintado"]))
    return partes


def colisao_do_tanque():
    carreta.colisao("tanque", (-A, 0.45, Z_F + 0.10), (A, Y_MEIO + 0.53 * B / 0.82, Z_T - 0.05))
    carreta.colisao("tanque_meio", (-0.82, Y_QUADRO, Z_F + 0.15), (0.82, topo(0) + 0.06, Z_T - 0.10))


def construir():
    M = materiais()
    det = Malha("detalhes")
    partes = []
    partes += carreta.longarinas(M, Z_F + 0.15, Z_T - 0.10, Y_QUADRO, 0.0, Y_VIGA)
    partes += carreta.pino_rei(M, Z_F + 0.16)
    partes += travessas(M, Z_T, 10)
    partes += casco(M) + aneis(M)
    # A linha-d'água, o nome e a âncora.
    pinta = Malha("pintura_casco")
    for lado in (1, -1):
        no_casco(pinta, lado, Z0 + 0.04, Z1 - 0.04, Y_LINHA, Y_LINHA + 0.075, M["linha"])
        alt = 0.66
        comp = alt * M["proporcao_nome"]
        zc = 4.75
        no_casco(pinta, lado, zc - comp / 2, zc + comp / 2, 0.83, 0.83 + alt, M["nome"])
        zc = 9.6
        no_casco(pinta, lado, zc - 0.36, zc + 0.36, 0.80, 1.52, M["ancora"])
        # Os avisos de carga perigosa, no zarcão.
        no_casco(pinta, lado, 11.05, 11.45, 0.86, 1.26, M["fogo"])
    na_calota(pinta, 1, 0.12, 1.02, 0.44, M["ancora"])
    na_calota(pinta, -1, 0.0, 1.00, 0.50, M["ancora"])
    na_calota(pinta, 1, 0.83, 1.12, 0.19, M["fogo"], 0.006)
    partes.append(pinta.objeto(angulo_suave=48))
    partes += em_cima(M)
    partes += embaixo(M)
    partes += carreta.eixos(M, EIXOS, Y_RODA, Y_VIGA)
    partes += carreta.para_lamas(M, EIXOS, Y_RODA)
    partes += carreta.traseira(M, det, Z_T, Y_QUADRO - 0.02)
    partes += travessa_de_tras(M, det, Z_T)
    partes += luzes(M, (1.0, 2.6, 7.6))

    partes.append(det.objeto())
    unir("carroceria", partes)
    carreta.pes_de_apoio(M, 2.2, y_topo=0.02)
    carreta.rodas(M, EIXOS, Y_RODA)

    colisao_do_tanque()
    carreta.colisao("chassi", (-0.52, Y_VIGA, 1.9), (0.52, Y_QUADRO, Z_T - 0.1))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    carreta.exportar(NOME)
    if "--previa" in args:
        carreta.deslocar(dy=(Z_F + Z_T) / 2)
        comum.previa(NOME, 14.0, alvo_z=1.6)
