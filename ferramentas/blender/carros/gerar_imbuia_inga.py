"""Gera o Imbuia Ingá, o caminhão-pipa da Imbuia Diesel.

Caminhão médio bicudo de 1980, da família do Peroba (capô comprido de grade
de barras com IMBUIA, para-lamas redondos com um farol em cada um, cabine
alta de para-brisa dividido), trucado 6x2: dois eixos atrás, o da frente com
o diferencial e o de trás só de apoio. Em cima do chassi, o tanque oval de
12 mil litros sobre berços, com a faixa azul de ÁGUA NÃO POTÁVEL, a boca de
visita e a passarela em cima e a escada atrás. Embaixo da traseira, a barra
de aspersão com os bicos e o registro; do lado direito, o porta-mangote;
do esquerdo, a bomba d'água. Estilo PS2.

O tanque é fechado: a água não aparece. Quem mostra a água saindo é o jogo,
na barra (ModeloPipa.ponto_barra). O rodado duplo e o segundo eixo de trás
são só visuais (a física usa um eixo no meio dos dois, docs/caminhoes.md).

    blender --background --python ferramentas/blender/carros/gerar_imbuia_inga.py [-- --previa]
    python3 ferramentas/blender/carros/gerar_imbuia_inga.py [-- --previa]

Saída: assets/modelos/carros/imbuia_inga.glb
"""

import math
import os
import sys
from functools import partial

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

# Geometria de caminhão (copiada no grupo Rodas do ModeloCarro).
comum.geometria(eixo_diant=2.40, eixo_tras=-2.15, raio_roda=0.50)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import bpy  # noqa: E402
import caminhao  # noqa: E402

cilindro = partial(comum.cilindro, suave=True)   # tudo o que é redondo, sem facetas

NOME = "imbuia_inga"
COR_PINTURA = (0.84, 0.85, 0.82)    # branco de frota
AZUL = (0.07, 0.20, 0.46)
RODA_X = 0.96
DUPLA = 0.28
TANDEM = 1.30                       # entre os dois eixos de trás
W_CAB = 1.08
Y_CAB_T = 0.0
Y_CAB_F = 1.80
Y_FRENTE = 3.26
Y_FIM = -4.62                       # traseira do para-choque
# o tanque: oval (superelipse) deitado ao longo do caminhão
A, B, EXP = 1.18, 0.74, 2.4         # meia largura, meia altura e expoente
Z_MEIO = 1.92                       # centro do oval
Y_TQ_F, Y_TQ_T = -0.40, -4.30       # pontas da parte reta
CALOTA = 0.16                       # quanto cada ponta é abaulada
Z_CONTRA = 1.00                     # topo do contrachassi
Z_BARRA = 0.40                      # a barra de aspersão
Y_BARRA = -4.80


def meia_largura(z):
    """Meia largura do oval na altura z."""
    return A * max(1 - min(abs(z - Z_MEIO) / B, 1.0) ** EXP, 0.0) ** (1 / EXP)


def topo(x):
    """Altura do oval em x, em cima; fundo(x), embaixo."""
    return Z_MEIO + B * max(1 - min(abs(x) / A, 1.0) ** EXP, 0.0) ** (1 / EXP)


def fundo(x):
    return 2 * Z_MEIO - topo(x)


def contorno(n=40):
    """A volta do oval (x, z), começando embaixo, no meio, e subindo pela direita."""
    pts = []
    for k in range(n):
        t = -math.pi / 2 + 2 * math.pi * k / n
        c, s = math.cos(t), math.sin(t)
        pts.append((A * math.copysign(abs(c) ** (2 / EXP), c), Z_MEIO + B * math.copysign(abs(s) ** (2 / EXP), s)))
    return pts


# ------------------------------------------------------------------ texturas

def tex_grade():
    """Grade de barras verticais com IMBUIA no alto (a do Peroba, com a faixa azul)."""
    w, h = 256, 160
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    ret(img, 0, 0, w, 34, (0.70, 0.71, 0.73))
    ret(img, 0, 30, w, 34, (0.45, 0.45, 0.47))
    x = (w - largura_texto("IMBUIA", 4, 2)) // 2
    texto(img, "IMBUIA", x + 1, 4, 4, (0.05, 0.05, 0.06), 2)
    texto(img, "IMBUIA", x, 3, 4, AZUL, 2)
    for gx in range(8, w - 6, 12):
        ret(img, gx, 40, gx + 6, h - 6, (0.62, 0.63, 0.65))
        ret(img, gx, 40, gx + 2, h - 6, (0.85, 0.86, 0.88))
    ret(img, 0, h - 6, w, h, (0.70, 0.71, 0.73))
    ret(img, 0, 34, 4, h, (0.70, 0.71, 0.73))
    ret(img, w - 4, 34, w, h, (0.70, 0.71, 0.73))
    return img


def tex_farol():
    """Farol redondo de aro cromado, sobre a pintura do para-lama."""
    w, h = 64, 64
    img = nova_img(w, h, (*COR_PINTURA, 0.0))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 31.5, yy - 31.5)
    img[d < 31, :] = (0.82, 0.83, 0.85, 1.0)
    img[d < 27, :3] = (0.25, 0.25, 0.27)
    lente = d < 25
    base = 0.72 + 0.2 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.85
    img[lente & (np.hypot(xx - 25, yy - 24) < 8), :3] = 1.0
    return img


def tex_faixa():
    """A faixa azul do tanque, com ÁGUA NÃO POTÁVEL em branco e dois filetes."""
    w, h, e = 1280, 128, 8
    img = nova_img(w, h, AZUL)
    branco = (0.93, 0.93, 0.90)
    for y0 in (8, h - 14):
        ret(img, 0, y0, w, y0 + 6, branco)
    txt = "AGUA NAO POTAVEL"
    x0 = (w - largura_texto(txt, e)) // 2
    y0 = (h - 7 * e) // 2 + 4
    texto(img, txt, x0, y0, e, branco)
    # acentos: Á, Ã e Á (o índice é da letra no texto)
    for i, marca in ((0, "agudo"), (6, "til"), (12, "agudo")):
        x = x0 + i * 6 * e
        if marca == "agudo":
            ret(img, x + 2 * e, y0 - 1.6 * e, x + 4 * e, y0 - 0.8 * e, branco)
        else:   # o til, em dois degraus: ~
            for c0, c1, z0, z1 in ((1, 3, -1.9, -1.3), (4, 5, -1.9, -1.3), (0, 1, -1.3, -0.7), (2, 4, -1.3, -0.7)):
                ret(img, x + c0 * e, y0 + z0 * e, x + c1 * e, y0 + z1 * e, branco)
    return img


def tex_nome():
    """INGÁ, em letras cromadas, para o capô."""
    img = tex_letreiro("INGA", 4)
    acento_agudo(img, 3, 4)
    return img


def tex_luz_teto():
    img = nova_img(32, 16, (0.92, 0.42, 0.05))
    ret(img, 0, 0, 32, 3, (0.95, 0.65, 0.30))
    return img


def tex_grade_passarela():
    """Chapa de grade expandida (losangos) com fundo transparente."""
    n = 64
    img = np.zeros((n, n, 4), dtype=np.float32)
    yy, xx = np.mgrid[0:n, 0:n]
    u, v = (xx % 16) - 8, (yy % 32) - 16
    aco = (np.abs(np.abs(u) / 8 + np.abs(v) / 16 - 1.0) < 0.22)
    img[aco] = (0.55, 0.56, 0.58, 1.0)
    return img


# ------------------------------------------------------------------ peças

def prisma_y(nome, pts_xz, y0, y1, m, chanfro=0.0):
    """Um perfil (X, Z) extrudado ao longo de Y, entre y0 e y1."""
    ob = solido_extrudado(nome, [(-x, z) for x, z in pts_xz], y0, y1, m, chanfro=chanfro, segmentos=1)
    ob.rotation_euler = (0, 0, math.radians(90))
    return ob


def casco(M):
    """O tanque: a parte reta e as duas calotas abauladas."""
    m = Malha("tanque")
    pts = contorno()
    n = len(pts)
    for i in range(n):
        (xa, za), (xb, zb) = pts[i], pts[(i + 1) % n]
        m.face([(xa, Y_TQ_F, za), (xa, Y_TQ_T, za), (xb, Y_TQ_T, zb), (xb, Y_TQ_F, zb)], M["pintura"])
    rs = [1.0, 0.95, 0.86, 0.73, 0.57, 0.38, 0.18]
    for y, s in ((Y_TQ_F, 1), (Y_TQ_T, -1)):
        aneis = [[(x * r, y + s * CALOTA * math.sqrt(1 - r * r), Z_MEIO + (z - Z_MEIO) * r) for x, z in pts] for r in rs]
        for a, b in zip(aneis, aneis[1:]):
            for i in range(n):
                j = (i + 1) % n
                q = [a[i], a[j], b[j], b[i]]
                m.face(q if s == 1 else q[::-1], M["pintura"])
        fim = (0, y + s * CALOTA, Z_MEIO)
        for i in range(n):
            q = [aneis[-1][i], aneis[-1][(i + 1) % n], fim]
            m.face(q if s == 1 else q[::-1], M["pintura"])
    return m.objeto(angulo_suave=50)


def anel(nome, y, meia, sai, mat):
    """Cinta de aço em volta do tanque, na altura y."""
    m = Malha(nome)
    pts = contorno()
    n = len(pts)
    fora = [(x * (1 + sai / A), Z_MEIO + (z - Z_MEIO) * (1 + sai / B)) for x, z in pts]
    for i in range(n):
        j = (i + 1) % n
        (xa, za), (xb, zb) = fora[i], fora[j]
        m.face([(xa, y + meia, za), (xa, y - meia, za), (xb, y - meia, zb), (xb, y + meia, zb)], mat)
        for yy, s in ((y + meia, 1), (y - meia, -1)):
            q = [(*pts[i][:1], yy, pts[i][1]), (xa, yy, za), (xb, yy, zb), (pts[j][0], yy, pts[j][1])]
            m.face(q if s == 1 else q[::-1], mat)
    return m.objeto(angulo_suave=40)


def faixa(det, M, z0, z1, y0, y1, sai=0.004, passos=6):
    """A faixa azul, colada nos dois lados do tanque, lida de fora."""
    zs = np.linspace(z0, z1, passos + 1)
    for lado in (1, -1):
        for za, zb in zip(zs, zs[1:]):
            xa, xb = lado * (meia_largura(za) + sai), lado * (meia_largura(zb) + sai)
            va, vb = (za - z0) / (z1 - z0), (zb - z0) / (z1 - z0)
            if lado == 1:   # de fora, a frente fica à direita: U cresce com Y
                det.face([(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)], M["faixa"], [(0, va), (1, va), (1, vb), (0, vb)])
            else:           # do outro lado, U cresce para trás
                det.face([(xa, y1, za), (xa, y0, za), (xb, y0, zb), (xb, y1, zb)], M["faixa"], [(0, va), (1, va), (1, vb), (0, vb)])


def construir():
    pasta = pasta_temporaria()
    T = {
        "grade": salvar_png("inga_grade", tex_grade(), pasta),
        "farol": salvar_png("inga_farol", tex_farol(), pasta),
        "faixa": salvar_png("inga_faixa", tex_faixa(), pasta),
        "zebrado": salvar_png("inga_zebrado", caminhao.tex_zebrado(), pasta),
        "lanterna": salvar_png("inga_lanterna", caminhao.tex_lanterna(), pasta),
        "luz_teto": salvar_png("inga_luz_teto", tex_luz_teto(), pasta),
        "placa": salvar_png("inga_placa", tex_placa("IHA-1980"), pasta),
        "nome": salvar_png("inga_letreiro", tex_nome(), pasta),
        "roda": salvar_png("inga_roda", caminhao.tex_roda(AZUL, 0.30, 5, fina=True), pasta),
        "pneu": salvar_png("inga_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("inga_flanco", tex_flanco("ASFALTEC CARGA 900-20"), pasta),
        "passarela": salvar_png("inga_passarela", tex_grade_passarela(), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.08, aspereza_pintura=0.40)   # sólida de frota
    M.update({
        "grade": material("grade", (1, 1, 1), 0.6, 0.35, T["grade"]),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4, recorte=True),
        "faixa": material("faixa_tanque", (1, 1, 1), 0.05, 0.40, T["faixa"]),
        "azul": material("azul", AZUL, 0.05, 0.40),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, T["zebrado"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "luz_teto": material("luz_teto", (1, 1, 1), 0.1, 0.2, T["luz_teto"], emissao=0.5),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_inga", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.3, 0.45, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "aco": material("aco_cinza", (0.28, 0.28, 0.30), 0.6, 0.45),
        "galvanizado": material("galvanizado", (0.62, 0.63, 0.64), 0.8, 0.35),
        "tanque_oleo": material("tanque_diesel", (0.70, 0.71, 0.73), 0.8, 0.3),
        "vermelho": material("registro", (0.62, 0.05, 0.04), 0.1, 0.4),
        "ambar": material("ambar", (0.92, 0.42, 0.05), 0.1, 0.2, emissao=0.5),
        "passarela": material("passarela", (1, 1, 1), 0.7, 0.4, T["passarela"], recorte=True, repetir=True),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.10, 0.11, 0.13), 0.0, 0.9),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi e eixos
    partes += caixa_lados("longarina", 0.42, 0.50, Y_FIM + 0.08, Y_FRENTE - 0.05, 0.62, 0.86, M["chassi"], 0.0)
    for y in (-4.40, -3.45, -2.15, -0.85, 0.9, 2.9):
        partes.append(caixa("travessa", (-0.42, y - 0.05, 0.66), (0.42, y + 0.05, 0.82), M["chassi"], 0.0))
    partes.append(cilindro("eixo_d", (0, EIXO_DIANT, RAIO_RODA), 0.06, 2 * RODA_X - 0.2, "X", M["chassi"], 8))
    y_motriz, y_apoio = EIXO_TRAS + TANDEM / 2, EIXO_TRAS - TANDEM / 2
    for y in (y_motriz, y_apoio):
        partes.append(cilindro("eixo_t", (0, y, RAIO_RODA), 0.08, 2 * RODA_X - 0.2, "X", M["chassi"], 8))
    # 6x2: só o da frente tem diferencial; o de trás é um tubo, de apoio
    partes.append(cilindro("diferencial", (0, y_motriz, RAIO_RODA), 0.22, 0.30, "Y", M["chassi"], 12))
    partes.append(cilindro("cardan", (0, (y_motriz + 1.6) / 2, 0.58), 0.05, 1.6 - y_motriz - 0.3, "Y", M["chassi"], 8))
    # feixes de mola e o balancim entre os dois eixos de trás
    for lado in (1, -1):
        x = lado * 0.46
        partes.append(caixa("balancim", (x - 0.05, y_apoio, 0.52), (x + 0.05, y_motriz, 0.60), M["chassi"], 0.01))
        partes.append(cilindro("pino_balancim", (x, EIXO_TRAS, 0.58), 0.07, 0.16, "X", M["aco"], 14))
        for y in (y_motriz, y_apoio):
            for k in range(4):
                partes.append(caixa("feixe", (x - 0.04, y - 0.42 + 0.06 * k, 0.60 + 0.025 * k), (x + 0.04, y + 0.42 - 0.06 * k, 0.62 + 0.025 * k), M["chassi"], 0.0))

    # ---------------------------------------------- capô e grade (os do Peroba)
    def afinar_capo(co):
        if co.z > 1.30:
            co.x *= 1.0 - 0.10 * (co.z - 1.30) / 0.30
        return co

    perfil_capo = [(Y_CAB_F - 0.02, 0.86), (Y_FRENTE, 0.86), (Y_FRENTE, 1.50), (Y_FRENTE - 0.08, 1.56),
                   (2.40, 1.60), (Y_CAB_F - 0.02, 1.64)]
    capo = solido_extrudado("capo", perfil_capo, -0.64, 0.64, M["pintura"], chanfro=0.05,
                            segmentos=3, ajuste=afinar_capo, tampas_retas=True)
    partes.append(capo)
    sup_capo = Superficie(capo)
    det.quad_frontal(-0.56, 0.56, 0.90, 1.47, Y_FRENTE + 0.006, M["grade"])
    # barras da grade em relevo, sobre as da figura, e a moldura cromada
    for gx in range(8, 250, 12):
        x = -0.56 + 1.12 * (gx + 3) / 256
        partes.append(caixa("barra_grade", (x - 0.007, Y_FRENTE + 0.004, 0.93), (x + 0.007, Y_FRENTE + 0.028, 1.325), M["cromo"], 0.0))
    partes.append(caixa("travessa_grade", (-0.55, Y_FRENTE + 0.004, 1.322), (0.55, Y_FRENTE + 0.030, 1.338), M["cromo"], 0.0))
    aro_retangular(det, -0.56, 0.56, 0.90, 1.47, Y_FRENTE + 0.004, 0.018, 0.014, M["cromo"])
    # respiro na lateral do capô, perto da cabine
    for k in range(5):
        y = 1.96 + 0.070 * k
        partes += sup_capo.peca_lateral("respiro_capo", y, y + 0.030, 1.36, 1.47, 0.008, M["plastico"], 0.004)
    sup_capo.friso_lateral(det, [(1.86, 1.315), (3.18, 1.315)], 0.025, M["cromo"], desloc=0.003, passos=16)
    sup_capo.friso_topo(det, [(0.0, 1.84), (0.0, 3.17)], 0.025, M["cromo"], desloc=0.003, passos=16)
    # INGÁ na lateral do capô, acima do para-lama (abaixo de 1,32 m ele o esconde)
    sup_capo.placa_lateral(det, 2.62, 3.02, 1.37, 1.46, M["nome"], desloc=0.004, divisoes=(2, 1), legivel=True)

    # ---------------------------------------------- para-lamas dianteiros
    perfil_paralama = sem_repetidos([
        (Y_CAB_F - 0.02, 0.84), (Y_CAB_F - 0.02, 1.26), (2.05, 1.32), (2.80, 1.32),
        (3.12, 1.24), (3.22, 1.12), (3.26, 0.84),
    ] + arco_caixa(EIXO_DIANT, 0.62, 0.84, pontos=11, expoente=2.2))
    for lado in (1, -1):
        a, b = sorted((lado * 0.64, lado * 1.12))
        partes.append(solido_extrudado("paralama", perfil_paralama, a, b, M["pintura"],
                                       chanfro=0.05, segmentos=3, tampas_retas=True))
    far = Malha("farois")
    for lado in (1, -1):
        xc = lado * 0.88
        far.quad_frontal(xc - 0.13, xc + 0.13, 0.92, 1.18, 3.250, M["farol"])
        partes.append(cilindro("aro_farol", (xc, 3.218, 1.05), 0.14, 0.06, "Y", M["cromo"], 24))
        partes.append(solido_extrudado("base_pisca", [(2.97, 1.22), (2.97, 1.285), (3.14, 1.255), (3.16, 1.21)], xc - 0.080, xc + 0.080, M["plastico"], chanfro=0.010, segmentos=2))
        partes.append(solido_extrudado("pisca", [(2.99, 1.27), (2.99, 1.302), (3.12, 1.276), (3.13, 1.25)], xc - 0.065, xc + 0.065, M["luz_teto"], chanfro=0.010, segmentos=2))

    # ---------------------------------------------- para-choque dianteiro
    y_pc = Y_FRENTE + 0.16
    partes.append(solido_extrudado("parachoque_d", [(Y_FRENTE + 0.02, 0.50), (y_pc - 0.03, 0.50), (y_pc, 0.54), (y_pc, 0.70), (y_pc - 0.03, 0.74), (Y_FRENTE + 0.02, 0.74)],
                                   -1.16, 1.16, M["aco"], chanfro=0.03, segmentos=3, tampas_retas=True, limitar=False))
    for x in (-0.95, -0.40, 0.40, 0.95):
        for z in (0.53, 0.71):
            partes.append(cilindro("parafuso", (x, y_pc + 0.002, z), 0.013, 0.012, "Y", M["cromo"], 10))
    partes.append(caixa("faixa_parachoque", (-1.10, Y_FRENTE + 0.155, 0.58), (1.10, Y_FRENTE + 0.165, 0.66), M["azul"], 0.0))
    partes.append(caixa("suporte_placa", (-0.215, Y_FRENTE + 0.160, 0.52), (0.215, Y_FRENTE + 0.172, 0.68), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.53, 0.67, Y_FRENTE + 0.175, M["placa"])
    for lado in (1, -1):
        partes.append(tubo("gancho", [(lado * 0.70, y_pc - 0.08, 0.52), (lado * 0.70, y_pc - 0.06, 0.44), (lado * 0.70, y_pc - 0.01, 0.405), (lado * 0.70, y_pc + 0.04, 0.42), (lado * 0.70, y_pc + 0.055, 0.465)], 0.020, M["aco"], 8))

    # ---------------------------------------------- cabine
    cabine_baixa = solido_extrudado("cabine_baixa", [(Y_CAB_T, 0.84), (Y_CAB_F, 0.84), (Y_CAB_F, 1.62), (Y_CAB_T, 1.62)],
                                    -W_CAB, W_CAB, M["pintura"], chanfro=0.05, segmentos=3, tampas_retas=True)
    partes.append(cabine_baixa)
    sup_cab = Superficie(cabine_baixa)
    cab = Cabine(1.62, 2.55, W_CAB - 0.02, W_CAB - 0.10)
    para_brisa = [(Y_CAB_F - 0.02, 1.62), (Y_CAB_F - 0.11, 2.48)]
    # a frente do teto vira em curva
    y, z = para_brisa[1]
    curva_teto = []
    for g in (30, 50, 70, 84):
        y, z = y - 0.035 * math.sin(math.radians(g)), z + 0.035 * math.cos(math.radians(g))
        curva_teto.append((y, z))
    cab_alta = cab.solido(para_brisa + curva_teto + [(Y_CAB_T + 0.02, 2.55), (Y_CAB_T, 1.62)], M["pintura"], chanfro=0.05, limitar=False)
    partes.append(cab_alta)
    sup_alta = Superficie(cab_alta)
    vid = Malha("vidros")
    cab.janela_lateral(vid, [(1.66, 1.66), (1.58, 2.46), (0.24, 2.46), (0.24, 1.66)], M["cromo"], 0.004)
    for jan in ([(1.60, 1.70), (1.53, 2.42), (1.18, 2.42), (1.18, 1.70)],
                [(1.12, 1.70), (1.12, 2.42), (0.30, 2.42), (0.30, 1.70)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.012, M["vedacao"], 0.012, 0.007)
    sup_cab.friso_lateral(det, [(0.205, 1.615), (0.205, 0.90), (1.72, 0.90), (1.72, 1.615)],
                          0.010, M["junta"], desloc=0.002, passos=20)
    sup_alta.friso_lateral(det, [(0.205, 1.625), (0.205, 2.47)], 0.010, M["junta"], desloc=0.002, passos=12)
    # a faixa azul da frota, da traseira da cabine até o para-lama
    sup_cab.friso_lateral(det, [(Y_CAB_T + 0.05, 1.28), (Y_CAB_F - 0.05, 1.28)], 0.07, M["azul"], desloc=0.003, passos=8)
    cab.vidro_inclinado(vid, *para_brisa, 0.04, 0.05, M["cromo"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.07, 0.08, M["vidro"], 0.008, True)
    cab.vidro_inclinado(vid, (Y_CAB_T, 1.62), (Y_CAB_T + 0.02, 2.55), 0.30, 0.45, M["vidro"], 0.008, False)
    partes.append(vid.objeto())
    # vinco que cobre o vão entre as metades da cabine
    partes.append(caminhao.cinta_cabine(W_CAB + 0.004, Y_CAB_T - 0.004, Y_CAB_F + 0.004, 0.05, 1.62, M["pintura"], sobe=0.014, desce=0.016))
    y_vid = lambda z: Y_CAB_F - 0.02 - 0.09 * (z - 1.62) / 0.86
    partes.append(solido_extrudado("coluna_parabrisa", [(y_vid(1.64) + 0.012, 1.64), (y_vid(2.46) + 0.012, 2.46), (y_vid(2.46) - 0.06, 2.46), (y_vid(1.64) - 0.06, 1.64)],
                                   -0.03, 0.03, M["pintura"], chanfro=0.008, segmentos=2))
    partes += sup_alta.peca_lateral("calha", Y_CAB_T + 0.06, Y_CAB_F - 0.24, 2.495, 2.515, 0.022, M["cromo"], 0.004)
    # pala caída, com abas
    yv = Y_CAB_F - 0.11
    partes.append(solido_extrudado("pala", [(yv - 0.09, 2.505), (yv - 0.09, 2.538), (yv + 0.03, 2.540), (yv + 0.15, 2.510), (yv + 0.205, 2.445), (yv + 0.190, 2.437), (yv + 0.135, 2.492), (yv + 0.03, 2.516)],
                                   -0.95, 0.95, M["plastico"], chanfro=0.0))
    for lado in (1, -1):
        a, b = sorted((lado * 0.942, lado * 0.958))
        partes.append(solido_extrudado("aba_pala", [(yv - 0.09, 2.538), (yv + 0.15, 2.510), (yv + 0.205, 2.445), (yv + 0.17, 2.415), (yv - 0.02, 2.415)], a, b, M["plastico"], chanfro=0.0))
    # luzes do teto, arredondadas, atrás da pala
    for x in (-0.35, 0.0, 0.35):
        y = yv - 0.215
        partes.append(caixa("base_luz_teto", (x - 0.070, y - 0.065, 2.52), (x + 0.070, y + 0.065, 2.56), M["chassi"], 0.005))
        partes.append(solido_extrudado("luz_teto", [(y - 0.050, 2.556), (y - 0.036, 2.592), (y, 2.603), (y + 0.036, 2.592), (y + 0.050, 2.556)],
                                       x - 0.052, x + 0.052, M["luz_teto"], chanfro=0.010, segmentos=1))
    # limpadores: pivô, braço e palheta, deitados no vidro
    for x in (-0.55, 0.05):
        partes.append(cilindro("pivo_limpador", (x, y_vid(1.655) + 0.012, 1.655), 0.019, 0.05, "Y", M["chassi"], 10))
        partes.append(tubo("braco_limpador", [(x, y_vid(1.655) + 0.034, 1.655), (x + 0.22, y_vid(1.705) + 0.032, 1.705), (x + 0.32, y_vid(1.72) + 0.026, 1.720)], 0.008, M["chassi"], 5))
        partes.append(tubo("palheta", [(x + 0.06, y_vid(1.715) + 0.018, 1.715), (x + 0.48, y_vid(1.730) + 0.018, 1.730)], 0.010, M["chassi"], 5))
    partes += sup_cab.peca_lateral("macaneta", 0.30, 0.48, 1.50, 1.54, 0.024, M["cromo"], 0.008)
    for lado in (1, -1):      # pega-mão atrás da porta
        x = lambda z: lado * cab.meia(z)
        partes.append(tubo("pega_mao", [(x(1.70), 0.12, 1.70), (x(1.71) + lado * 0.05, 0.12, 1.71), (x(1.75) + lado * 0.058, 0.12, 1.75),
                                        (x(2.15) + lado * 0.058, 0.12, 2.15), (x(2.19) + lado * 0.05, 0.12, 2.19), (x(2.20), 0.12, 2.20)], 0.012, M["cromo"], 8))
    for lado in (1, -1):
        a, b = sorted((lado * (W_CAB - 0.12), lado * (W_CAB + 0.04)))
        for z in (0.46, 0.70):
            partes.append(caixa("degrau", (a, 0.80, z), (b, 1.45, z + 0.04), M["aco"], 0.006))
            for k in range(5):
                partes.append(caixa("friso_degrau", (a + 0.02, 0.85 + 0.12 * k, z + 0.036), (b - 0.02, 0.90 + 0.12 * k, z + 0.046), M["chassi"], 0.0))
        a1, b1 = sorted((lado * (W_CAB - 0.12), lado * (W_CAB - 0.08)))
        for y in (0.80, 1.41):
            partes.append(caixa("pe_degrau", (a1, y, 0.46), (b1, y + 0.04, 0.86), M["chassi"], 0.0))
        # retrovisor num arco de tubo
        x = lado * (W_CAB + 0.22)
        partes.append(tubo("braco_retrovisor", [(lado * (W_CAB - 0.05), 1.60, 1.78), (lado * (W_CAB + 0.17), 1.61, 1.715), (x, 1.61, 1.735), (x, 1.61, 2.275), (lado * (W_CAB + 0.17), 1.61, 2.295), (lado * (W_CAB - 0.12), 1.545, 2.24)], 0.013, M["cromo"], 8, plano=(0, 1, 0)))
        a, b = sorted((lado * (W_CAB + 0.14), lado * (W_CAB + 0.30)))
        partes.append(solido_extrudado("retrovisor", [(1.57, 1.755), (1.64, 1.775), (1.64, 2.235), (1.57, 2.255)], a, b, M["chassi"], chanfro=0.020, segmentos=2))
        a, b = sorted((lado * (W_CAB + 0.158), lado * (W_CAB + 0.282)))
        det.quad_traseiro(a, b, 1.78, 2.23, 1.5665, M["cromo"])

    # ---------------------------------------------- entre a cabine e os eixos de trás
    # tanque de diesel, à direita
    partes.append(cilindro("tanque_diesel", (0.80, -0.50, 0.78), 0.25, 0.70, "Y", M["tanque_oleo"], 20))
    for y in (-0.865, -0.135):
        partes.append(cilindro("fundo_diesel", (0.80, y, 0.78), 0.225, 0.03, "Y", M["tanque_oleo"], 20))
    for y in (-0.30, -0.70):
        partes.append(cilindro("cinta_diesel", (0.80, y, 0.78), 0.257, 0.045, "Y", M["chassi"], 20))
    partes.append(cilindro("tampa_diesel", (1.056, -0.36, 0.86), 0.055, 0.03, "X", M["chassi"], 16))
    # bomba d'água centrífuga, à esquerda, tocada pela tomada de força
    xb = -0.80
    partes.append(cilindro("voluta", (xb, -0.50, 0.70), 0.19, 0.16, "X", M["azul"], 22))
    partes.append(cilindro("tampa_voluta", (xb - 0.09, -0.50, 0.70), 0.13, 0.04, "X", M["aco"], 18))
    partes.append(cilindro("eixo_bomba", (-0.56, -0.50, 0.70), 0.04, 0.34, "X", M["aco"], 10))
    partes.append(cilindro("cardan_bomba", (-0.30, -0.15, 0.66), 0.035, 0.80, "Y", M["chassi"], 8))
    partes.append(tubo("succao", [(xb, -0.50, 0.89), (xb, -0.50, 1.02), (xb + 0.05, -0.55, 1.10), (xb + 0.22, -0.66, fundo(xb + 0.22) + 0.02)], 0.055, M["aco"], 10))
    partes.append(tubo("recalque", [(xb, -0.32, 0.70), (xb, -0.18, 0.70), (xb + 0.02, -0.10, 0.62), (-0.30, -0.10, 0.50), (-0.20, -0.60, 0.48), (-0.10, -3.60, 0.48),
                                    (-0.05, -4.30, 0.48), (0.0, Y_BARRA + 0.12, Z_BARRA + 0.02)], 0.045, M["aco"], 10))
    partes.append(caixa("baterias", (-1.04, -0.92, 0.56), (-0.98, -0.68, 0.92), M["chassi"], 0.004))
    partes.append(cilindro("escapamento", (0.70, -0.60, 0.50), 0.06, 1.10, "Y", M["aco"], 10))

    # ---------------------------------------------- contrachassi, berços e o tanque
    partes += caixa_lados("contrachassi", 0.38, 0.50, Y_TQ_T - 0.10, Y_TQ_F + 0.12, 0.86, Z_CONTRA, M["azul"], 0.0)
    for y in (Y_TQ_F - 0.20, (Y_TQ_F + Y_TQ_T) / 2, Y_TQ_T + 0.25):
        pts = [(-0.70, Z_CONTRA)] + [(x, fundo(x) + 0.01) for x in np.linspace(-0.70, 0.70, 9)] + [(0.70, Z_CONTRA)]
        partes.append(prisma_y("berco", pts, y - 0.07, y + 0.07, M["azul"]))
        partes.append(anel("cinta_tanque", y, 0.035, 0.010, M["chassi"]))
        for lado in (1, -1):
            partes.append(cilindro("esticador", (lado * 0.73, y, Z_CONTRA + 0.03), 0.018, 0.10, "Z", M["aco"], 8))
    partes.append(casco(M))
    for y in (-1.48, -3.22):
        partes.append(anel("anel_tanque", float(y), 0.018, 0.012, M["pintura"]))
    for y in (Y_TQ_F, Y_TQ_T):     # a costura de cada calota
        partes.append(anel("costura_tanque", y, 0.012, 0.007, M["pintura"]))
    faixa(det, M, Z_MEIO - 0.21, Z_MEIO + 0.19, Y_TQ_T + 0.08, Y_TQ_F - 0.08)

    # ---------------------------------------------- em cima: boca de visita, respiro e passarela
    y_boca, z_topo = -1.05, topo(0.0)
    partes.append(cilindro("colar_boca", (0, y_boca, z_topo + 0.05), 0.27, 0.12, "Z", M["galvanizado"], 28))
    partes.append(cilindro("tampa_boca", (0, y_boca, z_topo + 0.125), 0.30, 0.035, "Z", M["galvanizado"], 28))
    partes.append(cilindro("dobradica_boca", (0, y_boca - 0.30, z_topo + 0.12), 0.025, 0.20, "X", M["aco"], 10))
    for g in range(0, 360, 60):
        a = math.radians(g + 30)
        partes.append(cilindro("borboleta", (0.27 * math.cos(a), y_boca + 0.27 * math.sin(a), z_topo + 0.16), 0.016, 0.05, "Z", M["aco"], 8))
    partes.append(tubo("alca_boca", [(-0.10, y_boca + 0.18, z_topo + 0.14), (-0.10, y_boca + 0.18, z_topo + 0.19), (0.10, y_boca + 0.18, z_topo + 0.19), (0.10, y_boca + 0.18, z_topo + 0.14)], 0.012, M["aco"], 6))
    partes.append(tubo("respiro", [(0.40, -3.95, topo(0.40) - 0.02), (0.40, -3.95, topo(0.40) + 0.18), (0.40, -3.88, topo(0.40) + 0.25), (0.40, -3.80, topo(0.40) + 0.22)], 0.028, M["galvanizado"], 8))
    xa, xb2 = -0.24, 0.24
    zp = z_topo + 0.06
    for y0, y1 in ((-1.48, -2.60), (-2.60, -3.72)):
        det.face([(xa, y1, zp), (xb2, y1, zp), (xb2, y0, zp), (xa, y0, zp)], M["passarela"], [(0, 0), (4, 0), (4, 8), (0, 8)])
        det.face([(xa, y0, zp - 0.002), (xb2, y0, zp - 0.002), (xb2, y1, zp - 0.002), (xa, y1, zp - 0.002)], M["passarela"], [(0, 8), (4, 8), (4, 0), (0, 0)])
    partes += caixa_lados("borda_passarela", 0.24, 0.27, -3.72, -1.48, zp - 0.04, zp + 0.01, M["galvanizado"], 0.0)
    for y in (-1.50, -2.60, -3.70):
        partes.append(caixa("suporte_passarela", (-0.26, y - 0.02, z_topo - 0.02), (0.26, y + 0.02, zp - 0.005), M["galvanizado"], 0.0))
    # corrimão rebatível, do lado direito
    xc = 0.40
    zc = topo(xc)
    partes.append(tubo("corrimao", [(xc, -1.60, zc - 0.01), (xc, -1.60, zc + 0.55), (xc, -3.60, zc + 0.55), (xc, -3.60, zc - 0.01)], 0.018, M["galvanizado"], 8, plano=(1, 0, 0)))
    partes.append(cilindro("montante_corrimao", (xc, -2.60, zc + 0.27), 0.016, 0.56, "Z", M["galvanizado"], 8))

    # ---------------------------------------------- lado direito: porta-mangote
    xm, zm = 1.00, 1.30
    partes.append(cilindro("porta_mangote", (xm, (-0.70 + -4.10) / 2, zm), 0.105, 3.40, "Y", M["galvanizado"], 20))
    for y in (-0.70, -4.10):
        partes.append(cilindro("tampa_mangote", (xm, y + (0.02 if y > -1 else -0.02), zm), 0.115, 0.05, "Y", M["chassi"], 20))
    for y in (-1.20, -2.40, -3.60):
        partes.append(tubo("abraco_mangote", [(meia_largura(zm + 0.08) - 0.02, y, zm + 0.08), (xm, y, zm + 0.115), (xm + 0.08, y, zm + 0.08), (xm + 0.115, y, zm), (xm + 0.08, y, zm - 0.08), (xm, y, zm - 0.115), (meia_largura(zm - 0.08) - 0.02, y, zm - 0.08)], 0.012, M["chassi"], 6, plano=(0, 1, 0)))

    # ---------------------------------------------- para-lamas de trás (chapa sobre os dois eixos)
    yf, yt = y_motriz + 0.62, y_apoio - 0.62
    for lado in (1, -1):
        a, b = sorted((lado * (RODA_X - DUPLA - 0.15), lado * (RODA_X + 0.17)))
        partes.append(solido_extrudado("paralama_t", [(yf + 0.12, 0.86), (yf, 1.10), (yt, 1.10), (yt - 0.12, 0.86), (yt - 0.10, 0.85), (yt + 0.02, 1.08), (yf - 0.02, 1.08), (yf + 0.10, 0.85)],
                                       a, b, M["plastico"], chanfro=0.0))
        partes.append(caixa("parabarro", (a, yt - 0.14, 0.14), (b, yt - 0.11, 0.86), M["borracha"], 0.0))
        partes.append(caixa("friso_parabarro", (a - 0.004, yt - 0.145, 0.135), (b + 0.004, yt - 0.105, 0.185), M["aco"], 0.0))
        for y in (y_motriz - 0.05, y_apoio + 0.05):
            partes.append(caixa("luz_lateral", (lado * (RODA_X + 0.17) - 0.012, y - 0.05, 1.04), (lado * (RODA_X + 0.17) + 0.012, y + 0.05, 1.08), M["ambar"], 0.0))
    # caixa de ferramentas à esquerda, atrás das rodas
    partes.append(caixa("caixa_ferramentas", (-1.08, -4.20, 0.52), (-0.56, -3.56, 1.02), M["azul"], 0.012))
    partes.append(caixa("tampa_ferramentas", (-1.090, -4.15, 0.88), (-1.075, -3.61, 0.98), M["aco"], 0.0))
    partes.append(caixa("trinco_ferramentas", (-1.095, -3.92, 0.76), (-1.080, -3.84, 0.84), M["cromo"], 0.0))
    # estepe deitado embaixo do chassi, atrás dos eixos
    partes.append(cilindro("estepe", (0, -3.98, 0.46), 0.46, 0.25, "Z", M["borracha"], 20))
    partes.append(cilindro("disco_estepe", (0, -3.98, 0.59), 0.30, 0.02, "Z", M["azul"], 20))

    # ---------------------------------------------- traseira: escada, registro, saída e a barra de aspersão
    y_cal = Y_TQ_T - CALOTA
    xe0, xe1 = 0.58, 0.92
    ye = y_cal - 0.06
    for x in (xe0, xe1):
        # sobe atrás da calota e a ponta vira para a frente, pega-mão em cima do tanque
        zt = topo(x)
        partes.append(tubo("escada", [(x, Y_TQ_T - 0.02, 1.05), (x, ye, 1.05), (x, ye, zt + 0.30), (x, ye + 0.08, zt + 0.42),
                                      (x, Y_TQ_T + 0.05, zt + 0.42), (x, Y_TQ_T + 0.22, zt + 0.30), (x, Y_TQ_T + 0.26, zt)],
                           0.020, M["galvanizado"], 8, plano=(1, 0, 0)))
    for z in np.arange(1.25, topo(xe1) + 0.05, 0.28):
        partes.append(cilindro("degrau_escada", ((xe0 + xe1) / 2, ye, float(z)), 0.014, xe1 - xe0, "X", M["galvanizado"], 8))
    # saída de descarga (engate do mangote), com a tampa presa por corrente
    partes.append(cilindro("saida_tanque", (-0.45, y_cal - 0.04, Z_MEIO - 0.45), 0.065, 0.30, "Y", M["galvanizado"], 16))
    partes.append(cilindro("tampa_saida", (-0.45, y_cal - 0.20, Z_MEIO - 0.45), 0.080, 0.05, "Y", M["vermelho"], 16))
    for k in (-1, 1):
        partes.append(caixa("orelha_tampa", (-0.45 + k * 0.08 - 0.012, y_cal - 0.215, Z_MEIO - 0.47), (-0.45 + k * 0.08 + 0.012, y_cal - 0.175, Z_MEIO - 0.43), M["vermelho"], 0.0))
    # registro da barra: tubo do fundo do tanque, com o volante vermelho
    partes.append(tubo("tubo_registro", [(0.0, Y_TQ_T + 0.20, fundo(0.0) + 0.02), (0.0, Y_TQ_T - 0.05, 1.00), (0.0, Y_TQ_T - 0.30, 0.78), (0.0, Y_BARRA + 0.10, 0.55), (0.0, Y_BARRA, Z_BARRA + 0.03)],
                       0.050, M["aco"], 12, plano=(1, 0, 0)))
    partes.append(cilindro("corpo_registro", (0.0, Y_TQ_T - 0.30, 0.78), 0.075, 0.16, "X", M["aco"], 14))
    partes.append(cilindro("haste_registro", (0.0, Y_TQ_T - 0.30, 0.90), 0.012, 0.18, "Z", M["aco"], 8))
    yv, zv = Y_TQ_T - 0.30, 0.99
    partes.append(tubo("volante", [(0.085 * math.cos(2 * math.pi * k / 16), yv + 0.085 * math.sin(2 * math.pi * k / 16), zv) for k in range(17)],
                       0.012, M["vermelho"], 6, plano=(0, 0, 1)))
    for g in (0, 60, 120):
        partes.append(cilindro("raio_volante", (0.0, yv, zv), 0.008, 0.17, "X", M["vermelho"], 6))
        partes[-1].rotation_euler = (0, math.radians(90), math.radians(g))
    # a barra: tubo de lado a lado, presa no para-choque, com os bicos em leque
    partes.append(cilindro("barra_aspersao", (0, Y_BARRA, Z_BARRA), 0.045, 2.24, "X", M["galvanizado"], 14))
    for x in (-1.12, 1.12):
        partes.append(cilindro("tampao_barra", (x, Y_BARRA, Z_BARRA), 0.055, 0.03, "X", M["vermelho"], 14))
    for lado in (1, -1):
        partes.append(caixa("suporte_barra", (lado * 0.46 - 0.03, Y_BARRA - 0.03, Z_BARRA - 0.02), (lado * 0.46 + 0.03, Y_FIM + 0.10, Z_BARRA + 0.03), M["chassi"], 0.0))
    for x in np.linspace(-0.96, 0.96, 7):
        x = float(x)
        partes.append(cilindro("bico", (x, Y_BARRA - 0.06, Z_BARRA - 0.03), 0.018, 0.10, "Y", M["aco"], 8))
        partes[-1].rotation_euler = (math.radians(65), 0, 0)
        partes.append(solido_extrudado("leque", [(Y_BARRA - 0.10, Z_BARRA - 0.06), (Y_BARRA - 0.18, Z_BARRA - 0.11), (Y_BARRA - 0.17, Z_BARRA - 0.125), (Y_BARRA - 0.09, Z_BARRA - 0.075)],
                                       x - 0.055, x + 0.055, M["aco"], chanfro=0.0))
    partes.append(caixa("parachoque_t", (-1.10, Y_FIM, 0.50), (1.10, Y_FIM + 0.10, 0.68), M["chassi"], 0.01))   # a faixa zebrada só na face de trás
    det.quad_traseiro(-1.09, 1.09, 0.51, 0.67, Y_FIM - 0.003, M["zebrado"])
    for lado in (1, -1):
        partes.append(caixa("suporte_parachoque", (lado * 0.46 - 0.04, Y_FIM + 0.08, 0.55), (lado * 0.46 + 0.04, Y_FIM + 0.30, 0.86), M["chassi"], 0.0))
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.66, lado * 1.02))
        partes.append(caixa("caixa_lanterna", (x0 - 0.02, Y_FIM + 0.10, 0.70), (x1 + 0.02, Y_FIM + 0.24, 0.88), M["chassi"], 0.008))
        lan.quad_traseiro(x0, x1, 0.72, 0.86, Y_FIM + 0.094, M["lanterna"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.72, 0.86, Y_FIM + 0.094, 0.010, 0.010, M["cromo"], frente=False)
    # a placa à direita: no meio passa o tubo do registro
    partes.append(caixa("suporte_placa_t", (0.205, Y_FIM + 0.08, 0.70), (0.615, Y_FIM + 0.095, 0.86), M["chassi"], 0.004))
    det.quad_traseiro(0.22, 0.60, 0.71, 0.85, Y_FIM + 0.076, M["placa"])
    # luzes de posição no alto da calota de trás
    for lado in (1, -1):
        partes.append(caixa("luz_alta", (lado * 0.42 - 0.06, y_cal + 0.02, z_topo - 0.16), (lado * 0.42 + 0.06, y_cal + 0.07, z_topo - 0.10), M["ambar"], 0.006))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    caminhao.rodas(M, RODA_X, DUPLA, 0.25, 0.30, lados=24, tandem=TANDEM)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=7.6, alvo_z=1.4)
