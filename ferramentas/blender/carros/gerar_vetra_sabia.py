"""Gera o Vetra Sabiá, o carro inicial do Island Heat.

Hatch quadrado de 2 portas inspirado nos populares brasileiros dos anos 80/90,
no estilo dos jogos de PS2.

    blender --background --python ferramentas/blender/carros/gerar_vetra_sabia.py [-- --previa]
    (ou: python gerar_vetra_sabia.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/vetra_sabia.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "vetra_sabia"
COR_PINTURA = (0.85, 0.32, 0.10)
RODA_X = 0.79          # centro da roda (a física usa 0,82; o jogo compensa)
MEIA_LARGURA = 0.85


# ------------------------------------------------------------------ texturas

def tex_farol():
    w, h = 128, 64
    img = nova_img(w, h, (0.55, 0.56, 0.58))
    ret(img, 4, 4, w - 4, h - 4, (0.08, 0.08, 0.09))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx >= 7) & (xx < w - 7) & (yy >= 7) & (yy < h - 7)
    base = 0.62 + 0.25 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente] * 1.0
    prisma = lente & ((xx % 8 == 0) | (yy % 8 == 0))
    img[prisma, :3] *= 0.75
    for cx in (36, 92):
        d = np.hypot(xx - cx, (yy - 32) * 1.2)
        brilho = lente & (d < 18)
        img[brilho, :3] = np.clip(img[brilho, :3] + (1 - d[brilho, None] / 18) * 0.35, 0, 1)
    return img


def tex_grade():
    w, h = 256, 64
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for y in range(8, h - 6, 9):
        ret(img, 4, y, w - 4, y + 4, (0.13, 0.13, 0.14))
        ret(img, 4, y, w - 4, y + 1, (0.22, 0.22, 0.23))
    ret(img, 104, 14, 152, 50, (0.6, 0.61, 0.63))
    ret(img, 107, 17, 149, 47, (0.05, 0.05, 0.06))
    for i in range(18):
        x = 112 + i
        ret(img, x, 21 + i * 1.2, x + 3, 25 + i * 1.2, (0.75, 0.76, 0.78))
        x2 = 144 - i - 3
        ret(img, x2, 21 + i * 1.2, x2 + 3, 25 + i * 1.2, (0.75, 0.76, 0.78))
    ret(img, 0, 0, w, 3, (0.4, 0.4, 0.42))
    ret(img, 0, h - 3, w, h, (0.4, 0.4, 0.42))
    return img


def tex_lanterna():
    """Lanterna direita; da esquerda (dentro) para a direita: ré, freio, seta."""
    w, h = 128, 64
    img = nova_img(w, h, (0.05, 0.05, 0.05))
    ret(img, 3, 3, 40, h - 3, (0.80, 0.80, 0.78))
    ret(img, 42, 3, 98, h - 3, (0.75, 0.05, 0.04))
    ret(img, 100, 3, w - 3, h - 3, (0.95, 0.45, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    sulco = ((yy % 6) == 0) & (xx > 3) & (xx < w - 3)
    img[sulco, :3] *= 0.6
    brilho = yy < 14
    img[brilho, :3] = np.clip(img[brilho, :3] * 1.2, 0, 1)
    return img


def tex_seta_dianteira():
    w, h = 32, 16
    img = nova_img(w, h, (0.95, 0.55, 0.1))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(xx % 4) == 0, :3] *= 0.75
    ret(img, 0, 0, w, 1, (0.1, 0.1, 0.1))
    ret(img, 0, h - 1, w, h, (0.1, 0.1, 0.1))
    return img


def tex_roda():
    """Roda de aço com calota central."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    img[r < 1.0, :3] = (0.07, 0.07, 0.07)
    img[r < 0.97, :3] = (0.42, 0.43, 0.45)
    img[(r > 0.90) & (r < 0.97), :3] = (0.55, 0.56, 0.58)
    img[(r > 0.80) & (r < 0.84), :3] = (0.25, 0.25, 0.27)
    furos = (r > 0.58) & (r < 0.74) & (np.cos(ang * 8) > 0.55)
    img[furos, :3] = (0.03, 0.03, 0.03)
    img[r < 0.46, :3] = (0.70, 0.71, 0.73)
    img[(r > 0.42) & (r < 0.46), :3] = (0.35, 0.35, 0.37)
    luz = (r < 0.42) & (yy < c)
    img[luz, :3] = np.clip(img[luz, :3] + 0.12, 0, 1)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        px, py = c + math.cos(a) * 0.30 * c, c + math.sin(a) * 0.30 * c
        img[np.hypot(xx - px, yy - py) < 3.2, :3] = (0.2, 0.2, 0.22)
    img[r < 0.18, :3] = (0.12, 0.12, 0.13)
    for i in range(7):
        img[int(c - 5 + i), int(c - 6 + i * 0.8):int(c - 4 + i * 0.8), :3] = 0.85
        img[int(c - 5 + i), int(c + 4 - i * 0.8):int(c + 6 - i * 0.8), :3] = 0.85
    return img


def tex_letreiro_sabia():
    img = tex_letreiro("SABIA 1.6")
    acento_agudo(img, 4, 4)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("vetra_farol", tex_farol(), pasta),
        "grade": salvar_png("vetra_grade", tex_grade(), pasta),
        "lanterna": salvar_png("vetra_lanterna", tex_lanterna(), pasta),
        "seta": salvar_png("vetra_seta", tex_seta_dianteira(), pasta),
        "placa": salvar_png("vetra_placa", tex_placa("IHT-1987"), pasta),
        "nome": salvar_png("vetra_letreiro_vetra", tex_letreiro("VETRA"), pasta),
        "modelo": salvar_png("vetra_letreiro_sabia", tex_letreiro_sabia(), pasta),
        "roda": salvar_png("vetra_roda", tex_roda(), pasta),
        "pneu": salvar_png("vetra_pneu", tex_pneu(), pasta),
    }
    M = materiais_basicos(COR_PINTURA)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.3, 0.5, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "seta": material("seta", (1, 1, 1), 0.1, 0.2, T["seta"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_vetra", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_sabia", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.7, 0.35, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
    })

    partes = []
    W = MEIA_LARGURA

    # ---------------------------------------------- carroceria inferior
    # Contorno: traseira subindo, linha de cintura e capô para a frente,
    # e de volta por baixo, de +Y para -Y, passando pelas caixas de roda.
    perfil = sem_repetidos([
        (-1.93, 0.30), (-1.975, 0.38), (-1.985, 0.86), (-1.955, 0.925),
        (0.80, 0.925), (1.30, 0.895), (1.96, 0.80), (2.02, 0.775),
        (2.035, 0.38), (1.99, 0.29),
    ] + arco_caixa(EIXO_DIANT, 0.42, 0.29) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.42, 0.30))

    def ajuste_inferior(co):
        if co.y > 1.78:                       # cantos da frente chanfrados em planta
            t = (co.y - 1.78) / 0.26
            co.x *= 1.0 - 0.07 * t * t
        if co.y < -1.75:
            t = (-1.75 - co.y) / 0.24
            co.x *= 1.0 - 0.04 * t * t
        if co.z > 0.62 and abs(co.x) > 0.5:   # flanco levemente para dentro
            co.x *= 1.0 - 0.035 * (co.z - 0.62) / 0.31
        return co

    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.035, segmentos=2, ajuste=ajuste_inferior)
    partes.append(inferior)

    # ---------------------------------------------- cabine
    cab = Cabine(0.915, 1.37, 0.80, 0.68)
    partes.append(cab.solido([(0.80, 0.915), (0.20, 1.37), (-1.55, 1.37), (-1.935, 0.925)],
                             M["pintura"]))

    vid = Malha("vidros")
    cab.janela_lateral(vid, [(0.79, 0.935), (0.245, 1.33), (-1.08, 1.33), (-1.42, 0.935)],
                       M["plastico"], 0.004)
    cab.janela_lateral(vid, [(0.70, 0.965), (0.255, 1.295), (-0.27, 1.295), (-0.27, 0.965)],
                       M["vidro"], 0.008)
    cab.janela_lateral(vid, [(-0.40, 0.965), (-0.40, 1.295), (-1.03, 1.295), (-1.30, 0.965)],
                       M["vidro"], 0.008)
    cab.vidro_inclinado(vid, (0.80, 0.915), (0.20, 1.37), 0.03, 0.05, M["plastico"], 0.004, True)
    cab.vidro_inclinado(vid, (0.80, 0.915), (0.20, 1.37), 0.07, 0.10, M["vidro"], 0.008, True)
    cab.vidro_inclinado(vid, (-1.935, 0.925), (-1.55, 1.37), 0.04, 0.06, M["plastico"], 0.004, False)
    cab.vidro_inclinado(vid, (-1.935, 0.925), (-1.55, 1.37), 0.10, 0.14, M["vidro"], 0.008, False)
    partes.append(vid.objeto())

    # ---------------------------------------------- frente
    det = Malha("detalhes")
    yf = 2.042
    partes.append(caixa("painel_frontal", (-0.78, 2.005, 0.53), (0.78, 2.035, 0.745), M["plastico"], 0.008))
    det.quad_frontal(-0.38, 0.38, 0.555, 0.725, yf - 0.005, M["grade"])

    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.41, lado * 0.765))
        far.quad_frontal(x0, x1, 0.55, 0.73, yf, M["farol"])

    partes.append(caixa("parachoque_d", (-0.875, 1.97, 0.23), (0.875, 2.09, 0.46), M["plastico"], 0.03))
    partes += caixa_lados("parachoque_d_lat", 0.84, 0.895, 1.72, 2.06, 0.24, 0.45, M["plastico"], 0.015)
    for lado in (1, -1):
        xs0, xs1 = sorted((lado * 0.55, lado * 0.78))
        det.quad_frontal(xs0, xs1, 0.36, 0.42, 2.092, M["seta"])
    for x0, x1 in ((-0.88, -0.23), (0.23, 0.88)):
        partes.append(caixa("friso_d", (x0, 2.085, 0.30), (x1, 2.10, 0.325), M["borracha"], 0.004))
    partes.append(caixa("suporte_placa", (-0.215, 2.085, 0.265), (0.215, 2.095, 0.415), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.275, 0.405, 2.097, M["placa"])

    # ---------------------------------------------- traseira
    yt = -1.995
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.42, lado * 0.80))
        lan.quad_traseiro(x0, x1, 0.56, 0.79, yt, M["lanterna"], espelhar_uv=(lado < 0))
    partes.append(caixa("moldura_lanternas", (-0.815, -1.99, 0.545), (0.815, -1.975, 0.805), M["plastico"], 0.005))
    det.quad_traseiro(-0.20, 0.20, 0.585, 0.715, yt, M["placa"])
    det.quad_traseiro(-0.19, 0.19, 0.735, 0.79, yt, M["nome"])
    det.quad_traseiro(-0.80, -0.50, 0.835, 0.875, yt + 0.01, M["modelo"])

    partes.append(caixa("parachoque_t", (-0.875, -2.07, 0.23), (0.875, -1.95, 0.45), M["plastico"], 0.03))
    partes += caixa_lados("parachoque_t_lat", 0.84, 0.895, -2.04, -1.70, 0.24, 0.44, M["plastico"], 0.015)
    partes.append(caixa("friso_t", (-0.88, -2.08, 0.33), (0.88, -2.065, 0.355), M["borracha"], 0.004))
    partes.append(cilindro("escapamento", (-0.52, -2.04, 0.21), 0.032, 0.22, "Y", M["chassi"], 8))

    # ---------------------------------------------- laterais
    partes += caixa_lados("friso_lat", W - 0.01, W + 0.018, -0.84, 0.89, 0.47, 0.535, M["borracha"], 0.008)
    for y in (0.86, -0.32):                   # vãos da porta, colados na lataria
        vinco_na_lataria(det, inferior, y, 0.30, 0.92, M["chassi"])
    # apara-barros de borracha atrás das quatro rodas, na borda traseira de cada caixa de roda
    for yc in (EIXO_DIANT, EIXO_TRAS):
        y = yc - 0.42 + 0.02
        partes += caixa_lados("apara_barro", 0.67, 0.86, y - 0.006, y + 0.006, 0.12, 0.32, M["borracha"], 0.003)
    partes += caixa_lados("macaneta", W - 0.02, W + 0.018, -0.26, -0.12, 0.80, 0.83, M["plastico"], 0.006)
    partes += caixa_lados("retrovisor", 0.78, 0.97, 0.56, 0.68, 0.96, 1.06, M["plastico"], 0.015)
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.45, yc + 0.45, 0.18, 0.80, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.80, yc - 0.45, yc + 0.45, 0.71, 0.74, M["chassi"], 0.0)
    partes += caixa_lados("calha", cab.meia_teto - 0.005, cab.meia_teto + 0.02, -1.50, 0.17,
                          cab.z_teto - 0.035, cab.z_teto - 0.01, M["plastico"], 0.004)
    # tampa do tanque (lado direito), colada na lataria: contorno escuro e a tampa pintada
    tanque = Malha("tanque")
    painel_na_lataria(tanque, inferior, -1.715, -1.565, 0.735, 0.865, M["chassi"], 0.003, 2, 3, lados=(1,))
    painel_na_lataria(tanque, inferior, -1.71, -1.57, 0.74, 0.86, M["pintura"], 0.006, 2, 3, lados=(1,))
    partes.append(tanque.objeto())
    for x in (-0.32, 0.18):
        partes.append(caixa("limpador", (x, 0.72, 0.93), (x + 0.42, 0.75, 0.95), M["plastico"], 0.004))
    partes.append(caixa("assoalho", (-0.80, -1.90, 0.20), (0.80, 1.95, 0.24), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"])


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.2)
