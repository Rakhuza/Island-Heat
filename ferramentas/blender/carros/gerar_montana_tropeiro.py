"""Gera o Montana Tropeiro, o cupê do Dimas, primeiro rival do Island Heat.

Cupê de 2 portas sem coluna (hardtop) inspirado nos esportivos brasileiros
de tração traseira dos anos 70: capô longo com bossa, teto de vinil, caída
fastback curta, faróis redondos duplos na grade e para-choques cromados.
Estilo dos jogos de PS2.

    blender --background --python ferramentas/blender/carros/gerar_montana_tropeiro.py [-- --previa]
    (ou: python gerar_montana_tropeiro.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/montana_tropeiro.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "montana_tropeiro"
COR_PINTURA = (0.12, 0.20, 0.45)   # azul-escuro; o jogo aplica a cor do ModeloCarro
RODA_X = 0.78
LARGURA_PNEU = 0.22
W = 0.89                            # meia largura da carroceria

CROMO_TEX = (0.78, 0.79, 0.81)


# ------------------------------------------------------------------ texturas

def tex_farois():
    """Dois faróis redondos lado a lado, sobre fundo de grade."""
    w, h = 128, 64
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    yy, xx = np.mgrid[0:h, 0:w]
    for cx in (32, 96):
        d = np.hypot(xx - cx, yy - 32)
        img[d < 29, :3] = CROMO_TEX
        img[d < 26, :3] = (0.25, 0.25, 0.27)
        lente = d < 24
        base = 0.70 + 0.2 * (1 - yy / h)
        img[lente, 0] = base[lente] * 0.95
        img[lente, 1] = base[lente] * 0.96
        img[lente, 2] = base[lente]
        anel = lente & ((np.round(d) % 6) == 0)
        img[anel, :3] *= 0.8
        brilho = lente & (np.hypot(xx - cx + 6, yy - 25) < 7)
        img[brilho, :3] = 1.0
        img[d < 3, :3] = 0.5
    return img


def tex_grade():
    w, h = 256, 64
    img = nova_img(w, h, (0.025, 0.025, 0.03))
    for y in range(5, h - 4, 7):
        ret(img, 2, y, w - 2, y + 2, (0.45, 0.46, 0.48))
    ret(img, 0, 0, w, 3, CROMO_TEX)
    ret(img, 0, h - 3, w, h, CROMO_TEX)
    # emblema: escudo com "M"
    ret(img, 110, 12, 146, 52, CROMO_TEX)
    ret(img, 113, 15, 143, 49, (0.55, 0.05, 0.04))
    texto(img, "M", 119, 21, 4, (0.9, 0.9, 0.92))
    return img


def tex_lanterna():
    """Lanterna direita; à esquerda (lado de dentro) fica a luz de ré."""
    w, h = 256, 56
    img = nova_img(w, h, CROMO_TEX)
    ret(img, 4, 4, w - 4, h - 4, (0.05, 0.05, 0.05))
    ret(img, 7, 7, 52, h - 7, (0.82, 0.82, 0.80))
    ret(img, 56, 7, w - 7, h - 7, (0.72, 0.04, 0.03))
    yy, xx = np.mgrid[0:h, 0:w]
    sulco = ((xx % 10) == 0) & (yy > 6) & (yy < h - 6) & (xx > 56)
    img[sulco, :3] *= 0.55
    brilho = (yy > 6) & (yy < 18) & (xx > 6) & (xx < w - 6)
    img[brilho, :3] = np.clip(img[brilho, :3] * 1.25, 0, 1)
    return img


def tex_seta():
    w, h = 32, 16
    img = nova_img(w, h, (0.95, 0.5, 0.05))
    ret(img, 0, 0, w, 2, CROMO_TEX)
    ret(img, 0, h - 2, w, h, CROMO_TEX)
    return img


def tex_roda():
    """Roda esportiva de 5 rasgos, aba polida e calota central."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    raio_aro = 0.21 / 0.325
    aro = r < raio_aro
    img[aro, :3] = (0.22, 0.22, 0.24)                      # miolo grafite
    img[aro & (r > raio_aro - 0.09), :3] = (0.80, 0.81, 0.83)  # aba polida
    rasgo = (r > 0.22) & (r < raio_aro - 0.13) & (np.cos(ang * 5) > 0.55)
    img[rasgo, :3] = (0.02, 0.02, 0.02)
    img[r < 0.17, :3] = (0.85, 0.86, 0.88)                 # calota
    img[r < 0.08, :3] = (0.55, 0.05, 0.04)
    for i in range(5):
        a = i * 2 * math.pi / 5 + math.pi / 5
        px, py = c + math.cos(a) * 0.2 * c, c + math.sin(a) * 0.2 * c
        img[np.hypot(xx - px, yy - py) < 2.5, :3] = (0.7, 0.7, 0.72)
    # letras brancas no flanco do pneu (insinuadas por traços)
    letras = (r > 0.80) & (r < 0.88) & (np.sin(ang * 40) > 0.3) & (np.abs(np.sin(ang)) > 0.5)
    img[letras, :3] = (0.75, 0.75, 0.72)
    return img


def tex_letreiro_tropeiro():
    return tex_letreiro("TROPEIRO 4.1")


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("montana_farois", tex_farois(), pasta),
        "grade": salvar_png("montana_grade", tex_grade(), pasta),
        "lanterna": salvar_png("montana_lanterna", tex_lanterna(), pasta),
        "seta": salvar_png("montana_seta", tex_seta(), pasta),
        "placa": salvar_png("montana_placa", tex_placa("HTZ-7408"), pasta),
        "nome": salvar_png("montana_letreiro_montana", tex_letreiro("MONTANA"), pasta),
        "modelo": salvar_png("montana_letreiro_tropeiro", tex_letreiro_tropeiro(), pasta),
        "roda": salvar_png("montana_roda", tex_roda(), pasta),
        "pneu": salvar_png("montana_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("montana_flanco", tex_flanco("ASFALTEC GT 215-70 R14",
                                                          cor_letras=(0.80, 0.80, 0.77)), pasta),
    }
    M = materiais_basicos(COR_PINTURA, 0.3, 0.28)
    M.update({
        "vinil": material("vinil", (0.025, 0.025, 0.027), 0.0, 0.75),
        "faixa": material("faixa", (0.02, 0.02, 0.02), 0.0, 0.85),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.5, 0.35, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "seta": material("seta", (1, 1, 1), 0.1, 0.2, T["seta"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_montana", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_tropeiro", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.6, 0.3, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    # ---------------------------------------------- carroceria inferior
    z_cint = 0.835
    perfil = sem_repetidos([
        (-2.24, 0.30), (-2.29, 0.38), (-2.30, 0.78),          # traseira
        (-2.315, 0.86), (-2.265, 0.878),                      # rabo de pato
        (-1.62, 0.845),                                       # tampa do porta-malas
        (0.42, z_cint),                                       # cintura até o para-brisa
        (1.40, 0.822), (2.08, 0.792), (2.15, 0.772),          # capô longo
        (2.175, 0.56), (2.165, 0.36), (2.11, 0.29),           # frente
    ] + arco_caixa(EIXO_DIANT, 0.43, 0.29, pontos=15, expoente=2.5)
        + [(0.83, 0.22), (-0.82, 0.22)]
        + arco_caixa(EIXO_TRAS, 0.43, 0.29, pontos=15, expoente=2.5))

    def ajuste_inferior(co):
        if co.y > 1.95:                       # nariz um pouco afinado em planta
            t = (co.y - 1.95) / 0.23
            co.x *= 1.0 - 0.035 * t * t
        if co.y < -2.0:
            t = (-2.0 - co.y) / 0.32
            co.x *= 1.0 - 0.03 * t * t
        # "garrafa de Coca": quadril sobre a roda traseira
        if 0.32 < co.z < 0.84 and abs(co.x) > 0.5:
            b = 1.0 - ((co.y - EIXO_TRAS) / 0.75) ** 2
            if b > 0:
                co.x *= 1.0 + 0.022 * b
        if co.z > 0.64 and abs(co.x) > 0.5:   # flanco para dentro no alto
            co.x *= 1.0 - 0.03 * (co.z - 0.64) / 0.2
        return co

    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.045, segmentos=3, ajuste=ajuste_inferior, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # bossa do capô
    partes.append(solido_extrudado(
        "bossa", [(0.66, 0.80), (1.78, 0.79), (1.78, 0.845), (1.70, 0.862), (0.66, 0.872)],
        -0.30, 0.30, M["pintura"], chanfro=0.03, segmentos=3, tampas_retas=True))

    # ---------------------------------------------- cabine
    cab = Cabine(z_cint, 1.30, 0.82, 0.66)
    teto_ini, teto_fim, quebra = (-0.20, 1.30), (-0.78, 1.30), (-1.08, 1.22)
    base_vidro_t = (-1.62, 0.845)
    partes.append(cab.solido([(0.42, z_cint), teto_ini, teto_fim, quebra, base_vidro_t],
                             M["pintura"], chanfro=0.045))

    # Vidros: hardtop sem coluna, com o contorno cromado saliente; o fundo
    # cromado aparece só no fino montante entre os vidros. Para-brisa e vigia
    # com friso cromado.
    vid = Malha("vidros")
    dlo = [(0.33, 0.865), (-0.20, 1.265), (-0.80, 1.265), (-1.07, 1.19), (-1.50, 0.865)]
    cab.janela_lateral(vid, dlo, M["cromo"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.014, M["cromo"], 0.011, 0.004)
    cab.janela_lateral(vid, [(0.25, 0.885), (-0.225, 1.245), (-0.56, 1.245), (-0.56, 0.885)],
                       M["vidro"], 0.007)
    cab.janela_lateral(vid, [(-0.61, 0.885), (-0.61, 1.245), (-0.80, 1.245), (-1.04, 1.175),
                             (-1.40, 0.885)], M["vidro"], 0.007)
    para_brisa = ((0.42, z_cint), teto_ini)
    vigia = (base_vidro_t, quebra)
    cab.vidro_inclinado(vid, *para_brisa, 0.045, 0.07, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *para_brisa, 0.045, 0.07, 0.024, M["cromo"], True)
    cab.vidro_inclinado(vid, *vigia, 0.07, 0.10, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, *vigia, 0.07, 0.10, 0.024, M["cromo"], False)
    # teto de vinil
    vid.quad_topo(-0.60, 0.60, -0.76, -0.24, lambda y: 1.30, M["vinil"], 0.003)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    yf = 2.182
    partes.append(caixa("painel_frontal", (-0.85, 2.13, 0.46), (0.85, 2.178, 0.705), M["plastico"], 0.01))
    det.quad_frontal(-0.43, 0.43, 0.48, 0.685, yf - 0.002, M["grade"])
    aro_retangular(det, -0.43, 0.43, 0.48, 0.685, 2.178, 0.008, 0.006, M["cromo"])
    # Faróis redondos duplos: as lentes na textura e um aro cromado de verdade
    # em cada uma, por dentro da máscara dos personalizados (x 0,4365-0,8335,
    # z 0,4825-0,6825, até y 2,192).
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.44, lado * 0.83))
        far.quad_frontal(x0, x1, 0.485, 0.68, yf, M["farol"])
        for f in (0.25, 0.75):
            cx = lado * (0.44 + 0.39 * f)
            anel_redondo(det, (cx, 2.178, 0.5825), 0.090, 0.077, 0.012, M["cromo"])

    partes.append(caixa("parachoque_d", (-0.90, 2.15, 0.33), (0.90, 2.245, 0.43), M["cromo"], 0.04))
    partes += caixa_lados("parachoque_d_lat", 0.84, 0.905, 1.93, 2.20, 0.34, 0.42, M["cromo"], 0.02)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.50, lado * 0.72))
        det.quad_frontal(x0, x1, 0.27, 0.315, 2.152, M["seta"])
    partes.append(caixa("suporte_placa", (-0.215, 2.24, 0.29), (0.215, 2.25, 0.425), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.30, 0.415, 2.252, M["placa"])
    # boca da bossa e faixas pretas do capô
    det.quad_frontal(-0.22, 0.22, 0.80, 0.84, 1.785, M["chassi"])
    for x0, x1 in ((-0.20, -0.07), (0.07, 0.20)):
        det.quad_topo(x0, x1, 0.70, 1.70, lambda y: 0.872 - (y - 0.66) * 0.009, M["faixa"], 0.004)
        det.quad_topo(x0, x1, -2.20, -1.68, lambda y: 0.845 + (-1.62 - y) * 0.05, M["faixa"], 0.005)

    # ---------------------------------------------- traseira
    yt = -2.305
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.21, lado * 0.84))
        lan.quad_traseiro(x0, x1, 0.60, 0.745, yt, M["lanterna"], espelhar_uv=(lado < 0))
    partes.append(caixa("painel_traseiro", (-0.85, -2.302, 0.585), (0.85, -2.29, 0.76), M["plastico"], 0.004))
    det.quad_traseiro(-0.17, 0.17, 0.645, 0.70, yt, M["nome"])
    det.quad_traseiro(-0.20, 0.20, 0.455, 0.585, yt + 0.003, M["placa"])
    partes.append(caixa("parachoque_t", (-0.90, -2.385, 0.33), (0.90, -2.29, 0.44), M["cromo"], 0.04))
    partes += caixa_lados("parachoque_t_lat", 0.84, 0.905, -2.34, -2.05, 0.34, 0.43, M["cromo"], 0.02)
    for x in (-0.55, 0.55):
        partes.append(cilindro("escapamento", (x, -2.27, 0.24), 0.035, 0.16, "Y", M["cromo"], 10))
    # garras dos para-choques, com a borracha na frente
    for x in (-0.33, 0.33):
        partes.append(caixa("garra_d", (x - 0.025, 2.20, 0.30), (x + 0.025, 2.275, 0.465), M["cromo"], 0.012))
        partes.append(caixa("garra_d_borracha", (x - 0.018, 2.27, 0.34), (x + 0.018, 2.282, 0.43), M["borracha"], 0.004))
        partes.append(caixa("garra_t", (x - 0.025, -2.415, 0.30), (x + 0.025, -2.34, 0.465), M["cromo"], 0.012))
        partes.append(caixa("garra_t_borracha", (x - 0.018, -2.427, 0.34), (x + 0.018, -2.41, 0.43), M["borracha"], 0.004))

    # ---------------------------------------------- laterais
    # juntas das portas, do capô e do porta-malas, coladas na lataria
    for y in (0.80, -0.62):
        lataria.friso_lateral(det, [(y, 0.29), (y, 0.815)], 0.008, M["junta"], desloc=0.002, passos=80)
    for x in (0.77, -0.77):
        lataria.friso_topo(det, [(x, 0.48), (x, 2.10)], 0.008, M["junta"], passos=12)
        lataria.friso_topo(det, [(x, -1.66), (x, -2.24)], 0.008, M["junta"], passos=6)
    for y in (0.48, -1.66):
        lataria.friso_topo(det, [(-0.77, y), (0.77, y)], 0.008, M["junta"], passos=4)
    # maçaneta cromada num rebaixo
    lataria.placa_lateral(det, -0.535, -0.385, 0.722, 0.773, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.52, -0.40, 0.735, 0.76, 0.012, M["cromo"])
    # tampa do tanque cromada, redonda, no lado direito
    loc, nor = lataria.lateral(1, -1.95, 0.70)
    tampa = cilindro("tampa_tanque", (loc.x + 0.004, -1.95, 0.70), 0.055, 0.012, "X", M["cromo"], 20)
    partes.append(tampa)
    partes += caixa_lados("friso_soleira", W - 0.02, W + 0.01, -0.80, 0.85, 0.235, 0.265, M["cromo"], 0.006)
    partes += caixa_lados("calha", cab.meia_teto - 0.005, cab.meia_teto + 0.018, -0.80, -0.16,
                          1.27, 1.29, M["cromo"], 0.004)
    # retrovisor só do lado do motorista, como nos anos 70
    partes.append(caixa("retrovisor_haste", (-0.90, 0.30, 0.86), (-0.84, 0.34, 0.90), M["cromo"], 0.005))
    partes.append(caixa("retrovisor", (-0.97, 0.26, 0.89), (-0.87, 0.36, 0.96), M["cromo"], 0.03))
    det.quad_traseiro(-0.96, -0.88, 0.90, 0.95, 0.256, M["vidro"])
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.46, yc + 0.46, 0.18, 0.76, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.82, yc - 0.46, yc + 0.46, 0.71, 0.74, M["chassi"], 0.0)
    for x in (-0.36, 0.12):
        partes.append(caixa("limpador", (x, 0.36, 0.845), (x + 0.44, 0.39, 0.865), M["plastico"], 0.004))
    partes.append(caixa("assoalho", (-0.72, -1.95, 0.20), (0.72, 1.90, 0.235), M["chassi"], 0.0))

    # letreiro "TROPEIRO 4.1" no para-lama dianteiro, colado e legível dos dois lados
    lataria.placa_lateral(det, 1.70, 2.06, 0.64, 0.685, M["modelo"], 0.003, divisoes=(6, 2),
                          legivel=True)

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.21,
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.6)
