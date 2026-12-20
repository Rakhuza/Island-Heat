"""Gera a prancha rebaixada Transilha: o semirreboque que leva máquinas e
caminhões.

Três eixos de rodas baixas atrás, pescoço alto sobre a quinta roda e, no meio,
o assoalho de tábuas a 62 cm do chão. Atrás, uma ladeira curta sobe até a
plataforma de chapa xadrez em cima das rodas, e duas rampas descem até o chão:
quem embarca entra por trás, dirigindo. Estilo PS2.

O jogo mexe em alguns objetos do .glb:
  rampa_traseira        as duas rampas, com a origem na dobradiça: -90 graus em
                        X fecha (em pé) e ABERTURA desce até o chão
  pes, lanternas, roda_<eixo><e|d>  como na cegonha

Gera também a colisão (veiculos/dados/carretas/prancha_colisao.tscn), com o
pivô das rampas.

    python3 ferramentas/blender/carretas/gerar_prancha.py [-- --previa]
    blender --background --python ferramentas/blender/carretas/gerar_prancha.py [-- --previa]

Saída: assets/modelos/carretas/prancha.glb e a colisão.
"""

import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, ".."))
import comum  # noqa: E402

comum.geometria(raio_roda=0.42)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import carreta  # noqa: E402
from carreta import VIGA, bl, caixa_corpo, cilindro_corpo, dos_dois_lados, perfil, srgb, tubo_corpo  # noqa: E402
import caminhao  # noqa: E402
from transilha import AZUL, AZUL_ESCURO, BRANCO, LARANJA, tex_emblema  # noqa: E402

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

NOME = "prancha"
AMARELO = (0.80, 0.50, 0.03)
W = 1.30                            # meia largura do assoalho
X_N = 1.05                          # meia largura do pescoço, que livra a cabine nas curvas
EIXOS = (10.6, 11.7, 12.8)
Y_RODA = -0.88
Z_F, Z_T = -0.50, 13.60
# O perfil: pescoço, descida, assoalho baixo, ladeira e plataforma de trás.
Y_PESCOCO, Z_PESCOCO = 0.46, 1.62   # topo do pescoço e onde ele acaba
Z_BAIXO_F, Z_BAIXO_T = 2.22, 8.70   # o assoalho baixo
Y_BAIXO = -0.68                     # a 62 cm do chão
Y_TRAS, Z_TRAS = -0.28, 10.00       # a plataforma, a 1,02 m, e onde ela começa
Y_FUNDO = -0.97                     # o fundo das vigas: 33 cm de vão livre
DOBRADICA = (0.0, Y_TRAS, Z_T)
RAMPA = 3.10                        # comprimento
RAMPA_X = (0.40, 1.24)              # de onde até onde vai cada uma
GROSSURA = 0.09
ABERTURA = math.degrees(math.asin((1.30 + Y_TRAS) / RAMPA))
FRASE = "LEVO ATE QUEM LEVA"

# Topo e fundo da viga de fora, da frente para trás: (z, y).
TOPO = [(Z_F, Y_PESCOCO), (Z_PESCOCO, Y_PESCOCO), (Z_BAIXO_F, Y_BAIXO), (Z_BAIXO_T, Y_BAIXO), (Z_TRAS, Y_TRAS), (Z_T, Y_TRAS)]
# A descida do pescoço passa atrás das rodas do cavalo (1,67 m do pino-rei).
FUNDO = [(Z_F, 0.0), (1.49, 0.0), (1.73, -0.32), (1.78, Y_FUNDO), (9.00, Y_FUNDO), (9.95, -0.46), (Z_T, -0.46)]


def em(linha, z):
    return float(np.interp(z, [p[0] for p in linha], [p[1] for p in linha]))


# ================================================================ texturas

def tex_tabuas():
    """Três tábuas do assoalho, ao longo da carreta: veios, pregos, óleo e as
    marcas das esteiras. U atravessa, V corre ao longo."""
    w, h = 256, 512
    rng = np.random.default_rng(21)
    img = nova_img(w, h, (0.50, 0.38, 0.26))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for k in range(3):
        a, b = int(k * w / 3), int((k + 1) * w / 3)
        tom = rng.uniform(0.86, 1.08)
        veio = np.sin((xx[:, a:b] - a) * 0.55 + 1.6 * np.sin(yy[:, a:b] * 0.018 + k * 2.1)) * 0.06 + np.sin((xx[:, a:b] - a) * 1.7 + yy[:, a:b] * 0.01) * 0.03
        img[:, a:b, :3] *= (tom + veio)[..., None]
        img[:, a:a + 3, :3] *= 0.35
        emenda = int(rng.uniform(0.1, 0.9) * h)
        img[emenda:emenda + 3, a:b, :3] *= 0.4
        for y in (emenda - 12, emenda + 14, (emenda + h // 2) % h):
            for x in (a + 18, b - 18):
                d = np.hypot(xx - x, yy - y % h)
                img[d < 3.2, :3] = (0.22, 0.21, 0.21)
    for _ in range(12):                 # manchas de óleo
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(8, 30)
        dx = np.minimum(np.abs(xx - x), w - np.abs(xx - x))
        dy = np.minimum(np.abs(yy - y), h - np.abs(yy - y))
        img[..., :3] *= (1 - 0.35 * np.clip(1.2 - np.hypot(dx, dy * 0.7) / r, 0, 1))[..., None]
    for _ in range(60):                 # riscos
        x, y, c = rng.integers(0, w), rng.integers(0, h - 60), rng.integers(10, 60)
        img[y:y + c, x, :3] *= rng.choice((0.8, 1.14))
    return np.clip(img, 0, 1)


def tex_xadrez():
    """Chapa xadrez, gasta onde passam os pneus."""
    n = 128
    img = nova_img(n, n, (0.40, 0.41, 0.43))
    yy, xx = np.mgrid[0:n, 0:n]
    cx, cy = xx % 32 - 16, yy % 32 - 16
    par = ((xx // 32 + yy // 32) % 2) == 0
    u = np.where(par, cx + cy, cx - cy)
    v = np.where(par, cx - cy, cx + cy)
    ressalto = (np.abs(u) < 15) & (np.abs(v) < 4)
    sombra = (np.abs(u - 1) < 15) & (np.abs(v - 2) < 4)
    img[sombra, :3] *= 0.55
    img[ressalto, :3] = (0.62, 0.63, 0.65)
    return img


def tex_frase():
    e = 8
    img = tex_letreiro(FRASE, e, srgb(BRANCO))
    acento_agudo(img, FRASE.index("ATE") + 2, e, (*srgb(BRANCO), 1.0))
    return img


def tex_especial():
    """A placa de trás: CARGA ESPECIAL, laranja com a borda zebrada."""
    e = 6
    linhas = ("CARGA", "ESPECIAL")
    w, h = largura_texto(linhas[1], e) + 10 * e, 26 * e
    img = nova_img(w, h, srgb((0.86, 0.33, 0.02)))
    ret(img, 0, 0, w, e, (0.03, 0.03, 0.03))
    ret(img, 0, h - e, w, h, (0.03, 0.03, 0.03))
    ret(img, 0, 0, e, h, (0.03, 0.03, 0.03))
    ret(img, w - e, 0, w, h, (0.03, 0.03, 0.03))
    for i, t in enumerate(linhas):
        texto(img, t, (w - largura_texto(t, e) + e) // 2, (4 + 10 * i) * e, e, (0.03, 0.03, 0.03))
    return img


def materiais():
    pasta = pasta_temporaria()
    png = lambda n, t: salvar_png("prancha_" + n, t, pasta)
    M = materiais_basicos(AZUL, metal_pintura=0.08, aspereza_pintura=0.40)
    nome, M["proporcao_nome"] = carreta.tex_nome("TRANSILHA", BRANCO, inclina=0.20, h=192)
    M.update({
        "chassi_pintado": material("chassi_azul", tuple(c * 0.45 for c in AZUL), 0.05, 0.60),
        "branco": material("branco_liso", BRANCO, 0.05, 0.42),
        "laranja": material("faixa_laranja", LARANJA, 0.05, 0.40),
        "escura": material("faixa_azul_escura", AZUL_ESCURO, 0.05, 0.40),
        "aco": material("aco_cinza", (0.40, 0.41, 0.43), 0.6, 0.42),
        "aco_escuro": material("aco_escuro", (0.07, 0.07, 0.075), 0.4, 0.6),
        "amarelo": material("amarelo_aviso", AMARELO, 0.05, 0.45),
        "tabuas": material("tabuas", (1, 1, 1), 0.0, 0.85, png("tabuas", tex_tabuas())),
        "xadrez": material("chapa_xadrez", (1, 1, 1), 0.5, 0.5, png("xadrez", tex_xadrez())),
        "nome": material("letreiro_prancha", (1, 1, 1), 0.05, 0.42, png("letreiro", nome), recorte=True),
        "emblema": material("emblema", (1, 1, 1), 0.0, 0.42, png("emblema", tex_emblema()), recorte=True),
        "frase": material("frase", (1, 1, 1), 0.0, 0.55, png("frase", tex_frase()), recorte=True),
        "especial": material("placa_especial", (1, 1, 1), 0.0, 0.5, png("especial", tex_especial())),
        "parabarro": material("parabarro", (1, 1, 1), 0.0, 0.8, png("parabarro", tex_letreiro("TRANSILHA", 4, (0.80, 0.80, 0.78))), recorte=True),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, png("zebrado", caminhao.tex_zebrado())),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, png("lanterna", caminhao.tex_lanterna()), emissao=0.3),
        "ambar": material("ambar", (0.92, 0.36, 0.03), 0.1, 0.2, emissao=0.4),
        "vermelho": material("luz_vermelha", (0.60, 0.02, 0.02), 0.1, 0.2, emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, png("placa", tex_placa("IHP-1986"))),
        "roda": material("roda", (1, 1, 1), 0.3, 0.45, png("roda", caminhao.tex_roda(srgb(BRANCO), 0.25, 6, fina=True))),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, png("pneu", tex_pneu())),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, png("flanco", tex_flanco("CAICARA BAIXA 275-70"))),
    })
    return M


# ================================================================ a estrutura

def piso(malha, x0, x1, za, zb, ya, yb, m, pu, pv, sai=0.003):
    """Um quadro do piso, plano ou em ladeira, visto de cima."""
    L = math.hypot(zb - za, yb - ya)
    q = [(x0, yb + sai, zb), (x1, yb + sai, zb), (x1, ya + sai, za), (x0, ya + sai, za)]
    malha.face([bl(*p) for p in q], m, [(x0 / pu, 0), (x1 / pu, 0), (x1 / pu, L / pv), (x0 / pu, L / pv)])


def estrutura(M, det):
    partes = []
    # Vigas de fora: as do pescoço, mais juntas, e as do assoalho; e as de
    # dentro, inteiras.
    corte = Z_BAIXO_F + 0.02
    frente = TOPO[:3] + [(corte, Y_BAIXO), (corte, Y_FUNDO)] + [p for p in FUNDO[::-1] if p[0] < corte]
    resto = [(corte - 0.12, Y_BAIXO)] + TOPO[3:] + [p for p in FUNDO[::-1] if p[0] > corte] + [(corte - 0.12, Y_FUNDO)]
    for lado in (1, -1):
        a, b = sorted((lado * (X_N - 0.075), lado * X_N))
        partes.append(solido_extrudado("viga_pescoco", perfil(frente), a, b, M["pintura"], chanfro=0.008, segmentos=1))
        a, b = sorted((lado * (W - 0.075), lado * W))
        partes.append(solido_extrudado("viga_fora", perfil(resto), a, b, M["pintura"], chanfro=0.008, segmentos=1))
        a, b = sorted((lado * VIGA[0], lado * VIGA[1]))
        dentro = [(z, y - 0.06) for z, y in TOPO] + [(z, y - 0.02) for z, y in FUNDO[::-1]]
        dentro[-1], dentro[-2] = (Z_F, 0.0), (1.49, 0.0)
        dentro = [(min(z, Z_T - 0.08), y) for z, y in dentro]   # para antes da travessa de trás
        partes.append(solido_extrudado("viga_dentro", perfil(dentro), a, b, M["chassi_pintado"], chanfro=0.0))
    # A testeira, onde o pescoço encontra o assoalho mais largo.
    partes.append(caixa_corpo("testeira", (-W + 0.004, Y_FUNDO + 0.004, corte - 0.16), (W - 0.004, Y_BAIXO + 0.05, corte - 0.04), M["pintura"], 0.012, 2))
    # Chapa sob o piso, e as travessas.
    ch = 0.055
    for i in range(len(TOPO) - 1):
        (za, ya), (zb, yb) = TOPO[i], TOPO[i + 1]
        x = (X_N if i < 2 else W) - 0.07
        partes.append(solido_extrudado("chapa_piso", perfil([(za, ya), (zb, yb), (zb, yb - ch), (za, ya - ch)]), -x, x, M["chassi_pintado" if i != 1 else "pintura"], chanfro=0.0))
    for z in np.arange(2.6, 8.7, 0.62):
        partes.append(caixa_corpo("travessa", (-W + 0.07, Y_BAIXO - 0.17, z - 0.04), (W - 0.07, Y_BAIXO - 0.05, z + 0.04), M["chassi_pintado"]))
    for z in (10.05, 11.15, 12.25, 13.35):
        partes.append(caixa_corpo("travessa", (-W + 0.07, Y_TRAS - 0.15, z - 0.04), (W - 0.07, Y_TRAS - 0.05, z + 0.04), M["chassi_pintado"]))
    # O piso: chapa xadrez no pescoço, na ladeira e atrás; tábuas no meio.
    p = Malha("piso")
    xi = W - 0.075
    xn = X_N - 0.075
    piso(p, -xn, xn, Z_F + 0.02, Z_PESCOCO, Y_PESCOCO, Y_PESCOCO, M["xadrez"], 0.5, 0.5)
    for k in range(4):
        x0, x1 = -xi + k * xi / 2, -xi + (k + 1) * xi / 2
        piso(p, x0, x1, Z_BAIXO_F + 0.02, Z_BAIXO_T, Y_BAIXO, Y_BAIXO, M["tabuas"], xi / 2, 2.4)
    piso(p, -xi, xi, Z_BAIXO_T, Z_TRAS, Y_BAIXO, Y_TRAS, M["xadrez"], 0.5, 0.5)
    piso(p, -xi, xi, Z_TRAS, Z_T - 0.02, Y_TRAS, Y_TRAS, M["xadrez"], 0.5, 0.5)
    partes.append(p.objeto())
    # Garras na ladeira, para os pneus.
    for k in range(5):
        t = (k + 0.5) / 5
        z, y = Z_BAIXO_T + (Z_TRAS - Z_BAIXO_T) * t, Y_BAIXO + (Y_TRAS - Y_BAIXO) * t
        partes += dos_dois_lados("garra", 0.42, 1.18, y - 0.01, y + 0.018, z - 0.018, z + 0.018, M["aco"])
    # A frente do pescoço e a face da descida, com o reforço em V.
    partes.append(caixa_corpo("frente_pescoco", (-X_N + 0.07, -0.002, Z_F - 0.008), (X_N - 0.07, Y_PESCOCO - 0.001, Z_F + 0.06), M["pintura"], 0.0))
    partes += carreta.pino_rei(M, Z_F + 0.08, 0.9)
    partes.append(caixa_corpo("fundo_pescoco", (-X_N + 0.07, 0.0, Z_F + 0.04), (X_N - 0.07, 0.03, 1.49), M["chassi_pintado"]))
    return partes


def lateral(M, det):
    """O nome, o emblema, as faixas, as argolas de amarração e as luzes."""
    partes = []
    def quadro(lado, z0, z1, y0, y1, m, sai=0.004):
        x = lado * (X_N + sai)
        q = [(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)]
        if lado < 0:
            q = [q[1], q[0], q[3], q[2]]
        det.face([bl(*p) for p in q], m, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for lado in (1, -1):
        # Pescoço: o emblema na ponta e o nome.
        alt = 0.235
        comp = alt * M["proporcao_nome"]
        quadro(lado, -0.07, -0.07 + comp, 0.12, 0.12 + alt, M["nome"])
        quadro(lado, -0.455, -0.455 + 0.33, 0.065, 0.065 + 0.33, M["emblema"])
        # Faixas laranja e branca ao longo do assoalho baixo, subindo com a ladeira.
        for m, d0, d1 in (("laranja", 0.095, 0.145), ("branco", 0.160, 0.185)):
            pts = [(Z_BAIXO_F + 0.12, Y_BAIXO), (Z_BAIXO_T - 0.02, Y_BAIXO), (Z_TRAS, Y_TRAS), (Z_T - 0.06, Y_TRAS)]
            if m == "branco":
                pts = pts[:3]
            for (za, ya), (zb, yb) in zip(pts, pts[1:]):
                x = lado * (W + 0.003)
                q = [(x, yb - d1, zb), (x, ya - d1, za), (x, ya - d0, za), (x, yb - d0, zb)]
                if lado < 0:
                    q = [q[1], q[0], q[3], q[2]]
                det.face([bl(*p) for p in q], M[m])
        # Argolas de amarração e bolsos dos fueiros, na borda.
        for z in np.arange(2.75, 8.6, 0.95):
            x = lado * (W + 0.012)
            partes.append(caixa_corpo("base_argola", (min(x, lado * W) - 0.004, Y_BAIXO - 0.075, z - 0.05), (max(x, lado * W) + 0.004, Y_BAIXO - 0.015, z + 0.05), M["aco_escuro"], 0.003))
            partes.append(tubo_corpo("argola", [(x, Y_BAIXO - 0.035, z - 0.045), (x + lado * 0.012, Y_BAIXO - 0.115, z - 0.035), (x + lado * 0.012, Y_BAIXO - 0.115, z + 0.035), (x, Y_BAIXO - 0.035, z + 0.045)], 0.009, M["aco"], 5, plano=(1, 0, 0)))
        for z in (3.2, 5.1, 7.0, 10.35, 11.95, 13.2):
            y = em(TOPO, z) - em(FUNDO, z)
            yb = em(FUNDO, z) + 0.05
            a, b = sorted((lado * (W - 0.005), lado * (W + 0.018)))
            partes.append(caixa_corpo("luz_lateral", (a, yb, z - 0.045), (b, yb + 0.05, z + 0.045), M["ambar"], 0.005))
    return partes


def pescoco(M, det):
    """Em cima do pescoço: o estepe, a caixa das correntes, o giroflex e os
    cabeçotes; na frente, as tomadas."""
    partes = []
    y = Y_PESCOCO
    estepe = comum.roda("estepe", Vector((0, 0, 0)), 1, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                        mat_interno=M["chassi"], largura=0.24, raio_aro=0.25, lados=20, mat_flanco=M["flanco"])
    estepe.rotation_euler = (0, math.radians(-90), 0)
    estepe.location = bl(0.50, y + 0.13, 0.72)
    partes.append(estepe)
    partes.append(caixa_corpo("berco_estepe", (0.18, y, 0.66), (0.82, y + 0.03, 0.78), M["aco_escuro"]))
    partes.append(cilindro_corpo("porca_estepe", (0.50, y + 0.25, 0.72), 0.05, 0.05, "Y", M["aco"], 8))
    # Caixa de correntes, com a tampa e dois fechos.
    partes.append(caixa_corpo("caixa_correntes", (-0.95, y, 0.25), (-0.05, y + 0.34, 1.15), M["escura"], 0.02, 2))
    partes.append(caixa_corpo("tampa_correntes", (-0.97, y + 0.34, 0.23), (-0.03, y + 0.375, 1.17), M["pintura"], 0.012, 2))
    for x in (-0.74, -0.26):
        partes.append(caixa_corpo("fecho", (x - 0.04, y + 0.25, 1.145), (x + 0.04, y + 0.36, 1.175), M["aco"], 0.004))
    # Grade de proteção na ponta da frente, baixa, com o giroflex.
    for x in (-0.95, -0.32, 0.32, 0.95):
        partes.append(tubo_corpo("montante", [(x, y - 0.02, Z_F + 0.14), (x, y + 0.42, Z_F + 0.14)], 0.022, M["amarelo"], 8))
    for h in (0.22, 0.42):
        partes.append(tubo_corpo("barra", [(-0.95, y + h, Z_F + 0.14), (0.95, y + h, Z_F + 0.14)], 0.022, M["amarelo"], 8))
    for x in (-0.78, 0.78):
        partes.append(cilindro_corpo("base_giroflex", (x, y + 0.455, Z_F + 0.14), 0.055, 0.03, "Y", M["aco_escuro"], 12))
        partes.append(cilindro_corpo("giroflex", (x, y + 0.52, Z_F + 0.14), 0.045, 0.10, "Y", M["ambar"], 12))
    # A caixa de válvulas e os dois cilindros que erguem o pescoço, na descida.
    for x in (-0.62, 0.62):
        za, ya, zb, yb = Z_PESCOCO - 0.05, y - 0.02, Z_BAIXO_F - 0.10, Y_BAIXO + 0.24
        partes.append(tubo_corpo("cilindro", [(x, ya + 0.10, za), (x, (ya + yb) / 2 + 0.16, (za + zb) / 2 + 0.06)], 0.055, M["aco_escuro"], 10))
        partes.append(tubo_corpo("haste_cilindro", [(x, (ya + yb) / 2 + 0.16, (za + zb) / 2 + 0.06), (x, yb + 0.06, zb + 0.06)], 0.030, M["aco"], 8))
    for x, m in ((-0.24, "vermelho"), (-0.10, "escura"), (0.22, "aco")):
        partes.append(cilindro_corpo("tomada", (x, 0.24, Z_F - 0.025), 0.028, 0.05, "Z", M[m], 10))
    for x in (-0.88, 0.88):
        partes.append(caixa_corpo("luz_frente", (x - 0.05, 0.32, Z_F - 0.03), (x + 0.05, 0.38, Z_F + 0.01), M["ambar"], 0.006))
    return partes


def atras(M, det):
    """Travessa da dobradiça, para-choque, lanternas, frase e placas."""
    partes = carreta.traseira(M, det, Z_T, -0.45, parabarro=(-0.46, 0.20))
    partes.append(caixa_corpo("travessa_tras", (-W + 0.02, -0.49, Z_T - 0.10), (W - 0.02, Y_TRAS - 0.055, Z_T - 0.035), M["pintura"], 0.010, 2))
    prop = (largura_texto(FRASE, 8) + 16) / 72
    alt = 0.092                     # entre os olhais das rampas e as lanternas
    a, b = bl(-alt * prop / 2, -0.474, Z_T - 0.031), bl(alt * prop / 2, -0.474 + alt, Z_T - 0.031)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["frase"])
    partes.append(caixa_corpo("suporte_placa", (-0.21, -0.685, Z_T - 0.085), (0.21, -0.51, Z_T - 0.065), M["chassi"], 0.004))
    a, b = bl(-0.20, -0.665, Z_T - 0.061), bl(0.20, -0.53, Z_T - 0.061)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["placa"])
    for x in (-1.22, 1.22):
        partes.append(caixa_corpo("luz_tras", (x - 0.04, -0.43, Z_T - 0.04), (x + 0.04, -0.37, Z_T - 0.015), M["vermelho"], 0.006))
    return partes


def rampas(M):
    """rampa_traseira: as duas rampas, deitadas para trás, com a origem na
    dobradiça. Vigas, travessas em grade e a ponta chanfrada."""
    partes = []
    y, z0, z1 = Y_TRAS, Z_T, Z_T + RAMPA
    for lado in (1, -1):
        x0, x1 = RAMPA_X
        for x in (x0, x1 - 0.06):
            a, b = sorted((lado * x, lado * (x + 0.06)))
            pts = [(z0 + 0.02, y), (z1, y), (z1, y - 0.015), (z1 - 0.35, y - GROSSURA), (z0 + 0.02, y - GROSSURA)]
            partes.append(solido_extrudado("viga_rampa", perfil(pts), a, b, M["amarelo"], chanfro=0.0))
        for z in np.arange(z0 + 0.10, z1 - 0.02, 0.145):
            partes += [caixa_corpo("degrau_rampa", (min(lado * x0, lado * x1) + 0.05, y - 0.035, z - 0.022), (max(lado * x0, lado * x1) - 0.05, y + 0.004, z + 0.022), M["aco"])]
        a, b = sorted((lado * (x0 + 0.05), lado * (x1 - 0.05)))
        partes.append(caixa_corpo("reforco_rampa", (a, y - GROSSURA + 0.01, z0 + 1.3), (b, y - 0.04, z0 + 1.38), M["amarelo"]))
        # Olhal da dobradiça e o pé no meio.
        for x in (x0 + 0.03, x1 - 0.03):
            partes.append(cilindro_corpo("olhal", (lado * x, y - 0.045, z0), 0.045, 0.09, "X", M["aco_escuro"], 10))
    partes.append(cilindro_corpo("eixo_rampa", (0, y - 0.045, z0), 0.022, 2 * RAMPA_X[1], "X", M["aco"], 8))
    partes.append(caixa_corpo("barra_rampas", (-RAMPA_X[0] - 0.02, y - 0.075, z0 + 1.30), (RAMPA_X[0] + 0.02, y - 0.035, z0 + 1.36), M["amarelo"]))
    # A placa de carga especial, por baixo: aparece com as rampas em pé.
    partes.append(caixa_corpo("chapa_especial", (-0.36, y - 0.110, z0 + 1.10), (0.36, y - 0.080, z0 + 1.52), M["aco_escuro"]))
    p = Malha("placa")
    ye = y - 0.113
    # Em pé, a traseira dela olha para trás: o fundo (−Y) vira +Z e +Z vira +Y.
    q = [(-0.34, ye, z0 + 1.12), (0.34, ye, z0 + 1.12), (0.34, ye, z0 + 1.50), (-0.34, ye, z0 + 1.50)]
    p.face([bl(*c) for c in q], M["especial"], [(0, 0), (1, 0), (1, 1), (0, 1)])
    partes.append(p.objeto())
    ob = unir("rampa_traseira", partes)
    h = bl(*DOBRADICA)
    ob.data.transform(Matrix.Translation((-h[0], -h[1], -h[2])))
    ob.location = h
    return ob


def construir():
    M = materiais()
    det = Malha("detalhes")
    partes = estrutura(M, det) + lateral(M, det) + pescoco(M, det) + atras(M, det)
    partes += carreta.eixos(M, EIXOS, Y_RODA, -0.48)
    # Proteções de borracha entre as rodas e a plataforma.
    for z in EIXOS:
        partes += dos_dois_lados("defletor", 0.54, 1.20, -0.385, -0.365, z - 0.40, z + 0.40, M["borracha"])
    partes.append(det.objeto())
    unir("carroceria", partes)
    carreta.pes_de_apoio(M, 1.05, x=0.78, y_topo=-0.01)
    carreta.rodas(M, EIXOS, Y_RODA, raio_aro=0.25)
    rampas(M)

    colisoes()


def colisoes():
    carreta.PIVOS["rampa_traseira"] = DOBRADICA
    carreta.colisao("pescoco", (-X_N, 0.0, Z_F), (X_N, Y_PESCOCO, Z_PESCOCO))
    carreta.colisao("baixo", (-W, Y_FUNDO, Z_BAIXO_F - 0.14), (W, Y_BAIXO, Z_BAIXO_T))
    carreta.colisao("tras", (-W, -0.46, Z_TRAS), (W, Y_TRAS, Z_T))
    # A descida do pescoço é uma parede em pé, na beira do assoalho: num plano
    # inclinado, o para-choque de quem encosta subia e o veículo entalava.
    carreta.colisao("descida", (-X_N, Y_BAIXO, Z_PESCOCO), (X_N, Y_PESCOCO, Z_BAIXO_F + 0.02))
    # A ladeira, uma caixa girada com a face de cima no piso.
    (za, ya), (zb, yb), g = TOPO[3], TOPO[4], 0.18
    L = math.hypot(zb - za, yb - ya)
    giro = -math.atan2(yb - ya, zb - za)          # em X: +Z desce para -Y
    zc, yc = (za + zb) / 2 + (yb - ya) / L * g / 2, (ya + yb) / 2 - (zb - za) / L * g / 2
    carreta.colisao("ladeira", (-W, yc - g / 2, zc - L / 2), (W, yc + g / 2, zc + L / 2), giro=math.degrees(giro))
    carreta.colisao("rampas", (-RAMPA_X[1], Y_TRAS - 0.06, Z_T), (RAMPA_X[1], Y_TRAS, Z_T + RAMPA), "rampa_traseira")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    print("Rampas no chão: %.1f graus" % ABERTURA)
    carreta.exportar(NOME)
    if "--previa" in args:
        carreta.deslocar(dy=(Z_F + Z_T) / 2)
        comum.previa(NOME, 14.0, alvo_z=1.0)
