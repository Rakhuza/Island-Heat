"""Gera a Imbuia Peroba, o caminhão médio da Imbuia Diesel.

Caminhão médio bicudo ("toco", dois eixos), no espírito dos caminhões
brasileiros dos anos 70: capô comprido e estreito com grade de barras
verticais e IMBUIA no alto, para-lamas dianteiros redondos separados do capô
com um farol redondo em cada um, cabine alta de para-brisa dividido, três
luzes de teto, retrovisores grandes de braço, tanque de combustível ao lado
do chassi, rodas de aço com rodado duplo atrás, carroceria de madeira com
guardas laterais e taipal frontal alto, para-choque traseiro zebrado e
para-barros atrás das rodas. Estilo PS2.

O rodado duplo é só visual: o pneu de dentro faz parte do objeto da roda de
fora (gira junto). A física usa dois eixos (docs/caminhoes.md).

    blender --background --python ferramentas/blender/carros/gerar_imbuia_peroba.py [-- --previa]

Saída: assets/modelos/carros/imbuia_peroba.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

# Geometria de caminhão (copiada no grupo Rodas do ModeloCarro).
comum.geometria(eixo_diant=2.40, eixo_tras=-2.00, raio_roda=0.50)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

import bpy  # noqa: E402

NOME = "imbuia_peroba"
COR_PINTURA = (0.30, 0.50, 0.66)    # azul de frota
RODA_X = 0.96                       # meia bitola (rodas de fora)
DUPLA = 0.28                        # distância entre os pneus do rodado duplo
LARGURA_PNEU = 0.25
W_CAB = 1.08                        # meia largura da cabine
W_CARGA = 1.20                      # meia largura da carroceria
Y_CAB_T = 0.0                       # fundo da cabine
Y_CAB_F = 1.80                      # frente da cabine (pé do para-brisa)
Y_FRENTE = 3.26                     # face da grade
Y_CARGA_F = -0.18                   # taipal frontal da carroceria
Y_CARGA_T = -4.05                   # traseira da carroceria
Z_ASSOALHO = 1.12                   # chão da carroceria
Z_GUARDA = 1.76                     # topo das guardas laterais
MADEIRA = (0.55, 0.37, 0.20)


# ------------------------------------------------------------------ texturas

def tex_grade():
    """Grade de barras verticais com IMBUIA no alto."""
    w, h = 256, 160
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    ret(img, 0, 0, w, 34, (0.70, 0.71, 0.73))
    ret(img, 0, 30, w, 34, (0.45, 0.45, 0.47))
    x = (w - largura_texto("IMBUIA", 4, 2)) // 2
    texto(img, "IMBUIA", x + 1, 4, 4, (0.05, 0.05, 0.06), 2)
    texto(img, "IMBUIA", x, 3, 4, (0.62, 0.10, 0.08), 2)
    for gx in range(8, w - 6, 12):
        ret(img, gx, 40, gx + 6, h - 6, (0.62, 0.63, 0.65))
        ret(img, gx, 40, gx + 2, h - 6, (0.85, 0.86, 0.88))
    ret(img, 0, h - 6, w, h, (0.70, 0.71, 0.73))
    ret(img, 0, 34, 4, h, (0.70, 0.71, 0.73))
    ret(img, w - 4, 34, w, h, (0.70, 0.71, 0.73))
    return img


def tex_farol():
    """Farol redondo de aro cromado, sobre a pintura do para-lama."""
    w, h = 64, 64
    img = nova_img(w, h, (*COR_PINTURA, 0.0))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 31.5, yy - 31.5)
    img[d < 31, :] = (0.82, 0.83, 0.85, 1.0)
    img[d < 27, :3] = (0.25, 0.25, 0.27)
    lente = d < 25
    base = 0.72 + 0.2 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.85
    img[lente & (np.hypot(xx - 25, yy - 24) < 8), :3] = 1.0
    return img


def tex_madeira(tabuas=5, comprido=True):
    """Tábuas de madeira com frestas e veios (U ao longo das tábuas)."""
    w, h = (256, 64) if comprido else (128, 128)
    img = nova_img(w, h, MADEIRA)
    rng = np.random.default_rng(7)
    passo = h / tabuas
    for i in range(tabuas):
        y0 = int(i * passo)
        tom = 0.85 + 0.25 * rng.random()
        img[y0:int(y0 + passo), :, :3] *= tom
        ret(img, 0, y0, w, y0 + 2, (0.16, 0.10, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    veio = 0.94 + 0.06 * np.sin(xx * 0.21 + np.sin(yy * 0.7) * 3.0)
    img[..., :3] *= veio[..., None]
    return np.clip(img, 0, 1)


def tex_zebrado():
    """Para-choque traseiro em faixas vermelhas e brancas, inclinadas."""
    w, h = 256, 32
    img = nova_img(w, h, (0.85, 0.85, 0.83))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((xx + yy) // 16) % 2 == 0, :3] = (0.70, 0.06, 0.05)
    return img


def tex_lanterna():
    """Lanterna retangular direita: freio, seta e ré."""
    w, h = 96, 40
    img = nova_img(w, h, (0.05, 0.05, 0.05))
    ret(img, 3, 3, 46, h - 3, (0.72, 0.04, 0.03))
    ret(img, 49, 3, 72, h - 3, (0.92, 0.42, 0.05))
    ret(img, 75, 3, w - 3, h - 3, (0.82, 0.82, 0.80))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((yy % 6) == 0) & (xx < 46), :3] *= 0.6
    return img


def tex_luz_teto():
    img = nova_img(32, 16, (0.92, 0.42, 0.05))
    ret(img, 0, 0, 32, 3, (0.95, 0.65, 0.30))
    return img


def tex_roda():
    """Roda de aço de caminhão: disco com furos de ventilação e cubo."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    raio_aro = 0.30 / 0.495
    aro = r < raio_aro
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    img[aro, :3] = (0.62, 0.08, 0.06)
    img[aro & (r > raio_aro - 0.05), :3] = (0.45, 0.06, 0.05)
    furos = (r > 0.36) & (r < 0.48) & (np.cos(ang * 5) > 0.55)
    img[furos, :3] = (0.03, 0.03, 0.03)
    img[r < 0.24, :3] = (0.30, 0.30, 0.32)
    img[r < 0.10, :3] = (0.55, 0.55, 0.57)
    for i in range(8):
        a = i * math.pi / 4
        px, py = c + math.cos(a) * 0.18 * c, c + math.sin(a) * 0.18 * c
        img[np.hypot(xx - px, yy - py) < 2.2, :3] = (0.75, 0.75, 0.77)
    return img


# ------------------------------------------------------------------ rodas

def rodas(M):
    kw = dict(mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
              mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.30, lados=24,
              mat_flanco=M["flanco"])
    for nome, lado in (("roda_de", -1), ("roda_dd", 1)):
        roda(nome, Vector((lado * RODA_X, EIXO_DIANT, RAIO_RODA)), lado, **kw)
    # Atrás, rodado duplo: o pneu de dentro vira parte da roda de fora.
    for nome, lado in (("roda_te", -1), ("roda_td", 1)):
        fora = roda(nome, Vector((lado * RODA_X, EIXO_TRAS, RAIO_RODA)), lado, **kw)
        dentro = roda(nome + "_dupla", Vector((lado * (RODA_X - DUPLA), EIXO_TRAS, RAIO_RODA)), lado, **kw)
        bpy.ops.object.select_all(action="DESELECT")
        fora.select_set(True)
        dentro.select_set(True)
        bpy.context.view_layer.objects.active = fora
        bpy.ops.object.join()
        fora.name = nome


# ------------------------------------------------------------------ o caminhão

def construir():
    pasta = pasta_temporaria()
    T = {
        "grade": salvar_png("peroba_grade", tex_grade(), pasta),
        "farol": salvar_png("peroba_farol", tex_farol(), pasta),
        "madeira": salvar_png("peroba_madeira", tex_madeira(), pasta),
        "assoalho": salvar_png("peroba_assoalho", tex_madeira(8), pasta),
        "zebrado": salvar_png("peroba_zebrado", tex_zebrado(), pasta),
        "lanterna": salvar_png("peroba_lanterna", tex_lanterna(), pasta),
        "luz_teto": salvar_png("peroba_luz_teto", tex_luz_teto(), pasta),
        "placa": salvar_png("peroba_placa", tex_placa("IHC-1976"), pasta),
        "nome": salvar_png("peroba_letreiro", tex_letreiro("PEROBA"), pasta),
        "roda": salvar_png("peroba_roda", tex_roda(), pasta),
        "pneu": salvar_png("peroba_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("peroba_flanco", tex_flanco("ASFALTEC CARGA 900-20"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.08, aspereza_pintura=0.40)   # sólida de frota
    M.update({
        "grade": material("grade", (1, 1, 1), 0.6, 0.35, T["grade"]),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4, recorte=True),
        "madeira": material("madeira", (1, 1, 1), 0.0, 0.8, T["madeira"]),
        "assoalho": material("madeira_assoalho", (1, 1, 1), 0.0, 0.85, T["assoalho"]),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, T["zebrado"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "luz_teto": material("luz_teto", (1, 1, 1), 0.1, 0.2, T["luz_teto"], emissao=0.5),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_peroba", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.4, 0.4, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "aco": material("aco_cinza", (0.28, 0.28, 0.30), 0.6, 0.45),
        "tanque": material("tanque", (0.70, 0.71, 0.73), 0.8, 0.3),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.06, 0.10, 0.14), 0.0, 0.9),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi
    partes += caixa_lados("longarina", 0.42, 0.50, Y_CARGA_T + 0.10, Y_FRENTE - 0.05, 0.62, 0.86, M["chassi"], 0.0)
    for y in (-3.6, -2.7, -1.3, -0.4, 0.9, 2.9):
        partes.append(caixa("travessa", (-0.42, y - 0.05, 0.66), (0.42, y + 0.05, 0.82), M["chassi"], 0.0))
    # Eixos e diferencial (aparecem por baixo).
    partes.append(cilindro("eixo_d", (0, EIXO_DIANT, RAIO_RODA), 0.06, 2 * RODA_X - 0.2, "X", M["chassi"], 8))
    partes.append(cilindro("eixo_t", (0, EIXO_TRAS, RAIO_RODA), 0.08, 2 * RODA_X - 0.2, "X", M["chassi"], 8))
    partes.append(cilindro("diferencial", (0, EIXO_TRAS, RAIO_RODA), 0.22, 0.30, "Y", M["chassi"], 12))
    partes.append(cilindro("cardan", (0, (EIXO_TRAS + 1.6) / 2, 0.58), 0.05, 1.6 - EIXO_TRAS - 0.3, "Y", M["chassi"], 8))

    # ---------------------------------------------- capô e grade
    def afinar_capo(co):
        if co.z > 1.30:
            co.x *= 1.0 - 0.10 * (co.z - 1.30) / 0.30
        return co

    perfil_capo = [(Y_CAB_F - 0.02, 0.86), (Y_FRENTE, 0.86), (Y_FRENTE, 1.50), (Y_FRENTE - 0.08, 1.56),
                   (2.40, 1.60), (Y_CAB_F - 0.02, 1.64)]
    capo = solido_extrudado("capo", perfil_capo, -0.64, 0.64, M["pintura"], chanfro=0.05,
                            segmentos=3, ajuste=afinar_capo, tampas_retas=True)
    partes.append(capo)
    sup_capo = Superficie(capo)
    det.quad_frontal(-0.56, 0.56, 0.90, 1.47, Y_FRENTE + 0.006, M["grade"])
    # Friso cromado ao longo dos flancos do capô (antes, só duas pontinhas de
    # uma barra que atravessava o capô) e a dobradiça no meio do capô, que
    # abre em duas abas.
    sup_capo.friso_lateral(det, [(1.86, 1.315), (3.18, 1.315)], 0.025, M["cromo"], desloc=0.003, passos=16)
    sup_capo.friso_topo(det, [(0.0, 1.84), (0.0, 3.17)], 0.025, M["cromo"], desloc=0.003, passos=16)
    for lado in (1, -1):
        # Letreiro PEROBA na lateral do capô.
        x = lado * 0.648
        y0, y1, z0, z1 = 2.55, 3.05, 1.20, 1.27
        pts = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if lado == 1:
            det.face(pts, M["nome"], uvs)
        else:
            det.face([(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], M["nome"], uvs)

    # ---------------------------------------------- para-lamas dianteiros
    perfil_paralama = sem_repetidos([
        (Y_CAB_F - 0.02, 0.84), (Y_CAB_F - 0.02, 1.26), (2.05, 1.32), (2.80, 1.32),
        (3.12, 1.24), (3.22, 1.12), (3.26, 0.84),
    ] + arco_caixa(EIXO_DIANT, 0.62, 0.84, pontos=11, expoente=2.2))
    for lado in (1, -1):
        a, b = sorted((lado * 0.64, lado * 1.12))
        partes.append(solido_extrudado("paralama", perfil_paralama, a, b, M["pintura"],
                                       chanfro=0.05, segmentos=3, tampas_retas=True))
    far = Malha("farois")
    for lado in (1, -1):
        xc = lado * 0.88
        # Farol 1,5 cm mais à frente: a frente do para-lama é inclinada e
        # escondia a metade de baixo da lente. Fica por dentro da máscara dos
        # faróis personalizados (até y 3,251).
        far.quad_frontal(xc - 0.13, xc + 0.13, 0.92, 1.18, 3.250, M["farol"])
        partes.append(cilindro("aro_farol", (xc, 3.218, 1.05), 0.14, 0.06, "Y", M["cromo"], 24))
        # Piscas no alto do para-lama.
        partes.append(caixa("pisca", (xc - 0.07, 3.02, 1.30), (xc + 0.07, 3.12, 1.36), M["luz_teto"], 0.01))

    # ---------------------------------------------- para-choque dianteiro
    partes.append(caixa("parachoque_d", (-1.16, Y_FRENTE + 0.02, 0.50), (1.16, Y_FRENTE + 0.16, 0.74), M["aco"], 0.02))
    partes.append(caixa("suporte_placa", (-0.215, Y_FRENTE + 0.155, 0.52), (0.215, Y_FRENTE + 0.165, 0.68), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.53, 0.67, Y_FRENTE + 0.168, M["placa"])
    for lado in (1, -1):
        partes.append(caixa("gancho", (lado * 0.70 - 0.05, Y_FRENTE + 0.14, 0.40), (lado * 0.70 + 0.05, Y_FRENTE + 0.22, 0.50), M["chassi"], 0.01))

    # ---------------------------------------------- cabine
    cabine_baixa = solido_extrudado("cabine_baixa", [(Y_CAB_T, 0.84), (Y_CAB_F, 0.84), (Y_CAB_F, 1.62), (Y_CAB_T, 1.62)],
                                    -W_CAB, W_CAB, M["pintura"], chanfro=0.05, segmentos=3, tampas_retas=True)
    partes.append(cabine_baixa)
    sup_cab = Superficie(cabine_baixa)
    cab = Cabine(1.62, 2.55, W_CAB - 0.02, W_CAB - 0.10)
    para_brisa = [(Y_CAB_F - 0.02, 1.62), (Y_CAB_F - 0.12, 2.55)]
    traseira_cab = [(Y_CAB_T + 0.02, 2.55), (Y_CAB_T, 1.62)]
    cab_alta = cab.solido(para_brisa + traseira_cab, M["pintura"], chanfro=0.06)
    partes.append(cab_alta)
    sup_alta = Superficie(cab_alta)
    vid = Malha("vidros")
    # Portas: janela grande e quebra-vento, com borracha em volta dos vidros.
    cab.janela_lateral(vid, [(1.66, 1.66), (1.58, 2.46), (0.24, 2.46), (0.24, 1.66)], M["cromo"], 0.004)
    for jan in ([(1.60, 1.70), (1.53, 2.42), (1.18, 2.42), (1.18, 1.70)],
                [(1.12, 1.70), (1.12, 2.42), (0.30, 2.42), (0.30, 1.70)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.012, M["vedacao"], 0.012, 0.007)
    # Juntas da porta: atrás, de baixo até o alto da janela; embaixo e na
    # frente, na cabine baixa.
    sup_cab.friso_lateral(det, [(0.205, 1.615), (0.205, 0.90), (1.72, 0.90), (1.72, 1.615)],
                          0.010, M["junta"], desloc=0.002, passos=20)
    sup_alta.friso_lateral(det, [(0.205, 1.625), (0.205, 2.47)], 0.010, M["junta"], desloc=0.002, passos=12)
    cab.vidro_inclinado(vid, *para_brisa, 0.04, 0.05, M["cromo"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.07, 0.08, M["vidro"], 0.008, True)
    cab.vidro_inclinado(vid, (Y_CAB_T, 1.62), (Y_CAB_T + 0.02, 2.55), 0.30, 0.45, M["vidro"], 0.008, False)
    partes.append(vid.objeto())
    # Coluna do meio do para-brisa dividido.
    partes.append(caixa("coluna_parabrisa", (-0.03, Y_CAB_F - 0.10, 1.66), (0.03, Y_CAB_F - 0.02, 2.50), M["pintura"], 0.008))
    partes += caixa_lados("calha", cab.meia_teto - 0.01, cab.meia_teto + 0.03, Y_CAB_T + 0.05, Y_CAB_F - 0.16,
                          2.50, 2.53, M["cromo"], 0.004)
    for x in (-0.55, 0.05):
        partes.append(caixa("limpador", (x, Y_CAB_F + 0.01, 1.66), (x + 0.50, Y_CAB_F + 0.04, 1.68), M["chassi"], 0.004))
    # Três luzes de teto, na frente.
    for x in (-0.35, 0.0, 0.35):
        partes.append(caixa("base_luz", (x - 0.08, Y_CAB_F - 0.30, 2.55), (x + 0.08, Y_CAB_F - 0.20, 2.58), M["chassi"], 0.004))
        det.quad_frontal(x - 0.07, x + 0.07, 2.58, 2.64, Y_CAB_F - 0.20, M["luz_teto"])
        partes.append(caixa("luz_teto", (x - 0.07, Y_CAB_F - 0.30, 2.58), (x + 0.07, Y_CAB_F - 0.205, 2.64), M["luz_teto"], 0.01))
    # Maçanetas, degraus e retrovisores.
    partes += caixa_lados("macaneta", W_CAB - 0.01, W_CAB + 0.025, 0.32, 0.50, 1.50, 1.54, M["cromo"], 0.006)
    for z in (0.46, 0.70):
        partes += caixa_lados("degrau", W_CAB - 0.12, W_CAB + 0.04, 0.80, 1.45, z, z + 0.05, M["aco"], 0.006)
    partes += caixa_lados("suporte_degrau", W_CAB - 0.12, W_CAB - 0.08, 0.80, 0.85, 0.46, 0.86, M["chassi"], 0.0)
    for lado in (1, -1):
        xb0, xb1 = sorted((lado * (W_CAB - 0.02), lado * (W_CAB + 0.22)))
        for z in (1.78, 2.28):
            partes.append(caixa("braco_retrovisor", (xb0, Y_CAB_F - 0.12, z), (xb1, Y_CAB_F - 0.10, z + 0.025), M["cromo"], 0.004))
        x0, x1 = sorted((lado * (W_CAB + 0.18), lado * (W_CAB + 0.28)))
        partes.append(caixa("retrovisor", (x0, Y_CAB_F - 0.16, 1.80), (x1, Y_CAB_F - 0.08, 2.30), M["chassi"], 0.012))
        ex0, ex1 = sorted((lado * (W_CAB + 0.195), lado * (W_CAB + 0.265)))
        det.quad_traseiro(ex0, ex1, 1.82, 2.28, Y_CAB_F - 0.164, M["cromo"])

    # ---------------------------------------------- tanque e escapamento
    partes.append(cilindro("tanque", (0.78, -0.75, 0.80), 0.26, 1.10, "Y", M["tanque"], 16))
    # bocal do tanque, para fora (em cima ele fica sob a carroceria)
    partes.append(cilindro("tampa_tanque", (1.05, -0.45, 0.80), 0.06, 0.03, "X", M["chassi"], 16))
    for y in (-1.20, -0.30):
        partes.append(caixa("cinta_tanque", (0.52, y - 0.025, 0.52), (1.05, y + 0.025, 1.08), M["chassi"], 0.004))
    partes.append(caixa("caixa_bateria", (-1.02, -0.95, 0.56), (-0.52, -0.40, 0.92), M["chassi"], 0.01))
    partes.append(cilindro("escapamento", (-0.70, -1.15, 0.52), 0.06, 0.90, "Y", M["aco"], 10))

    # ---------------------------------------------- carroceria de madeira
    y0c, y1c = Y_CARGA_T, Y_CARGA_F
    partes.append(caixa("chassi_carroceria", (-0.95, y0c + 0.05, 0.86), (0.95, y1c - 0.05, Z_ASSOALHO - 0.08), M["chassi"], 0.0))
    for y in np.linspace(y0c + 0.25, y1c - 0.25, 7):
        partes.append(caixa("travessa_carroceria", (-W_CARGA, y - 0.05, Z_ASSOALHO - 0.14), (W_CARGA, y + 0.05, Z_ASSOALHO - 0.04), M["chassi"], 0.0))
    partes.append(caixa("assoalho_carroceria", (-W_CARGA, y0c, Z_ASSOALHO - 0.06), (W_CARGA, y1c, Z_ASSOALHO), M["assoalho"], 0.0))
    # Guardas laterais de tábuas, com fueiros de aço.
    for lado in (1, -1):
        a, b = sorted((lado * (W_CARGA - 0.05), lado * W_CARGA))
        partes.append(caixa("guarda", (a, y0c, Z_ASSOALHO), (b, y1c, Z_GUARDA), M["madeira"], 0.006))
        for y in np.linspace(y0c + 0.04, y1c - 0.04, 6):
            fa, fb = sorted((lado * (W_CARGA - 0.01), lado * (W_CARGA + 0.04)))
            partes.append(caixa("fueiro", (fa, y - 0.04, Z_ASSOALHO - 0.10), (fb, y + 0.04, Z_GUARDA + 0.02), M["pintura"], 0.006))
    # Tampa traseira e taipal frontal alto, com a grade de proteção da cabine.
    partes.append(caixa("tampa_traseira", (-W_CARGA, y0c, Z_ASSOALHO), (W_CARGA, y0c + 0.05, Z_GUARDA), M["madeira"], 0.006))
    partes.append(caixa("taipal", (-W_CARGA, y1c - 0.06, Z_ASSOALHO), (W_CARGA, y1c, 2.20), M["madeira"], 0.006))
    partes.append(caixa("moldura_taipal", (-W_CARGA - 0.02, y1c - 0.07, 2.20), (W_CARGA + 0.02, y1c + 0.01, 2.62), M["pintura"], 0.01))
    for x in np.linspace(-1.0, 1.0, 9):
        partes.append(caixa("grade_taipal", (x - 0.02, y1c - 0.06, 2.20), (x + 0.02, y1c, 2.58), M["chassi"], 0.0))
    for lado in (1, -1):
        partes.append(caixa("trava", (lado * 0.90 - 0.04, y0c - 0.03, Z_GUARDA - 0.18), (lado * 0.90 + 0.04, y0c + 0.005, Z_GUARDA - 0.06), M["aco"], 0.004))

    # ---------------------------------------------- traseira
    yb = y0c - 0.10
    partes.append(caixa("parachoque_t", (-1.10, yb - 0.08, 0.42), (1.10, yb, 0.60), M["zebrado"], 0.01))
    det.quad_traseiro(-1.09, 1.09, 0.43, 0.59, yb - 0.083, M["zebrado"])
    for lado in (1, -1):
        partes.append(caixa("suporte_parachoque", (lado * 0.46 - 0.04, yb, 0.42), (lado * 0.46 + 0.04, y0c + 0.10, 0.86), M["chassi"], 0.0))
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.68, lado * 1.02))
        partes.append(caixa("caixa_lanterna", (x0 - 0.02, y0c - 0.02, 0.70), (x1 + 0.02, y0c + 0.10, 0.88), M["chassi"], 0.008))
        lan.quad_traseiro(x0, x1, 0.72, 0.86, y0c - 0.026, M["lanterna"], espelhar_uv=(lado < 0))
    partes.append(caixa("suporte_placa_t", (-0.215, y0c - 0.03, 0.66), (0.215, y0c - 0.02, 0.82), M["chassi"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.67, 0.81, y0c - 0.032, M["placa"])
    # Para-barros atrás das rodas de trás.
    for lado in (1, -1):
        a, b = sorted((lado * (RODA_X - DUPLA - 0.16), lado * (RODA_X + 0.16)))
        partes.append(caixa("parabarro", (a, EIXO_TRAS - 0.62, 0.12), (b, EIXO_TRAS - 0.60, Z_ASSOALHO - 0.06), M["borracha"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    rodas(M)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=7.4)
