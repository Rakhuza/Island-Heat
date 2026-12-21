"""Gera o Harlan Caribou, o baú refrigerado médio da Harlan.

Caminhão médio bicudo de 1984, de nariz longo, no espírito dos americanos de
frota da época: capô comprido de fibra numa peça só com os para-lamas, grade
larga preta de barras cromadas com HARLAN em cima, quatro faróis retangulares
em molduras cromadas, para-choque cromado, cabine simples de para-brisa
dividido com pala, cinco luzes no teto, chaminé cromada, filtro de ar e tanque
polido. Vermelho, com as faixas creme. Atrás, o baú frigorífico branco alto,
de cantoneiras de alumínio, a faixa azul-marinho com TRANSPORTE FRIGORÍFICO e
o filete vermelho, a máquina de frio sobre o teto da cabine e duas portas de
inox com varões. Toco 4x2, rodado duplo atrás. Estilo PS2.

O jogo mexe em alguns objetos do .glb:
  porta_e, porta_d      as portas, com a origem na dobradiça: giram em torno do
                        eixo vertical até encostar na lateral (ABERTURA graus)
  paletes_1 … _5        uma fileira de dois paletes cada, da frente para trás:
                        aparecem conforme carrega (CargaPaletes)
  ventoinha             a hélice da máquina de frio, com a origem no eixo

    blender --background --python ferramentas/blender/carros/gerar_harlan_caribou.py [-- --previa]
    python3 ferramentas/blender/carros/gerar_harlan_caribou.py [-- --previa]

Saída: assets/modelos/carros/harlan_caribou.glb
"""

import math
import os
import sys
from functools import partial

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=2.40, eixo_tras=-3.20, raio_roda=0.50)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import caminhao  # noqa: E402

cilindro_s = partial(comum.cilindro, suave=True)

NOME = "harlan_caribou"
COR_PINTURA = (0.50, 0.06, 0.04)    # vermelho Harlan
CREME = (0.90, 0.84, 0.68)
MARINHO = (0.05, 0.10, 0.26)
VERMELHO = (0.62, 0.06, 0.04)
RODA_X = 1.00
DUPLA = 0.30
W_CAB = 1.05
Y_CAB_T = 0.00
Y_CAB_F = 1.40
Y_FRENTE = 3.20
Z_CAB_B = 0.95
Z_CINT = 1.95
Z_TETO = 2.80
# o baú
W_BAU = 1.30
Y_BAU_F = -0.18
Y_BAU_T = -6.04
Z_BAU_B = 1.12
Z_BAU_T = 3.92
PAREDE = 0.08
Z_PISO = 1.26
ABERTURA = 267.0
FILEIRAS = 5
PASSO = 1.12


def meio_carga():
    return ((Y_BAU_F - PAREDE) + (Y_BAU_T + 0.06)) / 2


# ------------------------------------------------------------------ texturas

def tex_grade():
    """Grade larga: barras deitadas cromadas sobre o preto, HARLAN em cima."""
    w, h = 320, 160
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for y in range(40, h - 6, 14):
        ret(img, 6, y, w - 6, y + 6, (0.62, 0.63, 0.65))
        ret(img, 6, y, w - 6, y + 2, (0.90, 0.91, 0.93))
    ret(img, 0, 0, w, 32, (0.80, 0.81, 0.83))
    x = (w - largura_texto("HARLAN", 4, 3)) // 2
    texto(img, "HARLAN", x, 5, 4, VERMELHO, 3)
    for a, b in ((0, 3), (w - 3, w)):
        ret(img, a, 0, b, h, (0.80, 0.81, 0.83))
    ret(img, 0, h - 3, w, h, (0.80, 0.81, 0.83))
    return img


def tex_farol():
    """Farol retangular selado."""
    w, h = 96, 64
    img = nova_img(w, h, (0.04, 0.04, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx > 3) & (xx < w - 3) & (yy > 3) & (yy < h - 3)
    base = 0.74 + 0.2 * (1 - yy / h)
    for c, k in enumerate((0.95, 0.96, 1.0)):
        img[..., c][lente] = (base * k)[lente]
    img[lente & ((xx % 6 == 0) | (yy % 6 == 0)), :3] *= 0.85
    img[np.hypot((xx - 34) / 1.3, yy - 26) < 9, :3] = 1.0
    return img


def tex_faixas():
    """Faixas creme: uma larga e uma fina, com o vermelho entre elas."""
    img = nova_img(16, 64, CREME)
    ret(img, 0, 30, 16, 40, COR_PINTURA)
    return img


def tex_lateral():
    """A lateral do baú: branco, a faixa marinho embaixo com o filete vermelho e
    TRANSPORTE FRIGORÍFICO, e a galhada do caribu na ponta."""
    w, h = 1024, 512
    img = nova_img(w, h, (0.93, 0.94, 0.95))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(xx % 86) < 2, :3] *= 0.94
    ret(img, 0, int(h * 0.66), w, int(h * 0.92), MARINHO)
    ret(img, 0, int(h * 0.62), w, int(h * 0.645), VERMELHO)
    branco = (0.94, 0.94, 0.92)
    txt = "TRANSPORTE FRIGORIFICO"
    e = 6
    x0 = (w - largura_texto(txt, e)) // 2
    y0 = int(h * 0.74)
    texto(img, txt, x0, y0, e, branco)
    # o acento do Í (índice 17: FRIGOR-Í-FICO)
    x = x0 + 17 * 6 * e
    ret(img, x + 2 * e, y0 - 1.6 * e, x + 4 * e, y0 - 0.8 * e, branco)
    # HARLAN CARIBOU, pequeno, em cima
    txt2 = "HARLAN CARIBOU"
    texto(img, txt2, (w - largura_texto(txt2, 4)) // 2, int(h * 0.30), 4, MARINHO)
    return np.clip(img, 0, 1)


def tex_maquina():
    w, h = 256, 128
    img = nova_img(w, h, (0.88, 0.89, 0.90))
    for y in range(12, 46, 6):
        ret(img, 150, y, 246, y + 3, (0.55, 0.56, 0.58))
    texto(img, "FRIO", 154, 58, 4, MARINHO)
    ret(img, 150, 98, 246, 106, VERMELHO)
    return img


def tex_papelao():
    n = 128
    rng = np.random.default_rng(9)
    img = nova_img(n, n, (0.72, 0.58, 0.40))
    img[..., :3] *= (0.97 + 0.05 * rng.random((n, 1)))[..., None]
    for a, b in ((0, 3), (n - 3, n)):
        ret(img, a, 0, b, n, (0.44, 0.32, 0.19))
        ret(img, 0, a, n, b, (0.44, 0.32, 0.19))
    ret(img, 0, n // 2 - 6, n, n // 2 + 6, (0.82, 0.71, 0.52))
    ret(img, 20, 22, 60, 40, MARINHO)
    return img


def tex_engradado():
    """Engradados de leite: plástico azul com as alças."""
    n = 64
    img = nova_img(n, n, (0.10, 0.30, 0.62))
    ret(img, 0, n - 4, n, n, (0.05, 0.14, 0.32))
    ret(img, 0, 0, 3, n, (0.06, 0.18, 0.40))
    for x in (9, 23, 37, 51):
        ret(img, x, 30, x + 8, 54, (0.92, 0.92, 0.90))
    ret(img, 20, 10, 46, 19, (0.05, 0.14, 0.32))
    return img


# ------------------------------------------------------------------ peças

def com_origem(ob, pivo):
    ob.data.transform(Matrix.Translation(-Vector(pivo)))
    ob.location = Vector(pivo)
    return ob


def bloco(malha, a, b, m, nu, nv):
    (xa, ya, za), (xb, yb, zb) = a, b
    prof = max(1, round(nu * (yb - ya) / (xb - xa)))
    malha.face([(xa, ya, za), (xb, ya, za), (xb, ya, zb), (xa, ya, zb)], m, [(0, 0), (nu, 0), (nu, nv), (0, nv)])
    malha.face([(xb, yb, za), (xa, yb, za), (xa, yb, zb), (xb, yb, zb)], m, [(0, 0), (nu, 0), (nu, nv), (0, nv)])
    malha.face([(xb, ya, za), (xb, yb, za), (xb, yb, zb), (xb, ya, zb)], m, [(0, 0), (prof, 0), (prof, nv), (0, nv)])
    malha.face([(xa, yb, za), (xa, ya, za), (xa, ya, zb), (xa, yb, zb)], m, [(0, 0), (prof, 0), (prof, nv), (0, nv)])
    malha.face([(xa, ya, zb), (xb, ya, zb), (xb, yb, zb), (xa, yb, zb)], m, [(0, 0), (nu, 0), (nu, prof), (0, prof)])


def palete(M, malha, x, y, tipo):
    """Um palete de 1,14 × 1,00 m com a carga por cima (até 800 kg)."""
    partes = []
    z = Z_PISO + 0.012
    lx, ly = 0.57, 0.50
    for dx in (-lx + 0.06, 0.0, lx - 0.06):
        partes.append(caixa("pe_palete", (x + dx - 0.05, y - ly, z), (x + dx + 0.05, y + ly, z + 0.10), M["madeira"], 0.0))
    for k in range(5):
        yc = y - ly + 0.07 + k * (2 * ly - 0.14) / 4
        partes.append(caixa("ripa", (x - lx, yc - 0.06, z + 0.10), (x + lx, yc + 0.06, z + 0.122), M["madeira"], 0.0))
    z += 0.123
    if tipo == "papelao":
        bloco(malha, (x - 0.55, y - 0.48, z), (x + 0.55, y + 0.48, z + 1.62), M["papelao"], 3, 5)
    else:
        bloco(malha, (x - 0.54, y - 0.48, z), (x + 0.54, y + 0.48, z + 1.50), M["engradado"], 3, 5)
    return partes


def paletes(M):
    for i in range(FILEIRAS):
        y = meio_carga() + PASSO * ((FILEIRAS - 1) * 0.5 - i)
        m = Malha("carga_palete")
        partes = []
        for k, x in enumerate((-0.59, 0.59)):
            partes += palete(M, m, x, y + 0.02 * (k - 0.5), ("papelao", "engradado")[(i + k) % 2])
        partes.append(m.objeto())
        unir("paletes_%d" % (i + 1), partes)


def porta(M, lado):
    partes = []
    det = Malha("det_porta")
    xa, xb = 0.004, W_BAU - 0.06
    z0, z1 = Z_BAU_B + 0.07, Z_BAU_T - 0.08
    y0, y1 = Y_BAU_T - 0.06, Y_BAU_T - 0.008
    cx = lambda a, b: sorted((lado * a, lado * b))
    a, b = cx(xa, xb)
    partes.append(caixa("folha", (a, y0, z0), (b, y1, z1), M["bau"], 0.006))
    a, b = cx(0.0, 0.018)
    partes.append(caixa("vedacao", (a, y0 - 0.004, z0 + 0.01), (b, y1, z1 - 0.01), M["borracha"], 0.0))
    for z in (z0 + 0.25, z0 + 1.00, z1 - 0.95, z1 - 0.25):
        a, b = cx(xb - 0.20, W_BAU - 0.012)
        partes.append(caixa("dobradica", (a, y0 - 0.016, z - 0.035), (b, y0, z + 0.035), M["inox"], 0.002))
    for i, x in enumerate((0.30, 0.85)):
        x = lado * x
        partes.append(cilindro("varao", (x, y0 - 0.04, (z0 + z1) / 2), 0.016, z1 - z0 + 0.12, "Z", M["inox"], 8))
        for z in (z0 + 0.12, z0 + 0.95, z1 - 0.95, z1 - 0.12):
            partes.append(caixa("guia", (x - 0.04, y0 - 0.06, z - 0.022), (x + 0.04, y0, z + 0.022), M["inox"], 0.003))
        zm = z0 + 0.90 + 0.12 * i
        a, b = sorted((x, x + lado * (0.36 if i == 0 else -0.36)))
        partes.append(caixa("alavanca", (a, y0 - 0.065, zm - 0.016), (b, y0 - 0.048, zm + 0.016), M["inox"], 0.003))
    if lado == 1:
        det.quad_traseiro(0.45, 0.95, z1 - 0.70, z1 - 0.20, y0 - 0.002, M["galhada"])
    partes.append(det.objeto())
    ob = unir("porta_" + ("d" if lado == 1 else "e"), partes)
    return com_origem(ob, (lado * (W_BAU - 0.012), y0 - 0.008, Z_BAU_B))


def ventoinha(M, x, y, z):
    m = Malha("ventoinha")
    for k in range(5):
        a = 2 * math.pi * k / 5
        pts = []
        for r, da in ((0.05, -0.20), (0.21, -0.16), (0.235, 0.10), (0.05, 0.30)):
            pts.append((x + r * math.cos(a + da), y + 0.014 * math.sin(a * 3 + da), z + r * math.sin(a + da)))
        m.face(pts, M["chassi"])
        m.face(pts[::-1], M["chassi"])
    ob = m.objeto()
    cubo = comum.cilindro("cubo_ventoinha", (x, y, z), 0.055, 0.05, "Y", M["aco"], 12)
    return com_origem(unir("ventoinha", [ob, cubo]), (x, y, z))


def tex_galhada():
    """A galhada do caribu, em marinho, num adesivo de fundo transparente."""
    n = 128
    img = np.zeros((n, n, 4), dtype=np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)

    def traco(ax, ay, bx, by, g):
        vx, vy = bx - ax, by - ay
        t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        d = np.hypot(xx - (ax + t * vx), yy - (ay + t * vy))
        img[d < g] = (*MARINHO, 1.0)
    for s in (1, -1):
        c = 64
        pts = [(c + s * 6, 110), (c + s * 14, 84), (c + s * 30, 62), (c + s * 40, 36), (c + s * 36, 12)]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            traco(ax, ay, bx, by, 4.0)
        for (ax, ay), (bx, by) in (((c + s * 22, 72), (c + s * 10, 50)), ((c + s * 34, 52), (c + s * 52, 40)),
                                   ((c + s * 39, 30), (c + s * 54, 18)), ((c + s * 14, 84), (c + s * 4, 70))):
            traco(ax, ay, bx, by, 3.2)
    return img


def construir():
    pasta = pasta_temporaria()
    T = {
        "grade": salvar_png("caribou_grade", tex_grade(), pasta),
        "farol": salvar_png("caribou_farol", tex_farol(), pasta),
        "faixas": salvar_png("caribou_faixas", tex_faixas(), pasta),
        "lateral": salvar_png("caribou_lateral", tex_lateral(), pasta),
        "maquina": salvar_png("caribou_maquina", tex_maquina(), pasta),
        "papelao": salvar_png("caribou_papelao", tex_papelao(), pasta),
        "engradado": salvar_png("caribou_engradado", tex_engradado(), pasta),
        "galhada": salvar_png("caribou_galhada", tex_galhada(), pasta),
        "zebrado": salvar_png("caribou_zebrado", caminhao.tex_zebrado(), pasta),
        "lanterna": salvar_png("caribou_lanterna", caminhao.tex_lanterna(), pasta),
        "ambar": salvar_png("caribou_ambar", caminhao.tex_ambar(), pasta),
        "placa": salvar_png("caribou_placa", tex_placa("IHH-1984"), pasta),
        "nome": salvar_png("caribou_letreiro", tex_letreiro("CARIBOU"), pasta),
        "roda": salvar_png("caribou_roda", caminhao.tex_roda((0.82, 0.83, 0.85), 0.30, 10, fina=True), pasta),
        "pneu": salvar_png("caribou_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("caribou_flanco", tex_flanco("ASFALTEC CARGA 900-20"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.10, aspereza_pintura=0.32)
    M.update({
        "grade": material("grade", (1, 1, 1), 0.6, 0.3, T["grade"]),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "faixas": material("faixas", (1, 1, 1), 0.05, 0.35, T["faixas"]),
        "bau": material("bau_branco", (0.92, 0.93, 0.94), 0.15, 0.35),
        "lateral": material("bau_lateral", (1, 1, 1), 0.15, 0.35, T["lateral"]),
        "maquina": material("maquina_frio", (1, 1, 1), 0.2, 0.4, T["maquina"]),
        "galhada": material("galhada", (1, 1, 1), 0.1, 0.4, T["galhada"], recorte=True),
        "aluminio": material("aluminio", (0.74, 0.75, 0.77), 0.9, 0.3),
        "inox": material("inox", (0.80, 0.81, 0.83), 1.0, 0.2),
        "piso_bau": material("piso_bau", (0.50, 0.52, 0.55), 0.7, 0.5),
        "forro": material("forro", (0.86, 0.88, 0.90), 0.05, 0.5),
        "madeira": material("madeira_palete", (0.60, 0.46, 0.30), 0.0, 0.85),
        "papelao": material("papelao", (1, 1, 1), 0.0, 0.85, T["papelao"]),
        "engradado": material("engradado", (1, 1, 1), 0.0, 0.6, T["engradado"]),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, T["zebrado"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (1, 1, 1), 0.1, 0.2, T["ambar"], emissao=0.5),
        "vermelho": material("luz_vermelha", (0.65, 0.02, 0.02), 0.1, 0.2, emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_caribou", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.7, 0.25, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "aco": material("aco_cinza", (0.30, 0.30, 0.32), 0.6, 0.45),
        "tanque": material("tanque", (0.78, 0.79, 0.81), 0.9, 0.2),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.15, 0.02, 0.012), 0.0, 0.9),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi e eixos
    partes += caixa_lados("longarina", 0.42, 0.50, Y_BAU_T + 0.12, Y_FRENTE + 0.05, 0.72, 0.98, M["chassi"], 0.0)
    for y in (-5.7, -4.4, -3.2, -1.8, -0.5, 0.9, 2.9):
        partes.append(caixa("travessa", (-0.42, y - 0.05, 0.76), (0.42, y + 0.05, 0.94), M["chassi"], 0.0))
    partes.append(cilindro_s("eixo_d", (0, EIXO_DIANT, RAIO_RODA - 0.03), 0.07, 2 * RODA_X - 0.25, "X", M["chassi"], 8))
    partes.append(cilindro_s("eixo_t", (0, EIXO_TRAS, RAIO_RODA), 0.08, 2 * RODA_X - 0.25, "X", M["chassi"], 8))
    partes.append(cilindro_s("diferencial", (0, EIXO_TRAS, RAIO_RODA), 0.24, 0.32, "Y", M["chassi"], 12))
    partes.append(cilindro_s("cardan", (0, (EIXO_TRAS + 1.3) / 2, 0.64), 0.055, 1.3 - EIXO_TRAS - 0.3, "Y", M["chassi"], 8))
    for lado in (1, -1):
        partes.append(caixa("feixe_t", (lado * 0.46 - 0.04, EIXO_TRAS - 0.60, 0.62), (lado * 0.46 + 0.04, EIXO_TRAS + 0.60, 0.70), M["chassi"], 0.0))

    # ---------------------------------------------- capô de fibra, numa peça com os para-lamas
    arco = [p for p in arco_caixa(EIXO_DIANT, 0.66, 0.90, pontos=17, expoente=2.2) if p[0] > Y_CAB_F + 0.02]
    perfil = sem_repetidos([(Y_CAB_F - 0.02, 0.90), (Y_CAB_F - 0.02, 1.52), (2.10, 1.56), (Y_FRENTE - 0.10, 1.50),
                            (Y_FRENTE, 1.40), (Y_FRENTE + 0.02, 0.90)] + arco)
    saia = solido_extrudado("paralamas", perfil, -1.18, 1.18, M["pintura"], chanfro=0.06, segmentos=3, tampas_retas=True)
    partes.append(saia)
    sup_saia = Superficie(saia)
    fora = [q for q in arco_caixa(EIXO_DIANT, 0.685, 0.902, pontos=17, expoente=2.2) if q[0] > Y_CAB_F + 0.005]
    dentro = [q for q in arco_caixa(EIXO_DIANT, 0.64, 0.902, pontos=17, expoente=2.2) if q[0] > Y_CAB_F + 0.005]
    for lado in (1, -1):
        a, b = sorted((lado * (1.18 - 0.05), lado * (1.18 + 0.012)))
        partes.append(solido_extrudado("alargador", sem_repetidos(fora + dentro[::-1]), a, b, M["plastico"], chanfro=0.0))
    partes.append(caixa("motor", (-0.56, Y_CAB_F, 0.74), (0.56, Y_FRENTE - 0.15, 1.50), M["chassi"], 0.0))

    def afinar(co):
        co.x *= 1.0 - 0.12 * max(0.0, co.z - 1.50) / 0.42
        return co
    capo = solido_extrudado("capo", [(Y_CAB_F - 0.02, 1.48), (Y_FRENTE - 0.08, 1.46), (Y_FRENTE - 0.06, 1.70), (Y_FRENTE - 0.10, 1.80),
                                     (Y_FRENTE - 0.22, 1.86), (2.10, 1.90), (Y_CAB_F - 0.02, 1.98)],
                            -0.98, 0.98, M["pintura"], chanfro=0.06, segmentos=3, ajuste=afinar, tampas_retas=True)
    partes.append(capo)
    sup_capo = Superficie(capo)
    sup_capo.friso_topo(det, [(0, Y_CAB_F + 0.04), (0, Y_FRENTE - 0.25)], 0.018, M["cromo"], desloc=0.004, passos=6)
    for x in (-0.62, 0.62):
        sup_capo.friso_topo(det, [(x, Y_CAB_F + 0.04), (x * 0.95, Y_FRENTE - 0.25)], 0.010, M["junta"], desloc=0.003, passos=6)
    for y in np.arange(Y_CAB_F + 0.20, Y_CAB_F + 0.60, 0.08):
        sup_capo.friso_lateral(det, [(float(y), 1.62), (float(y), 1.80)], 0.030, M["junta"], desloc=0.002, passos=1)
    sup_capo.placa_lateral(det, 2.55, 3.05, 1.62, 1.72, M["nome"], desloc=0.004, divisoes=(2, 1), legivel=True)
    sup_saia.placa_lateral(det, Y_CAB_F + 0.05, Y_FRENTE - 0.12, 1.30, 1.42, M["faixas"], desloc=0.002, divisoes=(6, 1))
    # grade larga com moldura cromada e os faróis duplos nas pontas
    yg = Y_FRENTE + 0.03
    partes.append(caixa("moldura_grade", (-0.72, Y_FRENTE - 0.04, 0.98), (0.72, yg, 1.66), M["cromo"], 0.02))
    det.quad_frontal(-0.66, 0.66, 1.02, 1.62, yg + 0.002, M["grade"])
    # barras deitadas em relevo, sobre as da figura
    for gy in range(40, 154, 14):
        z = 1.62 - 0.60 * (gy + 3) / 160
        partes.append(caixa("barra_grade", (-0.63, yg - 0.004, z - 0.009), (0.63, yg + 0.020, z + 0.009), M["cromo"], 0.0))
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.76, lado * 1.12))
        partes.append(caixa("moldura_farois", (x0 - 0.02, Y_FRENTE - 0.08, 1.04), (x1 + 0.02, yg - 0.005, 1.56), M["cromo"], 0.015))
        for z0, z1 in ((1.08, 1.28), (1.32, 1.52)):
            far.quad_frontal(x0 + 0.03, x1 - 0.03, z0, z1, yg - 0.003, M["farol"])
        partes.append(caixa("pisca_d", (x0 + 0.04, Y_FRENTE - 0.06, 0.96), (x1 - 0.04, yg - 0.01, 1.02), M["ambar"], 0.006))
    # para-choque cromado e o letreiro
    yp = Y_FRENTE + 0.18
    partes.append(solido_extrudado("parachoque_d", [(Y_FRENTE - 0.02, 0.48), (yp - 0.03, 0.48), (yp, 0.53), (yp, 0.78), (yp - 0.03, 0.82), (Y_FRENTE - 0.02, 0.82)],
                                   -1.22, 1.22, M["cromo"], chanfro=0.03, segmentos=3, tampas_retas=True, limitar=False))
    for x in (-1.02, -0.50, 0.50, 1.02):
        for z in (0.56, 0.75):
            partes.append(cilindro_s("parafuso", (x, yp + 0.002, z), 0.014, 0.012, "Y", M["aco"], 10))
    partes.append(caixa("suporte_placa", (-0.215, yp - 0.01, 0.56), (0.215, yp + 0.008, 0.71), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.57, 0.70, yp + 0.011, M["placa"])
    for lado in (1, -1):
        partes.append(tubo("gancho", [(lado * 0.48, yp - 0.08, 0.50), (lado * 0.48, yp - 0.06, 0.42), (lado * 0.48, yp - 0.01, 0.385), (lado * 0.48, yp + 0.04, 0.40), (lado * 0.48, yp + 0.055, 0.445)], 0.020, M["chassi"], 8))

    # ---------------------------------------------- cabine simples
    baixa = solido_extrudado("cabine_baixa", [(Y_CAB_T, Z_CAB_B), (Y_CAB_F, Z_CAB_B), (Y_CAB_F, Z_CINT), (Y_CAB_T, Z_CINT)],
                             -W_CAB, W_CAB, M["pintura"], chanfro=0.06, segmentos=3, tampas_retas=True)
    partes.append(baixa)
    sup_baixa = Superficie(baixa)
    cab = Cabine(Z_CINT, Z_TETO, W_CAB - 0.02, W_CAB - 0.10)
    para_brisa = [(Y_CAB_F - 0.03, Z_CINT), (Y_CAB_F - 0.16, 2.68)]
    # a frente do teto vira em curva
    y, z = para_brisa[1]
    curva_teto = []
    for g in (30, 50, 70, 84):
        y, z = y - 0.0614 * math.sin(math.radians(g)), z + 0.0614 * math.cos(math.radians(g))
        curva_teto.append((y, z))
    alta = cab.solido(para_brisa + curva_teto + [(Y_CAB_T + 0.02, Z_TETO), (Y_CAB_T, Z_CINT)], M["pintura"], chanfro=0.06, limitar=False)
    partes.append(alta)
    sup_alta = Superficie(alta)
    vid = Malha("vidros")
    cab.vidro_inclinado(vid, *para_brisa, 0.08, 0.06, M["vedacao"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.11, 0.09, M["vidro"], 0.008, True)
    for jan in ([(1.26, 2.03), (1.15, 2.60), (0.88, 2.60), (0.88, 2.03)],
                [(0.83, 2.03), (0.83, 2.60), (0.20, 2.60), (0.20, 2.03)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.014, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, (Y_CAB_T, Z_CINT), (Y_CAB_T + 0.02, Z_TETO), 0.30, 0.40, M["vidro"], 0.008, False)
    partes.append(vid.objeto())
    partes.append(caminhao.cinta_cabine(W_CAB + 0.004, Y_CAB_T - 0.004, Y_CAB_F + 0.004, 0.06, Z_CINT, M["pintura"], sobe=0.014, desce=0.016))
    y_vid = lambda z: Y_CAB_F - 0.03 - 0.13 * (z - Z_CINT) / (2.68 - Z_CINT)
    partes.append(solido_extrudado("coluna_parabrisa", [(y_vid(1.97) + 0.012, 1.97), (y_vid(2.66) + 0.012, 2.66), (y_vid(2.66) - 0.07, 2.66), (y_vid(1.97) - 0.07, 1.97)],
                                   -0.03, 0.03, M["pintura"], chanfro=0.008, segmentos=2))
    sup_baixa.friso_lateral(det, [(0.14, 1.92), (0.14, 1.06), (1.28, 1.06), (1.28, 1.92)], 0.010, M["junta"], desloc=0.002, passos=5)
    sup_alta.friso_lateral(det, [(0.14, 1.98), (0.14, 2.68), (1.14, 2.68)], 0.010, M["junta"], desloc=0.002, passos=4)
    sup_baixa.placa_lateral(det, Y_CAB_T + 0.065, Y_CAB_F - 0.065, 1.30, 1.42, M["faixas"], desloc=0.0012, divisoes=(2, 1))
    partes += sup_baixa.peca_lateral("macaneta", 0.24, 0.44, 1.78, 1.82, 0.024, M["cromo"], 0.008)
    pala = [(Y_CAB_F - 0.28, 2.68), (Y_CAB_F - 0.28, 2.72), (Y_CAB_F - 0.10, 2.72), (Y_CAB_F + 0.04, 2.68), (Y_CAB_F + 0.07, 2.63), (Y_CAB_F + 0.055, 2.62), (Y_CAB_F + 0.02, 2.66), (Y_CAB_F - 0.12, 2.68)]
    partes.append(solido_extrudado("pala", pala, -0.93, 0.93, M["cromo"], chanfro=0.0))
    for lado in (1, -1):
        a, b = sorted((lado * 0.922, lado * 0.938))
        partes.append(solido_extrudado("aba_pala", [(Y_CAB_F - 0.10, 2.72), (Y_CAB_F + 0.04, 2.68), (Y_CAB_F + 0.07, 2.63), (Y_CAB_F + 0.03, 2.60), (Y_CAB_F - 0.10, 2.62)], a, b, M["cromo"], chanfro=0.0))
    # limpadores: pivô, braço e palheta, deitados no vidro
    for x in (-0.54, 0.06):
        partes.append(cilindro_s("pivo_limpador", (x, y_vid(1.985) + 0.012, 1.985), 0.019, 0.05, "Y", M["chassi"], 10))
        partes.append(tubo("braco_limpador", [(x, y_vid(1.985) + 0.034, 1.985), (x + 0.20, y_vid(2.035) + 0.032, 2.035), (x + 0.30, y_vid(2.05) + 0.026, 2.050)], 0.008, M["chassi"], 5))
        partes.append(tubo("palheta", [(x + 0.04, y_vid(2.045) + 0.018, 2.045), (x + 0.44, y_vid(2.060) + 0.018, 2.060)], 0.010, M["chassi"], 5))
    for lado in (1, -1):      # pega-mão atrás da porta
        xx = lambda z: lado * cab.meia(z)
        partes.append(tubo("pega_mao", [(xx(2.05), 0.07, 2.05), (xx(2.06) + lado * 0.05, 0.07, 2.06), (xx(2.10) + lado * 0.058, 0.07, 2.10),
                                        (xx(2.50) + lado * 0.058, 0.07, 2.50), (xx(2.54) + lado * 0.05, 0.07, 2.54), (xx(2.55), 0.07, 2.55)], 0.012, M["cromo"], 8))
    for x in (-0.66, -0.33, 0.0, 0.33, 0.66):
        partes.append(caixa("base_luz_teto", (x - 0.06, Y_CAB_F - 0.48, Z_TETO - 0.01), (x + 0.06, Y_CAB_F - 0.36, Z_TETO + 0.012), M["chassi"], 0.0))
        partes.append(solido_extrudado("luz_teto", [(Y_CAB_F - 0.47, Z_TETO), (Y_CAB_F - 0.45, Z_TETO + 0.045), (Y_CAB_F - 0.40, Z_TETO + 0.055), (Y_CAB_F - 0.37, Z_TETO + 0.03), (Y_CAB_F - 0.365, Z_TETO)],
                                       x - 0.045, x + 0.045, M["ambar"], chanfro=0.0))
    for lado in (1, -1):
        for z in (2.07, 2.57):
            partes.append(cilindro_s("braco_retrovisor", (lado * (W_CAB + 0.09), Y_CAB_F - 0.17, z), 0.014, 0.30, "X", M["cromo"], 10))
        a, b = sorted((lado * (W_CAB + 0.12), lado * (W_CAB + 0.32)))
        partes.append(caixa("retrovisor", (a, Y_CAB_F - 0.22, 2.04), (b, Y_CAB_F - 0.15, 2.60), M["cromo"], 0.024))
        a, b = sorted((lado * (W_CAB + 0.135), lado * (W_CAB + 0.305)))
        det.quad_traseiro(a, b, 2.06, 2.58, Y_CAB_F - 0.223, M["vidro"])
        # degraus da cabine, atrás do para-lama
        a, b = sorted((lado * 0.62, lado * 1.16))
        for z in (0.50, 0.78):
            partes.append(caixa("degrau", (a, 0.82, z), (b, 1.36, z + 0.04), M["aco"], 0.006))
            for k in range(4):
                partes.append(caixa("friso_degrau", (a + 0.02, 0.87 + 0.12 * k, z + 0.036), (b - 0.02, 0.92 + 0.12 * k, z + 0.046), M["chassi"], 0.0))

    # ---------------------------------------------- chaminé, filtro e tanque
    x, y = 0.98, -0.07
    partes.append(cilindro_s("protetor_chamine", (x, y, 1.70), 0.10, 1.10, "Z", M["cromo"], 20))
    for k in range(6):
        partes.append(caixa("fenda_chamine", (x - 0.028, y + 0.098, 1.30 + 0.15 * k), (x + 0.028, y + 0.108, 1.38 + 0.15 * k), M["chassi"], 0.0))
    partes.append(cilindro_s("chamine", (x, y, 2.70), 0.065, 1.00, "Z", M["cromo"], 14))
    partes.append(tubo("ponta_chamine", [(x, y, 3.18), (x, y + 0.005, 3.24), (x, y + 0.035, 3.30), (x, y + 0.08, 3.34)], 0.065, M["cromo"], 14))
    for z in (1.40, 2.40):
        partes.append(caixa("suporte_chamine", (0.86, y - 0.02, z), (x, y + 0.02, z + 0.04), M["aco"], 0.0))
    partes.append(cilindro_s("filtro_ar", (-0.88, 1.48, 1.70), 0.16, 0.56, "Z", M["cromo"], 20))
    partes.append(cilindro_s("tampa_filtro", (-0.88, 1.48, 2.00), 0.18, 0.05, "Z", M["cromo"], 20))
    partes.append(tubo("duto_filtro", [(-0.88, 1.48, 1.62), (-0.80, 1.48, 1.58), (-0.68, 1.48, 1.58), (-0.58, 1.48, 1.62)], 0.055, M["chassi"], 12, plano=(0, 1, 0)))
    partes.append(cilindro_s("tanque", (-0.86, -1.00, 0.74), 0.30, 1.30, "Y", M["tanque"], 24))
    for yy in (-1.655, -0.345):
        partes.append(cilindro_s("fundo_tanque", (-0.86, yy, 0.74), 0.275, 0.03, "Y", M["tanque"], 24))
    for yy in (-1.45, -0.55):
        partes.append(cilindro_s("cinta_tanque", (-0.86, yy, 0.74), 0.308, 0.05, "Y", M["aco"], 24))
    partes.append(cilindro_s("tampa_tanque", (-0.95, -0.50, 1.04), 0.05, 0.05, "Z", M["cromo"], 18))
    partes.append(caixa("caixa_bateria", (0.58, -1.50, 0.52), (1.16, -0.70, 0.96), M["tanque"], 0.02))

    # ---------------------------------------------- o baú frigorífico
    partes.append(caixa("contrachassi", (-0.50, Y_BAU_T + 0.12, 0.98), (0.50, Y_BAU_F - 0.10, Z_BAU_B), M["chassi"], 0.0))
    partes.append(caixa("frente_bau", (-W_BAU, Y_BAU_F - PAREDE, Z_BAU_B), (W_BAU, Y_BAU_F, Z_BAU_T), M["bau"], 0.014))
    partes.append(caixa("teto_bau", (-W_BAU, Y_BAU_T, Z_BAU_T - PAREDE), (W_BAU, Y_BAU_F, Z_BAU_T), M["bau"], 0.014))
    partes.append(caixa("piso_bau", (-W_BAU, Y_BAU_T, Z_BAU_B), (W_BAU, Y_BAU_F, Z_PISO), M["bau"], 0.0))
    det.face([(-W_BAU + PAREDE, Y_BAU_T + 0.01, Z_PISO + 0.002), (W_BAU - PAREDE, Y_BAU_T + 0.01, Z_PISO + 0.002),
              (W_BAU - PAREDE, Y_BAU_F - PAREDE, Z_PISO + 0.002), (-W_BAU + PAREDE, Y_BAU_F - PAREDE, Z_PISO + 0.002)], M["piso_bau"])
    for lado in (1, -1):
        a, b = sorted((lado * (W_BAU - PAREDE), lado * W_BAU))
        partes.append(caixa("parede_bau", (a, Y_BAU_T, Z_BAU_B), (b, Y_BAU_F, Z_BAU_T), M["bau"], 0.0))
        xd = lado * (W_BAU - PAREDE - 0.002)
        q = [(xd, Y_BAU_T + 0.01, Z_PISO), (xd, Y_BAU_F - PAREDE, Z_PISO), (xd, Y_BAU_F - PAREDE, Z_BAU_T - PAREDE), (xd, Y_BAU_T + 0.01, Z_BAU_T - PAREDE)]
        det.face(q if lado < 0 else q[::-1], M["forro"])
        xf = lado * (W_BAU + 0.003)
        q = [(xf, Y_BAU_T + 0.02, Z_BAU_B + 0.02), (xf, Y_BAU_F - 0.02, Z_BAU_B + 0.02), (xf, Y_BAU_F - 0.02, Z_BAU_T - 0.02), (xf, Y_BAU_T + 0.02, Z_BAU_T - 0.02)]
        if lado > 0:   # de fora, a frente fica à direita: U cresce com Y
            det.face(q, M["lateral"], [(0, 0), (1, 0), (1, 1), (0, 1)])
        else:          # do outro lado, U cresce para trás
            det.face(q[::-1], M["lateral"], [(1, 1), (0, 1), (0, 0), (1, 0)])
    det.face([(-W_BAU + PAREDE, Y_BAU_F - PAREDE, Z_BAU_T - PAREDE - 0.002), (W_BAU - PAREDE, Y_BAU_F - PAREDE, Z_BAU_T - PAREDE - 0.002),
              (W_BAU - PAREDE, Y_BAU_T + 0.01, Z_BAU_T - PAREDE - 0.002), (-W_BAU + PAREDE, Y_BAU_T + 0.01, Z_BAU_T - PAREDE - 0.002)], M["forro"])
    det.quad_traseiro(-W_BAU + PAREDE, W_BAU - PAREDE, Z_PISO, Z_BAU_T - PAREDE, Y_BAU_F - PAREDE - 0.002, M["forro"])
    for xc in (-W_BAU, W_BAU):
        for yc in (Y_BAU_T, Y_BAU_F):
            partes.append(caixa("cantoneira", (xc - 0.03, yc - 0.03, Z_BAU_B), (xc + 0.03, yc + 0.03, Z_BAU_T + 0.01), M["aluminio"], 0.006))
    for lado in (1, -1):
        for z in (Z_BAU_B, Z_BAU_T - 0.03):
            a, b = sorted((lado * (W_BAU - 0.01), lado * (W_BAU + 0.035)))
            partes.append(caixa("perfil_bau", (a, Y_BAU_T, z - 0.01), (b, Y_BAU_F, z + 0.06), M["aluminio"], 0.006))
        # para-lamas do rodado duplo, embaixo do baú, e o protetor lateral
        a, b = sorted((lado * (RODA_X - DUPLA - 0.16), lado * (RODA_X + 0.17)))
        arco_t = [(EIXO_TRAS + 0.62 * math.cos(math.radians(g)), RAIO_RODA + 0.62 * math.sin(math.radians(g))) for g in range(18, 163, 12)]
        dentro_t = [(EIXO_TRAS + 0.60 * math.cos(math.radians(g)), RAIO_RODA + 0.60 * math.sin(math.radians(g))) for g in range(162, 17, -12)]
        partes.append(solido_extrudado("paralama_t", arco_t + dentro_t, a, b, M["plastico"], chanfro=0.0))
        partes.append(caixa("parabarro", (a, EIXO_TRAS - 0.66, 0.16), (b, EIXO_TRAS - 0.63, 0.86), M["borracha"], 0.0))
        partes.append(caixa("friso_parabarro", (a - 0.004, EIXO_TRAS - 0.665, 0.155), (b + 0.004, EIXO_TRAS - 0.625, 0.20), M["aco"], 0.0))
        a, b = sorted((lado * (W_BAU - 0.08), lado * (W_BAU - 0.03)))
        for z in (0.48, 0.72):
            partes.append(caixa("protetor_lateral", (a, EIXO_TRAS + 0.70, z), (b, -1.75, z + 0.07), M["aluminio"], 0.006))
        for yy in (EIXO_TRAS + 0.72, -2.4, -1.77):
            partes.append(caixa("suporte_protetor", (a, yy - 0.025, 0.48), (b, yy + 0.025, Z_BAU_B - 0.05), M["chassi"], 0.0))
        for yy in (-1.0, -3.0, -5.0):
            partes.append(caixa("luz_lateral", (lado * (W_BAU + 0.035) - 0.012, yy - 0.05, Z_BAU_B + 0.12), (lado * (W_BAU + 0.035) + 0.012, yy + 0.05, Z_BAU_B + 0.18), M["ambar"], 0.0))
        partes.append(caixa("luz_alta_t", (lado * 0.95 - 0.06, Y_BAU_T - 0.03, Z_BAU_T - 0.12), (lado * 0.95 + 0.06, Y_BAU_T - 0.008, Z_BAU_T - 0.05), M["vermelho"], 0.004))
        partes.append(caixa("luz_alta_f", (lado * 1.10 - 0.06, Y_BAU_F + 0.005, Z_BAU_T - 0.12), (lado * 1.10 + 0.06, Y_BAU_F + 0.03, Z_BAU_T - 0.05), M["ambar"], 0.004))
    for yc in (Y_BAU_T, Y_BAU_F):
        partes.append(caixa("perfil_topo", (-W_BAU, yc - 0.03, Z_BAU_T - 0.03), (W_BAU, yc + 0.03, Z_BAU_T + 0.03), M["aluminio"], 0.006))
    yb = Y_BAU_T
    partes.append(caixa("batente_baixo", (-W_BAU, yb - 0.02, Z_BAU_B), (W_BAU, yb + 0.02, Z_BAU_B + 0.07), M["inox"], 0.004))
    partes.append(caixa("batente_alto", (-W_BAU, yb - 0.02, Z_BAU_T - 0.08), (W_BAU, yb + 0.02, Z_BAU_T), M["inox"], 0.004))
    for lado in (1, -1):
        a, b = sorted((lado * (W_BAU - 0.06), lado * W_BAU))
        partes.append(caixa("batente_lado", (a, yb - 0.02, Z_BAU_B), (b, yb + 0.02, Z_BAU_T), M["inox"], 0.004))

    # ---------------------------------------------- a máquina de frio, sobre o teto da cabine
    yf = Y_BAU_F + 0.38
    zm0, zm1 = 2.92, 3.78
    perfil_maq = [(Y_BAU_F, zm0), (yf - 0.07, zm0), (yf, zm0 + 0.09), (yf, zm1 - 0.07), (yf - 0.07, zm1), (Y_BAU_F, zm1)]
    partes.append(solido_extrudado("maquina", perfil_maq, -0.85, 0.85, M["bau"], chanfro=0.02, segmentos=2))
    det.quad_frontal(-0.80, 0.80, zm0 + 0.12, zm1 - 0.10, yf + 0.002, M["maquina"])
    xv, zv = 0.40, (zm0 + zm1) / 2
    partes.append(comum.cilindro("bocal", (xv, yf - 0.02, zv), 0.29, 0.06, "Y", M["chassi"], 28))
    for r in (0.09, 0.18, 0.27):
        pts = [(xv + r * math.cos(2 * math.pi * k / 24), yf + 0.03, zv + r * math.sin(2 * math.pi * k / 24)) for k in range(25)]
        partes.append(tubo("grade_bocal", pts, 0.007, M["aco"], 4, plano=(0, 1, 0)))
    for g in (0, 90):
        a = math.radians(g)
        partes.append(tubo("cruz_bocal", [(xv - 0.27 * math.cos(a), yf + 0.03, zv - 0.27 * math.sin(a)), (xv + 0.27 * math.cos(a), yf + 0.03, zv + 0.27 * math.sin(a))], 0.007, M["aco"], 4))
    ventoinha(M, xv, yf - 0.005, zv)
    partes.append(tubo("dreno", [(-0.70, Y_BAU_F + 0.03, zm0 + 0.02), (-0.70, Y_BAU_F + 0.05, zm0 - 0.10), (-0.80, Y_BAU_F + 0.06, 1.6), (-0.80, Y_BAU_F + 0.06, Z_BAU_B)], 0.013, M["borracha"], 6))

    # ---------------------------------------------- traseira
    ypc = Y_BAU_T + 0.10
    partes.append(caixa("parachoque_t", (-1.15, ypc - 0.10, 0.44), (1.15, ypc, 0.62), M["chassi"], 0.008))   # a faixa zebrada só na face de trás
    det.quad_traseiro(-1.14, 1.14, 0.45, 0.61, ypc - 0.102, M["zebrado"])
    for lado in (1, -1):
        partes.append(caixa("suporte_parachoque", (lado * 0.46 - 0.04, ypc - 0.08, 0.50), (lado * 0.46 + 0.04, ypc + 0.24, 0.98), M["chassi"], 0.0))
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.72, lado * 1.10))
        partes.append(caixa("caixa_lanterna", (x0 - 0.02, ypc - 0.06, 0.66), (x1 + 0.02, ypc + 0.04, 0.84), M["chassi"], 0.008))
        lan.quad_traseiro(x0, x1, 0.68, 0.82, ypc - 0.064, M["lanterna"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.68, 0.82, ypc - 0.064, 0.010, 0.010, M["cromo"], frente=False)
    partes.append(caixa("suporte_placa_t", (-0.215, ypc - 0.05, 0.66), (0.215, ypc - 0.04, 0.81), M["chassi"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.67, 0.80, ypc - 0.054, M["placa"])
    partes.append(caixa("degrau_t", (-0.35, Y_BAU_T + 0.02, 0.86), (0.35, Y_BAU_T + 0.18, 0.90), M["aco"], 0.004))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    caminhao.rodas(M, RODA_X, DUPLA, 0.25, 0.30, lados=24)
    for lado in (1, -1):
        porta(M, lado)
    paletes(M)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=9.8, alvo_z=1.8)
