"""Gera o Montana Capataz, o sedã de frota da Montana Motores.

Sedã de 4 portas e tração traseira dos anos 80, na versão simples que as
frotas compram (polícia, táxi, repartição): três volumes, capô e porta-malas
longos, faróis retangulares largos com a grade entre eles, para-choques
cromados com faixa de borracha, lanternas horizontais que atravessam a
traseira, antena no para-lama e rodas de aço com calotinha. Estilo PS2.

O giroflex com as faixas de polícia e o luminoso de táxi são peças de estilo
(categoria aerofólio, em gerar_aerofolios.py), para o mesmo carro servir às
duas frotas. Usa o pneu do Tropeiro.

    blender --background --python ferramentas/blender/carros/gerar_montana_capataz.py [-- --previa]
    (ou: python gerar_montana_capataz.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/montana_capataz.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import gerar_montana_tropeiro as tropeiro  # noqa: E402

NOME = "montana_capataz"
COR_PINTURA = (0.88, 0.88, 0.86)    # branco de frota
RODA_X = 0.79
LARGURA_PNEU = 0.22
W = 0.89
Z_CINT = 0.86
CROMO_TEX = tropeiro.CROMO_TEX


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito retangular largo, com o pisca âmbar na ponta de fora."""
    w, h = 128, 48
    img = nova_img(w, h, CROMO_TEX)
    ret(img, 3, 3, w - 3, h - 3, (0.05, 0.05, 0.055))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx >= 6) & (xx < 96) & (yy >= 6) & (yy < h - 6)
    base = 0.62 + 0.25 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 7 == 0) | (yy % 7 == 0)), :3] *= 0.8
    d = np.hypot(xx - 52, (yy - 24) * 1.6)
    brilho = lente & (d < 26)
    img[brilho, :3] = np.clip(img[brilho, :3] + (1 - d[brilho, None] / 26) * 0.35, 0, 1)
    ret(img, 99, 6, w - 6, h - 6, (0.92, 0.45, 0.05))
    img[(xx > 99) & (xx < w - 6) & (yy % 5 == 0), :3] *= 0.7
    return img


def tex_grade():
    w, h = 256, 48
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for x in range(6, w - 4, 8):
        ret(img, x, 4, x + 3, h - 4, (0.50, 0.51, 0.53))
    ret(img, 0, 0, w, 3, CROMO_TEX)
    ret(img, 0, h - 3, w, h, CROMO_TEX)
    ret(img, 112, 8, 144, 40, CROMO_TEX)
    ret(img, 115, 11, 141, 37, (0.55, 0.05, 0.04))
    texto(img, "M", 118, 13, 4, (0.9, 0.9, 0.92))
    return img


def tex_lanterna():
    """Lanterna direita horizontal; de dentro para fora: ré, freio, seta."""
    w, h = 256, 48
    img = nova_img(w, h, CROMO_TEX)
    ret(img, 3, 3, w - 3, h - 3, (0.05, 0.05, 0.05))
    ret(img, 6, 6, 56, h - 6, (0.82, 0.82, 0.80))
    ret(img, 60, 6, 196, h - 6, (0.72, 0.04, 0.03))
    ret(img, 200, 6, w - 6, h - 6, (0.92, 0.42, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((xx % 9) == 0) & (yy > 5) & (yy < h - 5), :3] *= 0.6
    img[(yy > 5) & (yy < 14), :3] = np.clip(img[(yy > 5) & (yy < 14), :3] * 1.25, 0, 1)
    return img


def tex_roda():
    """Roda de aço cinza com calotinha cromada (versão de frota)."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    raio_aro = 0.21 / 0.325
    aro = r < raio_aro
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[aro, :3] = (0.34, 0.35, 0.36)
    img[aro & (r > raio_aro - 0.05), :3] = (0.44, 0.45, 0.46)
    furos = (r > 0.40) & (r < 0.52) & (np.cos(ang * 4) > 0.75)
    img[furos, :3] = (0.03, 0.03, 0.03)
    img[r < 0.33, :3] = (0.80, 0.81, 0.83)
    img[(r > 0.30) & (r < 0.33), :3] = (0.40, 0.40, 0.42)
    img[(r < 0.30) & (yy < c), :3] = 0.92
    img[r < 0.08, :3] = (0.55, 0.05, 0.04)
    return img


def tex_letreiro_capataz():
    return tex_letreiro("CAPATAZ 4.1")


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("capataz_farol", tex_farol(), pasta),
        "grade": salvar_png("capataz_grade", tex_grade(), pasta),
        "lanterna": salvar_png("capataz_lanterna", tex_lanterna(), pasta),
        "placa": salvar_png("capataz_placa", tex_placa("IHT-1984"), pasta),
        "nome": salvar_png("capataz_letreiro_montana", tex_letreiro("MONTANA"), pasta),
        "modelo": salvar_png("capataz_letreiro", tex_letreiro_capataz(), pasta),
        "roda": salvar_png("capataz_roda", tex_roda(), pasta),
        "pneu": salvar_png("capataz_pneu", tex_pneu(), pasta),
    }
    M = materiais_basicos(COR_PINTURA)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.6, 0.35, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_montana", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_capataz", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.4, 0.5, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
    })

    partes = []

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (-2.22, 0.30), (-2.27, 0.38), (-2.285, 0.80), (-2.26, 0.855),   # traseira
        (-1.58, Z_CINT),                                               # porta-malas
        (0.48, Z_CINT),                                                # cintura
        (1.50, 0.85), (2.17, 0.82), (2.225, 0.80),                     # capô
        (2.24, 0.42), (2.19, 0.31),                                    # frente
    ] + arco_caixa(EIXO_DIANT, 0.43, 0.30, expoente=3.0)
        + [(0.83, 0.23), (-0.82, 0.23)]
        + arco_caixa(EIXO_TRAS, 0.43, 0.30, expoente=3.0))

    def ajuste_inferior(co):
        if co.y > 2.0:
            t = (co.y - 2.0) / 0.24
            co.x *= 1.0 - 0.03 * t * t
        if co.y < -2.0:
            t = (-2.0 - co.y) / 0.29
            co.x *= 1.0 - 0.03 * t * t
        if co.z > 0.64 and abs(co.x) > 0.5:
            co.x *= 1.0 - 0.03 * (co.z - 0.64) / 0.22
        return co

    partes.append(solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                   chanfro=0.035, segmentos=2, ajuste=ajuste_inferior))

    # ---------------------------------------------- cabine de 4 portas
    cab = Cabine(Z_CINT, 1.36, 0.82, 0.68)
    para_brisa = [(0.50, Z_CINT), (0.02, 1.36)]
    vidro_t = [(-1.58, Z_CINT + 0.015), (-1.10, 1.36)]
    partes.append(cab.solido([para_brisa[0], para_brisa[1], vidro_t[1], vidro_t[0]],
                             M["pintura"], chanfro=0.035))

    vid = Malha("vidros")
    cab.janela_lateral(vid, [(0.45, 0.885), (0.055, 1.325), (-1.08, 1.325), (-1.42, 0.885)],
                       M["plastico"], 0.004)
    cab.janela_lateral(vid, [(0.37, 0.91), (0.075, 1.29), (-0.46, 1.29), (-0.46, 0.91)],
                       M["vidro"], 0.008)
    cab.janela_lateral(vid, [(-0.54, 0.91), (-0.54, 1.29), (-1.05, 1.29), (-1.30, 0.91)],
                       M["vidro"], 0.008)
    cab.vidro_inclinado(vid, *para_brisa, 0.03, 0.05, M["cromo"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.07, 0.09, M["vidro"], 0.008, True)
    cab.vidro_inclinado(vid, vidro_t[0], vidro_t[1], 0.04, 0.06, M["cromo"], 0.004, False)
    cab.vidro_inclinado(vid, vidro_t[0], vidro_t[1], 0.09, 0.11, M["vidro"], 0.008, False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    yf = 2.245
    partes.append(caixa("painel_frontal", (-0.85, 2.20, 0.50), (0.85, 2.24, 0.69), M["plastico"], 0.008))
    det.quad_frontal(-0.42, 0.42, 0.52, 0.67, yf, M["grade"])
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.44, lado * 0.84))
        far.quad_frontal(x0, x1, 0.52, 0.67, yf, M["farol"], espelhar_uv=(lado < 0))
    partes.append(caixa("parachoque_d", (-0.92, 2.22, 0.33), (0.92, 2.32, 0.45), M["cromo"], 0.03))
    partes.append(caixa("borracha_d", (-0.93, 2.31, 0.37), (0.93, 2.33, 0.405), M["borracha"], 0.005))
    partes += caixa_lados("parachoque_d_lat", 0.86, 0.925, 2.00, 2.28, 0.34, 0.44, M["cromo"], 0.02)
    partes.append(caixa("suporte_placa", (-0.215, 2.325, 0.20), (0.215, 2.335, 0.335), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.21, 0.325, 2.337, M["placa"])
    partes.append(caixa("avental", (-0.84, 2.16, 0.24), (0.84, 2.24, 0.33), M["chassi"], 0.01))

    # ---------------------------------------------- traseira
    yt = -2.29
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.22, lado * 0.85))
        lan.quad_traseiro(x0, x1, 0.60, 0.73, yt, M["lanterna"], espelhar_uv=(lado < 0))
    partes.append(caixa("painel_traseiro", (-0.86, -2.287, 0.585), (0.86, -2.275, 0.745), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.625, 0.705, yt - 0.001, M["nome"])
    det.quad_traseiro(0.42, 0.80, 0.765, 0.80, yt + 0.004, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.92, -2.37, 0.33), (0.92, -2.27, 0.45), M["cromo"], 0.03))
    partes.append(caixa("borracha_t", (-0.93, -2.38, 0.37), (0.93, -2.36, 0.405), M["borracha"], 0.005))
    partes += caixa_lados("parachoque_t_lat", 0.86, 0.925, -2.33, -2.04, 0.34, 0.44, M["cromo"], 0.02)
    det.quad_traseiro(-0.20, 0.20, 0.455, 0.575, yt + 0.002, M["placa"])
    partes.append(cilindro("escapamento", (0.55, -2.26, 0.24), 0.034, 0.16, "Y", M["chassi"], 10))

    # ---------------------------------------------- laterais (4 portas)
    for y in (0.47, -0.50):
        partes += caixa_lados("vinco", W - 0.03, W + 0.008, y - 0.006, y + 0.006, 0.27, Z_CINT - 0.01, M["chassi"], 0.0)
    partes += caixa_lados("vinco_t", W - 0.03, W + 0.008, -1.38, -1.368, 0.72, Z_CINT - 0.01, M["chassi"], 0.0)
    for y in (-0.20, -1.17):
        partes += caixa_lados("macaneta", W - 0.02, W + 0.012, y - 0.06, y + 0.06, 0.765, 0.785, M["cromo"], 0.005)
    for y0, y1 in ((-2.22, -1.72), (-0.79, 0.84), (1.77, 2.18)):   # entre as caixas de roda
        partes += caixa_lados("friso", W - 0.01, W + 0.016, y0, y1, 0.50, 0.535, M["borracha"], 0.006)
    partes += caixa_lados("friso_soleira", W - 0.02, W + 0.01, -0.80, 0.84, 0.235, 0.26, M["cromo"], 0.005)
    partes += caixa_lados("calha", cab.meia_teto - 0.005, cab.meia_teto + 0.018, -1.08, 0.05,
                          1.325, 1.345, M["cromo"], 0.004)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.80, lado * 0.95))
        partes.append(caixa("retrovisor", (x0, 0.33, 0.90), (x1, 0.43, 0.98), M["plastico"], 0.015))
    partes.append(cilindro("antena", (0.80, 1.60, 1.15), 0.004, 0.62, "Z", M["cromo"], 4))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.46, yc + 0.46, 0.18, 0.78, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.82, yc - 0.46, yc + 0.46, 0.71, 0.74, M["chassi"], 0.0)
    for x in (-0.38, 0.10):
        partes.append(caixa("limpador", (x, 0.44, 0.87), (x + 0.44, 0.47, 0.89), M["plastico"], 0.004))
    partes.append(caixa("assoalho", (-0.74, -2.0, 0.20), (0.74, 2.0, 0.235), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.21)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.6)
