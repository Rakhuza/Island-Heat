"""Gera o Norrvik Älg, o cavalo mecânico da Norrvik.

Cavalo mecânico bicudo de dois eixos (4x2) do começo dos anos 80, no
espírito dos V8 suecos que dominaram as estradas brasileiras: capô comprido e
quadrado com grade cromada alta e NORRVIK no alto, para-lamas largos e
quadrados, faróis retangulares no para-choque, cabine leito alta com pala de
sol sobre o para-brisa e buzinas a ar no teto, chaminé de escape cromada atrás
da cabine, filtro de ar, tanques dos dois lados, passarela e tanques de ar
entre a cabine e a quinta roda, que fica sobre o eixo de
trás, para-lamas de quarto nas rodas de trás e a barra de luzes no fim do
chassi. Rodado duplo atrás (só visual). Estilo PS2.

    blender --background --python ferramentas/blender/carros/gerar_norrvik_alg.py [-- --previa]

Saída: assets/modelos/carros/norrvik_alg.glb
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=2.20, eixo_tras=-2.45, raio_roda=0.53)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import caminhao  # noqa: E402

NOME = "norrvik_alg"
COR_PINTURA = (0.58, 0.09, 0.08)    # vermelho
RODA_X = 1.00
DUPLA = 0.30
W_CAB = 1.22
Y_CAB_T = -0.85
Y_CAB_F = 1.40
Y_FRENTE = 3.55
Z_CAB_B = 1.00
Z_CINT = 1.95
Z_TETO = 3.05
Y_FIM = -3.55
Y_QUINTA = -2.30                    # longe da cabine: a quina da carreta gira a 1,39 m do pino
Z_QUINTA = 1.28
CROMO_TEX = (0.82, 0.83, 0.85)


def tex_grade():
    """Grade alta de frisos horizontais cromados, com NORRVIK no alto."""
    w, h = 256, 160
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    ret(img, 0, 0, w, 30, CROMO_TEX)
    x = (w - largura_texto("NORRVIK", 3, 2)) // 2
    texto(img, "NORRVIK", x + 1, 6, 3, (0.10, 0.10, 0.11), 2)
    texto(img, "NORRVIK", x, 5, 3, (0.05, 0.12, 0.40), 2)
    for y in range(36, h - 6, 9):
        ret(img, 4, y, w - 4, y + 5, (0.62, 0.63, 0.65))
        ret(img, 4, y, w - 4, y + 2, (0.88, 0.89, 0.91))
    ret(img, 0, 30, 4, h, CROMO_TEX)
    ret(img, w - 4, 30, w, h, CROMO_TEX)
    ret(img, 0, h - 5, w, h, CROMO_TEX)
    return img


def tex_farol():
    """Farol retangular duplo, de para-choque."""
    w, h = 96, 48
    img = nova_img(w, h, (0.05, 0.05, 0.06))
    for x0 in (4, 50):
        ret(img, x0, 6, x0 + 42, h - 6, (0.72, 0.74, 0.78))
        yy, xx = np.mgrid[0:h, 0:w]
        sel = (xx >= x0) & (xx < x0 + 42) & (yy > 6) & (yy < h - 6) & ((xx % 5 == 0) | (yy % 5 == 0))
        img[sel, :3] *= 0.85
        ret(img, x0 + 6, 10, x0 + 16, 20, (0.98, 0.98, 1.0))
    return img


def construir():
    pasta = pasta_temporaria()
    T = {
        "grade": salvar_png("alg_grade", tex_grade(), pasta),
        "farol": salvar_png("alg_farol", tex_farol(), pasta),
        "lanterna": salvar_png("alg_lanterna", caminhao.tex_lanterna(), pasta),
        "ambar": salvar_png("alg_ambar", caminhao.tex_ambar(), pasta),
        "placa": salvar_png("alg_placa", tex_placa("IHN-1981"), pasta),
        "nome": salvar_png("alg_letreiro", tex_letreiro("V8 TURBO"), pasta),
        "roda": salvar_png("alg_roda", caminhao.tex_roda((0.78, 0.79, 0.80), 0.31, 6), pasta),
        "pneu": salvar_png("alg_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("alg_flanco", tex_flanco("ASFALTEC CARGA 1100-22"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.1, aspereza_pintura=0.35)   # sólida de frota
    M.update({
        "grade": material("grade", (1, 1, 1), 0.7, 0.3, T["grade"]),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (1, 1, 1), 0.1, 0.2, T["ambar"], emissao=0.5),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_alg", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.5, 0.35, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "aco": material("aco_cinza", (0.30, 0.30, 0.32), 0.6, 0.45),
        "tanque": material("tanque", (0.74, 0.75, 0.77), 0.85, 0.25),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.20, 0.03, 0.03), 0.0, 0.9),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi e eixos
    partes += caixa_lados("longarina", 0.42, 0.50, Y_FIM + 0.05, Y_FRENTE - 0.10, 0.76, 1.06, M["chassi"], 0.0)
    for y in (-3.35, -1.75, -0.8, 0.4, 1.6, 3.2):
        partes.append(caixa("travessa", (-0.42, y - 0.05, 0.80), (0.42, y + 0.05, 1.02), M["chassi"], 0.0))
    partes.append(cilindro("eixo_t", (0, EIXO_TRAS, RAIO_RODA), 0.09, 2 * RODA_X - 0.25, "X", M["chassi"], 8))
    partes.append(cilindro("diferencial", (0, EIXO_TRAS, RAIO_RODA), 0.26, 0.34, "Y", M["chassi"], 12))
    partes.append(cilindro("cardan", (0, (EIXO_TRAS + 1.2) / 2, 0.70), 0.06, 1.2 - EIXO_TRAS - 0.4, "Y", M["chassi"], 8))

    # ---------------------------------------------- capô e grade
    partes.append(solido_extrudado("capo", [(Y_CAB_F - 0.02, 1.00), (Y_FRENTE, 1.00), (Y_FRENTE, 1.76),
                                   (Y_FRENTE - 0.06, 1.82), (Y_CAB_F - 0.02, 1.86)], -0.80, 0.80,
                                   M["pintura"], chanfro=0.04, segmentos=3, tampas_retas=True))
    det.quad_frontal(-0.72, 0.72, 1.04, 1.76, Y_FRENTE + 0.004, M["grade"])
    for lado in (1, -1):
        x = lado * 0.805
        y0, y1, z0, z1 = 2.60, 3.30, 1.62, 1.70
        pts = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        det.face(pts if lado == 1 else [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], M["nome"], uvs)

    # ---------------------------------------------- para-lamas
    perfil = sem_repetidos([
        (Y_CAB_F - 0.02, 0.98), (Y_CAB_F - 0.02, 1.46), (Y_FRENTE - 0.05, 1.46), (Y_FRENTE, 1.40), (Y_FRENTE, 0.98),
    ] + arco_caixa(EIXO_DIANT, 0.70, 0.98, pontos=11, expoente=3.2))
    for lado in (1, -1):
        a, b = sorted((lado * 0.80, lado * 1.22))
        partes.append(solido_extrudado("paralama", perfil, a, b, M["pintura"], chanfro=0.04, segmentos=3, tampas_retas=True))
        x0, x1 = sorted((lado * 0.86, lado * 1.16))
        det.quad_frontal(x0, x1, 1.32, 1.40, Y_FRENTE + 0.004, M["ambar"])

    # ---------------------------------------------- para-choque com os faróis
    partes.append(caixa("parachoque_d", (-1.24, Y_FRENTE - 0.02, 0.56), (1.24, Y_FRENTE + 0.20, 0.98), M["aco"], 0.03))
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.70, lado * 1.12))
        far.quad_frontal(x0, x1, 0.68, 0.88, Y_FRENTE + 0.204, M["farol"])
    partes.append(caixa("suporte_placa", (-0.215, Y_FRENTE + 0.195, 0.62), (0.215, Y_FRENTE + 0.205, 0.77), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.63, 0.76, Y_FRENTE + 0.208, M["placa"])
    partes.append(caixa("defletor_baixo", (-1.10, Y_FRENTE - 0.05, 0.46), (1.10, Y_FRENTE + 0.12, 0.57), M["chassi"], 0.01))

    # ---------------------------------------------- cabine leito
    cabine_baixa = solido_extrudado("cabine_baixa", [(Y_CAB_T, Z_CAB_B), (Y_CAB_F, Z_CAB_B), (Y_CAB_F, Z_CINT), (Y_CAB_T, Z_CINT)],
                                    -W_CAB, W_CAB, M["pintura"], chanfro=0.05, segmentos=3, tampas_retas=True)
    partes.append(cabine_baixa)
    sup_baixa = Superficie(cabine_baixa)
    cab = Cabine(Z_CINT, Z_TETO, W_CAB - 0.02, W_CAB - 0.10)
    para_brisa = [(Y_CAB_F - 0.02, Z_CINT), (Y_CAB_F - 0.12, 2.92)]
    cab_alta = cab.solido(para_brisa + [(Y_CAB_F - 0.18, Z_TETO), (Y_CAB_T + 0.02, Z_TETO), (Y_CAB_T, Z_CINT)],
                          M["pintura"], chanfro=0.06)
    partes.append(cab_alta)
    sup_alta = Superficie(cab_alta)
    vid = Malha("vidros")
    cab.vidro_inclinado(vid, *para_brisa, 0.04, 0.05, M["chassi"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.06, 0.07, M["vidro"], 0.008, True)
    cab.janela_lateral(vid, [(1.30, 2.00), (1.22, 2.84), (0.30, 2.84), (0.30, 2.00)], M["chassi"], 0.004)
    # vidros da porta, o quebra-vento e a janelinha do leito com borracha
    for jan in ([(1.25, 2.04), (1.18, 2.80), (0.85, 2.80), (0.85, 2.04)],
                [(0.80, 2.04), (0.80, 2.80), (0.34, 2.80), (0.34, 2.04)],
                [(-0.25, 2.30), (-0.25, 2.62), (-0.70, 2.62), (-0.70, 2.30)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.012, M["vedacao"], 0.012, 0.007)
    # juntas da porta, na cabine de baixo e atrás da janela
    sup_baixa.friso_lateral(det, [(0.28, 1.94), (0.28, 1.06), (1.36, 1.06), (1.36, 1.94)],
                            0.010, M["junta"], desloc=0.002, passos=20)
    sup_alta.friso_lateral(det, [(0.28, 1.96), (0.28, 2.86)], 0.010, M["junta"], desloc=0.002, passos=12)
    partes.append(vid.objeto())
    partes.append(caixa("coluna_parabrisa", (-0.03, Y_CAB_F - 0.12, 2.00), (0.03, Y_CAB_F - 0.02, 2.88), M["pintura"], 0.008))
    partes.append(caixa("pala", (-1.12, Y_CAB_F - 0.20, 2.96), (1.12, Y_CAB_F + 0.18, 3.01), M["pintura"], 0.01))
    for x in (-0.40, -0.13, 0.13, 0.40):
        partes.append(caixa("luz_pala", (x - 0.05, Y_CAB_F + 0.14, 2.93), (x + 0.05, Y_CAB_F + 0.19, 2.97), M["ambar"], 0.006))
    for x in (-0.45, 0.45):
        partes.append(cilindro("buzina", (x, 0.40, Z_TETO + 0.08), 0.05, 0.55, "Y", M["cromo"], 10))
    for x in (-0.60, 0.06):
        partes.append(caixa("limpador", (x, Y_CAB_F + 0.005, Z_CINT + 0.02), (x + 0.52, Y_CAB_F + 0.035, Z_CINT + 0.04), M["chassi"], 0.004))
    partes += caixa_lados("calha", cab.meia_teto - 0.01, cab.meia_teto + 0.03, Y_CAB_T + 0.05, Y_CAB_F - 0.25, 2.98, 3.01, M["cromo"], 0.004)
    partes += caixa_lados("macaneta", W_CAB - 0.01, W_CAB + 0.025, 0.42, 0.62, 1.86, 1.90, M["cromo"], 0.006)
    for z in (0.62, 0.92):
        partes += caixa_lados("degrau", W_CAB - 0.12, W_CAB + 0.04, 0.45, 1.25, z, z + 0.05, M["aco"], 0.006)
    for lado in (1, -1):
        xb0, xb1 = sorted((lado * (W_CAB - 0.02), lado * (W_CAB + 0.24)))
        for z in (2.08, 2.66):
            partes.append(caixa("braco_retrovisor", (xb0, Y_CAB_F - 0.14, z), (xb1, Y_CAB_F - 0.12, z + 0.025), M["cromo"], 0.004))
        x0, x1 = sorted((lado * (W_CAB + 0.20), lado * (W_CAB + 0.30)))
        partes.append(caixa("retrovisor", (x0, Y_CAB_F - 0.18, 2.10), (x1, Y_CAB_F - 0.10, 2.70), M["chassi"], 0.012))
        ex0, ex1 = sorted((lado * (W_CAB + 0.215), lado * (W_CAB + 0.285)))
        det.quad_traseiro(ex0, ex1, 2.12, 2.68, Y_CAB_F - 0.184, M["cromo"])

    # ---------------------------------------------- atrás da cabine
    partes.append(cilindro("chamine", (0.95, Y_CAB_T - 0.18, 2.30), 0.075, 2.10, "Z", M["cromo"], 12))
    partes.append(cilindro("ponta_chamine", (0.95, Y_CAB_T - 0.18, 3.38), 0.085, 0.06, "Z", M["cromo"], 12))
    partes.append(cilindro("filtro_ar", (-0.95, Y_CAB_T - 0.22, 1.80), 0.17, 1.00, "Z", M["aco"], 14))
    for lado in (1, -1):
        partes.append(cilindro("tanque", (lado * 0.80, -0.35, 0.80), 0.28, 1.40, "Y", M["tanque"], 18))
        partes.append(cilindro("tampa_tanque", (lado * 1.09, -0.35, 0.80), 0.06, 0.03, "X", M["chassi"], 16))
        for y in (-0.90, 0.20):
            a, b = sorted((lado * 0.50, lado * 1.10))
            partes.append(caixa("cinta_tanque", (a, y - 0.025, 0.50), (b, y + 0.025, 1.10), M["chassi"], 0.004))
    # Passarela entre as longarinas e os tanques de ar, no vão até a quinta roda.
    partes.append(caixa("passarela", (-0.52, Y_QUINTA + 0.52, 1.06), (0.52, Y_CAB_T - 0.06, 1.09), M["aco"], 0.006))
    for k in range(5):
        y = Y_QUINTA + 0.62 + k * 0.16
        partes.append(caixa("friso_passarela", (-0.46, y - 0.02, 1.088), (0.46, y + 0.02, 1.098), M["chassi"], 0.0))
    for lado in (1, -1):
        partes.append(cilindro("tanque_ar", (lado * 0.72, -1.48, 0.84), 0.14, 0.62, "Y", M["chassi"], 16, suave=True))
        for y in (-1.66, -1.30):
            partes.append(caixa("cinta_ar", (lado * 0.72 - 0.15, y - 0.018, 0.69), (lado * 0.72 + 0.15, y + 0.018, 0.99), M["aco"], 0.004))
    # Quinta roda.
    partes.append(caixa("base_quinta", (-0.48, Y_QUINTA - 0.35, 1.06), (0.48, Y_QUINTA + 0.35, Z_QUINTA - 0.06), M["chassi"], 0.01))
    partes.append(cilindro("quinta_roda", (0, Y_QUINTA, Z_QUINTA - 0.03), 0.48, 0.06, "Z", M["aco"], 24))
    for lado in (1, -1):
        a, b = sorted((lado * 0.06, lado * 0.32))
        partes.append(caixa("rampa_quinta", (a, Y_QUINTA - 0.75, Z_QUINTA - 0.12), (b, Y_QUINTA - 0.35, Z_QUINTA - 0.03), M["aco"], 0.006))
    partes.append(caixa("trava_quinta", (-0.05, Y_QUINTA - 0.05, Z_QUINTA), (0.05, Y_QUINTA + 0.40, Z_QUINTA + 0.02), M["chassi"], 0.0))
    # Para-lamas de quarto e para-barros.
    for lado in (1, -1):
        a, b = sorted((lado * (RODA_X - DUPLA - 0.18), lado * (RODA_X + 0.17)))
        partes.append(caixa("paralama_quarto", (a, EIXO_TRAS - 0.55, 1.16), (b, EIXO_TRAS + 0.55, 1.20), M["chassi"], 0.01))
        partes.append(caixa("parabarro", (a, EIXO_TRAS - 0.66, 0.14), (b, EIXO_TRAS - 0.64, 1.10), M["borracha"], 0.0))
        partes.append(caixa("suporte_paralama", (lado * 0.48 - 0.02, EIXO_TRAS - 0.05, 1.06), (lado * 0.48 + 0.02, EIXO_TRAS + 0.05, 1.18), M["chassi"], 0.0))
    # Barra de luzes no fim do chassi.
    partes.append(caixa("barra_luzes", (-1.12, Y_FIM, 0.70), (1.12, Y_FIM + 0.10, 0.98), M["chassi"], 0.01))
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.70, lado * 1.06))
        lan.quad_traseiro(x0, x1, 0.75, 0.93, Y_FIM - 0.004, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.20, 0.20, 0.76, 0.92, Y_FIM - 0.004, M["placa"])

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    caminhao.rodas(M, RODA_X, DUPLA, 0.27, 0.31, lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=6.6, alvo_z=1.2)
