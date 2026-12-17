"""Gera o Halvorsen Rattler, o muscle car fastback da Halvorsen.

Fastback americano de duas portas do fim dos anos 60, de V8 grande: capô
comprido com tomada de ar, frente com grade preta de ponta a ponta e um
farol redondo grande em cada canto, para-choques cromados finos, teto que
desce inteiro até a traseira curta com aba integrada (ducktail), tomada
de ar falsa no paralama traseiro, painel traseiro preto com três
lanternas verticais de cada lado e rodas de cinco raios polidos com pneus
largos de friso vermelho. Estilo PS2.

As faixas de corrida e o kit de arrancada (blower no capô) são peças de
estilo (categoria aerofólio). Usa o pneu do Tropeiro.

    blender --background --python ferramentas/blender/carros/gerar_halvorsen_rattler.py [-- --previa]
    (ou: python gerar_halvorsen_rattler.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/halvorsen_rattler.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "halvorsen_rattler"
COR_PINTURA = (0.70, 0.17, 0.02)    # laranja queimado
RODA_X = 0.77
LARGURA_PNEU = 0.22
W = 0.89
Z_TETO = 1.24
YF = 2.28
YT = -2.24


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito: um redondo grande com aro cromado, no fundo preto da grade."""
    w, h = 96, 72
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 6 < 2), :3] = (0.10, 0.10, 0.11)
    d = np.hypot(xx - 50, yy - 35.5)
    img[d < 30] = (0.84, 0.85, 0.87, 1)
    lente = d < 26
    base = 0.62 + 0.28 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 6 == 0) | (yy % 6 == 0)), :3] *= 0.85
    refl = lente & (d < 13)
    img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 13) * 0.3, 0, 1)
    return img


def tex_grade():
    """Grade preta de ponta a ponta, filetes horizontais e o emblema da cobra."""
    w, h = 256, 48
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for y in range(3, h - 2, 6):
        ret(img, 2, y, w - 2, y + 2, (0.10, 0.10, 0.11))
    ret(img, 0, 0, w, 2, (0.84, 0.85, 0.87))
    ret(img, 0, h - 2, w, h, (0.84, 0.85, 0.87))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot((xx - 127.5) * 0.8, yy - 23.5)
    img[d < 16] = (0.84, 0.85, 0.87, 1)
    img[d < 13] = (0.70, 0.08, 0.05, 1)
    # "S" da cobra, em três traços
    for x0, y0, x1, y1 in ((120, 14, 136, 17), (120, 17, 124, 23), (120, 22, 136, 25),
                           (132, 25, 136, 31), (120, 30, 136, 33)):
        ret(img, x0, y0, x1, y1, (0.92, 0.88, 0.70))
    return img


def tex_lanterna():
    """Lanterna direita: três lentes verticais com moldura cromada."""
    w, h = 192, 48
    img = nova_img(w, h, (0.84, 0.85, 0.87))
    for i in range(3):
        x0 = 6 + i * 62
        ret(img, x0, 4, x0 + 56, h - 4, (0.60, 0.04, 0.04))
        ret(img, x0 + 2, 6, x0 + 54, h - 6, (0.66, 0.06, 0.05))
        for x in range(x0 + 6, x0 + 54, 6):
            ret(img, x, 6, x + 1, h - 6, (0.45, 0.03, 0.03))
    ret(img, 6, 30, 62, h - 4, (0.82, 0.82, 0.80))
    return img


def tex_painel_traseiro():
    w, h = 128, 48
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    ret(img, 0, 0, w, 2, (0.84, 0.85, 0.87))
    ret(img, 0, h - 2, w, h, (0.84, 0.85, 0.87))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 63.5, yy - 23.5)
    img[d < 15] = (0.84, 0.85, 0.87, 1)
    img[d < 12] = (0.70, 0.08, 0.05, 1)
    img[(d < 12) & (np.abs(yy - 23.5) < 1.5)] = (0.84, 0.85, 0.87, 1)
    return img


def tex_roda():
    """Roda de cinco raios polidos, aba cromada e pneu de letras brancas."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    raio_aro = 0.21 / 0.325
    aro = r < raio_aro
    img[aro, :3] = (0.10, 0.10, 0.11)
    raio = aro & (r > 0.18) & (np.cos((ang + math.pi / 2) * 5) > 0.35)
    img[raio, :3] = (0.82, 0.83, 0.85)
    img[aro & (r > raio_aro - 0.09), :3] = (0.88, 0.89, 0.91)
    img[r < 0.18, :3] = (0.82, 0.83, 0.85)
    img[r < 0.09, :3] = (0.70, 0.08, 0.05)
    letras = (r > 0.80) & (r < 0.88) & (np.sin(ang * 40) > 0.3) & (np.abs(np.sin(ang)) > 0.5)
    img[letras, :3] = (0.85, 0.85, 0.82)
    return img


def tex_faixa_vermelha():
    """Flanco com o friso vermelho fino dos pneus esportivos do fim dos anos 60."""
    n, h = 1024, 32
    img = nova_img(n, h, (0.045, 0.045, 0.047))
    ret(img, 0, 13, n, 18, (0.62, 0.06, 0.05))
    ret(img, 0, 3, n, 4, (0.07, 0.07, 0.072))
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("rattler_farol", tex_farol(), pasta),
        "grade": salvar_png("rattler_grade", tex_grade(), pasta),
        "lanterna": salvar_png("rattler_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("rattler_painel_traseiro", tex_painel_traseiro(), pasta),
        "placa": salvar_png("rattler_placa", tex_placa("IHT-1969"), pasta),
        "modelo": salvar_png("rattler_letreiro", tex_letreiro("RATTLER 428"), pasta),
        "marca": salvar_png("rattler_marca", tex_letreiro("HALVORSEN"), pasta),
        "roda": salvar_png("rattler_roda", tex_roda(), pasta),
        "pneu": salvar_png("rattler_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("rattler_flanco", tex_faixa_vermelha(), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.30, aspereza_pintura=0.30)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.4, 0.3, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.3, 0.15, T["lanterna"], emissao=0.25),
        "painel": material("painel_traseiro", (1, 1, 1), 0.4, 0.3, T["painel"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "modelo": material("letreiro_rattler", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "marca": material("letreiro_halvorsen", (1, 1, 1), 1.0, 0.2, T["marca"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.8, 0.2, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    def cintura(co):
        """Pontas afinadas em planta e flanco que fecha um pouco no alto."""
        if co.y > 2.00:
            t = min(1.0, (co.y - 2.00) / 0.28)
            co.x *= 1.0 - 0.035 * t * t
        if co.y < -2.00:
            t = min(1.0, (-2.00 - co.y) / 0.24)
            co.x *= 1.0 - 0.03 * t * t
        if co.z > 0.66 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.035 * (co.z - 0.66) / 0.24
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.05, 0.30), (YT, 0.42), (YT, 0.86), (YT + 0.02, 0.91), (YT + 0.10, 0.90),
        (-1.76, 0.89), (0.42, 0.86), (1.50, 0.835), (2.20, 0.80), (YF + 0.02, 0.785),
        (YF + 0.03, 0.755), (YF, 0.73), (YF, 0.44), (YF - 0.04, 0.30),
    ] + arco_caixa(EIXO_DIANT, 0.44, 0.30, pontos=15, expoente=2.8) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.44, 0.30, pontos=15, expoente=2.8))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.04, segmentos=3, ajuste=cintura, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine fastback
    cab = Cabine(0.86, Z_TETO, W * 0.955, W * 0.79)
    pb = [(0.42, 0.86), (-0.10, Z_TETO)]
    vt = [(-1.76, 0.89), (-0.70, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.04))

    vid = Malha("vidros")
    # Vidros com moldura cromada saliente; friso cromado no para-brisa e no
    # vidro traseiro.
    for moldura, vidro in (([(0.36, 0.885), (-0.08, 1.215), (-0.62, 1.215), (-0.62, 0.885)],
                            [(0.30, 0.90), (-0.07, 1.20), (-0.60, 1.20), (-0.60, 0.90)]),
                           ([(-0.68, 0.895), (-0.68, 1.215), (-0.78, 1.215), (-1.30, 0.93)],
                            [(-0.70, 0.91), (-0.70, 1.20), (-0.78, 1.20), (-1.20, 0.95)])):
        cab.janela_lateral(vid, moldura, M["cromo"], 0.004)
        cabine_moldura_lateral(cab, vid, moldura, 0.012, M["cromo"], 0.011, 0.004)
        cab.janela_lateral(vid, vidro, M["vidro"], 0.007)
    cab.vidro_inclinado(vid, *pb, 0.045, 0.07, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.045, 0.07, 0.024, M["cromo"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.12, 0.22, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.12, 0.22, 0.024, M["cromo"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.58, lado * 0.82))
        far.quad_frontal(x0, x1, 0.52, 0.70, YF + 0.003, M["farol"], espelhar_uv=(lado < 0))
        # aro cromado em relevo, alinhado com o da textura e por dentro da
        # máscara dos faróis personalizados (até y 2,293)
        anel_redondo(det, (lado * 0.695, YF, 0.611), 0.077, 0.065, 0.011, M["cromo"])
    det.quad_frontal(-0.58, 0.58, 0.52, 0.70, YF + 0.002, M["grade"])
    partes.append(caixa("parachoque_d", (-0.88, 2.22, 0.39), (0.88, 2.36, 0.47), M["cromo"], 0.026))
    partes.append(caixa("avental", (-0.82, 2.12, 0.24), (0.82, 2.28, 0.40), M["pintura"], 0.03))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.50, lado * 0.72))
        det.quad_frontal(x0, x1, 0.30, 0.36, 2.282, M["ambar"])
    partes.append(caixa("suporte_placa", (-0.215, 2.358, 0.25), (0.215, 2.366, 0.38), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.255, 0.375, 2.368, M["placa"])
    # Tomada de ar no capô, aberta para a frente.
    partes.append(caixa("tomada_capo", (-0.24, 1.25, 0.82), (0.24, 1.80, 0.875), M["pintura"], 0.02))
    det.quad_frontal(-0.20, 0.20, 0.835, 0.865, 1.802, M["chassi"])

    # ---------------------------------------------- traseira
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.26, lado * 0.80))
        lan.quad_traseiro(x0, x1, 0.62, 0.76, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.26, 0.26, 0.62, 0.76, yl, M["painel"])
    det.quad_traseiro(-0.80, 0.80, 0.585, 0.62, yl, M["chassi"])
    det.quad_traseiro(-0.80, 0.80, 0.76, 0.79, yl, M["chassi"])
    det.quad_traseiro(-0.34, 0.34, 0.80, 0.85, yl, M["marca"])
    det.quad_traseiro(0.50, 0.80, 0.805, 0.84, yl, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.88, -2.33, 0.44), (0.88, -2.20, 0.53), M["cromo"], 0.026))
    partes.append(caixa("saia_t", (-0.82, -2.27, 0.24), (0.82, -2.14, 0.45), M["pintura"], 0.03))
    partes.append(caixa("recesso_placa", (-0.22, -2.29, 0.27), (0.22, -2.26, 0.40), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.275, 0.395, -2.292, M["placa"])
    for x in (-0.62, -0.50, 0.50, 0.62):
        partes.append(cilindro("escapamento", (x, -2.20, 0.25), 0.038, 0.22, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais
    # juntas da porta, do capô e da tampa traseira, coladas na lataria
    for y in (0.375, -0.655):
        lataria.friso_lateral(det, [(y, 0.29), (y, 0.835)], 0.008, M["junta"], desloc=0.002, passos=60)
    for x in (0.72, -0.72):
        lataria.friso_topo(det, [(x, 0.48), (x, 2.22)], 0.008, M["junta"], desloc=0.002, passos=40)
        lataria.friso_topo(det, [(x, -1.80), (x, -2.17)], 0.008, M["junta"], desloc=0.002, passos=12)
    for y in (0.48, -1.80):
        lataria.friso_topo(det, [(-0.72, y), (0.72, y)], 0.008, M["junta"], desloc=0.002, passos=10)
    # Tomada falsa no paralama traseiro, à frente da roda.
    partes += caixa_lados("tomada_lat", W - 0.03, W + 0.02, -0.80, -0.68, 0.62, 0.74, M["pintura"], 0.012)
    partes += caixa_lados("tomada_lat_boca", W - 0.02, W + 0.022, -0.70, -0.69, 0.635, 0.725, M["chassi"], 0.0)
    partes += caixa_lados("soleira", W - 0.02, W + 0.01, -0.78, 0.83, 0.24, 0.28, M["chassi"], 0.004)
    lataria.placa_lateral(det, -0.515, -0.345, 0.787, 0.833, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.50, -0.36, 0.80, 0.82, 0.010, M["cromo"], 0.005)
    partes += caixa_lados("retrovisor", 0.82, 0.97, 0.22, 0.32, 0.90, 0.97, M["cromo"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.835, lado * 0.955))
        det.quad_traseiro(x0, x1, 0.912, 0.958, 0.216, M["vidro"])
    lataria.placa_lateral(det, 2.00, 2.10, 0.60, 0.64, M["ambar"], 0.003, divisoes=(3, 2))
    lataria.placa_lateral(det, -2.10, -2.00, 0.60, 0.64, M["lanterna"], 0.003, divisoes=(3, 2))
    # tampa do tanque cromada e redonda, no lado direito
    loc, _ = lataria.lateral(1, -1.90, 0.71)
    partes.append(cilindro("tampa_tanque", (loc.x + 0.004, -1.90, 0.71), 0.05, 0.012, "X", M["cromo"], 20))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.43, yc + 0.43, 0.18, 0.73, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.87, yc - 0.41, yc + 0.41, 0.72, 0.75, M["chassi"], 0.0)
    for x in (-0.38, 0.04):
        partes.append(caixa("limpador", (x, 0.38, 0.87), (x + 0.42, 0.41, 0.89), M["plastico"], 0.004))
    partes.append(caixa("chassi", (-0.72, -2.05, 0.20), (0.72, 2.10, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.21,
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.62)
