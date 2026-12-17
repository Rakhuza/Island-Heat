"""Gera a Vetra Seriema, a picape compacta da Vetra.

Derivada do Sabiá, no espírito das picapes pequenas brasileiras dos anos 80 e
90: a mesma frente (faróis retangulares, grade e para-choques pretos), cabine
simples, caçamba com tampa estampada, santantônio preto, protetores de
caçamba, para-barros e rodas de aço pretas. Estilo PS2.

A frente repete as medidas do Sabiá, para os faróis personalizados dele
servirem também aqui.

    blender --background --python ferramentas/blender/carros/gerar_vetra_seriema.py [-- --previa]
    (ou: python gerar_vetra_seriema.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/vetra_seriema.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import gerar_vetra_sabia as sabia  # noqa: E402

NOME = "vetra_seriema"
COR_PINTURA = (0.20, 0.34, 0.22)
RODA_X = 0.79          # centro da roda (a física usa 0,82; o jogo compensa)
MEIA_LARGURA = 0.85
Y_CABINE = -0.62       # onde a cabine termina e a caçamba começa
PAREDE = 0.05          # espessura das laterais da caçamba


# ------------------------------------------------------------------ texturas

def tex_lanterna():
    """Lanterna direita, vertical; de cima para baixo: seta, freio, ré."""
    w, h = 64, 128
    img = nova_img(w, h, (0.05, 0.05, 0.05))
    ret(img, 3, 3, w - 3, 34, (0.95, 0.45, 0.05))
    ret(img, 3, 37, w - 3, 98, (0.75, 0.05, 0.04))
    ret(img, 3, 101, w - 3, h - 3, (0.80, 0.80, 0.78))
    yy, xx = np.mgrid[0:h, 0:w]
    sulco = ((xx % 6) == 0) & (yy > 3) & (yy < h - 3)
    img[sulco, :3] *= 0.6
    img[xx < 12, :3] = np.clip(img[xx < 12, :3] * 1.2, 0, 1)
    return img


def tex_tampa():
    """VETRA estampado na tampa da caçamba (letras claras com sombra)."""
    w, h = 256, 48
    img = nova_img(w, h, (0, 0, 0))
    img[..., 3] = 0.0
    x = (w - largura_texto("VETRA", 6, 3)) // 2
    texto(img, "VETRA", x + 2, 8, 6, (0.05, 0.05, 0.05), 3)
    texto(img, "VETRA", x, 6, 6, (0.80, 0.81, 0.83), 3)
    return img


def tex_roda():
    """Roda de aço pintada de preto, com furos e cubo cromado."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    img[r < 1.0, :3] = (0.05, 0.05, 0.05)
    img[r < 0.97, :3] = (0.11, 0.11, 0.12)
    img[(r > 0.88) & (r < 0.97), :3] = (0.16, 0.16, 0.17)
    img[(r > 0.78) & (r < 0.81), :3] = (0.06, 0.06, 0.07)
    furos = (r > 0.55) & (r < 0.70) & (np.cos(ang * 6) > 0.6)
    img[furos, :3] = (0.02, 0.02, 0.02)
    img[r < 0.40, :3] = (0.72, 0.73, 0.75)
    img[(r > 0.36) & (r < 0.40), :3] = (0.35, 0.35, 0.37)
    luz = (r < 0.36) & (yy < c)
    img[luz, :3] = np.clip(img[luz, :3] + 0.12, 0, 1)
    for i in range(5):
        a = i * 2 * math.pi / 5
        px, py = c + math.cos(a) * 0.25 * c, c + math.sin(a) * 0.25 * c
        img[np.hypot(xx - px, yy - py) < 3.0, :3] = (0.25, 0.25, 0.27)
    return img


def tex_letreiro_seriema():
    return tex_letreiro("SERIEMA 1.6")


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("seriema_farol", sabia.tex_farol(), pasta),
        "grade": salvar_png("seriema_grade", sabia.tex_grade(), pasta),
        "lanterna": salvar_png("seriema_lanterna", tex_lanterna(), pasta),
        "seta": salvar_png("seriema_seta", sabia.tex_seta_dianteira(), pasta),
        "placa": salvar_png("seriema_placa", tex_placa("IHT-1989"), pasta),
        "tampa": salvar_png("seriema_tampa", tex_tampa(), pasta),
        "modelo": salvar_png("seriema_letreiro", tex_letreiro_seriema(), pasta),
        "roda": salvar_png("seriema_roda", tex_roda(), pasta),
        "pneu": salvar_png("seriema_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("seriema_flanco", tex_flanco("CAICARA MISTO 175-70 R13"), pasta),
    }
    # verde sólido de época, com verniz (pouco metal)
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.1, aspereza_pintura=0.3)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.3, 0.5, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "seta": material("seta", (1, 1, 1), 0.1, 0.2, T["seta"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "tampa": material("letreiro_tampa", (1, 1, 1), 0.6, 0.3, T["tampa"], recorte=True),
        "modelo": material("letreiro_seriema", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.5, 0.45, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []
    W = MEIA_LARGURA

    def afinar(co):
        """Cantos chanfrados em planta e flanco levemente para dentro, como no Sabiá."""
        if co.y > 1.78:
            t = (co.y - 1.78) / 0.26
            co.x *= 1.0 - 0.07 * t * t
        if co.y < -1.75:
            t = (-1.75 - co.y) / 0.24
            co.x *= 1.0 - 0.04 * t * t
        if co.z > 0.62 and abs(co.x) > 0.5:
            co.x *= 1.0 - 0.035 * (co.z - 0.62) / 0.31
        return co

    # ---------------------------------------------- carroceria dianteira (maciça)
    perfil_frente = sem_repetidos([
        (Y_CABINE, 0.24), (Y_CABINE, 0.925),
        (0.80, 0.925), (1.30, 0.895), (1.96, 0.80), (2.02, 0.775),
        (2.035, 0.38), (1.99, 0.29),
    ] + arco_caixa(EIXO_DIANT, 0.42, 0.29, pontos=15) + [(0.84, 0.24)])
    dianteira = solido_extrudado("dianteira", perfil_frente, -W, W, M["pintura"],
                                 chanfro=0.045, segmentos=3, ajuste=afinar, tampas_retas=True)
    partes.append(dianteira)

    # ---------------------------------------------- caçamba
    # Laterais finas com a caixa de roda; o vão entre elas é a caçamba.
    perfil_lateral = sem_repetidos([
        (-1.93, 0.30), (-1.975, 0.38), (-1.985, 0.90), (-1.955, 0.925),
        (Y_CABINE + 0.01, 0.925), (Y_CABINE + 0.01, 0.24), (-0.80, 0.24),
    ] + arco_caixa(EIXO_TRAS, 0.42, 0.30, pontos=15))
    laterais = []
    for lado in (1, -1):
        a, b = sorted((lado * (W - PAREDE), lado * W))
        laterais.append(solido_extrudado("lateral_cacamba", perfil_lateral, a, b, M["pintura"],
                                         chanfro=0.015, segmentos=2, ajuste=afinar, tampas_retas=True))
    partes += laterais
    lataria = Superficie(dianteira, *laterais)
    xi = W - PAREDE                                   # face interna das laterais
    yt = -1.985
    # Assoalho (passa por dentro das rodas só onde não há caixa de roda).
    partes.append(caixa("assoalho_cacamba", (-0.58, yt + 0.04, 0.53), (0.58, Y_CABINE, 0.60), M["pintura"], 0.0))
    for y0, y1 in ((yt + 0.04, EIXO_TRAS - 0.44), (EIXO_TRAS + 0.44, Y_CABINE)):
        partes += caixa_lados("assoalho_lat", 0.58, xi + 0.01, y0, y1, 0.53, 0.60, M["pintura"], 0.0)
    partes.append(caixa("forro", (-0.58, yt + 0.06, 0.60), (0.58, Y_CABINE - 0.02, 0.607), M["plastico"], 0.0))
    for x in (-0.36, -0.12, 0.12, 0.36):
        partes.append(caixa("nervura", (x - 0.02, yt + 0.07, 0.607), (x + 0.02, Y_CABINE - 0.03, 0.62), M["plastico"], 0.004))
    # Caixas de roda dentro da caçamba.
    partes += caixa_lados("caixa_roda", 0.58, xi + 0.01, EIXO_TRAS - 0.44, EIXO_TRAS + 0.44, 0.74, 0.79, M["pintura"], 0.012)
    partes += caixa_lados("caixa_roda_int", 0.56, 0.585, EIXO_TRAS - 0.44, EIXO_TRAS + 0.44, 0.55, 0.79, M["pintura"], 0.008)
    # Tampa traseira e saia abaixo dela.
    partes.append(caixa("tampa", (-xi, yt, 0.60), (xi, yt + 0.045, 0.915), M["pintura"], 0.012))
    partes.append(caixa("saia_traseira", (-W + 0.01, yt + 0.01, 0.30), (W - 0.01, yt + 0.07, 0.61), M["pintura"], 0.02))
    partes.append(caixa("macaneta_tampa", (-0.10, yt - 0.012, 0.84), (0.10, yt + 0.005, 0.875), M["plastico"], 0.006))
    # Protetores sobre as laterais e a tampa.
    partes += caixa_lados("protetor", xi - 0.012, W + 0.006, yt + 0.02, Y_CABINE + 0.01, 0.92, 0.945, M["plastico"], 0.006)
    partes.append(caixa("protetor_tampa", (-xi, yt - 0.005, 0.91), (xi, yt + 0.05, 0.935), M["plastico"], 0.006))

    # ---------------------------------------------- cabine simples
    cab = Cabine(0.915, 1.37, 0.80, 0.68)
    traseira_cab = [(-0.48, 1.37), (-0.60, 0.925)]
    partes.append(cab.solido([(0.80, 0.915), (0.20, 1.37)] + traseira_cab, M["pintura"], chanfro=0.045))

    # Vidros com borracha, como no Sabiá.
    vid = Malha("vidros")
    dlo = [(0.79, 0.935), (0.245, 1.33), (-0.43, 1.33), (-0.535, 0.935)]
    porta = [(0.70, 0.965), (0.255, 1.295), (-0.40, 1.295), (-0.49, 0.965)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["vedacao"], 0.011, 0.004)
    cab.janela_lateral(vid, porta, M["vidro"], 0.007)
    cabine_moldura_lateral(cab, vid, porta, 0.010, M["vedacao"], 0.012, 0.007)
    para_brisa = ((0.80, 0.915), (0.20, 1.37))
    vigia = ((-0.60, 0.925), (-0.48, 1.37))
    cab.vidro_inclinado(vid, *para_brisa, 0.045, 0.07, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *para_brisa, 0.045, 0.07, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, *vigia, 0.14, 0.12, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, *vigia, 0.14, 0.12, 0.02, M["vedacao"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente (medidas do Sabiá)
    yf = 2.042
    partes.append(caixa("painel_frontal", (-0.78, 2.005, 0.53), (0.78, 2.035, 0.745), M["plastico"], 0.008))
    det.quad_frontal(-0.38, 0.38, 0.555, 0.725, yf - 0.005, M["grade"])
    aro_retangular(det, -0.38, 0.38, 0.555, 0.725, 2.035, 0.009, 0.006, M["plastico"])
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.4105, lado * 0.7645))
        far.quad_frontal(x0, x1, 0.5505, 0.7295, 2.037, M["farol"])
        aro_retangular(det, x0, x1, 0.5505, 0.7295, 2.035, 0.011, 0.0028, M["cromo"])
    partes.append(caixa("parachoque_d", (-0.875, 1.97, 0.23), (0.875, 2.09, 0.46), M["plastico"], 0.04))
    partes += caixa_lados("parachoque_d_lat", 0.84, 0.895, 1.72, 2.06, 0.24, 0.45, M["plastico"], 0.015)
    for lado in (1, -1):
        xs0, xs1 = sorted((lado * 0.55, lado * 0.78))
        det.quad_frontal(xs0, xs1, 0.36, 0.42, 2.092, M["seta"])
    for x0, x1 in ((-0.88, -0.23), (0.23, 0.88)):
        partes.append(caixa("friso_d", (x0, 2.085, 0.30), (x1, 2.10, 0.325), M["borracha"], 0.004))
    partes.append(caixa("suporte_placa", (-0.215, 2.085, 0.265), (0.215, 2.095, 0.415), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.275, 0.405, 2.097, M["placa"])
    partes.append(caixa("gancho", (-0.62, 2.07, 0.20), (-0.54, 2.13, 0.24), M["chassi"], 0.008))

    # ---------------------------------------------- traseira
    yl = yt - 0.003
    lan = Malha("lanternas")
    # Lanternas num aro preto, por dentro da máscara das personalizadas
    # (x 0,557-0,773, z 0,617-0,863).
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.565, lado * 0.765))
        lan.quad_traseiro(x0, x1, 0.625, 0.855, yl, M["lanterna"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.625, 0.855, yt, 0.006, 0.005, M["plastico"], frente=False)
    det.quad_traseiro(-0.36, 0.36, 0.66, 0.80, yl, M["tampa"])
    det.quad_traseiro(0.26, 0.54, 0.615, 0.645, yl, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.875, -2.07, 0.23), (0.875, -1.95, 0.45), M["plastico"], 0.04))
    partes += caixa_lados("parachoque_t_lat", 0.84, 0.895, -2.04, -1.70, 0.24, 0.44, M["plastico"], 0.015)
    partes.append(caixa("degrau", (-0.30, -2.10, 0.40), (0.30, -2.06, 0.45), M["borracha"], 0.006))
    partes.append(caixa("suporte_placa_t", (-0.215, -2.075, 0.255), (0.215, -2.066, 0.395), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.265, 0.385, -2.078, M["placa"])
    partes.append(cilindro("escapamento", (0.52, -2.00, 0.21), 0.032, 0.22, "Y", M["chassi"], 8))

    # ---------------------------------------------- laterais
    partes += caixa_lados("friso_lat", W - 0.01, W + 0.018, -0.80, 0.89, 0.47, 0.535, M["borracha"], 0.008)
    # juntas das portas, da cabine com a caçamba e do capô, coladas na lataria
    for y in (0.86, -0.55):
        lataria.friso_lateral(det, [(y, 0.29), (y, 0.885)], 0.008, M["junta"], desloc=0.002, passos=80)
    lataria.friso_lateral(det, [(Y_CABINE - 0.004, 0.29), (Y_CABINE - 0.004, 0.91)], 0.010, M["junta"],
                          desloc=0.002, passos=80)
    for x in (0.745, -0.745):
        lataria.friso_topo(det, [(x, 0.87), (x, 1.96)], 0.008, M["junta"], passos=8)
    lataria.friso_topo(det, [(-0.745, 0.87), (0.745, 0.87)], 0.008, M["junta"], passos=4)
    # maçaneta embutida num rebaixo, repetidor de seta no paralama
    lataria.placa_lateral(det, -0.495, -0.325, 0.785, 0.845, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.48, -0.34, 0.80, 0.83, 0.012, M["plastico"])
    lataria.placa_lateral(det, 1.835, 1.905, 0.595, 0.635, M["seta"], 0.003)
    # retrovisor: carcaça, pé na porta e espelho
    partes += caixa_lados("retrovisor", 0.80, 0.97, 0.56, 0.68, 0.955, 1.065, M["plastico"], 0.028)
    partes += caixa_lados("retrovisor_pe", 0.76, 0.82, 0.60, 0.665, 0.93, 0.99, M["plastico"], 0.01)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.815, lado * 0.955))
        det.quad_traseiro(x0, x1, 0.97, 1.05, 0.556, M["cromo"])
    # ganchos de amarração por dentro da caçamba
    for y in (-0.80, -1.80):
        for lado in (1, -1):
            x0, x1 = sorted((lado * (xi - 0.025), lado * (xi + 0.002)))
            partes.append(caixa("gancho_amarracao", (x0, y - 0.04, 0.84), (x1, y + 0.04, 0.87), M["cromo"], 0.006))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.45, yc + 0.45, 0.18, 0.75, M["chassi"], 0.0)
        partes += caixa_lados("para_barro", 0.70, 0.86, yc - 0.50, yc - 0.47, 0.13, 0.34, M["borracha"], 0.004)
    partes += caixa_lados("paralama_teto", 0.60, 0.80, EIXO_DIANT - 0.45, EIXO_DIANT + 0.45, 0.71, 0.74, M["chassi"], 0.0)
    partes += caixa_lados("calha", cab.meia_teto - 0.005, cab.meia_teto + 0.02, -0.45, 0.17,
                          cab.z_teto - 0.035, cab.z_teto - 0.01, M["plastico"], 0.004)
    # tampa do tanque, do lado direito
    lataria.placa_lateral(det, -1.005, -0.855, 0.735, 0.855, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -0.998, -0.862, 0.742, 0.848, M["pintura"], 0.003, uv=False, lados=(1,))
    for x in (-0.32, 0.18):
        partes.append(caixa("limpador", (x, 0.72, 0.93), (x + 0.42, 0.75, 0.95), M["plastico"], 0.004))
    partes.append(caixa("assoalho", (-0.80, -1.90, 0.20), (0.80, 1.95, 0.24), M["chassi"], 0.0))

    # ---------------------------------------------- santantônio
    ys = Y_CABINE - 0.10
    for lado in (1, -1):
        x = lado * 0.72
        partes.append(cilindro("santantonio_pe", (x, ys, 1.11), 0.028, 0.37, "Z", M["chassi"], 10))
        partes.append(caixa("santantonio_base", (x - 0.05, ys - 0.05, 0.935), (x + 0.05, ys + 0.05, 0.955), M["chassi"], 0.004))
    partes.append(cilindro("santantonio_barra", (0, ys, 1.295), 0.028, 1.50, "X", M["chassi"], 10))
    diag = cilindro("santantonio_diag", (0, ys, 1.11), 0.022, 1.49, "X", M["chassi"], 8)
    diag.rotation_euler = (0, math.radians(90 - 14.4), 0)
    partes.append(diag)

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"],
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.2)
