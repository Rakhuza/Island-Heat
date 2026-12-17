"""Gera o Vetra Carcará, o sedã esportivo da Vetra.

Irmão esportivo do Sabiá, no espírito dos sedãs esportivos brasileiros de duas
portas do fim dos anos 80 e começo dos 90, derivados de hatches: mesma
plataforma e mesma frente, três volumes com porta-malas saliente, teto mais
baixo, para-brisa mais deitado, para-choques na cor do carro com defletor preto, faróis de neblina,
paralamas alargados, saias laterais, friso com filete vermelho, painel
traseiro fumê entre as lanternas, escape duplo e rodas de liga. Estilo PS2.

    blender --background --python ferramentas/blender/carros/gerar_vetra_carcara.py [-- --previa]
    (ou: python gerar_vetra_carcara.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/vetra_carcara.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "vetra_carcara"
COR_PINTURA = (0.70, 0.04, 0.04)
RODA_X = 0.80          # centro da roda (a física usa 0,82; o jogo compensa)
MEIA_LARGURA = 0.85
VERMELHO = (0.80, 0.03, 0.03)


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito: lente quadrada grande (fora) e auxiliar menor (dentro)."""
    w, h = 128, 64
    img = nova_img(w, h, (0.05, 0.05, 0.055))
    yy, xx = np.mgrid[0:h, 0:w]
    for x0, x1, y0, y1 in ((6, 62, 6, 58), (70, 122, 10, 54)):
        ret(img, x0, y0, x1, y1, (0.50, 0.51, 0.53))
        lente = (xx >= x0 + 3) & (xx < x1 - 3) & (yy >= y0 + 3) & (yy < y1 - 3)
        base = 0.60 + 0.28 * (1 - yy / h)
        img[lente, 0] = base[lente] * 0.94
        img[lente, 1] = base[lente] * 0.96
        img[lente, 2] = base[lente]
        prisma = lente & ((xx % 6 == 0) | (yy % 6 == 0))
        img[prisma, :3] *= 0.78
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        d = np.hypot(xx - cx, yy - cy)
        raio = (x1 - x0) * 0.32
        brilho = lente & (d < raio)
        img[brilho, :3] = np.clip(img[brilho, :3] + (1 - d[brilho, None] / raio) * 0.4, 0, 1)
    return img


def tex_grade():
    """Fenda estreita com o filete vermelho embaixo e o V no centro."""
    w, h = 256, 48
    img = nova_img(w, h, (0.025, 0.025, 0.03))
    for y in range(6, h - 12, 7):
        ret(img, 4, y, w - 4, y + 3, (0.12, 0.12, 0.13))
    ret(img, 0, h - 9, w, h - 4, VERMELHO)
    ret(img, 108, 8, 148, 36, (0.62, 0.63, 0.65))
    ret(img, 111, 11, 145, 33, (0.05, 0.05, 0.06))
    for i in range(14):
        ret(img, 115 + i, 14 + i * 1.2, 118 + i, 18 + i * 1.2, (0.78, 0.79, 0.8))
        ret(img, 138 - i, 14 + i * 1.2, 141 - i, 18 + i * 1.2, (0.78, 0.79, 0.8))
    ret(img, 0, 0, w, 2, (0.35, 0.35, 0.37))
    return img


def tex_tomada():
    """Tomada de ar: aletas horizontais (defletor e capô)."""
    w, h = 128, 32
    img = nova_img(w, h, (0.02, 0.02, 0.022))
    for y in range(3, h - 2, 5):
        ret(img, 2, y, w - 2, y + 2, (0.10, 0.10, 0.11))
    return img


def tex_lanterna():
    """Lanterna direita, fumê; de dentro para fora: ré, freio, seta."""
    w, h = 128, 64
    img = nova_img(w, h, (0.04, 0.03, 0.03))
    ret(img, 3, 3, 30, h - 3, (0.55, 0.55, 0.54))
    ret(img, 32, 3, 100, h - 3, (0.62, 0.03, 0.03))
    ret(img, 102, 3, w - 3, h - 3, (0.85, 0.36, 0.04))
    yy, xx = np.mgrid[0:h, 0:w]
    sulco = ((yy % 5) == 0) & (xx > 3) & (xx < w - 3)
    img[sulco, :3] *= 0.45
    img[yy < 12, :3] = np.clip(img[yy < 12, :3] * 1.25, 0, 1)
    return img


def tex_painel_traseiro():
    """Faixa fumê entre as lanternas, com VETRA em relevo claro."""
    w, h = 256, 64
    img = nova_img(w, h, (0.10, 0.015, 0.018))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((yy % 5) == 0), :3] *= 0.6
    img[yy < 14, :3] = np.clip(img[yy < 14, :3] * 1.5, 0, 1)
    x = (w - largura_texto("VETRA", 5, 2)) // 2
    texto(img, "VETRA", x, 15, 5, (0.70, 0.70, 0.72), 2)
    return img


def tex_seta():
    w, h = 32, 16
    img = nova_img(w, h, (0.95, 0.55, 0.1))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(xx % 4) == 0, :3] *= 0.75
    return img


def tex_roda():
    """Roda de liga com seis furos redondos e aba polida."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[r < 0.97, :3] = (0.78, 0.79, 0.81)                     # aba polida
    img[(r > 0.84) & (r < 0.87), :3] = (0.22, 0.22, 0.24)
    img[r < 0.84, :3] = (0.52, 0.53, 0.56)                     # cinza da liga
    for i in range(6):
        a = i * math.pi / 3
        px, py = c + math.cos(a) * 0.56 * c, c + math.sin(a) * 0.56 * c
        d = np.hypot(xx - px, yy - py) / c
        img[d < 0.21, :3] = (0.025, 0.025, 0.025)
        borda = (d >= 0.21) & (d < 0.25)
        img[borda, :3] = (0.36, 0.36, 0.38)
    img[r < 0.24, :3] = (0.70, 0.71, 0.73)
    img[(r > 0.21) & (r < 0.24), :3] = (0.30, 0.30, 0.32)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        px, py = c + math.cos(a) * 0.14 * c, c + math.sin(a) * 0.14 * c
        img[np.hypot(xx - px, yy - py) < 2.4, :3] = (0.15, 0.15, 0.17)
    luz = (r < 0.84) & (yy < c * 0.7)
    img[luz, :3] = np.clip(img[luz, :3] + 0.08, 0, 1)
    img[np.hypot(xx - c, yy - c) < 4, :3] = VERMELHO
    return img


def tex_letreiro_carcara():
    img = tex_letreiro("CARCARA 2.0")
    acento_agudo(img, 6, 4)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("carcara_farol", tex_farol(), pasta),
        "grade": salvar_png("carcara_grade", tex_grade(), pasta),
        "tomada": salvar_png("carcara_tomada", tex_tomada(), pasta),
        "lanterna": salvar_png("carcara_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("carcara_painel_traseiro", tex_painel_traseiro(), pasta),
        "seta": salvar_png("carcara_seta", tex_seta(), pasta),
        "placa": salvar_png("carcara_placa", tex_placa("IHT-1991"), pasta),
        "modelo": salvar_png("carcara_letreiro", tex_letreiro_carcara(), pasta),
        "roda": salvar_png("carcara_roda", tex_roda(), pasta),
        "pneu": salvar_png("carcara_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("carcara_flanco", tex_flanco("ASFALTEC SPORT 185-60 R14"), pasta),
    }
    # vermelho sólido com verniz (pouco metal)
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.1, aspereza_pintura=0.28)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.3, 0.5, T["grade"]),
        "tomada": material("tomada", (1, 1, 1), 0.1, 0.8, T["tomada"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "painel": material("painel_traseiro", (1, 1, 1), 0.2, 0.2, T["painel"]),
        "seta": material("seta", (1, 1, 1), 0.1, 0.2, T["seta"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "modelo": material("letreiro_carcara", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.7, 0.3, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "filete": material("filete_vermelho", VERMELHO, 0.2, 0.4),
        "neblina": material("neblina", (0.95, 0.88, 0.55), 0.2, 0.1, emissao=0.5),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []
    W = MEIA_LARGURA

    # ---------------------------------------------- carroceria inferior
    # Um pouco mais baixa que a do Sabiá e com o nariz em cunha.
    # Atrás das portas, o porta-malas sobe de leve até a ponta.
    perfil = sem_repetidos([
        (-2.21, 0.29), (-2.255, 0.37), (-2.265, 0.87), (-2.235, 0.935),
        (-1.62, 0.905), (0.78, 0.90), (1.35, 0.86), (1.95, 0.76), (2.00, 0.735),
        (2.015, 0.37), (1.97, 0.28),
    ] + arco_caixa(EIXO_DIANT, 0.41, 0.28, pontos=15) + [(0.84, 0.23), (-0.80, 0.23)]
        + arco_caixa(EIXO_TRAS, 0.41, 0.29, pontos=15))

    def ajuste_inferior(co):
        if co.y > 1.78:
            t = (co.y - 1.78) / 0.25
            co.x *= 1.0 - 0.07 * t * t
        if co.y < -2.04:
            t = (-2.04 - co.y) / 0.23
            co.x *= 1.0 - 0.04 * t * t
        if co.z > 0.60 and abs(co.x) > 0.5:
            co.x *= 1.0 - 0.035 * (co.z - 0.60) / 0.30
        return co

    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.045, segmentos=3, ajuste=ajuste_inferior, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine (mais baixa e deitada)
    # Teto mais curto que o do hatch; o vidro traseiro desce até o porta-malas.
    cab = Cabine(0.895, 1.33, 0.80, 0.66)
    partes.append(cab.solido([(0.78, 0.90), (0.08, 1.33), (-1.10, 1.33), (-1.62, 0.905)],
                             M["pintura"], chanfro=0.045))

    # Vidros com borracha, como no Sabiá.
    vid = Malha("vidros")
    dlo = [(0.745, 0.92), (0.155, 1.29), (-1.05, 1.29), (-1.44, 0.92)]
    porta = [(0.67, 0.95), (0.215, 1.255), (-0.30, 1.255), (-0.30, 0.95)]
    quarto = [(-0.42, 0.95), (-0.42, 1.255), (-0.99, 1.255), (-1.33, 0.95)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["vedacao"], 0.011, 0.004)
    for jan in (porta, quarto):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.010, M["vedacao"], 0.012, 0.007)
    para_brisa = ((0.78, 0.90), (0.08, 1.33))
    vigia = ((-1.62, 0.905), (-1.10, 1.33))
    cab.vidro_inclinado(vid, *para_brisa, 0.045, 0.07, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *para_brisa, 0.045, 0.07, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, *vigia, 0.06, 0.09, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, *vigia, 0.06, 0.09, 0.022, M["vedacao"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    yf = 2.032
    partes.append(caixa("painel_frontal", (-0.78, 1.995, 0.53), (0.78, 2.025, 0.715), M["plastico"], 0.008))
    det.quad_frontal(-0.37, 0.37, 0.565, 0.68, yf - 0.004, M["grade"])
    aro_retangular(det, -0.37, 0.37, 0.565, 0.68, 2.025, 0.009, 0.005, M["plastico"])
    # Faróis duplos num aro cromado, por dentro da máscara dos personalizados
    # (x 0,397-0,773, z 0,542-0,703).
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.4025, lado * 0.7675))
        far.quad_frontal(x0, x1, 0.5475, 0.6975, 2.029, M["farol"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.5475, 0.6975, 2.025, 0.012, 0.0025, M["cromo"])

    # Para-choque na cor do carro, com defletor preto e faróis de neblina.
    partes.append(caixa("parachoque_d", (-0.87, 1.96, 0.30), (0.87, 2.085, 0.47), M["pintura"], 0.04))
    partes += caixa_lados("parachoque_d_lat", 0.83, 0.89, 1.74, 2.05, 0.30, 0.46, M["pintura"], 0.015)
    partes.append(caixa("defletor_d", (-0.86, 1.95, 0.17), (0.86, 2.10, 0.305), M["plastico"], 0.02))
    partes += caixa_lados("defletor_d_lat", 0.82, 0.875, 1.76, 2.06, 0.18, 0.30, M["plastico"], 0.012)
    det.quad_frontal(-0.46, 0.46, 0.195, 0.27, 2.102, M["tomada"])
    for lado in (1, -1):
        x = lado * 0.63
        partes.append(cilindro("neblina_aro", (x, 2.083, 0.385), 0.062, 0.02, "Y", M["plastico"], 14))
        partes.append(cilindro("neblina", (x, 2.091, 0.385), 0.05, 0.01, "Y", M["neblina"], 14))
        xs0, xs1 = sorted((lado * 0.30, lado * 0.50))
        det.quad_frontal(xs0, xs1, 0.415, 0.45, 2.087, M["seta"])
    partes.append(caixa("suporte_placa", (-0.215, 2.083, 0.305), (0.215, 2.092, 0.455), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.315, 0.445, 2.094, M["placa"])

    # Tomadas no capô.
    def z_capo(y):
        return 0.86 - (y - 1.35) * (0.10 / 0.60)

    # Tomadas no capô: a grelha no fundo de uma moldura preta que sai do capô.
    for x0, x1 in ((-0.42, -0.16), (0.16, 0.42)):
        y0, y1 = 1.43, 1.63

        def p(x, y, d):
            loc, nor = lataria.topo(x, y)
            return loc + nor * d

        b = 0.022
        fora = [(x0 - b, y0 - b), (x1 + b, y0 - b), (x1 + b, y1 + b), (x0 - b, y1 + b)]
        dentro = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        cima = Vector((0, 0, 1))
        topo_f = [p(x, y, 0.016) for x, y in fora]
        topo_d = [p(x, y, 0.016) for x, y in dentro]
        fundo = [p(x, y, 0.004) for x, y in dentro]
        base = [p(x, y, 0.0) for x, y in fora]
        moldura_anel(det, topo_f, topo_d, M["plastico"], cima)
        for anel_a, anel_b, sentido in ((base, topo_f, 1), (fundo, topo_d, -1)):
            centro = sum(anel_a, Vector()) / 4
            for i in range(4):
                j = (i + 1) % 4
                q = [anel_a[i], anel_a[j], anel_b[j], anel_b[i]]
                f = det.face(q, M["plastico"])
                sai = ((q[0] + q[1]) / 2 - centro) * sentido
                if (q[1] - q[0]).cross(q[3] - q[0]).dot(sai) < 0:
                    f.normal_flip()
        f = det.face(fundo, M["tomada"], [(0, 0), (1, 0), (1, 1), (0, 1)])
        if (fundo[1] - fundo[0]).cross(fundo[3] - fundo[0]).z < 0:
            f.normal_flip()

    # ---------------------------------------------- traseira
    yt = -2.277
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.36, lado * 0.80))
        lan.quad_traseiro(x0, x1, 0.56, 0.78, yt, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.36, 0.36, 0.56, 0.78, yt, M["painel"])
    partes.append(caixa("moldura_lanternas", (-0.815, -2.274, 0.545), (0.815, -2.259, 0.795), M["plastico"], 0.005))
    det.quad_traseiro(0.42, 0.80, 0.80, 0.835, -2.274, M["modelo"])

    partes.append(caixa("parachoque_t", (-0.87, -2.35, 0.30), (0.87, -2.23, 0.46), M["pintura"], 0.04))
    partes += caixa_lados("parachoque_t_lat", 0.83, 0.89, -2.32, -1.70, 0.30, 0.45, M["pintura"], 0.015)
    partes.append(caixa("defletor_t", (-0.86, -2.365, 0.19), (0.86, -2.24, 0.305), M["plastico"], 0.02))
    partes += caixa_lados("defletor_t_lat", 0.82, 0.875, -2.33, -1.72, 0.20, 0.30, M["plastico"], 0.012)
    partes.append(caixa("suporte_placa_t", (-0.215, -2.36, 0.305), (0.215, -2.348, 0.455), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.315, 0.445, -2.362, M["placa"])
    for x in (-0.40, -0.52):
        partes.append(cilindro("escapamento", (x, -2.35, 0.215), 0.036, 0.24, "Y", M["cromo"], 10))
        partes.append(cilindro("escapamento_boca", (x, -2.471, 0.215), 0.026, 0.004, "Y", M["chassi"], 10))

    # ---------------------------------------------- laterais
    # Paralamas alargados em plástico preto.
    for yc, zb in ((EIXO_DIANT, 0.25), (EIXO_TRAS, 0.26)):
        fora = arco_caixa(yc, 0.475, zb, pontos=15)
        dentro = arco_caixa(yc, 0.41, zb, pontos=15)
        perfil_alarg = sem_repetidos(list(reversed(fora)) + dentro)
        for lado in (1, -1):
            a, b = sorted((lado * (W - 0.03), lado * (W + 0.035)))
            partes.append(solido_extrudado("alargador", perfil_alarg, a, b, M["plastico"],
                                           chanfro=0.012, segmentos=2, tampas_retas=True))
    partes += caixa_lados("saia", W - 0.02, W + 0.035, -0.78, 0.83, 0.20, 0.33, M["plastico"], 0.012)
    partes += caixa_lados("friso_lat", W - 0.01, W + 0.02, -0.76, 0.81, 0.43, 0.52, M["plastico"], 0.008)
    partes += caixa_lados("filete", W + 0.018, W + 0.024, -0.74, 0.79, 0.468, 0.478, M["filete"], 0.0)
    # juntas das portas, do capô e do porta-malas, coladas na lataria
    for y in (0.80, -0.40):
        lataria.friso_lateral(det, [(y, 0.335), (y, 0.865)], 0.008, M["junta"], desloc=0.002, passos=80)
    for x in (0.745, -0.745):
        lataria.friso_topo(det, [(x, 0.85), (x, 1.93)], 0.008, M["junta"], passos=8)
        lataria.friso_topo(det, [(x, -1.67), (x, -2.20)], 0.008, M["junta"], passos=6)
    for y in (0.85, -1.67):
        lataria.friso_topo(det, [(-0.745, y), (0.745, y)], 0.008, M["junta"], passos=4)
    # maçaneta embutida num rebaixo, repetidor de seta no paralama
    lataria.placa_lateral(det, -0.375, -0.205, 0.775, 0.835, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.36, -0.22, 0.79, 0.82, 0.012, M["plastico"])
    lataria.placa_lateral(det, 1.835, 1.895, 0.58, 0.615, M["seta"], 0.003)
    # retrovisor esportivo, na cor do carro, com o espelho
    partes += caixa_lados("retrovisor_base", 0.76, 0.80, 0.56, 0.66, 0.90, 0.96, M["plastico"], 0.008)
    partes += caixa_lados("retrovisor", 0.78, 0.96, 0.52, 0.64, 0.94, 1.03, M["pintura"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.795, lado * 0.945))
        det.quad_traseiro(x0, x1, 0.955, 1.015, 0.516, M["cromo"])
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.46, yc + 0.46, 0.18, 0.74, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.80, yc - 0.46, yc + 0.46, 0.70, 0.73, M["chassi"], 0.0)
    partes += caixa_lados("calha", cab.meia_teto - 0.005, cab.meia_teto + 0.02, -1.08, 0.05,
                          cab.z_teto - 0.035, cab.z_teto - 0.01, M["plastico"], 0.004)
    # tampa do tanque, do lado direito
    lataria.placa_lateral(det, -1.965, -1.815, 0.655, 0.785, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -1.958, -1.822, 0.662, 0.778, M["pintura"], 0.003, uv=False, lados=(1,))
    for x in (-0.32, 0.18):
        partes.append(caixa("limpador", (x, 0.70, 0.915), (x + 0.42, 0.73, 0.935), M["plastico"], 0.004))
    partes.append(caixa("assoalho", (-0.80, -2.19, 0.19), (0.80, 1.95, 0.23), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"],
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.5)
