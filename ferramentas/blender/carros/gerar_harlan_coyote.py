"""Gera o Harlan Coyote, o caminhão leve da Harlan.

Caminhão leve bicudo ("três-quartos"), no espírito dos caminhões leves
americanos montados no Brasil no fim dos anos 70: frente larga e quadrada,
inteiriça com os para-lamas, grade horizontal larga com HARLAN no meio e um
farol redondo em cada ponta, capô baixo e chato, cabine simples de
para-brisa largo, retrovisores altos de braço, para-choque cromado, rodas de
aço brancas com rodado duplo atrás e carroceria de madeira com guardas e
taipal. Estilo PS2.

    blender --background --python ferramentas/blender/carros/gerar_harlan_coyote.py [-- --previa]

Saída: assets/modelos/carros/harlan_coyote.glb
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=1.85, eixo_tras=-1.75, raio_roda=0.42)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
from mathutils import Vector  # noqa: E402
import caminhao  # noqa: E402

NOME = "harlan_coyote"
COR_PINTURA = (0.25, 0.42, 0.30)    # verde-garrafa
RODA_X = 0.86
DUPLA = 0.25
W = 0.98                            # meia largura da frente e da cabine
Z_CINT = 1.30
Y_CAB_T = -0.30
Y_FRENTE = 2.82
W_CARGA = 1.08
Y_CARGA_F = -0.45
Y_CARGA_T = -3.10
Z_ASSOALHO = 1.00
Z_GUARDA = 1.52
CROMO_TEX = (0.80, 0.81, 0.83)


def tex_grade():
    """Grade horizontal larga, com HARLAN no meio."""
    w, h = 256, 64
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for y in range(5, h - 4, 8):
        ret(img, 3, y, w - 3, y + 4, (0.62, 0.63, 0.65))
        ret(img, 3, y, w - 3, y + 1, (0.86, 0.87, 0.89))
    ret(img, 0, 0, w, 3, CROMO_TEX)
    ret(img, 0, h - 3, w, h, CROMO_TEX)
    ret(img, 82, 20, 174, 44, (0.06, 0.06, 0.07))
    x = 128 - largura_texto("HARLAN", 2, 2) // 2
    texto(img, "HARLAN", x, 25, 2, (0.92, 0.92, 0.94), 2)
    return img


def tex_farol():
    w, h = 64, 64
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 31.5, yy - 31.5)
    img[d < 30, :3] = CROMO_TEX
    img[d < 26, :3] = (0.25, 0.25, 0.27)
    lente = d < 24
    base = 0.72 + 0.2 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.85
    img[lente & (np.hypot(xx - 25, yy - 24) < 7), :3] = 1.0
    return img


def construir():
    pasta = pasta_temporaria()
    T = {
        "grade": salvar_png("coyote_grade", tex_grade(), pasta),
        "farol": salvar_png("coyote_farol", tex_farol(), pasta),
        "madeira": salvar_png("coyote_madeira", caminhao.tex_madeira((0.62, 0.45, 0.26), semente=3), pasta),
        "assoalho": salvar_png("coyote_assoalho", caminhao.tex_madeira((0.50, 0.34, 0.18), 7, 4), pasta),
        "zebrado": salvar_png("coyote_zebrado", caminhao.tex_zebrado(), pasta),
        "lanterna": salvar_png("coyote_lanterna", caminhao.tex_lanterna(), pasta),
        "ambar": salvar_png("coyote_ambar", caminhao.tex_ambar(), pasta),
        "placa": salvar_png("coyote_placa", tex_placa("IHH-1978"), pasta),
        "nome": salvar_png("coyote_letreiro", tex_letreiro("COYOTE"), pasta),
        "roda": salvar_png("coyote_roda", caminhao.tex_roda((0.86, 0.86, 0.83), 0.26, 6), pasta),
        "pneu": salvar_png("coyote_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("coyote_flanco", tex_flanco("ASFALTEC CARGA 750-16"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.08, aspereza_pintura=0.40)   # sólida de frota
    M.update({
        "grade": material("grade", (1, 1, 1), 0.6, 0.35, T["grade"]),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "madeira": material("madeira", (1, 1, 1), 0.0, 0.8, T["madeira"]),
        "assoalho": material("madeira_assoalho", (1, 1, 1), 0.0, 0.85, T["assoalho"]),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, T["zebrado"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (1, 1, 1), 0.1, 0.2, T["ambar"], emissao=0.5),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_coyote", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.4, 0.4, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "tanque": material("tanque", (0.70, 0.71, 0.73), 0.8, 0.3),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.05, 0.09, 0.06), 0.0, 0.9),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi e eixos
    partes += caixa_lados("longarina", 0.38, 0.45, Y_CARGA_T + 0.10, Y_FRENTE - 0.10, 0.50, 0.70, M["chassi"], 0.0)
    for y in (-2.7, -1.9, -1.0, 0.5, 2.5):
        partes.append(caixa("travessa", (-0.38, y - 0.04, 0.53), (0.38, y + 0.04, 0.67), M["chassi"], 0.0))
    partes.append(cilindro("eixo_t", (0, EIXO_TRAS, RAIO_RODA), 0.07, 2 * RODA_X - 0.2, "X", M["chassi"], 8))
    partes.append(cilindro("diferencial", (0, EIXO_TRAS, RAIO_RODA), 0.18, 0.26, "Y", M["chassi"], 12))
    partes.append(cilindro("cardan", (0, (EIXO_TRAS + 1.0) / 2, 0.48), 0.045, 1.0 - EIXO_TRAS - 0.3, "Y", M["chassi"], 8))

    # ---------------------------------------------- frente inteiriça
    def afinar(co):
        if co.y > 2.55:
            co.x *= 1.0 - 0.025 * (co.y - 2.55) / 0.27
        return co

    perfil = sem_repetidos([
        (Y_CAB_T, 0.58), (Y_CAB_T, Z_CINT), (1.10, Z_CINT), (2.50, Z_CINT - 0.01),
        (2.76, Z_CINT - 0.04), (Y_FRENTE, Z_CINT - 0.10), (Y_FRENTE, 0.66), (2.76, 0.58),
    ] + arco_caixa(EIXO_DIANT, 0.56, 0.58, pontos=11, expoente=2.8) + [(0.90, 0.58)])
    frente = solido_extrudado("frente", perfil, -W, W, M["pintura"], chanfro=0.045, segmentos=3, ajuste=afinar, tampas_retas=True)
    partes.append(frente)
    lataria = Superficie(frente)
    # juntas do capô coladas na lataria (antes, uma placa saltada por cima)
    for x in (0.62, -0.62):
        lataria.friso_topo(det, [(x, 1.15), (x, 2.74)], 0.010, M["junta"], desloc=0.002, passos=30)
    lataria.friso_topo(det, [(-0.62, 1.15), (0.62, 1.15)], 0.010, M["junta"], desloc=0.002, passos=12)
    det.quad_frontal(-0.58, 0.58, 0.80, 1.16, Y_FRENTE + 0.004, M["grade"])
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.62, lado * 0.88))
        far.quad_frontal(x0, x1, 0.85, 1.11, Y_FRENTE + 0.004, M["farol"])
        x0, x1 = sorted((lado * 0.64, lado * 0.86))
        det.quad_frontal(x0, x1, 0.70, 0.76, Y_FRENTE + 0.004, M["ambar"])
    partes.append(caixa("moldura_grade", (-0.92, Y_FRENTE - 0.02, 0.66), (0.92, Y_FRENTE + 0.002, 0.68), M["cromo"], 0.004))
    # nome colado na quina inclinada da frente (antes flutuava até 5 cm
    # diante dela e passava da lataria em cima)
    def na_frente(x, z):
        loc, nor, _, _ = lataria.arvore.ray_cast(Vector((x, 6.0, z)), Vector((0, -1, 0)))
        return tuple(loc + nor * 0.003)
    xs = [-0.32 + 0.64 * i / 4 for i in range(5)]
    zs = [1.215, 1.24, 1.255]
    for i in range(4):
        for j in range(2):
            cantos = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
            det.face([na_frente(x, z) for x, z in cantos][::-1], M["nome"],
                     [((0.32 - x) / 0.64, (z - 1.215) / 0.04) for x, z in cantos][::-1])
    partes.append(caixa("parachoque_d", (-1.04, Y_FRENTE - 0.01, 0.46), (1.04, Y_FRENTE + 0.12, 0.64), M["cromo"], 0.025))
    partes.append(caixa("suporte_placa", (-0.215, Y_FRENTE + 0.115, 0.47), (0.215, Y_FRENTE + 0.125, 0.62), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.48, 0.61, Y_FRENTE + 0.128, M["placa"])
    for lado in (1, -1):
        x = lado * (W + 0.004)
        y0, y1, z0, z1 = 2.00, 2.55, 1.10, 1.17
        pts = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        det.face(pts if lado == 1 else [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], M["nome"], uvs)

    # ---------------------------------------------- cabine
    cab = Cabine(Z_CINT, 2.05, W - 0.02, W - 0.12)
    para_brisa = [(1.10, Z_CINT), (0.82, 2.05)]
    traseira_cab = [(Y_CAB_T + 0.04, 2.05), (Y_CAB_T, Z_CINT)]
    cab_alta = cab.solido(para_brisa + traseira_cab, M["pintura"], chanfro=0.05)
    partes.append(cab_alta)
    sup_alta = Superficie(cab_alta)
    vid = Malha("vidros")
    cab.janela_lateral(vid, [(1.04, 1.36), (0.84, 1.98), (-0.20, 1.98), (-0.22, 1.36)], M["cromo"], 0.004)
    for jan in ([(0.98, 1.40), (0.82, 1.94), (0.56, 1.94), (0.56, 1.40)],
                [(0.50, 1.40), (0.50, 1.94), (-0.16, 1.94), (-0.18, 1.40)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.012, M["vedacao"], 0.012, 0.007)
    # juntas da porta, na frente inteiriça e atrás da janela
    lataria.friso_lateral(det, [(-0.235, 1.295), (-0.235, 0.62), (1.08, 0.62), (1.08, 1.295)],
                          0.010, M["junta"], desloc=0.002, passos=20)
    sup_alta.friso_lateral(det, [(-0.235, 1.305), (-0.235, 1.99)], 0.010, M["junta"], desloc=0.002, passos=10)
    cab.vidro_inclinado(vid, *para_brisa, 0.05, 0.05, M["cromo"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.08, 0.08, M["vidro"], 0.008, True)
    cab.vidro_inclinado(vid, (Y_CAB_T, Z_CINT), (Y_CAB_T + 0.04, 2.05), 0.20, 0.35, M["vidro"], 0.008, False)
    partes.append(vid.objeto())
    partes += caixa_lados("calha", cab.meia_teto - 0.01, cab.meia_teto + 0.03, -0.22, 0.78, 2.00, 2.03, M["cromo"], 0.004)
    for x in (-0.50, 0.05):
        partes.append(caixa("limpador", (x, 1.12, 1.31), (x + 0.45, 1.15, 1.33), M["chassi"], 0.004))
    for x in (-0.30, 0.0, 0.30):
        partes.append(caixa("luz_teto", (x - 0.06, 0.60, 2.05), (x + 0.06, 0.70, 2.10), M["ambar"], 0.01))
    partes += caixa_lados("macaneta", W - 0.01, W + 0.02, 0.0, 0.16, 1.22, 1.26, M["cromo"], 0.006)
    partes += caixa_lados("degrau", W - 0.12, W + 0.03, 0.05, 0.95, 0.44, 0.49, M["cromo"], 0.006)
    for lado in (1, -1):
        xb0, xb1 = sorted((lado * (W - 0.02), lado * (W + 0.20)))
        for z in (1.38, 1.80):
            partes.append(caixa("braco_retrovisor", (xb0, 0.92, z), (xb1, 0.94, z + 0.02), M["cromo"], 0.004))
        x0, x1 = sorted((lado * (W + 0.17), lado * (W + 0.25)))
        partes.append(caixa("retrovisor", (x0, 0.89, 1.40), (x1, 0.96, 1.82), M["cromo"], 0.01))
        ex0, ex1 = sorted((lado * (W + 0.18), lado * (W + 0.24)))
        det.quad_traseiro(ex0, ex1, 1.42, 1.80, 0.886, M["vidro"])

    # ---------------------------------------------- tanque e escape
    partes.append(cilindro("tanque", (0.70, -0.95, 0.66), 0.22, 0.80, "Y", M["tanque"], 16))
    partes.append(cilindro("tampa_tanque", (0.93, -0.70, 0.66), 0.05, 0.03, "X", M["chassi"], 16))
    partes.append(cilindro("escapamento", (-0.62, -1.10, 0.42), 0.05, 0.70, "Y", M["cromo"], 10))

    # ---------------------------------------------- carroceria de madeira
    y0c, y1c = Y_CARGA_T, Y_CARGA_F
    for y in np.linspace(y0c + 0.2, y1c - 0.2, 6):
        partes.append(caixa("travessa_carroceria", (-W_CARGA, y - 0.04, Z_ASSOALHO - 0.12), (W_CARGA, y + 0.04, Z_ASSOALHO - 0.04), M["chassi"], 0.0))
    partes.append(caixa("chassi_carroceria", (-0.85, y0c + 0.05, 0.70), (0.85, y1c - 0.05, Z_ASSOALHO - 0.10), M["chassi"], 0.0))
    partes.append(caixa("assoalho_carroceria", (-W_CARGA, y0c, Z_ASSOALHO - 0.05), (W_CARGA, y1c, Z_ASSOALHO), M["assoalho"], 0.0))
    for lado in (1, -1):
        a, b = sorted((lado * (W_CARGA - 0.045), lado * W_CARGA))
        partes.append(caixa("guarda", (a, y0c, Z_ASSOALHO), (b, y1c, Z_GUARDA), M["madeira"], 0.006))
        for y in np.linspace(y0c + 0.04, y1c - 0.04, 5):
            fa, fb = sorted((lado * (W_CARGA - 0.01), lado * (W_CARGA + 0.035)))
            partes.append(caixa("fueiro", (fa, y - 0.035, Z_ASSOALHO - 0.08), (fb, y + 0.035, Z_GUARDA + 0.02), M["pintura"], 0.006))
    partes.append(caixa("tampa_traseira", (-W_CARGA, y0c, Z_ASSOALHO), (W_CARGA, y0c + 0.045, Z_GUARDA), M["madeira"], 0.006))
    partes.append(caixa("taipal", (-W_CARGA, y1c - 0.05, Z_ASSOALHO), (W_CARGA, y1c, 1.92), M["madeira"], 0.006))
    partes.append(caixa("moldura_taipal", (-W_CARGA - 0.02, y1c - 0.06, 1.92), (W_CARGA + 0.02, y1c + 0.01, 2.00), M["pintura"], 0.01))

    # ---------------------------------------------- traseira
    yb = y0c - 0.08
    partes.append(caixa("parachoque_t", (-1.00, yb - 0.07, 0.38), (1.00, yb, 0.53), M["zebrado"], 0.01))
    det.quad_traseiro(-0.99, 0.99, 0.39, 0.52, yb - 0.073, M["zebrado"])
    for lado in (1, -1):
        partes.append(caixa("suporte_parachoque", (lado * 0.42 - 0.04, yb, 0.38), (lado * 0.42 + 0.04, y0c + 0.10, 0.72), M["chassi"], 0.0))
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.62, lado * 0.94))
        partes.append(caixa("caixa_lanterna", (x0 - 0.02, y0c - 0.02, 0.62), (x1 + 0.02, y0c + 0.08, 0.78), M["chassi"], 0.008))
        lan.quad_traseiro(x0, x1, 0.64, 0.76, y0c - 0.026, M["lanterna"], espelhar_uv=(lado < 0))
    partes.append(caixa("suporte_placa_t", (-0.215, y0c - 0.03, 0.58), (0.215, y0c - 0.02, 0.73), M["chassi"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.59, 0.72, y0c - 0.032, M["placa"])
    for lado in (1, -1):
        a, b = sorted((lado * (RODA_X - DUPLA - 0.14), lado * (RODA_X + 0.14)))
        partes.append(caixa("parabarro", (a, EIXO_TRAS - 0.52, 0.10), (b, EIXO_TRAS - 0.50, Z_ASSOALHO - 0.05), M["borracha"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    caminhao.rodas(M, RODA_X, DUPLA, 0.22, 0.26, lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=6.1)
