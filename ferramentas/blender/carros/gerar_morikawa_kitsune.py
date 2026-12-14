"""Gera o Morikawa Kitsune, o hatch esportivo da Morikawa.

Hatch japonês de 3 portas e tração dianteira do fim dos anos 80, baixo e de
giro alto: capô curto e baixo, faróis finos e largos rentes à carroceria,
fenda de grade com o emblema, cintura em cunha, teto longo que desce num
vidro traseiro bem deitado até a aba integrada, a janelinha vertical na
traseira entre a aba e as lanternas, para-choques e saias cinza-grafite,
DOHC 16V nas portas, escape lateral e rodas de liga tipo turbina.
Sai de fábrica vermelho. Estilo PS2.

Usa o pneu do Sabiá. A asa de teto e o kit de pista são peças de estilo, na
categoria aerofólio.

    blender --background --python ferramentas/blender/carros/gerar_morikawa_kitsune.py [-- --previa]
    (ou: python gerar_morikawa_kitsune.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/morikawa_kitsune.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "morikawa_kitsune"
COR_PINTURA = (0.72, 0.05, 0.04)    # vermelho
CINZA = (0.20, 0.21, 0.22)          # para-choques e saias
RODA_X = 0.76
W = 0.82
Z_TETO = 1.28
YF = 2.04                           # face da frente
YT = -1.84                          # face de trás


# ------------------------------------------------------------------ texturas

def emblema(img, cx, cy, r, fundo=(0.80, 0.81, 0.83), letra=(0.65, 0.04, 0.03)):
    """Emblema da Morikawa: um M de três picos (montanhas) num círculo."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - cx, yy - cy)
    img[d < r] = (*fundo, 1.0)
    img[d < r * 0.82] = (0.05, 0.05, 0.06, 1.0)
    # três picos: dois triângulos laterais e um do meio, mais alto
    for px, alt in ((-0.42, 0.45), (0.0, 0.62), (0.42, 0.45)):
        topo = cy + r * (0.40 - alt)
        base = cy + r * 0.42
        meia = r * 0.30
        dentro = (yy >= topo) & (yy <= base) & \
            (np.abs(xx - (cx + px * r)) <= (yy - topo) / max(base - topo, 1) * meia)
        img[dentro & (d < r * 0.82)] = (*letra, 1.0)


def tex_farol():
    """Farol direito fino e largo: refletor com dois focos e o pisca por fora."""
    w, h = 128, 32
    img = nova_img(w, h, (0.04, 0.04, 0.045))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx >= 3) & (xx < 100) & (yy >= 3) & (yy < h - 3)
    base = 0.66 + 0.25 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & (xx % 4 == 0), :3] *= 0.85
    for cx in (28, 70):
        d = np.hypot(xx - cx, (yy - 16) * 1.8)
        b = lente & (d < 18)
        img[b, :3] = np.clip(img[b, :3] + (1 - d[b, None] / 18) * 0.35, 0, 1)
    ret(img, 103, 3, w - 3, h - 3, (0.92, 0.46, 0.05))
    return img


def tex_grade():
    """Fenda fina de grade com o emblema no meio."""
    w, h = 192, 32
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for y in range(5, h - 4, 6):
        ret(img, 3, y, w - 3, y + 2, (0.16, 0.16, 0.17))
    emblema(img, 96, 16, 14)
    return img


def tex_lanterna():
    """Lanterna direita larga: ré por dentro, freio e seta por fora, frisos."""
    w, h = 128, 40
    img = nova_img(w, h, (0.05, 0.05, 0.05))
    ret(img, 3, 3, 30, h - 3, (0.82, 0.82, 0.80))
    ret(img, 33, 3, 100, h - 3, (0.72, 0.04, 0.03))
    ret(img, 103, 3, w - 3, h - 3, (0.92, 0.45, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((yy % 6) == 0) & (yy > 2) & (yy < h - 2), :3] *= 0.6
    return img


def tex_painel_traseiro():
    """Painel preto entre as lanternas, com MORIKAWA."""
    w, h = 192, 40
    img = nova_img(w, h, (0.04, 0.04, 0.045))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 6) == 0, :3] = (0.08, 0.08, 0.09)
    x = (w - largura_texto("MORIKAWA", 3, 2)) // 2
    texto(img, "MORIKAWA", x, 10, 3, (0.80, 0.80, 0.82), 2)
    return img


def tex_roda():
    """Roda de liga cinza tipo turbina: disco quase liso com aletas curvas."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    aro = r < 0.225 / 0.325
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[aro, :3] = (0.58, 0.59, 0.61)
    aletas = aro & (r > 0.28) & (r < 0.60) & (np.sin(ang * 10 + r * 9) > 0.55)
    img[aletas, :3] = (0.10, 0.10, 0.11)
    img[aro & (r > 0.64), :3] = (0.72, 0.73, 0.75)
    furos = (r > 0.16) & (r < 0.22) & (np.cos(ang * 4) > 0.8)
    img[furos, :3] = (0.12, 0.12, 0.13)
    img[r < 0.10, :3] = (0.65, 0.04, 0.03)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("kitsune_farol", tex_farol(), pasta),
        "grade": salvar_png("kitsune_grade", tex_grade(), pasta),
        "lanterna": salvar_png("kitsune_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("kitsune_painel_traseiro", tex_painel_traseiro(), pasta),
        "placa": salvar_png("kitsune_placa", tex_placa("IHT-1988"), pasta),
        "modelo": salvar_png("kitsune_letreiro", tex_letreiro("KITSUNE"), pasta),
        "dohc": salvar_png("kitsune_dohc", tex_letreiro("DOHC 16V", 4, (0.55, 0.56, 0.58)), pasta),
        "roda": salvar_png("kitsune_roda", tex_roda(), pasta),
        "pneu": salvar_png("kitsune_pneu", tex_pneu(), pasta),
    }
    M = materiais_basicos(COR_PINTURA)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.3, 0.5, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "painel": material("painel_traseiro", (1, 1, 1), 0.2, 0.3, T["painel"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "modelo": material("letreiro_kitsune", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "dohc": material("letreiro_dohc", (1, 1, 1), 0.3, 0.4, T["dohc"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.4, 0.4, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "cinza": material("plastico_grafite", CINZA, 0.1, 0.6),
    })

    partes = []

    def arredondar(co):
        if co.y > 1.80:
            t = (co.y - 1.80) / 0.24
            co.x *= 1.0 - 0.06 * t * t
        if co.y < -1.60:
            t = (-1.60 - co.y) / 0.24
            co.x *= 1.0 - 0.03 * t * t
        if co.z > 0.60 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.035 * (co.z - 0.60) / 0.26
        return co

    # ---------------------------------------------- carroceria inferior (cintura em cunha)
    perfil = sem_repetidos([
        (YT + 0.04, 0.32), (YT + 0.01, 0.42), (YT, 0.80), (YT + 0.04, 0.86),   # traseira
        (-1.70, 0.865), (0.55, 0.80),                                         # cintura
        (1.40, 0.74), (1.95, 0.665), (2.02, 0.62),                            # capô baixo
        (YF, 0.46), (YF - 0.04, 0.32),                                        # frente
    ] + arco_caixa(EIXO_DIANT, 0.38, 0.31, expoente=2.4) + [(0.86, 0.25), (-0.82, 0.25)]
        + arco_caixa(EIXO_TRAS, 0.40, 0.31, expoente=2.4))
    partes.append(solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                   chanfro=0.045, segmentos=2, ajuste=arredondar))

    # ---------------------------------------------- cabine de 3 portas, teto longo
    cab = Cabine(0.80, Z_TETO, W * 0.965, W * 0.80)
    pb = [(0.55, 0.80), (-0.10, Z_TETO)]
    vt = [(-1.72, 0.865), (-0.80, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.045))

    vid = Malha("vidros")
    cab.janela_lateral(vid, [(0.50, 0.83), (-0.06, 1.245), (-0.82, 1.245), (-1.58, 0.88)],
                       M["plastico"], 0.004)
    cab.janela_lateral(vid, [(0.44, 0.85), (-0.04, 1.22), (-0.70, 1.22), (-0.70, 0.85)],
                       M["vidro"], 0.008)
    cab.janela_lateral(vid, [(-0.78, 0.86), (-0.78, 1.20), (-0.86, 1.20), (-1.44, 0.89)],
                       M["vidro"], 0.008)
    cab.vidro_inclinado(vid, *pb, 0.02, 0.05, M["plastico"], 0.004, True)
    cab.vidro_inclinado(vid, *pb, 0.05, 0.08, M["vidro"], 0.008, True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.05, 0.07, M["plastico"], 0.004, False)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.09, 0.11, M["vidro"], 0.008, False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.30, lado * 0.78))
        far.quad_frontal(x0, x1, 0.50, 0.585, YF + 0.004, M["farol"], espelhar_uv=(lado < 0))
    det.quad_frontal(-0.28, 0.28, 0.505, 0.58, YF + 0.003, M["grade"])
    partes.append(caixa("parachoque_d", (-0.84, 1.98, 0.27), (0.84, 2.13, 0.48), M["cinza"], 0.04))
    partes.append(caixa("tomada_d", (-0.46, 2.10, 0.29), (0.46, 2.134, 0.37), M["chassi"], 0.008))
    partes.append(caixa("labio_d", (-0.80, 2.00, 0.24), (0.80, 2.14, 0.275), M["chassi"], 0.01))
    partes.append(caixa("suporte_placa", (-0.215, 2.125, 0.385), (0.215, 2.135, 0.465), M["chassi"], 0.002))
    det.quad_frontal(-0.20, 0.20, 0.39, 0.46, 2.137, M["placa"])

    # ---------------------------------------------- traseira: janelinha vertical e lanternas
    yl = YT - 0.004
    partes.append(caixa("aba_integrada", (-0.79, YT - 0.03, 0.835), (0.79, -1.66, 0.885), M["pintura"], 0.02))
    det.quad_traseiro(-0.66, 0.66, 0.67, 0.815, yl, M["plastico"])
    det.quad_traseiro(-0.63, 0.63, 0.685, 0.80, yl - 0.002, M["vidro"])
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.42, lado * 0.80))
        lan.quad_traseiro(x0, x1, 0.53, 0.645, yl, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.42, 0.42, 0.53, 0.645, yl, M["painel"])
    det.quad_traseiro(0.46, 0.76, 0.495, 0.522, yl - 0.002, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.84, -1.94, 0.27), (0.84, -1.80, 0.48), M["cinza"], 0.04))
    partes.append(caixa("recesso_placa", (-0.22, -1.945, 0.31), (0.22, -1.90, 0.44), M["chassi"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.32, 0.43, -1.947, M["placa"])
    partes.append(cilindro("escapamento", (0.55, -1.88, 0.24), 0.032, 0.16, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais (3 portas) e saias cinza
    partes += caixa_lados("vinco", W - 0.03, W + 0.006, 0.505, 0.515, 0.33, 0.80, M["chassi"], 0.0)
    partes += caixa_lados("vinco_t", W - 0.03, W + 0.006, -0.775, -0.765, 0.33, 0.86, M["chassi"], 0.0)
    partes += caixa_lados("macaneta", W - 0.04, W + 0.004, -0.72, -0.60, 0.76, 0.78, M["plastico"], 0.005)
    for y0, y1 in ((-1.82, -1.68), (-0.82, 0.86), (1.72, 2.00)):
        partes += caixa_lados("saia", W - 0.02, W + 0.02, y0, y1, 0.25, 0.40, M["cinza"], 0.012)
    for lado in (1, -1):                              # DOHC 16V nas portas
        x = lado * (W + 0.008)
        # lido da esquerda para a direita dos dois lados (de trás para a frente à direita)
        pts = [(x, -0.08, 0.43), (x, 0.32, 0.43), (x, 0.32, 0.475), (x, -0.08, 0.475)]
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if lado < 0:
            pts = [(x, 0.32, 0.43), (x, -0.08, 0.43), (x, -0.08, 0.475), (x, 0.32, 0.475)]
        det.face(pts, M["dohc"], uvs)
    partes += caixa_lados("retrovisor", 0.78, 0.95, 0.38, 0.48, 0.84, 0.93, M["chassi"], 0.02)
    partes += caixa_lados("pisca_lat", W - 0.06, W + 0.003, 1.80, 1.88, 0.56, 0.59, M["vidro"], 0.004)
    for yc, z_teto in ((EIXO_DIANT, 0.665), (EIXO_TRAS, 0.68)):
        partes += caixa_lados("paralama_int", 0.58, 0.60, yc - 0.38, yc + 0.38, 0.18, z_teto, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.58, 0.78, yc - 0.34, yc + 0.34, z_teto, z_teto + 0.025,
                              M["chassi"], 0.0)
    for x in (-0.38, 0.06):
        partes.append(caixa("limpador", (x, 0.50, 0.81), (x + 0.40, 0.53, 0.83), M["plastico"], 0.004))
    partes.append(caixa("chassi", (-0.70, -1.70, 0.20), (0.70, 1.90, 0.25), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"])


if __name__ == "__main__":
    executar(NOME, construir, comprimento=3.9)
