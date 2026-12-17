"""Gera o Brava Onça, o esportivo de luxo da Brava.

Fora-de-série brasileiro do meio dos anos 80, sobre mecânica de sedã
grande com seis cilindros na frente: cupê de duas portas em cunha, capô
comprido com bossa, faróis escamoteáveis (sobem à noite, como no Kaizen
Hayate), grade preta larga com o emblema dourado, para-choques na cor do
carro com friso de borracha e faróis de neblina, teto solar de vidro
fumê, filete dourado na lateral, lanternas largas com BRAVA dourado entre
elas, escape duplo e rodas douradas de aletas. O carro do novo-rico dos
anos 80. Estilo PS2.

Os faróis escamoteáveis são os objetos escamoteavel_e e escamoteavel_d,
com a origem na dobradiça, iguais aos do Hayate (mesmo comprimento e
inclinação de capô), para que as peças de faróis móveis sirvam.

A persiana traseira e o kit turbo são peças de estilo (categoria
aerofólio). Usa o pneu do Sabiá.

    blender --background --python ferramentas/blender/carros/gerar_brava_onca.py [-- --previa]
    (ou: python gerar_brava_onca.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/brava_onca.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import bpy, np  # noqa: E402
from mathutils import Vector  # noqa: E402
from gerar_kaizen_hayate import farol_escamoteavel  # noqa: E402

NOME = "brava_onca"
COR_PINTURA = (0.07, 0.07, 0.08)    # preto
DOURADO = (0.85, 0.66, 0.22)
RODA_X = 0.78
W = 0.88
Z_TETO = 1.18
YF = 2.25
YT = -2.15
ANGULO_ABERTO = 80.0                # igual ao do CarroVisual; usado na prévia


def z_capo(y):
    """Capô em cunha: cai 0,1 a cada metro até o nariz, como no Hayate."""
    return 0.66 + (YF - y) * 0.1


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Lente do farol escamoteável: retangular com dois refletores."""
    w, h = 128, 96
    img = nova_img(w, h, (0.04, 0.04, 0.045))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx > 6) & (xx < w - 6) & (yy > 16) & (yy < h - 16)
    base = 0.66 + 0.24 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & (xx % 4 == 0), :3] *= 0.86
    for cx in (36, 92):
        d = np.hypot(xx - cx, yy - 48)
        refl = lente & (d < 20)
        img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 20) * 0.25, 0, 1)
    return img


def tex_grade():
    """Grade preta larga, filetes horizontais, piscas nas pontas e o emblema dourado."""
    w, h = 256, 32
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for y in range(3, h - 2, 5):
        ret(img, 36, y, w - 36, y + 2, (0.10, 0.10, 0.11))
    for x0 in (4, w - 32):
        ret(img, x0, 6, x0 + 28, h - 6, (0.88, 0.50, 0.08))
    yy, xx = np.mgrid[0:h, 0:w]
    escudo = (np.abs(xx - 127.5) < 10) & (yy > 3) & (yy - 20 < 9 - np.abs(xx - 127.5))
    img[escudo] = (*DOURADO, 1)
    img[escudo & (np.hypot(xx - 127.5, yy - 15) < 5)] = (0.10, 0.08, 0.04, 1)
    return img


def tex_lanterna():
    """Lanterna direita larga com filete dourado; ré por dentro, freio e seta."""
    w, h = 192, 48
    img = nova_img(w, h, (0.05, 0.02, 0.02))
    ret(img, 4, 6, 44, h - 6, (0.80, 0.80, 0.78))
    ret(img, 48, 6, 150, h - 6, (0.62, 0.04, 0.04))
    ret(img, 154, 6, w - 4, h - 6, (0.80, 0.42, 0.06))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(xx % 6 == 0) & (yy > 6) & (yy < h - 6), :3] *= 0.7
    ret(img, 0, 0, w, 3, DOURADO)
    ret(img, 0, h - 3, w, h, DOURADO)
    return img


def tex_painel_traseiro():
    w, h = 128, 48
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    ret(img, 0, 0, w, 3, DOURADO)
    ret(img, 0, h - 3, w, h, DOURADO)
    x = (w - largura_texto("BRAVA", 3, 2)) // 2
    texto(img, "BRAVA", x, 16, 3, DOURADO, 2)
    return img


def tex_letreiro_onca():
    """ONÇA 4.1 em letras douradas; a cedilha é desenhada sob o C."""
    es = 4
    img = tex_letreiro("ONCA 4.1", es, DOURADO)
    x = es + 2 * 6 * es
    ret(img, x + 2 * es, 8 * es, x + 3 * es, 9 * es, DOURADO)
    return img


def tex_roda():
    """Roda dourada de aletas curvas (turbina), aba polida e centro preto."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    aro = r < 0.225 / 0.325
    img[aro, :3] = (0.12, 0.10, 0.06)
    aleta = aro & (r > 0.18) & (np.sin(14 * ang + r * 7) > -0.2)
    img[aleta, :3] = DOURADO
    img[aro & (r > 0.62), :3] = (0.90, 0.88, 0.80)
    img[r < 0.18, :3] = DOURADO
    img[r < 0.10, :3] = (0.06, 0.06, 0.06)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("onca_farol", tex_farol(), pasta),
        "grade": salvar_png("onca_grade", tex_grade(), pasta),
        "lanterna": salvar_png("onca_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("onca_painel_traseiro", tex_painel_traseiro(), pasta),
        "placa": salvar_png("onca_placa", tex_placa("IHT-1985"), pasta),
        "modelo": salvar_png("onca_letreiro", tex_letreiro_onca(), pasta),
        "roda": salvar_png("onca_roda", tex_roda(), pasta),
        "pneu": salvar_png("onca_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("onca_flanco", tex_flanco("ASFALTEC GT 205-60 R15"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.55, aspereza_pintura=0.20)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.4, 0.3, T["grade"], emissao=0.05),
        "lanterna": material("lanterna", (1, 1, 1), 0.2, 0.15, T["lanterna"], emissao=0.25),
        "painel": material("painel_traseiro", (1, 1, 1), 0.4, 0.3, T["painel"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "modelo": material("letreiro_onca", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.8, 0.25, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "dourado": material("dourado", DOURADO, 0.9, 0.25),
        "teto_solar": material("teto_solar", (0.03, 0.04, 0.05), 0.6, 0.05),
        "neblina": material("neblina", (0.95, 0.93, 0.85), 0.2, 0.1, emissao=0.4),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "vermelho": material("refletor", (0.55, 0.03, 0.03), 0.1, 0.3, emissao=0.2),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.006, 0.006, 0.007), 0.0, 0.95),
    })

    partes = []

    def cunha(co):
        """Nariz afinado em planta e flanco que fecha um pouco no alto."""
        if co.y > 1.95:
            t = min(1.0, (co.y - 1.95) / 0.30)
            co.x *= 1.0 - 0.05 * t * t
        if co.y < -1.95:
            t = min(1.0, (-1.95 - co.y) / 0.20)
            co.x *= 1.0 - 0.02 * t * t
        if co.z > 0.60 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.04 * (co.z - 0.60) / 0.30
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.04, 0.30), (YT, 0.40), (YT, 0.88), (YT + 0.03, 0.905),
        (-1.55, 0.905), (0.45, z_capo(0.45)),
        (YF, z_capo(YF)), (YF + 0.01, 0.56), (YF, 0.42), (YF - 0.06, 0.30),
    ] + arco_caixa(EIXO_DIANT, 0.40, 0.30, pontos=15, expoente=2.4) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.41, 0.30, pontos=15, expoente=2.4))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.04, segmentos=3, ajuste=cunha, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine com teto solar
    zb = z_capo(0.45)
    cab = Cabine(zb, Z_TETO, W * 0.94, W * 0.76)
    pb = [(0.45, zb), (-0.22, Z_TETO)]
    vt = [(-1.55, 0.905), (-0.82, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.035))

    vid = Malha("vidros")
    # Contorno preto da janela com borracha em volta e nos vidros; borracha
    # saliente no para-brisa e no vidro traseiro.
    dlo = [(0.38, zb + 0.02), (-0.20, 1.165), (-0.76, 1.165), (-1.40, 0.92)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["vedacao"], 0.011, 0.004)
    for jan in ([(0.30, zb + 0.035), (-0.19, 1.15), (-0.70, 1.15), (-0.70, 0.86)],
                [(-0.76, 0.87), (-0.76, 1.15), (-0.82, 1.15), (-1.28, 0.935)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.010, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, *pb, 0.045, 0.065, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.045, 0.065, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.06, 0.08, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.06, 0.08, 0.022, M["vedacao"], False)
    partes.append(vid.objeto())
    partes.append(solido_extrudado("teto_solar", [(-0.26, 1.176), (-0.26, 1.186), (-0.70, 1.186), (-0.70, 1.176)],
                                   -0.40, 0.40, M["teto_solar"], 0.004))

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    # A grade acompanha a frente inclinada em vez de flutuar plana na frente dela.
    def frente(x, z):
        loc, _, _, _ = lataria.arvore.ray_cast(Vector((x, 6.0, z)), Vector((0, -1, 0)))
        return loc.y

    xs = [-0.80 + 1.60 * i / 8 for i in range(9)]
    zs = [0.46 + 0.095 * j / 3 for j in range(4)]
    for i in range(8):
        for j in range(3):
            cantos = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
            det.face([(x, frente(x, z) + 0.003, z) for x, z in cantos][::-1], M["grade"],
                     [((0.80 - x) / 1.60, (z - 0.46) / 0.095) for x, z in cantos][::-1])
    partes.append(caixa("parachoque_d", (-0.86, YF - 0.10, 0.28), (0.86, YF + 0.05, 0.45), M["pintura"], 0.035))
    partes.append(caixa("borracha_d", (-0.84, YF + 0.04, 0.39), (0.84, YF + 0.06, 0.42), M["borracha"], 0.005))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.56, lado * 0.76))
        partes.append(caixa("neblina", (x0, YF + 0.03, 0.31), (x1, YF + 0.055, 0.37), M["neblina"], 0.008))
    partes.append(caixa("suporte_placa", (-0.215, YF + 0.05, 0.27), (0.215, YF + 0.06, 0.385), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.275, 0.38, YF + 0.062, M["placa"])
    partes.append(solido_extrudado("bossa", [(0.60, z_capo(0.60) - 0.01), (1.55, z_capo(1.55) - 0.01),
                                             (1.55, z_capo(1.55) + 0.02), (0.70, z_capo(0.70) + 0.035)],
                                   -0.26, 0.26, M["pintura"], 0.02, segmentos=3, tampas_retas=True))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.40, lado * 0.79))
        det.quad_topo(x0, x1, 1.665, 1.995, z_capo, M["chassi"], 0.002)
    for nome, lado in (("escamoteavel_e", -1), ("escamoteavel_d", 1)):
        x0, x1 = sorted((lado * 0.41, lado * 0.78))
        farol_escamoteavel(nome, x0, x1, 1.67, 1.99, z_capo, M)

    # ---------------------------------------------- traseira
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.30, lado * 0.84))
        lan.quad_traseiro(x0, x1, 0.60, 0.76, yl, M["lanterna"], espelhar_uv=(lado < 0))
        # aro preto em relevo, por dentro da máscara das lanternas
        # personalizadas (x 0,297–0,843, z 0,597–0,763, até y -2,162)
        aro_retangular(det, x0 + 0.0025, x1 - 0.0025, 0.6025, 0.7575, YT, 0.007, 0.0025,
                       M["plastico"], frente=False)
    det.quad_traseiro(-0.30, 0.30, 0.60, 0.76, yl, M["painel"])
    det.quad_traseiro(0.50, 0.80, 0.79, 0.83, yl, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.86, YT - 0.06, 0.28), (0.86, YT + 0.08, 0.47), M["pintura"], 0.035))
    partes.append(caixa("borracha_t", (-0.84, YT - 0.07, 0.40), (0.84, YT - 0.05, 0.43), M["borracha"], 0.005))
    partes.append(caixa("recesso_placa", (-0.22, YT - 0.072, 0.28), (0.22, YT - 0.055, 0.395), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.285, 0.39, YT - 0.075, M["placa"])
    for x in (-0.55, -0.45):
        partes.append(cilindro("escapamento", (x, YT - 0.06, 0.24), 0.035, 0.18, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais
    # juntas da porta, da tampa dianteira (entre os faróis escamoteáveis) e
    # do porta-malas, coladas na lataria
    for y, z1 in ((0.425, 0.83), (-0.735, 0.86)):
        lataria.friso_lateral(det, [(y, 0.315), (y, z1)], 0.008, M["junta"], desloc=0.002, passos=70)
    for x in (0.385, -0.385):
        lataria.friso_topo(det, [(x, 0.50), (x, 2.20)], 0.008, M["junta"], desloc=0.002, passos=16)
    lataria.friso_topo(det, [(-0.385, 0.50), (0.385, 0.50)], 0.008, M["junta"], desloc=0.002, passos=4)
    for x in (0.70, -0.70):
        lataria.friso_topo(det, [(x, -1.57), (x, -2.10)], 0.008, M["junta"], desloc=0.002, passos=10)
    lataria.friso_topo(det, [(-0.70, -1.57), (0.70, -1.57)], 0.008, M["junta"], desloc=0.002, passos=10)
    # filete dourado colado no flanco (antes, caixas retas que saíam do nariz afinado)
    for y0, y1 in ((1.74, 2.15), (-0.82, 0.88), (-2.08, -1.73)):
        lataria.friso_lateral(det, [(y0, 0.626), (y1, 0.626)], 0.012, M["dourado"], desloc=0.002, passos=30)
    partes += caixa_lados("soleira", W - 0.02, W + 0.015, -0.78, 0.84, 0.24, 0.31, M["plastico"], 0.008)
    lataria.placa_lateral(det, -0.675, -0.525, 0.787, 0.833, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.66, -0.54, 0.80, 0.82, 0.010, M["dourado"], 0.005)
    partes += caixa_lados("retrovisor", 0.80, 0.97, 0.32, 0.44, 0.88, 0.96, M["pintura"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.815, lado * 0.955))
        det.quad_traseiro(x0, x1, 0.892, 0.948, 0.316, M["cromo"])
    # repetidores nas pontas dos paralamas e tampa do tanque à direita
    lataria.placa_lateral(det, 1.95, 2.07, 0.50, 0.53, M["ambar"], 0.003, divisoes=(3, 2))
    lataria.placa_lateral(det, -2.05, -1.95, 0.52, 0.55, M["vermelho"], 0.003, divisoes=(3, 2))
    lataria.placa_lateral(det, -1.95, -1.82, 0.74, 0.84, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -1.943, -1.827, 0.747, 0.833, M["pintura"], 0.003, uv=False, lados=(1,))
    for yc, raio in ((EIXO_DIANT, 0.40), (EIXO_TRAS, 0.41)):
        topo = 0.30 + raio
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - raio + 0.01, yc + raio - 0.01, 0.18, topo, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.84, yc - raio + 0.03, yc + raio - 0.03, topo - 0.02, topo, M["chassi"], 0.0)
    partes.append(caixa("limpador", (-0.36, 0.40, zb + 0.005), (0.12, 0.43, zb + 0.025), M["plastico"], 0.004))
    partes.append(caixa("chassi", (-0.72, -2.00, 0.20), (0.72, 2.10, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"],
                 mat_flanco=M["flanco"], lados=24)


def previa_abertos():
    """Depois da prévia normal: renderiza de novo com os faróis abertos."""
    for nome in ("escamoteavel_e", "escamoteavel_d"):
        bpy.data.objects[nome].rotation_euler = (math.radians(ANGULO_ABERTO), 0, 0)
    cena = bpy.context.scene
    cam = cena.camera
    for nome, pos in (("6_farois_abertos", (4.4, 5.6, 1.5)), ("7_farois_abertos_frente", (0.0, 8.0, 1.1))):
        cam.location = pos
        cena.render.filepath = os.path.join(PASTA_PREVIA, NOME, nome + ".png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.52)
    if "--previa" in sys.argv:
        previa_abertos()
