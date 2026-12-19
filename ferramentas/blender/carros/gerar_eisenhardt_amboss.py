"""Gera o Eisenhardt Amboss, o cavalo mecânico da Eisenhardt.

Cavalo mecânico cara-chata 4x2 de meados dos anos 80, no espírito dos alemães
de longa distância: cabine leito alta, reta e lisa sobre o eixo da frente,
para-brisa enorme de uma peça com pala escura, grade preta larga de lâminas com
EISENHARDT em cima, para-choque de plástico cinza com os faróis retangulares e
os degraus, defletores de ar nos cantos, tomada de ar alta atrás da cabine,
mangueiras de ar espirais, tanque retangular de alumínio, silencioso do outro
lado, para-lamas de plástico inteiros nas rodas de trás e a quinta roda.
Rodado duplo atrás (só visual). Estilo PS2.

    blender --background --python ferramentas/blender/carros/gerar_eisenhardt_amboss.py [-- --previa]

Saída: assets/modelos/carros/eisenhardt_amboss.glb
"""

import os
import math
import sys
from functools import partial

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=1.75, eixo_tras=-1.60, raio_roda=0.53)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import caminhao  # noqa: E402

cilindro = partial(comum.cilindro, suave=True)   # tudo o que é redondo, sem facetas

NOME = "eisenhardt_amboss"
COR_PINTURA = (0.016, 0.115, 0.125)   # verde-petróleo
RODA_X = 1.00
DUPLA = 0.30
W = 1.22
Y_FRENTE = 3.13
Y_TRAS = 0.98
Z_BASE = 0.98
Z_CINT = 2.02
Z_TETO = 3.12
Y_FIM = -2.28
Y_QUINTA = -1.15
Z_QUINTA = 1.28
PRATA_TEX = (0.78, 0.79, 0.81)


def tex_grade():
    """Grade larga de lâminas pretas, com EISENHARDT na faixa de cima."""
    w, h = 320, 128
    img = nova_img(w, h, (0.015, 0.015, 0.018))
    x = (w - largura_texto("EISENHARDT", 3, 3)) // 2
    texto(img, "EISENHARDT", x, 8, 3, PRATA_TEX, 3)
    ret(img, 0, 34, w, 36, (0.45, 0.46, 0.48))
    for y in range(42, h - 4, 14):
        ret(img, 4, y, w - 4, y + 9, (0.075, 0.077, 0.082))
        ret(img, 4, y, w - 4, y + 2, (0.17, 0.172, 0.18))
    return img


def tex_emblema():
    """Bigorna prateada num hexágono: o emblema da marca."""
    n = 64
    img = nova_img(n, n, (0.0, 0.0, 0.0))
    yy, xx = np.mgrid[0:n, 0:n]
    x, y = (xx - 31.5) / 31.5, (yy - 31.5) / 31.5
    hexa = np.maximum(np.abs(y), np.abs(x) * 0.866 + np.abs(y) * 0.5)
    img[..., 3] = (hexa < 0.86).astype(img.dtype)
    img[hexa < 0.86, :3] = PRATA_TEX
    img[hexa < 0.72, :3] = (0.02, 0.10, 0.11)
    for c in ((18, 20, 46, 28), (12, 21, 20, 25), (27, 28, 37, 38), (21, 38, 43, 45)):
        ret(img, *c, PRATA_TEX)
    return img


def tex_farol():
    """Farol retangular grande, com o pisca no canto de fora."""
    w, h = 112, 56
    img = nova_img(w, h, (0.05, 0.05, 0.055))
    ret(img, 4, 4, 82, h - 4, (0.74, 0.76, 0.80))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(xx > 4) & (xx < 82) & (yy > 4) & (yy < h - 4) & ((xx % 7 == 0) | (yy % 13 == 0)), :3] *= 0.84
    ret(img, 12, 10, 32, 24, (0.98, 0.98, 1.0))
    ret(img, 86, 4, w - 4, h - 4, (0.92, 0.42, 0.05))
    return img


def tex_neblina():
    """Farol de neblina: lente lisa canelada, sem pisca."""
    w, h = 64, 32
    img = nova_img(w, h, (0.05, 0.05, 0.055))
    ret(img, 3, 3, w - 3, h - 3, (0.80, 0.81, 0.80))
    img[4:h - 4, 5:w - 4:5, :3] *= 0.84
    ret(img, 12, 7, 30, 13, (0.98, 0.98, 1.0))
    return img


def tex_faixas():
    """Duas faixas prateadas, uma larga e uma fina."""
    img = nova_img(16, 48, COR_PINTURA)
    ret(img, 0, 0, 16, 26, (0.60, 0.62, 0.64))
    ret(img, 0, 34, 16, 48, (0.60, 0.62, 0.64))
    return img


def construir():
    pasta = pasta_temporaria()
    T = {
        "grade": salvar_png("amboss_grade", tex_grade(), pasta),
        "emblema": salvar_png("amboss_emblema", tex_emblema(), pasta),
        "farol": salvar_png("amboss_farol", tex_farol(), pasta),
        "neblina": salvar_png("amboss_neblina", tex_neblina(), pasta),
        "faixas": salvar_png("amboss_faixas", tex_faixas(), pasta),
        "lanterna": salvar_png("amboss_lanterna", caminhao.tex_lanterna(), pasta),
        "ambar": salvar_png("amboss_ambar", caminhao.tex_ambar(), pasta),
        "placa": salvar_png("amboss_placa", tex_placa("IHE-1985"), pasta),
        "nome": salvar_png("amboss_letreiro", tex_letreiro("AMBOSS 330"), pasta),
        "roda": salvar_png("amboss_roda", caminhao.tex_roda((0.62, 0.63, 0.65), 0.31, 10, fina=True), pasta),
        "pneu": salvar_png("amboss_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("amboss_flanco", tex_flanco("VALCORSA CARGA 12-22.5"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.1, aspereza_pintura=0.33)   # sólida de frota
    M.update({
        "grade": material("grade", (1, 1, 1), 0.1, 0.5, T["grade"]),
        "emblema": material("emblema", (1, 1, 1), 0.6, 0.3, T["emblema"], recorte=True),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "neblina": material("neblina", (1, 1, 1), 0.2, 0.15, T["neblina"], emissao=0.3),
        "faixas": material("faixas", (1, 1, 1), 0.4, 0.35, T["faixas"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (1, 1, 1), 0.1, 0.2, T["ambar"], emissao=0.5),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_amboss", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.5, 0.35, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "aco": material("aco_cinza", (0.30, 0.30, 0.32), 0.6, 0.45),
        "aluminio": material("aluminio", (0.66, 0.67, 0.69), 0.85, 0.35),
        "cinza": material("plastico_cinza", (0.115, 0.12, 0.125), 0.0, 0.6),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.004, 0.03, 0.033), 0.0, 0.9),
        "ar_vermelho": material("mangueira_vermelha", (0.60, 0.03, 0.03), 0.0, 0.5),
        "ar_azul": material("mangueira_azul", (0.03, 0.08, 0.55), 0.0, 0.5),
        "ar_amarelo": material("mangueira_amarela", (0.80, 0.55, 0.03), 0.0, 0.5),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi e eixos
    partes += caixa_lados("longarina", 0.40, 0.48, Y_FIM + 0.05, Y_FRENTE - 0.25, 0.76, 1.04, M["chassi"], 0.0)
    for y in (-2.1, -1.0, 0.1, 1.2, 2.6):
        partes.append(caixa("travessa", (-0.40, y - 0.05, 0.80), (0.40, y + 0.05, 1.00), M["chassi"], 0.0))
    partes.append(cilindro("eixo_t", (0, EIXO_TRAS, RAIO_RODA), 0.09, 2 * RODA_X - 0.25, "X", M["chassi"], 8))
    partes.append(cilindro("diferencial", (0, EIXO_TRAS, RAIO_RODA), 0.26, 0.34, "Y", M["chassi"], 12))
    partes.append(cilindro("cardan", (0, (EIXO_TRAS + 1.2) / 2, 0.68), 0.06, 1.2 - EIXO_TRAS, "Y", M["chassi"], 8))
    partes.append(cilindro("eixo_d", (0, EIXO_DIANT, RAIO_RODA - 0.04), 0.07, 2 * RODA_X - 0.25, "X", M["chassi"], 8))

    # ---------------------------------------------- cabine de baixo, sobre a roda
    perfil = sem_repetidos([
        (Y_TRAS, Z_BASE), (Y_TRAS, Z_CINT), (Y_FRENTE - 0.02, Z_CINT), (Y_FRENTE, 1.60), (Y_FRENTE, Z_BASE),
    ] + arco_caixa(EIXO_DIANT, 0.70, Z_BASE, pontos=15, expoente=2.6))
    baixa = solido_extrudado("cabine_baixa", perfil, -W, W, M["pintura"], chanfro=0.06, segmentos=3, tampas_retas=True)
    partes.append(baixa)
    sup_baixa = Superficie(baixa)

    def na_frente(malha, x0, x1, z0, z1, m, nx=1, nz=1, desloc=0.004):
        """Retângulo colado na frente da cabine, que se inclina um pouco."""
        xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
        zs = [z0 + (z1 - z0) * j / nz for j in range(nz + 1)]
        for i in range(nx):
            for j in range(nz):
                cantos = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
                pts = []
                for x, z in cantos:
                    loc, nor, _, _ = sup_baixa.arvore.ray_cast(Vector((x, 6.0, z)), Vector((0, -1, 0)))
                    pts.append(tuple(loc + nor * desloc))
                uvs = [((x1 - x) / (x1 - x0), (z - z0) / (z1 - z0)) for x, z in cantos]
                malha.face(pts[::-1], m, uvs[::-1])

    # grade em dois planos (a frente dobra em z = 1,60), com a moldura e o emblema
    na_frente(det, -0.98, 0.98, 1.10, 1.595, M["grade"], nx=2)
    partes.append(caixa("friso_grade", (-1.00, Y_FRENTE - 0.02, 1.07), (1.00, Y_FRENTE + 0.028, 1.10), M["aluminio"], 0.004))
    # lâminas em relevo na parte reta, uma barra por risco da textura
    for k in range(4):
        z = 1.135 + 0.077 * k
        partes.append(solido_extrudado("lamina", [(Y_FRENTE - 0.01, z), (Y_FRENTE + 0.026, z + 0.006), (Y_FRENTE + 0.016, z + 0.050), (Y_FRENTE - 0.01, z + 0.050)],
                                       -0.965, 0.965, M["plastico"], chanfro=0.0))
    for lado in (1, -1):
        a, b = sorted((lado * 0.965, lado * 1.000))
        partes.append(caixa("friso_grade_l", (a, Y_FRENTE - 0.02, 1.07), (b, Y_FRENTE + 0.028, 1.60), M["aluminio"], 0.004))
    na_frente(det, -0.15, 0.15, 1.66, 1.96, M["emblema"], desloc=0.008)

    # ---------------------------------------------- para-choque de plástico, com faróis e degraus
    y_pc = Y_FRENTE + 0.10
    perfil_pc = [(Y_FRENTE - 0.30, 0.44), (Y_FRENTE + 0.04, 0.44), (y_pc, 0.52), (y_pc, 0.94), (Y_FRENTE + 0.02, 0.995), (Y_FRENTE - 0.30, 0.995)]
    partes.append(solido_extrudado("parachoque_d", perfil_pc, -1.24, 1.24, M["cinza"], chanfro=0.05, segmentos=3, tampas_retas=True))
    partes.append(caixa("friso_parachoque", (-1.10, y_pc - 0.01, 0.895), (1.10, y_pc + 0.006, 0.915), M["plastico"], 0.0))
    partes.append(caixa("labio_parachoque", (-1.12, Y_FRENTE - 0.20, 0.36), (1.12, Y_FRENTE + 0.02, 0.45), M["plastico"], 0.02))
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.66, lado * 1.16))
        far.quad_frontal(x0, x1, 0.62, 0.86, y_pc + 0.003, M["farol"], espelhar_uv=(lado > 0))
        aro_retangular(det, x0, x1, 0.62, 0.86, y_pc, 0.012, 0.016, M["chassi"])
        # bloco dos degraus, entre o para-choque e a roda
        a, b = sorted((lado * 0.80, lado * 1.22))
        partes.append(caixa("degraus", (a, EIXO_DIANT + 0.69, 0.44), (b, Y_FRENTE - 0.29, 0.985), M["cinza"], 0.015))
        a, b = sorted((lado * 1.10, lado * 1.235))
        for z in (0.50, 0.76):
            partes.append(caixa("vao_degrau", (a, EIXO_DIANT + 0.75, z), (b, Y_FRENTE - 0.36, z + 0.17), M["chassi"], 0.0))
            partes.append(caixa("piso_degrau", (a, EIXO_DIANT + 0.75, z - 0.012), (b + lado * 0.004 if lado > 0 else b, Y_FRENTE - 0.36, z + 0.012), M["aluminio"], 0.0))
        # neblina embaixo
        x0, x1 = sorted((lado * 0.36, lado * 0.56))
        far.quad_frontal(x0, x1, 0.56, 0.65, y_pc + 0.003, M["neblina"], espelhar_uv=(lado > 0))
        aro_retangular(det, x0, x1, 0.56, 0.65, y_pc, 0.010, 0.012, M["chassi"])
        # moldura de plástico na caixa da roda da frente
        fora = [q for q in arco_caixa(EIXO_DIANT, 0.755, Z_BASE + 0.005, pontos=15, expoente=2.6)]
        dentro = [q for q in arco_caixa(EIXO_DIANT, 0.695, Z_BASE + 0.005, pontos=15, expoente=2.6)]
        a, b = sorted((lado * (W - 0.05), lado * (W + 0.022)))
        partes.append(solido_extrudado("moldura_roda", sem_repetidos(fora + dentro[::-1]), a, b, M["cinza"], chanfro=0.0))
        # para-barro atrás da roda da frente
        a, b = sorted((lado * 0.82, lado * 1.18))
        partes.append(caixa("parabarro_d", (a, EIXO_DIANT - 0.72, 0.34), (b, EIXO_DIANT - 0.69, 1.02), M["borracha"], 0.0))
    partes.append(caixa("suporte_placa", (-0.215, y_pc - 0.01, 0.70), (0.215, y_pc + 0.006, 0.85), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.71, 0.84, y_pc + 0.009, M["placa"])

    # ---------------------------------------------- cabine de cima
    cab = Cabine(Z_CINT, Z_TETO, W, W - 0.07)
    para_brisa = [(Y_FRENTE - 0.02, Z_CINT), (Y_FRENTE - 0.17, 2.86)]
    alta = cab.solido(para_brisa + [(Y_FRENTE - 0.215, 2.95), (Y_FRENTE - 0.285, 3.035), (Y_FRENTE - 0.385, 3.095), (Y_FRENTE - 0.52, Z_TETO), (Y_TRAS + 0.03, Z_TETO), (Y_TRAS, Z_CINT)],
                      M["pintura"], chanfro=0.07)
    partes.append(alta)
    sup_alta = Superficie(alta)
    vid = Malha("vidros")
    cab.vidro_inclinado(vid, *para_brisa, 0.05, 0.05, M["chassi"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.08, 0.07, M["vidro"], 0.008, True)
    for jan in ([(2.92, 2.10), (2.80, 2.78), (2.10, 2.78), (2.10, 2.10)],
                [(1.62, 2.28), (1.62, 2.68), (1.20, 2.68), (1.20, 2.28)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.016, M["vedacao"], 0.012, 0.007)
    partes.append(vid.objeto())
    # cinta de plástico: cobre o vão entre as duas metades, em volta da cabine
    partes += caixa_lados("cinta_cabine", W - 0.05, W + 0.006, Y_TRAS + 0.05, Y_FRENTE - 0.10, Z_CINT - 0.026, Z_CINT + 0.026, M["cinza"], 0.006)
    partes.append(caixa("cinta_cabine_t", (-W + 0.05, Y_TRAS - 0.006, Z_CINT - 0.026), (W - 0.05, Y_TRAS + 0.06, Z_CINT + 0.026), M["cinza"], 0.006))
    partes.append(caixa("cinta_cabine_f", (-W + 0.08, Y_FRENTE - 0.09, Z_CINT - 0.026), (W - 0.08, Y_FRENTE - 0.012, Z_CINT + 0.026), M["cinza"], 0.006))
    # porta: junta, maçaneta e faixas
    sup_baixa.friso_lateral(det, [(2.04, 1.94), (2.04, 1.28), (2.46, 1.05), (3.00, 1.05), (3.00, 1.94)],
                            0.010, M["junta"], desloc=0.003, passos=5)
    sup_alta.friso_lateral(det, [(2.04, 2.11), (2.04, 2.85), (2.84, 2.85), (2.975, 2.11)], 0.010, M["junta"], desloc=0.002, passos=4)
    sup_baixa.placa_lateral(det, Y_TRAS + 0.065, Y_FRENTE - 0.085, 1.36, 1.50, M["faixas"], desloc=0.0012, divisoes=(2, 1))
    sup_baixa.placa_lateral(det, 1.16, 1.90, 1.66, 1.76, M["nome"], desloc=0.004, divisoes=(2, 1), legivel=True)
    partes += caixa_lados("concha_macaneta", W - 0.01, W + 0.003, 2.10, 2.34, 1.815, 1.90, M["vedacao"], 0.0)
    partes += caixa_lados("macaneta", W + 0.006, W + 0.024, 2.12, 2.32, 1.86, 1.89, M["plastico"], 0.006)
    partes += sup_baixa.peca_lateral("pega_mao", 1.955, 1.985, 1.35, 1.95, 0.030, M["chassi"], 0.004)
    # defletores de ar nos cantos da frente
    for lado in (1, -1):
        a, b = sorted((lado * (W - 0.11), lado * (W + 0.035)))
        partes.append(solido_extrudado("defletor_canto", [(Y_FRENTE - 0.11, 1.08), (Y_FRENTE + 0.030, 1.08), (Y_FRENTE + 0.034, 1.60), (Y_FRENTE + 0.012, 1.975), (Y_FRENTE - 0.11, 1.975)],
                                       a, b, M["cinza"], chanfro=0.035, segmentos=3, tampas_retas=True))
        for k in range(3):
            z = 1.24 + 0.24 * k
            a, b = sorted((lado * (W + 0.028), lado * (W + 0.038)))
            partes.append(caixa("fenda_defletor", (a, Y_FRENTE - 0.085, z), (b, Y_FRENTE - 0.005, z + 0.16), M["vedacao"], 0.0))
    # pala, luzes de teto, limpadores
    pala = [(Y_FRENTE - 0.22, 2.845), (Y_FRENTE - 0.22, 2.885), (Y_FRENTE - 0.06, 2.875), (Y_FRENTE + 0.06, 2.83), (Y_FRENTE + 0.10, 2.765), (Y_FRENTE + 0.085, 2.758), (Y_FRENTE + 0.045, 2.81), (Y_FRENTE - 0.07, 2.845)]
    partes.append(solido_extrudado("pala", pala, -1.08, 1.08, M["plastico"], chanfro=0.0))
    for lado in (1, -1):
        a, b = sorted((lado * 1.072, lado * 1.088))
        partes.append(solido_extrudado("aba_pala", [(Y_FRENTE - 0.22, 2.885), (Y_FRENTE + 0.06, 2.83), (Y_FRENTE + 0.10, 2.765), (Y_FRENTE + 0.07, 2.74), (Y_FRENTE - 0.20, 2.74)], a, b, M["plastico"], chanfro=0.0))
    for x in (-0.95, -0.32, 0.32, 0.95):
        y, z = Y_FRENTE - 0.335, 3.05
        partes.append(caixa("base_luz_teto", (x - 0.075, y - 0.075, z - 0.03), (x + 0.075, y + 0.055, z + 0.030), M["plastico"], 0.0))
        partes.append(solido_extrudado("luz_teto", [(y - 0.06, z + 0.01), (y - 0.045, z + 0.065), (y + 0.005, z + 0.070), (y + 0.045, z + 0.046), (y + 0.050, z + 0.028)], x - 0.060, x + 0.060, M["ambar"], chanfro=0.0))
    for x in (-1.00, -0.30, 0.40):
        partes.append(caixa("limpador", (x, Y_FRENTE - 0.015, Z_CINT + 0.055), (x + 0.60, Y_FRENTE + 0.012, Z_CINT + 0.075), M["chassi"], 0.0))
    partes.append(caixa("escotilha", (-0.36, 1.70, Z_TETO - 0.01), (0.36, 2.30, Z_TETO + 0.04), M["cinza"], 0.025))
    partes.append(caixa("vidro_escotilha", (-0.29, 1.77, Z_TETO + 0.03), (0.29, 2.23, Z_TETO + 0.046), M["vidro"], 0.0))
    # retrovisores: um grande e um de perto, em caixas pretas
    for lado in (1, -1):
        a, b = sorted((lado * (W - 0.06), lado * (W + 0.20)))
        for z in (2.16, 2.80):
            partes.append(caixa("braco_retrovisor", (a, 2.93, z), (b, 2.955, z + 0.03), M["chassi"], 0.0))
        a, b = sorted((lado * (W + 0.10), lado * (W + 0.32)))
        partes.append(caixa("retrovisor", (a, 2.89, 2.38), (b, 2.98, 2.84), M["plastico"], 0.032))
        partes.append(caixa("retrovisor_perto", (a, 2.89, 2.12), (b, 2.98, 2.34), M["plastico"], 0.032))
        a, b = sorted((lado * (W + 0.135), lado * (W + 0.285)))
        det.quad_traseiro(a, b, 2.415, 2.805, 2.886, M["cromo"])
        det.quad_traseiro(a, b, 2.15, 2.31, 2.886, M["cromo"])

    # ---------------------------------------------- atrás da cabine
    partes.append(caixa("tomada_ar", (-1.16, 0.68, 1.10), (-0.84, 0.965, 2.52), M["cinza"], 0.035))
    partes.append(caixa("cabeca_tomada", (-1.19, 0.65, 2.50), (-0.81, 0.965, 3.18), M["cinza"], 0.045))
    for k in range(6):
        z = 2.60 + k * 0.085
        partes.append(caixa("veneziana_ar", (-1.198, 0.70, z), (-1.18, 0.92, z + 0.045), M["vedacao"], 0.0))
        partes.append(caixa("veneziana_ar_t", (-1.14, 0.642, z), (-0.86, 0.66, z + 0.045), M["vedacao"], 0.0))
    # junta do painel de trás
    for x in (-0.70, 0.70):
        sup_baixa.friso_traseiro(det, [(x, 1.12), (x, 1.96)], 0.010, M["junta"], passos=3)
        sup_alta.friso_traseiro(det, [(x, 2.10), (x, 2.98)], 0.010, M["junta"], passos=3)
    partes.append(caixa("passarela", (-0.62, -0.55, 1.04), (0.62, 0.90, 1.07), M["aluminio"], 0.004))
    for k in range(7):
        partes.append(caixa("friso_passarela", (-0.58, -0.44 + 0.17 * k, 1.068), (0.58, -0.41 + 0.17 * k, 1.078), M["aco"], 0.0))
    # mangueiras de ar, penduradas num suporte: uma espiral de discos cada
    partes.append(caixa("suporte_mangueiras", (-0.40, 0.84, 1.98), (0.40, 0.98, 2.04), M["aco"], 0.006))
    for x, cor in ((-0.26, "ar_vermelho"), (0.0, "ar_azul"), (0.26, "ar_amarelo")):
        partes.append(cilindro("engate_ar", (x, 0.87, 1.955), 0.026, 0.06, "Z", M["aco"], 10))
        partes.append(caminhao.mola_de_ar("mangueira", x, 0.87, 1.42, 1.93, M[cor], raio=0.058, voltas=6))
        partes.append(tubo("ponta_mangueira", [(x + 0.058, 0.87, 1.43), (x + 0.02, 0.83, 1.30), (x, 0.80, 1.18), (x, 0.78, 1.05)], 0.013, M[cor], 5))
    # tanque retangular à direita; silencioso e caixa de baterias à esquerda
    partes.append(solido_extrudado("tanque", [(-0.62, 0.42), (0.86, 0.42), (0.86, 0.98), (-0.62, 0.98)], 0.56, 1.19, M["aluminio"], chanfro=0.10, segmentos=4))
    for y in (-0.30, 0.52):
        caminhao.cinta_tanque(det, 0.56, 1.19, 0.42, 0.98, 0.10, y, M["chassi"])
    partes.append(caixa("degrau_tanque", (1.10, -0.02, 0.975), (1.18, 0.26, 0.992), M["aco"], 0.0))
    partes.append(cilindro("tampa_tanque", (0.90, 0.10, 0.99), 0.06, 0.05, "Z", M["chassi"], 16))
    partes.append(caixa("caixa_baterias", (-1.18, 0.20, 0.46), (-0.56, 0.86, 0.98), M["cinza"], 0.035))
    partes.append(caixa("tampa_baterias", (-1.192, 0.26, 0.54), (-1.17, 0.80, 0.90), M["cinza"], 0.008))
    for y in (0.36, 0.64):
        partes.append(caixa("fecho_baterias", (-1.202, y, 0.85), (-1.185, y + 0.06, 0.89), M["aluminio"], 0.0))
    partes.append(cilindro("silencioso", (-0.86, -0.28, 0.72), 0.25, 0.74, "Y", M["aco"], 24))
    for y in (-0.56, 0.0):
        partes.append(cilindro("cinta_silencioso", (-0.86, y, 0.72), 0.257, 0.04, "Y", M["chassi"], 24))
    partes.append(cilindro("ponta_escape", (-1.10, -0.50, 0.60), 0.05, 0.14, "X", M["chassi"], 14))

    # ---------------------------------------------- quinta roda
    partes.append(caixa("base_quinta", (-0.46, Y_QUINTA - 0.38, 1.04), (0.46, Y_QUINTA + 0.38, Z_QUINTA - 0.06), M["chassi"], 0.01))
    partes += caminhao.quinta_roda(M, det, Y_QUINTA, Z_QUINTA, 0.38)

    # ---------------------------------------------- para-lamas de plástico inteiros e traseira
    arco_fora = [(EIXO_TRAS + 0.66 * math.cos(t), RAIO_RODA + 0.64 * math.sin(t)) for t in np.linspace(math.radians(12), math.radians(168), 13)]
    arco_dentro = [(EIXO_TRAS + 0.63 * math.cos(t), RAIO_RODA + 0.61 * math.sin(t)) for t in np.linspace(math.radians(168), math.radians(12), 13)]
    for lado in (1, -1):
        a, b = sorted((lado * (RODA_X - DUPLA - 0.17), lado * (RODA_X + 0.19)))
        partes.append(solido_extrudado("paralama_t", arco_fora + arco_dentro, a, b, M["cinza"], chanfro=0.0))
        # aba que dá rigidez à beirada de fora
        a2, b2 = sorted((lado * (RODA_X + 0.175), lado * (RODA_X + 0.20)))
        aba = [(EIXO_TRAS + (y - EIXO_TRAS) * 1.035, RAIO_RODA + (z - RAIO_RODA) * 1.035) for y, z in arco_fora]
        partes.append(solido_extrudado("aba_paralama", aba + arco_dentro, a2, b2, M["cinza"], chanfro=0.0))
        partes.append(caixa("parabarro", (a, EIXO_TRAS - 0.645, 0.18), (b, EIXO_TRAS - 0.625, 0.68), M["borracha"], 0.0))
    partes.append(caixa("barra_luzes", (-1.12, Y_FIM, 0.70), (1.12, Y_FIM + 0.06, 0.94), M["cinza"], 0.018))
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.66, lado * 1.08))
        lan.quad_traseiro(x0, x1, 0.73, 0.91, Y_FIM - 0.004, M["lanterna"], espelhar_uv=(lado < 0))
        a, b = sorted((lado * 1.115, lado * 1.126))
        partes.append(caixa("marcador", (a, Y_FIM + 0.012, 0.79), (b, Y_FIM + 0.048, 0.85), M["ambar"], 0.0))
    det.quad_traseiro(-0.20, 0.20, 0.75, 0.90, Y_FIM - 0.004, M["placa"])

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    caminhao.rodas(M, RODA_X, DUPLA, 0.27, 0.31, lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=6.4, alvo_z=1.45)
