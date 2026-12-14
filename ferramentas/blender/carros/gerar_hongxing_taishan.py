"""Gera o Hongxing Taishan, a limusine oficial da Hongxing.

Limusine chinesa de 4 portas dos anos 70, com V8 e tração traseira, feita
para levar autoridades: enorme, alta e solene, preta com muito cromo. Grade
grande em leque com a estrela vermelha no alto, dois faróis redondos de cada
lado em molduras cromadas, mascote com bandeirinha vermelha no capô,
retrovisores nos para-lamas, para-choques cromados maciços com garras,
friso cromado de ponta a ponta, três janelas de cada lado com cortinas
creme nas de trás, pequenas barbatanas na traseira com lanternas verticais
"de palácio" e calotas cromadas com pneus de faixa branca. Estilo PS2.

Com o entre-eixos comum a todos os carros, os balanços na frente e atrás
são longos. Usa o pneu do Sabiá. As bandeirinhas nos para-lamas e os
alto-falantes de comitiva são peças de estilo, na categoria aerofólio.

    blender --background --python ferramentas/blender/carros/gerar_hongxing_taishan.py [-- --previa]
    (ou: python gerar_hongxing_taishan.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/hongxing_taishan.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
from gerar_hongxing_huashan import DOURADO, VERMELHO_ESTRELA, estrela  # noqa: E402

NOME = "hongxing_taishan"
COR_PINTURA = (0.025, 0.025, 0.03)  # preto
RODA_X = 0.78
W = 0.92
Z_CINT = 0.93
Z_TETO = 1.52
YF = 2.50                           # face da frente
YT = -2.72                          # face de trás
CROMO_TEX = (0.80, 0.81, 0.83)
CREME = (0.86, 0.82, 0.68)


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Faróis do lado direito: dois redondos, cada um na sua moldura cromada."""
    w, h = 128, 64
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    yy, xx = np.mgrid[0:h, 0:w]
    for cx in (32, 96):
        d = np.hypot(xx - cx, yy - 32)
        img[d < 31, :3] = CROMO_TEX
        img[(d < 31) & (d > 28) & (yy > 32), :3] = (0.55, 0.56, 0.58)
        img[d < 26, :3] = (0.25, 0.25, 0.27)
        lente = d < 24
        base = 0.72 + 0.2 * (1 - yy / h)
        img[lente, 0] = base[lente] * 0.95
        img[lente, 1] = base[lente] * 0.96
        img[lente, 2] = base[lente]
        img[lente & ((np.round(d) % 6) == 0), :3] *= 0.82
        img[lente & (np.hypot(xx - cx + 7, yy - 24) < 7), :3] = 1.0
    return img


def tex_grade():
    """Grade em leque: lâminas cromadas verticais que se abrem para baixo,
    numa moldura trapezoidal, com a estrela vermelha no alto."""
    w, h = 192, 128
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    yy, xx = np.mgrid[0:h, 0:w]
    c = (w - 1) / 2
    meia = 70 + 24 * (yy / h)                       # mais larga embaixo
    dentro = np.abs(xx - c) < meia
    img[~dentro] = (0.02, 0.02, 0.025, 1)
    # lâminas: retas que saem de um ponto acima da grade
    ang = np.arctan2(xx - c, yy + 160)
    laminas = dentro & (np.abs(np.sin(ang * 120)) < 0.45)
    img[laminas, :3] = (0.66, 0.67, 0.69)
    img[laminas & (np.sin(ang * 120) > 0), :3] = (0.88, 0.89, 0.91)
    borda = dentro & ((np.abs(xx - c) > meia - 5) | (yy < 5) | (yy > h - 6))
    img[borda, :3] = CROMO_TEX
    d = np.hypot(xx - c, yy - 22)
    img[d < 17, :3] = CROMO_TEX
    img[d < 14, :3] = VERMELHO_ESTRELA
    estrela(img, c + 0.5, 23, 11, DOURADO)
    return img


def tex_lanterna():
    """Lanterna vertical "de palácio": freio vermelho comprido em moldura
    cromada, com a seta âmbar embaixo e frisos horizontais."""
    w, h = 32, 128
    img = nova_img(w, h, CROMO_TEX)
    ret(img, 3, 3, w - 3, h - 3, (0.05, 0.05, 0.05))
    ret(img, 5, 5, w - 5, 96, (0.74, 0.04, 0.03))
    ret(img, 5, 99, w - 5, h - 5, (0.92, 0.45, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((yy % 12) == 0) & (yy > 5) & (yy < 96), :3] = CROMO_TEX
    brilho = (xx > 5) & (xx < 11) & (yy > 5) & (yy < h - 5)
    img[brilho, :3] = np.clip(img[brilho, :3] * 1.3, 0, 1)
    return img


def tex_cortina():
    """Vidro escuro com a cortina creme franzida, aberta no meio."""
    w, h = 128, 64
    img = nova_img(w, h, (0.03, 0.045, 0.06))
    yy, xx = np.mgrid[0:h, 0:w]
    for x0, x1 in ((0, 44), (84, w)):
        faixa = (xx >= x0) & (xx < x1)
        prega = 0.80 + 0.2 * np.cos(xx * 0.9)
        img[faixa, 0] = CREME[0] * prega[faixa]
        img[faixa, 1] = CREME[1] * prega[faixa]
        img[faixa, 2] = CREME[2] * prega[faixa]
    ret(img, 0, 0, w, 4, (0.70, 0.66, 0.52))         # varão
    ret(img, 40, 30, 48, 36, (0.75, 0.62, 0.25))      # prendedores
    ret(img, 80, 30, 88, 36, (0.75, 0.62, 0.25))
    return img


def tex_roda():
    """Calota cromada lisa e funda, centro vermelho, pneu de faixa branca."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[(r > 0.74) & (r < 0.90), :3] = (0.92, 0.92, 0.90)
    aro = r < 0.225 / 0.325
    luz = np.clip(0.98 - 0.4 * r - 0.18 * (yy - c) / c, 0.45, 1.0)
    img[aro, 0] = luz[aro] * 0.86
    img[aro, 1] = luz[aro] * 0.87
    img[aro, 2] = luz[aro] * 0.90
    img[aro & (r > 0.58) & (r < 0.62), :3] = (0.40, 0.40, 0.42)
    img[r < 0.18, :3] = VERMELHO_ESTRELA
    img[r < 0.06, :3] = DOURADO
    return img


def tex_flanco_faixa(texto_flanco="CAICARA 7.60-15"):
    """Flanco com a faixa branca larga perto do aro e as letras em relevo
    na borracha preta, por fora da faixa (U = volta, V = do aro para fora)."""
    n, h = 1024, 32
    while largura_texto(texto_flanco, 2) + 60 > n // 2:
        n *= 2
    img = nova_img(n, h, (0.045, 0.045, 0.047))
    ret(img, 0, 1, n, 15, (0.90, 0.90, 0.88))
    ret(img, 0, 15, n, 16, (0.30, 0.30, 0.30))
    for x0 in (40, 40 + n // 2):
        texto(img, texto_flanco, x0, 18, 2, (0.13, 0.13, 0.135))
    return img


# ------------------------------------------------------------------ o carro

def janela_com_uv(cab, malha, pts_yz, m, desloc):
    """Como Cabine.janela_lateral, mas com UV pelo retângulo que envolve a
    janela (para a textura da cortina aparecer inteira, de frente para trás)."""
    ys = [y for y, _ in pts_yz]
    zs = [z for _, z in pts_yz]
    y0, y1, z0, z1 = min(ys), max(ys), min(zs), max(zs)
    for lado in (1, -1):
        p3 = [(lado * (cab.meia(z) + desloc), y, z) for y, z in pts_yz]
        # u cresce para trás dos dois lados (a cortina é simétrica)
        uvs = [((y1 - y) / (y1 - y0), (z - z0) / (z1 - z0)) for y, z in pts_yz]
        if lado == 1:
            malha.face(p3, m, uvs)
        else:
            malha.face(list(reversed(p3)), m, list(reversed(uvs)))


def vidro_traseiro_com_uv(cab, malha, baixo, cima, margem_t, margem_s, m, desloc):
    """Vidro traseiro como Cabine.vidro_inclinado(frente=False), com UV."""
    b = Vector((0, *baixo))
    c = Vector((0, *cima))
    sobe = c - b
    normal = Vector((0, sobe.z, -sobe.y)).normalized()
    if normal.y > 0:
        normal = -normal

    def ponto(t, s_):
        p = b.lerp(c, t)
        return Vector((s_ * cab.meia(p.z), p.y, p.z)) + normal * desloc

    t0, t1 = margem_t, 1 - margem_t
    s0 = 1 - margem_s
    pts = [ponto(t0, -s0), ponto(t0, s0), ponto(t1, s0 * 0.98), ponto(t1, -s0 * 0.98)]
    malha.face(pts, m, [(0, 0), (1, 0), (1, 1), (0, 1)])


def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("taishan_farol", tex_farol(), pasta),
        "grade": salvar_png("taishan_grade", tex_grade(), pasta),
        "lanterna": salvar_png("taishan_lanterna", tex_lanterna(), pasta),
        "cortina": salvar_png("taishan_cortina", tex_cortina(), pasta),
        "placa": salvar_png("taishan_placa", tex_placa("IHT-1972"), pasta),
        "nome": salvar_png("taishan_letreiro_hongxing", tex_letreiro("HONGXING"), pasta),
        "modelo": salvar_png("taishan_letreiro", tex_letreiro("TAISHAN V8"), pasta),
        "roda": salvar_png("taishan_roda", tex_roda(), pasta),
        "pneu": salvar_png("taishan_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("taishan_flanco", tex_flanco_faixa(), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.45, aspereza_pintura=0.22)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.7, 0.25, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "cortina": material("vidro_cortina", (1, 1, 1), 0.2, 0.4, T["cortina"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_hongxing", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_taishan", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.6, 0.3, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "bandeira": material("bandeira_vermelha", (0.75, 0.05, 0.04), 0.0, 0.6),
        "ambar": material("pisca_lateral", (0.92, 0.45, 0.05), 0.1, 0.3),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.004, 0.004, 0.005), 0.0, 0.8),
        "espelho": material("espelho", (0.55, 0.58, 0.62), 1.0, 0.04),
    })

    partes = []

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (-2.64, 0.30), (-2.70, 0.40), (YT, 0.86), (-2.69, 0.905),      # traseira
        (-1.78, Z_CINT),                                              # porta-malas
        (0.72, Z_CINT),                                               # cintura
        (1.70, 0.925), (2.40, 0.90), (2.48, 0.87),                    # capô longo
        (YF, 0.46), (2.45, 0.31),                                     # frente
    ] + arco_caixa(EIXO_DIANT, 0.43, 0.30, pontos=15, expoente=2.4)
        + [(0.84, 0.25), (-0.80, 0.25)]
        + arco_caixa(EIXO_TRAS, 0.43, 0.30, pontos=15, expoente=2.4))

    def ajuste_inferior(co):
        if co.y > 2.25:
            t = (co.y - 2.25) / 0.25
            co.x *= 1.0 - 0.04 * t * t
        if co.y < -2.45:
            t = (-2.45 - co.y) / 0.27
            co.x *= 1.0 - 0.02 * t * t
        if co.z > 0.72 and abs(co.x) > 0.5:
            co.x *= 1.0 - 0.03 * (co.z - 0.72) / 0.21
        return co

    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.045, segmentos=3, ajuste=ajuste_inferior, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # barbatanas sobre os para-lamas de trás
    barbatana = [(-1.70, Z_CINT - 0.06), (YT, Z_CINT - 0.06), (YT, 1.00), (-2.56, 1.00)]
    for lado in (1, -1):
        x0, x1 = sorted((lado * (W - 0.15), lado * (W - 0.03)))
        partes.append(solido_extrudado("barbatana", barbatana, x0, x1, M["pintura"], chanfro=0.025, segmentos=2,
                                       tampas_retas=True))
        x0, x1 = sorted((lado * (W - 0.10), lado * (W - 0.07)))
        partes.append(caixa("friso_barbatana", (x0, -2.62, 0.995), (x1, -1.85, 1.005), M["cromo"], 0.003))

    # ---------------------------------------------- cabine alta e formal
    cab = Cabine(Z_CINT, Z_TETO, 0.87, 0.75)
    para_brisa = [(0.72, Z_CINT), (0.26, Z_TETO)]
    vidro_t = [(-1.78, Z_CINT + 0.015), (-1.34, Z_TETO)]
    partes.append(cab.solido([para_brisa[0], para_brisa[1], vidro_t[1], vidro_t[0]],
                             M["pintura"], chanfro=0.05))

    # Vidros: o recorte todo cromado (carro de desfile), com borracha em cada
    # vidro e friso cromado no para-brisa e no vigia.
    vid = Malha("vidros")
    dlo = [(0.675, 0.96), (0.30, 1.48), (-1.36, 1.48), (-1.74, 0.96)]
    cab.janela_lateral(vid, dlo, M["cromo"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["cromo"], 0.010, 0.004)
    frente = [(0.62, 0.985), (0.315, 1.45), (-0.36, 1.45), (-0.36, 0.985)]
    meio = [(-0.44, 0.985), (-0.44, 1.45), (-1.02, 1.45), (-1.02, 0.985)]
    tras = [(-1.10, 0.985), (-1.10, 1.45), (-1.37, 1.45), (-1.70, 0.985)]
    cab.janela_lateral(vid, frente, M["vidro"], 0.008)
    janela_com_uv(cab, vid, meio, M["cortina"], 0.008)
    janela_com_uv(cab, vid, tras, M["cortina"], 0.008)
    for jan in (frente, meio, tras):
        cabine_moldura_lateral(cab, vid, jan, 0.008, M["vedacao"], 0.011, 0.008)
    cab.vidro_inclinado(vid, *para_brisa, 0.06, 0.08, M["vidro"], 0.008, True)
    cabine_moldura_inclinada(cab, vid, *para_brisa, 0.06, 0.08, 0.026, M["cromo"], True)
    vidro_traseiro_com_uv(cab, vid, vidro_t[0], vidro_t[1], 0.09, 0.12, M["cortina"], 0.008)
    cabine_moldura_inclinada(cab, vid, vidro_t[0], vidro_t[1], 0.09, 0.12, 0.026, M["cromo"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    yf = YF + 0.005
    det.quad_frontal(-0.36, 0.36, 0.40, 0.84, yf + 0.004, M["grade"])
    partes.append(caixa("moldura_grade", (-0.38, YF - 0.02, 0.38), (0.38, YF + 0.004, 0.86), M["cromo"], 0.02))
    far = Malha("farois")
    # Faróis: moldura cromada e um aro em cada farol redondo, por dentro da
    # máscara dos personalizados (x 0,437-0,883, z 0,617-0,843, até y 2,503).
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.4405, lado * 0.8795))
        far.quad_frontal(x0, x1, 0.6205, 0.8395, yf - 0.012, M["farol"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.6205, 0.8395, yf - 0.012, 0.009, 0.0025, M["cromo"])
        for xc in (0.55, 0.77):
            anel_redondo(det, (lado * xc, yf - 0.012, 0.73), 0.1065, 0.094, 0.007, M["cromo"], lados=28)
    partes.append(caixa("parachoque_d", (-0.94, 2.46, 0.30), (0.94, 2.60, 0.43), M["cromo"], 0.035))
    partes += caixa_lados("parachoque_d_lat", 0.86, 0.945, 2.20, 2.56, 0.31, 0.42, M["cromo"], 0.025)
    for x in (-0.46, 0.46):
        partes.append(caixa("garra_d", (x - 0.045, 2.56, 0.26), (x + 0.045, 2.66, 0.52), M["cromo"], 0.02))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.62, lado * 0.84))
        partes.append(caixa("pisca", (x0, 2.595, 0.35), (x1, 2.605, 0.39), M["ambar"], 0.003))
    partes.append(caixa("suporte_placa", (-0.215, 2.585, 0.17), (0.215, 2.595, 0.30), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.18, 0.295, 2.597, M["placa"])
    partes.append(caixa("avental", (-0.86, 2.36, 0.24), (0.86, 2.48, 0.32), M["chassi"], 0.01))
    # mascote com a bandeirinha
    partes.append(caixa("mascote_base", (-0.035, 2.30, 0.895), (0.035, 2.40, 0.915), M["cromo"], 0.005))
    partes.append(cilindro("mastro", (0.0, 2.35, 0.97), 0.006, 0.13, "Z", M["cromo"], 6))
    partes.append(caixa("bandeirinha", (-0.004, 2.25, 0.975), (0.004, 2.345, 1.03), M["bandeira"], 0.002))
    partes.append(caixa("vinco_capo", (-0.012, 0.80, 0.93), (0.012, 2.28, 0.935), M["cromo"], 0.002))

    # ---------------------------------------------- traseira
    yt = YT - 0.005
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * (W - 0.135), lado * (W - 0.045)))
        lan.quad_traseiro(x0, x1, 0.52, 0.985, YT - 0.008, M["lanterna"], espelhar_uv=(lado < 0))
        # aro cromado por dentro da máscara (x 0,782-0,878, z 0,517-0,988, até y -2,739)
        aro_retangular(det, x0 + 0.0015, x1 - 0.0015, 0.5215, 0.9835, YT - 0.008, 0.009, 0.003, M["cromo"],
                       frente=False)
    det.quad_traseiro(-0.30, 0.30, 0.70, 0.77, yt, M["nome"])
    det.quad_traseiro(0.36, 0.70, 0.80, 0.84, yt + 0.004, M["modelo"])
    partes.append(caixa("friso_traseiro", (-0.72, YT - 0.004, 0.62), (0.72, YT + 0.01, 0.64), M["cromo"], 0.003))
    partes.append(caixa("parachoque_t", (-0.94, -2.80, 0.30), (0.94, -2.68, 0.43), M["cromo"], 0.035))
    partes += caixa_lados("parachoque_t_lat", 0.86, 0.945, -2.77, -2.42, 0.31, 0.42, M["cromo"], 0.025)
    for x in (-0.46, 0.46):
        partes.append(caixa("garra_t", (x - 0.045, -2.86, 0.26), (x + 0.045, -2.76, 0.52), M["cromo"], 0.02))
    det.quad_traseiro(-0.20, 0.20, 0.465, 0.585, yt + 0.002, M["placa"])
    for x in (-0.55, 0.55):
        partes.append(cilindro("escapamento", (x, -2.74, 0.25), 0.035, 0.16, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais (4 portas)
    # juntas das portas, do capô e do porta-malas, coladas na lataria
    for y in (0.68, -0.40):
        lataria.friso_lateral(det, [(y, 0.29), (y, Z_CINT - 0.02)], 0.008, M["junta"], desloc=0.002, passos=80)
    lataria.friso_lateral(det, [(-1.06, 0.75), (-1.06, Z_CINT - 0.02)], 0.008, M["junta"],
                          desloc=0.002, passos=30)
    for x in (0.78, -0.78):
        lataria.friso_topo(det, [(x, 0.80), (x, 2.38)], 0.008, M["junta"], passos=16)
        lataria.friso_topo(det, [(x, -1.84), (x, -2.62)], 0.008, M["junta"], passos=8)
    for y in (0.80, -1.84):
        lataria.friso_topo(det, [(-0.78, y), (0.78, y)], 0.008, M["junta"], passos=8)
    # maçanetas cromadas em rebaixos
    for y in (-0.05, -0.80):
        lataria.placa_lateral(det, y - 0.075, y + 0.075, 0.815, 0.855, M["junta"], 0.0015, uv=False)
        partes += lataria.peca_lateral("macaneta", y - 0.06, y + 0.06, 0.825, 0.845, 0.012, M["cromo"], 0.005)
    # tampa do tanque, do lado direito
    lataria.placa_lateral(det, -2.06, -1.92, 0.70, 0.80, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -2.053, -1.927, 0.707, 0.793, M["pintura"], 0.003, uv=False, lados=(1,))
    # frisos cromados colados: na cintura e de ponta a ponta
    lataria.friso_lateral(det, [(-1.78, 0.912), (0.70, 0.912)], 0.016, M["cromo"], desloc=0.003, passos=40)
    for y0, y1 in ((-2.66, -1.73), (-0.77, 0.87), (1.73, 2.44)):
        lataria.friso_lateral(det, [(y0, 0.612), (y1, 0.612)], 0.025, M["cromo"], desloc=0.004, passos=16)
    partes += caixa_lados("soleira", W - 0.02, W + 0.01, -0.80, 0.86, 0.255, 0.29, M["cromo"], 0.005)
    partes += caixa_lados("calha", cab.meia_teto - 0.005, cab.meia_teto + 0.018, -1.34, 0.25,
                          Z_TETO - 0.025, Z_TETO - 0.005, M["cromo"], 0.004)
    for lado in (1, -1):                              # retrovisores nos para-lamas
        x = lado * 0.74
        partes.append(cilindro("haste_retrovisor", (x, 1.90, 0.95), 0.01, 0.07, "Z", M["cromo"], 6))
        partes.append(caixa("retrovisor", (x - 0.05, 1.88, 0.98), (x + 0.05, 1.93, 1.04), M["cromo"], 0.012))
        partes.append(caixa("espelho", (x - 0.042, 1.876, 0.988), (x + 0.042, 1.881, 1.032), M["espelho"], 0.0))
    lataria.placa_lateral(det, 2.20, 2.30, 0.66, 0.69, M["ambar"], 0.003, uv=False)
    partes.append(cilindro("antena", (-0.80, -2.20, 1.20), 0.004, 0.60, "Z", M["cromo"], 4))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.46, yc + 0.46, 0.18, 0.78, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.86, yc - 0.46, yc + 0.46, 0.71, 0.74, M["chassi"], 0.0)
    for x in (-0.42, 0.06):
        partes.append(caixa("limpador", (x, 0.66, 0.94), (x + 0.44, 0.69, 0.96), M["cromo"], 0.004))
    partes.append(caixa("assoalho", (-0.78, -2.30, 0.20), (0.78, 2.20, 0.25), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=5.3)
