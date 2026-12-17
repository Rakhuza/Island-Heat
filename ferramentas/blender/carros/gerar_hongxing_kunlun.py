"""Gera o Hongxing Kunlun, o jipe 4x4 da Hongxing.

Jipe militar chinês dos anos 70 e 80, de quatro portas e tração integral:
caixa alta e reta, capô plano e comprido, para-brisa quase em pé numa
moldura pintada, capota de lona com janelas de plástico e duas costuras no
teto, grade de fendas verticais com a estrela vermelha entre dois faróis
redondos, para-lamas com abas largas, para-choque de barra preta com
ganchos de reboque vermelhos, estribos, estepe na tampa traseira, antena de
rádio alta, chassi e eixos à mostra e rodas de aço com pneus de cravos.
Sai de fábrica verde-oliva. Estilo PS2.

Usa o pneu largo do Tropeiro (com banda de cravos). O quebra-mato com
guincho e o kit de expedição são peças de estilo, na categoria aerofólio.

    blender --background --python ferramentas/blender/carros/gerar_hongxing_kunlun.py [-- --previa]
    (ou: python gerar_hongxing_kunlun.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/hongxing_kunlun.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
from gerar_hongxing_huashan import DOURADO, VERMELHO_ESTRELA, estrela  # noqa: E402

NOME = "hongxing_kunlun"
COR_PINTURA = (0.22, 0.25, 0.14)    # verde-oliva
COR_LONA = (0.20, 0.19, 0.13)
RODA_X = 0.78
LARGURA_PNEU = 0.22
W = 0.84
Z_SOLEIRA = 0.42
Z_CINT = 1.05
Z_TETO = 1.80
YF = 1.95                           # face da frente
YT = -1.94                          # face de trás
CROMO_TEX = (0.78, 0.79, 0.81)


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito: redondo grande, com o pisca âmbar pequeno embaixo."""
    w, h = 64, 64
    img = nova_img(w, h, (0.04, 0.045, 0.04))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 32, yy - 27)
    img[d < 24, :3] = CROMO_TEX
    img[d < 21, :3] = (0.25, 0.25, 0.27)
    lente = d < 19
    base = 0.70 + 0.2 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((np.round(d) % 5) == 0), :3] *= 0.8
    img[lente & (np.hypot(xx - 26, yy - 21) < 5), :3] = 1.0
    ret(img, 22, 54, 42, 61, (0.92, 0.45, 0.05))
    return img


def tex_grade():
    """Grade de fendas verticais estampadas na chapa, com a estrela no alto."""
    w, h = 128, 96
    img = nova_img(w, h, (*COR_PINTURA,))
    for x in range(8, w - 6, 10):
        ret(img, x, 26, x + 5, h - 8, (0.02, 0.02, 0.02))
        ret(img, x + 5, 26, x + 6, h - 8, (0.40, 0.43, 0.28))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 64, yy - 12)
    img[d < 11, :3] = CROMO_TEX
    img[d < 9, :3] = VERMELHO_ESTRELA
    estrela(img, 64, 12.5, 7.5, DOURADO)
    return img


def tex_lanterna():
    """Lanterna direita: freio vermelho redondo e seta âmbar redonda."""
    w, h = 64, 56
    img = nova_img(w, h, (0.04, 0.045, 0.04))
    yy, xx = np.mgrid[0:h, 0:w]
    for cx, cor in ((19, (0.72, 0.04, 0.03)), (46, (0.92, 0.45, 0.05))):
        d = np.hypot(xx - cx, yy - 28)
        img[d < 15, :3] = CROMO_TEX
        img[d < 13, :3] = cor
        img[(d < 13) & ((np.round(d) % 4) == 0), :3] *= 0.7
    return img


def tex_roda():
    """Roda de aço verde-oliva, funda, com oito furos de porca."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    raio_aro = 0.20 / 0.325
    aro = r < raio_aro
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    # flanco do pneu com relevo
    flanco = (r > raio_aro) & (r < 0.97) & (np.cos(ang * 24) > 0.6)
    img[flanco, :3] = (0.09, 0.09, 0.09)
    img[aro, :3] = (0.26, 0.29, 0.17)
    img[aro & (r > raio_aro - 0.06), :3] = (0.20, 0.22, 0.13)
    img[aro & (r < 0.40) & (r > 0.36), :3] = (0.14, 0.15, 0.09)
    furos = (r > 0.22) & (r < 0.30) & (np.cos(ang * 8) > 0.82)
    img[furos, :3] = (0.03, 0.03, 0.03)
    img[r < 0.15, :3] = (0.12, 0.13, 0.08)
    return img


def tex_pneu_cravos():
    """Banda de rodagem com cravos grandes alternados (U = volta, V = largura)."""
    w, h = 128, 32
    img = nova_img(w, h, (0.08, 0.08, 0.08))
    for x in range(0, w, 16):
        ret(img, x, 0, x + 6, 14, (0.025, 0.025, 0.025))
        ret(img, x + 8, 18, x + 14, 32, (0.025, 0.025, 0.025))
        ret(img, x + 3, 14, x + 11, 18, (0.025, 0.025, 0.025))
    return img


# ------------------------------------------------------------------ o carro

def arco_aba(yc, raio_dentro, raio_fora, z_base, pontos=9, expoente=4.0):
    """Perfil (Y, Z) de uma aba de para-lama: faixa em arco entre dois raios."""
    fora = arco_caixa(yc, raio_fora, z_base, pontos, expoente)
    dentro = arco_caixa(yc, raio_dentro, z_base, pontos, expoente)
    return fora + list(reversed(dentro))


def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("kunlun_farol", tex_farol(), pasta),
        "grade": salvar_png("kunlun_grade", tex_grade(), pasta),
        "lanterna": salvar_png("kunlun_lanterna", tex_lanterna(), pasta),
        "placa": salvar_png("kunlun_placa", tex_placa("IHT-1979"), pasta),
        "nome": salvar_png("kunlun_letreiro_hongxing", tex_letreiro("HONGXING"), pasta),
        "modelo": salvar_png("kunlun_letreiro", tex_letreiro("KUNLUN 4X4"), pasta),
        "roda": salvar_png("kunlun_roda", tex_roda(), pasta),
        "pneu": salvar_png("kunlun_pneu", tex_pneu_cravos(), pasta),
        "flanco": salvar_png("kunlun_flanco", tex_flanco("CAICARA 7.50-16 MT"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.05, aspereza_pintura=0.6)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.1, 0.55, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_hongxing", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_kunlun", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.3, 0.6, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.95, T["pneu"]),
        "lona": material("lona", COR_LONA, 0.0, 0.9),
        "costura": material("lona_costura", (0.16, 0.16, 0.11), 0.0, 0.95),
        "gancho": material("gancho_vermelho", (0.70, 0.07, 0.04), 0.2, 0.45),
        "aco": material("aco_preto", (0.05, 0.05, 0.05), 0.4, 0.55),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.9, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.03, 0.032, 0.02), 0.0, 0.9),
        "espelho": material("espelho", (0.55, 0.58, 0.62), 1.0, 0.04),
    })

    partes = []

    # ---------------------------------------------- caixa da carroceria
    perfil = sem_repetidos([
        (-1.90, Z_SOLEIRA), (YT, 0.48), (YT, 1.02), (-1.91, Z_CINT),     # traseira
        (0.60, Z_CINT),                                                 # base do para-brisa
        (0.66, 1.07), (1.88, 1.04), (YF, 1.00),                         # capô plano
        (YF, 0.50), (1.91, Z_SOLEIRA),                                  # frente
    ] + arco_caixa(EIXO_DIANT, 0.47, Z_SOLEIRA, pontos=15, expoente=4.0)
        + [(0.81, Z_SOLEIRA), (-0.76, Z_SOLEIRA)]
        + arco_caixa(EIXO_TRAS, 0.47, Z_SOLEIRA, pontos=15, expoente=4.0))

    caixa_corpo = solido_extrudado("caixa", perfil, -W, W, M["pintura"],
                                   chanfro=0.03, segmentos=2, tampas_retas=True)
    partes.append(caixa_corpo)
    lataria = Superficie(caixa_corpo)

    # abas dos para-lamas
    for yc in (EIXO_DIANT, EIXO_TRAS):
        aba = arco_aba(yc, 0.47, 0.54, Z_SOLEIRA + 0.02, pontos=15, expoente=4.0)
        for lado in (1, -1):
            x0, x1 = sorted((lado * (W - 0.03), lado * (W + 0.07)))
            partes.append(solido_extrudado("aba", aba, x0, x1, M["pintura"], chanfro=0.015, segmentos=2))

    # ---------------------------------------------- para-brisa e capota de lona
    moldura = [(0.58, Z_CINT), (0.66, Z_CINT), (0.56, Z_TETO - 0.04), (0.48, Z_TETO - 0.04)]
    partes.append(solido_extrudado("moldura_parabrisa", moldura, -W + 0.01, W - 0.01,
                                   M["pintura"], chanfro=0.015, segmentos=1))
    vid = Malha("vidros")
    b, c = Vector((0.66, Z_CINT)), Vector((0.56, Z_TETO - 0.04))
    sobe = (c - b).normalized()
    normal = Vector((sobe.y, -sobe.x))           # para a frente
    if normal.x < 0:
        normal = -normal

    def ponto_pb(t, x, desloc):
        p = b.lerp(c, t) + normal * desloc
        return (x, p.x, p.y)

    for x0, x1 in ((-0.74, -0.03), (0.03, 0.74)):    # duas folhas, com a barra no meio
        vid.face([ponto_pb(0.08, x1, 0.006), ponto_pb(0.08, x0, 0.006),
                  ponto_pb(0.93, x0, 0.006), ponto_pb(0.93, x1, 0.006)], M["vidro"])
        # borracha em volta de cada folha
        dentro = [Vector(ponto_pb(t, x, 0.008)) for t, x in ((0.08, x0), (0.08, x1), (0.93, x1), (0.93, x0))]
        fora = [Vector(ponto_pb(t, x, 0.008)) for t, x in
                ((0.065, x0 - 0.014), (0.065, x1 + 0.014), (0.945, x1 + 0.014), (0.945, x0 - 0.014))]
        moldura_anel(vid, fora, dentro, M["vedacao"], Vector((0, normal.x, normal.y)))

    cab = Cabine(Z_CINT, Z_TETO, W - 0.02, W - 0.05)
    partes.append(cab.solido([(0.50, Z_CINT), (0.48, Z_TETO), (-1.92, Z_TETO), (-1.92, Z_CINT)],
                             M["lona"], chanfro=0.08))
    # janelas de plástico: portas da frente, portas de trás, laterais traseiras
    for y0, y1 in ((0.38, -0.30), (-0.40, -1.02), (-1.12, -1.78)):
        cab.janela_lateral(vid, [(y0, 1.24), (y0, 1.66), (y1, 1.66), (y1, 1.24)], M["costura"], 0.004)
        cab.janela_lateral(vid, [(y0 - 0.03, 1.27), (y0 - 0.03, 1.63), (y1 + 0.03, 1.63), (y1 + 0.03, 1.27)],
                           M["vidro"], 0.008)
    vid.quad_traseiro(-0.52, 0.52, 1.30, 1.66, -1.927, M["costura"])
    vid.quad_traseiro(-0.49, 0.49, 1.33, 1.63, -1.932, M["vidro"])
    partes.append(vid.objeto())
    for y in (-0.36, -1.08):                         # costuras do teto
        partes.append(caixa("costura", (-cab.meia_teto - 0.01, y - 0.02, Z_TETO - 0.15),
                            (cab.meia_teto + 0.01, y + 0.02, Z_TETO + 0.008), M["costura"], 0.01))
    partes += caixa_lados("vinco_lona", cab.meia_base - 0.01, cab.meia_base + 0.006, -1.9, 0.5,
                          Z_CINT + 0.0, Z_CINT + 0.035, M["costura"], 0.004)

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    yf = YF + 0.004
    det.quad_frontal(-0.44, 0.44, 0.58, 0.95, yf, M["grade"])
    aro_retangular(det, -0.44, 0.44, 0.58, 0.95, YF, 0.010, 0.006, M["pintura"])
    # Faróis: moldura pintada e aro cromado no farol redondo, por dentro da
    # máscara dos personalizados (x 0,477-0,783, z 0,617-0,903, até y 1,964).
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.4805, lado * 0.7795))
        far.quad_frontal(x0, x1, 0.6205, 0.8995, yf, M["farol"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.6205, 0.8995, YF, 0.010, 0.0025, M["pintura"])
        anel_redondo(det, (lado * 0.63, yf, 0.782), 0.108, 0.099, 0.005, M["cromo"], lados=28)
    det.quad_frontal(-0.30, 0.30, 0.958, 0.988, yf, M["nome"])
    partes.append(caixa("parachoque_d", (-0.92, 1.93, 0.40), (0.92, 2.06, 0.53), M["aco"], 0.012))
    for x in (-0.62, 0.62):
        partes.append(caixa("gancho_d", (x - 0.03, 2.06, 0.43), (x + 0.03, 2.14, 0.50), M["gancho"], 0.01))
    det.quad_frontal(-0.20, 0.20, 0.408, 0.522, 2.063, M["placa"])
    partes.append(caixa("chapa_protecao", (-0.55, 1.70, 0.28), (0.55, 1.98, 0.32), M["aco"], 0.01))

    # ---------------------------------------------- traseira
    yt = YT - 0.005
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.66, lado * 0.82))
        lan.quad_traseiro(x0, x1, 0.58, 0.72, yt, M["lanterna"], espelhar_uv=(lado < 0))
        # aro por dentro da máscara das lanternas personalizadas
        # (x 0,657-0,823, z 0,577-0,723, até y -1,956)
        aro_retangular(det, x0 + 0.0015, x1 - 0.0015, 0.5815, 0.7185, YT, 0.012, 0.003, M["aco"], frente=False)
    # juntas da tampa traseira, entre a placa e as lanternas
    for x in (-0.62, 0.62):
        lataria.friso_traseiro(det, [(x, 0.54), (x, 1.00)], 0.008, M["junta"], desloc=0.002, passos=10)
    lataria.friso_traseiro(det, [(-0.62, 0.54), (0.62, 0.54)], 0.008, M["junta"], desloc=0.002, passos=10)
    det.quad_traseiro(0.10, 0.50, 0.585, 0.70, yt, M["placa"])
    det.quad_traseiro(0.12, 0.48, 0.74, 0.775, yt, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.92, -2.05, 0.40), (0.92, -1.92, 0.52), M["aco"], 0.012))
    partes.append(caixa("engate", (-0.04, -2.14, 0.42), (0.04, -2.04, 0.48), M["gancho"], 0.01))
    for x in (-0.55, 0.0, 0.55):                       # dobradiças da tampa traseira
        partes.append(caixa("dobradica", (x - 0.03, YT - 0.02, 0.98), (x + 0.03, YT + 0.005, 1.03), M["aco"], 0.004))
    partes.append(caixa("suporte_estepe", (-0.36, -2.03, 0.80), (-0.24, YT + 0.005, 0.96), M["aco"], 0.006))
    estepe = roda("estepe", Vector((0.0, 0.0, 0.0)), 1, M["roda"], M["pneu"], M["borracha"], M["chassi"],
                  largura=LARGURA_PNEU, raio_aro=0.20, lados=24, mat_flanco=M["flanco"])
    estepe.rotation_euler = (0, 0, math.radians(-90))
    estepe.location = (-0.30, -2.08, 0.88)
    partes.append(estepe)
    partes.append(cilindro("escapamento", (0.40, -1.98, 0.34), 0.03, 0.14, "Y", M["chassi"], 10))

    # ---------------------------------------------- laterais (4 portas)
    # juntas das portas coladas na lataria; a de trás some atrás da aba do para-lama
    for y in (0.42, -0.36):
        lataria.friso_lateral(det, [(y, Z_SOLEIRA + 0.04), (y, Z_CINT - 0.02)], 0.009, M["junta"],
                              desloc=0.002, passos=40)
    lataria.friso_lateral(det, [(-1.08, 0.985), (-1.08, Z_CINT - 0.02)], 0.009, M["junta"],
                          desloc=0.002, passos=4)
    # junta do capô, por cima
    for x in (0.74, -0.74):
        lataria.friso_topo(det, [(x, 0.70), (x, 1.90)], 0.009, M["junta"], passos=14)
    lataria.friso_topo(det, [(-0.74, 0.70), (0.74, 0.70)], 0.009, M["junta"], passos=8)
    # maçanetas em rebaixos
    for y in (-0.22, -0.95):
        lataria.placa_lateral(det, y - 0.065, y + 0.065, 0.92, 0.96, M["junta"], 0.0015, uv=False)
        partes += lataria.peca_lateral("macaneta", y - 0.05, y + 0.05, 0.93, 0.95, 0.014, M["aco"], 0.005)
    # tampa do tanque redonda, só do lado direito, atrás da roda de trás
    partes.append(cilindro("bocal_tanque", (W + 0.006, -1.865, 0.80), 0.050, 0.012, "X", M["aco"], 20))
    partes.append(cilindro("tampa_tanque", (W + 0.014, -1.865, 0.80), 0.036, 0.010, "X", M["aco"], 20))
    for y in (0.40, -0.40):
        for z in (0.58, 0.92):
            partes += caixa_lados("dobradica", W - 0.01, W + 0.016, y - 0.03, y + 0.03, z, z + 0.05, M["aco"], 0.004)
    partes += caixa_lados("estribo", W - 0.06, W + 0.06, -0.74, 0.78, 0.36, 0.40, M["aco"], 0.008)
    for lado in (1, -1):
        x0, x1 = sorted((lado * (W - 0.02), lado * (W + 0.10)))
        partes.append(caixa("haste_retrovisor", (x0, 0.58, 1.10), (x1, 0.61, 1.13), M["aco"], 0.004))
        partes.append(cilindro("retrovisor", (lado * (W + 0.12), 0.60, 1.18), 0.07, 0.03, "Y", M["aco"], 20))
        partes.append(cilindro("espelho", (lado * (W + 0.12), 0.583, 1.18), 0.062, 0.004, "Y", M["espelho"], 20))
    partes.append(cilindro("antena", (-0.74, -1.78, 1.75), 0.006, 1.40, "Z", M["aco"], 4))
    partes.append(cilindro("base_antena", (-0.74, -1.78, 1.06), 0.03, 0.06, "Z", M["aco"], 8))
    for x in (-0.50, 0.04):                           # limpadores pendurados no alto
        partes.append(caixa("limpador", (x, 0.60, Z_TETO - 0.12), (x + 0.46, 0.63, Z_TETO - 0.10),
                            M["aco"], 0.004))

    # ---------------------------------------------- chassi, eixos e caixas de roda
    partes += caixa_lados("longarina", 0.40, 0.50, -1.85, 1.85, 0.30, 0.42, M["chassi"], 0.01)
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes.append(cilindro("eixo", (0, yc, RAIO_RODA), 0.045, 1.30, "X", M["chassi"], 8))
        partes.append(cilindro("diferencial", (0.10, yc, RAIO_RODA), 0.13, 0.20, "Y", M["chassi"], 10))
        partes += caixa_lados("paralama_int", 0.62, 0.64, yc - 0.50, yc + 0.50, 0.40, 0.92, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.62, W - 0.01, yc - 0.50, yc + 0.50, 0.86, 0.89, M["chassi"], 0.0)
    partes.append(caixa("assoalho", (-W + 0.02, -1.88, Z_SOLEIRA - 0.02), (W - 0.02, 1.88, Z_SOLEIRA + 0.01),
                        M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.20,
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.0)
