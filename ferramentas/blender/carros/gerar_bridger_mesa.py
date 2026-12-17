"""Gera o Bridger Mesa, o jipe curto da Bridger.

Utilitário americano de duas portas do começo dos anos 70, curto e
quadrado, com tração 4x4: grade reta de fendas verticais com um farol
redondo em cada ponta, para-brisa em pé com moldura, capota de lona com
janelas de plástico, meias portas, alargadores pretos nos paralamas,
para-choques de aço, estepe pendurado na traseira e pneus grandes de
cravo. Estilo PS2.

Fora do padrão de rodas: entre-eixos de 2,25 m e roda de 0,38 m (ver
comum.geometria e o grupo Rodas do .tres).

O guincho dianteiro e o rack de teto com faróis de milha são peças de
estilo (categoria aerofólio).

    blender --background --python ferramentas/blender/carros/gerar_bridger_mesa.py [-- --previa]
    (ou: python gerar_bridger_mesa.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/bridger_mesa.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=1.15, eixo_tras=-1.10, raio_roda=0.38)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "bridger_mesa"
COR_PINTURA = (0.60, 0.52, 0.30)    # cáqui do deserto
RODA_X = 0.80
LARGURA_PNEU = 0.27
W = 0.82
YF = 1.84
YT = -1.74


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol redondo selado com aro cromado, fundo transparente."""
    n = 64
    img = nova_img(n, n, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.hypot(xx - 31.5, yy - 31.5)
    img[d < 31] = (0.84, 0.85, 0.87, 1)
    lente = d < 27
    base = 0.64 + 0.26 * (1 - yy / n)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 6 == 0) | (yy % 6 == 0)), :3] *= 0.85
    refl = lente & (d < 11)
    img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 11) * 0.3, 0, 1)
    return img


def tex_grade():
    """Fendas verticais estampadas na chapa, com BRIDGER em cima."""
    w, h = 128, 64
    img = nova_img(w, h, (0.55, 0.50, 0.30))
    for i in range(9):
        x0 = 8 + i * 13
        ret(img, x0, 18, x0 + 7, h - 6, (0.04, 0.04, 0.045))
    x = (w - largura_texto("BRIDGER", 2, 2)) // 2
    texto(img, "BRIDGER", x, 3, 2, (0.86, 0.87, 0.89), 2)
    return img


def tex_lanterna():
    """Lanterna redonda pequena (freio em cima, ré embaixo), fundo transparente."""
    w, h = 40, 72
    img = nova_img(w, h, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:h, 0:w]
    for cy, cor in ((19, (0.62, 0.04, 0.04)), (53, (0.82, 0.82, 0.80))):
        d = np.hypot(xx - 19.5, yy - cy)
        img[d < 17] = (0.80, 0.80, 0.82, 1)
        img[d < 14] = (*cor, 1)
    return img


def tex_lateral():
    """Nome do modelo para o capô: MESA 4x4."""
    return tex_letreiro("MESA 4X4", escala=3, cor=(0.08, 0.08, 0.09))


def tex_roda():
    """Roda de aço branca de cinco furos com cubo cromado; pneu de cravos."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    raio_aro = 0.24 / (RAIO_RODA - 0.005)
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    cravo = (r > raio_aro + 0.04) & (np.sin(ang * 16) > 0.2)
    img[cravo, :3] = (0.10, 0.10, 0.10)
    aro = r < raio_aro
    img[aro, :3] = (0.90, 0.90, 0.88)
    img[aro & (r > raio_aro - 0.06), :3] = (0.78, 0.78, 0.76)
    for i in range(5):
        a = i * 2 * math.pi / 5
        fx, fy = c + math.cos(a) * 0.40 * c, c + math.sin(a) * 0.40 * c
        img[np.hypot(xx - fx, yy - fy) < 0.08 * c, :3] = (0.08, 0.08, 0.08)
    img[r < 0.24, :3] = (0.86, 0.87, 0.89)
    img[r < 0.12, :3] = (0.66, 0.67, 0.69)
    return img


def tex_pneu_cravo():
    """Banda de rodagem de cravos grandes, em blocos alternados."""
    w, h = 96, 32
    img = nova_img(w, h, (0.03, 0.03, 0.03))
    for i in range(8):
        x0 = i * 12
        desloc = 4 if i % 2 else 0
        ret(img, x0 + 1, 2 + desloc, x0 + 10, 13 + desloc, (0.10, 0.10, 0.10))
        ret(img, x0 + 1, 18 - desloc, x0 + 10, 29 - desloc, (0.10, 0.10, 0.10))
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("mesa_farol", tex_farol(), pasta),
        "grade": salvar_png("mesa_grade", tex_grade(), pasta),
        "lanterna": salvar_png("mesa_lanterna", tex_lanterna(), pasta),
        "modelo": salvar_png("mesa_letreiro", tex_lateral(), pasta),
        "placa": salvar_png("mesa_placa", tex_placa("IHB-1972"), pasta),
        "roda": salvar_png("mesa_roda", tex_roda(), pasta),
        "pneu": salvar_png("mesa_pneu", tex_pneu_cravo(), pasta),
        "flanco": salvar_png("mesa_flanco", tex_flanco("CAICARA CRAVO 235-75 R15"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.15, aspereza_pintura=0.45)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.3, 0.1, T["farol"], emissao=0.4, recorte=True),
        "grade": material("grade", (1, 1, 1), 0.3, 0.5, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.3, 0.15, T["lanterna"], emissao=0.25, recorte=True),
        "modelo": material("letreiro_mesa", (1, 1, 1), 0.2, 0.4, T["modelo"], recorte=True),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "roda": material("roda", (1, 1, 1), 0.5, 0.35, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "lona": material("lona", (0.10, 0.10, 0.09), 0.0, 0.85),
        "aco": material("aco", (0.30, 0.31, 0.32), 0.6, 0.45),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.16, 0.13, 0.07), 0.0, 0.9),
    })

    partes = []

    def tina(co):
        """Frente levemente mais estreita em planta e flanco reto."""
        if co.y > 1.55:
            t = min(1.0, (co.y - 1.55) / 0.29)
            co.x *= 1.0 - 0.05 * t
        return co

    # ---------------------------------------------- carroceria (tina e capô)
    perfil = sem_repetidos([
        (YT + 0.04, 0.46), (YT, 0.52), (YT, 1.08), (YT + 0.03, 1.11),
        (0.46, 1.11), (0.52, 1.14), (1.70, 1.15), (YF, 1.13), (YF, 0.56), (YF - 0.05, 0.50),
    ] + arco_caixa(EIXO_DIANT, 0.50, 0.48, pontos=15, expoente=3.6) + [(0.62, 0.42), (-0.58, 0.42)]
        + arco_caixa(EIXO_TRAS, 0.50, 0.48, pontos=15, expoente=3.6))
    tina_obj = solido_extrudado("tina", perfil, -W, W, M["pintura"],
                                chanfro=0.035, segmentos=3, ajuste=tina, tampas_retas=True)
    partes.append(tina_obj)
    lataria = Superficie(tina_obj)

    # Alargadores pretos sobre as quatro rodas.
    for yc in (EIXO_DIANT, EIXO_TRAS):
        for lado in (1, -1):
            a, b = sorted((lado * 0.76, lado * 0.93))
            partes.append(solido_extrudado("alargador", [
                (yc + 0.58, 0.50), (yc + 0.55, 0.93), (yc - 0.55, 0.93), (yc - 0.58, 0.50),
                (yc - 0.52, 0.50), (yc - 0.49, 0.88), (yc + 0.49, 0.88), (yc + 0.52, 0.50)],
                a, b, M["plastico"], 0.015, segmentos=2, tampas_retas=True))
        partes += caixa_lados("paralama_int", 0.56, 0.58, yc - 0.50, yc + 0.50, 0.30, 0.88, M["chassi"], 0.0)

    # ---------------------------------------------- capota de lona
    cab = Cabine(1.11, 1.74, 0.80, 0.76)
    partes.append(cab.solido([(0.40, 1.11), (0.38, 1.68), (0.30, 1.74), (YT + 0.12, 1.74),
                              (YT + 0.04, 1.68), (YT + 0.04, 1.11)], M["lona"], chanfro=0.05))
    vid = Malha("vidros")
    # janelas de plástico com a borda costurada (moldura preta em relevo)
    for jan in ([(0.28, 1.20), (0.28, 1.60), (-0.55, 1.60), (-0.55, 1.20)],
                [(-0.70, 1.22), (-0.70, 1.58), (-1.45, 1.58), (-1.45, 1.22)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.006)
        cabine_moldura_lateral(cab, vid, jan, 0.014, M["vedacao"], 0.010, 0.006)
    vid.quad_traseiro(-0.55, 0.55, 1.26, 1.60, YT + 0.035, M["vidro"])
    aro_retangular(vid, -0.55, 0.55, 1.26, 1.60, YT + 0.04, 0.008, 0.014, M["vedacao"], frente=False)

    # Para-brisa em pé com moldura pintada (rebate para a frente no original).
    yb, yt = 0.50, 0.42
    partes.append(caixa("moldura_pb_base", (-0.80, yb - 0.04, 1.11), (0.80, yb + 0.04, 1.17), M["pintura"], 0.01))
    partes.append(caixa("moldura_pb_topo", (-0.80, yt - 0.04, 1.62), (0.80, yt + 0.04, 1.70), M["pintura"], 0.01))
    for x in (-0.78, 0.78):
        poste = caixa("moldura_pb_lado", (x - 0.03, yt - 0.03, 1.13), (x + 0.03, yt + 0.05, 1.68), M["pintura"], 0.008)
        partes.append(poste)
    vid.face([(-0.74, yb + 0.045, 1.17), (0.74, yb + 0.045, 1.17), (0.74, yt + 0.045, 1.62),
              (-0.74, yt + 0.045, 1.62)], M["vidro"])
    for x in (-0.30, 0.20):
        partes.append(caixa("limpador", (x, yt + 0.07, 1.63), (x + 0.36, yt + 0.09, 1.65), M["plastico"], 0.003))
    partes.append(vid.objeto())

    # ---------------------------------------------- frente
    det = Malha("detalhes")
    partes.append(caixa("painel_grade", (-0.78, YF - 0.02, 0.56), (0.78, YF + 0.01, 1.10), M["pintura"], 0.01))
    det.quad_frontal(-0.40, 0.40, 0.62, 1.04, YF + 0.012, M["grade"])
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.45, lado * 0.68))
        far.quad_frontal(x0, x1, 0.80, 1.03, YF + 0.026, M["farol"], espelhar_uv=(lado < 0))
        partes.append(cilindro("aro_farol", (lado * 0.565, YF + 0.012, 0.915), 0.127, 0.024, "Y", M["pintura"], 16))
    det.quad_topo(-0.30, 0.30, 1.30, 1.55, lambda y: 1.145 + 0.005 * (y - 1.30), M["modelo"], 0.004)
    partes.append(caixa("parachoque_d", (-0.92, YF + 0.03, 0.44), (0.92, YF + 0.15, 0.58), M["aco"], 0.012))
    for x in (-0.55, 0.55):
        partes.append(caixa("gancho", (x - 0.04, YF + 0.12, 0.40), (x + 0.04, YF + 0.22, 0.46), M["chassi"], 0.008))
    partes.append(caixa("suporte_placa", (-0.215, YF + 0.15, 0.455), (0.215, YF + 0.16, 0.575), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.46, 0.57, YF + 0.162, M["placa"])

    # ---------------------------------------------- traseira e estepe
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.62, lado * 0.76))
        lan.quad_traseiro(x0, x1, 0.74, 0.99, YT - 0.004, M["lanterna"], espelhar_uv=(lado < 0))
        # aros cromados em relevo nas duas lanternas redondas, por dentro da
        # máscara das personalizadas (até y -1,750)
        for z in (0.924, 0.806):
            anel_redondo(det, (lado * 0.69, YT, z), 0.060, 0.050, 0.005, M["cromo"], eixo_y=-1)
    partes.append(caixa("parachoque_t", (-0.86, YT - 0.14, 0.44), (0.86, YT - 0.02, 0.56), M["aco"], 0.012))
    det.quad_traseiro(-0.20, 0.20, 0.60, 0.71, YT - 0.006, M["placa"])
    partes.append(caixa("suporte_estepe", (-0.05, YT - 0.10, 0.62), (0.05, YT, 1.20), M["aco"], 0.006))
    partes.append(cilindro("estepe", (0.0, YT - 0.25, 0.90), 0.36, LARGURA_PNEU, "Y", M["borracha"], 20))
    partes.append(cilindro("estepe_roda", (0.0, YT - 0.385, 0.90), 0.22, 0.02, "Y", M["pintura"], 16))
    partes.append(cilindro("escapamento", (0.50, YT - 0.06, 0.40), 0.032, 0.20, "Y", M["chassi"], 8))

    # ---------------------------------------------- laterais
    # junta da meia porta colada no flanco: atrás ela desce até o arco da roda
    lataria.friso_lateral(det, [(-0.62, 1.10), (-0.62, 0.665), (-0.57, 0.575), (0.42, 0.575), (0.42, 1.10)],
                          0.008, M["junta"], desloc=0.002, passos=24)
    # juntas do capô e repetidor âmbar no paralama, acima do alargador
    for x in (0.77, -0.77):
        lataria.friso_topo(det, [(x, 0.54), (x, 1.82)], 0.008, M["junta"], desloc=0.002, passos=30)
    lataria.friso_topo(det, [(-0.77, 0.54), (0.77, 0.54)], 0.008, M["junta"], desloc=0.002, passos=10)
    lataria.placa_lateral(det, 1.58, 1.70, 0.96, 1.00, M["ambar"], 0.003, divisoes=(3, 2))
    partes += caixa_lados("dobradica", W - 0.01, W + 0.02, 0.34, 0.40, 0.70, 0.78, M["aco"], 0.004)
    partes += caixa_lados("dobradica", W - 0.01, W + 0.02, 0.34, 0.40, 0.96, 1.04, M["aco"], 0.004)
    partes += caixa_lados("macaneta", W - 0.01, W + 0.02, -0.52, -0.40, 0.98, 1.01, M["aco"], 0.004)
    partes += caixa_lados("retrovisor", 0.80, 0.96, 0.44, 0.50, 1.36, 1.46, M["aco"], 0.01)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.815, lado * 0.945))
        det.quad_traseiro(x0, x1, 1.372, 1.448, 0.436, M["vidro"])
    partes += caixa_lados("estribo", 0.70, 0.90, -0.52, 0.56, 0.42, 0.46, M["plastico"], 0.006)
    # portinhola do tanque rente ao flanco direito (antes, uma caixa saltada)
    lataria.placa_lateral(det, -1.41, -1.27, 0.87, 0.99, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -1.403, -1.277, 0.877, 0.983, M["pintura"], 0.003, uv=False, lados=(1,))
    partes.append(cilindro("tampa_tanque", (W + 0.008, -1.34, 0.93), 0.035, 0.010, "X", M["aco"], 16))
    for x in (-0.48, 0.48):
        partes.append(caixa("trava_capo", (x - 0.04, 1.68, 1.12), (x + 0.04, 1.76, 1.17), M["aco"], 0.006))
    partes.append(caixa("chassi", (-0.62, -1.62, 0.36), (0.62, 1.70, 0.44), M["chassi"], 0.0))
    for y in (EIXO_DIANT, EIXO_TRAS):
        partes.append(cilindro("eixo_rigido", (0.0, y, RAIO_RODA), 0.06, 1.40, "X", M["chassi"], 10))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.24,
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=3.95)
