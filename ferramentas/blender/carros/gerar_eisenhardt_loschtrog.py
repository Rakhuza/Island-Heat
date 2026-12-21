"""Gera o Eisenhardt Löschtrog, o caminhão de bombeiros da Eisenhardt.

Auto bomba tanque (ABT) 4x2 de 1983: cabine dupla cara-chata da guarnição,
mais baixa que a do Amboss e da mesma família (grade preta larga de lâminas
com EISENHARDT, faróis retangulares no para-choque), vermelha com faixas
brancas, BOMBEIROS na frente e 193 nas portas. Atrás da cabine, a carroceria
com o tanque de 4 mil litros por dentro e três armários de persiana de
alumínio de cada lado; em cima, a escada de alumínio, a boca de visita do
tanque e, na frente, o canhão monitor virado para a frente, por cima da
cabine. Atrás, o painel da bomba, o estribo da guarnição e as luzes. Giroflex
vermelho na frente do teto, com o luminoso BOMBEIROS no meio, e uma luz em
cada canto de trás (materiais giroflex_a e giroflex_b, as duas fases do
pisca). Rodado duplo atrás (só visual). Estilo PS2.

O nome: *Löschtrog* é a tina de água da forja, onde o ferreiro tempera o
ferro (*löschen* também é apagar fogo).

    blender --background --python ferramentas/blender/carros/gerar_eisenhardt_loschtrog.py [-- --previa]

Saída: assets/modelos/carros/eisenhardt_loschtrog.glb
"""

import math
import os
import sys
from functools import partial

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402
import gerar_eisenhardt_amboss as amboss  # noqa: E402  (antes da geometria: ele troca a dele)

# Entre-eixos de 4,15 m e roda de 0,50 m (repetidos no .tres, grupo Rodas).
comum.geometria(eixo_diant=2.05, eixo_tras=-2.10, raio_roda=0.50)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import caminhao  # noqa: E402

cilindro = partial(comum.cilindro, suave=True)

NOME = "eisenhardt_loschtrog"
COR_PINTURA = (0.68, 0.045, 0.035)  # vermelho de bombeiro
BRANCO = (0.88, 0.88, 0.86)
RODA_X = 1.00
DUPLA = 0.30
W = 1.20                            # meia largura da cabine
WB = 1.22                           # meia largura da carroceria
Y_FRENTE = 3.15
Y_CAB_T = 0.55                      # fundo da cabine dupla
Z_BASE = 0.95
Z_CINT = 1.92
Z_TETO = 2.78
Y_CORPO = 0.43                      # frente da carroceria
Y_FIM = -3.72
Z_CORPO_B = 0.85
Z_CORPO_T = 2.42
# Os três armários de persiana de cada lado: (y da frente, y de trás, z de baixo, z de cima).
ARMARIOS = ((0.33, -1.32, 0.95, 2.30), (-1.50, -2.70, 1.30, 2.30), (-2.85, -3.60, 0.95, 2.30))
# O canhão: base do cano e bico (o .tres repete o bico, no corpo do caminhão).
CANO_BASE = (0.0, 0.20, 2.90)
BICO = (0.0, 1.25, 3.12)
PRATA_TEX = amboss.PRATA_TEX


# ------------------------------------------------------------------ texturas

def tex_persiana():
    """Persiana de alumínio: réguas horizontais e a barra com o puxador embaixo."""
    w, h = 128, 256
    img = nova_img(w, h, (0.62, 0.63, 0.66))
    for y in range(0, h - 22, 9):
        ret(img, 0, y, w, y + 1, (0.36, 0.37, 0.40))
        ret(img, 0, y + 1, w, y + 3, (0.80, 0.81, 0.83))
    ret(img, 0, h - 22, w, h, (0.50, 0.51, 0.54))
    ret(img, 0, h - 22, w, h - 20, (0.85, 0.86, 0.88))
    ret(img, 44, h - 14, 84, h - 8, (0.12, 0.12, 0.13))
    return img


def tex_painel_bomba():
    """Painel da bomba, atrás: manômetros, registros coloridos e as saídas."""
    w, h = 256, 160
    img = nova_img(w, h, (0.70, 0.71, 0.73))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(xx % 6 == 0) & (yy % 6 == 0), :3] *= 0.85            # chapa lavrada
    for cx in (70, 128, 186):
        d = np.hypot(xx - cx, yy - 34)
        img[d < 22, :3] = (0.15, 0.15, 0.16)
        img[d < 19, :3] = (0.95, 0.95, 0.92)
        img[(d < 19) & (np.abs(np.arctan2(yy - 34, xx - cx) + 2.3) < 0.12), :3] = (0.75, 0.05, 0.04)
    for i, cor in enumerate(((0.75, 0.05, 0.04), (0.10, 0.25, 0.70), (0.85, 0.65, 0.05), (0.10, 0.55, 0.20))):
        x = 40 + 58 * i
        ret(img, x, 74, x + 30, 84, cor)
        ret(img, x + 12, 84, x + 18, 100, (0.30, 0.30, 0.32))
    for cx in (60, 196):
        d = np.hypot(xx - cx, yy - 130)
        img[d < 20, :3] = (0.55, 0.45, 0.20)
        img[d < 12, :3] = (0.08, 0.08, 0.08)
    texto(img, "BOMBA", 104, 122, 2, (0.10, 0.10, 0.12))
    return img


def tex_bombeiros(escala=4, cor=(0.95, 0.95, 0.93)):
    return tex_letreiro("BOMBEIROS", escala, cor)


def tex_luminoso():
    """O luminoso do giroflex: BOMBEIROS em vermelho no branco."""
    w, h = 192, 40
    img = nova_img(w, h, (0.95, 0.95, 0.92))
    x = (w - largura_texto("BOMBEIROS", 3)) // 2
    texto(img, "BOMBEIROS", x, 9, 3, (0.70, 0.04, 0.03))
    return img


def tex_porta():
    """193 grande na porta da frente, com ABT 12 embaixo."""
    w, h = 128, 80
    img = np.zeros((h, w, 4), dtype=np.float32)
    x = (w - largura_texto("193", 6)) // 2
    texto(img, "193", x, 4, 6, (0.95, 0.95, 0.93))
    x = (w - largura_texto("ABT 12", 2)) // 2
    texto(img, "ABT 12", x, 60, 2, (0.95, 0.95, 0.93))
    return img


# ------------------------------------------------------------------ o caminhão

def construir():
    pasta = pasta_temporaria()
    T = {
        "grade": salvar_png("loschtrog_grade", amboss.tex_grade(), pasta),
        "farol": salvar_png("loschtrog_farol", amboss.tex_farol(), pasta),
        "neblina": salvar_png("loschtrog_neblina", amboss.tex_neblina(), pasta),
        "lanterna": salvar_png("loschtrog_lanterna", caminhao.tex_lanterna(), pasta),
        "ambar": salvar_png("loschtrog_ambar", caminhao.tex_ambar(), pasta),
        "placa": salvar_png("loschtrog_placa", tex_placa("IHB-0193"), pasta),
        "nome": salvar_png("loschtrog_letreiro", tex_letreiro("LOSCHTROG 190", 4, PRATA_TEX), pasta),
        "bombeiros": salvar_png("loschtrog_bombeiros", tex_bombeiros(), pasta),
        "luminoso": salvar_png("loschtrog_luminoso", tex_luminoso(), pasta),
        "porta": salvar_png("loschtrog_porta", tex_porta(), pasta),
        "persiana": salvar_png("loschtrog_persiana", tex_persiana(), pasta),
        "painel": salvar_png("loschtrog_painel", tex_painel_bomba(), pasta),
        "zebrado": salvar_png("loschtrog_zebrado", caminhao.tex_zebrado((0.70, 0.05, 0.04), BRANCO), pasta),
        "roda": salvar_png("loschtrog_roda", caminhao.tex_roda(BRANCO, 0.29, 10, fina=True), pasta),
        "pneu": salvar_png("loschtrog_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("loschtrog_flanco", tex_flanco("VALCORSA CARGA 10-20"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.1, aspereza_pintura=0.30)
    M.update({
        "grade": material("grade", (1, 1, 1), 0.1, 0.5, T["grade"]),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "neblina": material("neblina", (1, 1, 1), 0.2, 0.15, T["neblina"], emissao=0.3),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (1, 1, 1), 0.1, 0.2, T["ambar"], emissao=0.5),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_loschtrog", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "bombeiros": material("letreiro_bombeiros", (1, 1, 1), 0.0, 0.4, T["bombeiros"], recorte=True),
        "luminoso": material("luminoso", (1, 1, 1), 0.0, 0.3, T["luminoso"]),
        "porta": material("letreiro_193", (1, 1, 1), 0.0, 0.4, T["porta"], recorte=True),
        "persiana": material("persiana", (1, 1, 1), 0.7, 0.35, T["persiana"]),
        "painel": material("painel_bomba", (1, 1, 1), 0.6, 0.4, T["painel"]),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, T["zebrado"]),
        "roda": material("roda", (1, 1, 1), 0.5, 0.35, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "branco": material("branco", BRANCO, 0.1, 0.35),
        "aluminio": material("aluminio", (0.66, 0.67, 0.69), 0.85, 0.35),
        "aco": material("aco_cinza", (0.30, 0.30, 0.32), 0.6, 0.45),
        "latao": material("latao", (0.75, 0.58, 0.25), 0.9, 0.3),
        "mangueira": material("mangueira", (0.80, 0.72, 0.55), 0.0, 0.7),
        "mangueira_sombra": material("mangueira_sombra", (0.55, 0.48, 0.34), 0.0, 0.8),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.10, 0.008, 0.006), 0.0, 0.9),
        "gir_a": material("giroflex_a", (0.80, 0.04, 0.03), 0.1, 0.15),
        "gir_b": material("giroflex_b", (0.80, 0.04, 0.03), 0.1, 0.15),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi e eixos
    partes += caixa_lados("longarina", 0.40, 0.48, Y_FIM + 0.05, Y_FRENTE - 0.25, 0.66, 0.90, M["chassi"], 0.0)
    for y in (-3.4, -1.0, 0.3, 2.6):
        partes.append(caixa("travessa", (-0.40, y - 0.05, 0.70), (0.40, y + 0.05, 0.86), M["chassi"], 0.0))
    partes.append(cilindro("eixo_t", (0, EIXO_TRAS, RAIO_RODA), 0.09, 2 * RODA_X - 0.25, "X", M["chassi"], 8))
    partes.append(cilindro("diferencial", (0, EIXO_TRAS, RAIO_RODA), 0.24, 0.32, "Y", M["chassi"], 12))
    partes.append(cilindro("cardan", (0, (EIXO_TRAS + 0.9) / 2, 0.62), 0.06, 0.9 - EIXO_TRAS, "Y", M["chassi"], 8))
    partes.append(cilindro("eixo_d", (0, EIXO_DIANT, RAIO_RODA - 0.04), 0.07, 2 * RODA_X - 0.25, "X", M["chassi"], 8))

    # ---------------------------------------------- cabine dupla, metade de baixo
    perfil = sem_repetidos([
        (Y_CAB_T, Z_BASE), (Y_CAB_T, Z_CINT), (Y_FRENTE - 0.02, Z_CINT), (Y_FRENTE, 1.58), (Y_FRENTE, Z_BASE),
    ] + arco_caixa(EIXO_DIANT, 0.68, Z_BASE, pontos=15, expoente=2.6))
    baixa = solido_extrudado("cabine_baixa", perfil, -W, W, M["pintura"], chanfro=0.06, segmentos=3, tampas_retas=True)
    partes.append(baixa)
    sup_baixa = Superficie(baixa)

    def na_frente(malha, x0, x1, z0, z1, m, nx=1, nz=1, desloc=0.004):
        """Retângulo colado na frente da cabine."""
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

    # grade com as lâminas em relevo e BOMBEIROS em cima
    na_frente(det, -0.96, 0.96, 1.08, 1.55, M["grade"], nx=2)
    partes.append(caixa("friso_grade", (-0.98, Y_FRENTE - 0.02, 1.05), (0.98, Y_FRENTE + 0.028, 1.08), M["aluminio"], 0.004))
    for k in range(4):
        z = 1.115 + 0.075 * k
        partes.append(solido_extrudado("lamina", [(Y_FRENTE - 0.01, z), (Y_FRENTE + 0.026, z + 0.006), (Y_FRENTE + 0.016, z + 0.048), (Y_FRENTE - 0.01, z + 0.048)],
                                       -0.945, 0.945, M["plastico"], chanfro=0.0))
    for lado in (1, -1):
        a, b = sorted((lado * 0.945, lado * 0.98))
        partes.append(caixa("friso_grade_l", (a, Y_FRENTE - 0.02, 1.05), (b, Y_FRENTE + 0.028, 1.56), M["aluminio"], 0.004))
    na_frente(det, -0.80, 0.80, 1.63, 1.84, M["bombeiros"], desloc=0.006)

    # ---------------------------------------------- para-choque branco, faróis e degraus
    y_pc = Y_FRENTE + 0.10
    perfil_pc = [(Y_FRENTE - 0.30, 0.42), (Y_FRENTE + 0.04, 0.42), (y_pc, 0.50), (y_pc, 0.90), (Y_FRENTE + 0.02, 0.96), (Y_FRENTE - 0.30, 0.96)]
    partes.append(solido_extrudado("parachoque_d", perfil_pc, -1.22, 1.22, M["branco"], chanfro=0.04, segmentos=3, tampas_retas=True))
    partes.append(caixa("faixa_parachoque", (-1.10, y_pc - 0.01, 0.84), (1.10, y_pc + 0.006, 0.87), M["pintura"], 0.0))
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.66, lado * 1.12))
        far.quad_frontal(x0, x1, 0.58, 0.80, y_pc + 0.003, M["farol"], espelhar_uv=(lado > 0))
        aro_retangular(det, x0, x1, 0.58, 0.80, y_pc, 0.012, 0.016, M["chassi"])
        x0, x1 = sorted((lado * 0.34, lado * 0.54))
        far.quad_frontal(x0, x1, 0.56, 0.65, y_pc + 0.003, M["neblina"], espelhar_uv=(lado > 0))
        aro_retangular(det, x0, x1, 0.56, 0.65, y_pc, 0.010, 0.012, M["chassi"])
        # degraus da porta da frente e da de trás
        a, b = sorted((lado * 0.86, lado * 1.20))
        partes.append(caixa("degraus", (a, EIXO_DIANT + 0.69, 0.44), (b, Y_FRENTE - 0.29, 0.94), M["chassi"], 0.015))
        a, b = sorted((lado * 1.02, lado * 1.215))
        partes.append(caixa("piso_degrau", (a, EIXO_DIANT + 0.74, 0.62), (b, Y_FRENTE - 0.34, 0.65), M["aluminio"], 0.0))
        for k in range(3):
            y0 = EIXO_DIANT + 0.77 + 0.07 * k
            partes.append(caixa("friso_degrau", (a + 0.015, y0, 0.648), (b - 0.015, y0 + 0.025, 0.658), M["chassi"], 0.0))
        a, b = sorted((lado * 0.90, lado * 1.22))
        partes.append(caixa("degrau_tras", (a, Y_CAB_T + 0.12, 0.60), (b, EIXO_DIANT - 0.72, 0.64), M["aluminio"], 0.004))
        for k in range(6):
            y0 = Y_CAB_T + 0.15 + 0.10 * k
            partes.append(caixa("friso_degrau", (a + 0.02, y0, 0.638), (b - 0.02, y0 + 0.03, 0.648), M["chassi"], 0.0))
        partes.append(caixa("suporte_degrau_tras", (a, Y_CAB_T + 0.30, 0.64), (b, Y_CAB_T + 0.36, Z_BASE + 0.01), M["chassi"], 0.0))
        # moldura preta e para-barro na roda da frente
        fora = arco_caixa(EIXO_DIANT, 0.735, Z_BASE + 0.005, pontos=15, expoente=2.6)
        dentro = arco_caixa(EIXO_DIANT, 0.675, Z_BASE + 0.005, pontos=15, expoente=2.6)
        a, b = sorted((lado * (W - 0.05), lado * (W + 0.022)))
        partes.append(solido_extrudado("moldura_roda", sem_repetidos(fora + dentro[::-1]), a, b, M["plastico"], chanfro=0.0))
        a, b = sorted((lado * 0.82, lado * 1.16))
        partes.append(caixa("parabarro_d", (a, EIXO_DIANT - 0.70, 0.32), (b, EIXO_DIANT - 0.67, 1.00), M["borracha"], 0.0))
        partes.append(caixa("friso_parabarro", (a - 0.004, EIXO_DIANT - 0.705, 0.315), (b + 0.004, EIXO_DIANT - 0.665, 0.36), M["aco"], 0.0))
    partes.append(caixa("suporte_placa", (-0.215, y_pc - 0.01, 0.66), (0.215, y_pc + 0.006, 0.81), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.67, 0.80, y_pc + 0.009, M["placa"])
    for x in (-1.12, -0.58, 0.58, 1.12):
        for z in (0.55, 0.85):
            partes.append(cilindro("parafuso", (x, y_pc + 0.002, z), 0.014, 0.012, "Y", M["aco"], 10))
    for lado in (1, -1):
        x = lado * 0.42
        partes.append(tubo("gancho", [(x, y_pc - 0.10, 0.44), (x, y_pc - 0.07, 0.37), (x, y_pc - 0.01, 0.345),
                                      (x, y_pc + 0.04, 0.36), (x, y_pc + 0.055, 0.405)], 0.020, M["chassi"], 8))

    # ---------------------------------------------- cabine dupla, metade de cima
    cab = Cabine(Z_CINT, Z_TETO, W, W - 0.06)
    para_brisa = [(Y_FRENTE - 0.02, Z_CINT), (Y_FRENTE - 0.13, 2.60)]
    # a frente do teto vira em curva
    y, z = para_brisa[1]
    curva_teto = []
    for g in (30, 50, 70, 84):
        y, z = y - 0.092 * math.sin(math.radians(g)), z + 0.092 * math.cos(math.radians(g))
        curva_teto.append((y, z))
    alta = cab.solido(para_brisa + curva_teto + [(Y_CAB_T + 0.03, Z_TETO), (Y_CAB_T, Z_CINT)],
                      M["pintura"], chanfro=0.06, limitar=False)
    partes.append(alta)
    sup_alta = Superficie(alta)
    vid = Malha("vidros")
    cab.vidro_inclinado(vid, *para_brisa, 0.05, 0.05, M["chassi"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.08, 0.07, M["vidro"], 0.008, True)
    for jan in ([(2.92, 2.03), (2.83, 2.58), (1.46, 2.58), (1.46, 2.03)],
                [(1.28, 2.03), (1.28, 2.58), (0.70, 2.58), (0.70, 2.03)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.016, M["vedacao"], 0.012, 0.007)
    partes.append(vid.objeto())
    # cinta branca no vão entre as duas metades
    partes += caixa_lados("cinta_cabine", W - 0.05, W + 0.006, Y_CAB_T + 0.05, Y_FRENTE - 0.10, Z_CINT - 0.026, Z_CINT + 0.026, M["branco"], 0.006)
    partes.append(caixa("cinta_cabine_f", (-W + 0.08, Y_FRENTE - 0.09, Z_CINT - 0.026), (W - 0.08, Y_FRENTE - 0.012, Z_CINT + 0.026), M["branco"], 0.006))
    # portas: juntas, maçanetas, 193 e a faixa branca
    sup_baixa.friso_lateral(det, [(1.38, 1.86), (1.38, 1.20), (2.86, 1.20), (2.86, 1.86)], 0.010, M["junta"], desloc=0.003, passos=5)
    sup_baixa.friso_lateral(det, [(0.62, 1.86), (0.62, 1.02), (1.30, 1.02), (1.30, 1.86)], 0.010, M["junta"], desloc=0.003, passos=5)
    sup_alta.friso_lateral(det, [(1.38, 2.00), (1.38, 2.66), (2.78, 2.66), (2.90, 2.00)], 0.010, M["junta"], desloc=0.002, passos=4)
    sup_alta.friso_lateral(det, [(0.62, 2.00), (0.62, 2.66), (1.30, 2.66), (1.30, 2.00)], 0.010, M["junta"], desloc=0.002, passos=4)
    sup_baixa.placa_lateral(det, Y_CAB_T + 0.06, Y_FRENTE - 0.08, 1.30, 1.40, M["branco"], desloc=0.0015, divisoes=(3, 1), uv=False)
    sup_baixa.placa_lateral(det, 1.75, 2.55, 1.44, 1.84, M["porta"], desloc=0.003, divisoes=(3, 2), legivel=True)
    sup_baixa.placa_lateral(det, 2.10, 2.80, 1.23, 1.28, M["nome"], desloc=0.003, divisoes=(2, 1), legivel=True)
    for y0 in (1.45, 0.70):
        partes += caixa_lados("concha_macaneta", W - 0.01, W + 0.003, y0, y0 + 0.22, 1.73, 1.80, M["vedacao"], 0.0)
        partes += caixa_lados("macaneta", W + 0.006, W + 0.024, y0 + 0.02, y0 + 0.20, 1.75, 1.78, M["aluminio"], 0.006)
    for lado in (1, -1):      # pega-mão entre as portas
        x = lado * (W + 0.002)
        partes.append(tubo("pega_mao", [(x, 1.345, 1.30), (x + lado * 0.05, 1.345, 1.31), (x + lado * 0.058, 1.345, 1.35),
                                        (x + lado * 0.058, 1.345, 1.80), (x + lado * 0.05, 1.345, 1.84), (x, 1.345, 1.85)],
                           0.013, M["aluminio"], 8))
    # defletores nos cantos da frente, como no Amboss
    for lado in (1, -1):
        a, b = sorted((lado * (W - 0.10), lado * (W + 0.03)))
        partes.append(solido_extrudado("defletor_canto", [(Y_FRENTE - 0.10, 1.06), (Y_FRENTE + 0.028, 1.06), (Y_FRENTE + 0.032, 1.58), (Y_FRENTE + 0.010, 1.88), (Y_FRENTE - 0.10, 1.88)],
                                       a, b, M["plastico"], chanfro=0.03, segmentos=3, tampas_retas=True))
    # limpadores: pivô, braço e palheta deitados no para-brisa
    y_vid = lambda z: Y_FRENTE - 0.02 - 0.11 * (z - Z_CINT) / (2.60 - Z_CINT)
    for x in (-0.98, -0.30, 0.38):
        partes.append(cilindro("pivo_limpador", (x, y_vid(1.99) + 0.010, 1.99), 0.019, 0.05, "Y", M["chassi"], 10))
        partes.append(tubo("braco_limpador", [(x, y_vid(1.99) + 0.032, 1.99), (x + 0.22, y_vid(2.04) + 0.030, 2.04),
                                              (x + 0.34, y_vid(2.06) + 0.024, 2.06)], 0.008, M["chassi"], 5))
        partes.append(tubo("palheta", [(x + 0.04, y_vid(2.055) + 0.016, 2.055), (x + 0.56, y_vid(2.07) + 0.016, 2.07)],
                           0.010, M["chassi"], 5))
    for lado in (1, -1):
        a, b = sorted((lado * (W - 0.06), lado * (W + 0.20)))
        for z in (2.075, 2.675):
            partes.append(cilindro("braco_retrovisor", (lado * (W + 0.07), 2.94, z), 0.014, 0.26, "X", M["chassi"], 10))
        a, b = sorted((lado * (W + 0.10), lado * (W + 0.30)))
        partes.append(caixa("retrovisor", (a, 2.89, 2.26), (b, 2.98, 2.70), M["plastico"], 0.030))
        partes.append(caixa("retrovisor_perto", (a, 2.89, 2.02), (b, 2.98, 2.22), M["plastico"], 0.030))
        a, b = sorted((lado * (W + 0.13), lado * (W + 0.27)))
        det.quad_traseiro(a, b, 2.29, 2.67, 2.886, M["cromo"])
        det.quad_traseiro(a, b, 2.05, 2.19, 2.886, M["cromo"])

    # ---------------------------------------------- giroflex e luminoso no teto
    zt = Z_TETO
    yg = Y_FRENTE - 0.55
    partes.append(caixa("giroflex_base", (-0.92, yg - 0.14, zt - 0.01), (0.92, yg + 0.14, zt + 0.05), M["plastico"], 0.012))
    for lado, mat in ((1, M["gir_a"]), (-1, M["gir_b"])):
        partes.append(cilindro("giroflex_domo", (lado * 0.70, yg, zt + 0.12), 0.09, 0.14, "Z", mat, 14))
        partes.append(cilindro("giroflex_tampa", (lado * 0.70, yg, zt + 0.20), 0.075, 0.015, "Z", M["plastico"], 14))
    partes.append(caixa("luminoso", (-0.48, yg - 0.10, zt + 0.05), (0.48, yg + 0.10, zt + 0.22), M["branco"], 0.015))
    det.quad_frontal(-0.46, 0.46, zt + 0.065, zt + 0.205, yg + 0.102, M["luminoso"])
    det.quad_traseiro(-0.46, 0.46, zt + 0.065, zt + 0.205, yg - 0.102, M["luminoso"])
    # a corneta da sirene embaixo da pala do luminoso, virada para a frente
    for lado in (1, -1):
        partes.append(cilindro("sirene", (lado * 0.30, Y_FRENTE - 0.33, Z_TETO + 0.03), 0.06, 0.16, "Y", M["cromo"], 12))
        partes.append(cilindro("sirene_boca", (lado * 0.30, Y_FRENTE - 0.245, Z_TETO + 0.03), 0.045, 0.01, "Y", M["plastico"], 12))

    # ---------------------------------------------- carroceria com o tanque por dentro
    arco_t = arco_caixa(EIXO_TRAS, 0.70, Z_CORPO_B, pontos=15, expoente=2.6)
    perfil_corpo = sem_repetidos([(Y_CORPO, Z_CORPO_T), (Y_FIM, Z_CORPO_T), (Y_FIM, Z_CORPO_B)]
                                 + arco_t[::-1] + [(Y_CORPO, Z_CORPO_B)])
    corpo = solido_extrudado("carroceria_bombeiro", perfil_corpo, -WB, WB, M["pintura"], chanfro=0.035,
                             segmentos=2, tampas_retas=True)
    partes.append(corpo)
    # caixa preta da roda de trás e para-barros
    for lado in (1, -1):
        a, b = sorted((lado * 0.55, lado * (WB - 0.02)))
        partes.append(caixa("teto_caixa_roda", (a, EIXO_TRAS - 0.70, 1.16), (b, EIXO_TRAS + 0.70, 1.20), M["chassi"], 0.0))
        a, b = sorted((lado * 0.84, lado * 1.20))
        partes.append(caixa("parabarro", (a, EIXO_TRAS - 0.72, 0.22), (b, EIXO_TRAS - 0.70, 0.88), M["borracha"], 0.0))
        partes.append(caixa("friso_parabarro", (a - 0.004, EIXO_TRAS - 0.725, 0.215), (b + 0.004, EIXO_TRAS - 0.695, 0.26), M["aco"], 0.0))
    # armários: persiana, moldura de alumínio
    for lado in (1, -1):
        for y0, y1, z0, z1 in ARMARIOS:
            x = lado * (WB + 0.006)
            pts = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
            uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
            if lado < 0:
                pts, uvs = pts[::-1], uvs[::-1]
            det.face(pts, M["persiana"], uvs)
            xp = lado * (WB + 0.022)
            partes.append(cilindro("puxador_persiana", (xp, (y0 + y1) / 2, z0 + 0.06), 0.012, abs(y0 - y1) * 0.35, "Y", M["aluminio"], 8))
            a, b = sorted((lado * (WB - 0.01), lado * (WB + 0.022)))
            partes.append(caixa("moldura_armario", (a, y1 - 0.04, z1), (b, y0 + 0.04, z1 + 0.05), M["aluminio"], 0.006))
            partes.append(caixa("moldura_armario", (a, y1 - 0.04, z0 - 0.04), (b, y0 + 0.04, z0), M["aluminio"], 0.006))
            for ya, yb in ((y0, y0 + 0.04), (y1 - 0.04, y1)):
                partes.append(caixa("moldura_armario", (a, ya, z0 - 0.04), (b, yb, z1 + 0.05), M["aluminio"], 0.006))
        # faixa branca embaixo, e o zebrado na quina de trás
        a, b = sorted((lado * (WB - 0.01), lado * (WB + 0.012)))
        for y0, y1 in ((Y_CORPO - 0.02, EIXO_TRAS + 0.70), (EIXO_TRAS - 0.70, Y_FIM + 0.02)):
            partes.append(caixa("faixa_corpo", (a, y1, Z_CORPO_B + 0.005), (b, y0, Z_CORPO_B + 0.085), M["branco"], 0.0))
    # embaixo: tanque de diesel com fundos e cintas, na esquerda, e a caixa de bateria na direita
    partes.append(cilindro("tanque_diesel", (-0.78, -0.45, 0.62), 0.21, 0.80, "Y", M["aluminio"], 20))
    for yy in (-0.85, -0.05):
        partes.append(cilindro("fundo_tanque", (-0.78, yy, 0.62), 0.19, 0.03, "Y", M["aluminio"], 20))
    for yy in (-0.70, -0.20):
        partes.append(cilindro("cinta_tanque", (-0.78, yy, 0.62), 0.218, 0.04, "Y", M["chassi"], 20))
    partes.append(cilindro("tampa_diesel", (-0.78, -0.30, 0.835), 0.04, 0.03, "Z", M["cromo"], 10))
    partes.append(caixa("caixa_bateria", (0.58, -0.80, 0.42), (1.02, -0.20, 0.82), M["chassi"], 0.02))
    partes.append(caixa("tampa_bateria", (0.60, -0.78, 0.80), (1.03, -0.22, 0.84), M["aco"], 0.01))
    # em cima: chapa, boca de visita do tanque e o carretel de mangueira
    partes.append(caixa("chapa_teto", (-1.18, Y_FIM + 0.04, Z_CORPO_T), (1.18, Y_CORPO - 0.04, Z_CORPO_T + 0.02), M["aluminio"], 0.0))
    for lado in (1, -1):
        a, b = sorted((lado * 1.10, lado * 1.22))
        partes.append(caixa("guarda_teto", (a, Y_FIM + 0.04, Z_CORPO_T + 0.02), (b, Y_CORPO - 0.04, Z_CORPO_T + 0.10), M["aluminio"], 0.008))
    partes.append(cilindro("boca_visita", (-0.55, -1.20, Z_CORPO_T + 0.06), 0.26, 0.10, "Z", M["aluminio"], 20))
    partes.append(cilindro("tampa_visita", (-0.55, -1.20, Z_CORPO_T + 0.12), 0.22, 0.03, "Z", M["aco"], 20))
    partes.append(cilindro("carretel", (-0.55, -2.70, Z_CORPO_T + 0.34), 0.30, 0.80, "X", M["mangueira"], 20))
    for k in range(6):
        partes.append(cilindro("volta_mangueira", (-0.92 + 0.148 * k, -2.70, Z_CORPO_T + 0.34), 0.308, 0.035, "X", M["mangueira_sombra"], 20))
    for x in (-0.97, -0.13):
        partes.append(cilindro("disco_carretel", (x, -2.70, Z_CORPO_T + 0.34), 0.36, 0.03, "X", M["pintura"], 20))
        partes.append(caixa("pe_carretel", (x - 0.02, -2.85, Z_CORPO_T + 0.02), (x + 0.02, -2.55, Z_CORPO_T + 0.34), M["aco"], 0.0))
    # escada de alumínio na direita, de trás até perto do canhão
    zl = Z_CORPO_T + 0.26
    for x in (0.38, 0.92):
        partes.append(caixa("trilho_escada", (x - 0.025, Y_FIM + 0.10, zl - 0.06), (x + 0.025, -0.05, zl), M["aluminio"], 0.006))
    y = Y_FIM + 0.25
    while y < -0.15:
        partes.append(cilindro("degrau_escada", (0.65, y, zl - 0.03), 0.018, 0.52, "X", M["aluminio"], 8))
        y += 0.30
    for y in (Y_FIM + 0.30, -0.40):
        for x in (0.38, 0.92):
            partes.append(caixa("pe_escada", (x - 0.03, y - 0.03, Z_CORPO_T + 0.02), (x + 0.03, y + 0.03, zl - 0.06), M["aco"], 0.0))

    # ---------------------------------------------- canhão monitor
    partes.append(cilindro("base_canhao", (0, CANO_BASE[1], Z_CORPO_T + 0.15), 0.10, 0.26, "Z", M["pintura"], 16))
    partes.append(cilindro("giro_canhao", (0, CANO_BASE[1], 2.74), 0.14, 0.08, "Z", M["aco"], 16))
    partes.append(caixa("corpo_canhao", (-0.11, CANO_BASE[1] - 0.12, 2.76), (0.11, CANO_BASE[1] + 0.10, 2.96), M["latao"], 0.03))
    for lado in (1, -1):
        partes.append(cilindro("volante_canhao", (lado * 0.15, CANO_BASE[1] - 0.02, 2.86), 0.07, 0.02, "X", M["pintura"], 12))
    partes.append(tubo("cano_canhao", [CANO_BASE, BICO], 0.055, M["latao"], 10))
    bx, by, bz = BICO
    partes.append(tubo("bico_canhao", [(bx, by - 0.02, bz - 0.004), (bx, by + 0.14, bz + 0.028)], 0.042, M["cromo"], 10))
    partes.append(cilindro("pega_canhao", (0, CANO_BASE[1] - 0.20, 2.88), 0.016, 0.22, "Y", M["chassi"], 8))

    # ---------------------------------------------- traseira
    yr = Y_FIM - 0.004
    det.quad_traseiro(-0.90, 0.90, 1.05, 2.20, yr, M["painel"])
    for x in (-0.65, 0.65):
        partes.append(cilindro("saida_bomba", (x, Y_FIM - 0.07, 1.32), 0.065, 0.14, "Y", M["latao"], 12))
        partes.append(cilindro("tampa_saida", (x, Y_FIM - 0.15, 1.32), 0.075, 0.025, "Y", M["latao"], 12))
    for lado in (1, -1):
        a, b = sorted((lado * 0.95, lado * 1.22))
        partes.append(caixa("coluna_traseira", (a, Y_FIM - 0.02, Z_CORPO_B), (b, Y_FIM + 0.02, Z_CORPO_T), M["pintura"], 0.0))
        partes.append(cilindro("pega_tras", (lado * 1.05, Y_FIM - 0.07, 1.75), 0.018, 0.80, "Z", M["aluminio"], 8))
    partes.append(caixa("estribo", (-1.10, Y_FIM - 0.42, 0.62), (1.10, Y_FIM, 0.68), M["aluminio"], 0.006))
    det.quad_traseiro(-1.10, 1.10, 0.62, 0.68, Y_FIM - 0.424, M["zebrado"])
    for x in (-0.80, 0.80):
        partes.append(caixa("suporte_estribo", (x - 0.03, Y_FIM - 0.38, 0.68), (x + 0.03, Y_FIM, 0.86), M["chassi"], 0.0))
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.80, lado * 1.20))
        lan.quad_traseiro(x0, x1, 0.90, 1.03, Y_FIM - 0.024, M["lanterna"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.90, 1.03, Y_FIM - 0.024, 0.010, 0.010, M["cromo"], frente=False)
        a, b = sorted((lado * 1.222, lado * 1.232))
        partes.append(caixa("marcador", (a, Y_FIM + 0.10, 2.10), (b, Y_FIM + 0.20, 2.16), M["ambar"], 0.0))
    det.quad_traseiro(-0.20, 0.20, 0.72, 0.85, Y_FIM - 0.43, M["placa"])
    # giroflex de trás, uma luz em cada canto de cima, cruzadas com as da frente
    for lado, mat in ((1, M["gir_b"]), (-1, M["gir_a"])):
        x0, x1 = sorted((lado * 0.90, lado * 1.16))
        partes.append(caixa("luz_traseira_alta", (x0, Y_FIM - 0.05, Z_CORPO_T - 0.20), (x1, Y_FIM + 0.01, Z_CORPO_T - 0.06), mat, 0.015))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    caminhao.rodas(M, RODA_X, DUPLA, 0.26, 0.29, lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=7.4, alvo_z=1.4)
