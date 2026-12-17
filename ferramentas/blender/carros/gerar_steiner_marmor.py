"""Gera o Steiner Marmor, o cupê GT da Steiner.

Cupê alemão de duas portas do fim dos anos 70, comprido e de motor
dianteiro: capô longo, nariz de tubarão (a borda do capô avança sobre os
faróis), quatro faróis redondos com a grade cromada no meio, para-choques
cromados com friso de borracha, janelas sem coluna com molduras cromadas,
friso cromado na lateral, traseira curta com lanternas largas e STEINER
entre elas, escape duplo e rodas de raios finos polidos. Estilo PS2.

O teto de vinil e o kit esportivo (aba no porta-malas e defletor
dianteiro) são peças de estilo (categoria aerofólio). Usa o pneu do Sabiá.

    blender --background --python ferramentas/blender/carros/gerar_steiner_marmor.py [-- --previa]
    (ou: python gerar_steiner_marmor.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/steiner_marmor.glb
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "steiner_marmor"
COR_PINTURA = (0.22, 0.03, 0.05)    # vinho metálico
RODA_X = 0.78
W = 0.88
Z_TETO = 1.30
YF = 2.25        # face dos faróis; o capô avança até 2.33
YT = -2.30


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito: dois redondos (o de fora maior), aro cromado e fundo preto."""
    w, h = 160, 56
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    yy, xx = np.mgrid[0:h, 0:w]
    for cx, r in ((40, 25), (112, 22)):
        d = np.hypot(xx - cx, yy - 27.5)
        img[d < r] = (0.82, 0.83, 0.85, 1)
        lente = d < r - 3
        base = 0.62 + 0.28 * (1 - yy / h)
        img[lente, 0] = base[lente] * 0.95
        img[lente, 1] = base[lente] * 0.96
        img[lente, 2] = base[lente]
        img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.85
        refl = lente & (d < r * 0.5)
        img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / (r * 0.5)) * 0.3, 0, 1)
    return img


def tex_grade():
    """Grade cromada de lâminas horizontais com o nariz vertical e o emblema."""
    w, h = 192, 32
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for y in range(3, h - 2, 4):
        ret(img, 2, y, w - 2, y + 2, (0.78, 0.79, 0.81))
    ret(img, 0, 0, w, 2, (0.88, 0.89, 0.91))
    ret(img, 0, h - 2, w, h, (0.88, 0.89, 0.91))
    ret(img, 82, 0, 110, h, (0.06, 0.06, 0.07))
    for x in range(85, 108, 4):
        ret(img, x, 2, x + 2, h - 2, (0.82, 0.83, 0.85))
    ret(img, 82, 0, 84, h, (0.90, 0.91, 0.93))
    ret(img, 108, 0, 110, h, (0.90, 0.91, 0.93))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 95.5, yy - 15.5)
    img[d < 9] = (0.86, 0.87, 0.89, 1)
    img[d < 7] = (0.08, 0.12, 0.30, 1)
    img[(d < 7) & (np.abs(xx - 95.5) < 1.5)] = (0.88, 0.89, 0.91, 1)
    img[(d < 7) & (np.abs(yy - 15.5) < 1.5)] = (0.88, 0.89, 0.91, 1)
    return img


def tex_lanterna():
    """Lanterna direita larga, com nervuras; de dentro para fora: ré, freio, seta."""
    w, h = 192, 40
    img = nova_img(w, h, (0.05, 0.01, 0.01))
    ret(img, 3, 3, 40, h - 3, (0.80, 0.80, 0.78))
    ret(img, 43, 3, 150, h - 3, (0.62, 0.04, 0.04))
    ret(img, 153, 3, w - 3, h - 3, (0.75, 0.38, 0.06))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 5 == 0) & (yy > 2) & (yy < h - 2), :3] *= 0.65
    ret(img, 0, 0, w, 2, (0.82, 0.83, 0.85))
    ret(img, 0, h - 2, w, h, (0.82, 0.83, 0.85))
    return img


def tex_painel_traseiro():
    w, h = 256, 40
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    ret(img, 0, 0, w, 2, (0.82, 0.83, 0.85))
    ret(img, 0, h - 2, w, h, (0.82, 0.83, 0.85))
    x = (w - largura_texto("STEINER", 4, 3)) // 2
    texto(img, "STEINER", x, 6, 4, (0.86, 0.87, 0.89), 3)
    return img


def tex_roda():
    """Roda de raios finos polidos, aba cromada larga e calota com o emblema."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    aro = r < 0.225 / 0.325
    img[aro, :3] = (0.10, 0.10, 0.11)
    raio = aro & (r > 0.24) & (np.abs(np.sin(15 * ang)) < 0.30)
    img[raio, :3] = (0.80, 0.81, 0.83)
    img[aro & (r > 0.58), :3] = (0.90, 0.91, 0.93)
    img[aro & (r > 0.58) & (r < 0.61), :3] = (0.45, 0.46, 0.48)
    img[r < 0.24, :3] = (0.86, 0.87, 0.89)
    img[r < 0.14, :3] = (0.08, 0.12, 0.30)
    img[(r < 0.14) & ((np.abs(xx - c) < 2) | (np.abs(yy - c) < 2)), :3] = (0.88, 0.89, 0.91)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("marmor_farol", tex_farol(), pasta),
        "grade": salvar_png("marmor_grade", tex_grade(), pasta),
        "lanterna": salvar_png("marmor_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("marmor_painel_traseiro", tex_painel_traseiro(), pasta),
        "placa": salvar_png("marmor_placa", tex_placa("IHT-1978"), pasta),
        "modelo": salvar_png("marmor_letreiro", tex_letreiro("MARMOR 3.5"), pasta),
        "roda": salvar_png("marmor_roda", tex_roda(), pasta),
        "pneu": salvar_png("marmor_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("marmor_flanco", tex_flanco("VALCORSA GT 205-70 R14"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.45, aspereza_pintura=0.25)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.8, 0.2, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.2, 0.15, T["lanterna"], emissao=0.25),
        "painel": material("painel_traseiro", (1, 1, 1), 0.4, 0.25, T["painel"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "modelo": material("letreiro_marmor", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.8, 0.2, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    def afinar(co):
        """Pontas levemente afinadas em planta; o flanco sobe quase reto."""
        if co.y > 2.05:
            t = min(1.0, (co.y - 2.05) / 0.28)
            co.x *= 1.0 - 0.04 * t * t
        if co.y < -2.05:
            t = min(1.0, (-2.05 - co.y) / 0.25)
            co.x *= 1.0 - 0.04 * t * t
        if co.z > 0.64 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.035 * (co.z - 0.64) / 0.26
        return co

    # ---------------------------------------------- carroceria inferior
    # Capô longo e baixo; a borda avança sobre os faróis (nariz de tubarão).
    perfil = sem_repetidos([
        (YT + 0.05, 0.30), (YT, 0.40), (YT, 0.86), (YT + 0.04, 0.90),
        (-1.62, 0.905), (0.32, 0.86), (1.40, 0.815), (2.20, 0.775), (2.33, 0.755),
        (2.335, 0.725), (YF, 0.71), (YF, 0.46), (YF - 0.04, 0.30),
    ] + arco_caixa(EIXO_DIANT, 0.43, 0.30, pontos=15, expoente=2.6) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.43, 0.30, pontos=15, expoente=2.6))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.04, segmentos=3, ajuste=afinar, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine de 2 portas, sem coluna
    cab = Cabine(0.86, Z_TETO, W * 0.965, W * 0.80)
    pb = [(0.32, 0.86), (-0.22, Z_TETO)]
    vt = [(-1.62, 0.905), (-0.98, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.04))

    vid = Malha("vidros")
    # Moldura cromada inteira e, por dentro, os dois vidros separados só por um filete.
    dlo = [(0.27, 0.885), (-0.20, 1.275), (-0.97, 1.275), (-1.50, 0.925)]
    cab.janela_lateral(vid, dlo, M["cromo"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.014, M["cromo"], 0.011, 0.004)
    cab.janela_lateral(vid, [(0.20, 0.905), (-0.19, 1.255), (-0.74, 1.255), (-0.74, 0.905)],
                       M["vidro"], 0.007)
    cab.janela_lateral(vid, [(-0.775, 0.905), (-0.775, 1.255), (-0.96, 1.255), (-1.38, 0.94)],
                       M["vidro"], 0.007)
    cab.vidro_inclinado(vid, *pb, 0.045, 0.07, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.045, 0.07, 0.024, M["cromo"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.06, 0.08, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.06, 0.08, 0.024, M["cromo"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.42, lado * 0.82))
        far.quad_frontal(x0, x1, 0.565, 0.705, YF + 0.003, M["farol"], espelhar_uv=(lado < 0))
        # aro cromado em relevo em cada farol redondo, por dentro da máscara
        # dos personalizados (x 0,417-0,823, z 0,562-0,708, até y 2,263)
        # (na textura: o de fora, maior, a 0,72 m do centro; o de dentro a 0,54)
        for xc, r in ((0.72, 0.0635), (0.54, 0.056)):
            anel_redondo(det, (lado * xc, YF, 0.636), r, r - 0.008, 0.010, M["cromo"])
    det.quad_frontal(-0.40, 0.40, 0.565, 0.705, YF + 0.002, M["grade"])
    # Para-choque cromado com friso de borracha; abaixo, o avental e os piscas.
    partes.append(caixa("parachoque_d", (-0.87, 2.24, 0.40), (0.87, 2.37, 0.50), M["cromo"], 0.03))
    partes.append(caixa("borracha_d", (-0.80, 2.36, 0.435), (0.80, 2.376, 0.465), M["borracha"], 0.004))
    partes.append(caixa("avental", (-0.84, 2.14, 0.22), (0.84, 2.29, 0.41), M["pintura"], 0.03))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.56, lado * 0.78))
        det.quad_frontal(x0, x1, 0.30, 0.36, 2.292, M["ambar"])
    partes.append(caixa("suporte_placa", (-0.215, 2.368, 0.20), (0.215, 2.376, 0.33), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.205, 0.325, 2.378, M["placa"])

    # ---------------------------------------------- traseira
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.30, lado * 0.84))
        lan.quad_traseiro(x0, x1, 0.65, 0.80, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.30, 0.30, 0.65, 0.80, yl, M["painel"])
    det.quad_traseiro(0.50, 0.80, 0.825, 0.86, yl, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.87, -2.37, 0.42), (0.87, -2.26, 0.52), M["cromo"], 0.03))
    partes.append(caixa("borracha_t", (-0.80, -2.376, 0.455), (0.80, -2.366, 0.485), M["borracha"], 0.004))
    partes.append(caixa("saia_t", (-0.84, -2.32, 0.22), (0.84, -2.20, 0.43), M["pintura"], 0.03))
    partes.append(caixa("recesso_placa", (-0.22, -2.31, 0.54), (0.22, -2.29, 0.645), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.535, 0.645, -2.312, M["placa"])
    for x in (-0.50, 0.50):
        partes.append(cilindro("escapamento", (x, -2.26, 0.25), 0.036, 0.22, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais
    # juntas da porta, do capô e do porta-malas, coladas na lataria
    for y in (0.315, -0.80):
        lataria.friso_lateral(det, [(y, 0.30), (y, 0.84)], 0.008, M["junta"], desloc=0.002, passos=60)
    for x in (0.70, -0.70):
        lataria.friso_topo(det, [(x, 0.40), (x, 2.28)], 0.008, M["junta"], desloc=0.002, passos=40)
        lataria.friso_topo(det, [(x, -1.66), (x, -2.24)], 0.008, M["junta"], desloc=0.002, passos=20)
    for y in (0.40, -1.66):
        lataria.friso_topo(det, [(-0.70, y), (0.70, y)], 0.008, M["junta"], desloc=0.002, passos=10)
    # Friso cromado na altura das maçanetas, cortado nas caixas de roda.
    for y0, y1 in ((1.76, 2.22), (-0.79, 0.84), (-2.26, -1.71)):
        partes += caixa_lados("friso", W - 0.01, W + 0.012, y0, y1, 0.60, 0.62, M["cromo"], 0.004)
    partes += caixa_lados("soleira", W - 0.02, W + 0.01, -0.78, 0.83, 0.24, 0.29, M["cromo"], 0.006)
    lataria.placa_lateral(det, -0.675, -0.485, 0.777, 0.823, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.66, -0.50, 0.79, 0.81, 0.010, M["cromo"], 0.005)
    partes += caixa_lados("retrovisor", 0.82, 0.99, 0.18, 0.30, 0.90, 0.98, M["cromo"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.835, lado * 0.975))
        det.quad_traseiro(x0, x1, 0.912, 0.968, 0.176, M["vidro"])
    lataria.placa_lateral(det, 2.02, 2.12, 0.66, 0.69, M["ambar"], 0.003, divisoes=(2, 2))
    # tampa do tanque, do lado direito
    lataria.placa_lateral(det, -2.06, -1.93, 0.66, 0.77, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -2.053, -1.937, 0.667, 0.763, M["pintura"], 0.003, uv=False, lados=(1,))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.42, yc + 0.42, 0.18, 0.72, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.86, yc - 0.40, yc + 0.40, 0.71, 0.74, M["chassi"], 0.0)
    for x in (-0.40, 0.06):
        partes.append(caixa("limpador", (x, 0.26, 0.87), (x + 0.44, 0.29, 0.89), M["plastico"], 0.004))
    # Emblema no capô e antena no paralama.
    partes.append(cilindro("emblema", (0.0, 2.26, 0.775), 0.035, 0.012, "Z", M["cromo"], 12))
    partes.append(cilindro("antena", (0.70, -1.95, 1.08), 0.004, 0.36, "Z", M["cromo"], 4))
    partes.append(caixa("chassi", (-0.72, -2.10, 0.20), (0.72, 2.10, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"],
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.7)
