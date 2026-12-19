"""Gera o Imbuia Jatobá, o basculante de meia-cana da Imbuia Diesel.

Caminhão pesado cara-chata 6x4 do fim dos anos 70, de obra e de pedreira: cabine
curta, alta e de cantos redondos, em laranja com o teto creme, para-brisa
dividido, grade larga de barras com IMBUIA em cima, faróis redondos, para-choque
de aço reto com ganchos, e a caçamba de meia-cana (fundo redondo, sem quina, de
onde a pedra e a terra molhada escorrem) com nervuras, proteção sobre a cabine e
tampa pendurada em cima. Dois eixos atrás com rodado duplo (só visual).

A caçamba é um objeto à parte: "cacamba", com a origem na dobradiça, e dentro
dela "tampa" (origem no eixo de cima), "carga" (o monte, origem no fundo) e
"pistao_topo". "pistao", no chassi, tem um metro de altura e o jogo o estica
(ModeloBasculante). Estilo PS2.

    blender --background --python ferramentas/blender/carros/gerar_imbuia_jatoba.py [-- --previa]

Saída: assets/modelos/carros/imbuia_jatoba.glb
"""

import math
import os
import sys
from functools import partial

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=2.25, eixo_tras=-1.75, raio_roda=0.53)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix  # noqa: E402
import caminhao  # noqa: E402

cilindro = partial(comum.cilindro, suave=True)   # tudo o que é redondo, sem facetas

NOME = "imbuia_jatoba"
COR_PINTURA = (0.72, 0.17, 0.022)   # laranja de obra
CREME = (0.80, 0.74, 0.58)
RODA_X = 1.00
DUPLA = 0.30
TANDEM = 1.30
W = 1.16
Y_FRENTE = 3.45
Y_TRAS = 1.78
Z_BASE = 0.96
Z_CINT = 1.98
Z_TETO = 2.86
Y_FIM = -2.98
# caçamba
DOBRADICA = Vector((0, -2.90, 1.10))
Y_CAC_F = 1.58
Y_CAC_T = -3.22
W_CAC = 1.18
Z_BORDA = 2.36
Z_OMBRO = 1.96          # onde a lateral reta vira o fundo redondo
Z_FUNDO = 1.16
CROMO_TEX = (0.82, 0.83, 0.85)


def tex_grade():
    """Grade larga de barras verticais, com IMBUIA em vermelho no alto."""
    w, h = 320, 112
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    ret(img, 0, 0, w, 36, (0.72, 0.73, 0.75))
    ret(img, 0, 33, w, 36, (0.45, 0.45, 0.47))
    x = (w - largura_texto("IMBUIA", 4, 6)) // 2
    texto(img, "IMBUIA", x + 1, 5, 4, (0.05, 0.05, 0.06), 6)
    texto(img, "IMBUIA", x, 4, 4, (0.62, 0.10, 0.08), 6)
    for gx in range(8, w - 6, 13):
        ret(img, gx, 42, gx + 7, h - 6, (0.60, 0.61, 0.63))
        ret(img, gx, 42, gx + 2, h - 6, (0.85, 0.86, 0.88))
    for a in ((0, h - 6, w, h), (0, 36, 4, h), (w - 4, 36, w, h)):
        ret(img, *a, (0.72, 0.73, 0.75))
    return img


def tex_farol():
    """Farol redondo selado."""
    w, h = 64, 64
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    yy, xx = np.mgrid[0:h, 0:w]
    base = 0.74 + 0.2 * (1 - yy / h)
    for c, k in enumerate((0.95, 0.96, 1.0)):
        img[..., c] = base * k
    img[(xx % 6 == 0) | (yy % 6 == 0), :3] *= 0.85
    img[np.hypot(xx - 24, yy - 22) < 7, :3] = 1.0
    return img


def tex_terra():
    """Terra com torrões e pedrinhas."""
    n = 128
    rng = np.random.default_rng(5)
    img = nova_img(n, n, (0.36, 0.20, 0.10))
    def ruido(k):
        """Ruído macio de k x k pontos, que emenda nas bordas."""
        g = rng.random((k, k))
        t = np.arange(n) * k / n
        i, f = t.astype(int), t % 1.0
        f = f * f * (3 - 2 * f)
        j = (i + 1) % k
        linhas = g[:, i] * (1 - f) + g[:, j] * f
        return linhas[i] * (1 - f)[:, None] + linhas[j] * f[:, None]
    grosso = 0.6 * ruido(6) + 0.4 * ruido(22)
    fino = 0.6 * ruido(60) + 0.4 * rng.random((n, n))
    img[..., :3] *= (0.72 + 0.35 * grosso + 0.25 * fino)[..., None]
    return np.clip(img, 0, 1)


def tex_aviso():
    """MANTENHA DISTÂNCIA, o aviso da tampa."""
    cor = (0.88, 0.87, 0.82, 1.0)
    img = nova_img(256, 96, (*cor[:3], 0.0))
    for txt, y in (("MANTENHA", 8), ("DISTANCIA", 58)):
        x = (256 - largura_texto(txt, 4, 1)) // 2
        texto(img, txt, x, y, 4, cor, 1)
    # o circunflexo do segundo A
    passo = (largura_texto("AA", 4, 1) - largura_texto("A", 4, 1))
    xa = x + 4 * passo
    for dx, dy in ((4, -5), (8, -9), (12, -5)):
        ret(img, xa + dx, 58 + dy, xa + dx + 4, 58 + dy + 4, cor)
    return img


def tex_nome():
    cor = (0.90, 0.87, 0.78)
    img = tex_letreiro("JATOBA 215", 4, cor)
    acento_agudo(img, 5, 4, (*cor, 1.0))
    return img


def fechar(malha):
    """Cria o objeto com as faces viradas para fora (malhas fechadas)."""
    bmesh.ops.remove_doubles(malha.bm, verts=malha.bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(malha.bm, faces=malha.bm.faces)
    return malha.objeto()


def contorno_cabine(x, y0, y1, raio, n=5):
    """Planta da cabine (X, Y), com os quatro cantos redondos."""
    pts = []
    for cx, cy, g0 in ((x - raio, y1 - raio, 0), (-x + raio, y1 - raio, 90), (-x + raio, y0 + raio, 180), (x - raio, y0 + raio, 270)):
        for k in range(n):
            g = math.radians(g0 + 90 * k / (n - 1))
            pts.append((cx + raio * math.cos(g), cy + raio * math.sin(g)))
    return pts


def perfil_u(folga=0.0, n=20):
    """Seção da meia-cana (X, Z), da borda direita à esquerda; `folga` para dentro."""
    w, fundo = W_CAC - folga, Z_FUNDO + folga
    pts = [(w, Z_BORDA), (w, Z_OMBRO)]
    for i in range(1, n):
        t = math.pi * i / n
        pts.append((w * math.cos(t), Z_OMBRO - (Z_OMBRO - fundo) * math.sin(t)))
    return pts + [(-w, Z_OMBRO), (-w, Z_BORDA)]


def casca(malha, y0, y1, fora, dentro, m_fora, m_dentro):
    """Calha aberta em cima, entre y0 e y1: por fora, por dentro e as bordas."""
    n = len(fora)
    for i in range(n - 1):
        (xa, za), (xb, zb) = fora[i], fora[i + 1]
        malha.face([(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)], m_fora)
        (xa, za), (xb, zb) = dentro[i], dentro[i + 1]
        malha.face([(xa, y1, za), (xa, y0, za), (xb, y0, zb), (xb, y1, zb)], m_dentro)
        for y, s in ((y0, 1), (y1, -1)):
            q = [(*fora[i][:1], y, fora[i][1]), (fora[i + 1][0], y, fora[i + 1][1]),
                 (dentro[i + 1][0], y, dentro[i + 1][1]), (dentro[i][0], y, dentro[i][1])]
            malha.face(q if s > 0 else q[::-1], m_fora)
    for k in (0, n - 1):
        q = [(fora[k][0], y0, fora[k][1]), (dentro[k][0], y0, dentro[k][1]),
             (dentro[k][0], y1, dentro[k][1]), (fora[k][0], y1, fora[k][1])]
        malha.face(q if k == 0 else q[::-1], m_fora)


def parede(malha, y0, y1, secao, m_frente, m_tras):
    """Chapa que fecha a seção (frente da caçamba, tampa), entre y0 e y1."""
    n = len(secao)
    malha.face([(x, y1, z) for x, z in secao], m_frente)
    malha.face([(x, y0, z) for x, z in secao][::-1], m_tras)
    for i in range(n):
        (xa, za), (xb, zb) = secao[i], secao[(i + 1) % n]
        malha.face([(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)], m_frente)


def com_origem(ob, pivo, pai=None, pivo_pai=Vector((0, 0, 0))):
    """Põe a origem do objeto em `pivo` (mundo) e o prende ao `pai`."""
    pivo = Vector(pivo)
    ob.data.transform(Matrix.Translation(-pivo))
    ob.parent = pai
    ob.location = pivo - Vector(pivo_pai)
    return ob


def construir():
    pasta = pasta_temporaria()
    T = {
        "grade": salvar_png("jatoba_grade", tex_grade(), pasta),
        "farol": salvar_png("jatoba_farol", tex_farol(), pasta),
        "terra": salvar_png("jatoba_terra", tex_terra(), pasta),
        "zebrado": salvar_png("jatoba_zebrado", caminhao.tex_zebrado(), pasta),
        "lanterna": salvar_png("jatoba_lanterna", caminhao.tex_lanterna(), pasta),
        "ambar": salvar_png("jatoba_ambar", caminhao.tex_ambar(), pasta),
        "placa": salvar_png("jatoba_placa", tex_placa("IHB-1978"), pasta),
        "nome": salvar_png("jatoba_letreiro", tex_nome(), pasta),
        "roda": salvar_png("jatoba_roda", caminhao.tex_roda((0.80, 0.74, 0.58), 0.31, 5, fina=True), pasta),
        "aviso": salvar_png("jatoba_aviso", tex_aviso(), pasta),
        "pneu": salvar_png("jatoba_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("jatoba_flanco", tex_flanco("CAICARA BORRACHUDO 1100-22"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.05, aspereza_pintura=0.45)   # sólida de obra
    M.update({
        "grade": material("grade", (1, 1, 1), 0.6, 0.35, T["grade"]),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "terra": material("carga", (1, 1, 1), 0.0, 1.0, T["terra"]),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, T["zebrado"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (1, 1, 1), 0.1, 0.2, T["ambar"], emissao=0.5),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_jatoba", (1, 1, 1), 0.1, 0.5, T["nome"], recorte=True),
        "aviso": material("aviso_jatoba", (1, 1, 1), 0.1, 0.6, T["aviso"], recorte=True),
        "vermelho": material("luz_vermelha", (0.65, 0.02, 0.02), 0.1, 0.2, emissao=0.3),
        "roda": material("roda", (1, 1, 1), 0.2, 0.5, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "creme": material("creme", CREME, 0.05, 0.45),
        "aco": material("aco_cinza", (0.30, 0.30, 0.32), 0.6, 0.45),
        "cacamba": material("cacamba", (0.135, 0.145, 0.155), 0.35, 0.50),
        "gasto": material("cacamba_gasta", (0.30, 0.285, 0.27), 0.7, 0.45),
        "haste": material("haste_pistao", (0.75, 0.76, 0.78), 1.0, 0.15),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.20, 0.045, 0.006), 0.0, 0.9),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi e eixos
    partes += caixa_lados("longarina", 0.40, 0.49, Y_FIM, Y_FRENTE - 0.20, 0.74, 1.04, M["chassi"], 0.0)
    for y in (-2.90, -1.75, -0.5, 0.6, 1.5, 3.0):
        partes.append(caixa("travessa", (-0.40, y - 0.05, 0.78), (0.40, y + 0.05, 1.00), M["chassi"], 0.0))
    for y in (EIXO_TRAS + TANDEM / 2, EIXO_TRAS - TANDEM / 2):
        partes.append(cilindro("eixo_t", (0, y, RAIO_RODA), 0.10, 2 * RODA_X - 0.25, "X", M["chassi"], 8))
        partes.append(cilindro("diferencial", (0, y, RAIO_RODA), 0.27, 0.36, "Y", M["chassi"], 12))
    partes.append(cilindro("cardan", (0, (EIXO_TRAS + 1.4) / 2, 0.66), 0.06, 1.4 - EIXO_TRAS, "Y", M["chassi"], 8))
    partes.append(cilindro("eixo_d", (0, EIXO_DIANT, RAIO_RODA - 0.03), 0.08, 2 * RODA_X - 0.25, "X", M["chassi"], 8))
    partes += caixa_lados("mancal", 0.34, 0.56, DOBRADICA.y - 0.14, DOBRADICA.y + 0.14, 0.96, 1.16, M["aco"], 0.01)

    # ---------------------------------------------- cabine de baixo
    arco = [p for p in arco_caixa(EIXO_DIANT, 0.70, Z_BASE, pontos=11, expoente=2.2) if p[0] > Y_TRAS + 0.04]
    perfil = sem_repetidos([(Y_TRAS, Z_BASE), (Y_TRAS, Z_CINT), (Y_FRENTE - 0.02, Z_CINT), (Y_FRENTE, 1.60), (Y_FRENTE, 0.94)] + arco)
    baixa = solido_extrudado("cabine_baixa", perfil, -W, W, M["pintura"], chanfro=0.10, segmentos=4, tampas_retas=True)
    partes.append(baixa)
    sup_baixa = Superficie(baixa)
    y_g = Y_FRENTE + 0.004
    det.quad_frontal(-0.66, 0.66, 1.04, 1.50, y_g, M["grade"])
    aro_retangular(det, -0.66, 0.66, 1.04, 1.50, Y_FRENTE, 0.022, 0.022, M["cromo"])
    for k in range(24):
        x = -0.66 + 1.32 * (8 + 13 * k) / 320
        partes.append(caixa("barra_grade", (x, Y_FRENTE - 0.01, 1.066), (x + 0.028, Y_FRENTE + 0.020, 1.324), M["cromo"], 0.0))
    far = Malha("farois")
    for lado in (1, -1):
        x = lado * 0.88
        far.quad_frontal(x - 0.105, x + 0.105, 1.095, 1.305, y_g, M["farol"])
        partes.append(cilindro("caneca_farol", (x, Y_FRENTE - 0.045, 1.20), 0.155, 0.09, "Y", M["creme"], 28))
        anel_redondo(det, (x, Y_FRENTE - 0.002, 1.20), 0.158, 0.104, 0.030, M["cromo"], 1, 28)
        partes.append(caixa("base_pisca", (x - 0.085, Y_FRENTE - 0.02, 1.405), (x + 0.085, Y_FRENTE + 0.012, 1.495), M["cromo"], 0.006))
        partes.append(caixa("pisca", (x - 0.07, Y_FRENTE - 0.01, 1.42), (x + 0.07, Y_FRENTE + 0.035, 1.48), M["ambar"], 0.010))
    # friso em V da frente, creme, como nos caminhões nacionais antigos
    for lado in (1, -1):
        pts = [(0.0, 1.62), (lado * 1.04, 1.84), (lado * 1.04, 1.915), (0.0, 1.715)]
        y_v = lambda z: Y_FRENTE - 0.02 * (z - 1.60) / (Z_CINT - 1.60) + 0.004
        q = [(x, y_v(z) + 0.008, z) for x, z in pts]
        det.face(q[::-1] if lado > 0 else q, M["creme"])
        fundo = [(x, y_v(z) - 0.012, z) for x, z in pts]
        for i in range(3):      # as beiradas, menos a do meio
            lq = [q[i], q[i + 1], fundo[i + 1], fundo[i]]
            det.face(lq if lado > 0 else lq[::-1], M["creme"])

    # ---------------------------------------------- para-choque de aço
    y_pc = Y_FRENTE + 0.17
    partes.append(solido_extrudado("parachoque_d", [(Y_FRENTE - 0.06, 0.58), (y_pc, 0.58), (y_pc, 0.92), (Y_FRENTE - 0.06, 0.92)],
                                   -1.22, 1.22, M["creme"], chanfro=0.035, segmentos=3, tampas_retas=True))
    for x in (-1.10, -0.36, 0.36, 1.10):
        partes.append(cilindro("parafuso", (x, y_pc + 0.004, 0.84), 0.018, 0.016, "Y", M["aco"], 8))
    det.quad_frontal(-1.18, -0.30, 0.63, 0.74, y_pc + 0.003, M["zebrado"])
    det.quad_frontal(0.30, 1.18, 0.63, 0.74, y_pc + 0.003, M["zebrado"], espelhar_uv=True)
    for lado in (1, -1):
        partes.append(cilindro("base_gancho", (lado * 0.62, y_pc + 0.004, 0.83), 0.066, 0.02, "Y", M["aco"], 16))
        partes.append(cilindro("gancho", (lado * 0.62, y_pc + 0.03, 0.83), 0.045, 0.08, "Y", M["chassi"], 16))
        a, b = sorted((lado * 0.84, lado * 1.14))
        for z in (0.48, 0.74):
            partes.append(caixa("degrau", (a, EIXO_DIANT + 0.66, z), (b, Y_FRENTE - 0.10, z + 0.04), M["aco"], 0.0))
        for y in (EIXO_DIANT + 0.665, Y_FRENTE - 0.135):
            partes.append(caixa("pe_degrau", (a + 0.01, y, 0.485), (b - 0.01, y + 0.03, 0.97), M["chassi"], 0.0))
        for z in (0.52, 0.78):
            for k in range(3):
                partes.append(caixa("friso_degrau", (a + 0.03, EIXO_DIANT + 0.74 + 0.11 * k, z - 0.002), (b - 0.03, EIXO_DIANT + 0.78 + 0.11 * k, z + 0.006), M["chassi"], 0.0))
    partes.append(caixa("suporte_placa", (-0.215, y_pc - 0.01, 0.66), (0.215, y_pc + 0.006, 0.81), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.67, 0.80, y_pc + 0.009, M["placa"])

    # ---------------------------------------------- cabine de cima, creme
    cab = Cabine(Z_CINT, Z_TETO, W - 0.01, W - 0.10)
    para_brisa = [(Y_FRENTE - 0.03, Z_CINT), (Y_FRENTE - 0.16, 2.66)]
    # a frente do teto vira em curva
    y, z = para_brisa[1]
    curva_teto = []
    for g in (16, 33, 50, 67, 82):
        y, z = y - 0.0673 * math.sin(math.radians(g)), z + 0.0673 * math.cos(math.radians(g))
        curva_teto.append((y, z))
    alta = cab.solido(para_brisa + curva_teto + [(Y_TRAS + 0.10, Z_TETO), (Y_TRAS, Z_CINT)], M["creme"], chanfro=0.10, limitar=False)
    partes.append(alta)
    sup_alta = Superficie(alta)
    # cinta creme que cobre o vão entre as metades da cabine, pela volta toda
    cinta = Malha("cinta_cabine")
    volta = contorno_cabine(W + 0.005, Y_TRAS - 0.005, Y_FRENTE - 0.012, 0.10)
    miolo = contorno_cabine(W - 0.06, Y_TRAS + 0.06, Y_FRENTE - 0.08, 0.06)
    for i in range(len(volta)):
        (xa, ya), (xb, yb) = volta[i], volta[(i + 1) % len(volta)]
        (xc, yc), (xd, yd) = miolo[i], miolo[(i + 1) % len(volta)]
        z0, z1 = Z_CINT - 0.022, Z_CINT + 0.020
        cinta.face([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], M["creme"])
        cinta.face([(xa, ya, z1), (xb, yb, z1), (xd, yd, z1 + 0.012), (xc, yc, z1 + 0.012)], M["creme"])
        cinta.face([(xb, yb, z0), (xa, ya, z0), (xc, yc, z0 - 0.012), (xd, yd, z0 - 0.012)], M["creme"])
    partes.append(cinta.objeto(40))
    partes += sup_alta.peca_lateral("calha", 2.12, 3.15, 2.640, 2.664, 0.026, M["creme"], 0.004)
    for k in range(5):
        partes += sup_alta.peca_lateral("respiro", 1.985, 2.095, 2.20 + 0.065 * k, 2.23 + 0.065 * k, 0.004, M["vedacao"], 0.0)
    vid = Malha("vidros")
    cab.vidro_inclinado(vid, *para_brisa, 0.09, 0.09, M["chassi"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.12, 0.12, M["vidro"], 0.008, True)
    for jan in ([(3.24, 2.06), (3.14, 2.60), (2.86, 2.60), (2.86, 2.06)],
                [(2.80, 2.06), (2.80, 2.60), (2.16, 2.60), (2.16, 2.06)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.014, M["vedacao"], 0.012, 0.007)
    partes.append(vid.objeto())
    partes.append(solido_extrudado("coluna_parabrisa", [(Y_FRENTE - 0.014, 1.99), (Y_FRENTE - 0.142, 2.66), (Y_FRENTE - 0.22, 2.66), (Y_FRENTE - 0.10, 1.99)],
                                   -0.032, 0.032, M["creme"], chanfro=0.008, segmentos=1))
    sup_baixa.friso_lateral(det, [(2.10, 1.955), (2.10, 1.34), (2.50, 1.22), (3.30, 1.10), (3.30, 1.955)], 0.010, M["junta"], desloc=0.003, passos=5)
    sup_baixa.placa_lateral(det, 2.30, 2.98, 1.56, 1.655, M["nome"], desloc=0.004, divisoes=(2, 1), legivel=True)
    partes += sup_baixa.peca_lateral("macaneta", 2.18, 2.38, 1.78, 1.82, 0.026, M["cromo"], 0.008)
    for lado in (1, -1):      # pega-mão da porta
        partes.append(tubo("pega_mao", [(lado * (W - 0.02), 2.02, 1.42), (lado * (W + 0.045), 2.02, 1.43), (lado * (W + 0.055), 2.02, 1.47),
                                        (lado * (W + 0.055), 2.02, 1.83), (lado * (W + 0.045), 2.02, 1.87), (lado * (W - 0.02), 2.02, 1.88)], 0.013, M["cromo"], 8))
    # pala caída, com abas
    yf = Y_FRENTE
    partes.append(solido_extrudado("pala", [(yf - 0.24, 2.675), (yf - 0.24, 2.705), (yf - 0.10, 2.712), (yf + 0.015, 2.682), (yf + 0.070, 2.615), (yf + 0.055, 2.607), (yf + 0.002, 2.662), (yf - 0.10, 2.686)],
                                   -1.00, 1.00, M["creme"], chanfro=0.0))
    for lado in (1, -1):
        a, b = sorted((lado * 0.992, lado * 1.008))
        partes.append(solido_extrudado("aba_pala", [(yf - 0.24, 2.705), (yf + 0.015, 2.682), (yf + 0.070, 2.615), (yf + 0.040, 2.585), (yf - 0.22, 2.585)], a, b, M["creme"], chanfro=0.0))
    for x in (-0.60, 0.0, 0.60):
        y = Y_FRENTE - 0.43
        partes.append(caixa("base_luz_teto", (x - 0.075, y - 0.07, Z_TETO - 0.03), (x + 0.075, y + 0.07, Z_TETO + 0.012), M["creme"], 0.006))
        partes.append(solido_extrudado("luz_teto", [(y - 0.055, Z_TETO + 0.008), (y - 0.040, Z_TETO + 0.048), (y, Z_TETO + 0.060), (y + 0.040, Z_TETO + 0.048), (y + 0.055, Z_TETO + 0.008)],
                                       x - 0.055, x + 0.055, M["ambar"], chanfro=0.010, segmentos=1))
    y_vid = lambda z: Y_FRENTE - 0.03 - 0.13 * (z - Z_CINT) / (2.66 - Z_CINT)
    for x in (-0.80, 0.16):
        partes.append(cilindro("pivo_limpador", (x, Y_FRENTE - 0.02, 2.015), 0.020, 0.05, "Y", M["chassi"], 10))
        partes.append(tubo("braco_limpador", [(x, y_vid(2.015) + 0.030, 2.015), (x + 0.22, y_vid(2.06) + 0.028, 2.060), (x + 0.34, y_vid(2.075) + 0.022, 2.072)], 0.008, M["chassi"], 5))
        partes.append(tubo("palheta", [(x + 0.06, y_vid(2.068) + 0.014, 2.068), (x + 0.62, y_vid(2.080) + 0.014, 2.080)], 0.010, M["chassi"], 5))
    for lado in (1, -1):
        # retrovisor num arco de tubo
        x = lado * (W + 0.21)
        partes.append(tubo("braco_retrovisor", [(lado * (W - 0.08), 3.25, 2.09), (lado * (W + 0.16), 3.25, 2.03), (x, 3.25, 2.05), (x, 3.25, 2.64), (lado * (W + 0.16), 3.25, 2.665), (lado * (W - 0.12), 3.25, 2.60)], 0.013, M["chassi"], 8))
        a, b = sorted((lado * (W + 0.12), lado * (W + 0.30)))
        partes.append(solido_extrudado("retrovisor", [(3.21, 2.08), (3.28, 2.10), (3.28, 2.60), (3.21, 2.62)], a, b, M["chassi"], chanfro=0.022, segmentos=2))
        a, b = sorted((lado * (W + 0.140), lado * (W + 0.280)))
        det.quad_traseiro(a, b, 2.105, 2.595, 3.2065, M["cromo"])
        # para-barro da frente
        a, b = sorted((lado * 0.82, lado * 1.14))
        partes.append(caixa("parabarro_d", (a, EIXO_DIANT - 0.66, 0.30), (b, EIXO_DIANT - 0.63, 0.96), M["borracha"], 0.0))
        partes.append(caixa("friso_parabarro_d", (a - 0.004, EIXO_DIANT - 0.665, 0.295), (b + 0.004, EIXO_DIANT - 0.625, 0.34), M["aco"], 0.0))

    # ---------------------------------------------- entre a cabine e as rodas
    partes.append(cilindro("tanque", (0.84, 0.30, 0.72), 0.27, 1.10, "Y", M["aco"], 24))
    for y in (-0.255, 0.855):
        partes.append(cilindro("fundo_tanque", (0.84, y, 0.72), 0.245, 0.03, "Y", M["aco"], 24))
    for y in (-0.04, 0.64):
        partes.append(cilindro("cinta_tanque", (0.84, y, 0.72), 0.277, 0.045, "Y", M["chassi"], 24))
    partes.append(cilindro("gargalo_tanque", (0.985, 0.30, 0.955), 0.040, 0.07, "Z", M["aco"], 14))
    partes.append(cilindro("tampa_tanque", (0.985, 0.30, 1.000), 0.052, 0.035, "Z", M["chassi"], 16))
    partes.append(caixa("caixa_baterias", (-1.12, 0.36, 0.46), (-0.56, 0.90, 0.88), M["chassi"], 0.015))
    partes.append(caixa("tampa_baterias", (-1.135, 0.345, 0.87), (-0.545, 0.915, 0.925), M["plastico"], 0.012))
    for y in (0.48, 0.78):
        partes.append(caixa("fecho_baterias", (-1.145, y - 0.015, 0.80), (-1.115, y + 0.015, 0.90), M["aco"], 0.0))
    for x in (-0.70, -0.96):
        partes.append(cilindro("tanque_ar", (x, 0.02, 0.76), 0.115, 0.56, "Y", M["aco"], 18))
        for y in (-0.14, 0.18):
            partes.append(cilindro("cinta_ar", (x, y, 0.76), 0.120, 0.03, "Y", M["chassi"], 18))
    # filtro de ar em banho de óleo, com a tomada por trás da cabine
    partes.append(cilindro("filtro_ar", (-0.98, 1.52, 1.30), 0.15, 0.50, "Z", M["aco"], 22))
    partes.append(cilindro("copo_filtro", (-0.98, 1.52, 1.07), 0.135, 0.08, "Z", M["chassi"], 22))
    partes.append(cilindro("tampa_filtro", (-0.98, 1.52, 1.565), 0.125, 0.05, "Z", M["chassi"], 22))
    partes.append(cilindro("cinta_filtro", (-0.98, 1.52, 1.34), 0.155, 0.03, "Z", M["chassi"], 22))
    partes.append(tubo("tomada_ar", [(-0.98, 1.53, 1.56), (-0.98, 1.55, 1.64), (-0.98, 1.62, 1.72), (-0.98, 1.68, 1.80), (-0.98, 1.685, 1.90), (-0.98, 1.685, 2.48)], 0.045, M["chassi"], 10))
    partes.append(cilindro("chapeu_ar", (-0.98, 1.685, 2.51), 0.078, 0.09, "Z", M["aco"], 18))
    # chaminé, com a ponta virada para fora
    partes.append(cilindro("escape", (0.98, 1.685, 1.70), 0.050, 1.70, "Z", M["aco"], 14))
    partes.append(cilindro("protetor_escape", (0.98, 1.685, 1.85), 0.080, 0.90, "Z", M["chassi"], 18))
    for k in range(6):
        partes.append(caixa("fenda_escape", (1.054, 1.660, 1.47 + 0.14 * k), (1.064, 1.710, 1.55 + 0.14 * k), M["vedacao"], 0.0))
    for z in (1.42, 2.28):
        partes.append(cilindro("cinta_escape", (0.98, 1.685, z), 0.085, 0.03, "Z", M["aco"], 18))
    partes.append(tubo("ponta_escape", [(0.98, 1.685, 2.53), (0.98, 1.685, 2.58), (0.990, 1.685, 2.63), (1.025, 1.685, 2.68), (1.075, 1.685, 2.71), (1.12, 1.685, 2.72)], 0.054, M["aco"], 14))

    # ---------------------------------------------- traseira do chassi
    for lado in (1, -1):
        a, b = sorted((lado * (RODA_X - DUPLA - 0.15), lado * (RODA_X + 0.16)))
        partes.append(caixa("parabarro", (a, EIXO_TRAS - TANDEM / 2 - 0.60, 0.16), (b, EIXO_TRAS - TANDEM / 2 - 0.57, 0.92), M["borracha"], 0.0))
        partes.append(caixa("friso_parabarro", (a - 0.004, EIXO_TRAS - TANDEM / 2 - 0.605, 0.155), (b + 0.004, EIXO_TRAS - TANDEM / 2 - 0.565, 0.21), M["aco"], 0.0))
        c0, c1 = sorted((lado * 0.46, lado * 1.14))
        partes.append(caixa("suporte_parabarro", (c0, EIXO_TRAS - TANDEM / 2 - 0.58, 0.90), (c1, EIXO_TRAS - TANDEM / 2 - 0.54, 0.95), M["chassi"], 0.0))
    partes.append(caixa("parachoque_t", (-1.14, Y_FIM - 0.06, 0.52), (1.14, Y_FIM + 0.02, 0.70), M["chassi"], 0.008))
    partes += caixa_lados("pe_parachoque_t", 0.40, 0.48, Y_FIM - 0.02, Y_FIM + 0.08, 0.66, 0.90, M["chassi"], 0.0)
    det.quad_traseiro(-0.42, 0.42, 0.55, 0.67, Y_FIM - 0.064, M["zebrado"])
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.64, lado * 1.02))
        lan.quad_traseiro(x0, x1, 0.53, 0.69, Y_FIM - 0.064, M["lanterna"], espelhar_uv=(lado < 0))
    partes.append(caixa("suporte_placa_t", (-0.21, Y_FIM - 0.03, 0.74), (0.21, Y_FIM - 0.01, 0.89), M["chassi"], 0.0))
    det.quad_traseiro(-0.20, 0.20, 0.75, 0.88, Y_FIM - 0.034, M["placa"])

    partes += caixa_lados("marcador_t", 1.13, 1.150, Y_FIM - 0.045, Y_FIM + 0.005, 0.585, 0.635, M["vermelho"], 0.0)

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    caminhao.rodas(M, RODA_X, DUPLA, 0.27, 0.31, lados=24, tandem=TANDEM)

    # ============================================== caçamba de meia-cana
    fora, dentro = perfil_u(), perfil_u(0.05)
    cm = Malha("calha")
    casca(cm, Y_CAC_T + 0.06, Y_CAC_F, fora, dentro, M["cacamba"], M["gasto"])
    cac = [fechar(cm)]
    cm = Malha("frente_cacamba")
    # frente alta, com a proteção sobre a cabine
    alta_u = [(W_CAC, 3.00)] + fora[1:-1] + [(-W_CAC, 3.00)]
    alta_u = [(x * 1.008, z if z >= Z_OMBRO else z - 0.008) for x, z in alta_u]     # cobre a ponta da calha
    parede(cm, Y_CAC_F - 0.05, Y_CAC_F + 0.01, alta_u, M["cacamba"], M["gasto"])
    cac.append(fechar(cm))
    cac.append(solido_extrudado("protecao", [(Y_CAC_F - 0.02, 2.95), (Y_CAC_F - 0.02, 3.01), (2.42, 3.07), (2.42, 3.03), (Y_CAC_F + 0.10, 2.95)],
                                -W_CAC, W_CAC, M["cacamba"], chanfro=0.0))
    # beirada enrolada e nervuras por cima da proteção
    cac.append(cilindro("beirada_protecao", (0, 2.42, 3.05), 0.028, 2 * W_CAC + 0.016, "X", M["cacamba"], 12))
    for x in (-1.10, -0.55, 0.0, 0.55, 1.10):
        cac.append(solido_extrudado("nervura_protecao", [(Y_CAC_F + 0.02, 3.005), (Y_CAC_F + 0.02, 3.035), (2.40, 3.092), (2.41, 3.060)],
                                    x - 0.025, x + 0.025, M["cacamba"], chanfro=0.0))
    for lado in (1, -1):
        a, b = sorted((lado * (W_CAC - 0.045), lado * (W_CAC - 0.004)))
        # escora da proteção: desce da frente alta até a lateral
        cac.append(solido_extrudado("escora", [(Y_CAC_F - 0.04, Z_BORDA - 0.02), (Y_CAC_F - 0.04, 3.00), (Y_CAC_F - 0.50, Z_BORDA - 0.02)], a, b, M["cacamba"], chanfro=0.0))
        a, b = sorted((lado * (W_CAC - 0.07), lado * (W_CAC + 0.05)))
        cac.append(caixa("borda", (a, Y_CAC_T + 0.06, Z_BORDA - 0.05), (b, Y_CAC_F, Z_BORDA + 0.05), M["cacamba"], 0.018))
        # ganchos da lona, luzes laterais e degraus para subir na carga
        for k in range(9):
            y = -2.90 + 0.50 * k
            a, b = sorted((lado * (W_CAC + 0.04), lado * (W_CAC + 0.072)))
            cac.append(caixa("gancho_lona", (a, y - 0.035, Z_BORDA - 0.022), (b, y + 0.035, Z_BORDA - 0.002), M["aco"], 0.0))
        for y, cor in ((1.38, "ambar"), (-0.65, "ambar"), (-2.66, "vermelho")):
            cac.append(cilindro("luz_borda", (lado * (W_CAC + 0.052), y, Z_BORDA + 0.018), 0.022, 0.016, "X", M[cor], 12))
        for z in (1.46, 1.72, 1.98, 2.20):
            t = max(0.0, (Z_OMBRO - z) / (Z_OMBRO - Z_FUNDO))
            x = W_CAC * math.sqrt(1 - t * t)
            cac.append(tubo("degrau_cacamba", [(lado * (x - 0.02), 1.02, z), (lado * (x + 0.065), 1.02, z), (lado * (x + 0.075), 1.04, z),
                                               (lado * (x + 0.075), 1.32, z), (lado * (x + 0.065), 1.34, z), (lado * (x - 0.02), 1.34, z)], 0.012, M["aco"], 6))
    # nervuras em volta da calha
    for y in (Y_CAC_T + 0.10, -2.15, -1.15, -0.15, 0.80):
        nerv = Malha("nervura")
        por_fora = []
        for i, (x, z) in enumerate(fora):
            # para fora da seção: na reta, para o lado; no fundo, pela normal
            nx, nz = (math.copysign(1, x), 0.0) if z >= Z_OMBRO else (x / W_CAC ** 2, (z - Z_OMBRO) / (Z_OMBRO - Z_FUNDO) ** 2)
            c = math.hypot(nx, nz)
            por_fora.append((x + 0.044 * nx / c, z + 0.044 * nz / c))
        casca(nerv, y - 0.045, y + 0.045, por_fora, fora, M["cacamba"], M["cacamba"])
        cac.append(fechar(nerv))
    # longarinas da caçamba, que assentam no chassi, e o olhal da dobradiça
    cac += caixa_lados("longarina_cacamba", 0.38, 0.50, DOBRADICA.y - 0.10, Y_CAC_F - 0.10, 1.05, 1.24, M["cacamba"], 0.0)
    cac.append(cilindro("eixo_dobradica", DOBRADICA, 0.05, 1.24, "X", M["aco"], 14))
    # trincos que seguram a tampa embaixo
    for x in (-0.46, 0.46):
        cac.append(solido_extrudado("trinco", [(Y_CAC_T + 0.16, 1.13), (Y_CAC_T - 0.07, 1.13), (Y_CAC_T - 0.07, 1.27), (Y_CAC_T - 0.04, 1.27), (Y_CAC_T - 0.04, 1.17), (Y_CAC_T + 0.16, 1.17)],
                                    x - 0.03, x + 0.03, M["aco"], chanfro=0.0))
    ob_cac = unir("cacamba", cac)
    com_origem(ob_cac, DOBRADICA)

    # tampa, pendurada no eixo de cima
    eixo_tampa = Vector((0, Y_CAC_T + 0.02, Z_BORDA + 0.10))
    tm = Malha("chapa_tampa")
    parede(tm, Y_CAC_T - 0.03, Y_CAC_T + 0.03, [(x * 1.02, z) for x, z in fora], M["cacamba"], M["cacamba"])
    tp = [fechar(tm)]
    for z in (1.62, 2.04):
        meia = W_CAC if z > Z_OMBRO else W_CAC * math.sqrt(1 - ((Z_OMBRO - z) / (Z_OMBRO - Z_FUNDO)) ** 2)
        tp.append(caixa("nervura_tampa", (-meia + 0.04, Y_CAC_T - 0.08, z - 0.04), (meia - 0.04, Y_CAC_T - 0.02, z + 0.04), M["cacamba"], 0.0))
    for x in (-0.52, 0.52):
        tp.append(caixa("nervura_v", (x - 0.04, Y_CAC_T - 0.075, 1.36), (x + 0.04, Y_CAC_T - 0.02, Z_BORDA - 0.012), M["cacamba"], 0.0))
    # beirada reforçada, acompanhando o fundo redondo
    tp.append(tubo("aro_tampa", [(x * 0.985, Y_CAC_T - 0.032, z if z >= Z_OMBRO else z + 0.02) for x, z in fora], 0.024, M["cacamba"], 6))
    av = Malha("aviso")
    av.quad_traseiro(-0.47, 0.47, 1.665, 1.995, Y_CAC_T - 0.034, M["aviso"])
    tp.append(av.objeto())
    tp.append(cilindro("eixo_tampa", eixo_tampa, 0.035, 2.44, "X", M["aco"], 14))
    tp += caixa_lados("orelha_tampa", 1.02, 1.10, Y_CAC_T - 0.045, Y_CAC_T + 0.07, Z_BORDA - 0.12, Z_BORDA + 0.15, M["cacamba"], 0.0)
    com_origem(unir("tampa", tp), eixo_tampa, ob_cac, DOBRADICA)

    # o monte de carga: a superfície abaulada e a saia, até o fundo
    base = Vector((0, (Y_CAC_F + Y_CAC_T) / 2, Z_FUNDO + 0.05))
    mm = Malha("monte")
    nx, ny = 12, 18
    rng = np.random.default_rng(3)
    ruido = rng.random((nx + 1, ny + 1)) * 0.07
    xs = np.linspace(-(W_CAC - 0.055), W_CAC - 0.055, nx + 1)
    ys = np.linspace(Y_CAC_T + 0.07, Y_CAC_F - 0.07, ny + 1)

    def alto(i, j):
        u, v = xs[i] / W_CAC, (ys[j] - base.y) / ((Y_CAC_F - Y_CAC_T) / 2)
        borda = i in (0, nx) or j in (0, ny)
        return 2.22 + 0.46 * (1 - u * u) * (1 - v ** 4) + (0 if borda else ruido[i, j])
    for i in range(nx):
        for j in range(ny):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            mm.face([(xs[a], ys[b], alto(a, b)) for a, b in q], M["terra"], [(xs[a] * 0.8, ys[b] * 0.8) for a, b in q])
    com_origem(mm.objeto(60), base, ob_cac, DOBRADICA)
    bpy.data.objects["monte"].name = "carga"

    # ponto onde o pistão prende na caçamba, e o pistão, com um metro
    topo = bpy.data.objects.new("pistao_topo", None)
    bpy.context.scene.collection.objects.link(topo)
    topo.parent = ob_cac
    topo.location = Vector((0, 0.95, 1.14)) - DOBRADICA
    pe = Vector((0, 0.10, 0.86))
    ps = [cilindro("camisa", pe + Vector((0, 0, 0.20)), 0.115, 0.40, "Z", M["chassi"], 18),
          cilindro("estagio", pe + Vector((0, 0, 0.52)), 0.090, 0.30, "Z", M["haste"], 18),
          cilindro("haste", pe + Vector((0, 0, 0.82)), 0.066, 0.36, "Z", M["haste"], 18)]
    com_origem(unir("pistao", ps), pe)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=7.2, alvo_z=1.4)
