"""Gera o Tetsuyama Kame, o caminhão leve cara-chata da Tetsuyama, de guincho.

Caminhão leve japonês de cabine avançada ("cara-chata") do fim dos anos 80,
na versão de guincho de plataforma: cabine quadrada e alta sobre o eixo da
frente, para-brisa grande e reto, faróis quadrados embaixo, painel com
TETSUYAMA, para-choque preto, retrovisores de braço, rodado duplo atrás e a
plataforma amarela de chapa xadrez, com a ponta rebaixada, a cabeceira com o
guincho e a asa de reboque embaixo. Estilo PS2.

    blender --background --python ferramentas/blender/carros/gerar_tetsuyama_kame.py [-- --previa]

Saída: assets/modelos/carros/tetsuyama_kame.glb
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=1.70, eixo_tras=-1.60, raio_roda=0.38)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
from mathutils import Vector  # noqa: E402
import caminhao  # noqa: E402

NOME = "tetsuyama_kame"
COR_PINTURA = (0.90, 0.90, 0.88)    # branco
AMARELO = (0.90, 0.66, 0.08)
RODA_X = 0.80
DUPLA = 0.22
W = 1.00
Y_CAB_T = 1.05
Y_CAB_F = 2.57
Z_CAB_B = 0.62
Z_JANELA = 1.45
Z_TETO = 2.30
Y_PLAT_F = 0.90
Y_PLAT_T = -4.10
Z_PLAT = 1.12
W_PLAT = 1.08


def tex_painel():
    """Painel da frente: TETSUYAMA sobre frisos horizontais."""
    w, h = 256, 48
    img = nova_img(w, h, (0.08, 0.08, 0.09))
    for y in range(22, h - 3, 6):
        ret(img, 6, y, w - 6, y + 3, (0.30, 0.31, 0.33))
    x = (w - largura_texto("TETSUYAMA", 2, 2)) // 2
    texto(img, "TETSUYAMA", x, 4, 2, (0.88, 0.88, 0.90), 2)
    return img


def tex_farol():
    """Farol quadrado com pisca embaixo."""
    w, h = 64, 64
    img = nova_img(w, h, (0.06, 0.06, 0.07))
    ret(img, 3, 3, w - 3, 44, (0.70, 0.71, 0.73))
    ret(img, 6, 6, w - 6, 41, (0.76, 0.78, 0.82))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy < 41) & (yy > 6) & ((xx % 6 == 0) | (yy % 6 == 0)), :3] *= 0.85
    ret(img, 10, 10, 26, 22, (0.98, 0.98, 1.0))
    ret(img, 3, 48, w - 3, h - 3, (0.92, 0.42, 0.05))
    return img


def tex_chapa():
    """Chapa xadrez (antiderrapante) da plataforma."""
    n = 64
    img = nova_img(n, n, (0.46, 0.47, 0.49))
    yy, xx = np.mgrid[0:n, 0:n]
    a = ((xx + yy) % 16 < 3) & (xx % 16 < 8)
    b = ((xx - yy) % 16 < 3) & (xx % 16 >= 8)
    img[a | b, :3] = (0.66, 0.67, 0.69)
    return img


def construir():
    pasta = pasta_temporaria()
    T = {
        "painel": salvar_png("kame_painel", tex_painel(), pasta),
        "farol": salvar_png("kame_farol", tex_farol(), pasta),
        "chapa": salvar_png("kame_chapa", tex_chapa(), pasta),
        "zebrado": salvar_png("kame_zebrado", caminhao.tex_zebrado((0.05, 0.05, 0.05), AMARELO), pasta),
        "lanterna": salvar_png("kame_lanterna", caminhao.tex_lanterna(), pasta),
        "ambar": salvar_png("kame_ambar", caminhao.tex_ambar(), pasta),
        "placa": salvar_png("kame_placa", tex_placa("IHT-1987"), pasta),
        "nome": salvar_png("kame_letreiro", tex_letreiro("KAME", 4, (0.10, 0.10, 0.12)), pasta),
        "roda": salvar_png("kame_roda", caminhao.tex_roda((0.80, 0.80, 0.80), 0.24, 6), pasta),
        "pneu": salvar_png("kame_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("kame_flanco", tex_flanco("ASFALTEC CARGA 700-16"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.05, aspereza_pintura=0.45)   # sólida de frota
    M.update({
        "painel": material("painel", (1, 1, 1), 0.3, 0.4, T["painel"]),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "chapa": material("chapa", (1, 1, 1), 0.7, 0.45, T["chapa"]),
        "amarelo": material("plataforma", AMARELO, 0.2, 0.45),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, T["zebrado"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (1, 1, 1), 0.1, 0.2, T["ambar"], emissao=0.5),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_kame", (1, 1, 1), 0.4, 0.3, T["nome"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.4, 0.4, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "aco": material("aco_cinza", (0.30, 0.30, 0.32), 0.6, 0.45),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.10, 0.10, 0.10), 0.0, 0.9),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi e eixos
    partes += caixa_lados("longarina", 0.36, 0.43, -3.50, Y_CAB_F - 0.15, 0.42, 0.60, M["chassi"], 0.0)
    for y in (-3.2, -2.3, -1.0, 0.3, 2.2):
        partes.append(caixa("travessa", (-0.36, y - 0.04, 0.45), (0.36, y + 0.04, 0.57), M["chassi"], 0.0))
    partes.append(cilindro("eixo_t", (0, EIXO_TRAS, RAIO_RODA), 0.065, 2 * RODA_X - 0.2, "X", M["chassi"], 8))
    partes.append(cilindro("diferencial", (0, EIXO_TRAS, RAIO_RODA), 0.16, 0.24, "Y", M["chassi"], 12))
    partes.append(cilindro("cardan", (0, (EIXO_TRAS + 1.2) / 2, 0.42), 0.04, 1.2 - EIXO_TRAS - 0.3, "Y", M["chassi"], 8))

    # ---------------------------------------------- cabine avançada
    perfil_baixo = sem_repetidos([
        (Y_CAB_T, Z_CAB_B), (Y_CAB_T, Z_JANELA), (Y_CAB_F - 0.01, Z_JANELA), (Y_CAB_F + 0.01, 0.70), (Y_CAB_F - 0.05, Z_CAB_B),
    ] + arco_caixa(EIXO_DIANT, 0.46, Z_CAB_B, pontos=11, expoente=2.4) + [(Y_CAB_T + 0.05, Z_CAB_B)])
    cabine_baixa = solido_extrudado("cabine_baixa", perfil_baixo, -W, W, M["pintura"], chanfro=0.05, segmentos=3, tampas_retas=True)
    partes.append(cabine_baixa)
    sup_baixa = Superficie(cabine_baixa)
    cab = Cabine(Z_JANELA, Z_TETO, W, W - 0.06)
    para_brisa = [(Y_CAB_F - 0.01, Z_JANELA), (Y_CAB_F - 0.09, 2.20)]
    cab_alta = cab.solido(para_brisa + [(Y_CAB_F - 0.20, Z_TETO), (Y_CAB_T + 0.02, Z_TETO), (Y_CAB_T, Z_JANELA)],
                          M["pintura"], chanfro=0.06)
    partes.append(cab_alta)
    sup_alta = Superficie(cab_alta)
    vid = Malha("vidros")
    cab.vidro_inclinado(vid, *para_brisa, 0.04, 0.05, M["chassi"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.06, 0.07, M["vidro"], 0.008, True)
    for jan in ([(2.48, 1.50), (2.42, 2.16), (1.60, 2.16), (1.60, 1.50)],
                [(1.52, 1.62), (1.52, 2.16), (1.15, 2.16), (1.15, 1.62)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.012, M["vedacao"], 0.012, 0.007)
    # juntas da porta: atrás, entre as janelas, e embaixo, acima da roda
    sup_baixa.friso_lateral(det, [(1.56, 1.445), (1.56, 1.13), (2.50, 1.13)], 0.010, M["junta"],
                            desloc=0.002, passos=16)
    sup_alta.friso_lateral(det, [(1.56, 1.455), (1.56, 2.19)], 0.010, M["junta"], desloc=0.002, passos=10)
    cab.vidro_inclinado(vid, (Y_CAB_T, Z_JANELA), (Y_CAB_T + 0.02, Z_TETO), 0.22, 0.45, M["vidro"], 0.008, False)
    partes.append(vid.objeto())
    # Painel, faróis e nome acompanham a frente, que se inclina um pouco
    # (antes ficavam planos, soltos até 2 cm diante dela).
    def na_frente(malha, x0, x1, z0, z1, m, nx=2, nz=4):
        xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
        zs = [z0 + (z1 - z0) * j / nz for j in range(nz + 1)]
        for i in range(nx):
            for j in range(nz):
                cantos = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
                pts = []
                for x, z in cantos:
                    loc, nor, _, _ = sup_baixa.arvore.ray_cast(Vector((x, 6.0, z)), Vector((0, -1, 0)))
                    pts.append(tuple(loc + nor * 0.003))
                uvs = [((x1 - x) / (x1 - x0), (z - z0) / (z1 - z0)) for x, z in cantos]
                malha.face(pts[::-1], m, uvs[::-1])
    na_frente(det, -0.56, 0.56, 1.00, 1.30, M["painel"], nx=4)
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.62, lado * 0.92))
        na_frente(far, x0, x1, 0.92, 1.22, M["farol"])
    na_frente(det, -0.24, 0.24, 1.33, 1.42, M["nome"], nz=2)
    partes.append(caixa("parachoque_d", (-1.03, Y_CAB_F - 0.04, 0.50), (1.03, Y_CAB_F + 0.12, 0.70), M["chassi"], 0.02))
    partes.append(caixa("suporte_placa", (-0.215, Y_CAB_F + 0.115, 0.52), (0.215, Y_CAB_F + 0.125, 0.67), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.53, 0.66, Y_CAB_F + 0.128, M["placa"])
    for x in (-0.50, 0.02):
        partes.append(caixa("limpador", (x, Y_CAB_F + 0.005, 1.47), (x + 0.45, Y_CAB_F + 0.03, 1.49), M["chassi"], 0.004))
    partes += caixa_lados("macaneta", W - 0.01, W + 0.02, 1.58, 1.72, 1.38, 1.42, M["chassi"], 0.006)
    partes += caixa_lados("degrau", W - 0.15, W + 0.02, Y_CAB_T + 0.02, 1.27, 0.42, 0.47, M["aco"], 0.006)
    partes += caixa_lados("calha", cab.meia_teto - 0.01, cab.meia_teto + 0.03, Y_CAB_T + 0.05, Y_CAB_F - 0.25, 2.25, 2.28, M["chassi"], 0.004)
    for lado in (1, -1):
        xb0, xb1 = sorted((lado * (W - 0.02), lado * (W + 0.22)))
        for z in (1.62, 2.02):
            partes.append(caixa("braco_retrovisor", (xb0, 2.38, z), (xb1, 2.40, z + 0.02), M["chassi"], 0.004))
        x0, x1 = sorted((lado * (W + 0.18), lado * (W + 0.26)))
        partes.append(caixa("retrovisor", (x0, 2.35, 1.62), (x1, 2.42, 2.04), M["chassi"], 0.01))
        ex0, ex1 = sorted((lado * (W + 0.19), lado * (W + 0.25)))
        det.quad_traseiro(ex0, ex1, 1.64, 2.02, 2.346, M["cromo"])

    # ---------------------------------------------- plataforma de guincho
    partes.append(caixa("sub_chassi", (-0.45, -3.40, 0.60), (0.45, Y_PLAT_F - 0.05, Z_PLAT - 0.10), M["chassi"], 0.0))
    perfil_plat = [(Y_PLAT_F, Z_PLAT - 0.12), (Y_PLAT_F, Z_PLAT), (-3.65, Z_PLAT), (Y_PLAT_T, 0.98),
                   (Y_PLAT_T, 0.94), (-3.60, Z_PLAT - 0.12)]
    partes.append(solido_extrudado("plataforma", perfil_plat, -W_PLAT, W_PLAT, M["amarelo"], chanfro=0.015, segmentos=2, tampas_retas=True))
    det.face([(-W_PLAT + 0.04, Y_PLAT_F - 0.02, Z_PLAT + 0.004), (-W_PLAT + 0.04, -3.64, Z_PLAT + 0.004),
              (W_PLAT - 0.04, -3.64, Z_PLAT + 0.004), (W_PLAT - 0.04, Y_PLAT_F - 0.02, Z_PLAT + 0.004)][::-1],
             M["chapa"], [(0, 0), (0, 14), (6, 14), (6, 0)][::-1])
    partes += caixa_lados("trilho", W_PLAT - 0.06, W_PLAT + 0.01, -3.64, Y_PLAT_F, Z_PLAT, Z_PLAT + 0.07, M["amarelo"], 0.008)
    # Cabeceira com o guincho.
    partes += caixa_lados("coluna_cabeceira", 0.80, 0.90, Y_PLAT_F - 0.10, Y_PLAT_F, Z_PLAT, 1.95, M["amarelo"], 0.01)
    partes.append(caixa("travessa_cabeceira", (-0.90, Y_PLAT_F - 0.10, 1.85), (0.90, Y_PLAT_F, 1.95), M["amarelo"], 0.01))
    for x in np.linspace(-0.6, 0.6, 5):
        partes.append(caixa("grade_cabeceira", (x - 0.02, Y_PLAT_F - 0.08, Z_PLAT + 0.05), (x + 0.02, Y_PLAT_F - 0.02, 1.85), M["chassi"], 0.0))
    partes.append(cilindro("tambor_guincho", (0, Y_PLAT_F - 0.30, Z_PLAT + 0.16), 0.12, 0.70, "X", M["aco"], 14))
    partes += caixa_lados("flange_guincho", 0.36, 0.40, Y_PLAT_F - 0.45, Y_PLAT_F - 0.15, Z_PLAT, Z_PLAT + 0.32, M["chassi"], 0.006)
    partes.append(caixa("cabo", (-0.01, -1.50, Z_PLAT + 0.01), (0.01, Y_PLAT_F - 0.30, Z_PLAT + 0.03), M["chassi"], 0.0))
    partes.append(caixa("gancho", (-0.05, -1.58, Z_PLAT + 0.01), (0.05, -1.48, Z_PLAT + 0.08), M["aco"], 0.006))
    # Pistões de basculamento e caixas de ferramentas.
    for lado in (1, -1):
        partes.append(cilindro("pistao", (lado * 0.30, -0.30, 0.82), 0.06, 1.20, "Y", M["aco"], 10))
        a, b = sorted((lado * 0.62, lado * 1.04))
        partes.append(caixa("caixa_ferramentas", (a, -1.05, 0.56), (b, 0.40, 1.00), M["aco"], 0.01))
        xt0, xt1 = sorted((lado * 1.035, lado * 1.05))
        partes.append(caixa("trinco", (xt0, -0.40, 0.86), (xt1, -0.30, 0.92), M["cromo"], 0.004))
    # Asa de reboque, embaixo da ponta.
    partes.append(caixa("braco_asa", (-0.10, -4.00, 0.45), (0.10, -3.40, 0.58), M["chassi"], 0.008))
    partes.append(caixa("asa", (-0.70, -4.10, 0.42), (0.70, -3.98, 0.55), M["zebrado"], 0.01))
    det.quad_traseiro(-0.69, 0.69, 0.43, 0.54, -4.103, M["zebrado"])
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.66, lado * 0.98))
        partes.append(caixa("caixa_lanterna", (x0 - 0.02, -3.72, 0.66), (x1 + 0.02, -3.62, 0.82), M["chassi"], 0.008))
        lan.quad_traseiro(x0, x1, 0.68, 0.80, -3.724, M["lanterna"], espelhar_uv=(lado < 0))
    partes.append(caixa("suporte_placa_t", (-0.215, -3.72, 0.62), (0.215, -3.71, 0.77), M["chassi"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.63, 0.76, -3.724, M["placa"])
    for lado in (1, -1):
        a, b = sorted((lado * (RODA_X - DUPLA - 0.13), lado * (RODA_X + 0.13)))
        partes.append(caixa("parabarro", (a, EIXO_TRAS - 0.48, 0.10), (b, EIXO_TRAS - 0.46, 0.95), M["borracha"], 0.0))
    partes.append(cilindro("tanque", (-0.62, -2.75, 0.64), 0.18, 0.60, "Y", M["aco"], 14))
    partes.append(cilindro("tampa_tanque", (-0.81, -2.60, 0.64), 0.045, 0.025, "X", M["chassi"], 14))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    caminhao.rodas(M, RODA_X, DUPLA, 0.20, 0.24, lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=6.8)
