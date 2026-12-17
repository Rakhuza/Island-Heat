"""Gera o Castellani Rocca, o supercarro de motor central da Castellani.

Supercarro italiano de duas portas do fim dos anos 80, com V12 central:
largo e chato, mais largo atrás, nariz com faróis escamoteáveis (sobem à
noite, como no Kaizen Hayate), fenda de grade e faróis de neblina no
para-choque, para-brisa deitado, retrovisor alto só do lado do motorista,
entradas de ar enormes nas laterais cortadas por cinco aletas na cor do
carro, tampa do motor plana com venezianas, grade preta de ponta a ponta
sobre as lanternas, escape duplo e rodas de cinco raios com pneus largos.
Estilo PS2.

Os faróis escamoteáveis são os objetos escamoteavel_e e escamoteavel_d,
com a origem na dobradiça, iguais aos do Hayate (mesmo comprimento e
inclinação de capô), para que as peças de faróis móveis sirvam.

A asa baixa e o kit de competição são peças de estilo (categoria
aerofólio). Usa o pneu do Tropeiro.

    blender --background --python ferramentas/blender/carros/gerar_castellani_rocca.py [-- --previa]
    (ou: python gerar_castellani_rocca.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/castellani_rocca.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import bpy, np  # noqa: E402
from gerar_kaizen_hayate import farol_escamoteavel  # noqa: E402

NOME = "castellani_rocca"
COR_PINTURA = (0.86, 0.86, 0.84)    # branco
RODA_X = 0.79
LARGURA_PNEU = 0.22
W = 0.93
Z_TETO = 1.12
YF = 2.25
YT = -2.20
ANGULO_ABERTO = 80.0                # igual ao do CarroVisual; usado na prévia


def z_capo(y):
    """Capô baixo: cai 0,1 a cada metro até o nariz, como no Hayate."""
    return 0.64 + (YF - y) * 0.1


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Lente do farol escamoteável: um retangular largo com dois refletores."""
    w, h = 128, 96
    img = nova_img(w, h, (0.04, 0.04, 0.045))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx > 6) & (xx < w - 6) & (yy > 14) & (yy < h - 14)
    base = 0.66 + 0.24 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & (xx % 4 == 0), :3] *= 0.86
    for cx in (36, 92):
        d = np.hypot(xx - cx, yy - 48)
        refl = lente & (d < 22)
        img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 22) * 0.25, 0, 1)
    return img


def tex_frente():
    """Fenda do para-choque: grade fina no meio, neblina e pisca nas pontas."""
    w, h = 256, 24
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for x in range(56, 200, 4):
        ret(img, x, 3, x + 2, h - 3, (0.12, 0.12, 0.13))
    for x0, cor in ((4, (0.88, 0.50, 0.08)), (24, (0.92, 0.92, 0.88)),
                    (204, (0.92, 0.92, 0.88)), (236, (0.88, 0.50, 0.08))):
        ret(img, x0, 5, x0 + 18, h - 5, cor)
    return img


def tex_lanterna():
    """Lanterna direita atrás da grade: redondas vermelhas cortadas por aletas pretas."""
    w, h = 192, 56
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    yy, xx = np.mgrid[0:h, 0:w]
    for cx, cor in ((40, (0.80, 0.80, 0.78)), (100, (0.62, 0.04, 0.04)), (158, (0.62, 0.04, 0.04))):
        d = np.hypot(xx - cx, yy - 28)
        img[d < 22] = (*cor, 1)
    img[(yy % 7 < 3), :3] = (0.03, 0.03, 0.035)
    return img


def tex_grade_traseira():
    w, h = 128, 56
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for y in range(0, h, 7):
        ret(img, 0, y, w, y + 3, (0.06, 0.06, 0.065))
    yy, xx = np.mgrid[0:h, 0:w]
    escudo = (np.abs(xx - 63.5) < 7) & (yy > 16) & (yy < 40) & (yy - 32 < 8 - np.abs(xx - 63.5))
    img[escudo] = (0.95, 0.80, 0.10, 1)
    img[escudo & (np.abs(xx - 63.5) < 3) & (yy > 20) & (yy < 33)] = (0.03, 0.03, 0.03, 1)
    return img


def tex_veneziana():
    w, h = 64, 64
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for y in range(2, h - 2, 6):
        ret(img, 2, y, w - 2, y + 3, (0.14, 0.14, 0.15))
    return img


def tex_roda():
    """Roda de cinco raios em estrela, aba polida e porca central."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    raio_aro = 0.21 / 0.325
    aro = r < raio_aro
    img[aro, :3] = (0.05, 0.05, 0.06)
    raio = aro & (r > 0.12) & (np.cos((ang + math.pi / 2) * 5) > 0.72 - 0.25 * r)
    img[raio, :3] = (0.78, 0.79, 0.81)
    img[aro & (r > raio_aro - 0.07), :3] = (0.86, 0.87, 0.89)
    img[r < 0.13, :3] = (0.80, 0.81, 0.83)
    img[r < 0.06, :3] = (0.95, 0.80, 0.10)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("rocca_farol", tex_farol(), pasta),
        "frente": salvar_png("rocca_frente", tex_frente(), pasta),
        "lanterna": salvar_png("rocca_lanterna", tex_lanterna(), pasta),
        "grade_t": salvar_png("rocca_grade_traseira", tex_grade_traseira(), pasta),
        "veneziana": salvar_png("rocca_veneziana", tex_veneziana(), pasta),
        "placa": salvar_png("rocca_placa", tex_placa("IHT-1987"), pasta),
        "marca": salvar_png("rocca_marca", tex_letreiro("CASTELLANI"), pasta),
        "roda": salvar_png("rocca_roda", tex_roda(), pasta),
        "pneu": salvar_png("rocca_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("rocca_flanco", tex_flanco("VALCORSA GT 235-45 R16"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.06, aspereza_pintura=0.22)   # sólido com verniz
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "frente": material("frente", (1, 1, 1), 0.2, 0.3, T["frente"], emissao=0.15),
        "lanterna": material("lanterna", (1, 1, 1), 0.2, 0.15, T["lanterna"], emissao=0.25),
        "grade_t": material("grade_traseira", (1, 1, 1), 0.3, 0.4, T["grade_t"]),
        "veneziana": material("veneziana", (1, 1, 1), 0.3, 0.5, T["veneziana"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "marca": material("letreiro_castellani", (1, 1, 1), 1.0, 0.2, T["marca"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.7, 0.3, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "vermelho": material("refletor", (0.55, 0.03, 0.03), 0.1, 0.3, emissao=0.2),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    def largo(co):
        """Nariz afinado, traseira mais larga que a frente e flanco que fecha no alto."""
        if co.y > 1.90:
            t = min(1.0, (co.y - 1.90) / 0.35)
            co.x *= 1.0 - 0.07 * t * t
        if co.y > -0.2 and abs(co.x) > 0.5:
            co.x *= 1.0 - 0.03 * min(1.0, (co.y + 0.2) / 1.2)
        if co.y < -2.00:
            t = min(1.0, (-2.00 - co.y) / 0.20)
            co.x *= 1.0 - 0.02 * t * t
        if co.z > 0.58 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.05 * (co.z - 0.58) / 0.36
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.04, 0.30), (YT, 0.40), (YT, 0.92), (YT + 0.02, 0.94),
        (-1.60, 0.94), (-0.80, 0.90), (0.66, z_capo(0.66)),
        (YF, z_capo(YF)), (YF + 0.01, 0.56), (YF, 0.40), (YF - 0.06, 0.28),
    ] + arco_caixa(EIXO_DIANT, 0.40, 0.28, pontos=15, expoente=2.2) + [(0.84, 0.23), (-0.80, 0.23)]
        + arco_caixa(EIXO_TRAS, 0.42, 0.28, pontos=15, expoente=2.2))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.04, segmentos=3, ajuste=largo, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine
    zb = z_capo(0.66)
    cab = Cabine(zb, Z_TETO, W * 0.90, W * 0.70)
    pb = [(0.66, zb), (-0.30, Z_TETO)]
    vt = [(-1.60, 0.94), (-0.82, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.035))

    vid = Malha("vidros")
    # Contorno preto da janela com borracha em volta e no vidro; borracha
    # saliente no para-brisa e no vidro traseiro.
    dlo = [(0.58, zb + 0.015), (-0.27, 1.105), (-0.72, 1.105), (-0.72, 0.905)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["vedacao"], 0.011, 0.004)
    jan = [(0.48, zb + 0.03), (-0.26, 1.09), (-0.68, 1.09), (-0.68, 0.915)]
    cab.janela_lateral(vid, jan, M["vidro"], 0.007)
    cabine_moldura_lateral(cab, vid, jan, 0.010, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, *pb, 0.04, 0.07, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.04, 0.07, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.62, 0.30, M["vidro"], 0.006, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.62, 0.30, 0.020, M["vedacao"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")
    det.quad_topo(-0.60, 0.60, -2.08, -1.62, lambda y: 0.94, M["veneziana"], 0.004)

    # ---------------------------------------------- frente
    det.quad_frontal(-0.82, 0.82, 0.42, 0.50, YF + 0.012, M["frente"])
    partes.append(caixa("labio", (-0.86, YF - 0.12, 0.24), (0.86, YF + 0.03, 0.30), M["plastico"], 0.02))
    partes.append(caixa("suporte_placa", (-0.215, YF + 0.005, 0.30), (0.215, YF + 0.015, 0.415), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.305, 0.41, YF + 0.017, M["placa"])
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
        x0, x1 = sorted((lado * 0.30, lado * 0.88))
        lan.quad_traseiro(x0, x1, 0.58, 0.76, yl, M["lanterna"], espelhar_uv=(lado < 0))
        # aro preto em relevo, por dentro da máscara das lanternas
        # personalizadas (x 0,297–0,883, z 0,577–0,763, até y -2,212)
        aro_retangular(det, x0 + 0.0025, x1 - 0.0025, 0.5825, 0.7575, YT, 0.007, 0.0025,
                       M["plastico"], frente=False)
    det.quad_traseiro(-0.30, 0.30, 0.58, 0.76, yl, M["grade_t"])
    det.quad_traseiro(-0.34, 0.34, 0.79, 0.84, yl, M["marca"])
    partes.append(caixa("saia_t", (-0.90, YT - 0.06, 0.24), (0.90, YT + 0.10, 0.42), M["plastico"], 0.03))
    partes.append(caixa("recesso_placa", (-0.22, YT - 0.003, 0.43), (0.22, YT + 0.02, 0.555), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.435, 0.55, YT - 0.006, M["placa"])
    for x in (-0.40, 0.40):
        partes.append(cilindro("escapamento", (x, YT - 0.05, 0.30), 0.045, 0.16, "Y", M["cromo"], 12))

    # ---------------------------------------------- laterais
    # juntas da porta (a de trás só acima das aletas), da tampa dianteira
    # (entre os faróis escamoteáveis) e da tampa do motor, coladas na lataria
    for y, z0, z1 in ((0.585, 0.335, 0.79), (-0.70, 0.815, 0.88)):
        lataria.friso_lateral(det, [(y, z0), (y, z1)], 0.008, M["junta"], desloc=0.002, passos=70)
    for x in (0.385, -0.385):
        lataria.friso_topo(det, [(x, 0.70), (x, 2.19)], 0.008, M["junta"], desloc=0.002, passos=14)
    lataria.friso_topo(det, [(-0.385, 0.70), (0.385, 0.70)], 0.008, M["junta"], desloc=0.002, passos=4)
    for x in (0.66, -0.66):
        lataria.friso_topo(det, [(x, -1.58), (x, -2.15)], 0.008, M["junta"], desloc=0.002, passos=10)
    for y in (-1.58, -2.15):
        lataria.friso_topo(det, [(-0.66, y), (0.66, y)], 0.008, M["junta"], desloc=0.002, passos=8)
    # Entrada de ar gigante da porta até a roda de trás, rente ao flanco (que
    # fecha nessa altura), cortada por cinco aletas que acompanham a lataria.
    lataria.placa_lateral(det, -0.83, 0.36, 0.44, 0.80, M["chassi"], 0.002, uv=False, divisoes=(16, 8))
    for i in range(5):
        z = 0.465 + i * 0.07
        partes += lataria.peca_lateral("aleta", -0.83, 0.38, z, z + 0.022, 0.012, M["pintura"], 0.004)
    partes += caixa_lados("soleira", W - 0.02, W + 0.012, -0.78, 0.84, 0.23, 0.33, M["plastico"], 0.008)
    # Retrovisor alto, só do lado do motorista (esquerda).
    partes.append(caixa("retrovisor_haste", (-0.80, 0.36, 0.96), (-0.77, 0.40, 1.04), M["plastico"], 0.004))
    partes.append(caixa("retrovisor", (-0.94, 0.33, 1.00), (-0.78, 0.43, 1.08), M["pintura"], 0.03))
    det.quad_traseiro(-0.925, -0.795, 1.012, 1.068, 0.326, M["cromo"])
    # repetidores nas pontas dos paralamas e tampa do tanque à direita
    lataria.placa_lateral(det, 1.95, 2.07, 0.44, 0.47, M["ambar"], 0.003, divisoes=(3, 2))
    lataria.placa_lateral(det, -2.07, -1.97, 0.62, 0.65, M["vermelho"], 0.003, divisoes=(3, 2))
    lataria.placa_lateral(det, -1.95, -1.82, 0.74, 0.84, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -1.943, -1.827, 0.747, 0.833, M["pintura"], 0.003, uv=False, lados=(1,))
    for yc, raio in ((EIXO_DIANT, 0.40), (EIXO_TRAS, 0.42)):
        topo = 0.28 + raio
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - raio + 0.01, yc + raio - 0.01, 0.16, topo, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.85, yc - raio + 0.02, yc + raio - 0.02, topo - 0.02, topo, M["chassi"], 0.0)
    partes.append(caixa("limpador", (-0.34, 0.60, zb + 0.005), (0.16, 0.63, zb + 0.025), M["plastico"], 0.004))
    partes.append(caixa("chassi", (-0.72, -2.05, 0.19), (0.72, 2.10, 0.235), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.21,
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
    executar(NOME, construir, comprimento=4.48)
    if "--previa" in sys.argv:
        previa_abertos()
