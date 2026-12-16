"""Gera o Vernay Izoard, o hot hatch da Vernay.

Hatch francês de três portas e tração dianteira do meio dos anos 80:
linhas retas, faróis retangulares finos com a grade estreita entre eles,
filete vermelho nos para-choques pretos, saias e bordas de paralama
pretas, tampa traseira inclinada com aba no teto, lanternas largas e
rodas de liga de chapa furada. Estilo PS2.

Rodas: entre-eixos de 2,40 m, meia bitola de 0,74 m e roda de 0,30 m (ver
comum.geometria e o grupo Rodas do .tres). O Turini (gerar_vernay_turini)
parte desta carroceria.

O teto solar e os adesivos de rali são peças de estilo (categoria
aerofólio).

    blender --background --python ferramentas/blender/carros/gerar_vernay_izoard.py [-- --previa]
    (ou: python gerar_vernay_izoard.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/vernay_izoard.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=1.22, eixo_tras=-1.18, raio_roda=0.30)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
from mathutils import Vector  # noqa: E402

NOME = "vernay_izoard"
COR_PINTURA = (0.88, 0.88, 0.86)    # branco
RODA_X = 0.72
LARGURA_PNEU = 0.20
W = 0.80
YF = 1.88
YT = -1.80
Z_CINTURA = 0.88


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol retangular fino de lente única, com refletor e seta âmbar por fora."""
    w, h = 128, 40
    img = nova_img(w, h, (0.10, 0.10, 0.11))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx >= 4) & (xx < w - 26) & (yy >= 4) & (yy < h - 4)
    base = 0.62 + 0.28 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 6 == 0) | (yy % 6 == 0)), :3] *= 0.82
    ret(img, w - 23, 4, w - 4, h - 4, (0.88, 0.45, 0.05))
    return img


def tex_grade():
    """Grade estreita de lâminas, com o losango da Vernay no meio."""
    w, h = 128, 24
    img = nova_img(w, h, (0.04, 0.04, 0.045))
    for y in range(3, h - 2, 5):
        ret(img, 2, y, w - 2, y + 2, (0.16, 0.16, 0.17))
    yy, xx = np.mgrid[0:h, 0:w]
    losango = (np.abs(xx - 63.5) / 9 + np.abs(yy - 11.5) / 9) < 1
    img[losango, :3] = (0.85, 0.86, 0.88)
    return img


def tex_lanterna():
    """Lanterna larga: freio vermelho, seta âmbar e ré cristal."""
    w, h = 128, 48
    img = nova_img(w, h, (0.10, 0.10, 0.10))
    ret(img, 3, 3, 74, h - 3, (0.62, 0.04, 0.04))
    ret(img, 77, 3, 103, h - 3, (0.88, 0.45, 0.05))
    ret(img, 106, 3, w - 3, h - 3, (0.82, 0.82, 0.80))
    for y in range(8, h - 3, 7):
        ret(img, 3, y, 74, y + 1, (0.48, 0.03, 0.03))
    return img


def tex_roda():
    """Roda de liga de chapa com oito furos redondos, prata."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    raio_aro = 0.20 / (RAIO_RODA - 0.005)
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    aro = r < raio_aro
    img[aro, :3] = (0.76, 0.77, 0.79)
    for i in range(8):
        a = i * math.pi / 4
        fx, fy = c + math.cos(a) * 0.45 * c, c + math.sin(a) * 0.45 * c
        img[np.hypot(xx - fx, yy - fy) < 0.11 * c, :3] = (0.10, 0.10, 0.11)
    img[aro & (r > raio_aro - 0.05), :3] = (0.62, 0.63, 0.65)
    img[r < 0.18, :3] = (0.12, 0.12, 0.13)
    img[r < 0.08, :3] = (0.80, 0.81, 0.83)
    return img


def tex_nome(txt):
    return tex_letreiro(txt, escala=3, cor=(0.86, 0.87, 0.89))


# ------------------------------------------------------------------ o carro

def materiais(cor, pasta, modelo="IZOARD GTI"):
    T = {
        "farol": salvar_png("vernay_farol", tex_farol(), pasta),
        "grade": salvar_png("vernay_grade", tex_grade(), pasta),
        "lanterna": salvar_png("vernay_lanterna", tex_lanterna(), pasta),
        "placa": salvar_png("vernay_placa", tex_placa("IHV-1985"), pasta),
        "nome": salvar_png("vernay_letreiro", tex_nome("VERNAY"), pasta),
        "modelo": salvar_png("vernay_modelo", tex_nome(modelo), pasta),
        "roda": salvar_png("vernay_roda", tex_roda(), pasta),
        "pneu": salvar_png("vernay_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("vernay_flanco", tex_flanco("VALCORSA SPORT 185-55 R15"), pasta),
    }
    M = materiais_basicos(cor, metal_pintura=0.06, aspereza_pintura=0.3)   # sólido com verniz
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.3, 0.5, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_vernay", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_modelo", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.7, 0.3, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "filete": material("filete_vermelho", (0.75, 0.04, 0.04), 0.1, 0.4),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.012, 0.013), 0.0, 0.9),
    })
    return M


def carroceria(M, partes, det, w=W, alargar_tras=0.0, sem_traseira=False):
    """Carroceria do Izoard: inferior, cabine e vidros, frente e laterais. Com
    alargar_tras > 0, os paralamas traseiros crescem para fora (Turini)."""

    def ajuste(co):
        if co.y > 1.62:
            t = (co.y - 1.62) / (YF - 1.62)
            co.x *= 1.0 - 0.06 * t * t
        if co.y < -1.58:
            t = (-1.58 - co.y) / (-1.58 - YT)
            co.x *= 1.0 - 0.05 * t * t
        if co.z > 0.62 and abs(co.x) > 0.5:
            co.x *= 1.0 - 0.03 * (co.z - 0.62) / 0.26
        return co

    perfil = sem_repetidos([
        (YT + 0.04, 0.27), (YT, 0.36), (YT - 0.01, 0.82), (YT + 0.05, Z_CINTURA),
        (0.75, Z_CINTURA), (1.45, 0.83), (YF - 0.04, 0.75), (YF, 0.71), (YF, 0.36), (YF - 0.05, 0.27),
    ] + arco_caixa(EIXO_DIANT, 0.38, 0.27, pontos=15, expoente=2.6) + [(0.84, 0.22), (-0.80, 0.22)]
        + arco_caixa(EIXO_TRAS, 0.38, 0.27, pontos=15, expoente=2.6))
    inferior = solido_extrudado("inferior", perfil, -w, w, M["pintura"],
                                chanfro=0.045, segmentos=3, ajuste=ajuste, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    cab = Cabine(Z_CINTURA, 1.35, w - 0.04, w - 0.18)
    partes.append(cab.solido([(0.75, Z_CINTURA), (0.12, 1.33), (-1.22, 1.35), (YT + 0.07, 0.90)],
                             M["pintura"], chanfro=0.045))
    vid = Malha("vidros")
    # contorno preto das janelas com borracha em volta e nos vidros; borracha
    # saliente no para-brisa e no vidro da tampa
    dlo = [(0.74, 0.90), (0.15, 1.31), (-1.18, 1.31), (-1.62, 0.90)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["vedacao"], 0.011, 0.004)
    for jan in ([(0.66, 0.93), (0.16, 1.28), (-0.52, 1.28), (-0.52, 0.93)],
                [(-0.62, 0.93), (-0.62, 1.28), (-1.12, 1.28), (-1.50, 0.93)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.010, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, (0.75, Z_CINTURA), (0.12, 1.33), 0.06, 0.08, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, (0.75, Z_CINTURA), (0.12, 1.33), 0.06, 0.08, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, (YT + 0.07, 0.90), (-1.22, 1.35), 0.08, 0.10, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, (YT + 0.07, 0.90), (-1.22, 1.35), 0.08, 0.10, 0.022, M["vedacao"], False)
    partes.append(vid.objeto())
    # Aba no fim do teto.
    partes.append(solido_extrudado("aba_teto", [(-1.16, 1.345), (-1.20, 1.37), (-1.36, 1.35), (-1.34, 1.32)],
                                   -(w - 0.22), w - 0.22, M["plastico"], 0.008))

    # ---------------------------------------------- frente
    partes.append(caixa("painel_frontal", (-0.76, YF - 0.03, 0.54), (0.76, YF, 0.70), M["plastico"], 0.008))
    det.quad_frontal(-0.30, 0.30, 0.57, 0.67, YF + 0.003, M["grade"])
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.32, lado * 0.74))
        far.quad_frontal(x0, x1, 0.565, 0.68, YF + 0.004, M["farol"], espelhar_uv=(lado > 0))
    partes.append(caixa("parachoque_d", (-0.84, YF - 0.06, 0.24), (0.84, YF + 0.07, 0.53), M["plastico"], 0.04))
    partes += caixa_lados("parachoque_d_lat", 0.80, 0.86, 1.62, 1.92, 0.25, 0.52, M["plastico"], 0.015)
    partes.append(caixa("filete_d", (-0.845, YF + 0.065, 0.46), (0.845, YF + 0.075, 0.475), M["filete"], 0.0))
    partes.append(caixa("tomada", (-0.40, YF + 0.06, 0.28), (0.40, YF + 0.075, 0.36), M["chassi"], 0.004))
    partes.append(caixa("suporte_placa", (-0.20, YF + 0.07, 0.37), (0.20, YF + 0.08, 0.45), M["plastico"], 0.003))
    det.quad_frontal(-0.19, 0.19, 0.375, 0.445, YF + 0.082, M["placa"])

    # ---------------------------------------------- traseira
    lan = None
    if not sem_traseira:
        yt = YT - 0.012
        lan = Malha("lanternas")
        # As lanternas acompanham a traseira, que vira para a frente no canto
        # (antes a ponta de fora ficava solta até uns 10 cm atrás da lataria);
        # vão até x 0,74, onde ainda há traseira, por dentro da máscara das
        # personalizadas.
        def atras(x, z):
            loc, nor, _, _ = lataria.arvore.ray_cast(Vector((x, -6.0, z)), Vector((0, 1, 0)))
            return tuple(loc + nor * 0.002)

        for lado in (1, -1):
            xs = [lado * (0.40 + 0.34 * i / 8) for i in range(9)]
            zs = [0.66 + 0.14 * j / 3 for j in range(4)]
            for i in range(8):
                for j in range(3):
                    cantos = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
                    u = [(abs(x) - 0.40) / 0.34 for x, _ in cantos]   # de dentro para fora, nos dois lados
                    pts = [atras(x, z) for x, z in cantos]
                    uvs = [(v, (z - 0.66) / 0.14) for v, (_, z) in zip(u, cantos)]
                    if lado < 0:
                        pts, uvs = pts[::-1], uvs[::-1]
                    lan.face(pts, M["lanterna"], uvs)
        # nome do modelo colado na tampa inclinada (antes flutuava além do canto)
        xs = [0.34 + 0.38 * i / 6 for i in range(7)]
        for i in range(6):
            cantos = [(xs[i], 0.835), (xs[i + 1], 0.835), (xs[i + 1], 0.865), (xs[i], 0.865)]
            det.face([atras(x, z) for x, z in cantos], M["modelo"],
                     [((x - 0.34) / 0.38, (z - 0.835) / 0.03) for x, z in cantos])
        # junta da tampa traseira, entre as lanternas, até o para-choque
        lataria.friso_traseiro(det, [(-0.385, 0.875), (-0.385, 0.575), (0.385, 0.575), (0.385, 0.875)],
                               0.008, M["junta"], desloc=0.002, passos=10)
        det.quad_traseiro(-0.19, 0.19, 0.66, 0.74, yt, M["placa"])
        det.quad_traseiro(-0.20, 0.20, 0.76, 0.81, yt, M["nome"])
        partes.append(caixa("parachoque_t", (-0.84, YT - 0.07, 0.24), (0.84, YT + 0.06, 0.56), M["plastico"], 0.04))
        partes += caixa_lados("parachoque_t_lat", 0.80, 0.86, -1.88, -1.55, 0.25, 0.55, M["plastico"], 0.015)
        partes.append(caixa("filete_t", (-0.845, YT - 0.075, 0.48), (0.845, YT - 0.065, 0.495), M["filete"], 0.0))
        partes.append(cilindro("escapamento", (-0.50, YT - 0.06, 0.22), 0.035, 0.22, "Y", M["cromo"], 8))

    # ---------------------------------------------- laterais
    partes += caixa_lados("saia", w - 0.04, w + 0.02, -0.82, 0.86, 0.22, 0.36, M["plastico"], 0.01)
    partes += caixa_lados("filete_lat", w - 0.01, w + 0.024, -0.82, 0.86, 0.34, 0.352, M["filete"], 0.0)
    for yc in (EIXO_DIANT, EIXO_TRAS):
        if yc == EIXO_TRAS and alargar_tras > 0:
            continue
        for lado in (1, -1):
            a, b = sorted((lado * (w - 0.04), lado * (w + 0.025)))
            partes.append(solido_extrudado("borda_paralama", [
                (yc + 0.44, 0.27), (yc + 0.40, 0.68), (yc - 0.40, 0.68), (yc - 0.44, 0.27),
                (yc - 0.39, 0.27), (yc - 0.36, 0.64), (yc + 0.36, 0.64), (yc + 0.39, 0.27)],
                a, b, M["plastico"], 0.01, segmentos=2, tampas_retas=True))
        partes += caixa_lados("paralama_int", 0.56, 0.58, yc - 0.40, yc + 0.40, 0.18, 0.68, M["chassi"], 0.0)
    # juntas da porta (o flanco fecha no alto: os vincos retos saíam quase
    # 3 cm) e do capô, coladas na lataria
    for y in (0.74, -0.55):
        lataria.friso_lateral(det, [(y, 0.365), (y, 0.875)], 0.008, M["junta"], desloc=0.002, passos=60)
    for x in (0.70, -0.70):
        lataria.friso_topo(det, [(x, 0.80), (x, 1.82)], 0.008, M["junta"], desloc=0.002, passos=30)
    lataria.friso_topo(det, [(-0.70, 0.80), (0.70, 0.80)], 0.008, M["junta"], desloc=0.002, passos=10)
    lataria.placa_lateral(det, -0.495, -0.345, 0.787, 0.843, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.48, -0.36, 0.80, 0.83, 0.010, M["plastico"], 0.005)
    partes += caixa_lados("retrovisor", w - 0.02, w + 0.14, 0.60, 0.70, 0.94, 1.04, M["plastico"], 0.025)
    for lado in (1, -1):
        x0, x1 = sorted((lado * (w - 0.005), lado * (w + 0.125)))
        det.quad_traseiro(x0, x1, 0.952, 1.028, 0.596, M["cromo"])
    # portinhola do tanque, do lado direito
    lataria.placa_lateral(det, -1.46, -1.33, 0.72, 0.82, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -1.453, -1.337, 0.727, 0.813, M["pintura"], 0.003, uv=False, lados=(1,))
    partes += caixa_lados("calha", cab.meia_teto - 0.005, cab.meia_teto + 0.02, -1.15, 0.10,
                          1.315, 1.34, M["plastico"], 0.004)
    for x in (-0.36, 0.14):
        partes.append(caixa("limpador", (x, 0.68, 0.895), (x + 0.42, 0.71, 0.915), M["plastico"], 0.004))
    partes.append(caixa("assoalho", (-0.74, -1.70, 0.20), (0.74, 1.80, 0.24), M["chassi"], 0.0))
    return far, lan


def construir():
    M = materiais(COR_PINTURA, pasta_temporaria())
    partes = []
    det = Malha("detalhes")
    far, lan = carroceria(M, partes, det)
    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.20,
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=3.8)
