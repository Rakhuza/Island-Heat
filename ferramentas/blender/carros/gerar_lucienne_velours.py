"""Gera o Lucienne Velours, o sedã médio da Lucienne.

Sedã francês de quatro portas dos anos 90, feito para o conforto: linhas
arredondadas, cintura que sobe em cunha para trás, nariz baixo com faróis
finos e largos e uma grade estreita, para-choques na cor do carro com
faixa cinza de proteção, vidros quase rentes à lataria, lanternas largas
com a marca entre elas e calotas de plástico. Estilo PS2.

O teto solar de vidro e a aba de porta-malas são peças de estilo
(categoria aerofólio). Usa o pneu do Sabiá.

    blender --background --python ferramentas/blender/carros/gerar_lucienne_velours.py [-- --previa]
    (ou: python gerar_lucienne_velours.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/lucienne_velours.glb
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "lucienne_velours"
COR_PINTURA = (0.22, 0.32, 0.42)    # azul-ardósia
RODA_X = 0.78
W = 0.86
Z_TETO = 1.40
YF = 2.21
YT = -2.265
CINZA = (0.30, 0.31, 0.32)


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito fino e largo, com duas parábolas e o pisca na ponta."""
    w, h = 160, 32
    img = nova_img(w, h, (0.06, 0.06, 0.07))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx >= 3) & (xx < 128) & (yy >= 3) & (yy < h - 3)
    base = 0.62 + 0.25 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.94
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    for cx in (34, 92):
        d = np.hypot(xx - cx, (yy - 16) * 1.4)
        refl = lente & (d < 15)
        img[refl, :3] = np.clip(0.5 + 0.45 * (1 - d[refl, None] / 15), 0, 1)
    ret(img, 131, 3, w - 3, h - 3, (0.92, 0.88, 0.80))
    img[(xx > 131) & (yy % 4 == 0), :3] *= 0.8
    return img


def tex_grade():
    w, h = 128, 24
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for y in range(4, h - 3, 4):
        ret(img, 3, y, w - 3, y + 1, (0.18, 0.18, 0.19))
    yy, xx = np.mgrid[0:h, 0:w]
    losango = (np.abs(xx - 63.5) / 9 + np.abs(yy - 11.5) / 10) < 1.0
    img[losango, :3] = (0.80, 0.81, 0.83)
    texto(img, "L", 61, 8, 2, (0.05, 0.05, 0.06))
    return img


def tex_lanterna():
    """Lanterna direita larga; de dentro para fora: ré, freio, seta."""
    w, h = 192, 40
    img = nova_img(w, h, (0.05, 0.04, 0.04))
    ret(img, 3, 3, 40, h - 3, (0.80, 0.80, 0.78))
    ret(img, 43, 3, 150, h - 3, (0.70, 0.04, 0.03))
    ret(img, 153, 3, w - 3, h - 3, (0.90, 0.44, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((xx + yy) % 7 == 0) & (yy > 2) & (yy < h - 2), :3] *= 0.75
    img[(yy > 2) & (yy < 12), :3] = np.clip(img[(yy > 2) & (yy < 12), :3] * 1.2, 0, 1)
    return img


def tex_painel_traseiro():
    w, h = 256, 40
    img = nova_img(w, h, (0.08, 0.02, 0.02))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((xx + yy) % 7 == 0), :3] *= 0.7
    x = (w - largura_texto("LUCIENNE", 3, 2)) // 2
    texto(img, "LUCIENNE", x, 9, 3, (0.80, 0.80, 0.82), 2)
    return img


def tex_roda():
    """Calota de plástico cinza com aletas curvas e o losango no centro."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    aro = r < 0.225 / 0.325
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[aro, :3] = (0.62, 0.63, 0.65)
    aletas = aro & (r > 0.25) & (r < 0.62) & (np.sin(ang * 12 + r * 6) > 0.55)
    img[aletas, :3] = (0.14, 0.14, 0.15)
    img[aro & (r > 0.64), :3] = (0.70, 0.71, 0.73)
    losango = (np.abs(xx - c) + np.abs(yy - c)) < 10
    img[losango, :3] = (0.85, 0.86, 0.88)
    img[r < 0.25, :3] = np.maximum(img[r < 0.25, :3], 0.55)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("velours_farol", tex_farol(), pasta),
        "grade": salvar_png("velours_grade", tex_grade(), pasta),
        "lanterna": salvar_png("velours_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("velours_painel_traseiro", tex_painel_traseiro(), pasta),
        "placa": salvar_png("velours_placa", tex_placa("IHT-1995"), pasta),
        "modelo": salvar_png("velours_letreiro", tex_letreiro("VELOURS"), pasta),
        "roda": salvar_png("velours_roda", tex_roda(), pasta),
        "pneu": salvar_png("velours_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("velours_flanco", tex_flanco("ASFALTEC 175-70 R13"), pasta),
    }
    M = materiais_basicos(COR_PINTURA)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.3, 0.5, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "painel": material("painel_traseiro", (1, 1, 1), 0.2, 0.25, T["painel"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "modelo": material("letreiro_velours", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.2, 0.5, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "faixa": material("faixa_protecao", CINZA, 0.1, 0.7),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    def arredondar(co):
        if co.y > 1.85:
            t = (co.y - 1.85) / 0.37
            co.x *= 1.0 - 0.10 * t * t
        if co.y < -1.95:
            t = (-1.95 - co.y) / 0.32
            co.x *= 1.0 - 0.06 * t * t
        if co.z > 0.60 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.04 * (co.z - 0.60) / 0.30
        if co.z < 0.42 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.025 * (0.42 - co.z) / 0.18
        return co

    # ---------------------------------------------- carroceria inferior (cintura em cunha)
    perfil = sem_repetidos([
        (YT + 0.07, 0.32), (YT + 0.01, 0.42), (YT, 0.80), (YT + 0.05, 0.895),
        (-1.60, 0.905), (0.50, 0.855), (1.40, 0.82), (2.08, 0.72), (2.18, 0.66),
        (YF, 0.50), (YF - 0.05, 0.33),
    ] + arco_caixa(EIXO_DIANT, 0.41, 0.31, pontos=15) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.41, 0.32, pontos=15))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.06, segmentos=3, ajuste=arredondar, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine de 4 portas
    cab = Cabine(0.86, Z_TETO, W * 0.965, W * 0.80)
    pb = [(0.50, 0.855), (-0.05, Z_TETO)]
    vt = [(-1.62, 0.905), (-1.05, Z_TETO + 0.01)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.06))

    # Vidros quase rentes, com borracha fina.
    vid = Malha("vidros")
    dlo = [(0.46, 0.885), (0.0, 1.37), (-1.03, 1.37), (-1.48, 0.925)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.010, M["vedacao"], 0.010, 0.004)
    for jan in ([(0.38, 0.91), (0.02, 1.345), (-0.47, 1.345), (-0.47, 0.905)],
                [(-0.55, 0.91), (-0.55, 1.345), (-1.00, 1.345), (-1.36, 0.94)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.008, M["vedacao"], 0.010, 0.007)
    cab.vidro_inclinado(vid, *pb, 0.035, 0.065, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.035, 0.065, 0.018, M["vedacao"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.06, 0.09, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.06, 0.09, 0.018, M["vedacao"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    # Faróis e grade acompanham o nariz inclinado (antes, retos, ficavam
    # soltos no alto). Com faróis personalizados, os de fábrica saem.
    def frente_y(z, d):
        return YF - (z - 0.50) * (0.03 / 0.16) + d

    def quad_inclinado(malha, x0, x1, z0, z1, d, m, espelhar_uv=False):
        u0, u1 = (0, 1) if espelhar_uv else (1, 0)
        pts = [(x0, frente_y(z0, d), z0), (x1, frente_y(z0, d), z0),
               (x1, frente_y(z1, d), z1), (x0, frente_y(z1, d), z1)]
        malha.face(pts[::-1], m, [(u0, 0), (u1, 0), (u1, 1), (u0, 1)][::-1])

    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.36, lado * 0.78))
        quad_inclinado(far, x0, x1, 0.535, 0.635, 0.005, M["farol"], espelhar_uv=(lado < 0))
    quad_inclinado(det, -0.34, 0.34, 0.545, 0.625, 0.004, M["grade"])
    partes.append(caixa("parachoque_d", (-0.86, 2.10, 0.30), (0.86, 2.27, 0.51), M["pintura"], 0.05))
    partes.append(caixa("faixa_d", (-0.87, 2.20, 0.40), (0.87, 2.275, 0.44), M["faixa"], 0.008))
    partes.append(caixa("tomada_d", (-0.50, 2.24, 0.31), (0.50, 2.272, 0.38), M["chassi"], 0.01))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.58, lado * 0.72))
        partes.append(caixa("neblina", (x0, 2.24, 0.32), (x1, 2.274, 0.37), M["vidro"], 0.008))
    partes.append(caixa("suporte_placa", (-0.215, 2.268, 0.445), (0.215, 2.276, 0.505), M["plastico"], 0.002))
    det.quad_frontal(-0.20, 0.20, 0.448, 0.502, 2.278, M["placa"])

    # ---------------------------------------------- traseira
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.26, lado * 0.82))
        lan.quad_traseiro(x0, x1, 0.64, 0.78, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.26, 0.26, 0.64, 0.78, yl, M["painel"])
    det.quad_traseiro(0.48, 0.78, 0.80, 0.835, yl, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.86, -2.33, 0.30), (0.86, -2.17, 0.56), M["pintura"], 0.05))
    partes.append(caixa("faixa_t", (-0.87, -2.335, 0.47), (0.87, -2.24, 0.51), M["faixa"], 0.008))
    partes.append(caixa("recesso_placa", (-0.22, -2.336, 0.33), (0.22, -2.30, 0.46), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.34, 0.45, -2.338, M["placa"])
    partes.append(cilindro("escapamento", (-0.50, -2.25, 0.25), 0.03, 0.18, "Y", M["chassi"], 8))

    # ---------------------------------------------- laterais
    # juntas das portas, do capô e do porta-malas, coladas na lataria
    for y, z0, z1 in ((0.47, 0.28, 0.83), (-0.51, 0.28, 0.845), (-1.395, 0.74, 0.865)):
        lataria.friso_lateral(det, [(y, z0), (y, z1)], 0.008, M["junta"], desloc=0.002, passos=80)
    for x in (0.66, -0.66):
        lataria.friso_topo(det, [(x, 0.55), (x, 2.14)], 0.008, M["junta"], desloc=0.002, passos=50)
        lataria.friso_topo(det, [(x, -1.66), (x, -2.21)], 0.008, M["junta"], desloc=0.002, passos=30)
    for y in (0.55, -1.66):
        lataria.friso_topo(det, [(-0.66, y), (0.66, y)], 0.008, M["junta"], desloc=0.002, passos=10)
    for y0, y1 in ((-2.20, -1.70), (-0.80, 0.84), (1.75, 2.14)):
        partes += caixa_lados("faixa", W - 0.012, W + 0.014, y0, y1, 0.47, 0.53, M["faixa"], 0.008)
    # maçanetas em rebaixos
    for y in (-0.22, -1.18):
        lataria.placa_lateral(det, y - 0.075, y + 0.075, 0.767, 0.813, M["junta"], 0.0015, uv=False)
        partes += lataria.peca_lateral("macaneta", y - 0.06, y + 0.06, 0.78, 0.80, 0.010, M["plastico"], 0.005)
    partes += caixa_lados("retrovisor", 0.80, 0.97, 0.36, 0.48, 0.90, 1.00, M["pintura"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.815, lado * 0.955))
        det.quad_traseiro(x0, x1, 0.912, 0.988, 0.356, M["cromo"])
    lataria.placa_lateral(det, 1.90, 1.98, 0.60, 0.63, M["vidro"], 0.003, divisoes=(2, 2))
    # tampa do tanque, do lado direito
    lataria.placa_lateral(det, -2.01, -1.88, 0.66, 0.77, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -2.003, -1.887, 0.667, 0.763, M["pintura"], 0.003, uv=False, lados=(1,))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.58, 0.60, yc - 0.40, yc + 0.40, 0.18, 0.70, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.58, 0.80, yc - 0.38, yc + 0.38, 0.69, 0.72, M["chassi"], 0.0)
    for x in (-0.36, 0.10):
        partes.append(caixa("limpador", (x, 0.44, 0.87), (x + 0.42, 0.47, 0.89), M["plastico"], 0.004))
    partes.append(cilindro("antena", (0.55, -1.95, 1.05), 0.004, 0.36, "Z", M["plastico"], 4))
    partes.append(caixa("chassi", (-0.72, -2.05, 0.20), (0.72, 2.05, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"],
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.6)
