"""Gera o Brava Maracajá, o buggy de praia da Brava.

Buggy brasileiro de fibra do fim dos anos 70, sobre mecânica de carro
popular com o motor a ar atrás, exposto: banheira aberta sem portas nem
teto, nariz curto com faróis redondos, paralamas altos sobre as rodas,
para-brisa baixo com moldura, santantônio, bancos concha, volante,
motor à mostra com filtro de ar e escapamentos, lanternas redondas e
rodas brancas com o pneu largo de letras. Estilo PS2.

A capota de lona e a prancha de surfe com estepe são peças de estilo
(categoria aerofólio). Usa o pneu do Tropeiro.

    blender --background --python ferramentas/blender/carros/gerar_brava_maracaja.py [-- --previa]
    (ou: python gerar_brava_maracaja.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/brava_maracaja.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "brava_maracaja"
COR_PINTURA = (0.08, 0.55, 0.58)    # verde-água
RODA_X = 0.80
LARGURA_PNEU = 0.22
W = 0.80
YF = 1.88
YT = -1.78


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito: redondo com aro cromado, fundo transparente."""
    w, h = 64, 48
    img = nova_img(w, h, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 31.5, yy - 23.5)
    img[d < 22] = (0.86, 0.87, 0.89, 1)
    lente = d < 19
    base = 0.66 + 0.26 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.86
    refl = lente & (d < 9)
    img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 9) * 0.3, 0, 1)
    return img


def tex_lanterna():
    """Lanterna direita: duas redondas (freio por fora, ré por dentro), fundo transparente."""
    w, h = 96, 40
    img = nova_img(w, h, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:h, 0:w]
    for cx, cor in ((24, (0.80, 0.80, 0.78)), (70, (0.62, 0.04, 0.04))):
        d = np.hypot(xx - cx, yy - 19.5)
        img[d < 18] = (0.86, 0.87, 0.89, 1)
        img[d < 15] = (*cor, 1)
    return img


def tex_frente():
    w, h = 64, 24
    img = nova_img(w, h, (0, 0, 0))
    img[..., 3] = 0.0
    x = (w - largura_texto("BRAVA", 2, 2)) // 2
    texto(img, "BRAVA", x, 4, 2, (0.86, 0.87, 0.89), 2)
    return img


def tex_roda():
    """Roda de aço branca larga com oito furos e cubo cromado; pneu de letras brancas."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    raio_aro = 0.21 / 0.325
    aro = r < raio_aro
    img[aro, :3] = (0.92, 0.92, 0.90)
    for i in range(8):
        a = i * math.pi / 4
        fx, fy = c + math.cos(a) * 0.42 * c, c + math.sin(a) * 0.42 * c
        img[np.hypot(xx - fx, yy - fy) < 0.07 * c, :3] = (0.08, 0.08, 0.08)
    img[aro & (r > raio_aro - 0.05), :3] = (0.80, 0.80, 0.78)
    img[r < 0.22, :3] = (0.86, 0.87, 0.89)
    img[r < 0.10, :3] = (0.70, 0.71, 0.73)
    letras = (r > 0.80) & (r < 0.88) & (np.sin(ang * 40) > 0.3) & (np.abs(np.sin(ang)) > 0.5)
    img[letras, :3] = (0.85, 0.85, 0.82)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("maracaja_farol", tex_farol(), pasta),
        "lanterna": salvar_png("maracaja_lanterna", tex_lanterna(), pasta),
        "frente": salvar_png("maracaja_frente", tex_frente(), pasta),
        "placa": salvar_png("maracaja_placa", tex_placa("IHT-1979"), pasta),
        "roda": salvar_png("maracaja_roda", tex_roda(), pasta),
        "pneu": salvar_png("maracaja_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("maracaja_flanco", tex_flanco("CAICARA MISTO 205-70 R14"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.05, aspereza_pintura=0.3)   # gelcoat da fibra
    M.update({
        "farol": material("farol", (1, 1, 1), 0.3, 0.1, T["farol"], emissao=0.4, recorte=True),
        "lanterna": material("lanterna", (1, 1, 1), 0.3, 0.15, T["lanterna"], emissao=0.25, recorte=True),
        "frente": material("letreiro_brava", (1, 1, 1), 1.0, 0.2, T["frente"], recorte=True),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "roda": material("roda", (1, 1, 1), 0.5, 0.35, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "banco": material("banco", (0.06, 0.06, 0.065), 0.0, 0.6),
        "motor": material("motor", (0.40, 0.41, 0.42), 0.6, 0.45),
        "tubo": material("tubo", (0.05, 0.05, 0.055), 0.4, 0.4),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "junta": material("junta", (0.012, 0.10, 0.11), 0.0, 0.9),
    })

    partes = []

    def banheira(co):
        """Nariz e traseira arredondados em planta e borda da banheira virada para dentro."""
        if co.y > 1.50:
            t = min(1.0, (co.y - 1.50) / 0.38)
            co.x *= 1.0 - 0.15 * t * t
        if co.y < -1.45:
            t = min(1.0, (-1.45 - co.y) / 0.33)
            co.x *= 1.0 - 0.10 * t * t
        if co.z > 0.55 and abs(co.x) > 0.40:
            co.x *= 1.0 - 0.05 * (co.z - 0.55) / 0.25
        return co

    # ---------------------------------------------- banheira (aberta em cima)
    perfil = sem_repetidos([
        (YT + 0.08, 0.30), (YT, 0.42), (YT, 0.62), (YT + 0.08, 0.66),
        (-0.92, 0.66), (-0.86, 0.50), (0.30, 0.50), (0.38, 0.78),
        (1.20, 0.73), (1.70, 0.67), (YF, 0.62), (YF, 0.42), (YF - 0.08, 0.30),
    ] + arco_caixa(EIXO_DIANT, 0.44, 0.30, pontos=15, expoente=2.0) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.44, 0.30, pontos=15, expoente=2.0))
    banheira_obj = solido_extrudado("banheira", perfil, -W, W, M["pintura"],
                                    chanfro=0.05, segmentos=3, ajuste=banheira, tampas_retas=True)
    partes.append(banheira_obj)
    lataria = Superficie(banheira_obj)
    # Laterais da banheira na altura do cockpit, sem portas (descem no meio).
    partes.append(solido_extrudado("lateral_d", [(-0.92, 0.50), (0.38, 0.50), (0.38, 0.76), (0.10, 0.66),
                                                 (-0.40, 0.62), (-0.86, 0.66), (-0.92, 0.66)],
                                   W - 0.07, W, M["pintura"], 0.02, segmentos=3, tampas_retas=True))
    partes.append(solido_extrudado("lateral_e", [(-0.92, 0.50), (0.38, 0.50), (0.38, 0.76), (0.10, 0.66),
                                                 (-0.40, 0.62), (-0.86, 0.66), (-0.92, 0.66)],
                                   -W, -W + 0.07, M["pintura"], 0.02, segmentos=3, tampas_retas=True))
    # Paralamas altos sobre as quatro rodas.
    for yc in (EIXO_DIANT, EIXO_TRAS):
        for lado in (1, -1):
            a, b = sorted((lado * 0.50, lado * 0.93))
            partes.append(solido_extrudado("paralama", [(yc + 0.50, 0.56), (yc + 0.38, 0.79), (yc - 0.38, 0.79),
                                                        (yc - 0.50, 0.56), (yc - 0.46, 0.56), (yc - 0.36, 0.75),
                                                        (yc + 0.36, 0.75), (yc + 0.46, 0.56)],
                                           a, b, M["pintura"], 0.02, segmentos=3, tampas_retas=True))
        # forro só sob o teto reto do paralama (antes saía pelas pontas inclinadas)
        partes += caixa_lados("paralama_int", 0.56, 0.58, yc - 0.35, yc + 0.35, 0.18, 0.74, M["chassi"], 0.0)

    det = Malha("detalhes")

    # ---------------------------------------------- cockpit
    partes.append(caixa("assoalho", (-0.72, -0.88, 0.50), (0.72, 0.34, 0.51), M["chassi"], 0.0))
    for x in (-0.34, 0.34):
        partes.append(caixa("assento", (x - 0.22, -0.62, 0.50), (x + 0.22, -0.22, 0.60), M["banco"], 0.04))
        partes.append(solido_extrudado("encosto", [(-0.66, 0.58), (-0.58, 0.58), (-0.68, 0.98), (-0.76, 0.98)],
                                       x - 0.21, x + 0.21, M["banco"], 0.04))
    partes.append(caixa("painel", (-0.70, 0.28, 0.62), (0.70, 0.38, 0.78), M["chassi"], 0.02))
    partes.append(cilindro("coluna", (-0.34, 0.20, 0.74), 0.02, 0.22, "Y", M["chassi"], 8))
    volante = cilindro("volante", (-0.34, 0.10, 0.80), 0.17, 0.025, "Y", M["chassi"], 16)
    volante.rotation_euler = (math.radians(-25), 0, 0)
    partes.append(volante)

    # ---------------------------------------------- para-brisa baixo
    vid = Malha("vidros")
    for lado in (1, -1):
        x = lado * 0.68
        partes.append(cilindro("moldura", (x, 0.30, 0.94), 0.018, 0.34, "Z", M["cromo"], 8))
    partes.append(cilindro("moldura_topo", (0.0, 0.25, 1.11), 0.018, 1.38, "X", M["cromo"], 8))
    vid.face([(-0.66, 0.36, 0.78), (0.66, 0.36, 0.78), (0.66, 0.26, 1.10), (-0.66, 0.26, 1.10)], M["vidro"])
    vid.face([(0.66, 0.355, 0.78), (-0.66, 0.355, 0.78), (-0.66, 0.255, 1.10), (0.66, 0.255, 1.10)], M["vidro"])
    partes.append(vid.objeto())

    # ---------------------------------------------- santantônio
    for x in (-0.64, 0.64):
        partes.append(cilindro("santantonio", (x, -0.80, 0.90), 0.03, 0.56, "Z", M["tubo"], 10))
        reforco = cilindro("reforco", (x, -1.10, 0.92), 0.025, 0.66, "Y", M["tubo"], 10)
        reforco.rotation_euler = (math.radians(-38), 0, 0)
        partes.append(reforco)
    partes.append(cilindro("santantonio_topo", (0.0, -0.80, 1.18), 0.03, 1.31, "X", M["tubo"], 10))

    # ---------------------------------------------- frente
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.36, lado * 0.62))
        far.quad_frontal(x0, x1, 0.47, 0.61, YF + 0.003, M["farol"], espelhar_uv=(lado < 0))
        # aro cromado em relevo sobre o do desenho, por dentro da máscara dos
        # faróis personalizados (até y 1,893)
        anel_redondo(det, (lado * 0.49, 1.880, 0.54), 0.066, 0.056, 0.012, M["cromo"])
    det.quad_frontal(-0.18, 0.18, 0.56, 0.62, YF + 0.004, M["frente"])
    partes.append(caixa("parachoque_d", (-0.62, YF - 0.02, 0.34), (0.62, YF + 0.08, 0.38), M["cromo"], 0.015))
    for x in (-0.50, 0.50):
        partes.append(caixa("suporte_pc", (x - 0.02, YF - 0.06, 0.34), (x + 0.02, YF + 0.02, 0.38), M["cromo"], 0.0))
    partes.append(caixa("suporte_placa", (-0.215, YF + 0.003, 0.385), (0.215, YF + 0.012, 0.46), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.39, 0.455, YF + 0.014, M["placa"])

    # ---------------------------------------------- traseira e motor exposto
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.36, lado * 0.66))
        lan.quad_traseiro(x0, x1, 0.50, 0.62, yl, M["lanterna"], espelhar_uv=(lado < 0))
        # aros cromados em relevo nas duas lanternas redondas, por dentro da
        # máscara das personalizadas (até y -1,792)
        for x in (0.435, 0.579):
            anel_redondo(det, (lado * x, YT, 0.56), 0.055, 0.046, 0.009, M["cromo"], eixo_y=-1)
    partes.append(caixa("parachoque_t", (-0.62, YT - 0.08, 0.34), (0.62, YT + 0.02, 0.38), M["cromo"], 0.015))
    det.quad_traseiro(-0.20, 0.20, 0.40, 0.48, YT - 0.006, M["placa"])
    partes.append(caixa("motor", (-0.32, -1.62, 0.62), (0.32, -1.08, 0.80), M["motor"], 0.03))
    partes.append(caixa("ventoinha", (-0.22, -1.14, 0.72), (0.22, -0.98, 0.90), M["chassi"], 0.03))
    partes.append(cilindro("filtro", (0.0, -1.30, 0.86), 0.10, 0.08, "Z", M["cromo"], 14))
    for x in (-0.30, 0.30):
        partes.append(cilindro("cabecote", (x, -1.35, 0.72), 0.06, 0.40, "Y", M["motor"], 8))
    for x in (-0.14, 0.14):
        # abaixo do para-choque, para não tapar a placa
        partes.append(cilindro("escapamento", (x, YT - 0.06, 0.30), 0.035, 0.22, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais
    partes += caixa_lados("retrovisor", 0.70, 0.84, 0.28, 0.34, 0.86, 0.92, M["cromo"], 0.01)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.715, lado * 0.825))
        det.quad_traseiro(x0, x1, 0.872, 0.908, 0.276, M["vidro"])
    # tampa do porta-malas da frente, colada na lataria, com o bocal do
    # tanque cromado (o tanque fica na frente)
    for x in (0.45, -0.45):
        lataria.friso_topo(det, [(x, 0.47), (x, 1.80)], 0.008, M["junta"], desloc=0.002, passos=30)
    lataria.friso_topo(det, [(-0.45, 0.47), (0.45, 0.47)], 0.008, M["junta"], desloc=0.002, passos=8)
    loc, _ = lataria.topo(0.28, 1.05)
    partes.append(cilindro("tampa_tanque", (0.28, 1.05, loc.z + 0.004), 0.045, 0.014, "Z", M["cromo"], 20))
    partes.append(caixa("chassi", (-0.60, -1.65, 0.20), (0.60, 1.75, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.21,
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=3.80)
