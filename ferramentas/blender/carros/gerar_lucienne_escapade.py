"""Gera a Lucienne Escapade, a perua da Lucienne.

Perua (break) francesa dos anos 80, comprida e prática: quatro portas, teto
longo com barras de bagageiro, tampa traseira quase em pé, faróis
retangulares largos com a grade de barras entre eles, para-choques e
faixas laterais de plástico preto, lanternas verticais nas colunas
traseiras e calotas de plástico com furinhos. Estilo PS2.

O bagageiro com bicicletas e a caixa de teto são peças de estilo
(categoria aerofólio) e apoiam nas barras de fábrica. Usa o pneu do Sabiá.

    blender --background --python ferramentas/blender/carros/gerar_lucienne_escapade.py [-- --previa]
    (ou: python gerar_lucienne_escapade.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/lucienne_escapade.glb
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "lucienne_escapade"
COR_PINTURA = (0.45, 0.10, 0.12)    # vermelho-vinho
RODA_X = 0.78
W = 0.86
Z_CINT = 0.89
Z_TETO = 1.48
YF = 2.20
YT = -2.27


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito retangular, com o pisca âmbar por fora."""
    w, h = 128, 64
    img = nova_img(w, h, (0.06, 0.06, 0.07))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx >= 4) & (xx < 100) & (yy >= 4) & (yy < h - 4)
    base = 0.64 + 0.24 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 8 == 0) | (yy % 8 == 0)), :3] *= 0.84
    d = np.hypot(xx - 52, (yy - 32) * 1.2)
    brilho = lente & (d < 26)
    img[brilho, :3] = np.clip(img[brilho, :3] + (1 - d[brilho, None] / 26) * 0.3, 0, 1)
    ret(img, 103, 4, w - 4, h - 4, (0.92, 0.46, 0.05))
    img[(xx > 103) & (yy % 5 == 0), :3] *= 0.75
    return img


def tex_grade():
    w, h = 128, 48
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for y in range(4, h - 3, 6):
        ret(img, 2, y, w - 2, y + 3, (0.14, 0.14, 0.15))
    yy, xx = np.mgrid[0:h, 0:w]
    losango = (np.abs(xx - 63.5) / 10 + np.abs(yy - 23.5) / 12) < 1.0
    img[losango, :3] = (0.80, 0.81, 0.83)
    texto(img, "L", 61, 19, 2, (0.05, 0.05, 0.06))
    return img


def tex_lanterna():
    """Lanterna direita vertical; de cima para baixo: seta, freio, ré, freio."""
    w, h = 48, 96
    img = nova_img(w, h, (0.05, 0.05, 0.05))
    ret(img, 3, 3, w - 3, 24, (0.92, 0.44, 0.05))
    ret(img, 3, 27, w - 3, 58, (0.72, 0.04, 0.03))
    ret(img, 3, 61, w - 3, 76, (0.82, 0.82, 0.80))
    ret(img, 3, 79, w - 3, h - 3, (0.72, 0.04, 0.03))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(xx % 6 == 0) & (yy > 2) & (yy < h - 2), :3] *= 0.7
    return img


def tex_roda():
    """Calota de plástico cinza-escuro com um anel de furinhos."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    aro = r < 0.225 / 0.325
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[aro, :3] = (0.42, 0.43, 0.45)
    furos = aro & (r > 0.44) & (r < 0.56) & (np.cos(ang * 14) > 0.5)
    img[furos, :3] = (0.05, 0.05, 0.05)
    img[aro & (r > 0.63), :3] = (0.52, 0.53, 0.55)
    img[r < 0.22, :3] = (0.55, 0.56, 0.58)
    losango = (np.abs(xx - c) + np.abs(yy - c)) < 9
    img[losango, :3] = (0.85, 0.86, 0.88)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("escapade_farol", tex_farol(), pasta),
        "grade": salvar_png("escapade_grade", tex_grade(), pasta),
        "lanterna": salvar_png("escapade_lanterna", tex_lanterna(), pasta),
        "placa": salvar_png("escapade_placa", tex_placa("IHT-1986"), pasta),
        "nome": salvar_png("escapade_letreiro_lucienne", tex_letreiro("LUCIENNE", 3), pasta),
        "modelo": salvar_png("escapade_letreiro", tex_letreiro("ESCAPADE"), pasta),
        "roda": salvar_png("escapade_roda", tex_roda(), pasta),
        "pneu": salvar_png("escapade_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("escapade_flanco", tex_flanco("ASFALTEC 175-70 R13"), pasta),
    }
    M = materiais_basicos(COR_PINTURA)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.3, 0.5, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_lucienne", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_escapade", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.2, 0.5, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    def suavizar(co):
        if co.y > 1.90:
            t = (co.y - 1.90) / 0.31
            co.x *= 1.0 - 0.07 * t * t
        if co.y < -2.05:
            t = (-2.05 - co.y) / 0.23
            co.x *= 1.0 - 0.04 * t * t
        if co.z > 0.62 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.035 * (co.z - 0.62) / 0.27
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.06, 0.32), (YT + 0.01, 0.42), (YT, 0.86), (YT + 0.03, Z_CINT + 0.01),
        (0.50, Z_CINT - 0.01), (1.40, 0.855), (2.06, 0.79), (2.17, 0.74),
        (YF, 0.48), (YF - 0.05, 0.33),
    ] + arco_caixa(EIXO_DIANT, 0.41, 0.31, pontos=15) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.41, 0.32, pontos=15))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.05, segmentos=3, ajuste=suavizar, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine comprida de perua
    cab = Cabine(Z_CINT - 0.01, Z_TETO, W * 0.97, W * 0.84)
    pb = [(0.50, Z_CINT - 0.01), (-0.02, Z_TETO)]
    tampa = [(YT + 0.035, Z_CINT + 0.01), (-2.10, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], tampa[1], tampa[0]], M["pintura"], chanfro=0.05))

    # Vidros com borracha.
    vid = Malha("vidros")
    dlo = [(0.45, 0.91), (0.01, 1.445), (-2.06, 1.445), (-2.19, 0.92)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["vedacao"], 0.011, 0.004)
    for pts in ([(0.38, 0.93), (0.03, 1.415), (-0.47, 1.415), (-0.47, 0.93)],
                [(-0.55, 0.93), (-0.55, 1.415), (-1.30, 1.415), (-1.30, 0.93)],
                [(-1.40, 0.93), (-1.40, 1.415), (-2.03, 1.415), (-2.13, 0.93)]):
        cab.janela_lateral(vid, pts, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, pts, 0.010, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, *pb, 0.045, 0.065, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.045, 0.065, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, tampa[0], tampa[1], 0.07, 0.09, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, tampa[0], tampa[1], 0.07, 0.09, 0.022, M["vedacao"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    # Faróis e grade acompanham a frente inclinada (antes, retos, ficavam
    # soltos no alto). Com faróis personalizados, os de fábrica saem.
    def frente_y(z, d):
        return YF - (z - 0.48) * (0.03 / 0.26) + d

    def quad_inclinado(malha, x0, x1, z0, z1, d, m, espelhar_uv=False):
        u0, u1 = (0, 1) if espelhar_uv else (1, 0)
        pts = [(x0, frente_y(z0, d), z0), (x1, frente_y(z0, d), z0),
               (x1, frente_y(z1, d), z1), (x0, frente_y(z1, d), z1)]
        malha.face(pts[::-1], m, [(u0, 0), (u1, 0), (u1, 1), (u0, 1)][::-1])

    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.40, lado * 0.80))
        quad_inclinado(far, x0, x1, 0.52, 0.70, 0.005, M["farol"], espelhar_uv=(lado < 0))
    quad_inclinado(det, -0.38, 0.38, 0.53, 0.69, 0.004, M["grade"])
    partes.append(caixa("parachoque_d", (-0.88, 2.12, 0.28), (0.88, 2.29, 0.48), M["plastico"], 0.045))
    partes += caixa_lados("parachoque_d_lat", 0.82, 0.885, 1.86, 2.20, 0.29, 0.47, M["plastico"], 0.02)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.54, lado * 0.78))
        det.quad_frontal(x0, x1, 0.40, 0.45, 2.292, M["ambar"])
    partes.append(caixa("suporte_placa", (-0.215, 2.288, 0.31), (0.215, 2.296, 0.45), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.32, 0.44, 2.298, M["placa"])

    # ---------------------------------------------- traseira
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.62, lado * 0.80))
        lan.quad_traseiro(x0, x1, 0.55, 0.88, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.24, 0.24, 0.80, 0.84, yl, M["nome"])
    det.quad_traseiro(0.30, 0.56, 0.535, 0.565, yl, M["modelo"])
    partes.append(caixa("recesso_placa", (-0.22, YT - 0.012, 0.57), (0.22, YT + 0.01, 0.71), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.58, 0.70, YT - 0.014, M["placa"])
    partes.append(caixa("macaneta_tampa", (-0.10, YT - 0.02, 0.74), (0.10, YT + 0.01, 0.77), M["plastico"], 0.006))
    for x in (-0.60, 0.60):
        lataria.friso_traseiro(det, [(x, 0.52), (x, 0.875)], 0.008, M["junta"], desloc=0.002, passos=30)
    partes.append(caixa("parachoque_t", (-0.88, -2.35, 0.28), (0.88, -2.18, 0.50), M["plastico"], 0.045))
    partes += caixa_lados("parachoque_t_lat", 0.82, 0.885, -2.30, -1.95, 0.29, 0.49, M["plastico"], 0.02)
    partes.append(cilindro("escapamento", (-0.50, -2.28, 0.24), 0.03, 0.18, "Y", M["chassi"], 8))
    partes.append(cilindro("limpador_t", (0.0, YT - 0.04, 1.06), 0.008, 0.46, "X", M["plastico"], 4))

    # ---------------------------------------------- laterais
    # juntas das portas e do capô, coladas na lataria
    for y in (0.47, -0.51, -1.36):
        lataria.friso_lateral(det, [(y, 0.28 if y > -1.0 else 0.74), (y, Z_CINT - 0.03)], 0.008, M["junta"],
                              desloc=0.002, passos=80)
    for x in (0.70, -0.70):
        lataria.friso_topo(det, [(x, 0.55), (x, 2.13)], 0.008, M["junta"], desloc=0.002, passos=40)
    lataria.friso_topo(det, [(-0.70, 0.55), (0.70, 0.55)], 0.008, M["junta"], desloc=0.002, passos=10)
    for y0, y1 in ((-2.28, -1.70), (-0.80, 0.84), (1.74, 2.18)):
        partes += caixa_lados("faixa", W - 0.012, W + 0.016, y0, y1, 0.44, 0.53, M["plastico"], 0.008)
    # maçanetas em rebaixos
    for y in (-0.22, -1.20):
        lataria.placa_lateral(det, y - 0.075, y + 0.075, 0.777, 0.823, M["junta"], 0.0015, uv=False)
        partes += lataria.peca_lateral("macaneta", y - 0.06, y + 0.06, 0.79, 0.81, 0.010, M["plastico"], 0.005)
    partes += caixa_lados("retrovisor", 0.80, 0.97, 0.36, 0.48, 0.92, 1.02, M["plastico"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.815, lado * 0.955))
        det.quad_traseiro(x0, x1, 0.932, 1.008, 0.356, M["cromo"])
    lataria.placa_lateral(det, 1.90, 1.98, 0.62, 0.65, M["ambar"], 0.003, divisoes=(2, 2))
    # tampa do tanque, do lado direito
    lataria.placa_lateral(det, -2.02, -1.89, 0.66, 0.77, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -2.013, -1.897, 0.667, 0.763, M["pintura"], 0.003, uv=False, lados=(1,))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.58, 0.60, yc - 0.40, yc + 0.40, 0.18, 0.70, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.58, 0.80, yc - 0.38, yc + 0.38, 0.69, 0.72, M["chassi"], 0.0)
    # Barras de bagageiro de fábrica.
    for lado in (1, -1):
        x = lado * 0.62
        partes.append(caixa("barra_teto", (x - 0.02, -1.95, 1.50), (x + 0.02, -0.10, 1.53), M["plastico"], 0.008))
        for y in (-1.90, -0.15):
            partes.append(caixa("pe_barra", (x - 0.03, y - 0.04, 1.46), (x + 0.03, y + 0.04, 1.51), M["plastico"], 0.008))
    for x in (-0.36, 0.10):
        partes.append(caixa("limpador", (x, 0.44, 0.895), (x + 0.42, 0.47, 0.915), M["plastico"], 0.004))
    partes.append(caixa("chassi", (-0.72, -2.05, 0.20), (0.72, 2.05, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"],
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.6)
