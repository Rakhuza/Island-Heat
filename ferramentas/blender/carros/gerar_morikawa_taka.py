"""Gera o Morikawa Taka, o cupê de motor central da Morikawa.

Esportivo japonês de 2 lugares do fim dos anos 80, com o motor atrás dos
bancos e tração traseira: pequeno, baixo e em cunha. Nariz curto com faróis
escamoteáveis (sobem à noite, como no Kaizen Hayate), fenda com piscas e
neblinas no para-choque, para-brisa deitado, tomada de ar preta no flanco
atrás da porta, janelinha lateral traseira, tampa do motor com venezianas,
aba integrada na ponta, painel traseiro preto de ponta a ponta com as
lanternas, pintura em dois tons (prata em cima, grafite embaixo) e rodas de
liga em malha. Estilo PS2.

Os faróis escamoteáveis são os objetos escamoteavel_e e escamoteavel_d, com
a origem na dobradiça, iguais aos do Hayate (mesmo tamanho e inclinação de
capô), para que as peças de faróis móveis sirvam. Usa o pneu do Sabiá.
O teto T e a asa de pista são peças de estilo, na categoria aerofólio.

    blender --background --python ferramentas/blender/carros/gerar_morikawa_taka.py [-- --previa]
    (ou: python gerar_morikawa_taka.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/morikawa_taka.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import bpy, np  # noqa: E402
from gerar_kaizen_hayate import farol_escamoteavel  # noqa: E402
from gerar_morikawa_kitsune import emblema  # noqa: E402

NOME = "morikawa_taka"
COR_PINTURA = (0.70, 0.71, 0.73)    # prata
GRAFITE = (0.14, 0.145, 0.155)      # parte de baixo
RODA_X = 0.77
W = 0.86
Z_TETO = 1.19
YF = 2.06
YT = -1.90
Y_DOBRA = 1.58                      # dobradiça dos faróis escamoteáveis
ANGULO_ABERTO = 80.0                # igual ao do CarroVisual; usado na prévia


def z_capo(y):
    """Capô baixo: cai 0,1 a cada metro até o nariz, como no Hayate."""
    return 0.66 + (YF - y) * 0.1


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Lente do farol escamoteável: retangular, com dois refletores."""
    w, h = 128, 96
    img = nova_img(w, h, (0.04, 0.04, 0.045))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx > 6) & (xx < w - 6) & (yy > 14) & (yy < h - 14)
    base = 0.66 + 0.24 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & (xx % 4 == 0), :3] *= 0.86
    for cx in (38, 90):
        d = np.hypot(xx - cx, yy - 48)
        refl = lente & (d < 24)
        img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 24) * 0.25, 0, 1)
    return img


def tex_frente():
    """Fenda do para-choque: piscas e neblinas nas pontas, emblema no meio."""
    w, h = 256, 32
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for x in range(70, 186, 4):
        ret(img, x, 4, x + 2, h - 4, (0.12, 0.12, 0.13))
    for x0, cor in ((4, (0.92, 0.48, 0.06)), (26, (0.92, 0.92, 0.88)),
                    (210, (0.92, 0.92, 0.88)), (232, (0.92, 0.48, 0.06))):
        ret(img, x0, 6, x0 + 20, h - 6, cor)
    emblema(img, 128, 16, 13)
    return img


def tex_lanterna():
    """Lanterna direita no painel preto: freio largo, seta e ré por dentro."""
    w, h = 128, 40
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    ret(img, 4, 5, 26, h - 5, (0.82, 0.82, 0.80))
    ret(img, 30, 5, 52, h - 5, (0.92, 0.45, 0.05))
    ret(img, 56, 5, w - 4, h - 5, (0.72, 0.04, 0.03))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((yy % 5) == 0) & (yy > 4) & (yy < h - 4), :3] *= 0.6
    return img


def tex_painel_traseiro():
    w, h = 192, 40
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 5) == 0, :3] = (0.06, 0.06, 0.065)
    x = (w - largura_texto("MORIKAWA", 3, 2)) // 2
    texto(img, "MORIKAWA", x, 10, 3, (0.80, 0.80, 0.82), 2)
    return img


def tex_veneziana():
    w, h = 64, 64
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for y in range(2, h - 2, 6):
        ret(img, 2, y, w - 2, y + 3, (0.10, 0.10, 0.11))
    return img


def tex_tomada():
    """Tomada de ar lateral: boca preta com aletas horizontais."""
    w, h = 64, 48
    img = nova_img(w, h, (0.015, 0.015, 0.02))
    for y in range(4, h - 3, 7):
        ret(img, 3, y, w - 3, y + 3, (0.09, 0.09, 0.10))
    return img


def tex_roda():
    """Roda de liga em malha prateada (raios cruzados), com o cubo liso."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    aro = r < 0.225 / 0.325
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[aro, :3] = (0.08, 0.08, 0.085)
    malha = aro & ((np.abs(np.sin(ang * 10 + r * 7)) < 0.28) | (np.abs(np.sin(ang * 10 - r * 7)) < 0.28))
    img[malha, :3] = (0.74, 0.75, 0.77)
    img[aro & (r > 0.62), :3] = (0.84, 0.85, 0.87)
    img[r < 0.24, :3] = (0.78, 0.79, 0.81)
    img[r < 0.09, :3] = (0.65, 0.04, 0.03)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("taka_farol", tex_farol(), pasta),
        "frente": salvar_png("taka_frente", tex_frente(), pasta),
        "lanterna": salvar_png("taka_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("taka_painel_traseiro", tex_painel_traseiro(), pasta),
        "veneziana": salvar_png("taka_veneziana", tex_veneziana(), pasta),
        "tomada": salvar_png("taka_tomada", tex_tomada(), pasta),
        "placa": salvar_png("taka_placa", tex_placa("IHT-1989"), pasta),
        "modelo": salvar_png("taka_letreiro", tex_letreiro("TAKA"), pasta),
        "roda": salvar_png("taka_roda", tex_roda(), pasta),
        "pneu": salvar_png("taka_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("taka_flanco", tex_flanco("VALCORSA SPORT 195-60 R14"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.6, aspereza_pintura=0.28)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "frente": material("frente", (1, 1, 1), 0.2, 0.3, T["frente"], emissao=0.15),
        "lanterna": material("lanterna", (1, 1, 1), 0.2, 0.15, T["lanterna"], emissao=0.25),
        "painel": material("painel_traseiro", (1, 1, 1), 0.3, 0.4, T["painel"]),
        "veneziana": material("veneziana", (1, 1, 1), 0.3, 0.5, T["veneziana"]),
        "tomada": material("tomada_lateral", (1, 1, 1), 0.2, 0.6, T["tomada"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "modelo": material("letreiro_taka", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.7, 0.3, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "grafite": material("grafite", GRAFITE, 0.3, 0.45),
        "friso": material("friso_vermelho", (0.70, 0.05, 0.04), 0.2, 0.4),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.03, 0.03, 0.035), 0.0, 0.8),
        "espelho": material("espelho", (0.55, 0.58, 0.62), 1.0, 0.04),
    })

    partes = []

    def cunha(co):
        """Nariz afinado em planta e flanco que fecha no alto."""
        if co.y > 1.80:
            t = min(1.0, (co.y - 1.80) / 0.27)
            co.x *= 1.0 - 0.06 * t * t
        if co.y < -1.70:
            t = min(1.0, (-1.70 - co.y) / 0.20)
            co.x *= 1.0 - 0.02 * t * t
        if co.z > 0.58 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.045 * (co.z - 0.58) / 0.34
        return co

    # ---------------------------------------------- carroceria inferior em cunha
    zb = z_capo(0.55)
    perfil = sem_repetidos([
        (YT + 0.04, 0.30), (YT, 0.40), (YT, 0.88), (YT + 0.03, 0.91),      # traseira
        (-1.50, 0.915), (-0.95, 0.90), (0.55, zb),                       # tampa do motor e cintura
        (YF, z_capo(YF)), (YF + 0.01, 0.56), (YF, 0.40), (YF - 0.06, 0.29),  # capô e nariz
    ] + arco_caixa(EIXO_DIANT, 0.39, 0.29, pontos=15, expoente=2.3) + [(0.85, 0.24), (-0.81, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.40, 0.29, pontos=15, expoente=2.3))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.04, segmentos=3, ajuste=cunha, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine de 2 lugares
    cab = Cabine(zb, Z_TETO, W * 0.90, W * 0.72)
    pb = [(0.55, zb), (-0.25, Z_TETO)]
    vt = [(-1.45, 0.915), (-0.86, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.035))

    # Vidros: recorte preto, borracha em cada vidro, no para-brisa e no vigia.
    vid = Malha("vidros")
    cab.janela_lateral(vid, [(0.48, zb + 0.015), (-0.22, 1.165), (-0.82, 1.165), (-1.30, 0.93)],
                       M["plastico"], 0.004)
    for jan in ([(0.40, zb + 0.03), (-0.21, 1.15), (-0.62, 1.15), (-0.62, 0.92)],
                [(-0.70, 0.93), (-0.70, 1.15), (-0.80, 1.15), (-1.18, 0.945)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.008, M["vedacao"], 0.011, 0.007)
    cab.vidro_inclinado(vid, *pb, 0.04, 0.06, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.04, 0.06, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.32, 0.12, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.32, 0.12, 0.022, M["vedacao"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")
    det.quad_topo(-0.58, 0.58, -1.80, -1.50, lambda y: 0.912 - (y + 1.50) * 0.01, M["veneziana"], 0.004)
    partes.append(caixa("aba_integrada", (-0.80, -1.92, 0.90), (0.80, -1.78, 0.945), M["pintura"], 0.015))

    # ---------------------------------------------- frente: faróis escamoteáveis
    det.quad_frontal(-0.82, 0.82, 0.43, 0.52, YF + 0.012, M["frente"])
    aro_retangular(det, -0.82, 0.82, 0.43, 0.52, YF + 0.012, 0.006, 0.004, M["plastico"])
    partes.append(caixa("faixa_d", (-0.86, YF - 0.06, 0.38), (0.86, YF + 0.02, 0.42), M["grafite"], 0.01))
    partes.append(caixa("labio", (-0.84, YF - 0.12, 0.25), (0.84, YF + 0.025, 0.30), M["grafite"], 0.02))
    partes.append(caixa("suporte_placa", (-0.215, YF + 0.005, 0.30), (0.215, YF + 0.015, 0.415), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.305, 0.41, YF + 0.017, M["placa"])
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.40, lado * 0.79))
        det.quad_topo(x0, x1, Y_DOBRA - 0.005, Y_DOBRA + 0.325, z_capo, M["chassi"], 0.002)
    for nome, lado in (("escamoteavel_e", -1), ("escamoteavel_d", 1)):
        x0, x1 = sorted((lado * 0.41, lado * 0.78))
        farol_escamoteavel(nome, x0, x1, Y_DOBRA, Y_DOBRA + 0.32, z_capo, M)

    # ---------------------------------------------- traseira
    yl = YT - 0.004
    partes.append(caixa("painel_t", (-0.84, YT - 0.002, 0.60), (0.84, YT + 0.01, 0.80), M["chassi"], 0.006))
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.38, lado * 0.82))
        lan.quad_traseiro(x0, x1, 0.62, 0.78, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.38, 0.38, 0.62, 0.78, yl, M["painel"])
    det.quad_traseiro(0.58, 0.80, 0.82, 0.855, yl + 0.002, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.86, YT - 0.08, 0.26), (0.86, YT + 0.10, 0.52), M["grafite"], 0.04))
    partes.append(caixa("recesso_placa", (-0.22, YT - 0.085, 0.31), (0.22, YT - 0.06, 0.44), M["chassi"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.32, 0.43, YT - 0.087, M["placa"])
    for x in (-0.48, -0.38):
        partes.append(cilindro("escapamento", (x, YT - 0.04, 0.26), 0.03, 0.14, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais: dois tons e tomada de ar
    # juntas da porta, do capô e da tampa do motor, coladas na lataria
    lataria.friso_lateral(det, [(0.50, 0.48), (0.50, zb - 0.02)], 0.008, M["junta"], desloc=0.002, passos=30)
    lataria.friso_lateral(det, [(-0.66, 0.48), (-0.66, 0.86)], 0.008, M["junta"], desloc=0.002, passos=30)
    for x in (0.37, -0.37):                           # capô por dentro dos faróis escamoteáveis
        lataria.friso_topo(det, [(x, 0.60), (x, 2.02)], 0.008, M["junta"], passos=16)
    lataria.friso_topo(det, [(-0.37, 0.60), (0.37, 0.60)], 0.008, M["junta"], passos=6)
    for x in (0.62, -0.62):                           # tampa do motor
        lataria.friso_topo(det, [(x, -1.48), (x, -1.78)], 0.008, M["junta"], passos=4)
    # maçaneta embutida
    lataria.placa_lateral(det, -0.63, -0.51, 0.75, 0.79, M["plastico"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.62, -0.52, 0.76, 0.78, 0.006, M["plastico"], 0.005)
    # tampa do tanque, do lado direito, atrás da tomada de ar
    lataria.placa_lateral(det, -1.56, -1.44, 0.73, 0.82, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -1.553, -1.447, 0.737, 0.813, M["pintura"], 0.003, uv=False, lados=(1,))
    # dois tons: a parte de baixo em grafite e o friso vermelho, colados no flanco
    # (nas pontas, a peça continua uma capa sobre o canto, emendada no para-choque)
    lataria.placa_lateral(det, -0.82, 0.86, 0.26, 0.46, M["grafite"], 0.004, uv=False, divisoes=(12, 2))
    for y0, y1 in ((-1.92, -1.66), (1.70, 2.06)):
        partes += caixa_lados("dois_tons", W - 0.012, W + 0.012, y0, y1, 0.26, 0.46, M["grafite"], 0.01)
    lataria.friso_lateral(det, [(-0.82, 0.462), (0.86, 0.462)], 0.015, M["friso"], desloc=0.006, passos=12)
    # tomada de ar acima da caixa de roda de trás
    lataria.placa_lateral(det, -1.10, -0.72, 0.72, 0.87, M["tomada"], 0.003, divisoes=(4, 4))
    partes += caixa_lados("retrovisor", 0.78, 0.96, 0.36, 0.46, 0.84, 0.93, M["pintura"], 0.02)
    partes += caixa_lados("espelho", 0.80, 0.94, 0.356, 0.361, 0.852, 0.918, M["espelho"], 0.0)
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.58, 0.60, yc - 0.40, yc + 0.40, 0.18, 0.66, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.58, W - 0.01, yc - 0.36, yc + 0.36, 0.65, 0.68, M["chassi"], 0.0)
    for x in (-0.40, 0.05):
        partes.append(caixa("limpador", (x, 0.50, zb + 0.005), (x + 0.42, 0.53, zb + 0.025), M["plastico"], 0.004))
    partes.append(caixa("chassi", (-0.72, -1.80, 0.20), (0.72, 1.95, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"], mat_flanco=M["flanco"], lados=24)


def previa_abertos():
    """Depois da prévia normal: renderiza de novo com os faróis abertos."""
    for nome in ("escamoteavel_e", "escamoteavel_d"):
        bpy.data.objects[nome].rotation_euler = (math.radians(ANGULO_ABERTO), 0, 0)
    cena = bpy.context.scene
    cam = cena.camera
    for nome, pos in (("6_farois_abertos", (4.0, 5.0, 1.5)), ("7_farois_abertos_frente", (0.0, 7.4, 1.1))):
        cam.location = pos
        cena.render.filepath = os.path.join(PASTA_PREVIA, NOME, nome + ".png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=3.96)
    if "--previa" in sys.argv:
        previa_abertos()
