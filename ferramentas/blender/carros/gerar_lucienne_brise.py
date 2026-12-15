"""Gera o Lucienne Brise, o compacto popular da Lucienne.

Carrinho francês dos anos 70, simples e simpático: carroceria baixa e
arredondada com teto alto, muita área de vidro, dois faróis redondos
grandes com a grade fina entre eles, para-choques cromados finos com
garras, tampa traseira quase em pé, lanternas verticais pequenas, frisos
cromados e rodas de aço com calota inteira. Estilo PS2.

O carro é mais estreito que a bitola da física, como a Kaizen Kumo: as
rodas do modelo ficam mais para dentro. O teto solar de lona e o
bagageiro cromado são peças de estilo (categoria aerofólio).

    blender --background --python ferramentas/blender/carros/gerar_lucienne_brise.py [-- --previa]
    (ou: python gerar_lucienne_brise.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/lucienne_brise.glb
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "lucienne_brise"
COR_PINTURA = (0.56, 0.80, 0.68)    # verde-menta
RODA_X = 0.68
W = 0.76
Z_CINT = 0.88
Z_TETO = 1.45
YF = 1.79
YT = -1.82
CROMO_TEX = (0.80, 0.81, 0.83)


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol redondo com aro cromado; fora do círculo é transparente."""
    n = 64
    img = nova_img(n, n, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    d = np.hypot(xx - c, yy - c) / c
    img[d < 1.0] = (*CROMO_TEX, 1.0)
    img[d < 0.86, :3] = (0.30, 0.30, 0.32)
    lente = d < 0.80
    base = 0.68 + 0.22 * (1 - yy / n)
    img[lente, 0] = base[lente] * 0.96
    img[lente, 1] = base[lente] * 0.97
    img[lente, 2] = base[lente]
    img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.86
    img[lente & (np.hypot(xx - c + 6, yy - c + 7) < 7), :3] = 1.0
    return img


def tex_grade():
    """Grade fina horizontal com moldura cromada e o L da marca."""
    w, h = 128, 32
    img = nova_img(w, h, CROMO_TEX)
    ret(img, 2, 2, w - 2, h - 2, (0.04, 0.04, 0.045))
    for y in range(5, h - 3, 5):
        ret(img, 3, y, w - 3, y + 1, (0.55, 0.56, 0.58))
    yy, xx = np.mgrid[0:h, 0:w]
    losango = (np.abs(xx - 63.5) / 10 + np.abs(yy - 15.5) / 12) < 1.0
    img[losango, :3] = CROMO_TEX
    texto(img, "L", 61, 11, 2, (0.05, 0.05, 0.06))
    return img


def tex_lanterna():
    """Lanterna direita vertical e estreita; de cima para baixo: seta, freio, ré."""
    w, h = 32, 96
    img = nova_img(w, h, CROMO_TEX)
    ret(img, 2, 2, w - 2, h - 2, (0.05, 0.05, 0.05))
    ret(img, 4, 4, w - 4, 28, (0.92, 0.46, 0.05))
    ret(img, 4, 31, w - 4, 70, (0.74, 0.04, 0.03))
    ret(img, 4, 73, w - 4, h - 4, (0.82, 0.82, 0.80))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 5 == 0) & (yy > 3) & (yy < h - 3), :3] *= 0.72
    return img


def tex_roda():
    """Roda de aço com calota inteira cromada, abaulada e com furinhos."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    aro = r < 0.225 / 0.325
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[aro, :3] = (0.74, 0.75, 0.77)
    img[aro & (r > 0.62), :3] = (0.86, 0.87, 0.89)
    furos = (r > 0.46) & (r < 0.52) & (np.cos(ang * 10) > 0.7)
    img[furos, :3] = (0.12, 0.12, 0.13)
    brilho = aro & (yy < c - 6) & (xx < c)
    img[brilho, :3] = np.clip(img[brilho, :3] + 0.10, 0, 1)
    img[r < 0.16, :3] = (0.90, 0.90, 0.92)
    img[r < 0.06, :3] = (0.12, 0.30, 0.22)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("brise_farol", tex_farol(), pasta),
        "grade": salvar_png("brise_grade", tex_grade(), pasta),
        "lanterna": salvar_png("brise_lanterna", tex_lanterna(), pasta),
        "placa": salvar_png("brise_placa", tex_placa("IHT-1976"), pasta),
        "nome": salvar_png("brise_letreiro_lucienne", tex_letreiro("LUCIENNE", 3), pasta),
        "modelo": salvar_png("brise_letreiro", tex_letreiro("BRISE"), pasta),
        "roda": salvar_png("brise_roda", tex_roda(), pasta),
        "pneu": salvar_png("brise_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("brise_flanco", tex_flanco("CAICARA 145-80 R13"), pasta),
    }
    # verde-menta sólido de época (quase sem metal)
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.05, aspereza_pintura=0.35)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.3, 0.15, T["farol"], emissao=0.4, recorte=True),
        "grade": material("grade", (1, 1, 1), 0.6, 0.3, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_lucienne", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_brise", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.8, 0.25, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    def arredondar(co):
        """Cantos bem arredondados em planta e flanco caindo para dentro no alto."""
        if co.y > 1.45:
            t = (co.y - 1.45) / 0.35
            co.x *= 1.0 - 0.12 * t * t
        if co.y < -1.55:
            t = (-1.55 - co.y) / 0.28
            co.x *= 1.0 - 0.08 * t * t
        if co.z > 0.60 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.05 * (co.z - 0.60) / 0.28
        if co.z < 0.40 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.03 * (0.40 - co.z) / 0.16
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.08, 0.30), (YT + 0.02, 0.40), (YT, 0.80), (YT + 0.04, Z_CINT),
        (0.62, Z_CINT), (1.20, 0.855), (1.64, 0.80), (1.76, 0.73),
        (YF, 0.45), (YF - 0.05, 0.32),
    ] + arco_caixa(EIXO_DIANT, 0.40, 0.30, pontos=15) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.40, 0.30, pontos=15))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.07, segmentos=3, ajuste=arredondar, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine alta e envidraçada
    cab = Cabine(Z_CINT - 0.005, Z_TETO, W * 0.95, W * 0.80)
    pb = [(0.62, Z_CINT), (0.14, Z_TETO)]
    tras = [(-1.46, Z_TETO), (YT + 0.03, Z_CINT + 0.01)]
    partes.append(cab.solido(pb + tras, M["pintura"], chanfro=0.07))

    # Vidros: contorno cromado saliente, borracha em cada vidro e friso
    # cromado no para-brisa e na tampa traseira.
    vid = Malha("vidros")
    dlo = [(0.59, 0.905), (0.16, 1.425), (-1.43, 1.425), (-1.69, 0.905)]
    cab.janela_lateral(vid, dlo, M["cromo"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.013, M["cromo"], 0.011, 0.004)
    for jan in ([(0.52, 0.93), (0.18, 1.40), (-0.40, 1.40), (-0.40, 0.93)],
                [(-0.50, 0.93), (-0.50, 1.40), (-1.40, 1.40), (-1.62, 0.93)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.010, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, *pb, 0.045, 0.08, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.045, 0.08, 0.024, M["cromo"], True)
    cab.vidro_inclinado(vid, tras[1], tras[0], 0.08, 0.12, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, tras[1], tras[0], 0.08, 0.12, 0.024, M["cromo"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    yf = YF + 0.006
    far = Malha("farois")
    for lado in (1, -1):
        x = lado * 0.53
        # A lente acompanha a frente inclinada (antes, reta, sumia pela metade
        # dentro da lataria). Com faróis personalizados, ela sai.
        def yz(z):
            return YF - (z - 0.45) * (0.03 / 0.28) + 0.004
        x0, x1 = x - 0.115, x + 0.115
        far.face([(x0, yz(0.47), 0.47), (x1, yz(0.47), 0.47), (x1, yz(0.70), 0.70), (x0, yz(0.70), 0.70)][::-1],
                 M["farol"], [(1, 0), (0, 0), (0, 1), (1, 1)][::-1])
    det.quad_frontal(-0.37, 0.37, 0.52, 0.64, yf - 0.012, M["grade"])
    partes.append(caixa("parachoque_d", (-0.74, YF - 0.02, 0.33), (0.74, YF + 0.06, 0.41), M["cromo"], 0.02))
    partes.append(caixa("borracha_d", (-0.75, YF + 0.055, 0.355), (0.75, YF + 0.07, 0.385), M["borracha"], 0.004))
    for x in (-0.30, 0.30):
        partes.append(caixa("garra", (x - 0.03, YF + 0.02, 0.28), (x + 0.03, YF + 0.10, 0.46), M["cromo"], 0.015))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.48, lado * 0.64))
        det.quad_frontal(x0, x1, 0.425, 0.455, YF - 0.004, M["ambar"])
    partes.append(caixa("suporte_placa", (-0.20, YF + 0.055, 0.215), (0.20, YF + 0.065, 0.33), M["plastico"], 0.004))
    det.quad_frontal(-0.19, 0.19, 0.22, 0.325, YF + 0.067, M["placa"])

    # ---------------------------------------------- traseira
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.56, lado * 0.68))
        lan.quad_traseiro(x0, x1, 0.50, 0.76, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.24, 0.24, 0.80, 0.84, yl - 0.002, M["nome"])
    det.quad_traseiro(0.30, 0.50, 0.46, 0.49, yl - 0.002, M["modelo"])
    partes.append(caixa("recesso_placa", (-0.21, YT - 0.012, 0.52), (0.21, YT + 0.01, 0.66), M["plastico"], 0.004))
    det.quad_traseiro(-0.19, 0.19, 0.53, 0.65, YT - 0.014, M["placa"])
    partes.append(caixa("macaneta_tampa", (-0.07, YT - 0.02, 0.70), (0.07, YT + 0.01, 0.73), M["cromo"], 0.006))
    partes.append(caixa("parachoque_t", (-0.74, YT - 0.06, 0.33), (0.74, YT + 0.02, 0.41), M["cromo"], 0.02))
    partes.append(caixa("borracha_t", (-0.75, YT - 0.07, 0.355), (0.75, YT - 0.055, 0.385), M["borracha"], 0.004))
    for x in (-0.30, 0.30):
        partes.append(caixa("garra_t", (x - 0.03, YT - 0.10, 0.28), (x + 0.03, YT - 0.02, 0.46), M["cromo"], 0.015))
    partes.append(cilindro("escapamento", (-0.45, YT - 0.02, 0.24), 0.024, 0.12, "Y", M["chassi"], 8))
    partes.append(cilindro("limpador_t", (0.0, YT - 0.03, 1.02), 0.008, 0.40, "X", M["plastico"], 4))

    # ---------------------------------------------- laterais
    # juntas das portas, do capô e da tampa traseira, coladas na lataria
    for y in (0.58, -0.45):
        lataria.friso_lateral(det, [(y, 0.31), (y, Z_CINT - 0.04)], 0.008, M["junta"], desloc=0.002, passos=80)
    for x in (0.56, -0.56):
        lataria.friso_topo(det, [(x, 0.66), (x, 1.70)], 0.008, M["junta"], desloc=0.002, passos=50)
        lataria.friso_traseiro(det, [(x - 0.04 * (1 if x > 0 else -1), 0.455), (x - 0.04 * (1 if x > 0 else -1), 0.84)],
                               0.008, M["junta"], desloc=0.002, passos=30)
    lataria.friso_topo(det, [(-0.56, 0.66), (0.56, 0.66)], 0.008, M["junta"], desloc=0.002, passos=20)
    lataria.friso_traseiro(det, [(-0.52, 0.455), (0.52, 0.455)], 0.008, M["junta"], desloc=0.002, passos=10)
    partes += caixa_lados("friso", W - 0.012, W + 0.008, -0.82, 0.86, 0.62, 0.64, M["cromo"], 0.004)
    # maçaneta cromada num rebaixo, pisca lateral colado no paralama
    lataria.placa_lateral(det, -0.395, -0.245, 0.787, 0.833, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.38, -0.26, 0.80, 0.82, 0.010, M["cromo"], 0.005)
    lataria.placa_lateral(det, 1.48, 1.56, 0.715, 0.755, M["ambar"], 0.003, divisoes=(2, 2))
    # tampa do tanque, do lado direito
    lataria.placa_lateral(det, -1.30, -1.18, 0.74, 0.84, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -1.293, -1.187, 0.747, 0.833, M["pintura"], 0.003, uv=False, lados=(1,))
    for lado in (1, -1):
        x = lado * 0.80
        partes.append(cilindro("retrovisor", (x, 0.50, 0.96), 0.055, 0.03, "Y", M["cromo"], 12))
        partes.append(cilindro("retrovisor_haste", (lado * 0.74, 0.52, 0.92), 0.010, 0.12, "X", M["cromo"], 6))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.56, 0.58, yc - 0.38, yc + 0.38, 0.18, 0.68, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.56, 0.68, yc - 0.34, yc + 0.34, 0.68, 0.71, M["chassi"], 0.0)
    partes += caixa_lados("calha", cab.meia_teto - 0.005, cab.meia_teto + 0.015, -1.42, 0.14,
                          Z_TETO - 0.04, Z_TETO - 0.02, M["cromo"], 0.004)
    for x in (-0.30, 0.05):
        partes.append(caixa("limpador", (x, 0.58, 0.90), (x + 0.32, 0.61, 0.92), M["plastico"], 0.004))
    partes.append(cilindro("antena", (0.66, 1.30, 1.08), 0.004, 0.50, "Z", M["cromo"], 4))
    partes.append(caixa("chassi", (-0.64, -1.65, 0.20), (0.64, 1.65, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"],
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=3.7)
