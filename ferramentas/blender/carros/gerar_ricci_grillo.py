"""Gera o Ricci Grillo, o microcarro da Ricci.

Carrinho italiano de duas portas dos anos 60, minúsculo e arredondado:
frente lisa sem grade, com o bigode cromado da marca, faróis redondos
saltados, teto de lona que enrola até a traseira, tampa do motor com
venezianas (dois cilindros a ar atrás), para-choques finos cromados e
rodas pequeninhas com calota. Estilo PS2.

Fora do padrão de rodas: entre-eixos de 1,85 m, meia bitola de 0,56 m e
roda de 0,28 m (ver comum.geometria e o grupo Rodas do .tres).

A tampa do motor entreaberta e o bagageiro sobre ela são peças de estilo
(categoria aerofólio).

    blender --background --python ferramentas/blender/carros/gerar_ricci_grillo.py [-- --previa]
    (ou: python gerar_ricci_grillo.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/ricci_grillo.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=0.95, eixo_tras=-0.90, raio_roda=0.28)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
from mathutils import Vector  # noqa: E402

NOME = "ricci_grillo"
COR_PINTURA = (0.30, 0.62, 0.80)    # azul de praia
RODA_X = 0.55
LARGURA_PNEU = 0.14
W = 0.66
YF = 1.45
YT = -1.52


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol redondo com aro cromado, fundo transparente."""
    n = 64
    img = nova_img(n, n, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.hypot(xx - 31.5, yy - 31.5)
    img[d < 31] = (0.86, 0.87, 0.89, 1)
    lente = d < 26
    base = 0.66 + 0.25 * (1 - yy / n)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.86
    refl = lente & (d < 10)
    img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 10) * 0.3, 0, 1)
    return img


def tex_lanterna():
    """Lanterna vertical pequena: seta âmbar em cima e freio embaixo."""
    w, h = 32, 64
    img = nova_img(w, h, (0.80, 0.80, 0.82))
    ret(img, 3, 3, w - 3, 26, (0.85, 0.42, 0.05))
    ret(img, 3, 29, w - 3, h - 3, (0.62, 0.04, 0.04))
    return img


def tex_bigode():
    """Bigode cromado da Ricci na frente lisa, com RICCI no meio."""
    w, h = 128, 32
    img = nova_img(w, h, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:h, 0:w]
    asa = (np.abs(yy - 16 - 0.0018 * (xx - 64) ** 2) < 3) & (np.abs(xx - 64) < 60)
    img[asa] = (0.86, 0.87, 0.89, 1)
    ret(img, 30, 5, 98, 27, (0.86, 0.87, 0.89))
    ret(img, 32, 7, 96, 25, (0.55, 0.06, 0.06))
    x = (w - largura_texto("RICCI", 2, 2)) // 2
    texto(img, "RICCI", x, 9, 2, (0.90, 0.90, 0.92), 2)
    return img


def tex_roda():
    """Roda de aço pequena com calota cromada abaulada."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    raio_aro = 0.17 / (RAIO_RODA - 0.005)
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    aro = r < raio_aro
    img[aro, :3] = COR_PINTURA
    calota = r < raio_aro - 0.10
    brilho = 0.70 + 0.25 * (1 - (yy - c + (xx - c) * 0.3) / n)
    img[calota, 0] = brilho[calota]
    img[calota, 1] = brilho[calota]
    img[calota, 2] = brilho[calota] * 1.02
    img[r < 0.10, :3] = (0.55, 0.06, 0.06)
    return np.clip(img, 0, 1)


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("grillo_farol", tex_farol(), pasta),
        "lanterna": salvar_png("grillo_lanterna", tex_lanterna(), pasta),
        "bigode": salvar_png("grillo_bigode", tex_bigode(), pasta),
        "placa": salvar_png("grillo_placa", tex_placa("IHR-1965"), pasta),
        "roda": salvar_png("grillo_roda", tex_roda(), pasta),
        "pneu": salvar_png("grillo_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("grillo_flanco", tex_flanco("CAICARA 125-80 R12"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.08, aspereza_pintura=0.3)   # sólido com verniz
    M.update({
        "farol": material("farol", (1, 1, 1), 0.3, 0.1, T["farol"], emissao=0.4, recorte=True),
        "lanterna": material("lanterna", (1, 1, 1), 0.2, 0.2, T["lanterna"], emissao=0.25),
        "bigode": material("bigode_ricci", (1, 1, 1), 1.0, 0.2, T["bigode"], recorte=True),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "roda": material("roda", (1, 1, 1), 0.6, 0.3, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "lona": material("lona", (0.12, 0.12, 0.12), 0.0, 0.85),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.05, 0.12, 0.17), 0.0, 0.9),
    })

    partes = []

    def arredondar(co):
        """Planta arredondada nas pontas e flanco que se fecha para cima."""
        if co.y > 1.05:
            t = min(1.0, (co.y - 1.05) / 0.40)
            co.x *= 1.0 - 0.16 * t * t
        if co.y < -1.15:
            t = min(1.0, (-1.15 - co.y) / 0.37)
            co.x *= 1.0 - 0.14 * t * t
        if co.z > 0.62:
            co.x *= 1.0 - 0.06 * (co.z - 0.62) / 0.18
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.06, 0.26), (YT, 0.38), (YT + 0.02, 0.62), (YT + 0.14, 0.74), (-1.10, 0.80),
        (0.55, 0.80), (1.05, 0.76), (1.32, 0.66), (YF, 0.52), (YF, 0.36), (YF - 0.06, 0.27),
    ] + arco_caixa(EIXO_DIANT, 0.33, 0.27, pontos=15, expoente=2.2) + [(0.58, 0.22), (-0.55, 0.22)]
        + arco_caixa(EIXO_TRAS, 0.33, 0.27, pontos=15, expoente=2.2))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.06, segmentos=3, ajuste=arredondar, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine arredondada
    cab = Cabine(0.80, 1.32, 0.62, 0.50)
    partes.append(cab.solido([(0.55, 0.80), (0.16, 1.27), (0.02, 1.32), (-0.68, 1.32),
                              (-0.90, 1.22), (-1.10, 0.80)], M["pintura"], chanfro=0.06))
    vid = Malha("vidros")
    # vidros com borracha de vedação em relevo
    for jan in ([(0.48, 0.84), (0.15, 1.25), (-0.30, 1.25), (-0.30, 0.84)],
                [(-0.38, 0.84), (-0.38, 1.25), (-0.66, 1.25), (-0.88, 0.90)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.012, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, (0.55, 0.80), (0.16, 1.27), 0.06, 0.08, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, (0.55, 0.80), (0.16, 1.27), 0.06, 0.08, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, (-1.10, 0.80), (-0.90, 1.22), 0.12, 0.16, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, (-1.10, 0.80), (-0.90, 1.22), 0.12, 0.16, 0.022, M["vedacao"], False)
    partes.append(vid.objeto())

    # Teto de lona enrolado: faixa de lona no teto e o rolo atrás.
    det = Malha("detalhes")
    det.quad_topo(-0.42, 0.42, -0.62, 0.05, lambda y: 1.32, M["lona"], 0.006)
    partes.append(cilindro("rolo_lona", (0.0, -0.66, 1.335), 0.04, 0.86, "X", M["lona"], 10))

    # ---------------------------------------------- frente lisa
    det.quad_frontal(-0.30, 0.30, 0.44, 0.52, YF + 0.004, M["bigode"])
    far = Malha("farois")
    for lado in (1, -1):
        x = lado * 0.41
        partes.append(cilindro("cuia_farol", (x, 1.30, 0.62), 0.085, 0.16, "Y", M["pintura"], 16))
        x0, x1 = sorted((x - 0.075, x + 0.075))
        far.quad_frontal(x0, x1, 0.545, 0.695, 1.382, M["farol"], espelhar_uv=(lado < 0))
        # aro cromado em relevo na boca da cuia, por dentro da máscara dos
        # faróis personalizados (x ±0,078, até y 1,388)
        anel_redondo(det, (x, 1.379, 0.62), 0.077, 0.066, 0.006, M["cromo"])
        partes.append(caixa("seta", (x - 0.04, YF - 0.03, 0.34), (x + 0.04, YF + 0.01, 0.38), M["lanterna"], 0.008))
    partes.append(caixa("parachoque_d", (-0.58, YF - 0.01, 0.29), (0.58, YF + 0.05, 0.33), M["cromo"], 0.012))
    for x in (-0.30, 0.30):
        partes.append(caixa("garra", (x - 0.025, YF + 0.01, 0.27), (x + 0.025, YF + 0.07, 0.42), M["cromo"], 0.008))
    partes.append(caixa("suporte_placa", (-0.17, YF - 0.02, 0.18), (0.17, YF + 0.02, 0.28), M["plastico"], 0.003))
    det.quad_frontal(-0.16, 0.16, 0.19, 0.275, YF + 0.022, M["placa"])

    # ---------------------------------------------- traseira e motor
    # A traseira é inclinada e curva: as lanternas e as venezianas acompanham
    # a tampa (antes as lanternas ficavam meio enterradas embaixo e soltas em
    # cima, e as venezianas de cima flutuavam até 7 cm atrás dela).
    def atras(x, z, desloc):
        loc, nor, _, _ = lataria.arvore.ray_cast(Vector((x, -6.0, z)), Vector((0, 1, 0)))
        return tuple(loc + nor * desloc)

    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.42, lado * 0.52))
        zs = [0.46 + 0.18 * j / 6 for j in range(7)]
        for j in range(6):
            cantos = [(x0, zs[j]), (x1, zs[j]), (x1, zs[j + 1]), (x0, zs[j + 1])]
            lan.face([atras(x, z, 0.002) for x, z in cantos], M["lanterna"],
                     [((x - x0) / (x1 - x0), (z - 0.46) / 0.18) for x, z in cantos])
    # tampa do motor: junta em volta e venezianas coladas nela
    lataria.friso_traseiro(det, [(-0.32, 0.47), (0.32, 0.47), (0.32, 0.725), (-0.32, 0.725), (-0.32, 0.47)],
                           0.007, M["junta"], desloc=0.002, passos=10)
    for i in range(6):
        z = 0.506 + i * 0.035
        lataria.friso_traseiro(det, [(-0.26, z), (0.26, z)], 0.014, M["chassi"], desloc=0.006, passos=8)
    partes.append(caixa("parachoque_t", (-0.58, YT - 0.06, 0.29), (0.58, YT + 0.01, 0.33), M["cromo"], 0.012))
    partes.append(caixa("suporte_placa_t", (-0.17, YT - 0.025, 0.34), (0.17, YT + 0.01, 0.44), M["plastico"], 0.003))
    det.quad_traseiro(-0.16, 0.16, 0.345, 0.435, YT - 0.027, M["placa"])
    partes.append(cilindro("escapamento", (0.30, YT - 0.05, 0.24), 0.025, 0.16, "Y", M["cromo"], 8))

    # ---------------------------------------------- laterais
    # friso cromado colado no flanco, só entre as rodas (antes passava solto
    # por cima das caixas de roda)
    lataria.friso_lateral(det, [(-0.62, 0.5675), (0.60, 0.5675)], 0.015, M["cromo"], desloc=0.004, passos=20)
    # juntas da porta (o flanco fecha no alto: os vincos retos saíam até 4 cm)
    # e da tampa da frente, coladas na lataria
    for y in (0.52, -0.36):
        lataria.friso_lateral(det, [(y, 0.30), (y, 0.79)], 0.008, M["junta"], desloc=0.002, passos=60)
    for x in (0.38, -0.38):
        lataria.friso_topo(det, [(x, 0.62), (x, 1.28)], 0.008, M["junta"], desloc=0.002, passos=24)
    lataria.friso_topo(det, [(-0.38, 0.62), (0.38, 0.62)], 0.008, M["junta"], desloc=0.002, passos=8)
    lataria.placa_lateral(det, -0.315, -0.185, 0.7085, 0.7565, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.30, -0.20, 0.72, 0.745, 0.010, M["cromo"], 0.005)
    partes += caixa_lados("retrovisor", 0.60, 0.70, 0.40, 0.45, 0.86, 0.92, M["cromo"], 0.008)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.61, lado * 0.69))
        det.quad_traseiro(x0, x1, 0.868, 0.912, 0.396, M["vidro"])
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.40, 0.42, yc - 0.32, yc + 0.32, 0.14, 0.58, M["chassi"], 0.0)
    partes.append(caixa("assoalho", (-0.55, -1.40, 0.18), (0.55, 1.35, 0.22), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.17, lados=24,
                 mat_flanco=M["flanco"])


if __name__ == "__main__":
    executar(NOME, construir, comprimento=3.1)
