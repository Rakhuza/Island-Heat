"""Gera a Montana Boiadeiro, a picape grande da Montana Motores.

Picape média de tração traseira e motor grande, no espírito das picapes
brasileiras do fim dos anos 70 e dos anos 80: frente alta e reta com grade
cromada larga e um farol redondo de cada lado, capô comprido, cabine simples
com para-brisa em pé, caçamba funda com MONTANA estampado na tampa,
lanternas verticais nas colunas da caçamba, para-choques cromados com
degrau atrás, retrovisores grandes e rodas de aço brancas com calota.
Estilo PS2.

Usa o mesmo pneu do Tropeiro (largo, aro 0,21), por isso o deslocamento dos
aros personalizados também é o dele.

    blender --background --python ferramentas/blender/carros/gerar_montana_boiadeiro.py [-- --previa]
    (ou: python gerar_montana_boiadeiro.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/montana_boiadeiro.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import gerar_montana_tropeiro as tropeiro  # noqa: E402

NOME = "montana_boiadeiro"
COR_PINTURA = (0.80, 0.70, 0.50)    # bege areia
RODA_X = 0.80
LARGURA_PNEU = 0.22
W = 0.92                            # meia largura da carroceria
Z_CINT = 1.00                       # linha de cintura (capô e borda da caçamba)
Y_CABINE = -0.72                    # onde a cabine termina e a caçamba começa
PAREDE = 0.06
CROMO_TEX = tropeiro.CROMO_TEX


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Um farol redondo grande com aro cromado, sobre fundo de grade."""
    w, h = 64, 64
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for y in range(4, h - 3, 7):
        ret(img, 0, y, w, y + 2, (0.40, 0.41, 0.43))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 32, yy - 32)
    img[d < 30, :3] = CROMO_TEX
    img[d < 27, :3] = (0.25, 0.25, 0.27)
    lente = d < 25
    base = 0.70 + 0.2 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.85
    img[lente & (np.hypot(xx - 26, yy - 25) < 8), :3] = 1.0
    return img


def tex_grade():
    """Grade larga: barras horizontais cromadas e uma vertical no meio."""
    w, h = 256, 64
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for y in range(6, h - 5, 9):
        ret(img, 3, y, w - 3, y + 4, (0.62, 0.63, 0.65))
        ret(img, 3, y, w - 3, y + 1, (0.85, 0.86, 0.88))
    ret(img, 124, 3, 132, h - 3, CROMO_TEX)
    ret(img, 0, 0, w, 3, CROMO_TEX)
    ret(img, 0, h - 3, w, h, CROMO_TEX)
    ret(img, 112, 18, 144, 46, CROMO_TEX)
    ret(img, 115, 21, 141, 43, (0.55, 0.05, 0.04))
    texto(img, "M", 118, 23, 4, (0.9, 0.9, 0.92))
    return img


def tex_lanterna():
    """Lanterna vertical direita; de cima para baixo: freio, seta, ré."""
    w, h = 48, 128
    img = nova_img(w, h, CROMO_TEX)
    ret(img, 3, 3, w - 3, h - 3, (0.05, 0.05, 0.05))
    ret(img, 6, 6, w - 6, 70, (0.72, 0.04, 0.03))
    ret(img, 6, 73, w - 6, 98, (0.92, 0.42, 0.05))
    ret(img, 6, 101, w - 6, h - 6, (0.82, 0.82, 0.80))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((yy % 8) == 0) & (yy > 6) & (yy < 70), :3] *= 0.6
    img[(xx > 5) & (xx < 14), :3] = np.clip(img[(xx > 5) & (xx < 14), :3] * 1.25, 0, 1)
    return img


def tex_lateral(cor):
    """Luz de posição lateral (âmbar na frente, vermelha atrás)."""
    img = nova_img(32, 16, CROMO_TEX)
    ret(img, 2, 2, 30, 14, cor)
    return img


def tex_tampa():
    """MONTANA estampado na tampa da caçamba."""
    w, h = 256, 40
    img = nova_img(w, h, (0, 0, 0))
    img[..., 3] = 0.0
    x = (w - largura_texto("MONTANA", 4, 3)) // 2
    texto(img, "MONTANA", x + 2, 8, 4, (0.05, 0.05, 0.05), 3)
    texto(img, "MONTANA", x, 6, 4, (0.85, 0.86, 0.88), 3)
    return img


def tex_roda():
    """Roda de aço branca com calota cromada e porcas."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    raio_aro = 0.21 / 0.325
    aro = r < raio_aro
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[aro, :3] = (0.86, 0.86, 0.83)
    img[aro & (r > raio_aro - 0.05), :3] = (0.70, 0.70, 0.68)
    furos = (r > 0.40) & (r < 0.52) & (np.cos(ang * 8) > 0.7)
    img[furos, :3] = (0.05, 0.05, 0.05)
    img[r < 0.33, :3] = (0.84, 0.85, 0.87)
    img[(r > 0.30) & (r < 0.33), :3] = (0.45, 0.45, 0.47)
    img[(r < 0.30) & (yy < c), :3] = 0.95
    img[r < 0.10, :3] = (0.55, 0.05, 0.04)
    for i in range(6):
        a = i * math.pi / 3
        px, py = c + math.cos(a) * 0.20 * c, c + math.sin(a) * 0.20 * c
        img[np.hypot(xx - px, yy - py) < 2.6, :3] = (0.5, 0.5, 0.52)
    return img


def tex_letreiro_boiadeiro():
    return tex_letreiro("BOIADEIRO V8")


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("boiadeiro_farol", tex_farol(), pasta),
        "grade": salvar_png("boiadeiro_grade", tex_grade(), pasta),
        "lanterna": salvar_png("boiadeiro_lanterna", tex_lanterna(), pasta),
        "seta": salvar_png("boiadeiro_seta", tropeiro.tex_seta(), pasta),
        "lat_d": salvar_png("boiadeiro_lateral_ambar", tex_lateral((0.92, 0.42, 0.05)), pasta),
        "lat_t": salvar_png("boiadeiro_lateral_vermelha", tex_lateral((0.70, 0.04, 0.03)), pasta),
        "placa": salvar_png("boiadeiro_placa", tex_placa("IHT-1979"), pasta),
        "tampa": salvar_png("boiadeiro_tampa", tex_tampa(), pasta),
        "nome": salvar_png("boiadeiro_letreiro_montana", tex_letreiro("MONTANA", 5), pasta),
        "modelo": salvar_png("boiadeiro_letreiro", tex_letreiro_boiadeiro(), pasta),
        "roda": salvar_png("boiadeiro_roda", tex_roda(), pasta),
        "pneu": salvar_png("boiadeiro_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("boiadeiro_flanco", tex_flanco("ASFALTEC CARGA 215-70 R14"), pasta),
    }
    # bege sólido de época, com verniz (pouco metal)
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.1, aspereza_pintura=0.32)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.7, 0.3, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "seta": material("seta", (1, 1, 1), 0.1, 0.2, T["seta"]),
        "lat_d": material("lateral_ambar", (1, 1, 1), 0.3, 0.3, T["lat_d"]),
        "lat_t": material("lateral_vermelha", (1, 1, 1), 0.3, 0.3, T["lat_t"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "tampa": material("letreiro_tampa", (1, 1, 1), 0.6, 0.3, T["tampa"], recorte=True),
        "nome": material("letreiro_montana", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_boiadeiro", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.4, 0.4, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    def afinar(co):
        if co.y > 2.10:
            t = (co.y - 2.10) / 0.20
            co.x *= 1.0 - 0.02 * t * t
        if co.z > 0.80 and abs(co.x) > 0.5:
            co.x *= 1.0 - 0.02 * (co.z - 0.80) / 0.20
        return co

    # ---------------------------------------------- carroceria dianteira (maciça)
    perfil_frente = sem_repetidos([
        (Y_CABINE, 0.26), (Y_CABINE, Z_CINT),
        (0.40, Z_CINT), (1.60, 0.995), (2.24, 0.985), (2.29, 0.965),
        (2.30, 0.42), (2.25, 0.34),
    ] + arco_caixa(EIXO_DIANT, 0.45, 0.34, pontos=15, expoente=2.6) + [(0.84, 0.26)])
    dianteira = solido_extrudado("dianteira", perfil_frente, -W, W, M["pintura"],
                                 chanfro=0.045, segmentos=3, ajuste=afinar, tampas_retas=True)
    partes.append(dianteira)
    # Capô com nervura central.
    partes.append(solido_extrudado("nervura_capo", [(0.45, 0.99), (2.20, 0.98), (2.20, 1.005),
                                   (0.45, 1.015)], -0.14, 0.14, M["pintura"], chanfro=0.01, segmentos=2,
                                   tampas_retas=True))

    # ---------------------------------------------- caçamba
    yt = -2.32
    perfil_lateral = sem_repetidos([
        (yt + 0.05, 0.34), (yt, 0.42), (yt, Z_CINT - 0.02), (yt + 0.03, Z_CINT),
        (Y_CABINE - 0.04, Z_CINT), (Y_CABINE - 0.04, 0.26), (-0.80, 0.26),
    ] + arco_caixa(EIXO_TRAS, 0.45, 0.34, pontos=15, expoente=2.6))
    xi = W - PAREDE
    laterais = []
    for lado in (1, -1):
        a, b = sorted((lado * xi, lado * W))
        laterais.append(solido_extrudado("lateral_cacamba", perfil_lateral, a, b, M["pintura"],
                                         chanfro=0.016, segmentos=2, ajuste=afinar, tampas_retas=True))
    partes += laterais
    lataria = Superficie(dianteira, *laterais)
    partes.append(caixa("parede_frontal", (-xi, Y_CABINE - 0.08, 0.62), (xi, Y_CABINE - 0.03, Z_CINT), M["pintura"], 0.01))
    partes.append(caixa("assoalho_cacamba", (-0.56, yt + 0.05, 0.56), (0.56, Y_CABINE - 0.04, 0.63), M["pintura"], 0.0))
    for y0, y1 in ((yt + 0.05, EIXO_TRAS - 0.47), (EIXO_TRAS + 0.47, Y_CABINE - 0.04)):
        partes += caixa_lados("assoalho_lat", 0.56, xi + 0.01, y0, y1, 0.56, 0.63, M["pintura"], 0.0)
    for x in (-0.40, -0.20, 0.0, 0.20, 0.40):
        partes.append(caixa("nervura", (x - 0.025, yt + 0.07, 0.63), (x + 0.025, Y_CABINE - 0.10, 0.645), M["pintura"], 0.006))
    partes += caixa_lados("caixa_roda", 0.56, xi + 0.01, EIXO_TRAS - 0.47, EIXO_TRAS + 0.47, 0.79, 0.84, M["pintura"], 0.014)
    partes += caixa_lados("caixa_roda_int", 0.54, 0.565, EIXO_TRAS - 0.47, EIXO_TRAS + 0.47, 0.58, 0.84, M["pintura"], 0.008)
    # Colunas traseiras com as lanternas e a tampa entre elas.
    partes += caixa_lados("coluna", 0.75, xi + 0.005, yt, yt + 0.08, 0.40, Z_CINT, M["pintura"], 0.01)
    partes.append(caixa("tampa", (-0.75, yt, 0.62), (0.75, yt + 0.05, Z_CINT - 0.01), M["pintura"], 0.012))
    partes.append(caixa("saia_traseira", (-0.75, yt + 0.01, 0.40), (0.75, yt + 0.08, 0.63), M["pintura"], 0.015))
    partes += caixa_lados("corrente", 0.70, 0.71, yt + 0.02, yt + 0.06, 0.94, 0.99, M["cromo"], 0.0)
    partes.append(caixa("macaneta_tampa", (-0.12, yt - 0.012, 0.90), (0.12, yt + 0.005, 0.94), M["cromo"], 0.006))

    # ---------------------------------------------- cabine simples
    cab = Cabine(Z_CINT, 1.58, 0.86, 0.75)
    para_brisa = [(0.40, Z_CINT), (0.06, 1.58)]
    traseira_cab = [(-0.66, 1.58), (-0.70, Z_CINT)]
    partes.append(cab.solido(para_brisa + traseira_cab, M["pintura"], chanfro=0.045))

    # Vidros: contorno cromado saliente, borracha em cada vidro e friso
    # cromado no para-brisa e no vigia.
    vid = Malha("vidros")
    dlo = [(0.37, 1.02), (0.085, 1.54), (-0.60, 1.54), (-0.64, 1.02)]
    cab.janela_lateral(vid, dlo, M["cromo"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.014, M["cromo"], 0.011, 0.004)
    for jan in ([(0.30, 1.05), (0.10, 1.51), (-0.12, 1.51), (-0.12, 1.05)],
                [(-0.17, 1.05), (-0.17, 1.51), (-0.57, 1.51), (-0.60, 1.05)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.010, M["vedacao"], 0.012, 0.007)
    vigia = ((-0.70, Z_CINT), (-0.66, 1.58))
    cab.vidro_inclinado(vid, *para_brisa, 0.045, 0.06, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *para_brisa, 0.045, 0.06, 0.024, M["cromo"], True)
    cab.vidro_inclinado(vid, *vigia, 0.22, 0.27, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, *vigia, 0.22, 0.27, 0.024, M["cromo"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    yf = 2.305
    partes.append(caixa("moldura_grade", (-0.86, 2.28, 0.52), (0.86, 2.31, 0.88), M["cromo"], 0.012))
    det.quad_frontal(-0.50, 0.50, 0.55, 0.85, yf + 0.008, M["grade"])
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.52, lado * 0.83))
        far.quad_frontal(x0, x1, 0.545, 0.855, yf + 0.008, M["farol"])
        # aro cromado em relevo, por dentro da máscara dos faróis
        # personalizados (x 0,517-0,833, z 0,542-0,858, até y 2,323)
        anel_redondo(det, (lado * 0.675, 2.31, 0.70), 0.145, 0.127, 0.011, M["cromo"])
    det.quad_frontal(-0.38, 0.38, 0.905, 0.955, yf - 0.012, M["nome"])
    partes.append(caixa("parachoque_d", (-0.95, 2.29, 0.32), (0.95, 2.40, 0.49), M["cromo"], 0.04))
    partes += caixa_lados("parachoque_d_lat", 0.88, 0.955, 2.10, 2.36, 0.33, 0.48, M["cromo"], 0.02)
    partes.append(caixa("avental", (-0.86, 2.24, 0.24), (0.86, 2.32, 0.33), M["chassi"], 0.01))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.55, lado * 0.78))
        det.quad_frontal(x0, x1, 0.37, 0.43, 2.402, M["seta"])
    partes.append(caixa("suporte_placa", (-0.215, 2.395, 0.33), (0.215, 2.405, 0.48), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.34, 0.47, 2.407, M["placa"])
    for lado in (1, -1):
        partes.append(caixa("gancho", (lado * 0.60 - 0.04, 2.36, 0.24), (lado * 0.60 + 0.04, 2.44, 0.29), M["chassi"], 0.008))

    # ---------------------------------------------- traseira
    yl = yt - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.765, lado * 0.85))
        lan.quad_traseiro(x0, x1, 0.62, 0.95, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.52, 0.52, 0.76, 0.86, yl, M["tampa"])
    partes.append(caixa("parachoque_t", (-0.95, yt - 0.10, 0.32), (0.95, yt + 0.01, 0.48), M["cromo"], 0.04))
    partes.append(caixa("degrau", (-0.24, yt - 0.105, 0.47), (0.24, yt - 0.02, 0.485), M["borracha"], 0.0))
    partes.append(caixa("suporte_placa_t", (-0.215, yt - 0.11, 0.33), (0.215, yt - 0.10, 0.46), M["chassi"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.34, 0.45, yt - 0.112, M["placa"])
    partes.append(cilindro("escapamento", (0.62, yt + 0.05, 0.24), 0.04, 0.22, "Y", M["cromo"], 10))
    partes.append(caixa("estepe", (-0.36, -1.80, 0.20), (0.36, -1.55, 0.34), M["borracha"], 0.04))

    # ---------------------------------------------- laterais
    # luzes laterais e letreiro BOIADEIRO colados na lataria
    lataria.placa_lateral(det, 2.05, 2.15, 0.84, 0.88, M["lat_d"], 0.003, divisoes=(2, 2))
    lataria.placa_lateral(det, yt + 0.12, yt + 0.22, 0.84, 0.88, M["lat_t"], 0.003, divisoes=(2, 2))
    lataria.placa_lateral(det, 1.62, 2.06, 0.74, 0.79, M["modelo"], 0.003, divisoes=(6, 2), legivel=True)
    partes += caixa_lados("friso", W - 0.01, W + 0.012, yt + 0.05, 2.25, 0.81, 0.83, M["cromo"], 0.005)
    # juntas das portas e do capô, coladas na lataria
    for y in (0.395, -0.655):
        lataria.friso_lateral(det, [(y, 0.30), (y, 0.98)], 0.008, M["junta"], desloc=0.002, passos=80)
    for x in (0.80, -0.80):
        lataria.friso_topo(det, [(x, 0.45), (x, 2.24)], 0.008, M["junta"], passos=12)
    lataria.friso_topo(det, [(-0.80, 0.45), (0.80, 0.45)], 0.008, M["junta"], passos=4)
    # maçaneta cromada num rebaixo
    lataria.placa_lateral(det, -0.595, -0.425, 0.887, 0.943, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.58, -0.44, 0.90, 0.93, 0.012, M["cromo"])
    partes += caixa_lados("estribo", 0.80, W + 0.02, -0.68, 0.76, 0.26, 0.30, M["borracha"], 0.01)
    # tampa do tanque cromada, no lado direito da caçamba
    partes += lataria.peca_lateral("tampa_tanque", -1.95, -1.82, 0.84, 0.92, 0.006, M["cromo"], 0.01, lados=(1,))
    # ganchos de amarração por dentro da caçamba
    for y in (-0.95, -2.15):
        for lado in (1, -1):
            x0, x1 = sorted((lado * (xi - 0.025), lado * (xi + 0.002)))
            partes.append(caixa("gancho_amarracao", (x0, y - 0.04, 0.90), (x1, y + 0.04, 0.93), M["cromo"], 0.006))
    for lado in (1, -1):
        xb0, xb1 = sorted((lado * 0.84, lado * 1.00))
        for z in (1.11, 1.27):
            partes.append(caixa("retrovisor_braco", (xb0, 0.30, z), (xb1, 0.32, z + 0.02), M["cromo"], 0.004))
        x0, x1 = sorted((lado * 0.97, lado * 1.07))
        partes.append(caixa("retrovisor", (x0, 0.27, 1.07), (x1, 0.33, 1.31), M["cromo"], 0.012))
        det.quad_traseiro(x0 + 0.008, x1 - 0.008, 1.08, 1.30, 0.267, M["vidro"])
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.48, yc + 0.48, 0.18, 0.84, M["chassi"], 0.0)
    partes += caixa_lados("paralama_teto", 0.60, 0.86, EIXO_DIANT - 0.48, EIXO_DIANT + 0.48, 0.78, 0.82, M["chassi"], 0.0)
    partes += caixa_lados("calha", cab.meia_teto - 0.005, cab.meia_teto + 0.02, -0.64, 0.04,
                          1.55, 1.57, M["cromo"], 0.004)
    for x in (-0.40, 0.10):
        partes.append(caixa("limpador", (x, 0.36, 1.01), (x + 0.46, 0.39, 1.03), M["cromo"], 0.004))
    partes.append(caixa("assoalho", (-0.78, -2.20, 0.22), (0.78, 2.20, 0.27), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.21,
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.8)
