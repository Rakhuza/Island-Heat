"""Gera o Hongxing Huashan, o sedã popular da Hongxing.

Sedã chinês de 4 portas e tração traseira dos anos 80, feito sobre um projeto
europeu antigo comprado de segunda mão: três volumes quadrados, estufa alta
com muito vidro e quebra-ventos nas portas da frente, capô e porta-malas
curtos, dois faróis redondos de cada lado em moldura cromada, grade de
barras com a estrela vermelha no meio, para-choques cromados finos com
garras de borracha, piscas âmbar no para-choque, lanternas verticais nas
quinas, frisos cromados, para-barros e calotas cromadas com a estrela.
Estreito e simples; é o carro de entrada da marca. Estilo PS2.

O carro é mais estreito que a bitola da física: as rodas do modelo ficam
mais para dentro e o CarroVisual mantém essa diferença. Usa o pneu do Sabiá.

    blender --background --python ferramentas/blender/carros/gerar_hongxing_huashan.py [-- --previa]
    (ou: python gerar_hongxing_huashan.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/hongxing_huashan.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "hongxing_huashan"
COR_PINTURA = (0.80, 0.76, 0.62)    # creme
RODA_X = 0.75
W = 0.82
Z_CINT = 0.90
Z_TETO = 1.45
YF = 2.10                           # face da frente
YT = -2.12                          # face de trás
CROMO_TEX = (0.78, 0.79, 0.81)
VERMELHO_ESTRELA = (0.78, 0.06, 0.04)
DOURADO = (0.92, 0.74, 0.22)


# ------------------------------------------------------------------ texturas

def estrela(img, cx, cy, raio, cor, giro=0.0):
    """Estrela de cinco pontas cheia, com uma ponta para cima."""
    h, w = img.shape[:2]
    vs = []
    for i in range(10):
        r = raio if i % 2 == 0 else raio * 0.40
        a = -math.pi / 2 + giro + i * math.pi / 5
        vs.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    yy, xx = np.mgrid[0:h, 0:w]
    px, py = xx + 0.5, yy + 0.5
    dentro = np.zeros((h, w), dtype=bool)
    j = len(vs) - 1
    for i in range(len(vs)):
        xi, yi = vs[i]
        xj, yj = vs[j]
        cruza = ((yi > py) != (yj > py)) & (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi)
        dentro ^= cruza
        j = i
    img[dentro] = (*cor, 1.0) if len(cor) == 3 else cor
    return dentro


def tex_farol():
    """Faróis do lado direito: dois redondos numa moldura cromada retangular.
    Visto de frente, o de dentro fica à esquerda da imagem."""
    w, h = 128, 64
    img = nova_img(w, h, CROMO_TEX)
    ret(img, 3, 3, w - 3, h - 3, (0.05, 0.05, 0.055))
    yy, xx = np.mgrid[0:h, 0:w]
    for cx in (33, 95):
        d = np.hypot(xx - cx, yy - 32)
        img[d < 27, :3] = CROMO_TEX
        img[d < 24, :3] = (0.25, 0.25, 0.27)
        lente = d < 22
        base = 0.70 + 0.2 * (1 - yy / h)
        img[lente, 0] = base[lente] * 0.95
        img[lente, 1] = base[lente] * 0.96
        img[lente, 2] = base[lente]
        img[lente & ((np.abs(xx - cx) % 5) == 0), :3] *= 0.82
        brilho = lente & (np.hypot(xx - cx + 6, yy - 25) < 6)
        img[brilho, :3] = 1.0
        img[d < 3, :3] = 0.5
    return img


def tex_grade():
    """Grade de barras horizontais cromadas, com a estrela vermelha no meio."""
    w, h = 256, 64
    img = nova_img(w, h, (0.025, 0.025, 0.03))
    for y in range(6, h - 4, 7):
        ret(img, 3, y, w - 3, y + 3, (0.55, 0.56, 0.58))
    ret(img, 0, 0, w, 3, CROMO_TEX)
    ret(img, 0, h - 3, w, h, CROMO_TEX)
    ret(img, 0, 0, 3, h, CROMO_TEX)
    ret(img, w - 3, 0, w, h, CROMO_TEX)
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 128, yy - 32)
    img[d < 25, :3] = CROMO_TEX
    img[d < 22, :3] = VERMELHO_ESTRELA
    estrela(img, 128, 33, 17, DOURADO)
    return img


def tex_lanterna():
    """Lanterna direita vertical; de cima para baixo: seta, freio e ré."""
    w, h = 64, 96
    img = nova_img(w, h, CROMO_TEX)
    ret(img, 3, 3, w - 3, h - 3, (0.05, 0.05, 0.05))
    ret(img, 6, 6, w - 6, 30, (0.92, 0.45, 0.05))
    ret(img, 6, 33, w - 6, 70, (0.72, 0.04, 0.03))
    ret(img, 6, 73, w - 6, h - 6, (0.82, 0.82, 0.80))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((yy % 6) == 0) & (xx > 5) & (xx < w - 5) & (yy > 5) & (yy < h - 5), :3] *= 0.65
    faixa = (xx > 5) & (xx < 14) & (yy > 5) & (yy < h - 5)
    img[faixa, :3] = np.clip(img[faixa, :3] * 1.25, 0, 1)
    return img


def tex_roda():
    """Roda de aço com calota cromada em cúpula e a estrela vermelha no centro."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    raio_aro = 0.225 / 0.325
    aro = r < raio_aro
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[aro, :3] = (0.30, 0.31, 0.32)
    img[aro & (r > raio_aro - 0.05), :3] = (0.42, 0.43, 0.44)
    calota = r < 0.55
    luz = np.clip(0.95 - 0.35 * r - 0.15 * (yy - c) / c, 0.45, 1.0)
    img[calota, 0] = luz[calota] * 0.86
    img[calota, 1] = luz[calota] * 0.87
    img[calota, 2] = luz[calota] * 0.90
    img[(r > 0.52) & (r < 0.55), :3] = (0.40, 0.40, 0.42)
    img[r < 0.20, :3] = VERMELHO_ESTRELA
    estrela(img, c + 0.5, c + 0.5, 10, DOURADO)
    return img


def tex_pisca():
    w, h = 48, 24
    img = nova_img(w, h, (0.92, 0.46, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(xx % 5) == 0, :3] *= 0.75
    img[(yy < 3) | (yy > h - 4) | (xx < 3) | (xx > w - 4), :3] = CROMO_TEX
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("huashan_farol", tex_farol(), pasta),
        "grade": salvar_png("huashan_grade", tex_grade(), pasta),
        "lanterna": salvar_png("huashan_lanterna", tex_lanterna(), pasta),
        "pisca": salvar_png("huashan_pisca", tex_pisca(), pasta),
        "placa": salvar_png("huashan_placa", tex_placa("IHT-1983"), pasta),
        "nome": salvar_png("huashan_letreiro_hongxing", tex_letreiro("HONGXING"), pasta),
        "modelo": salvar_png("huashan_letreiro", tex_letreiro("HUASHAN"), pasta),
        "roda": salvar_png("huashan_roda", tex_roda(), pasta),
        "pneu": salvar_png("huashan_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("huashan_flanco", tex_flanco("CAICARA 165 SR13"), pasta),
    }
    # Pintura sólida de época (pouco metal, brilho de verniz), cromo vivo.
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.05, aspereza_pintura=0.3)
    M["cromo"] = material("cromado", (0.85, 0.85, 0.87), 1.0, 0.1)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.6, 0.35, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "pisca": material("pisca", (1, 1, 1), 0.1, 0.3, T["pisca"]),
        "ambar": material("pisca_lateral", (0.92, 0.45, 0.05), 0.1, 0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_hongxing", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_huashan", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.5, 0.4, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.03, 0.028, 0.024), 0.0, 0.9),
        "espelho": material("espelho", (0.55, 0.58, 0.62), 1.0, 0.04),
    })

    partes = []

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (-2.06, 0.30), (-2.11, 0.38), (YT, 0.82), (-2.10, 0.875),    # traseira
        (-1.46, Z_CINT),                                            # porta-malas
        (0.62, Z_CINT),                                             # cintura
        (1.60, 0.89), (2.05, 0.865), (2.09, 0.845),                 # capô
        (YF, 0.44), (2.06, 0.31),                                   # frente
    ] + arco_caixa(EIXO_DIANT, 0.42, 0.30, pontos=15, expoente=2.6)
        + [(0.84, 0.24), (-0.82, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.42, 0.30, pontos=15, expoente=2.6))

    def ajuste_inferior(co):
        if co.y > 1.90:
            t = (co.y - 1.90) / 0.20
            co.x *= 1.0 - 0.025 * t * t
        if co.y < -1.92:
            t = (-1.92 - co.y) / 0.20
            co.x *= 1.0 - 0.025 * t * t
        if co.z > 0.70 and abs(co.x) > 0.5:
            co.x *= 1.0 - 0.025 * (co.z - 0.70) / 0.20
        return co

    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.04, segmentos=3, ajuste=ajuste_inferior,
                                tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine alta de 4 portas
    cab = Cabine(Z_CINT, Z_TETO, 0.78, 0.68)
    para_brisa = [(0.62, Z_CINT), (0.16, Z_TETO)]
    vidro_t = [(-1.46, Z_CINT + 0.015), (-1.04, Z_TETO)]
    partes.append(cab.solido([para_brisa[0], para_brisa[1], vidro_t[1], vidro_t[0]],
                             M["pintura"], chanfro=0.04))

    # Vidros: recorte preto com contorno cromado, borracha em cada vidro e
    # friso cromado no para-brisa e no vigia.
    vid = Malha("vidros")
    dlo = [(0.575, 0.93), (0.20, 1.41), (-1.06, 1.41), (-1.42, 0.93)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.014, M["cromo"], 0.011, 0.004)
    # quebra-vento, vidro da porta da frente, vidro da porta de trás
    for jan in ([(0.53, 0.95), (0.37, 1.165), (0.37, 0.95)],
                [(0.33, 0.95), (0.33, 1.20), (0.217, 1.37), (-0.46, 1.37), (-0.46, 0.95)],
                [(-0.54, 0.95), (-0.54, 1.37), (-1.055, 1.37), (-1.38, 0.95)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.008, M["vedacao"], 0.011, 0.007)
    cab.vidro_inclinado(vid, *para_brisa, 0.05, 0.07, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *para_brisa, 0.05, 0.07, 0.024, M["cromo"], True)
    cab.vidro_inclinado(vid, vidro_t[0], vidro_t[1], 0.06, 0.08, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, vidro_t[0], vidro_t[1], 0.06, 0.08, 0.024, M["cromo"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    yf = YF + 0.005
    partes.append(caixa("painel_frontal", (-0.80, 2.06, 0.51), (0.80, YF + 0.002, 0.72), M["plastico"], 0.008))
    det.quad_frontal(-0.40, 0.40, 0.53, 0.70, yf, M["grade"])
    aro_retangular(det, -0.40, 0.40, 0.53, 0.70, YF + 0.002, 0.008, 0.005, M["cromo"])
    # Faróis: moldura cromada e um anel em cada farol redondo, por dentro da
    # máscara dos personalizados (x 0,417-0,783, z 0,527-0,703, até y 2,115).
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.4205, lado * 0.7795))
        far.quad_frontal(x0, x1, 0.5305, 0.6995, yf, M["farol"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.5305, 0.6995, YF + 0.002, 0.009, 0.003, M["cromo"])
        for xc in (0.513, 0.687):
            anel_redondo(det, (lado * xc, yf, 0.615), 0.066, 0.059, 0.005, M["cromo"])
    partes.append(caixa("parachoque_d", (-0.86, 2.07, 0.34), (0.86, 2.17, 0.43), M["cromo"], 0.025))
    partes += caixa_lados("parachoque_d_lat", 0.80, 0.865, 1.90, 2.15, 0.345, 0.425, M["cromo"], 0.02)
    for x in (-0.32, 0.32):
        partes.append(caixa("garra_d", (x - 0.04, 2.13, 0.29), (x + 0.04, 2.20, 0.47), M["borracha"], 0.012))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.52, lado * 0.72))
        partes.append(caixa("pisca_base", (x0, 2.165, 0.36), (x1, 2.175, 0.41), M["plastico"], 0.003))
        det.quad_frontal(x0 + 0.01, x1 - 0.01, 0.365, 0.405, 2.177, M["pisca"])
    partes.append(caixa("suporte_placa", (-0.215, 2.16, 0.20), (0.215, 2.17, 0.335), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.21, 0.325, 2.172, M["placa"])
    partes.append(caixa("avental", (-0.78, 2.00, 0.24), (0.78, 2.09, 0.34), M["chassi"], 0.01))

    # ---------------------------------------------- traseira
    yt = YT - 0.005
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.58, lado * 0.79))
        lan.quad_traseiro(x0, x1, 0.50, 0.80, yt, M["lanterna"], espelhar_uv=(lado < 0))
        # aro cromado, por dentro da máscara das lanternas personalizadas
        # (x 0,577-0,793, z 0,497-0,803, até y -2,136)
        aro_retangular(det, x0 + 0.0015, x1 - 0.0015, 0.5015, 0.7985, YT, 0.009, 0.003, M["cromo"], frente=False)
    partes.append(caixa("friso_traseiro", (-0.56, YT - 0.004, 0.735), (0.56, YT + 0.01, 0.75), M["cromo"], 0.003))
    det.quad_traseiro(-0.27, 0.27, 0.645, 0.715, yt, M["nome"])
    det.quad_traseiro(0.30, 0.54, 0.765, 0.795, yt + 0.004, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.86, -2.19, 0.34), (0.86, -2.09, 0.43), M["cromo"], 0.025))
    partes += caixa_lados("parachoque_t_lat", 0.80, 0.865, -2.17, -1.92, 0.345, 0.425, M["cromo"], 0.02)
    for x in (-0.32, 0.32):
        partes.append(caixa("garra_t", (x - 0.04, -2.22, 0.29), (x + 0.04, -2.15, 0.47), M["borracha"], 0.012))
    det.quad_traseiro(-0.20, 0.20, 0.455, 0.575, yt + 0.002, M["placa"])
    partes.append(cilindro("escapamento", (0.50, -2.12, 0.25), 0.03, 0.16, "Y", M["chassi"], 10))

    # ---------------------------------------------- laterais (4 portas)
    # juntas das portas, do capô e do porta-malas, coladas na lataria
    for y in (0.585, -0.50):
        lataria.friso_lateral(det, [(y, 0.29), (y, Z_CINT - 0.02)], 0.008, M["junta"], desloc=0.002, passos=80)
    lataria.friso_lateral(det, [(-1.33, 0.75), (-1.33, Z_CINT - 0.02)], 0.008, M["junta"],
                          desloc=0.002, passos=30)
    for x in (0.70, -0.70):
        lataria.friso_topo(det, [(x, 0.68), (x, 2.04)], 0.008, M["junta"], passos=12)
        lataria.friso_topo(det, [(x, -1.50), (x, -2.07)], 0.008, M["junta"], passos=6)
    for y in (0.68, -1.50):
        lataria.friso_topo(det, [(-0.70, y), (0.70, y)], 0.008, M["junta"], passos=4)
    # maçanetas cromadas em rebaixos
    for y in (-0.13, -1.10):
        lataria.placa_lateral(det, y - 0.07, y + 0.07, 0.785, 0.825, M["junta"], 0.0015, uv=False)
        partes += lataria.peca_lateral("macaneta", y - 0.055, y + 0.055, 0.795, 0.815, 0.012, M["cromo"], 0.005)
    # tampa do tanque, do lado direito
    lataria.placa_lateral(det, -1.98, -1.85, 0.66, 0.77, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -1.973, -1.857, 0.667, 0.763, M["pintura"], 0.003, uv=False, lados=(1,))
    # frisos cromados colados no flanco: na cintura e embaixo, entre as caixas de roda
    lataria.friso_lateral(det, [(-1.44, 0.875), (0.60, 0.875)], 0.014, M["cromo"], desloc=0.003, passos=40)
    for y0, y1 in ((-2.06, -1.71), (-0.79, 0.84), (1.76, 2.06)):
        lataria.friso_lateral(det, [(y0, 0.48), (y1, 0.48)], 0.02, M["cromo"], desloc=0.004, passos=12)
    partes += caixa_lados("calha", cab.meia_teto - 0.005, cab.meia_teto + 0.018, -1.04, 0.15,
                          Z_TETO - 0.025, Z_TETO - 0.005, M["cromo"], 0.004)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.79, lado * 0.84))
        partes.append(caixa("haste_retrovisor", (x0, 0.52, 0.89), (x1, 0.55, 0.96), M["cromo"], 0.005))
        partes.append(cilindro("retrovisor", (lado * 0.86, 0.535, 0.99), 0.05, 0.04, "Y", M["cromo"], 16))
        partes.append(cilindro("espelho", (lado * 0.86, 0.513, 0.99), 0.042, 0.004, "Y", M["espelho"], 16))
        x0, x1 = sorted((lado * 0.60, lado * 0.80))
        partes.append(caixa("para_barro", (x0, -1.72, 0.12), (x1, -1.705, 0.42), M["borracha"], 0.004))
    lataria.placa_lateral(det, 1.86, 1.94, 0.62, 0.65, M["ambar"], 0.003, uv=False)
    partes.append(cilindro("antena", (-0.76, 1.70, 1.17), 0.004, 0.58, "Z", M["cromo"], 4))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.56, 0.58, yc - 0.45, yc + 0.45, 0.18, 0.76, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.56, 0.78, yc - 0.45, yc + 0.45, 0.70, 0.73, M["chassi"], 0.0)
    for x in (-0.36, 0.08):
        partes.append(caixa("limpador", (x, 0.56, 0.91), (x + 0.40, 0.59, 0.93), M["plastico"], 0.004))
    partes.append(caixa("assoalho", (-0.70, -1.90, 0.20), (0.70, 1.90, 0.235), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.3)
