"""Gera a Kaizen Kumo, a van kei da Kaizen.

Furgãozinho japonês dos anos 90, de cabine avançada: frente curta e
quase reta, para-brisa grande, caixa alta e estreita, porta corrediça
com trilho aparente, janelas em toda a lateral, lanternas verticais nas
quinas da traseira, para-choques pretos e rodas de aço com calotinha.
Lenta, alta e simpática; boa para entregas. Estilo PS2.

O carro é mais estreito que a bitola da física: as rodas do modelo ficam
mais para dentro e o CarroVisual mantém essa diferença. O kit de entregas
(caixa no teto e faixas nas laterais) e o bagageiro são peças de estilo,
na categoria aerofólio.

    blender --background --python ferramentas/blender/carros/gerar_kaizen_kumo.py [-- --previa]
    (ou: python gerar_kaizen_kumo.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/kaizen_kumo.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "kaizen_kumo"
COR_PINTURA = (0.55, 0.72, 0.84)    # azul-claro
RODA_X = 0.66
W = 0.74
Z_CINT = 1.0
Z_TETO = 1.82
YF = 1.80                          # face da frente
YT = -1.67                         # face de trás


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito quadrado, com o pisca âmbar por fora."""
    w, h = 96, 48
    img = nova_img(w, h, (0.05, 0.05, 0.055))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx >= 3) & (xx < 64) & (yy >= 3) & (yy < h - 3)
    base = 0.64 + 0.25 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 6 == 0) | (yy % 6 == 0)), :3] *= 0.82
    d = np.hypot(xx - 33, yy - 24)
    brilho = lente & (d < 16)
    img[brilho, :3] = np.clip(img[brilho, :3] + (1 - d[brilho, None] / 16) * 0.35, 0, 1)
    ret(img, 67, 3, w - 3, h - 3, (0.92, 0.46, 0.05))
    img[(xx > 67) & (yy % 4 == 0), :3] *= 0.75
    return img


def tex_grade():
    w, h = 128, 32
    img = nova_img(w, h, (0.04, 0.04, 0.045))
    for y in range(5, h - 3, 6):
        ret(img, 3, y, w - 3, y + 2, (0.16, 0.16, 0.17))
    ret(img, 54, 6, 74, 26, (0.72, 0.73, 0.75))
    ret(img, 57, 9, 71, 23, (0.06, 0.06, 0.07))
    texto(img, "K", 60, 10, 2, (0.8, 0.8, 0.82))
    return img


def tex_lanterna():
    """Lanterna direita vertical; de cima para baixo: seta, freio, ré."""
    w, h = 40, 128
    img = nova_img(w, h, (0.05, 0.05, 0.05))
    ret(img, 3, 3, w - 3, 34, (0.92, 0.44, 0.05))
    ret(img, 3, 37, w - 3, 96, (0.74, 0.04, 0.03))
    ret(img, 3, 99, w - 3, h - 3, (0.82, 0.82, 0.80))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 6 == 0) & (yy > 2) & (yy < h - 2), :3] *= 0.7
    img[xx < 10, :3] = np.clip(img[xx < 10, :3] * 1.25, 0, 1)
    return img


def tex_roda():
    """Roda de aço branca com calotinha e quatro furos."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    aro = r < 0.225 / 0.325
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[aro, :3] = (0.84, 0.85, 0.84)
    img[aro & (r > 0.62), :3] = (0.70, 0.71, 0.70)
    furos = (r > 0.40) & (r < 0.52) & (np.cos(ang * 4) > 0.8)
    img[furos, :3] = (0.05, 0.05, 0.05)
    img[r < 0.30, :3] = (0.78, 0.79, 0.81)
    img[(r > 0.27) & (r < 0.30), :3] = (0.40, 0.40, 0.42)
    img[(r < 0.27) & (yy < c), :3] = 0.92
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("kumo_farol", tex_farol(), pasta),
        "grade": salvar_png("kumo_grade", tex_grade(), pasta),
        "lanterna": salvar_png("kumo_lanterna", tex_lanterna(), pasta),
        "placa": salvar_png("kumo_placa", tex_placa("IHT-1993"), pasta),
        "nome": salvar_png("kumo_letreiro_kaizen", tex_letreiro("KAIZEN", 4), pasta),
        "modelo": salvar_png("kumo_letreiro", tex_letreiro("KUMO"), pasta),
        "roda": salvar_png("kumo_roda", tex_roda(), pasta),
        "pneu": salvar_png("kumo_pneu", tex_pneu(), pasta),
    }
    M = materiais_basicos(COR_PINTURA)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.3, 0.5, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_kaizen", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_kumo", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.4, 0.45, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
    })

    partes = []

    def afinar(co):
        if co.y > 1.60:
            t = (co.y - 1.60) / 0.21
            co.x *= 1.0 - 0.05 * t * t
        if co.y < -1.50:
            t = (-1.50 - co.y) / 0.17
            co.x *= 1.0 - 0.03 * t * t
        return co

    # ---------------------------------------------- caixa inferior
    perfil = sem_repetidos([
        (-1.61, 0.30), (-1.66, 0.38), (YT, Z_CINT),
        (YF - 0.04, Z_CINT), (YF, 0.94), (YF + 0.01, 0.42), (YF - 0.04, 0.31),
    ] + arco_caixa(EIXO_DIANT, 0.40, 0.30) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.40, 0.30))
    partes.append(solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                   chanfro=0.04, segmentos=2, ajuste=afinar))

    # ---------------------------------------------- caixa alta (cabine e baú)
    cab = Cabine(Z_CINT, Z_TETO, W, W - 0.06)
    pb_baixo, pb_cima = (YF - 0.04, Z_CINT), (1.38, Z_TETO)
    traseira = [(-1.61, Z_TETO), (YT + 0.005, Z_CINT)]
    solido = cab.solido([pb_baixo, pb_cima] + traseira, M["pintura"], chanfro=0.05)
    for v in solido.data.vertices:
        afinar(v.co)
    partes.append(solido)

    vid = Malha("vidros")
    cab.janela_lateral(vid, [(1.70, 1.06), (1.43, 1.74), (-1.56, 1.74), (-1.56, 1.06)],
                       M["plastico"], 0.004)
    for pts in ([(1.62, 1.10), (1.415, 1.70), (0.98, 1.70), (0.98, 1.10)],
                [(0.86, 1.10), (0.86, 1.70), (-0.15, 1.70), (-0.15, 1.10)],
                [(-0.27, 1.10), (-0.27, 1.70), (-1.50, 1.70), (-1.50, 1.10)]):
        cab.janela_lateral(vid, pts, M["vidro"], 0.008)
    cab.vidro_inclinado(vid, pb_baixo, pb_cima, 0.03, 0.05, M["plastico"], 0.004, True)
    cab.vidro_inclinado(vid, pb_baixo, pb_cima, 0.06, 0.09, M["vidro"], 0.008, True)
    cab.vidro_inclinado(vid, (YT + 0.005, Z_CINT), (-1.61, Z_TETO), 0.10, 0.14, M["plastico"], 0.004, False)
    cab.vidro_inclinado(vid, (YT + 0.005, Z_CINT), (-1.61, Z_TETO), 0.14, 0.19, M["vidro"], 0.008, False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    yf = YF + 0.012
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.38, lado * 0.68))
        far.quad_frontal(x0, x1, 0.70, 0.84, yf, M["farol"], espelhar_uv=(lado < 0))
    det.quad_frontal(-0.36, 0.36, 0.72, 0.82, yf, M["grade"])
    det.quad_frontal(-0.22, 0.22, 0.88, 0.935, yf - 0.006, M["nome"])
    partes.append(caixa("parachoque_d", (-0.76, YF - 0.06, 0.30), (0.76, YF + 0.08, 0.48), M["plastico"], 0.03))
    partes.append(caixa("suporte_placa", (-0.215, YF + 0.075, 0.32), (0.215, YF + 0.085, 0.46), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.33, 0.45, YF + 0.087, M["placa"])
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.52, lado * 0.70))
        det.quad_frontal(x0, x1, 0.40, 0.44, YF + 0.082, M["ambar"])
    for x in (-0.30, 0.06):
        partes.append(caixa("limpador", (x, YF - 0.07, 1.03), (x + 0.30, YF - 0.04, 1.05), M["plastico"], 0.004))

    # ---------------------------------------------- traseira
    yl = YT - 0.006
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.58, lado * 0.72))
        lan.quad_traseiro(x0, x1, 0.55, 1.00, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.24, 0.24, 0.86, 0.92, yl, M["nome"])
    det.quad_traseiro(0.28, 0.52, 0.56, 0.60, yl, M["modelo"])
    partes.append(caixa("macaneta_tampa", (-0.10, YT - 0.02, 0.76), (0.10, YT + 0.01, 0.80), M["plastico"], 0.006))
    partes.append(caixa("suporte_placa_t", (-0.215, YT - 0.015, 0.58), (0.215, YT + 0.01, 0.72), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.59, 0.71, YT - 0.017, M["placa"])
    partes.append(caixa("parachoque_t", (-0.76, YT - 0.08, 0.30), (0.76, YT + 0.06, 0.48), M["plastico"], 0.03))
    partes.append(cilindro("escapamento", (0.45, YT + 0.02, 0.26), 0.026, 0.12, "Y", M["chassi"], 8))
    # Vincos da tampa traseira.
    for x in (-0.56, 0.56):
        partes.append(caixa("vinco_tampa", (x - 0.005, YT - 0.006, 0.50), (x + 0.005, YT + 0.01, 1.02), M["chassi"], 0.0))

    # ---------------------------------------------- laterais
    for y in (1.68, 0.92, -0.20):
        partes += caixa_lados("vinco", W - 0.03, W + 0.006, y - 0.005, y + 0.005, 0.30, Z_CINT - 0.01, M["chassi"], 0.0)
    partes += caixa_lados("vinco_base", W - 0.03, W + 0.006, -0.20, 0.92, 0.30, 0.31, M["chassi"], 0.0)
    partes += caixa_lados("trilho", W - 0.01, W + 0.012, -0.92, 0.80, 1.02, 1.045, M["plastico"], 0.004)
    partes += caixa_lados("macaneta", W - 0.02, W + 0.012, 1.02, 1.12, 0.90, 0.925, M["plastico"], 0.004)
    partes += caixa_lados("macaneta_corredica", W - 0.02, W + 0.012, -0.12, -0.04, 0.80, 0.83, M["plastico"], 0.004)
    partes += caixa_lados("friso", W - 0.005, W + 0.012, -0.83, 0.88, 0.50, 0.53, M["plastico"], 0.004)
    partes += caixa_lados("retrovisor_braco", 0.70, 0.84, 1.62, 1.66, 1.03, 1.05, M["plastico"], 0.004)
    partes += caixa_lados("retrovisor", 0.80, 0.86, 1.58, 1.66, 1.03, 1.20, M["plastico"], 0.012)
    partes += caixa_lados("pisca_lat", W - 0.03, W + 0.004, 1.48, 1.56, 0.66, 0.70, M["ambar"], 0.004)
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.54, 0.56, yc - 0.42, yc + 0.42, 0.18, 0.72, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.54, 0.73, yc - 0.42, yc + 0.42, 0.70, 0.73, M["chassi"], 0.0)
    partes += caixa_lados("calha", cab.meia_teto - 0.005, cab.meia_teto + 0.015, -1.55, 1.35,
                          Z_TETO - 0.035, Z_TETO - 0.015, M["plastico"], 0.004)
    partes.append(caixa("chassi", (-0.64, -1.55, 0.20), (0.64, 1.70, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"])


if __name__ == "__main__":
    executar(NOME, construir, comprimento=3.6)
