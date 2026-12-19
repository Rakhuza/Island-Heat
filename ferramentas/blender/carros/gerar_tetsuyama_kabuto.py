"""Gera o Tetsuyama Kabuto, o cavalo mecânico da Tetsuyama.

Cavalo mecânico cara-chata 4x2 do fim dos anos 80, no espírito dos japoneses de
estrada: cabine leito de cantos arredondados e vidros grandes e baixos, com a
janelinha de segurança no pé da porta, três luzes verdes no teto, máscara
cromada larga com quatro faróis retangulares, TETSUYAMA e o chifre do besouro
na frente, para-choque cromado alto, espelho de manobra num braço na quina da
frente, armação de aço com luzes atrás da cabine, escape vertical do V8
aspirado, grades laterais de tubo, luzes âmbar ao longo do chassi e para-lamas
de inox. Rodado duplo atrás (só visual). Estilo PS2.

    blender --background --python ferramentas/blender/carros/gerar_tetsuyama_kabuto.py [-- --previa]

Saída: assets/modelos/carros/tetsuyama_kabuto.glb
"""

import math
import os
import sys
from functools import partial

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=1.60, eixo_tras=-1.55, raio_roda=0.53)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import caminhao  # noqa: E402

cilindro = partial(comum.cilindro, suave=True)   # tudo o que é redondo, sem facetas

NOME = "tetsuyama_kabuto"
COR_PINTURA = (0.76, 0.40, 0.018)   # amarelo-ouro
RODA_X = 1.00
DUPLA = 0.30
W = 1.20
Y_FRENTE = 2.98
Y_TRAS = 0.98
Z_BASE = 0.92
Z_CINT = 1.86
Z_TETO = 2.92
Y_FIM = -2.22
Y_QUINTA = -1.10
Z_QUINTA = 1.28
CROMO_TEX = (0.82, 0.83, 0.85)


def tex_mascara():
    """Máscara larga entre os faróis: frisos cromados finos sobre preto."""
    w, h = 256, 64
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for y in range(5, h - 3, 10):
        ret(img, 0, y, w, y + 4, (0.62, 0.63, 0.65))
        ret(img, 0, y, w, y + 2, (0.90, 0.91, 0.93))
    return img


def tex_emblema():
    """O chifre do besouro-rinoceronte, prateado num círculo preto."""
    n = 64
    img = nova_img(n, n, (0.0, 0.0, 0.0))
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.hypot(xx - 31.5, yy - 31.5)
    img[..., 3] = (d < 30).astype(img.dtype)
    img[d < 30, :3] = CROMO_TEX
    img[d < 26, :3] = (0.03, 0.03, 0.035)
    ret(img, 29, 24, 35, 50, CROMO_TEX)
    ret(img, 20, 46, 44, 51, CROMO_TEX)
    for lado in (-1, 1):
        for k in range(14):
            x, y = 31.5 + lado * k * 0.95, 26 - k * 0.95
            img[np.hypot(xx - x, yy - y) < 3.0, :3] = CROMO_TEX
    return img


def tex_farol():
    """Dois faróis retangulares lado a lado."""
    w, h = 112, 48
    img = nova_img(w, h, (0.05, 0.05, 0.055))
    yy, xx = np.mgrid[0:h, 0:w]
    for x0 in (3, 58):
        ret(img, x0, 4, x0 + 51, h - 4, (0.74, 0.76, 0.80))
        sel = (xx >= x0) & (xx < x0 + 51) & (yy > 4) & (yy < h - 4) & ((xx % 6 == 0) | (yy % 12 == 0))
        img[sel, :3] *= 0.84
        ret(img, x0 + 7, 9, x0 + 20, 20, (0.98, 0.98, 1.0))
    return img


def tex_faixas():
    """Faixa branca com um filete vermelho embaixo."""
    img = nova_img(16, 48, (0.90, 0.89, 0.85))
    ret(img, 0, 30, 16, 36, COR_PINTURA)
    ret(img, 0, 36, 16, 48, (0.62, 0.04, 0.03))
    return img


def construir():
    pasta = pasta_temporaria()
    T = {
        "mascara": salvar_png("kabuto_mascara", tex_mascara(), pasta),
        "emblema": salvar_png("kabuto_emblema", tex_emblema(), pasta),
        "farol": salvar_png("kabuto_farol", tex_farol(), pasta),
        "faixas": salvar_png("kabuto_faixas", tex_faixas(), pasta),
        "lanterna": salvar_png("kabuto_lanterna", caminhao.tex_lanterna(), pasta),
        "ambar": salvar_png("kabuto_ambar", caminhao.tex_ambar(), pasta),
        "placa": salvar_png("kabuto_placa", tex_placa("IHT-1989"), pasta),
        "marca": salvar_png("kabuto_marca", tex_letreiro("TETSUYAMA", 5, (0.07, 0.07, 0.08)), pasta),
        "nome": salvar_png("kabuto_letreiro", tex_letreiro("KABUTO V8", 4, (0.07, 0.07, 0.08)), pasta),
        "roda": salvar_png("kabuto_roda", caminhao.tex_roda((0.86, 0.86, 0.84), 0.31, 8, fina=True), pasta),
        "pneu": salvar_png("kabuto_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("kabuto_flanco", tex_flanco("ASFALTEC CARGA 1000-20"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.08, aspereza_pintura=0.34)   # sólida de frota
    M.update({
        "mascara": material("mascara", (1, 1, 1), 0.7, 0.3, T["mascara"]),
        "emblema": material("emblema", (1, 1, 1), 0.7, 0.3, T["emblema"], recorte=True),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "faixas": material("faixas", (1, 1, 1), 0.05, 0.4, T["faixas"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (1, 1, 1), 0.1, 0.2, T["ambar"], emissao=0.5),
        "verde": material("luz_verde", (0.05, 0.62, 0.20), 0.1, 0.2, emissao=0.6),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "marca": material("letreiro_marca", (1, 1, 1), 0.3, 0.4, T["marca"], recorte=True),
        "nome": material("letreiro_kabuto", (1, 1, 1), 0.3, 0.4, T["nome"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.4, 0.35, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "aco": material("aco_cinza", (0.30, 0.30, 0.32), 0.6, 0.45),
        "inox": material("inox", (0.70, 0.71, 0.73), 0.9, 0.25),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "ar_vermelho": material("mangueira_vermelha", (0.60, 0.03, 0.03), 0.0, 0.5),
        "ar_azul": material("mangueira_azul", (0.03, 0.08, 0.55), 0.0, 0.5),
        "junta": material("junta", (0.22, 0.11, 0.006), 0.0, 0.9),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi e eixos
    partes += caixa_lados("longarina", 0.40, 0.48, Y_FIM + 0.05, Y_FRENTE - 0.25, 0.76, 1.04, M["chassi"], 0.0)
    for y in (-2.05, -1.0, 0.1, 1.1, 2.5):
        partes.append(caixa("travessa", (-0.40, y - 0.05, 0.80), (0.40, y + 0.05, 1.00), M["chassi"], 0.0))
    partes.append(cilindro("eixo_t", (0, EIXO_TRAS, RAIO_RODA), 0.09, 2 * RODA_X - 0.25, "X", M["chassi"], 8))
    partes.append(cilindro("diferencial", (0, EIXO_TRAS, RAIO_RODA), 0.26, 0.34, "Y", M["chassi"], 12))
    partes.append(cilindro("cardan", (0, (EIXO_TRAS + 1.1) / 2, 0.68), 0.06, 1.1 - EIXO_TRAS, "Y", M["chassi"], 8))
    partes.append(cilindro("eixo_d", (0, EIXO_DIANT, RAIO_RODA - 0.04), 0.07, 2 * RODA_X - 0.25, "X", M["chassi"], 8))

    # ---------------------------------------------- cabine de baixo
    perfil = sem_repetidos([
        (Y_TRAS, Z_BASE), (Y_TRAS, Z_CINT), (Y_FRENTE - 0.05, Z_CINT), (Y_FRENTE, 1.45), (Y_FRENTE, Z_BASE),
    ] + [p for p in arco_caixa(EIXO_DIANT, 0.68, Z_BASE, pontos=17, expoente=2.2)
         if p[0] > Y_TRAS + 0.04])   # o arco passaria da traseira da cabine
    baixa = solido_extrudado("cabine_baixa", perfil, -W, W, M["pintura"], chanfro=0.085, segmentos=3, tampas_retas=True)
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

    na_frente(det, -0.48, 0.48, 1.50, 1.66, M["marca"], desloc=0.007)
    na_frente(det, -1.05, -0.78, 1.47, 1.74, M["emblema"], desloc=0.007)
    # friso de inox na beirada da caixa de roda
    fora = [q for q in arco_caixa(EIXO_DIANT, 0.712, Z_BASE + 0.004, pontos=17, expoente=2.2) if q[0] > Y_TRAS + 0.01]
    dentro = [q for q in arco_caixa(EIXO_DIANT, 0.676, Z_BASE + 0.004, pontos=17, expoente=2.2) if q[0] > Y_TRAS + 0.01]
    for lado in (1, -1):
        a, b = sorted((lado * (W - 0.05), lado * (W + 0.010)))
        partes.append(solido_extrudado("friso_roda", sem_repetidos(fora + dentro[::-1]), a, b, M["inox"], chanfro=0.0))
    # máscara cromada com os quatro faróis
    y_m = Y_FRENTE + 0.035
    partes.append(caixa("mascara", (-1.13, Y_FRENTE - 0.03, 1.02), (1.13, y_m, 1.36), M["cromo"], 0.032))
    for k in range(5):
        z = 1.088 + 0.047 * k
        partes.append(caixa("barra_mascara", (-0.495, y_m - 0.005, z), (0.495, y_m + 0.016, z + 0.018), M["cromo"], 0.0))
    det.quad_frontal(-0.50, 0.50, 1.07, 1.31, y_m + 0.003, M["mascara"])
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.56, lado * 1.06))
        far.quad_frontal(x0, x1, 1.08, 1.30, y_m + 0.003, M["farol"])
        aro_retangular(det, x0, x1, 1.08, 1.30, y_m, 0.012, 0.012, M["chassi"])
        # pisca na quina
        partes += sup_baixa.peca_lateral("aro_pisca", 2.755, 2.875, 1.11, 1.29, 0.012, M["cromo"], 0.004, lados=(lado,))
        partes += sup_baixa.peca_lateral("pisca", 2.770, 2.860, 1.125, 1.275, 0.026, M["ambar"], 0.010, lados=(lado,))

    # ---------------------------------------------- para-choque cromado
    y_pc = Y_FRENTE + 0.12
    partes.append(solido_extrudado("parachoque_d", [(Y_FRENTE - 0.28, 0.42), (Y_FRENTE + 0.07, 0.42), (y_pc, 0.48), (y_pc, 0.84),
                                   (Y_FRENTE + 0.07, 0.93), (Y_FRENTE - 0.28, 0.93)], -1.22, 1.22, M["cromo"],
                                   chanfro=0.055, segmentos=3, tampas_retas=True))
    partes.append(caixa("borracha_parachoque", (-1.08, y_pc - 0.01, 0.755), (1.08, y_pc + 0.012, 0.795), M["borracha"], 0.004))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.62, lado * 1.02))
        det.quad_frontal(x0, x1, 0.60, 0.69, y_pc + 0.003, M["ambar"])
        aro_retangular(det, x0, x1, 0.60, 0.69, y_pc, 0.010, 0.010, M["chassi"])
        partes.append(cilindro("gancho", (lado * 0.40, y_pc + 0.004, 0.64), 0.040, 0.03, "Y", M["chassi"], 14))
        # bloco do degrau, entre o para-choque e a roda
        a, b = sorted((lado * 0.82, lado * 1.17))
        partes.append(caixa("degrau_bloco", (a, EIXO_DIANT + 0.68, 0.46), (b, Y_FRENTE - 0.26, 0.93), M["chassi"], 0.01))
        a, b = sorted((lado * 1.00, lado * 1.20))
        for z in (0.48, 0.72):
            partes.append(caixa("degrau", (a, EIXO_DIANT + 0.71, z), (b, Y_FRENTE - 0.30, z + 0.035), M["inox"], 0.0))
        a, b = sorted((lado * 0.82, lado * 1.16))
        partes.append(caixa("parabarro_d", (a, EIXO_DIANT - 0.70, 0.32), (b, EIXO_DIANT - 0.67, 0.96), M["borracha"], 0.0))
    partes.append(caixa("suporte_placa", (-0.215, y_pc - 0.01, 0.57), (0.215, y_pc + 0.006, 0.72), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.58, 0.71, y_pc + 0.009, M["placa"])

    # ---------------------------------------------- cabine de cima
    cab = Cabine(Z_CINT, Z_TETO, W - 0.01, W - 0.11)
    para_brisa = [(Y_FRENTE - 0.05, Z_CINT), (Y_FRENTE - 0.21, 2.68)]
    alta = cab.solido(para_brisa + [(Y_FRENTE - 0.255, 2.765), (Y_FRENTE - 0.33, 2.845), (Y_FRENTE - 0.43, 2.90), (Y_FRENTE - 0.56, Z_TETO), (Y_TRAS + 0.06, Z_TETO), (Y_TRAS, Z_CINT)],
                      M["pintura"], chanfro=0.09)
    partes.append(alta)
    sup_alta = Superficie(alta)
    vid = Malha("vidros")
    cab.vidro_inclinado(vid, *para_brisa, 0.05, 0.05, M["chassi"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.08, 0.07, M["vidro"], 0.008, True)
    # a janela da porta desce para a frente, como nos japoneses
    janela = [(2.80, 1.93), (2.66, 2.62), (1.95, 2.62), (1.95, 2.02), (2.30, 2.02), (2.44, 1.93)]
    cab.janela_lateral(vid, janela, M["vidro"], 0.007)
    cabine_moldura_lateral(cab, vid, janela, 0.016, M["vedacao"], 0.012, 0.007)
    cab.janela_lateral(vid, [(1.56, 2.12), (1.56, 2.50), (1.22, 2.50), (1.22, 2.12)], M["vidro"], 0.007)
    cabine_moldura_lateral(cab, vid, [(1.56, 2.12), (1.56, 2.50), (1.22, 2.50), (1.22, 2.12)], 0.016, M["cromo"], 0.012, 0.007)
    partes.append(vid.objeto())
    # cinta cromada: cobre o vão entre as duas metades, em volta da cabine
    partes += caixa_lados("cinta_cabine", W - 0.05, W + 0.004, Y_TRAS + 0.07, Y_FRENTE - 0.13, Z_CINT - 0.024, Z_CINT + 0.024, M["cromo"], 0.006)
    partes.append(caixa("cinta_cabine_t", (-W + 0.07, Y_TRAS - 0.004, Z_CINT - 0.024), (W - 0.07, Y_TRAS + 0.06, Z_CINT + 0.024), M["cromo"], 0.006))
    partes.append(caixa("cinta_cabine_f", (-W + 0.09, Y_FRENTE - 0.12, Z_CINT - 0.024), (W - 0.09, Y_FRENTE - 0.042, Z_CINT + 0.024), M["vedacao"], 0.006))
    # calha de chuva sobre a porta
    partes += sup_alta.peca_lateral("calha", 1.92, 2.66, 2.645, 2.672, 0.030, M["plastico"], 0.004)
    # janelinha de segurança no pé da porta
    sup_baixa.placa_lateral(det, 2.32, 2.66, 1.40, 1.66, M["cromo"], desloc=0.002, divisoes=(1, 1))
    sup_baixa.placa_lateral(det, 2.337, 2.643, 1.417, 1.643, M["vidro"], desloc=0.005, divisoes=(1, 1))
    # porta
    sup_baixa.friso_lateral(det, [(1.88, 1.77), (1.88, 1.25), (2.32, 1.02), (2.88, 1.02), (2.88, 1.77)],
                            0.010, M["junta"], desloc=0.003, passos=5)
    sup_alta.friso_lateral(det, [(1.88, 1.97), (1.88, 2.70), (2.60, 2.70)], 0.010, M["junta"], desloc=0.002, passos=4)
    sup_baixa.placa_lateral(det, Y_TRAS + 0.095, 2.70, 1.26, 1.38, M["faixas"], desloc=0.0012, divisoes=(2, 1))
    sup_baixa.placa_lateral(det, 1.08, 1.72, 1.52, 1.615, M["nome"], desloc=0.004, divisoes=(2, 1), legivel=True)
    partes += sup_baixa.peca_lateral("macaneta", 1.95, 2.15, 1.70, 1.745, 0.026, M["cromo"], 0.008)
    partes += sup_baixa.peca_lateral("pega_mao", 1.79, 1.82, 1.20, 1.74, 0.030, M["inox"], 0.004)
    # venezianas do leito
    for k in range(5):
        partes += sup_alta.peca_lateral("veneziana", 1.66, 1.82, 2.14 + k * 0.075, 2.175 + k * 0.075, 0.008, M["chassi"], 0.0)

    # ---------------------------------------------- teto: três luzes verdes, pala e defletor de chuva
    for x in (-0.62, 0.0, 0.62):
        y, z = Y_FRENTE - 0.44, Z_TETO
        partes.append(solido_extrudado("base_luz_verde", [(y - 0.09, z - 0.03), (y - 0.09, z + 0.018), (y + 0.075, z + 0.018), (y + 0.095, z - 0.055), (y + 0.06, z - 0.07)],
                                       x - 0.105, x + 0.105, M["cromo"], chanfro=0.0))
        partes.append(solido_extrudado("luz_verde", [(y - 0.075, z + 0.014), (y - 0.055, z + 0.070), (y - 0.010, z + 0.088), (y + 0.040, z + 0.066), (y + 0.066, z + 0.014)],
                                       x - 0.085, x + 0.085, M["verde"], chanfro=0.014, segmentos=1))
    pala = [(Y_FRENTE - 0.27, 2.675), (Y_FRENTE - 0.27, 2.712), (Y_FRENTE - 0.11, 2.705), (Y_FRENTE + 0.00, 2.662), (Y_FRENTE + 0.045, 2.598), (Y_FRENTE + 0.030, 2.590), (Y_FRENTE - 0.015, 2.642), (Y_FRENTE - 0.12, 2.675)]
    partes.append(solido_extrudado("pala", pala, -1.02, 1.02, M["cromo"], chanfro=0.0))
    for lado in (1, -1):
        a, b = sorted((lado * 1.012, lado * 1.028))
        partes.append(solido_extrudado("aba_pala", [(Y_FRENTE - 0.27, 2.712), (Y_FRENTE + 0.00, 2.662), (Y_FRENTE + 0.045, 2.598), (Y_FRENTE + 0.015, 2.572), (Y_FRENTE - 0.25, 2.572)], a, b, M["cromo"], chanfro=0.0))
    for x in (-0.98, -0.30, 0.38):
        partes.append(caixa("limpador", (x, Y_FRENTE - 0.045, Z_CINT + 0.05), (x + 0.58, Y_FRENTE - 0.018, Z_CINT + 0.07), M["chassi"], 0.0))
    # ---------------------------------------------- espelhos: laterais de braço e o de manobra, na quina
    for lado in (1, -1):
        a, b = sorted((lado * (W - 0.06), lado * (W + 0.22)))
        for z in (2.02, 2.58):
            partes.append(caixa("braco_retrovisor", (a, 2.80, z), (b, 2.825, z + 0.025), M["cromo"], 0.0))
        a, b = sorted((lado * (W + 0.12), lado * (W + 0.32)))
        partes.append(caixa("retrovisor", (a, 2.76, 2.00), (b, 2.84, 2.60), M["cromo"], 0.030))
        a, b = sorted((lado * (W + 0.153), lado * (W + 0.287)))
        det.quad_traseiro(a, b, 2.035, 2.565, 2.756, M["vidro"])
    # espelho de manobra num tubo curvo, com a lente virada para a cabine
    partes.append(tubo("braco_manobra", [(1.012, Y_FRENTE - 0.10, 1.80), (1.012, Y_FRENTE + 0.12, 1.80), (1.012, Y_FRENTE + 0.21, 1.83), (1.012, Y_FRENTE + 0.245, 1.92), (1.012, Y_FRENTE + 0.25, 2.14)], 0.014, M["plastico"], 8))
    partes.append(cilindro("espelho_manobra", (1.012, Y_FRENTE + 0.215, 2.14), 0.12, 0.045, "Y", M["plastico"], 20))
    partes.append(cilindro("costas_manobra", (1.012, Y_FRENTE + 0.243, 2.14), 0.085, 0.02, "Y", M["plastico"], 20))
    partes.append(cilindro("lente_manobra", (1.012, Y_FRENTE + 0.190, 2.14), 0.105, 0.008, "Y", M["cromo"], 20))

    # ---------------------------------------------- armação de aço com luzes, atrás da cabine
    y_a = 0.84
    for x in (-1.02, -0.36, 0.36, 1.02):
        partes.append(cilindro("coluna_armacao", (x, y_a, 1.87), 0.034, 1.66, "Z", M["inox"], 12))
    for z in (1.72, 2.70):
        partes.append(cilindro("travessa_armacao", (0, y_a, z), 0.042, 2.16, "X", M["inox"], 12))
        for x in (-1.085, 1.085):
            partes.append(cilindro("tampa_travessa", (x, y_a, z), 0.047, 0.02, "X", M["plastico"], 12))
    # chapa furada entre as colunas do meio
    for k in range(6):
        partes.append(caixa("ripa_armacao", (-0.35, y_a - 0.008, 1.90 + 0.125 * k), (0.35, y_a + 0.008, 1.95 + 0.125 * k), M["inox"], 0.0))
    for x in (-0.80, -0.40, 0.0, 0.40, 0.80):
        partes.append(cilindro("luz_armacao", (x, y_a - 0.045, 2.70), 0.032, 0.03, "Y", M["ambar"], 12))
    # escape vertical do V8, com protetor furado
    partes.append(cilindro("escape", (0.70, 0.66, 1.95), 0.065, 1.85, "Z", M["aco"], 16))
    partes.append(cilindro("protetor_escape", (0.70, 0.66, 1.95), 0.105, 1.00, "Z", M["inox"], 20))
    for k in range(6):
        partes.append(caixa("fenda_escape", (0.672, 0.552, 1.53 + 0.15 * k), (0.728, 0.562, 1.61 + 0.15 * k), M["vedacao"], 0.0))
    for z in (1.46, 2.44):
        partes.append(cilindro("cinta_escape", (0.70, 0.66, z), 0.111, 0.03, "Z", M["aco"], 20))
    partes.append(tubo("ponta_escape", [(0.70, 0.66, 2.86), (0.70, 0.66, 2.91), (0.70, 0.645, 2.965), (0.70, 0.61, 3.015), (0.70, 0.555, 3.05), (0.70, 0.51, 3.06)], 0.070, M["inox"], 14))
    # tomada de ar com chapéu
    partes.append(cilindro("tomada_ar", (-0.70, 0.66, 1.95), 0.085, 1.85, "Z", M["plastico"], 16))
    partes.append(cilindro("gola_ar", (-0.70, 0.66, 2.83), 0.125, 0.05, "Z", M["vedacao"], 20))
    partes.append(cilindro("chapeu_ar", (-0.70, 0.66, 2.89), 0.165, 0.08, "Z", M["inox"], 20))
    partes.append(cilindro("domo_ar", (-0.70, 0.66, 2.94), 0.115, 0.03, "Z", M["inox"], 20))
    # mangueiras de ar em espiral, penduradas da travessa
    for x, cor in ((-0.17, "ar_vermelho"), (0.0, "chassi"), (0.17, "ar_azul")):
        partes.append(cilindro("engate_ar", (x, 0.755, 1.685), 0.026, 0.07, "Z", M["aco"], 10))
        partes.append(caixa("suporte_ar", (x - 0.015, 0.75, 1.70), (x + 0.015, y_a, 1.73), M["aco"], 0.0))
        partes.append(caminhao.mola_de_ar("mangueira", x, 0.755, 1.26, 1.655, M[cor], raio=0.055, voltas=5))
        partes.append(tubo("ponta_mangueira", [(x + 0.055, 0.755, 1.27), (x + 0.02, 0.72, 1.18), (x, 0.69, 1.06)], 0.013, M[cor], 5))
    partes.append(caixa("passarela", (-0.60, -0.55, 1.04), (0.60, 0.60, 1.07), M["inox"], 0.004))
    for k in range(6):
        partes.append(caixa("friso_passarela", (-0.56, -0.46 + 0.18 * k, 1.068), (0.56, -0.43 + 0.18 * k, 1.078), M["aco"], 0.0))

    # ---------------------------------------------- tanque, ar e grades laterais de tubo
    partes.append(cilindro("tanque", (0.84, 0.10, 0.74), 0.27, 1.20, "Y", M["inox"], 24))
    for y in (-0.51, 0.71):
        partes.append(cilindro("fundo_tanque", (0.84, y, 0.74), 0.245, 0.03, "Y", M["inox"], 24))
    for y in (-0.28, 0.46):
        partes.append(cilindro("cinta_tanque", (0.84, y, 0.74), 0.277, 0.045, "Y", M["chassi"], 24))
    partes.append(cilindro("tampa_tanque", (0.90, 0.20, 1.015), 0.05, 0.05, "Z", M["chassi"], 16))
    partes.append(caixa("caixa_baterias", (-1.10, 0.30, 0.50), (-0.56, 0.84, 0.98), M["chassi"], 0.02))
    for x in (-0.72, -0.98):
        partes.append(cilindro("tanque_ar", (x, -0.10, 0.82), 0.115, 0.66, "Y", M["aco"], 18))
        for y in (-0.30, 0.10):
            partes.append(cilindro("cinta_ar", (x, y, 0.82), 0.120, 0.03, "Y", M["chassi"], 18))
    for lado in (1, -1):
        x = lado * 1.165
        for z in (0.46, 0.62, 0.78):
            partes.append(cilindro("grade_lateral", (x, 0.06, z), 0.022, 1.56, "Y", M["inox"], 10))
        for y in (-0.60, 0.06, 0.72):
            a, b = sorted((x - 0.015, x + 0.015))
            partes.append(caixa("pe_grade", (a, y - 0.02, 0.44), (b, y + 0.02, 1.00), M["inox"], 0.0))
        for y in (-0.48, -0.12, 0.24, 0.60):
            partes.append(cilindro("luz_lateral", (x + lado * 0.012, y, 0.93), 0.034, 0.035, "X", M["ambar"], 14))
        a, b = sorted((lado * 1.145, lado * 1.170))
        partes.append(caixa("regua_luzes", (a, -0.70, 0.89), (b, 0.82, 0.97), M["inox"], 0.0))

    # ---------------------------------------------- quinta roda
    partes.append(caixa("base_quinta", (-0.46, Y_QUINTA - 0.38, 1.04), (0.46, Y_QUINTA + 0.38, Z_QUINTA - 0.06), M["chassi"], 0.01))
    partes += caminhao.quinta_roda(M, det, Y_QUINTA, Z_QUINTA, 0.38)

    # ---------------------------------------------- para-lamas de inox e traseira
    def arco(r0, r1, g0, g1, n=9):
        return [(EIXO_TRAS + r0 * math.cos(t), RAIO_RODA + r1 * math.sin(t)) for t in np.linspace(math.radians(g0), math.radians(g1), n)]
    for lado in (1, -1):
        a, b = sorted((lado * (RODA_X - DUPLA - 0.17), lado * (RODA_X + 0.18)))
        for g0, g1 in ((20, 72), (108, 165)):
            partes.append(solido_extrudado("paralama_t", arco(0.66, 0.65, g0, g1) + arco(0.64, 0.63, g1, g0), a, b, M["inox"], chanfro=0.0))
            # beirada virada, do lado de fora
            a2, b2 = sorted((lado * (RODA_X + 0.160), lado * (RODA_X + 0.186)))
            partes.append(solido_extrudado("aba_paralama", arco(0.685, 0.675, g0, g1) + arco(0.64, 0.63, g1, g0), a2, b2, M["inox"], chanfro=0.0))
        partes.append(caixa("parabarro", (a, EIXO_TRAS - 0.635, 0.18), (b, EIXO_TRAS - 0.615, 0.70), M["borracha"], 0.0))
        partes.append(caixa("friso_parabarro", (a, EIXO_TRAS - 0.642, 0.18), (b, EIXO_TRAS - 0.610, 0.235), M["inox"], 0.0))
    partes.append(caixa("barra_luzes", (-1.12, Y_FIM, 0.70), (1.12, Y_FIM + 0.06, 0.94), M["inox"], 0.018))
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.62, lado * 1.06))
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
    executar(NOME, construir, comprimento=6.2, alvo_z=1.35)
