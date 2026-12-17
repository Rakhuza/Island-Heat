"""Gera o Halvorsen Kingsnake, o cupê de luxo gigante da Halvorsen.

Cupê americano de duas portas do meio dos anos 70, enorme e pesado (um
"barco"): capô longo e plano com mascote, grade cromada alta em cascata,
dois faróis quadrados de cada lado em molduras cromadas, para-choques
cromados grossos com protetores de borracha, teto landau de vinil com
janelinha de ópera na coluna, saias cobrindo as rodas de trás, frisos
cromados, porta-malas comprido, lanternas largas e calotas raiadas com
pneus de faixa branca. Estilo PS2.

O estepe continental e os chifres texanos são peças de estilo (categoria
aerofólio). Usa o pneu do Sabiá.

    blender --background --python ferramentas/blender/carros/gerar_halvorsen_kingsnake.py [-- --previa]
    (ou: python gerar_halvorsen_kingsnake.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/halvorsen_kingsnake.glb
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "halvorsen_kingsnake"
COR_PINTURA = (0.50, 0.40, 0.24)    # champanhe metálico
RODA_X = 0.78
W = 0.90
Z_TETO = 1.30
YF = 2.42
YT = -2.42


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito: dois quadrados lado a lado em moldura cromada."""
    w, h = 160, 56
    img = nova_img(w, h, (0.84, 0.85, 0.87))
    yy, xx = np.mgrid[0:h, 0:w]
    for x0 in (6, 84):
        ret(img, x0, 5, x0 + 70, h - 5, (0.05, 0.05, 0.06))
        lente = (xx >= x0 + 4) & (xx < x0 + 66) & (yy >= 9) & (yy < h - 9)
        base = 0.64 + 0.26 * (1 - yy / h)
        img[lente, 0] = base[lente] * 0.95
        img[lente, 1] = base[lente] * 0.96
        img[lente, 2] = base[lente]
        img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.86
        d = np.hypot(xx - (x0 + 35), yy - 28)
        refl = lente & (d < 16)
        img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 16) * 0.25, 0, 1)
    return img


def tex_grade():
    """Grade alta em cascata: barras verticais cromadas finas e moldura grossa."""
    w, h = 96, 96
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for x in range(6, w - 6, 5):
        ret(img, x, 4, x + 2, h - 4, (0.78, 0.79, 0.81))
    for y in range(12, h - 6, 14):
        ret(img, 4, y, w - 4, y + 1, (0.55, 0.56, 0.58))
    ret(img, 0, 0, w, 5, (0.90, 0.91, 0.93))
    ret(img, 0, h - 5, w, h, (0.90, 0.91, 0.93))
    ret(img, 0, 0, 5, h, (0.90, 0.91, 0.93))
    ret(img, w - 5, 0, w, h, (0.90, 0.91, 0.93))
    return img


def tex_lanterna():
    """Lanterna direita larga, com filetes cromados horizontais e a ré por dentro."""
    w, h = 192, 40
    img = nova_img(w, h, (0.62, 0.04, 0.04))
    ret(img, 0, 0, w, 3, (0.86, 0.87, 0.89))
    ret(img, 0, h - 3, w, h, (0.86, 0.87, 0.89))
    for y in (13, 25):
        ret(img, 0, y, w, y + 2, (0.86, 0.87, 0.89))
    ret(img, 4, 4, 40, h - 4, (0.80, 0.80, 0.78))
    for y in (13, 25):
        ret(img, 4, y, 40, y + 2, (0.86, 0.87, 0.89))
    return img


def tex_painel_traseiro():
    w, h = 96, 40
    img = nova_img(w, h, (0.86, 0.87, 0.89))
    ret(img, 3, 3, w - 3, h - 3, (0.10, 0.08, 0.06))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot((xx - 47.5) * 0.9, yy - 19.5)
    img[d < 13] = (0.86, 0.80, 0.55, 1)
    img[d < 10] = (0.55, 0.06, 0.05, 1)
    img[(d < 10) & (np.abs(yy - 19.5) < 1.5)] = (0.86, 0.80, 0.55, 1)
    return img


def tex_vinil():
    rng = np.random.default_rng(75)
    n = 64
    img = nova_img(n, n, (0, 0, 0))
    tom = 0.86 + rng.random((n, n)) * 0.06
    img[..., 0] = tom
    img[..., 1] = tom * 0.97
    img[..., 2] = tom * 0.90
    return img


def tex_roda():
    """Calota raiada cromada, centro com o emblema e pneu de faixa branca larga."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[(r > 0.72) & (r < 0.88), :3] = (0.92, 0.92, 0.90)
    aro = r < 0.225 / 0.325
    img[aro, :3] = (0.20, 0.20, 0.22)
    raio = aro & (r > 0.20) & (np.abs(np.sin(18 * ang + r * 6)) < 0.35)
    img[raio, :3] = (0.86, 0.87, 0.89)
    img[aro & (r > 0.62), :3] = (0.90, 0.91, 0.93)
    img[r < 0.20, :3] = (0.88, 0.89, 0.91)
    img[r < 0.12, :3] = (0.55, 0.06, 0.05)
    return img


def tex_faixa_branca():
    """Flanco de faixa branca, o pneu dos carros de luxo dos anos 70."""
    n, h = 1024, 32
    img = nova_img(n, h, (0.045, 0.045, 0.047))
    ret(img, 0, 9, n, 24, (0.86, 0.86, 0.83))
    ret(img, 0, 3, n, 4, (0.07, 0.07, 0.072))
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("kingsnake_farol", tex_farol(), pasta),
        "grade": salvar_png("kingsnake_grade", tex_grade(), pasta),
        "lanterna": salvar_png("kingsnake_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("kingsnake_painel_traseiro", tex_painel_traseiro(), pasta),
        "vinil": salvar_png("kingsnake_vinil", tex_vinil(), pasta),
        "placa": salvar_png("kingsnake_placa", tex_placa("IHT-1975"), pasta),
        "marca": salvar_png("kingsnake_marca", tex_letreiro("HALVORSEN"), pasta),
        "modelo": salvar_png("kingsnake_letreiro", tex_letreiro("KINGSNAKE"), pasta),
        "roda": salvar_png("kingsnake_roda", tex_roda(), pasta),
        "pneu": salvar_png("kingsnake_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("kingsnake_flanco", tex_faixa_branca(), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.50, aspereza_pintura=0.25)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.5, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.8, 0.2, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.3, 0.15, T["lanterna"], emissao=0.25),
        "painel": material("painel_traseiro", (1, 1, 1), 0.7, 0.2, T["painel"]),
        "vinil": material("vinil", (1, 1, 1), 0.0, 0.7, T["vinil"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "marca": material("letreiro_halvorsen", (1, 1, 1), 1.0, 0.2, T["marca"], recorte=True),
        "modelo": material("letreiro_kingsnake", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.8, 0.2, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    def caixote(co):
        """Pontas quase sem afinar (é um caixote) e flanco que fecha pouco no alto."""
        if co.y > 2.20:
            t = min(1.0, (co.y - 2.20) / 0.22)
            co.x *= 1.0 - 0.02 * t * t
        if co.y < -2.20:
            t = min(1.0, (-2.20 - co.y) / 0.22)
            co.x *= 1.0 - 0.02 * t * t
        if co.z > 0.66 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.025 * (co.z - 0.66) / 0.28
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.05, 0.30), (YT, 0.40), (YT, 0.92), (YT + 0.03, 0.945),
        (-1.46, 0.945), (0.30, 0.90), (1.60, 0.885), (YF - 0.02, 0.88),
        (YF, 0.85), (YF, 0.44), (YF - 0.04, 0.30),
    ] + arco_caixa(EIXO_DIANT, 0.43, 0.30, pontos=15, expoente=3.2) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.43, 0.30, pontos=15, expoente=3.2))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.035, segmentos=3, ajuste=caixote, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine com teto landau
    cab = Cabine(0.90, Z_TETO, W * 0.965, W * 0.83)
    pb = [(0.30, 0.90), (-0.22, Z_TETO)]
    vt = [(-1.46, 0.945), (-1.08, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.04))

    vid = Malha("vidros")
    dlo = [(0.25, 0.925), (-0.20, 1.275), (-0.84, 1.275), (-0.84, 0.925)]
    cab.janela_lateral(vid, dlo, M["cromo"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.014, M["cromo"], 0.011, 0.004)
    cab.janela_lateral(vid, [(0.19, 0.94), (-0.19, 1.26), (-0.82, 1.26), (-0.82, 0.94)],
                       M["vidro"], 0.007)
    # Vinil na coluna larga e a janelinha de ópera por cima.
    cab.janela_lateral(vid, [(-0.86, 0.95), (-0.86, 1.30), (-1.08, 1.30), (-1.44, 0.95)],
                       M["vinil"], 0.005)
    cab.janela_lateral(vid, [(-0.93, 1.05), (-0.93, 1.19), (-1.10, 1.19), (-1.10, 1.05)],
                       M["cromo"], 0.008)
    cab.janela_lateral(vid, [(-0.945, 1.06), (-0.945, 1.18), (-1.085, 1.18), (-1.085, 1.06)],
                       M["vidro"], 0.011)
    cab.vidro_inclinado(vid, *pb, 0.045, 0.07, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.045, 0.07, 0.024, M["cromo"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.09, 0.13, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.09, 0.13, 0.024, M["cromo"], False)
    partes.append(vid.objeto())
    meia = W * 0.83 - 0.01
    partes.append(solido_extrudado("vinil_teto", [(-0.42, 1.296), (-0.42, 1.312), (-1.07, 1.312),
                                                  (-1.10, 1.296)], -meia, meia, M["vinil"], 0.008))
    partes.append(solido_extrudado("barra_landau", [(-0.40, 1.296), (-0.40, 1.316), (-0.44, 1.316),
                                                    (-0.44, 1.296)], -meia - 0.004, meia + 0.004,
                                   M["cromo"], 0.004))

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    far = Malha("farois")
    # Faróis num aro cromado em relevo, por dentro da máscara dos
    # personalizados (x 0,317-0,823, z 0,597-0,763, até y 2,433).
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.3225, lado * 0.8175))
        far.quad_frontal(x0, x1, 0.6025, 0.7575, YF + 0.003, M["farol"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.6025, 0.7575, YF, 0.011, 0.0025, M["cromo"])
    # Grade alta que sobe pelo capô (cascata) e o mascote.
    partes.append(caixa("grade_moldura", (-0.28, YF - 0.06, 0.46), (0.28, YF + 0.03, 0.905), M["cromo"], 0.015))
    det.quad_frontal(-0.26, 0.26, 0.48, 0.89, YF + 0.032, M["grade"])
    partes.append(caixa("mascote_base", (-0.03, YF - 0.10, 0.905), (0.03, YF - 0.02, 0.925), M["cromo"], 0.005))
    partes.append(caixa("mascote", (-0.008, YF - 0.09, 0.92), (0.008, YF - 0.03, 0.99), M["cromo"], 0.004))
    partes.append(caixa("parachoque_d", (-0.92, YF - 0.06, 0.36), (0.92, YF + 0.10, 0.52), M["cromo"], 0.032))
    for x in (-0.38, 0.38):
        partes.append(caixa("protetor_d", (x - 0.05, YF + 0.09, 0.37), (x + 0.05, YF + 0.13, 0.51), M["borracha"], 0.01))
    partes.append(caixa("avental", (-0.86, YF - 0.12, 0.24), (0.86, YF + 0.02, 0.37), M["pintura"], 0.03))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.56, lado * 0.80))
        det.quad_frontal(x0, x1, 0.40, 0.48, YF + 0.102, M["ambar"])
    partes.append(caixa("suporte_placa", (-0.215, YF + 0.02, 0.235), (0.215, YF + 0.03, 0.365), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.24, 0.36, YF + 0.032, M["placa"])

    # ---------------------------------------------- traseira
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.20, lado * 0.84))
        lan.quad_traseiro(x0, x1, 0.58, 0.72, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.20, 0.20, 0.58, 0.72, yl, M["painel"])
    det.quad_traseiro(-0.40, 0.40, 0.76, 0.81, yl, M["marca"])
    det.quad_traseiro(0.46, 0.80, 0.85, 0.89, yl, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.92, YT - 0.10, 0.38), (0.92, YT + 0.06, 0.54), M["cromo"], 0.032))
    for x in (-0.38, 0.38):
        partes.append(caixa("protetor_t", (x - 0.05, YT - 0.13, 0.39), (x + 0.05, YT - 0.09, 0.53), M["borracha"], 0.01))
    partes.append(caixa("saia_t", (-0.86, YT - 0.02, 0.24), (0.86, YT + 0.12, 0.39), M["pintura"], 0.03))
    partes.append(caixa("recesso_placa", (-0.22, YT - 0.03, 0.245), (0.22, YT - 0.01, 0.375), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.25, 0.37, YT - 0.032, M["placa"])
    for x in (-0.60, 0.60):
        partes.append(cilindro("escapamento", (x, YT + 0.04, 0.23), 0.035, 0.20, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais
    # juntas da porta (a de trás começa acima da saia da roda), do capô e do
    # porta-malas, coladas na lataria
    lataria.friso_lateral(det, [(0.295, 0.31), (0.295, 0.87)], 0.008, M["junta"], desloc=0.002, passos=60)
    lataria.friso_lateral(det, [(-0.865, 0.76), (-0.865, 0.89)], 0.008, M["junta"], desloc=0.002, passos=20)
    for x in (0.74, -0.74):
        lataria.friso_topo(det, [(x, 0.36), (x, 2.38)], 0.008, M["junta"], desloc=0.002, passos=40)
        lataria.friso_topo(det, [(x, -1.50), (x, -2.38)], 0.008, M["junta"], desloc=0.002, passos=20)
    for y in (0.36, -1.50):
        lataria.friso_topo(det, [(-0.74, y), (0.74, y)], 0.008, M["junta"], desloc=0.002, passos=10)
    # Saia sobre a roda de trás, com friso cromado na borda de baixo.
    yc = EIXO_TRAS
    partes += caixa_lados("saia_roda", W - 0.02, W + 0.004, yc - 0.44, yc + 0.44, 0.37, 0.75, M["pintura"], 0.012)
    partes += caixa_lados("saia_friso", W - 0.01, W + 0.008, yc - 0.44, yc + 0.44, 0.36, 0.385, M["cromo"], 0.004)
    # Friso cromado na cintura e na soleira.
    # (o friso da cintura fica colado: o flanco já fecha um pouco nessa altura)
    for y0, y1 in ((1.78, 2.40), (-2.38, 0.84)):
        lataria.friso_lateral(det, [(y0, 0.8675), (y1, 0.8675)], 0.016, M["cromo"], desloc=0.004, passos=6)
    for y0, y1 in ((1.76, 2.30), (-0.80, 0.84)):
        partes += caixa_lados("soleira", W - 0.02, W + 0.01, y0, y1, 0.25, 0.30, M["cromo"], 0.006)
    partes += caixa_lados("soleira", W - 0.02, W + 0.01, -2.36, -0.80, 0.25, 0.37, M["cromo"], 0.006)
    lataria.placa_lateral(det, -0.735, -0.545, 0.807, 0.853, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.72, -0.56, 0.82, 0.84, 0.010, M["cromo"], 0.005)
    partes += caixa_lados("retrovisor", 0.84, 0.99, 0.16, 0.28, 0.94, 1.02, M["cromo"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.855, lado * 0.975))
        det.quad_traseiro(x0, x1, 0.952, 1.008, 0.156, M["vidro"])
    lataria.placa_lateral(det, 2.18, 2.32, 0.60, 0.64, M["ambar"], 0.003, divisoes=(3, 2))
    lataria.placa_lateral(det, -2.32, -2.18, 0.60, 0.64, M["lanterna"], 0.003, divisoes=(3, 2))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.42, yc + 0.42, 0.18, 0.72, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.87, yc - 0.40, yc + 0.40, 0.71, 0.74, M["chassi"], 0.0)
    for x in (-0.42, 0.04):
        partes.append(caixa("limpador", (x, 0.26, 0.91), (x + 0.44, 0.29, 0.93), M["plastico"], 0.004))
    partes.append(cilindro("antena", (0.74, 2.05, 1.08), 0.004, 0.36, "Z", M["cromo"], 4))
    partes.append(caixa("chassi", (-0.72, -2.20, 0.20), (0.72, 2.20, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"],
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=5.0)
