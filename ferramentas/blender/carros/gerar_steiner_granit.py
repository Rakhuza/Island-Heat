"""Gera o Steiner Granit, o sedã esportivo da Steiner.

Sedã alemão de quatro portas do fim dos anos 80, na versão de homologação
para o campeonato de turismo: linhas retas e firmes, paralamas quadrados
alargados na cor do carro, defletor dianteiro fundo com faróis de neblina,
faróis duplos retangulares com a grade de lâminas entre eles, saias
laterais, aba de porta-malas, lanternas fumê com STEINER no meio e rodas de
liga de raios cruzados. Estilo PS2.

A asa de campeonato e o kit de corrida (números e faixas) são peças de
estilo (categoria aerofólio). Usa o pneu do Sabiá, com a roda mais para
fora por causa dos paralamas.

    blender --background --python ferramentas/blender/carros/gerar_steiner_granit.py [-- --previa]
    (ou: python gerar_steiner_granit.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/steiner_granit.glb
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "steiner_granit"
COR_PINTURA = (0.66, 0.67, 0.69)    # prata
RODA_X = 0.80
W = 0.86
Z_TETO = 1.36
YF = 2.18
YT = -2.24


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito: dois retângulos lado a lado (alto e baixo), pisca por fora."""
    w, h = 160, 48
    img = nova_img(w, h, (0.05, 0.05, 0.06))
    yy, xx = np.mgrid[0:h, 0:w]
    for x0, x1 in ((4, 64), (68, 124)):
        lente = (xx >= x0) & (xx < x1) & (yy >= 4) & (yy < h - 4)
        base = 0.64 + 0.24 * (1 - yy / h)
        img[lente, 0] = base[lente] * 0.95
        img[lente, 1] = base[lente] * 0.96
        img[lente, 2] = base[lente]
        img[lente & ((xx % 6 == 0) | (yy % 6 == 0)), :3] *= 0.84
        cx = (x0 + x1) / 2
        d = np.hypot(xx - cx, (yy - 24) * 1.3)
        refl = lente & (d < 18)
        img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 18) * 0.3, 0, 1)
    ret(img, 128, 4, w - 4, h - 4, (0.90, 0.86, 0.80))
    img[(xx > 128) & (yy % 4 == 0), :3] *= 0.8
    return img


def tex_grade():
    """Grade de lâminas verticais com o emblema redondo no centro."""
    w, h = 192, 32
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for x in range(4, w - 3, 6):
        ret(img, x, 3, x + 2, h - 3, (0.30, 0.31, 0.33))
    ret(img, 0, 0, w, 2, (0.70, 0.71, 0.73))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 95.5, yy - 15.5)
    img[d < 13] = (0.80, 0.81, 0.83, 1)
    img[d < 11] = (0.08, 0.12, 0.30, 1)
    img[(d < 11) & (np.abs(xx - 95.5) < 2)] = (0.85, 0.86, 0.88, 1)
    img[(d < 11) & (np.abs(yy - 15.5) < 2)] = (0.85, 0.86, 0.88, 1)
    return img


def tex_lanterna():
    """Lanterna direita fumê; de dentro para fora: ré, freio, seta."""
    w, h = 160, 40
    img = nova_img(w, h, (0.06, 0.02, 0.02))
    ret(img, 3, 3, 34, h - 3, (0.42, 0.42, 0.42))
    ret(img, 37, 3, 122, h - 3, (0.52, 0.03, 0.03))
    ret(img, 125, 3, w - 3, h - 3, (0.60, 0.30, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 4 == 0) & (yy > 2) & (yy < h - 2), :3] *= 0.6
    return img


def tex_painel_traseiro():
    w, h = 256, 40
    img = nova_img(w, h, (0.04, 0.04, 0.045))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 4 == 0), :3] *= 0.6
    x = (w - largura_texto("STEINER", 4, 2)) // 2
    texto(img, "STEINER", x, 6, 4, (0.80, 0.80, 0.82), 2)
    return img


def tex_roda():
    """Roda de liga de raios cruzados, prata, com aba polida e cubo grafite."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    aro = r < 0.225 / 0.325
    img[aro, :3] = (0.04, 0.04, 0.04)
    for sinal in (1, -1):
        cruz = aro & (r > 0.20) & (np.abs(np.sin(10 * (ang + sinal * (r - 0.2) * 0.9))) < 0.22)
        img[cruz, :3] = (0.72, 0.73, 0.75)
    img[aro & (r > 0.62), :3] = (0.86, 0.87, 0.89)
    img[(r > 0.58) & (r < 0.62), :3] = (0.30, 0.30, 0.32)
    img[r < 0.20, :3] = (0.24, 0.25, 0.27)
    img[r < 0.08, :3] = (0.80, 0.81, 0.83)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("granit_farol", tex_farol(), pasta),
        "grade": salvar_png("granit_grade", tex_grade(), pasta),
        "lanterna": salvar_png("granit_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("granit_painel_traseiro", tex_painel_traseiro(), pasta),
        "placa": salvar_png("granit_placa", tex_placa("IHT-1989"), pasta),
        "modelo": salvar_png("granit_letreiro", tex_letreiro("GRANIT 2.5"), pasta),
        "roda": salvar_png("granit_roda", tex_roda(), pasta),
        "pneu": salvar_png("granit_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("granit_flanco", tex_flanco("VALCORSA 205-55 R15"), pasta),
    }
    M = materiais_basicos(COR_PINTURA)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.5, 0.35, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.2, 0.15, T["lanterna"], emissao=0.25),
        "painel": material("painel_traseiro", (1, 1, 1), 0.3, 0.25, T["painel"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "modelo": material("letreiro_granit", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.8, 0.25, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "neblina": material("neblina", (0.95, 0.92, 0.80), 0.2, 0.1, emissao=0.4),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    def firmar(co):
        """Cantos pouco arredondados: o Granit é quadrado e firme."""
        if co.y > 1.95:
            t = (co.y - 1.95) / 0.24
            co.x *= 1.0 - 0.04 * t * t
        if co.y < -2.05:
            t = (-2.05 - co.y) / 0.20
            co.x *= 1.0 - 0.03 * t * t
        if co.z > 0.66 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.03 * (co.z - 0.66) / 0.24
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.05, 0.30), (YT, 0.40), (YT, 0.86), (YT + 0.03, 0.905),
        (-1.56, 0.91), (0.55, 0.865), (1.50, 0.845), (2.10, 0.805), (2.165, 0.77),
        (YF, 0.46), (YF - 0.04, 0.30),
    ] + arco_caixa(EIXO_DIANT, 0.43, 0.30, pontos=15, expoente=3.0) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.43, 0.30, pontos=15, expoente=3.0))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.04, segmentos=3, ajuste=firmar, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # Paralamas quadrados alargados, na cor do carro.
    for yc in (EIXO_DIANT, EIXO_TRAS):
        fora = arco_caixa(yc, 0.50, 0.27, pontos=15, expoente=3.0)
        dentro = arco_caixa(yc, 0.43, 0.27, pontos=15, expoente=3.0)
        perfil_alarg = sem_repetidos(list(reversed(fora)) + dentro)
        for lado in (1, -1):
            a, b = sorted((lado * (W - 0.03), lado * (W + 0.05)))
            partes.append(solido_extrudado("alargador", perfil_alarg, a, b, M["pintura"],
                                           chanfro=0.014, segmentos=2, tampas_retas=True))

    # ---------------------------------------------- cabine de 4 portas
    cab = Cabine(0.86, Z_TETO, W * 0.97, W * 0.82)
    pb = [(0.55, 0.865), (0.02, Z_TETO)]
    vt = [(-1.57, 0.91), (-1.06, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.04))

    vid = Malha("vidros")
    dlo = [(0.50, 0.89), (0.06, 1.33), (-1.04, 1.33), (-1.45, 0.925)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["vedacao"], 0.011, 0.004)
    for jan in ([(0.42, 0.915), (0.08, 1.305), (-0.46, 1.305), (-0.46, 0.91)],
                [(-0.54, 0.91), (-0.54, 1.305), (-1.01, 1.305), (-1.33, 0.94)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.010, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, *pb, 0.045, 0.065, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.045, 0.065, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.06, 0.08, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.06, 0.08, 0.022, M["vedacao"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    # Faróis e grade acompanham a frente levemente inclinada (antes, retos,
    # ficavam soltos no alto). Com faróis personalizados, os de fábrica saem.
    def frente_y(z, d):
        return YF - (z - 0.46) * (0.015 / 0.31) + d

    def quad_inclinado(malha, x0, x1, z0, z1, d, m, espelhar_uv=False):
        u0, u1 = (0, 1) if espelhar_uv else (1, 0)
        pts = [(x0, frente_y(z0, d), z0), (x1, frente_y(z0, d), z0),
               (x1, frente_y(z1, d), z1), (x0, frente_y(z1, d), z1)]
        malha.face(pts[::-1], m, [(u0, 0), (u1, 0), (u1, 1), (u0, 1)][::-1])

    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.42, lado * 0.82))
        quad_inclinado(far, x0, x1, 0.58, 0.71, 0.004, M["farol"], espelhar_uv=(lado < 0))
    quad_inclinado(det, -0.40, 0.40, 0.59, 0.70, 0.003, M["grade"])
    partes.append(caixa("parachoque_d", (-0.88, 2.08, 0.40), (0.88, 2.25, 0.56), M["pintura"], 0.04))
    partes.append(caixa("defletor", (-0.89, 2.06, 0.17), (0.89, 2.27, 0.41), M["plastico"], 0.025))
    det.quad_frontal(-0.40, 0.40, 0.22, 0.36, 2.272, M["grade"])
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.56, lado * 0.80))
        partes.append(caixa("neblina", (x0, 2.25, 0.25), (x1, 2.274, 0.34), M["neblina"], 0.01))
        x0, x1 = sorted((lado * 0.60, lado * 0.80))
        det.quad_frontal(x0, x1, 0.47, 0.51, 2.252, M["ambar"])
    partes.append(caixa("suporte_placa", (-0.215, 2.248, 0.42), (0.215, 2.256, 0.55), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.425, 0.545, 2.258, M["placa"])

    # ---------------------------------------------- traseira
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.32, lado * 0.82))
        lan.quad_traseiro(x0, x1, 0.66, 0.80, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.32, 0.32, 0.66, 0.80, yl, M["painel"])
    det.quad_traseiro(0.48, 0.78, 0.82, 0.855, yl, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.88, -2.31, 0.40), (0.88, -2.15, 0.60), M["pintura"], 0.04))
    partes.append(caixa("difusor", (-0.88, -2.32, 0.20), (0.88, -2.14, 0.41), M["plastico"], 0.025))
    partes.append(caixa("recesso_placa", (-0.22, -2.316, 0.44), (0.22, -2.29, 0.57), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.445, 0.565, -2.318, M["placa"])
    for x in (0.48, 0.60):
        partes.append(cilindro("escapamento", (x, -2.24, 0.25), 0.032, 0.20, "Y", M["cromo"], 10))
    # Aba de porta-malas de fábrica.
    partes.append(solido_extrudado("aba", [(-1.98, 0.91), (-2.22, 0.905), (-2.24, 0.95), (-2.10, 0.935)],
                                   -0.80, 0.80, M["pintura"], chanfro=0.012, segmentos=2,
                                   tampas_retas=True))

    # ---------------------------------------------- laterais
    # juntas das portas, do capô e do porta-malas, coladas na lataria
    for y, z0, z1 in ((0.52, 0.34, 0.84), (-0.50, 0.34, 0.85), (-1.395, 0.80, 0.875)):
        lataria.friso_lateral(det, [(y, z0), (y, z1)], 0.008, M["junta"], desloc=0.002, passos=60)
    for x in (0.70, -0.70):
        lataria.friso_topo(det, [(x, 0.60), (x, 2.14)], 0.008, M["junta"], desloc=0.002, passos=40)
        lataria.friso_topo(det, [(x, -1.62), (x, -2.20)], 0.008, M["junta"], desloc=0.002, passos=20)
    for y in (0.60, -1.62):
        lataria.friso_topo(det, [(-0.70, y), (0.70, y)], 0.008, M["junta"], desloc=0.002, passos=10)
    partes += caixa_lados("saia", W - 0.02, W + 0.045, -0.78, 0.83, 0.20, 0.33, M["plastico"], 0.012)
    partes += caixa_lados("friso", W - 0.01, W + 0.012, -0.78, 0.83, 0.56, 0.585, M["plastico"], 0.004)
    # maçanetas em rebaixos; espelho nos retrovisores
    for y in (-0.22, -1.18):
        lataria.placa_lateral(det, y - 0.075, y + 0.075, 0.787, 0.833, M["junta"], 0.0015, uv=False)
        partes += lataria.peca_lateral("macaneta", y - 0.06, y + 0.06, 0.80, 0.82, 0.010, M["plastico"], 0.005)
    partes += caixa_lados("retrovisor", 0.80, 0.98, 0.40, 0.52, 0.90, 0.99, M["pintura"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.815, lado * 0.965))
        det.quad_traseiro(x0, x1, 0.912, 0.978, 0.396, M["cromo"])
    # pisca lateral colado no paralama (antes flutuava 5 cm para fora)
    lataria.placa_lateral(det, 1.84, 1.92, 0.62, 0.65, M["ambar"], 0.003, divisoes=(2, 2))
    # tampa do tanque, do lado direito
    lataria.placa_lateral(det, -2.10, -1.97, 0.66, 0.77, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -2.093, -1.977, 0.667, 0.763, M["pintura"], 0.003, uv=False, lados=(1,))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.42, yc + 0.42, 0.18, 0.72, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.84, yc - 0.40, yc + 0.40, 0.71, 0.74, M["chassi"], 0.0)
    for x in (-0.36, 0.10):
        partes.append(caixa("limpador", (x, 0.49, 0.875), (x + 0.42, 0.52, 0.895), M["plastico"], 0.004))
    partes.append(cilindro("antena", (-0.60, -1.90, 1.05), 0.004, 0.36, "Z", M["plastico"], 4))
    partes.append(caixa("chassi", (-0.72, -2.05, 0.20), (0.72, 2.05, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"],
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.5)
