"""Gera o Halvorsen Sidewinder, o muscle hatch da Halvorsen.

Muscle car americano de três portas do fim dos anos 80, baixo e em cunha:
nariz fino com faróis estreitos rentes à carroceria, capô com bossa
central, para-brisa bem deitado, teto T com dois painéis de vidro escuro,
vidro traseiro grande que vai até a tampa curta com aba integrada, saias
laterais e defletor pretos, lanternas em faixa de ponta a ponta com o nome
no meio, escape duplo e rodas de cinco raios fundos com pneus largos.
Estilo PS2.

A asa alta e as faixas laterais são peças de estilo (categoria aerofólio).
Usa o pneu do Tropeiro.

    blender --background --python ferramentas/blender/carros/gerar_halvorsen_sidewinder.py [-- --previa]
    (ou: python gerar_halvorsen_sidewinder.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/halvorsen_sidewinder.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "halvorsen_sidewinder"
COR_PINTURA = (0.04, 0.14, 0.50)    # azul-elétrico
RODA_X = 0.77
LARGURA_PNEU = 0.22
W = 0.89
Z_TETO = 1.20
YF = 2.30
YT = -2.32


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito estreito: duas lentes retangulares lado a lado."""
    w, h = 160, 28
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    yy, xx = np.mgrid[0:h, 0:w]
    for x0 in (4, 82):
        lente = (xx >= x0) & (xx < x0 + 74) & (yy >= 4) & (yy < h - 4)
        base = 0.66 + 0.24 * (1 - yy / h)
        img[lente, 0] = base[lente] * 0.94
        img[lente, 1] = base[lente] * 0.96
        img[lente, 2] = base[lente]
        img[lente & (xx % 4 == 0), :3] *= 0.86
    return img


def tex_lanterna():
    """Lanterna direita em faixa: grade de quadradinhos vermelhos, seta por fora."""
    w, h = 192, 48
    img = nova_img(w, h, (0.04, 0.01, 0.01))
    yy, xx = np.mgrid[0:h, 0:w]
    cel = (xx % 8 < 6) & (yy % 8 < 6) & (yy > 3) & (yy < h - 3) & (xx > 3) & (xx < w - 3)
    img[cel, :3] = (0.62, 0.04, 0.04)
    img[cel & (xx > 160), :3] = (0.78, 0.40, 0.06)
    img[cel & (xx < 36) & (yy > 24), :3] = (0.80, 0.80, 0.78)
    return img


def tex_painel_traseiro():
    w, h = 256, 48
    img = nova_img(w, h, (0.05, 0.01, 0.01))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(xx % 8 < 6) & (yy % 8 < 6) & (yy > 3) & (yy < h - 3), :3] = (0.16, 0.03, 0.03)
    x = (w - largura_texto("SIDEWINDER", 3, 2)) // 2
    ret(img, x - 6, 12, w - x + 6, 36, (0.03, 0.03, 0.035))
    texto(img, "SIDEWINDER", x, 16, 3, (0.85, 0.85, 0.87), 2)
    return img


def tex_grade():
    w, h = 128, 16
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for x in range(3, w - 2, 6):
        ret(img, x, 2, x + 3, h - 2, (0.08, 0.08, 0.09))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 63.5, (yy - 7.5) * 1.6)
    img[d < 9] = (0.84, 0.85, 0.87, 1)
    img[d < 7] = (0.70, 0.08, 0.05, 1)
    return img


def tex_roda():
    """Roda de cinco raios fundos, aba polida larga e pneu de letras brancas."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    raio_aro = 0.21 / 0.325
    aro = r < raio_aro
    img[aro, :3] = (0.04, 0.04, 0.05)
    raio = aro & (r > 0.16) & (np.cos((ang + math.pi / 2) * 5) > 0.55)
    img[raio, :3] = (0.70, 0.71, 0.73)
    img[raio & (np.sin((ang + math.pi / 2) * 5) > 0), :3] = (0.52, 0.53, 0.55)
    img[aro & (r > raio_aro - 0.11), :3] = (0.88, 0.89, 0.91)
    img[r < 0.16, :3] = (0.70, 0.71, 0.73)
    img[r < 0.08, :3] = (0.70, 0.08, 0.05)
    letras = (r > 0.80) & (r < 0.88) & (np.sin(ang * 40) > 0.3) & (np.abs(np.sin(ang)) > 0.5)
    img[letras, :3] = (0.85, 0.85, 0.82)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("sidewinder_farol", tex_farol(), pasta),
        "lanterna": salvar_png("sidewinder_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("sidewinder_painel_traseiro", tex_painel_traseiro(), pasta),
        "grade": salvar_png("sidewinder_grade", tex_grade(), pasta),
        "placa": salvar_png("sidewinder_placa", tex_placa("IHT-1988"), pasta),
        "marca": salvar_png("sidewinder_marca", tex_letreiro("HALVORSEN"), pasta),
        "roda": salvar_png("sidewinder_roda", tex_roda(), pasta),
        "pneu": salvar_png("sidewinder_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("sidewinder_flanco", tex_flanco("ASFALTEC SPORT 225-60 R15"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.45, aspereza_pintura=0.25)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "lanterna": material("lanterna", (1, 1, 1), 0.2, 0.15, T["lanterna"], emissao=0.25),
        "painel": material("painel_traseiro", (1, 1, 1), 0.2, 0.2, T["painel"], emissao=0.1),
        "grade": material("grade", (1, 1, 1), 0.3, 0.4, T["grade"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "marca": material("letreiro_halvorsen", (1, 1, 1), 1.0, 0.2, T["marca"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.8, 0.2, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "neblina": material("neblina", (0.95, 0.93, 0.85), 0.2, 0.1, emissao=0.4),
        "teto_t": material("teto_t", (0.03, 0.04, 0.05), 0.6, 0.05),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.006, 0.008, 0.014), 0.0, 0.9),
    })

    partes = []

    def cunha(co):
        """Nariz afinado em planta e flanco que fecha um pouco no alto."""
        if co.y > 1.95:
            t = min(1.0, (co.y - 1.95) / 0.35)
            co.x *= 1.0 - 0.06 * t * t
        if co.y < -2.10:
            t = min(1.0, (-2.10 - co.y) / 0.22)
            co.x *= 1.0 - 0.03 * t * t
        if co.z > 0.60 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.04 * (co.z - 0.60) / 0.27
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.05, 0.30), (YT, 0.40), (YT, 0.84), (YT + 0.03, 0.875),
        (-1.90, 0.87), (0.46, 0.84), (1.20, 0.795), (2.10, 0.735), (YF + 0.01, 0.69),
        (YF, 0.67), (YF, 0.44), (YF - 0.05, 0.30),
    ] + arco_caixa(EIXO_DIANT, 0.44, 0.30, pontos=15, expoente=2.6) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.44, 0.30, pontos=15, expoente=2.6))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.045, segmentos=3, ajuste=cunha, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine com teto T
    cab = Cabine(0.84, Z_TETO, W * 0.95, W * 0.76)
    pb = [(0.46, 0.84), (-0.34, Z_TETO)]
    vt = [(-1.90, 0.87), (-0.82, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.04))

    vid = Malha("vidros")
    # DLO preto com borracha de vedação em volta e nos vidros; para-brisa e
    # vidro traseiro com borracha saliente.
    dlo = [(0.40, 0.86), (-0.32, 1.185), (-1.00, 1.185), (-1.70, 0.885)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["vedacao"], 0.011, 0.004)
    for jan in ([(0.33, 0.875), (-0.31, 1.17), (-0.92, 1.17), (-0.92, 0.875)],
                [(-0.98, 0.88), (-0.98, 1.17), (-1.06, 1.17), (-1.58, 0.90)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.010, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, *pb, 0.045, 0.065, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.045, 0.065, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.04, 0.06, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.04, 0.06, 0.022, M["vedacao"], False)
    partes.append(vid.objeto())
    for lado in (1, -1):
        a, b = sorted((lado * 0.07, lado * 0.56))
        partes.append(solido_extrudado("teto_t", [(-0.37, 1.196), (-0.37, 1.206), (-0.80, 1.206),
                                                  (-0.80, 1.196)], a, b, M["teto_t"], 0.004))

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.40, lado * 0.80))
        far.quad_frontal(x0, x1, 0.60, 0.665, YF + 0.003, M["farol"], espelhar_uv=(lado < 0))
        # moldura preta saliente em volta do farol, por dentro da máscara
        # dos faróis personalizados (x 0,397–0,803, z 0,597–0,668, até y 2,313)
        aro_retangular(det, x0 + 0.0025, x1 - 0.0025, 0.6025, 0.6625, YF, 0.008, 0.0025, M["plastico"])
        xm = lado * 0.60
        det.quad_frontal(xm - 0.0035, xm + 0.0035, 0.6025, 0.6625, YF + 0.0045, M["plastico"])
    det.quad_frontal(-0.38, 0.38, 0.605, 0.66, YF + 0.002, M["grade"])
    det.quad_frontal(-0.80, 0.80, 0.465, 0.48, YF + 0.002, M["chassi"])
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.62, lado * 0.80))
        det.quad_frontal(x0, x1, 0.50, 0.56, YF + 0.002, M["ambar"])
    partes.append(caixa("defletor", (-0.84, 2.10, 0.20), (0.84, 2.33, 0.44), M["plastico"], 0.03))
    det.quad_frontal(-0.40, 0.40, 0.30, 0.40, 2.332, M["chassi"])
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.54, lado * 0.74))
        partes.append(caixa("neblina", (x0, 2.31, 0.33), (x1, 2.335, 0.40), M["neblina"], 0.01))
    partes.append(caixa("suporte_placa", (-0.215, YF - 0.01, 0.482), (0.215, YF + 0.008, 0.598), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.485, 0.595, YF + 0.010, M["placa"])
    # Bossa do capô.
    partes.append(solido_extrudado("bossa", [(0.70, 0.83), (1.90, 0.76), (1.90, 0.735), (0.70, 0.815)],
                                   -0.30, 0.30, M["pintura"], 0.02, segmentos=3, tampas_retas=True))
    det.quad_frontal(-0.22, 0.22, 0.742, 0.756, 1.903, M["chassi"])

    # ---------------------------------------------- traseira
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.28, lado * 0.84))
        lan.quad_traseiro(x0, x1, 0.64, 0.78, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.28, 0.28, 0.64, 0.78, yl, M["painel"])
    det.quad_traseiro(-0.80, 0.80, 0.60, 0.615, yl, M["chassi"])
    det.quad_traseiro(0.50, 0.80, 0.81, 0.85, yl, M["marca"])
    # Aba integrada na ponta da tampa.
    partes.append(solido_extrudado("aba", [(-2.05, 0.868), (YT + 0.01, 0.875), (YT - 0.01, 0.925),
                                           (YT + 0.06, 0.92), (-2.05, 0.885)], -0.80, 0.80, M["pintura"], 0.012,
                                   segmentos=2, tampas_retas=True))
    partes.append(caixa("saia_t", (-0.86, -2.40, 0.22), (0.86, -2.22, 0.42), M["plastico"], 0.03))
    partes.append(caixa("recesso_placa", (-0.22, YT - 0.003, 0.445), (0.22, YT + 0.02, 0.58), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.455, 0.575, YT - 0.006, M["placa"])
    for x in (-0.62, -0.52, 0.52, 0.62):
        partes.append(cilindro("escapamento", (x, -2.33, 0.25), 0.035, 0.20, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais
    # juntas da porta, do capô e da tampa, coladas na lataria
    for y, z0, z1 in ((0.445, 0.385, 0.835), (-0.955, 0.70, 0.85)):
        lataria.friso_lateral(det, [(y, z0), (y, z1)], 0.008, M["junta"], desloc=0.002, passos=60)
    for x in (0.72, -0.72):
        lataria.friso_topo(det, [(x, 0.50), (x, 2.18)], 0.008, M["junta"], desloc=0.002, passos=50)
    lataria.friso_topo(det, [(-0.72, 0.50), (0.72, 0.50)], 0.008, M["junta"], desloc=0.002, passos=10)
    for x in (0.82, -0.82):
        lataria.friso_topo(det, [(x, -1.86), (x, -2.06)], 0.008, M["junta"], desloc=0.002, passos=10)
    partes += caixa_lados("saia", W - 0.02, W + 0.025, -0.80, 0.86, 0.22, 0.38, M["plastico"], 0.015)
    for y0, y1 in ((1.76, 2.20), (-2.25, -1.70)):
        partes += caixa_lados("saia", W - 0.03, W + 0.012, y0, y1, 0.24, 0.36, M["plastico"], 0.010)
    partes += caixa_lados("friso_lat", W - 0.01, W + 0.014, -0.80, 0.86, 0.50, 0.53, M["plastico"], 0.004)
    lataria.placa_lateral(det, -0.835, -0.685, 0.767, 0.813, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.82, -0.70, 0.78, 0.80, 0.010, M["plastico"], 0.005)
    partes += caixa_lados("retrovisor", 0.80, 0.97, 0.34, 0.46, 0.86, 0.94, M["pintura"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.815, lado * 0.955))
        det.quad_traseiro(x0, x1, 0.872, 0.928, 0.336, M["cromo"])
    lataria.placa_lateral(det, 1.98, 2.10, 0.56, 0.59, M["ambar"], 0.003, divisoes=(3, 2))
    # tampa do tanque, do lado direito
    lataria.placa_lateral(det, -2.12, -1.99, 0.66, 0.77, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -2.113, -1.997, 0.667, 0.763, M["pintura"], 0.003, uv=False, lados=(1,))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.43, yc + 0.43, 0.18, 0.73, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.86, yc - 0.41, yc + 0.41, 0.72, 0.75, M["chassi"], 0.0)
    for x in (-0.40, 0.04):
        partes.append(caixa("limpador", (x, 0.42, 0.85), (x + 0.42, 0.45, 0.87), M["plastico"], 0.004))
    partes.append(caixa("chassi", (-0.72, -2.15, 0.20), (0.72, 2.05, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.21,
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.72)
