"""Gera o Harlan Grizzly, o cavalo mecânico da Harlan.

Cavalo mecânico bicudo 6x4 do fim dos anos 70, no espírito dos nariz longo
americanos: radiador alto e reto com moldura cromada e HARLAN no alto, capô
comprido e estreito, para-lamas soltos de linha corrida, faróis redondos duplos
em suportes ao lado do radiador, para-choque cromado alto, dois filtros de ar
cromados ao lado do capô, cabine estreita de para-brisa dividido com pala, cinco
luzes e buzinas a ar no teto, leito separado atrás da cabine, duas chaminés
cromadas, tanques polidos dos dois lados e dois eixos atrás com rodado duplo
(só visual: a física usa um eixo no meio dos dois). Faixas creme e laranja da
época em toda a lateral. Estilo PS2.

    blender --background --python ferramentas/blender/carros/gerar_harlan_grizzly.py [-- --previa]

Saída: assets/modelos/carros/harlan_grizzly.glb
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=2.65, eixo_tras=-2.25, raio_roda=0.53)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import caminhao  # noqa: E402

NOME = "harlan_grizzly"
COR_PINTURA = (0.23, 0.085, 0.04)   # marrom-avermelhado, de urso
RODA_X = 1.00
DUPLA = 0.30
TANDEM = 1.24                       # distância entre os dois eixos de trás
Y_FRENTE = 3.30                     # face do radiador
W_CAPO = 0.56
W_CAB = 1.03
Y_CAB_T = 0.00
Y_CAB_F = 1.36
Z_CAB_B = 1.02
Z_CINT = 2.04
Z_TETO = 2.94
W_LEITO = 1.12
Y_LEITO_T = -1.04
Y_LEITO_F = -0.05
Z_LEITO_T = 2.90
Z_FAIXA = (1.50, 1.68)
Y_FIM = -3.56
Y_QUINTA = -2.40      # um pouco atrás do meio dos eixos: dá folga entre as rodas e o pescoço da carreta
Z_QUINTA = 1.28
CROMO_TEX = (0.82, 0.83, 0.85)


def tex_grade():
    """Radiador alto: barras verticais finas sobre fundo escuro."""
    w, h = 160, 224
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for x in range(6, w - 4, 8):
        ret(img, x, 0, x + 4, h, (0.60, 0.61, 0.63))
        ret(img, x, 0, x + 2, h, (0.90, 0.91, 0.93))
    for y in (h // 3, 2 * h // 3):
        ret(img, 0, y, w, y + 4, CROMO_TEX)
    return img


def tex_emblema():
    """HARLAN em creme sobre vermelho, no alto do radiador."""
    w, h = 160, 28
    img = nova_img(w, h, (0.42, 0.04, 0.03))
    ret(img, 0, 0, w, 2, CROMO_TEX)
    ret(img, 0, h - 2, w, h, CROMO_TEX)
    x = (w - largura_texto("HARLAN", 3, 2)) // 2
    texto(img, "HARLAN", x, 4, 3, (0.95, 0.91, 0.80), 2)
    return img


def tex_farol():
    """Farol redondo selado."""
    w, h = 64, 64
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 31.5, yy - 31.5)
    base = 0.74 + 0.2 * (1 - yy / h)
    lente = d < 32
    for c, k in enumerate((0.95, 0.96, 1.0)):
        img[..., c][lente] = base[lente] * k
    img[lente & ((xx % 6 == 0) | (yy % 6 == 0)), :3] *= 0.85
    img[np.hypot(xx - 24, yy - 22) < 7, :3] = 1.0
    return img


def tex_faixas():
    """Faixas da época: creme larga, laranja no meio e creme fina."""
    img = nova_img(16, 64, (0.88, 0.80, 0.62))
    ret(img, 0, 26, 16, 32, (0.23, 0.085, 0.04))
    ret(img, 0, 32, 16, 50, (0.85, 0.33, 0.05))
    ret(img, 0, 50, 16, 55, (0.23, 0.085, 0.04))
    return img


def construir():
    pasta = pasta_temporaria()
    T = {
        "grade": salvar_png("grizzly_grade", tex_grade(), pasta),
        "emblema": salvar_png("grizzly_emblema", tex_emblema(), pasta),
        "farol": salvar_png("grizzly_farol", tex_farol(), pasta),
        "faixas": salvar_png("grizzly_faixas", tex_faixas(), pasta),
        "lanterna": salvar_png("grizzly_lanterna", caminhao.tex_lanterna(), pasta),
        "ambar": salvar_png("grizzly_ambar", caminhao.tex_ambar(), pasta),
        "placa": salvar_png("grizzly_placa", tex_placa("IHH-1979"), pasta),
        "nome": salvar_png("grizzly_letreiro", tex_letreiro("GRIZZLY"), pasta),
        "roda": salvar_png("grizzly_roda", caminhao.tex_roda((0.80, 0.81, 0.83), 0.31, 10), pasta),
        "pneu": salvar_png("grizzly_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("grizzly_flanco", tex_flanco("ASFALTEC CARGA 1100-22"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.1, aspereza_pintura=0.32)   # sólida, bem encerada
    M.update({
        "grade": material("grade", (1, 1, 1), 0.7, 0.3, T["grade"]),
        "emblema": material("emblema", (1, 1, 1), 0.3, 0.35, T["emblema"]),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "faixas": material("faixas", (1, 1, 1), 0.05, 0.35, T["faixas"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (1, 1, 1), 0.1, 0.2, T["ambar"], emissao=0.5),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_grizzly", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.7, 0.25, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "aco": material("aco_cinza", (0.30, 0.30, 0.32), 0.6, 0.45),
        "tanque": material("tanque", (0.78, 0.79, 0.81), 0.9, 0.2),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.07, 0.025, 0.012), 0.0, 0.9),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi e eixos
    partes += caixa_lados("longarina", 0.42, 0.50, Y_FIM + 0.05, Y_FRENTE + 0.10, 0.76, 1.06, M["chassi"], 0.0)
    for y in (-3.4, -2.25, -1.2, 0.2, 1.6, 3.1):
        partes.append(caixa("travessa", (-0.42, y - 0.05, 0.80), (0.42, y + 0.05, 1.02), M["chassi"], 0.0))
    for y in (EIXO_TRAS + TANDEM / 2, EIXO_TRAS - TANDEM / 2):
        partes.append(cilindro("eixo_t", (0, y, RAIO_RODA), 0.09, 2 * RODA_X - 0.25, "X", M["chassi"], 8))
        partes.append(cilindro("diferencial", (0, y, RAIO_RODA), 0.26, 0.34, "Y", M["chassi"], 12))
    partes.append(cilindro("cardan", (0, (EIXO_TRAS + 1.2) / 2, 0.68), 0.06, 1.2 - EIXO_TRAS, "Y", M["chassi"], 8))
    partes.append(cilindro("eixo_d", (0, EIXO_DIANT, RAIO_RODA - 0.04), 0.07, 2 * RODA_X - 0.25, "X", M["chassi"], 8))

    # ---------------------------------------------- capô e radiador
    capo = solido_extrudado("capo", [(Y_CAB_F - 0.03, 1.00), (Y_FRENTE - 0.02, 1.00), (Y_FRENTE - 0.02, 1.95),
                                     (Y_CAB_F - 0.03, Z_CINT)], -W_CAPO, W_CAPO, M["pintura"],
                            chanfro=0.07, segmentos=3, tampas_retas=True)
    partes.append(capo)
    sup_capo = Superficie(capo)
    # dobradiça no meio do capô e venezianas na tampa do motor
    sup_capo.friso_topo(det, [(0, Y_CAB_F + 0.02), (0, Y_FRENTE - 0.12)], 0.020, M["cromo"], desloc=0.004, passos=6)
    for y in np.arange(1.98, 2.50, 0.085):
        sup_capo.friso_lateral(det, [(y, 1.74), (y, 1.88)], 0.030, M["junta"], desloc=0.002, passos=1)
    sup_capo.placa_lateral(det, Y_CAB_F + 0.02, Y_FRENTE - 0.10, *Z_FAIXA, M["faixas"], divisoes=(2, 2))
    sup_capo.placa_lateral(det, 2.60, 3.14, 1.755, 1.855, M["nome"], desloc=0.004, divisoes=(2, 2), legivel=True)

    partes.append(solido_extrudado("moldura_radiador", [(Y_FRENTE - 0.04, 0.98), (Y_FRENTE + 0.08, 0.98),
                                   (Y_FRENTE + 0.08, 2.02), (Y_FRENTE - 0.04, 2.02)], -0.61, 0.61, M["cromo"],
                                   chanfro=0.035, segmentos=2))
    y_rad = Y_FRENTE + 0.084
    det.quad_frontal(-0.52, 0.52, 1.05, 1.80, y_rad, M["grade"])
    det.quad_frontal(-0.46, 0.46, 1.835, 1.965, y_rad, M["emblema"])
    partes.append(caixa("enfeite", (-0.018, Y_FRENTE - 0.10, 2.01), (0.018, Y_FRENTE + 0.06, 2.10), M["cromo"], 0.008))

    # ---------------------------------------------- para-lamas soltos, de linha corrida
    perfil = sem_repetidos([
        (1.58, 0.92), (1.58, 1.00), (1.85, 1.20), (2.10, 1.35), (2.35, 1.43), (2.65, 1.46), (2.95, 1.44),
        (3.22, 1.36), (3.40, 1.22), (3.46, 1.04), (3.46, 0.92),
    ] + arco_caixa(EIXO_DIANT, 0.68, 0.92, pontos=11, expoente=2.4))
    for lado in (1, -1):
        a, b = sorted((lado * (W_CAPO - 0.02), lado * 1.20))
        partes.append(solido_extrudado("paralama", perfil, a, b, M["pintura"], chanfro=0.05, segmentos=2, tampas_retas=True))
        # degrau da cabine, atrás do para-lama
        a, b = sorted((lado * 0.55, lado * 1.18))
        partes.append(caixa("degrau_cabine", (a, 0.98, 0.90), (b, 1.60, 0.95), M["tanque"], 0.008))
        partes.append(caixa("caixa_bateria", (a, 1.00, 0.52), (b, 1.56, 0.90), M["tanque"], 0.02))

    # ---------------------------------------------- faróis redondos duplos em suportes
    far = Malha("farois")
    y_farol = Y_FRENTE + 0.16
    for lado in (1, -1):
        for k in (0.755, 1.005):
            x = lado * k
            partes.append(cilindro("caneca_farol", (x, y_farol - 0.09, 1.56), 0.118, 0.17, "Y", M["cromo"], 14))
            far.quad_frontal(x - 0.075, x + 0.075, 1.485, 1.635, y_farol + 0.001, M["farol"])
            anel_redondo(det, (x, y_farol - 0.004, 1.56), 0.122, 0.092, 0.022, M["cromo"], 1, 14)
        a, b = sorted((lado * 0.60, lado * 1.02))
        partes.append(caixa("suporte_farol", (a, y_farol - 0.14, 1.41), (b, y_farol - 0.06, 1.455), M["cromo"], 0.008))
        partes.append(cilindro("pisca", (lado * 1.02, 3.10, 1.47), 0.05, 0.10, "Y", M["ambar"], 10))

    # ---------------------------------------------- para-choque alto, cromado
    partes.append(caixa("parachoque_d", (-1.22, Y_FRENTE + 0.20, 0.42), (1.22, Y_FRENTE + 0.34, 0.90), M["cromo"], 0.035))
    partes += caixa_lados("suporte_parachoque", 0.42, 0.50, Y_FRENTE + 0.05, Y_FRENTE + 0.24, 0.70, 0.86, M["chassi"], 0.0)
    y_pc = Y_FRENTE + 0.342
    partes.append(caixa("suporte_placa", (-0.215, y_pc - 0.01, 0.58), (0.215, y_pc + 0.006, 0.73), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.59, 0.72, y_pc + 0.009, M["placa"])
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.82, lado * 1.02))
        det.quad_frontal(x0, x1, 0.62, 0.69, y_pc + 0.003, M["ambar"])
        partes.append(cilindro("gancho", (lado * 0.46, y_pc + 0.01, 0.55), 0.04, 0.06, "Y", M["chassi"], 10))

    # ---------------------------------------------- cabine
    baixa = solido_extrudado("cabine_baixa", [(Y_CAB_T, Z_CAB_B), (Y_CAB_F, Z_CAB_B), (Y_CAB_F, Z_CINT), (Y_CAB_T, Z_CINT)],
                             -W_CAB, W_CAB, M["pintura"], chanfro=0.05, segmentos=3, tampas_retas=True)
    partes.append(baixa)
    sup_baixa = Superficie(baixa)
    cab = Cabine(Z_CINT, Z_TETO, W_CAB - 0.02, W_CAB - 0.09)
    para_brisa = [(Y_CAB_F - 0.03, Z_CINT), (Y_CAB_F - 0.13, 2.80)]
    alta = cab.solido(para_brisa + [(Y_CAB_F - 0.22, Z_TETO), (Y_CAB_T + 0.02, Z_TETO), (Y_CAB_T, Z_CINT)],
                      M["pintura"], chanfro=0.06)
    partes.append(alta)
    sup_alta = Superficie(alta)
    vid = Malha("vidros")
    cab.vidro_inclinado(vid, *para_brisa, 0.09, 0.06, M["chassi"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.12, 0.09, M["vidro"], 0.008, True)
    for jan in ([(1.20, 2.13), (1.12, 2.72), (0.86, 2.72), (0.86, 2.13)],
                [(0.81, 2.13), (0.81, 2.72), (0.22, 2.72), (0.22, 2.13)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.014, M["vedacao"], 0.012, 0.007)
    partes.append(vid.objeto())
    partes.append(caixa("coluna_parabrisa", (-0.03, Y_CAB_F - 0.13, 2.08), (0.03, Y_CAB_F - 0.02, 2.79), M["pintura"], 0.008))
    # porta
    sup_baixa.friso_lateral(det, [(0.15, 2.00), (0.15, 1.10), (1.24, 1.10), (1.24, 2.00)], 0.010, M["junta"], desloc=0.002, passos=5)
    sup_alta.friso_lateral(det, [(0.15, 2.09), (0.15, 2.80), (1.02, 2.80)], 0.010, M["junta"], desloc=0.002, passos=4)
    sup_baixa.placa_lateral(det, Y_CAB_T + 0.052, Y_CAB_F - 0.052, *Z_FAIXA, M["faixas"], desloc=0.0012, divisoes=(2, 2))
    partes += caixa_lados("macaneta", W_CAB - 0.01, W_CAB + 0.03, 0.24, 0.44, 1.86, 1.90, M["cromo"], 0.006)
    # pala cromada, luzes e buzinas no teto
    partes.append(caixa("pala", (-0.96, Y_CAB_F - 0.22, 2.79), (0.96, Y_CAB_F + 0.10, 2.83), M["cromo"], 0.01))
    for x in (-0.72, -0.36, 0.0, 0.36, 0.72):
        partes.append(caixa("luz_teto", (x - 0.05, Y_CAB_F - 0.40, Z_TETO - 0.01), (x + 0.05, Y_CAB_F - 0.30, Z_TETO + 0.05), M["ambar"], 0.0))
    for x in (-0.50, 0.50):
        partes.append(cilindro("buzina", (x, 0.50, Z_TETO + 0.09), 0.035, 0.60, "Y", M["cromo"], 6))
        partes.append(cilindro("boca_buzina", (x, 0.83, Z_TETO + 0.09), 0.075, 0.07, "Y", M["cromo"], 10))
        partes.append(caixa("pe_buzina", (x - 0.02, 0.45, Z_TETO - 0.01), (x + 0.02, 0.50, Z_TETO + 0.08), M["cromo"], 0.0))
    for x in (-0.56, 0.08):
        partes.append(caixa("limpador", (x, Y_CAB_F - 0.025, Z_CINT + 0.075), (x + 0.46, Y_CAB_F + 0.005, Z_CINT + 0.095), M["chassi"], 0.0))
    # retrovisores de braço
    for lado in (1, -1):
        a, b = sorted((lado * (W_CAB - 0.06), lado * (W_CAB + 0.24)))
        for z in (2.12, 2.68):
            partes.append(caixa("braco_retrovisor", (a, Y_CAB_F - 0.16, z), (b, Y_CAB_F - 0.14, z + 0.025), M["cromo"], 0.0))
        a, b = sorted((lado * (W_CAB + 0.12), lado * (W_CAB + 0.32)))
        partes.append(caixa("retrovisor", (a, Y_CAB_F - 0.20, 2.10), (b, Y_CAB_F - 0.13, 2.72), M["cromo"], 0.014))
        a, b = sorted((lado * (W_CAB + 0.135), lado * (W_CAB + 0.305)))
        det.quad_traseiro(a, b, 2.12, 2.70, Y_CAB_F - 0.203, M["vidro"])

    # ---------------------------------------------- filtros de ar, ao lado do capô
    for lado in (1, -1):
        x, y = lado * 0.84, 1.58
        partes.append(cilindro("filtro_ar", (x, y, 1.75), 0.17, 0.62, "Z", M["cromo"], 14))
        partes.append(cilindro("tampa_filtro", (x, y, 2.10), 0.185, 0.09, "Z", M["cromo"], 14))
        for z in (1.56, 1.92):
            partes.append(cilindro("cinta_filtro", (x, y, z), 0.175, 0.03, "Z", M["chassi"], 14))
        a, b = sorted((lado * (W_CAPO - 0.03), x))
        partes.append(caixa("duto_filtro", (a, y - 0.07, 1.70), (b, y + 0.07, 1.84), M["chassi"], 0.02))
        partes.append(cilindro("pe_filtro", (x, y, 1.22), 0.05, 0.60, "Z", M["chassi"], 8))

    # ---------------------------------------------- leito
    leito = solido_extrudado("leito", [(Y_LEITO_T, 1.06), (Y_LEITO_F, 1.06), (Y_LEITO_F, Z_LEITO_T - 0.04), (Y_LEITO_F - 0.10, Z_LEITO_T),
                                       (Y_LEITO_T, Z_LEITO_T)], -W_LEITO, W_LEITO, M["pintura"], chanfro=0.06, segmentos=3, tampas_retas=True)
    partes.append(leito)
    partes.append(caixa("fole", (-0.90, Y_LEITO_F - 0.04, 1.10), (0.90, Y_CAB_T + 0.04, 2.80), M["chassi"], 0.0))
    sup_leito = Superficie(leito)
    sup_leito.placa_lateral(det, Y_LEITO_T + 0.062, Y_LEITO_F - 0.062, *Z_FAIXA, M["faixas"], divisoes=(2, 2))
    # janelinha e porta do bagageiro
    flat = Cabine(1.06, Z_LEITO_T, W_LEITO, W_LEITO)
    jan = [(-0.32, 2.20), (-0.32, 2.56), (-0.78, 2.56), (-0.78, 2.20)]
    vl = Malha("vidro_leito")
    flat.janela_lateral(vl, jan, M["vidro"], 0.007)
    cabine_moldura_lateral(flat, vl, jan, 0.018, M["cromo"], 0.014, 0.007)
    partes.append(vl.objeto())
    sup_leito.friso_lateral(det, [(-0.20, 1.18), (-0.20, 1.44), (-0.90, 1.44), (-0.90, 1.18), (-0.20, 1.18)], 0.010, M["junta"], desloc=0.002, passos=3)
    partes += sup_leito.peca_lateral("trinco_bagageiro", -0.58, -0.50, 1.36, 1.40, 0.015, M["cromo"], 0.004)
    partes += sup_leito.peca_lateral("friso_leito", Y_LEITO_T + 0.06, Y_LEITO_F - 0.06, 1.095, 1.135, 0.010, M["cromo"], 0.004)

    # ---------------------------------------------- chaminés
    for lado in (1, -1):
        x, y = lado * 0.92, Y_LEITO_T - 0.16
        partes.append(cilindro("chamine_baixo", (x, y, 1.26), 0.06, 0.32, "Z", M["aco"], 10))
        partes.append(cilindro("protetor_chamine", (x, y, 2.02), 0.115, 1.25, "Z", M["cromo"], 12))
        partes.append(cilindro("chamine", (x, y, 3.10), 0.075, 1.00, "Z", M["cromo"], 10))
        partes.append(cilindro("ponta_chamine", (x, y - 0.02, 3.62), 0.088, 0.07, "Z", M["cromo"], 10))
        for z in (1.50, 2.50):
            a, b = sorted((lado * 0.82, lado * 0.95))
            partes.append(caixa("suporte_chamine", (a, y, z), (b, Y_LEITO_T + 0.03, z + 0.04), M["aco"], 0.0))

    # ---------------------------------------------- tanques, com degraus
    for lado in (1, -1):
        partes.append(cilindro("tanque", (lado * 0.86, -0.06, 0.74), 0.31, 1.84, "Y", M["tanque"], 18))
        partes.append(cilindro("tampa_tanque", (lado * 0.98, 0.62, 1.045), 0.055, 0.05, "Z", M["cromo"], 10))
        for y in (-0.72, 0.60):
            partes.append(cilindro("cinta_tanque", (lado * 0.86, y, 0.74), 0.318, 0.05, "Y", M["chassi"], 18))
        a, b = sorted((lado * 0.95, lado * 1.22))
        for z in (0.50, 0.98):
            partes.append(caixa("degrau", (a, 0.12, z), (b, 0.50, z + 0.03), M["aco"], 0.0))

    # ---------------------------------------------- quinta roda
    partes.append(caixa("base_quinta", (-0.48, Y_QUINTA - 0.40, 1.06), (0.48, Y_QUINTA + 0.40, Z_QUINTA - 0.06), M["chassi"], 0.01))
    partes.append(cilindro("quinta_roda", (0, Y_QUINTA, Z_QUINTA - 0.03), 0.48, 0.06, "Z", M["aco"], 24))
    for lado in (1, -1):
        a, b = sorted((lado * 0.06, lado * 0.32))
        partes.append(caixa("rampa_quinta", (a, Y_QUINTA - 0.75, Z_QUINTA - 0.12), (b, Y_QUINTA - 0.35, Z_QUINTA - 0.03), M["aco"], 0.006))
    partes.append(caixa("trava_quinta", (-0.05, Y_QUINTA - 0.40, Z_QUINTA - 0.002), (0.05, Y_QUINTA + 0.05, Z_QUINTA + 0.006), M["chassi"], 0.0))
    # passarela de chapa atrás do leito
    partes.append(caixa("passarela", (-0.60, Y_QUINTA + 0.50, 1.06), (0.60, Y_LEITO_T - 0.30, 1.09), M["aco"], 0.004))

    # ---------------------------------------------- traseira
    for lado in (1, -1):
        a, b = sorted((lado * (RODA_X - DUPLA - 0.16), lado * (RODA_X + 0.17)))
        # meio para-lama cromado, atrás do último eixo, e o para-barro
        y2 = EIXO_TRAS - TANDEM / 2
        partes.append(solido_extrudado("paralama_quarto", [(y2 + 0.10, 1.13), (y2 + 0.10, 1.16), (y2 - 0.30, 1.13), (y2 - 0.53, 0.96),
                                       (y2 - 0.58, 0.74), (y2 - 0.56, 0.74), (y2 - 0.505, 0.95), (y2 - 0.29, 1.11)],
                                       a, b, M["cromo"], chanfro=0.0))
        partes.append(caixa("parabarro", (a, y2 - 0.58, 0.16), (b, y2 - 0.56, 0.78), M["borracha"], 0.0))
        partes.append(caixa("friso_parabarro", (a, y2 - 0.59, 0.16), (b, y2 - 0.555, 0.22), M["cromo"], 0.0))
        c0, c1 = sorted((lado * 0.48, a if lado > 0 else b))
        partes.append(caixa("suporte_paralama", (c0, y2 - 0.30, 1.00), (c1, y2 - 0.26, 1.06), M["chassi"], 0.0))
    partes.append(caixa("barra_luzes", (-1.12, Y_FIM, 0.74), (1.12, Y_FIM + 0.08, 0.98), M["cromo"], 0.012))
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.70, lado * 1.06))
        lan.quad_traseiro(x0, x1, 0.77, 0.95, Y_FIM - 0.004, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.20, 0.20, 0.79, 0.94, Y_FIM - 0.004, M["placa"])

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    caminhao.rodas(M, RODA_X, DUPLA, 0.27, 0.31, lados=24, tandem=TANDEM)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=7.6, alvo_z=1.35)
