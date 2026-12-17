"""Gera o Morikawa Ookami, o sedã de rali da Morikawa.

Sedã japonês de 4 portas do começo dos anos 90, na versão de homologação
para o rali: motor turbo e tração integral. Três volumes firmes, capô com
tomada de ar do intercooler e duas saídas de ar, faróis retangulares largos
com a fenda de grade e o emblema, para-choque na cor do carro com a boca
grande do intercooler e os faróis de neblina, abas alargadas nos
para-lamas, saias, asa alta de dois pés na tampa do porta-malas,
para-barros de rali, escape grosso de uma saída, TURBO 4WD na traseira e
rodas douradas de cinco raios. Sai de fábrica azul-escuro. Estilo PS2.

Usa o pneu largo do Tropeiro. O kit de rali e a pintura de equipe são
peças de estilo, na categoria aerofólio.

    blender --background --python ferramentas/blender/carros/gerar_morikawa_ookami.py [-- --previa]
    (ou: python gerar_morikawa_ookami.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/morikawa_ookami.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
from gerar_hongxing_kunlun import arco_aba  # noqa: E402
from gerar_morikawa_kitsune import emblema  # noqa: E402

NOME = "morikawa_ookami"
COR_PINTURA = (0.06, 0.12, 0.38)    # azul-escuro
DOURADO = (0.80, 0.62, 0.22)
RODA_X = 0.79
LARGURA_PNEU = 0.22
W = 0.85
Z_CINT = 0.84
Z_TETO = 1.36
YF = 2.15                           # face da frente
YT = -2.18                          # face de trás


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito retangular largo: dois refletores e o pisca por fora."""
    w, h = 128, 40
    img = nova_img(w, h, (0.04, 0.04, 0.045))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx >= 3) & (xx < 104) & (yy >= 3) & (yy < h - 3)
    base = 0.66 + 0.25 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 5 == 0) | (yy % 8 == 0)), :3] *= 0.85
    for cx, r in ((30, 17), (74, 14)):
        d = np.hypot(xx - cx, yy - 20)
        b = lente & (d < r)
        img[b, :3] = np.clip(img[b, :3] + (1 - d[b, None] / r) * 0.35, 0, 1)
        img[lente & (np.abs(d - r) < 1.0), :3] *= 0.7
    ret(img, 107, 3, w - 3, h - 3, (0.92, 0.46, 0.05))
    return img


def tex_grade():
    """Fenda de grade em colmeia com o emblema."""
    w, h = 192, 32
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    yy, xx = np.mgrid[0:h, 0:w]
    colmeia = ((xx + (yy // 4 % 2) * 3) % 6 < 2) | (yy % 4 == 0)
    img[colmeia, :3] = (0.12, 0.12, 0.13)
    emblema(img, 96, 16, 14)
    return img


def tex_boca():
    """Boca do intercooler no para-choque: colmeia com a grade do radiador."""
    w, h = 128, 48
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((xx + (yy // 5 % 2) * 4) % 8 < 2) | (yy % 5 == 0), :3] = (0.10, 0.10, 0.11)
    ret(img, 14, 12, w - 14, h - 10, (0.22, 0.23, 0.24))           # intercooler
    img[(xx > 14) & (xx < w - 14) & (yy > 12) & (yy < h - 10) & (xx % 3 == 0), :3] = (0.10, 0.10, 0.11)
    return img


def tex_lanterna():
    """Lanterna direita: freio em cima de ponta a ponta, seta e ré embaixo."""
    w, h = 128, 48
    img = nova_img(w, h, (0.05, 0.05, 0.05))
    ret(img, 3, 3, w - 3, 28, (0.72, 0.04, 0.03))
    ret(img, 3, 31, 60, h - 3, (0.82, 0.82, 0.80))
    ret(img, 63, 31, w - 3, h - 3, (0.92, 0.45, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy < 28) & (((xx + yy) % 9) == 0), :3] *= 0.6
    return img


def tex_painel_traseiro():
    w, h = 192, 40
    img = nova_img(w, h, (0.45, 0.05, 0.04))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 5) == 0, :3] *= 0.75
    x = (w - largura_texto("MORIKAWA", 3, 2)) // 2
    texto(img, "MORIKAWA", x, 10, 3, (0.85, 0.85, 0.87), 2)
    return img


def tex_roda():
    """Roda dourada de cinco raios largos."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    raio_aro = 0.21 / 0.325
    aro = r < raio_aro
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[aro, :3] = (0.04, 0.04, 0.045)                  # fundo escuro entre os raios
    raios = aro & (np.cos(ang * 5) > 0.35)
    img[raios, :3] = DOURADO
    img[aro & (r > raio_aro - 0.07), :3] = (0.88, 0.70, 0.28)
    img[r < 0.26, :3] = DOURADO
    furos = (r > 0.12) & (r < 0.18) & (np.cos(ang * 5 + math.pi) > 0.8)
    img[furos, :3] = (0.10, 0.08, 0.04)
    img[r < 0.08, :3] = (0.70, 0.71, 0.73)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("ookami_farol", tex_farol(), pasta),
        "grade": salvar_png("ookami_grade", tex_grade(), pasta),
        "boca": salvar_png("ookami_boca", tex_boca(), pasta),
        "lanterna": salvar_png("ookami_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("ookami_painel_traseiro", tex_painel_traseiro(), pasta),
        "placa": salvar_png("ookami_placa", tex_placa("IHT-1992"), pasta),
        "modelo": salvar_png("ookami_letreiro", tex_letreiro("OOKAMI"), pasta),
        "turbo": salvar_png("ookami_turbo", tex_letreiro("TURBO 4WD", 4, (0.85, 0.10, 0.06)), pasta),
        "roda": salvar_png("ookami_roda", tex_roda(), pasta),
        "pneu": salvar_png("ookami_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("ookami_flanco", tex_flanco("VALCORSA SPORT 205-60 R15"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.4, aspereza_pintura=0.3)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.3, 0.5, T["grade"]),
        "boca": material("boca_intercooler", (1, 1, 1), 0.3, 0.5, T["boca"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "painel": material("painel_traseiro", (1, 1, 1), 0.2, 0.3, T["painel"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "modelo": material("letreiro_ookami", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "turbo": material("letreiro_turbo", (1, 1, 1), 0.3, 0.4, T["turbo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.6, 0.35, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "neblina": material("neblina", (0.85, 0.86, 0.80), 0.2, 0.15, emissao=0.3),
        "barro": material("para_barro", (0.04, 0.04, 0.045), 0.0, 0.85),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.008, 0.015, 0.05), 0.0, 0.8),
        "espelho": material("espelho", (0.55, 0.58, 0.62), 1.0, 0.04),
    })

    partes = []

    def arredondar(co):
        if co.y > 1.95:
            t = (co.y - 1.95) / 0.20
            co.x *= 1.0 - 0.06 * t * t
        if co.y < -1.98:
            t = (-1.98 - co.y) / 0.20
            co.x *= 1.0 - 0.04 * t * t
        if co.z > 0.62 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.035 * (co.z - 0.62) / 0.22
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (-2.12, 0.30), (-2.17, 0.40), (YT, 0.78), (-2.15, 0.845),     # traseira
        (-1.62, 0.855), (0.52, Z_CINT - 0.02),                        # porta-malas e cintura
        (1.40, 0.785), (2.05, 0.705), (2.12, 0.665),                  # capô
        (YF, 0.50), (2.11, 0.31),                                     # frente
    ] + arco_caixa(EIXO_DIANT, 0.41, 0.31, pontos=15, expoente=2.6) + [(0.86, 0.25), (-0.82, 0.25)]
        + arco_caixa(EIXO_TRAS, 0.41, 0.31, pontos=15, expoente=2.6))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.045, segmentos=3, ajuste=arredondar, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # abas alargadas nos para-lamas, na cor do carro
    for yc in (EIXO_DIANT, EIXO_TRAS):
        aba = arco_aba(yc, 0.41, 0.47, 0.33, pontos=15, expoente=2.6)
        for lado in (1, -1):
            x0, x1 = sorted((lado * (W - 0.04), lado * (W + 0.04)))
            partes.append(solido_extrudado("aba", aba, x0, x1, M["pintura"], chanfro=0.018, segmentos=2))

    # ---------------------------------------------- cabine de 4 portas
    cab = Cabine(0.82, Z_TETO, W * 0.96, W * 0.80)
    pb = [(0.52, 0.82), (-0.02, Z_TETO)]
    vt = [(-1.62, 0.855), (-1.12, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.05))

    # Vidros: recorte preto, borracha em cada vidro, no para-brisa e no vigia.
    vid = Malha("vidros")
    cab.janela_lateral(vid, [(0.47, 0.85), (0.02, 1.33), (-1.10, 1.33), (-1.50, 0.88)],
                       M["plastico"], 0.004)
    for jan in ([(0.40, 0.87), (0.04, 1.305), (-0.45, 1.305), (-0.45, 0.87)],
                [(-0.53, 0.87), (-0.53, 1.305), (-1.07, 1.305), (-1.40, 0.90)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.008, M["vedacao"], 0.011, 0.007)
    cab.vidro_inclinado(vid, *pb, 0.04, 0.06, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.04, 0.06, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.07, 0.09, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.07, 0.09, 0.022, M["vedacao"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.40, lado * 0.80))
        far.quad_frontal(x0, x1, 0.53, 0.63, YF + 0.004, M["farol"], espelhar_uv=(lado < 0))
        # aro preto por dentro da máscara (x 0,397-0,803, z 0,527-0,633, até y 2,164)
        aro_retangular(det, x0 + 0.0005, x1 - 0.0005, 0.5305, 0.6295, YF + 0.004, 0.008, 0.0025, M["plastico"])
    det.quad_frontal(-0.38, 0.38, 0.54, 0.62, YF + 0.003, M["grade"])
    aro_retangular(det, -0.38, 0.38, 0.54, 0.62, YF + 0.003, 0.006, 0.004, M["plastico"])
    partes.append(caixa("parachoque_d", (-0.86, 2.06, 0.27), (0.86, 2.24, 0.51), M["pintura"], 0.05))
    det.quad_frontal(-0.38, 0.38, 0.30, 0.46, 2.243, M["boca"])
    for lado in (1, -1):
        partes.append(cilindro("neblina", (lado * 0.62, 2.232, 0.37), 0.065, 0.02, "Y", M["neblina"], 14))
        partes.append(cilindro("aro_neblina", (lado * 0.62, 2.228, 0.37), 0.075, 0.02, "Y", M["chassi"], 14))
    partes.append(caixa("labio_d", (-0.82, 2.08, 0.235), (0.82, 2.25, 0.27), M["chassi"], 0.01))
    partes.append(caixa("suporte_placa", (-0.215, 2.236, 0.315), (0.215, 2.248, 0.44), M["chassi"], 0.002))
    det.quad_frontal(-0.20, 0.20, 0.32, 0.435, 2.250, M["placa"])        # sobre a boca do intercooler
    # tomada do intercooler e saídas de ar no capô
    tomada = [(1.30, 0.80), (1.36, 0.85), (1.78, 0.80), (1.80, 0.765), (1.30, 0.765)]
    partes.append(solido_extrudado("tomada_capo", tomada, -0.26, 0.26, M["pintura"], chanfro=0.012, segmentos=1))
    partes.append(caixa("boca_tomada", (-0.23, 1.355, 0.80), (0.23, 1.37, 0.84), M["chassi"], 0.004))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.38, lado * 0.62))
        for i in range(4):
            y = 1.55 + i * 0.05
            z = 0.785 - (y - 1.40) * 0.123
            partes.append(caixa("saida_ar", (x0, y, z - 0.005), (x1, y + 0.022, z + 0.008), M["chassi"], 0.002))

    # ---------------------------------------------- traseira: asa alta e TURBO 4WD
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.34, lado * 0.82))
        lan.quad_traseiro(x0, x1, 0.60, 0.74, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.34, 0.34, 0.60, 0.74, yl, M["painel"])
    # moldura preta da faixa traseira; nas lanternas, por dentro da máscara
    # (x 0,337-0,823, z 0,597-0,743, até y -2,195)
    aro_retangular(det, -0.8185, 0.8185, 0.6015, 0.7385, yl, 0.009, 0.0025, M["plastico"], frente=False)
    det.quad_traseiro(0.48, 0.80, 0.765, 0.80, yl, M["modelo"])
    det.quad_traseiro(-0.80, -0.44, 0.765, 0.80, yl, M["turbo"])
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.56, lado * 0.62))
        partes.append(solido_extrudado("pe_asa", [(-1.78, 0.85), (-1.92, 0.85), (-2.05, 1.06), (-1.96, 1.06)],
                                       x0, x1, M["pintura"], chanfro=0.008, segmentos=1))
    partes.append(solido_extrudado("asa", [(-1.92, 1.06), (-1.94, 1.085), (-2.16, 1.10), (-2.19, 1.075), (-2.06, 1.05)],
                                   -0.80, 0.80, M["pintura"], chanfro=0.008, segmentos=1))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.79, lado * 0.81))
        partes.append(caixa("placa_asa", (x0, -2.18, 1.03), (x1, -1.93, 1.11), M["pintura"], 0.004))
    partes.append(caixa("parachoque_t", (-0.86, -2.26, 0.27), (0.86, -2.10, 0.54), M["pintura"], 0.05))
    partes.append(caixa("difusor", (-0.70, -2.27, 0.24), (0.70, -2.12, 0.29), M["chassi"], 0.008))
    partes.append(caixa("recesso_placa", (-0.22, -2.265, 0.33), (0.22, -2.24, 0.46), M["chassi"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.34, 0.45, -2.267, M["placa"])
    partes.append(cilindro("escapamento", (0.58, -2.24, 0.27), 0.05, 0.16, "Y", M["cromo"], 12))

    # ---------------------------------------------- laterais (4 portas)
    # juntas das portas, do capô e do porta-malas, coladas na lataria
    for y in (0.46, -0.49):
        lataria.friso_lateral(det, [(y, 0.36), (y, 0.80)], 0.008, M["junta"], desloc=0.002, passos=40)
    lataria.friso_lateral(det, [(-1.40, 0.81), (-1.40, 0.84)], 0.008, M["junta"], desloc=0.002, passos=4)
    for x in (0.68, -0.68):
        lataria.friso_topo(det, [(x, 0.58), (x, 2.08)], 0.008, M["junta"], passos=16)
        lataria.friso_topo(det, [(x, -1.66), (x, -2.12)], 0.008, M["junta"], passos=6)
    for y in (0.58, -1.66):
        lataria.friso_topo(det, [(-0.68, y), (0.68, y)], 0.008, M["junta"], passos=8)
    # maçanetas embutidas
    for y in (-0.20, -1.16):
        lataria.placa_lateral(det, y - 0.07, y + 0.07, 0.73, 0.77, M["plastico"], 0.0015, uv=False)
        partes += lataria.peca_lateral("macaneta", y - 0.06, y + 0.06, 0.74, 0.76, 0.006, M["plastico"], 0.005)
    # tampa do tanque, do lado direito, atrás da roda de trás
    lataria.placa_lateral(det, -1.98, -1.86, 0.62, 0.72, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -1.973, -1.867, 0.627, 0.713, M["pintura"], 0.003, uv=False, lados=(1,))
    partes += caixa_lados("saia", W - 0.02, W + 0.03, -0.80, 0.84, 0.25, 0.34, M["pintura"], 0.015)
    partes += caixa_lados("retrovisor", 0.80, 0.98, 0.35, 0.46, 0.86, 0.95, M["pintura"], 0.025)
    partes += caixa_lados("espelho", 0.82, 0.96, 0.346, 0.351, 0.872, 0.938, M["espelho"], 0.0)
    lataria.placa_lateral(det, 1.88, 1.96, 0.58, 0.61, M["neblina"], 0.003, uv=False)
    for yc in (EIXO_DIANT, EIXO_TRAS):                # para-barros de rali atrás de cada roda
        partes += caixa_lados("para_barro", 0.66, 0.92, yc - 0.47, yc - 0.455, 0.10, 0.40, M["barro"], 0.004)
        partes += caixa_lados("paralama_int", 0.58, 0.60, yc - 0.41, yc + 0.41, 0.18, 0.70, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.58, W - 0.01, yc - 0.38, yc + 0.38, 0.69, 0.72, M["chassi"], 0.0)
    for x in (-0.38, 0.08):
        partes.append(caixa("limpador", (x, 0.48, 0.83), (x + 0.42, 0.51, 0.85), M["plastico"], 0.004))
    partes.append(cilindro("antena", (0.0, -0.95, 1.40), 0.004, 0.14, "Z", M["plastico"], 4))
    partes.append(caixa("chassi", (-0.72, -1.95, 0.20), (0.72, 1.95, 0.25), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.21,
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.4)
