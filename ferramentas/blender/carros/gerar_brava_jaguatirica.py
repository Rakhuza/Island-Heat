"""Gera o Brava Jaguatirica, o cupê de fibra da Brava.

Esportivo brasileiro fora-de-série do começo dos anos 70: carroceria de
fibra feita à mão sobre mecânica de carro popular, com motor refrigerado a
ar atrás. Pequeno, baixíssimo e mais estreito que a bitola, de linhas
italianas: frente comprida e lisa (sem grade, o motor fica atrás), faróis
redondos nos cantos, para-choques cromados finos, cabine curta com
fastback, tomadas de ar atrás das portas, tampa do motor com venezianas,
grade de arrefecimento entre as lanternas, escape duplo no meio e rodas
de liga de quatro furos. Estilo PS2.

As faixas GT e o kit esporte (aba traseira e defletor) são peças de estilo
(categoria aerofólio). Usa o pneu do Sabiá.

    blender --background --python ferramentas/blender/carros/gerar_brava_jaguatirica.py [-- --previa]
    (ou: python gerar_brava_jaguatirica.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/brava_jaguatirica.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
from mathutils import Vector  # noqa: E402

NOME = "brava_jaguatirica"
COR_PINTURA = (0.20, 0.45, 0.10)    # verde
RODA_X = 0.72
W = 0.82
Z_TETO = 1.10
YF = 2.00
YT = -1.95


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito: redondo com aro cromado e pisca pequeno por fora."""
    w, h = 80, 40
    img = nova_img(w, h, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 34, yy - 19.5)
    img[d < 19] = (0.86, 0.87, 0.89, 1)
    lente = d < 16
    base = 0.66 + 0.26 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.86
    refl = lente & (d < 8)
    img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 8) * 0.3, 0, 1)
    ret(img, 62, 15, 76, 24, (0.88, 0.48, 0.08))
    return img


def tex_lanterna():
    """Lanterna direita retangular com moldura cromada: ré por dentro, freio e seta."""
    w, h = 128, 40
    img = nova_img(w, h, (0.84, 0.85, 0.87))
    ret(img, 4, 4, 36, h - 4, (0.80, 0.80, 0.78))
    ret(img, 38, 4, 96, h - 4, (0.62, 0.04, 0.04))
    ret(img, 98, 4, w - 4, h - 4, (0.80, 0.42, 0.06))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 5 == 0) & (yy > 4) & (yy < h - 4) & (xx > 4) & (xx < w - 4), :3] *= 0.75
    return img


def tex_grade_traseira():
    """Grade de arrefecimento do motor com BRAVA no meio."""
    w, h = 128, 40
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for y in range(2, h - 2, 5):
        ret(img, 2, y, w - 2, y + 2, (0.12, 0.12, 0.13))
    x = (w - largura_texto("BRAVA", 3, 2)) // 2
    ret(img, x - 4, 12, w - x + 4, 28, (0.02, 0.02, 0.025))
    texto(img, "BRAVA", x, 14, 3, (0.86, 0.87, 0.89), 2)
    return img


def tex_emblema():
    """Emblema do capô: a cabeça de felino estilizada num escudo."""
    n = 32
    img = nova_img(n, n, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:n, 0:n]
    escudo = (np.abs(xx - 15.5) < 12) & (yy > 3) & (yy - 20 < 10 - np.abs(xx - 15.5))
    img[escudo] = (0.86, 0.87, 0.89, 1)
    dentro = (np.abs(xx - 15.5) < 10) & (yy > 5) & (yy - 20 < 8 - np.abs(xx - 15.5))
    img[dentro] = (0.10, 0.30, 0.10, 1)
    gato = (np.hypot(xx - 15.5, yy - 16) < 6)
    img[gato] = (0.95, 0.80, 0.10, 1)
    for ox in (-4, 4):
        img[(np.abs(xx - 15.5 - ox) < 2) & (yy > 8) & (yy < 12)] = (0.95, 0.80, 0.10, 1)
    img[(np.abs(xx - 13) < 1) & (np.abs(yy - 15) < 1)] = (0.02, 0.02, 0.02, 1)
    img[(np.abs(xx - 18) < 1) & (np.abs(yy - 15) < 1)] = (0.02, 0.02, 0.02, 1)
    return img


def tex_roda():
    """Roda de liga de quatro furos ovais, aba polida e centro com o emblema."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    aro = r < 0.225 / 0.325
    img[aro, :3] = (0.70, 0.71, 0.73)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        fx, fy = c + math.cos(a) * 0.40 * c, c + math.sin(a) * 0.40 * c
        u = (xx - fx) * math.cos(a) + (yy - fy) * math.sin(a)
        v = -(xx - fx) * math.sin(a) + (yy - fy) * math.cos(a)
        img[(u / (0.14 * c)) ** 2 + (v / (0.20 * c)) ** 2 < 1, :3] = (0.05, 0.05, 0.05)
    img[aro & (r > 0.62), :3] = (0.86, 0.87, 0.89)
    img[r < 0.14, :3] = (0.80, 0.81, 0.83)
    img[r < 0.08, :3] = (0.10, 0.30, 0.10)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("jaguatirica_farol", tex_farol(), pasta),
        "lanterna": salvar_png("jaguatirica_lanterna", tex_lanterna(), pasta),
        "grade_t": salvar_png("jaguatirica_grade_traseira", tex_grade_traseira(), pasta),
        "emblema": salvar_png("jaguatirica_emblema", tex_emblema(), pasta),
        "placa": salvar_png("jaguatirica_placa", tex_placa("IHT-1972"), pasta),
        "roda": salvar_png("jaguatirica_roda", tex_roda(), pasta),
        "pneu": salvar_png("jaguatirica_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("jaguatirica_flanco", tex_flanco("ASFALTEC SPORT 175-70 R14"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.1, aspereza_pintura=0.22)   # sólido com verniz
    M.update({
        "farol": material("farol", (1, 1, 1), 0.3, 0.1, T["farol"], emissao=0.4, recorte=True),
        "lanterna": material("lanterna", (1, 1, 1), 0.3, 0.15, T["lanterna"], emissao=0.25),
        "grade_t": material("grade_traseira", (1, 1, 1), 0.3, 0.4, T["grade_t"]),
        "emblema": material("emblema", (1, 1, 1), 0.7, 0.2, T["emblema"], recorte=True),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "roda": material("roda", (1, 1, 1), 0.7, 0.25, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "junta": material("junta", (0.020, 0.045, 0.012), 0.0, 0.9),
    })

    partes = []

    def curvas(co):
        """Nariz arredondado em planta, cauda que fecha e flanco que vira para dentro."""
        if co.y > 1.55:
            t = min(1.0, (co.y - 1.55) / 0.45)
            co.x *= 1.0 - 0.10 * t * t
        if co.y < -1.55:
            t = min(1.0, (-1.55 - co.y) / 0.40)
            co.x *= 1.0 - 0.08 * t * t
        if co.z > 0.55 and abs(co.x) > 0.40:
            co.x *= 1.0 - 0.07 * ((co.z - 0.55) / 0.30) ** 1.5
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.06, 0.30), (YT, 0.42), (YT, 0.78), (YT + 0.04, 0.82),
        (-1.46, 0.84), (0.45, 0.765), (1.30, 0.725), (1.85, 0.685), (YF, 0.635),
        (YF + 0.01, 0.52), (YF, 0.42), (YF - 0.06, 0.30),
    ] + arco_caixa(EIXO_DIANT, 0.38, 0.30, pontos=15, expoente=2.0) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.40, 0.30, pontos=15, expoente=2.0))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.05, segmentos=3, ajuste=curvas, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine curta com fastback
    cab = Cabine(0.76, Z_TETO, W * 0.88, W * 0.70)
    pb = [(0.45, 0.76), (-0.10, Z_TETO)]
    vt = [(-1.46, 0.84), (-0.56, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.04))

    vid = Malha("vidros")
    # Contorno cromado saliente nas janelas; friso cromado no para-brisa e
    # no vidro traseiro.
    dlo = [(0.40, 0.78), (-0.08, 1.085), (-0.54, 1.085), (-1.20, 0.86)]
    cab.janela_lateral(vid, dlo, M["cromo"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["cromo"], 0.011, 0.004)
    for jan in ([(0.33, 0.80), (-0.07, 1.07), (-0.48, 1.07), (-0.48, 0.80)],
                [(-0.54, 0.81), (-0.54, 1.07), (-0.60, 1.07), (-1.08, 0.87)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
    cab.vidro_inclinado(vid, *pb, 0.045, 0.07, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.045, 0.07, 0.022, M["cromo"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.12, 0.18, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.12, 0.18, 0.022, M["cromo"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente lisa (sem grade)
    # A frente é abaulada (y 1,99 a 2,01 na altura dos faróis): lente e
    # emblema acompanham o nariz em vez de flutuarem planos na frente dele.
    def frente(x, z):
        loc, _, _, _ = lataria.arvore.ray_cast(Vector((x, 6.0, z)), Vector((0, -1, 0)))
        return loc.y

    def na_frente(malha, x0, x1, z0, z1, m, desloc, espelhar_uv=False, nx=4, nz=6):
        u0, u1 = (0, 1) if espelhar_uv else (1, 0)
        xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
        zs = [z0 + (z1 - z0) * j / nz for j in range(nz + 1)]
        for i in range(nx):
            for j in range(nz):
                cantos = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
                pts = [(x, frente(x, z) + desloc, z) for x, z in cantos][::-1]
                uvs = [(u0 + (u1 - u0) * (x - x0) / (x1 - x0), (z - z0) / (z1 - z0)) for x, z in cantos][::-1]
                malha.face(pts, m, uvs)

    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.45, lado * 0.72))
        na_frente(far, x0, x1, 0.47, 0.61, M["farol"], 0.003, espelhar_uv=(lado < 0))
        # aro cromado em relevo sobre o do desenho, por dentro da máscara dos
        # faróis personalizados (até y 2,026)
        anel_redondo(det, (lado * 0.605, 2.002, 0.54), 0.068, 0.058, 0.016, M["cromo"])
    na_frente(det, -0.06, 0.06, 0.50, 0.58, M["emblema"], 0.003, nx=1, nz=4)
    partes.append(caixa("parachoque_d", (-0.78, YF - 0.04, 0.36), (0.78, YF + 0.06, 0.41), M["cromo"], 0.02))
    partes.append(caixa("entrada_ar", (-0.36, YF - 0.06, 0.30), (0.36, YF + 0.005, 0.35), M["chassi"], 0.008))
    partes.append(caixa("suporte_placa", (-0.215, YF + 0.03, 0.235), (0.215, YF + 0.04, 0.35), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.24, 0.345, YF + 0.042, M["placa"])

    # ---------------------------------------------- traseira com o motor
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.38, lado * 0.74))
        lan.quad_traseiro(x0, x1, 0.56, 0.68, yl, M["lanterna"], espelhar_uv=(lado < 0))
        # aro cromado em relevo, por dentro da máscara das lanternas
        # personalizadas (x 0,377–0,743, z 0,557–0,683, até y -1,962)
        aro_retangular(det, x0 + 0.0025, x1 - 0.0025, 0.5625, 0.6775, YT, 0.007, 0.0025,
                       M["cromo"], frente=False)
    det.quad_traseiro(-0.36, 0.36, 0.55, 0.69, yl, M["grade_t"])
    det.quad_topo(-0.40, 0.40, -1.88, -1.50, lambda y: 0.84 + (y + 1.46) * 0.05, M["grade_t"], 0.004)
    partes.append(caixa("parachoque_t", (-0.78, YT - 0.06, 0.40), (0.78, YT + 0.04, 0.45), M["cromo"], 0.02))
    partes.append(caixa("recesso_placa", (-0.22, YT - 0.003, 0.46), (0.22, YT + 0.02, 0.545), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.462, 0.54, YT - 0.006, M["placa"])
    for x in (-0.08, 0.08):
        partes.append(cilindro("escapamento", (x, YT - 0.02, 0.30), 0.035, 0.16, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais
    # juntas da porta, do capô da frente e da tampa do motor, coladas na lataria
    for y, z1 in ((0.405, 0.75), (-0.515, 0.79)):
        lataria.friso_lateral(det, [(y, 0.33), (y, z1)], 0.008, M["junta"], desloc=0.002, passos=70)
    for x in (0.52, -0.52):
        lataria.friso_topo(det, [(x, 0.50), (x, 1.86)], 0.008, M["junta"], desloc=0.002, passos=40)
        lataria.friso_topo(det, [(x * 0.885, -1.47), (x * 0.885, -1.89)], 0.008, M["junta"], desloc=0.002, passos=12)
    lataria.friso_topo(det, [(-0.52, 0.50), (0.52, 0.50)], 0.008, M["junta"], desloc=0.002, passos=10)
    lataria.friso_topo(det, [(-0.46, -1.47), (0.46, -1.47)], 0.008, M["junta"], desloc=0.002, passos=10)
    # tomadas de ar rentes ao flanco que vira para dentro (antes eram caixas
    # saltadas); friso cromado baixo colado na lataria
    for y in (-0.62, -0.70, -0.78):
        lataria.placa_lateral(det, y - 0.03, y, 0.60, 0.72, M["chassi"], 0.002, uv=False, divisoes=(2, 6))
    lataria.placa_lateral(det, -0.455, -0.345, 0.697, 0.743, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.44, -0.36, 0.71, 0.73, 0.010, M["cromo"], 0.005)
    partes += caixa_lados("retrovisor", 0.68, 0.82, 0.34, 0.42, 0.80, 0.86, M["cromo"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.695, lado * 0.805))
        det.quad_traseiro(x0, x1, 0.812, 0.848, 0.336, M["vidro"])
    lataria.friso_lateral(det, [(-0.80, 0.31), (0.86, 0.31)], 0.02, M["cromo"], desloc=0.004, passos=30)
    # bocal do tanque cromado no capô da frente (o tanque fica na frente)
    loc, _ = lataria.topo(0.32, 1.42)
    partes.append(cilindro("tampa_tanque", (0.32, 1.42, loc.z + 0.004), 0.045, 0.014, "Z", M["cromo"], 20))
    for yc, raio in ((EIXO_DIANT, 0.38), (EIXO_TRAS, 0.40)):
        topo = 0.30 + raio
        partes += caixa_lados("paralama_int", 0.56, 0.58, yc - raio + 0.01, yc + raio - 0.01, 0.18, topo, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.56, 0.78, yc - raio + 0.03, yc + raio - 0.03, topo - 0.02, topo, M["chassi"], 0.0)
    for x in (-0.30, 0.02):
        partes.append(caixa("limpador", (x, 0.40, 0.77), (x + 0.32, 0.43, 0.79), M["cromo"], 0.004))
    partes.append(caixa("chassi", (-0.66, -1.80, 0.20), (0.66, 1.85, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"],
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.06)
