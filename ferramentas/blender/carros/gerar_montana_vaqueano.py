"""Gera a Montana Vaqueano, a ambulância da Montana Motores.

Perua grande de quatro portas e tração traseira, de 1980, no espírito das
peruas que viravam ambulância e viatura no Brasil dos anos 70 e 80, na
versão de ambulância: a frente alta da família do Boiadeiro (grade cromada
larga e um farol redondo de cada lado), teto alto de fibra da coluna do meio
para trás, vidros de trás jateados, duas portas atrás, faixa vermelha dos
lados, AMBULÂNCIA no teto alto, na traseira e espelhado no capô, e o
giroflex vermelho na frente do teto alto, com mais duas luzes atrás.

As luzes do giroflex usam os materiais giroflex_a e giroflex_b (as duas
fases do pisca), que o jogo acende alternando quando o giroflex está ligado.

    blender --background --python ferramentas/blender/carros/gerar_montana_vaqueano.py [-- --previa]
    (ou: python gerar_montana_vaqueano.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/montana_vaqueano.glb
"""

import math
import os
import sys
from functools import partial

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

# Entre-eixos de 2,90 m e roda de 0,35 m (repetidos no .tres, grupo Rodas).
comum.geometria(eixo_diant=1.50, eixo_tras=-1.40, raio_roda=0.35)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import gerar_montana_tropeiro as tropeiro  # noqa: E402
import gerar_montana_boiadeiro as boiadeiro  # noqa: E402

cilindro_s = partial(comum.cilindro, suave=True)

NOME = "montana_vaqueano"
COR_PINTURA = (0.90, 0.90, 0.88)    # branco de frota
VERMELHO = (0.72, 0.05, 0.04)
RODA_X = 0.80
LARGURA_PNEU = 0.21
W = 0.92                            # meia largura da carroceria
Z_CINT = 1.00                       # linha de cintura
Z_TETO = 1.62                       # teto da cabine
Z_TETO_ALTO = 1.98                  # teto alto de fibra
Y_FRENTE = 2.45
Y_TRAS = -2.48
CROMO_TEX = tropeiro.CROMO_TEX


# ------------------------------------------------------------------ texturas

def _ambulancia(escala, cor, sombra=None):
    """AMBULÂNCIA com o circunflexo no Â, em fundo transparente."""
    txt = "AMBULANCIA"
    w = largura_texto(txt, escala) + 2 * escala
    h = 10 * escala
    img = np.zeros((h, w, 4), dtype=np.float32)
    y = 3 * escala
    if sombra is not None:
        texto(img, txt, escala + max(1, escala // 3), y + max(1, escala // 3), escala, sombra)
    texto(img, txt, escala, y, escala, cor)
    # circunflexo sobre o A de índice 5
    x = escala + 5 * 6 * escala
    ret(img, x + 2 * escala, y - 3 * escala, x + 3 * escala, y - 2 * escala, cor)
    for a in (1, 3):
        ret(img, x + a * escala, y - 2 * escala, x + (a + 1) * escala, y - 1 * escala, cor)
    return img


def tex_letreiro_lado():
    return _ambulancia(4, VERMELHO)


def tex_letreiro_capo():
    """Espelhado, para se ler no retrovisor de quem vai na frente."""
    return np.ascontiguousarray(np.fliplr(_ambulancia(4, VERMELHO)))


def tex_porta_hospital():
    """HOSPITAL DA ILHA na porta da frente."""
    w, h = 256, 40
    img = np.zeros((h, w, 4), dtype=np.float32)
    x = (w - largura_texto("HOSPITAL DA ILHA", 2)) // 2
    texto(img, "HOSPITAL DA ILHA", x, 6, 2, VERMELHO)
    x = (w - largura_texto("RESGATE 24H", 2)) // 2
    texto(img, "RESGATE 24H", x, 24, 2, (0.10, 0.10, 0.12))
    return img


def tex_jateado():
    """Vidro jateado: branco leitoso com uma faixa transparente em cima."""
    img = nova_img(32, 32, (0.78, 0.80, 0.80))
    ret(img, 0, 0, 32, 6, (0.05, 0.07, 0.09))
    return img


def tex_letreiro_vaqueano():
    return tex_letreiro("VAQUEANO")


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("vaqueano_farol", boiadeiro.tex_farol(), pasta),
        "grade": salvar_png("vaqueano_grade", boiadeiro.tex_grade(), pasta),
        "lanterna": salvar_png("vaqueano_lanterna", boiadeiro.tex_lanterna(), pasta),
        "seta": salvar_png("vaqueano_seta", tropeiro.tex_seta(), pasta),
        "lat_d": salvar_png("vaqueano_lateral_ambar", boiadeiro.tex_lateral((0.92, 0.42, 0.05)), pasta),
        "placa": salvar_png("vaqueano_placa", tex_placa("IHA-1980"), pasta),
        "nome": salvar_png("vaqueano_letreiro_montana", tex_letreiro("MONTANA", 5), pasta),
        "modelo": salvar_png("vaqueano_letreiro", tex_letreiro_vaqueano(), pasta),
        "amb_lado": salvar_png("vaqueano_ambulancia", tex_letreiro_lado(), pasta),
        "amb_capo": salvar_png("vaqueano_ambulancia_espelhada", tex_letreiro_capo(), pasta),
        "porta": salvar_png("vaqueano_hospital", tex_porta_hospital(), pasta),
        "jateado": salvar_png("vaqueano_jateado", tex_jateado(), pasta),
        "roda": salvar_png("vaqueano_roda", boiadeiro.tex_roda(), pasta),
        "pneu": salvar_png("vaqueano_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("vaqueano_flanco", tex_flanco("CAICARA MISTO 215-75 R15"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.05, aspereza_pintura=0.35)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.7, 0.3, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "seta": material("seta", (1, 1, 1), 0.1, 0.2, T["seta"]),
        "lat_d": material("lateral_ambar", (1, 1, 1), 0.3, 0.3, T["lat_d"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_montana", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_vaqueano", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "amb_lado": material("letreiro_ambulancia", (1, 1, 1), 0.0, 0.4, T["amb_lado"], recorte=True),
        "amb_capo": material("letreiro_ambulancia_capo", (1, 1, 1), 0.0, 0.4, T["amb_capo"], recorte=True),
        "faixa": material("faixa_vermelha", VERMELHO, 0.0, 0.4),
        "porta": material("letreiro_hospital", (1, 1, 1), 0.0, 0.4, T["porta"], recorte=True),
        "jateado": material("vidro_jateado", (1, 1, 1), 0.1, 0.25, T["jateado"]),
        "roda": material("roda", (1, 1, 1), 0.4, 0.4, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "aco": material("aco", (0.30, 0.30, 0.32), 0.6, 0.45),
        "branco_lente": material("lente_cena_modelo", (0.92, 0.92, 0.88), 0.2, 0.15),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
        # As duas fases do giroflex: o jogo acende uma de cada vez.
        "gir_a": material("giroflex_a", (0.80, 0.04, 0.03), 0.1, 0.15),
        "gir_b": material("giroflex_b", (0.80, 0.04, 0.03), 0.1, 0.15),
    })

    partes = []

    def afinar(co):
        if co.y > Y_FRENTE - 0.20:
            t = (co.y - (Y_FRENTE - 0.20)) / 0.20
            co.x *= 1.0 - 0.02 * t * t
        if co.z > 0.80 and abs(co.x) > 0.5:
            co.x *= 1.0 - 0.02 * (co.z - 0.80) / 0.20
        return co

    # ---------------------------------------------- carroceria (maciça, inteira)
    yt = Y_TRAS
    perfil = sem_repetidos([
        (yt + 0.05, 0.32), (yt, 0.40), (yt, Z_CINT - 0.02), (yt + 0.03, Z_CINT),
        (0.40, Z_CINT), (1.70, 0.995), (Y_FRENTE - 0.06, 0.985), (Y_FRENTE - 0.01, 0.965),
        (Y_FRENTE, 0.42), (Y_FRENTE - 0.05, 0.34),
    ] + arco_caixa(EIXO_DIANT, 0.47, 0.32, pontos=15, expoente=2.6)
      + [(0.70, 0.29), (-0.60, 0.29)]
      + arco_caixa(EIXO_TRAS, 0.47, 0.32, pontos=15, expoente=2.6)
      + [(yt + 0.12, 0.32)])
    corpo = solido_extrudado("corpo", perfil, -W, W, M["pintura"], chanfro=0.045, segmentos=3,
                             ajuste=afinar, tampas_retas=True)
    partes.append(corpo)

    # ---------------------------------------------- cabine de perua
    cab = Cabine(Z_CINT, Z_TETO, 0.88, 0.80)
    para_brisa = [(0.42, Z_CINT), (0.08, Z_TETO)]
    traseira_cab = [(yt + 0.08, Z_TETO), (yt + 0.02, Z_CINT)]
    partes.append(cab.solido(para_brisa + traseira_cab, M["pintura"], chanfro=0.04))

    # Teto alto de fibra, da coluna do meio para trás, um pouco mais largo.
    teto_alto = solido_extrudado("teto_alto", [
        (-0.02, Z_TETO - 0.03), (-0.30, Z_TETO_ALTO), (yt + 0.08, Z_TETO_ALTO),
        (yt - 0.01, Z_TETO_ALTO - 0.06), (yt - 0.01, Z_TETO - 0.03),
    ], -0.83, 0.83, M["pintura"], chanfro=0.05, segmentos=3, tampas_retas=True)
    partes.append(teto_alto)
    # filete onde a fibra encontra a lataria
    partes += caixa_lados("junta_teto", 0.80, 0.835, yt + 0.02, -0.05, Z_TETO - 0.045,
                          Z_TETO - 0.025, M["junta"], 0.0)

    # Vidros: os da frente comuns, os de trás jateados.
    vid = Malha("vidros")
    dlo = [(0.39, 1.02), (0.105, 1.58), (yt + 0.12, 1.58), (yt + 0.08, 1.02)]
    cab.janela_lateral(vid, dlo, M["vedacao"], 0.004)
    janelas = [
        ([(0.33, 1.05), (0.11, 1.55), (-0.50, 1.55), (-0.50, 1.05)], M["vidro"]),
        ([(-0.60, 1.05), (-0.60, 1.55), (-1.38, 1.55), (-1.38, 1.05)], M["vidro"]),
        ([(-1.48, 1.05), (-1.48, 1.55), (yt + 0.18, 1.55), (yt + 0.15, 1.05)], M["jateado"]),
    ]
    for jan, mat in janelas:
        cab.janela_lateral(vid, jan, mat, 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.010, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, *para_brisa, 0.045, 0.06, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *para_brisa, 0.045, 0.06, 0.024, M["cromo"], True)
    # as duas portas de trás, com vidro jateado
    vigia = ((yt + 0.02, Z_CINT), (yt + 0.08, Z_TETO))
    cab.vidro_inclinado(vid, *vigia, 0.12, 0.10, M["jateado"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, *vigia, 0.12, 0.10, 0.020, M["vedacao"], False)
    partes.append(vid.objeto())
    partes.append(caixa("montante_portas", (-0.02, yt - 0.012, Z_CINT + 0.02),
                        (0.02, yt + 0.07, Z_TETO - 0.03), M["vedacao"], 0.0))

    det = Malha("detalhes")
    lataria = Superficie(corpo)
    alto = Superficie(teto_alto)

    # ---------------------------------------------- frente (a do Boiadeiro)
    yf = Y_FRENTE + 0.005
    partes.append(caixa("moldura_grade", (-0.86, Y_FRENTE - 0.02, 0.52), (0.86, Y_FRENTE + 0.01, 0.88),
                        M["cromo"], 0.012))
    det.quad_frontal(-0.50, 0.50, 0.55, 0.85, yf + 0.008, M["grade"])
    # barras deitadas cromadas em relevo, sobre as da figura, e a barra do meio
    for k in range(5):
        z = 0.585 + 0.06 * k
        partes.append(cilindro_s("barra_grade", (0, yf + 0.016, z), 0.009, 0.98, "X", M["cromo"], 8))
    partes.append(caixa("barra_meio", (-0.015, yf + 0.004, 0.555), (0.015, yf + 0.030, 0.845), M["cromo"], 0.006))
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.52, lado * 0.83))
        far.quad_frontal(x0, x1, 0.545, 0.855, yf + 0.008, M["farol"])
        anel_redondo(det, (lado * 0.675, Y_FRENTE + 0.01, 0.70), 0.145, 0.127, 0.011, M["cromo"])
    det.quad_frontal(-0.38, 0.38, 0.905, 0.955, yf - 0.012, M["nome"])
    yp = Y_FRENTE + 0.10
    perfil_pc = [(Y_FRENTE - 0.01, 0.32), (yp - 0.03, 0.32), (yp, 0.35), (yp + 0.005, 0.405), (yp, 0.46),
                 (yp - 0.03, 0.49), (Y_FRENTE - 0.01, 0.49)]
    partes.append(solido_extrudado("parachoque_d", perfil_pc, -0.95, 0.95, M["cromo"], chanfro=0.03, segmentos=3,
                                   tampas_retas=True, limitar=False))
    for x in (-0.86, -0.32, 0.32, 0.86):
        partes.append(cilindro_s("parafuso", (x, yp + 0.004, 0.405), 0.011, 0.012, "Y", M["aco"], 10))
    for lado in (1, -1):
        x = lado * 0.40
        partes.append(tubo("gancho", [(x, yp - 0.12, 0.30), (x, yp - 0.09, 0.24), (x, yp - 0.03, 0.225),
                                      (x, yp + 0.02, 0.245), (x, yp + 0.03, 0.29)], 0.016, M["chassi"], 8))
    partes += caixa_lados("parachoque_d_lat", 0.88, 0.955, Y_FRENTE - 0.20, Y_FRENTE + 0.06, 0.33, 0.48,
                          M["cromo"], 0.02)
    partes.append(caixa("avental", (-0.86, Y_FRENTE - 0.06, 0.24), (0.86, Y_FRENTE + 0.02, 0.33),
                        M["chassi"], 0.01))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.55, lado * 0.78))
        det.quad_frontal(x0, x1, 0.37, 0.43, Y_FRENTE + 0.102, M["seta"])
    partes.append(caixa("suporte_placa", (-0.215, Y_FRENTE + 0.095, 0.33), (0.215, Y_FRENTE + 0.105, 0.48),
                        M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.34, 0.47, Y_FRENTE + 0.107, M["placa"])

    # AMBULÂNCIA espelhado no capô, perto da frente.
    def capo(y):
        return lataria.topo(0.0, y)[0].z
    ya, yb = Y_FRENTE - 0.62, Y_FRENTE - 0.22
    xa = 0.62
    det.face([(xa, ya, capo(ya) + 0.004), (-xa, ya, capo(ya) + 0.004),
              (-xa, yb, capo(yb) + 0.004), (xa, yb, capo(yb) + 0.004)], M["amb_capo"],
             [(1, 0), (0, 0), (0, 1), (1, 1)])

    # ---------------------------------------------- traseira
    yl = yt - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.765, lado * 0.85))
        lan.quad_traseiro(x0, x1, 0.60, 0.95, yl, M["lanterna"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.60, 0.95, yl, 0.008, 0.008, M["cromo"], frente=False)
    # portas de trás: junta do meio e contorno
    lataria.friso_traseiro(det, [(0.0, 0.42), (0.0, Z_CINT - 0.01)], 0.008, M["junta"], passos=4)
    for x in (0.73, -0.73):
        lataria.friso_traseiro(det, [(x, 0.42), (x, Z_CINT - 0.01)], 0.008, M["junta"], passos=4)
    det.quad_traseiro(-0.56, 0.56, 0.78, 0.89, yl, M["amb_lado"])
    partes.append(caixa("concha_macaneta", (0.03, yt - 0.003, 0.69), (0.21, yt + 0.01, 0.74), M["vedacao"], 0.0))
    partes.append(caixa("macaneta_traseira", (0.05, yt - 0.022, 0.705), (0.19, yt + 0.003, 0.725), M["cromo"], 0.006))
    for x in (-0.66, 0.66):     # pega-mão das portas de trás
        partes.append(tubo("pega_mao_t", [(x, yt + 0.01, 0.62), (x, yt - 0.04, 0.64), (x, yt - 0.045, 0.68),
                                          (x, yt - 0.045, 0.90), (x, yt - 0.04, 0.94), (x, yt + 0.01, 0.96)],
                           0.011, M["cromo"], 8))
    yq = yt - 0.10
    perfil_pt = [(yt + 0.01, 0.32), (yq + 0.03, 0.32), (yq, 0.35), (yq - 0.005, 0.40), (yq, 0.45),
                 (yq + 0.03, 0.48), (yt + 0.01, 0.48)]
    partes.append(solido_extrudado("parachoque_t", perfil_pt, -0.95, 0.95, M["cromo"], chanfro=0.03, segmentos=3,
                                   tampas_retas=True, limitar=False))
    for x in (-0.86, -0.60, 0.60, 0.86):
        partes.append(cilindro_s("parafuso", (x, yq - 0.009, 0.40), 0.011, 0.012, "Y", M["aco"], 10))
    partes.append(caixa("degrau", (-0.50, yt - 0.26, 0.36), (0.50, yt - 0.09, 0.39), M["borracha"], 0.01))
    for k in range(5):
        partes.append(caixa("friso_degrau", (-0.47, yt - 0.245 + 0.032 * k, 0.388), (0.47, yt - 0.23 + 0.032 * k, 0.397),
                            M["chassi"], 0.0))
    for x in (-0.40, 0.40):
        partes.append(caixa("suporte_degrau", (x - 0.03, yt - 0.24, 0.30), (x + 0.03, yt - 0.08, 0.36),
                            M["chassi"], 0.004))
    partes.append(caixa("suporte_placa_t", (-0.215, yt - 0.11, 0.39), (0.215, yt - 0.10, 0.52),
                        M["chassi"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.40, 0.51, yt - 0.112, M["placa"])
    partes.append(cilindro("escapamento", (0.62, yt + 0.05, 0.24), 0.04, 0.22, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais
    lataria.friso_lateral(det, [(yt + 0.06, 0.84), (Y_FRENTE - 0.08, 0.84)], 0.11, M["faixa"],
                          desloc=0.010, passos=60)
    lataria.placa_lateral(det, Y_FRENTE - 0.40, Y_FRENTE - 0.30, 0.71, 0.75, M["lat_d"], 0.003, divisoes=(2, 2))
    lataria.placa_lateral(det, -2.40, -2.00, 0.62, 0.67, M["modelo"], 0.003, divisoes=(6, 2), legivel=True)
    lataria.placa_lateral(det, -0.40, 0.30, 0.55, 0.72, M["porta"], 0.003, divisoes=(6, 3), legivel=True)
    # juntas das quatro portas e do capô
    for y, z0 in ((0.405, 0.33), (-0.555, 0.33), (-1.43, 0.84)):
        lataria.friso_lateral(det, [(y, z0), (y, 0.98)], 0.008, M["junta"], desloc=0.002, passos=80)
    for x in (0.80, -0.80):
        lataria.friso_topo(det, [(x, 0.45), (x, Y_FRENTE - 0.06)], 0.008, M["junta"], passos=12)
    lataria.friso_topo(det, [(-0.80, 0.45), (0.80, 0.45)], 0.008, M["junta"], passos=4)
    for y0 in (-0.48, -1.36):
        lataria.placa_lateral(det, y0 - 0.015, y0 + 0.155, 0.917, 0.963, M["junta"], 0.0015, uv=False)
        partes += lataria.peca_lateral("macaneta", y0, y0 + 0.14, 0.93, 0.95, 0.012, M["cromo"])
    partes += lataria.peca_lateral("tampa_tanque", -1.95, -1.82, 0.62, 0.70, 0.006, M["cromo"], 0.01, lados=(1,))
    # quebra-vento na janela da frente e as luzes de cena dos lados do teto alto
    for lado in (1, -1):
        partes.append(tubo("quebra_vento", [(lado * (cab.meia(z) + 0.004), 0.20, z) for z in (1.05, 1.30, 1.54)],
                           0.010, M["vedacao"], 6))
        for y0 in (-1.05, -2.25):
            a0, b0 = sorted((lado * 0.83, lado * 0.845))
            partes.append(caixa("luz_cena", (a0, y0, Z_TETO + 0.10), (b0, y0 + 0.16, Z_TETO + 0.17), M["chassi"], 0.004))
            a0, b0 = sorted((lado * 0.845, lado * 0.85))
            partes.append(caixa("lente_cena", (a0, y0 + 0.01, Z_TETO + 0.11), (b0, y0 + 0.15, Z_TETO + 0.16), M["branco_lente"], 0.0))
    # AMBULÂNCIA nos dois lados do teto alto
    alto.placa_lateral(det, -2.15, -0.55, Z_TETO + 0.06, Z_TETO + 0.26, M["amb_lado"], 0.003,
                       divisoes=(8, 2), legivel=True)
    for lado in (1, -1):
        xb0, xb1 = sorted((lado * 0.84, lado * 1.00))
        for z in (1.12, 1.28):
            partes.append(tubo("retrovisor_braco", [(lado * 0.84, 0.31, z - 0.02), (lado * 0.90, 0.31, z),
                                                    (lado * 0.99, 0.31, z)], 0.011, M["cromo"], 8))
        x0, x1 = sorted((lado * 0.97, lado * 1.07))
        partes.append(caixa("retrovisor", (x0, 0.27, 1.07), (x1, 0.33, 1.31), M["cromo"], 0.012))
        det.quad_traseiro(x0 + 0.008, x1 - 0.008, 1.08, 1.30, 0.267, M["vidro"])
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.50, yc + 0.50, 0.18, 0.86, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.88, yc - 0.50, yc + 0.50, 0.80, 0.84, M["chassi"], 0.0)
    # limpadores: pivô, braço e palheta deitados no para-brisa
    y_vid = lambda z: 0.42 - 0.34 * (z - Z_CINT) / (Z_TETO - Z_CINT)
    for x in (-0.42, 0.06):
        partes.append(cilindro_s("pivo_limpador", (x, y_vid(1.015) + 0.012, 1.015), 0.016, 0.04, "Z", M["chassi"], 10))
        partes.append(tubo("braco_limpador", [(x, y_vid(1.03) + 0.020, 1.03), (x + 0.16, y_vid(1.08) + 0.020, 1.08),
                                              (x + 0.25, y_vid(1.10) + 0.016, 1.10)], 0.007, M["chassi"], 5))
        partes.append(tubo("palheta", [(x + 0.03, y_vid(1.095) + 0.010, 1.095), (x + 0.40, y_vid(1.11) + 0.010, 1.11)],
                           0.009, M["chassi"], 5))
    for lado in (1, -1):
        a, b = sorted((lado * 0.66, lado * 0.90))
        for yc in (EIXO_DIANT, EIXO_TRAS):
            partes.append(caixa("parabarro", (a, yc - 0.49, 0.14), (b, yc - 0.47, 0.42), M["borracha"], 0.0))
            partes.append(caixa("friso_parabarro", (a - 0.004, yc - 0.495, 0.135), (b + 0.004, yc - 0.465, 0.17),
                                M["aco"], 0.0))
    # exaustor redondo e antena do rádio no teto alto
    partes.append(cilindro_s("exaustor", (0.0, -1.55, Z_TETO_ALTO + 0.03), 0.17, 0.06, "Z", M["plastico"], 18))
    partes.append(cilindro_s("tampa_exaustor", (0.0, -1.55, Z_TETO_ALTO + 0.075), 0.13, 0.03, "Z", M["aco"], 18))
    partes.append(cilindro_s("base_antena", (-0.55, -2.15, Z_TETO_ALTO + 0.015), 0.03, 0.03, "Z", M["chassi"], 10))
    partes.append(cilindro_s("antena", (-0.55, -2.15, Z_TETO_ALTO + 0.33), 0.005, 0.60, "Z", M["chassi"], 6))
    partes.append(caixa("assoalho", (-0.78, yt + 0.15, 0.24), (0.78, Y_FRENTE - 0.15, 0.29), M["chassi"], 0.0))

    # ---------------------------------------------- giroflex
    # Barra na frente do teto alto: base preta, dois domos vermelhos (um de
    # cada fase) e a corneta da sirene no meio. Atrás, uma luz em cada canto,
    # cruzada com as da frente.
    zt = Z_TETO_ALTO
    partes.append(caixa("giroflex_base", (-0.60, -0.56, zt - 0.005), (0.60, -0.36, zt + 0.05), M["plastico"], 0.012))
    gir = Malha("giroflex")
    for lado, mat in ((1, M["gir_a"]), (-1, M["gir_b"])):
        partes.append(cilindro("giroflex_domo", (lado * 0.38, -0.46, zt + 0.12), 0.085, 0.14, "Z", mat, 14,
                               suave=True))
        partes.append(cilindro("giroflex_tampa", (lado * 0.38, -0.46, zt + 0.197), 0.07, 0.015, "Z",
                               M["plastico"], 14))
        partes.append(cilindro_s("giroflex_anel", (lado * 0.38, -0.46, zt + 0.06), 0.095, 0.02, "Z", M["cromo"], 16))
    partes.append(caixa("sirene", (-0.12, -0.52, zt + 0.05), (0.12, -0.38, zt + 0.15), M["cromo"], 0.02))
    partes.append(caixa("sirene_grade", (-0.10, -0.355, zt + 0.065), (0.10, -0.345, zt + 0.135),
                        M["plastico"], 0.0))
    for lado, mat in ((1, M["gir_b"]), (-1, M["gir_a"])):
        x0, x1 = sorted((lado * 0.56, lado * 0.76))
        partes.append(caixa("luz_traseira_alta", (x0, yt - 0.025, zt - 0.17), (x1, yt + 0.02, zt - 0.08), mat, 0.012))
    gir_ob = gir.objeto() if gir.mats else None
    if gir_ob is not None:
        partes.append(gir_ob)

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.22,
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=5.0, alvo_z=0.9)
