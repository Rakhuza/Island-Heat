"""Gera o Steiner Basalt, a perua executiva da Steiner.

Perua alemã de quatro portas do começo dos anos 90, rápida e discreta (um
sleeper de luxo): linhas lisas e retas, faróis largos de lente única com a
grade estreita de moldura cromada no meio, para-choques na cor do carro
com a parte de baixo e o revestimento das portas em cinza, área envidraçada
contínua com colunas pretas, barras de teto pretas, tampa traseira quase em
pé, lanternas largas, escape duplo discreto e rodas de disco com furos.
Estilo PS2.

A aba de teto e o kit aerodinâmico são peças de estilo (categoria
aerofólio). Usa o pneu do Sabiá.

    blender --background --python ferramentas/blender/carros/gerar_steiner_basalt.py [-- --previa]
    (ou: python gerar_steiner_basalt.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/steiner_basalt.glb
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "steiner_basalt"
COR_PINTURA = (0.12, 0.13, 0.14)    # antracite metálico
RODA_X = 0.79
W = 0.87
Z_TETO = 1.42
YF = 2.30
YT = -2.36


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito de lente única: refletor duplo e pisca âmbar por fora."""
    w, h = 176, 48
    img = nova_img(w, h, (0.05, 0.05, 0.06))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx >= 3) & (xx < 140) & (yy >= 3) & (yy < h - 3)
    base = 0.66 + 0.22 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.94
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & (yy % 4 == 0), :3] *= 0.88
    for cx in (40, 104):
        d = np.hypot((xx - cx) * 0.8, yy - 24)
        refl = lente & (d < 20)
        img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 20) * 0.28, 0, 1)
    ret(img, 72, 3, 74, h - 3, (0.40, 0.40, 0.42))
    ret(img, 143, 3, w - 3, h - 3, (0.88, 0.52, 0.10))
    img[(xx > 143) & (yy % 4 == 0), :3] *= 0.8
    return img


def tex_grade():
    """Grade estreita: moldura cromada, lâminas verticais e o emblema redondo."""
    w, h = 128, 40
    img = nova_img(w, h, (0.10, 0.10, 0.11))
    ret(img, 30, 2, 98, h - 2, (0.84, 0.85, 0.87))
    ret(img, 33, 5, 95, h - 5, (0.02, 0.02, 0.025))
    for x in range(36, 93, 5):
        ret(img, x, 5, x + 2, h - 5, (0.62, 0.63, 0.65))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 63.5, yy - 19.5)
    img[d < 11] = (0.86, 0.87, 0.89, 1)
    img[d < 9] = (0.08, 0.12, 0.30, 1)
    img[(d < 9) & (np.abs(xx - 63.5) < 1.5)] = (0.88, 0.89, 0.91, 1)
    img[(d < 9) & (np.abs(yy - 19.5) < 1.5)] = (0.88, 0.89, 0.91, 1)
    return img


def tex_lanterna():
    """Lanterna direita nervurada; de dentro para fora: ré, freio e seta, em faixas."""
    w, h = 160, 64
    img = nova_img(w, h, (0.06, 0.02, 0.02))
    ret(img, 3, 3, w - 3, 22, (0.78, 0.40, 0.06))
    ret(img, 3, 24, w - 3, 42, (0.80, 0.80, 0.78))
    ret(img, 3, 44, w - 3, h - 3, (0.58, 0.03, 0.03))
    ret(img, 3, 3, 40, h - 3, (0.58, 0.03, 0.03))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(xx % 6 == 0) & (yy > 2) & (yy < h - 2), :3] *= 0.6
    return img


def tex_painel_traseiro():
    w, h = 256, 32
    img = nova_img(w, h, (0.05, 0.05, 0.055))
    x = (w - largura_texto("STEINER", 3, 3)) // 2
    texto(img, "STEINER", x, 6, 3, (0.80, 0.80, 0.82), 3)
    return img


def tex_roda():
    """Roda de disco liso prata com oito furos redondos e cubo com o emblema."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    aro = r < 0.225 / 0.325
    img[aro, :3] = (0.70, 0.71, 0.73)
    for i in range(8):
        a = i * np.pi / 4
        fx, fy = c + np.cos(a) * 0.43 * c, c + np.sin(a) * 0.43 * c
        furo = np.hypot(xx - fx, yy - fy) < 0.12 * c
        img[furo, :3] = (0.06, 0.06, 0.06)
    img[aro & (r > 0.62), :3] = (0.80, 0.81, 0.83)
    img[(r > 0.60) & (r < 0.62), :3] = (0.35, 0.35, 0.37)
    img[aro & (np.abs(np.sin(8 * ang)) < 0.04) & (r > 0.22) & (r < 0.30), :3] *= 0.7
    img[r < 0.20, :3] = (0.80, 0.81, 0.83)
    img[r < 0.12, :3] = (0.08, 0.12, 0.30)
    img[(r < 0.12) & ((np.abs(xx - c) < 1.5) | (np.abs(yy - c) < 1.5)), :3] = (0.88, 0.89, 0.91)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("basalt_farol", tex_farol(), pasta),
        "grade": salvar_png("basalt_grade", tex_grade(), pasta),
        "lanterna": salvar_png("basalt_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("basalt_painel_traseiro", tex_painel_traseiro(), pasta),
        "placa": salvar_png("basalt_placa", tex_placa("IHT-1992"), pasta),
        "modelo": salvar_png("basalt_letreiro", tex_letreiro("BASALT 5.0"), pasta),
        "roda": salvar_png("basalt_roda", tex_roda(), pasta),
        "pneu": salvar_png("basalt_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("basalt_flanco", tex_flanco("VALCORSA 205-60 R15"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.45, aspereza_pintura=0.28)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.6, 0.25, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.2, 0.15, T["lanterna"], emissao=0.25),
        "painel": material("painel_traseiro", (1, 1, 1), 0.3, 0.25, T["painel"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "modelo": material("letreiro_basalt", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.8, 0.25, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "cinza": material("revestimento", (0.21, 0.22, 0.23), 0.1, 0.65),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "neblina": material("neblina", (0.95, 0.93, 0.85), 0.2, 0.1, emissao=0.4),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    def alisar(co):
        """Pontas levemente afinadas em planta e flanco que fecha um pouco no alto."""
        if co.y > 2.05:
            t = min(1.0, (co.y - 2.05) / 0.25)
            co.x *= 1.0 - 0.035 * t * t
        if co.y < -2.15:
            t = min(1.0, (-2.15 - co.y) / 0.21)
            co.x *= 1.0 - 0.025 * t * t
        if co.z > 0.64 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.03 * (co.z - 0.64) / 0.28
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.05, 0.30), (YT, 0.40), (YT, 0.90), (YT + 0.02, 0.925),
        (-1.40, 0.92), (0.50, 0.87), (1.50, 0.83), (2.20, 0.785), (YF - 0.02, 0.765),
        (YF, 0.73), (YF, 0.44), (YF - 0.04, 0.30),
    ] + arco_caixa(EIXO_DIANT, 0.43, 0.30, pontos=15, expoente=3.0) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.43, 0.30, pontos=15, expoente=3.0))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.04, segmentos=3, ajuste=alisar, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine de perua
    cab = Cabine(0.87, Z_TETO, W * 0.97, W * 0.84)
    pb = [(0.50, 0.87), (-0.06, Z_TETO)]
    tg = [(YT + 0.02, 0.925), (YT + 0.15, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], tg[1], tg[0]], M["pintura"], chanfro=0.04))

    vid = Malha("vidros")
    # Faixa preta contínua (colunas pretas) e os três vidros por cima.
    dlo = [(0.45, 0.895), (-0.03, 1.395), (-2.08, 1.395), (-2.08, 0.925)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["vedacao"], 0.011, 0.004)
    for jan in ([(0.38, 0.915), (-0.02, 1.375), (-0.52, 1.375), (-0.52, 0.915)],
                [(-0.60, 0.915), (-0.60, 1.375), (-1.30, 1.375), (-1.30, 0.92)],
                [(-1.38, 0.92), (-1.38, 1.375), (-2.03, 1.375), (-2.03, 0.93)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.010, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, *pb, 0.045, 0.065, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.045, 0.065, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, tg[0], tg[1], 0.045, 0.065, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, tg[0], tg[1], 0.045, 0.065, 0.022, M["vedacao"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    far = Malha("farois")
    # Faróis num aro preto, por dentro da máscara dos personalizados
    # (x 0,357-0,823, z 0,572-0,708, até y 2,313).
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.3625, lado * 0.8175))
        far.quad_frontal(x0, x1, 0.5775, 0.7025, YF + 0.003, M["farol"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.5775, 0.7025, YF, 0.010, 0.004, M["plastico"])
    det.quad_frontal(-0.34, 0.34, 0.565, 0.715, YF + 0.002, M["grade"])
    partes.append(caixa("parachoque_d", (-0.88, 2.18, 0.42), (0.88, 2.37, 0.56), M["pintura"], 0.04))
    partes.append(caixa("parachoque_d_baixo", (-0.87, 2.16, 0.22), (0.87, 2.35, 0.43), M["cinza"], 0.03))
    det.quad_frontal(-0.30, 0.30, 0.25, 0.34, 2.352, M["grade"])
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.56, lado * 0.78))
        partes.append(caixa("neblina", (x0, 2.33, 0.27), (x1, 2.356, 0.35), M["neblina"], 0.01))
    partes.append(caixa("suporte_placa", (-0.215, 2.368, 0.425), (0.215, 2.376, 0.555), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.43, 0.55, 2.378, M["placa"])

    # ---------------------------------------------- traseira
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.42, lado * 0.84))
        lan.quad_traseiro(x0, x1, 0.62, 0.86, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.40, 0.40, 0.80, 0.87, yl, M["painel"])
    det.quad_traseiro(0.48, 0.80, 0.885, 0.915, yl, M["modelo"])
    partes.append(caixa("recesso_placa", (-0.23, YT - 0.002, 0.60), (0.23, YT + 0.02, 0.76), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.62, 0.74, YT - 0.006, M["placa"])
    partes.append(caixa("parachoque_t", (-0.88, -2.43, 0.40), (0.88, -2.24, 0.56), M["pintura"], 0.04))
    partes.append(caixa("parachoque_t_baixo", (-0.87, -2.42, 0.22), (0.87, -2.22, 0.41), M["cinza"], 0.03))
    for x in (-0.52, -0.42):
        partes.append(cilindro("escapamento", (x, -2.36, 0.22), 0.03, 0.20, "Y", M["chassi"], 10))
    partes.append(caixa("macaneta_tampa", (-0.12, YT - 0.01, 0.775), (0.12, YT + 0.01, 0.795), M["cromo"], 0.004))
    # junta da tampa traseira, entre as lanternas
    lataria.friso_traseiro(det, [(-0.405, 0.585), (-0.405, 0.90)], 0.008, M["junta"], desloc=0.002, passos=20)
    lataria.friso_traseiro(det, [(0.405, 0.585), (0.405, 0.90)], 0.008, M["junta"], desloc=0.002, passos=20)
    lataria.friso_traseiro(det, [(-0.405, 0.585), (0.405, 0.585)], 0.008, M["junta"], desloc=0.002, passos=10)

    # ---------------------------------------------- laterais
    # juntas das portas e do capô, coladas na lataria (o revestimento cinza
    # cobre a parte de baixo das portas)
    for y, z0 in ((0.42, 0.45), (-0.56, 0.45), (-1.34, 0.76)):
        lataria.friso_lateral(det, [(y, z0), (y, 0.85)], 0.008, M["junta"], desloc=0.002, passos=60)
    for x in (0.72, -0.72):
        lataria.friso_topo(det, [(x, 0.55), (x, 2.26)], 0.008, M["junta"], desloc=0.002, passos=40)
    lataria.friso_topo(det, [(-0.72, 0.55), (0.72, 0.55)], 0.008, M["junta"], desloc=0.002, passos=10)
    # Revestimento cinza nas portas (de para-choque a para-choque) e friso de proteção.
    partes += caixa_lados("revestimento", W - 0.02, W + 0.03, -0.80, 0.85, 0.24, 0.46, M["cinza"], 0.012)
    for y0, y1 in ((1.76, 2.20), (-2.25, -1.70)):
        partes += caixa_lados("revestimento", W - 0.03, W + 0.012, y0, y1, 0.30, 0.42, M["cinza"], 0.008)
    # maçanetas cromadas em rebaixos
    for y in (-0.10, -0.98):
        lataria.placa_lateral(det, y - 0.075, y + 0.075, 0.787, 0.833, M["junta"], 0.0015, uv=False)
        partes += lataria.peca_lateral("macaneta", y - 0.06, y + 0.06, 0.80, 0.82, 0.010, M["cromo"], 0.005)
    partes += caixa_lados("retrovisor", 0.80, 0.99, 0.36, 0.48, 0.92, 1.01, M["pintura"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.815, lado * 0.975))
        det.quad_traseiro(x0, x1, 0.932, 0.998, 0.356, M["cromo"])
    lataria.placa_lateral(det, 1.95, 2.05, 0.60, 0.63, M["ambar"], 0.003, divisoes=(2, 2))
    # tampa do tanque, do lado direito
    lataria.placa_lateral(det, -2.10, -1.97, 0.66, 0.77, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -2.093, -1.977, 0.667, 0.763, M["pintura"], 0.003, uv=False, lados=(1,))
    # Barras de teto pretas com os pés.
    partes += caixa_lados("barra_teto", 0.58, 0.64, -2.05, -0.20, Z_TETO + 0.035, Z_TETO + 0.065, M["plastico"], 0.008)
    for y in (-2.02, -1.12, -0.24):
        partes += caixa_lados("pe_barra", 0.57, 0.65, y - 0.05, y + 0.05, Z_TETO - 0.01, Z_TETO + 0.04, M["plastico"], 0.006)
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.42, yc + 0.42, 0.18, 0.72, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.85, yc - 0.40, yc + 0.40, 0.71, 0.74, M["chassi"], 0.0)
    for x in (-0.38, 0.08):
        partes.append(caixa("limpador", (x, 0.44, 0.88), (x + 0.42, 0.47, 0.90), M["plastico"], 0.004))
    partes.append(caixa("limpador_t", (-0.02, YT + 0.005, 1.00), (0.40, YT + 0.03, 1.02), M["plastico"], 0.004))
    partes.append(caixa("chassi", (-0.72, -2.15, 0.20), (0.72, 2.10, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"],
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.8)
