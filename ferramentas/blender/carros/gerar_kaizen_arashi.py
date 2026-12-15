"""Gera o Kaizen Arashi, o roadster da Kaizen.

Conversível japonês de dois lugares do começo dos anos 90, leve e de tração
traseira: nariz baixo e arredondado com faróis fixos finos e uma boca oval,
para-brisa inclinado com moldura preta, cockpit aberto com bancos, painel e
volante, capota de lona recolhida atrás dos bancos, lanternas horizontais,
escape duplo e rodas de liga de sete raios. Estilo PS2.

O cockpit é oco: a carroceria é maciça só na frente e atrás, e no meio há o
assoalho e as portas, como a caçamba das picapes. O hardtop e a aba de
porta-malas são peças de estilo (categoria aerofólio).

    blender --background --python ferramentas/blender/carros/gerar_kaizen_arashi.py [-- --previa]
    (ou: python gerar_kaizen_arashi.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/kaizen_arashi.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402

NOME = "kaizen_arashi"
COR_PINTURA = (0.92, 0.70, 0.08)    # amarelo girassol
RODA_X = 0.76                       # mesmo pneu do Hayate
W = 0.83
Z_CINT = 0.80
Y_PAINEL = 0.40                     # onde o cockpit começa (frente)
Y_COCKPIT_T = -0.78                 # onde o cockpit termina (atrás)
PAREDE = 0.05


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito fixo, fino e largo, com a lente lisa e o pisca por fora."""
    w, h = 128, 32
    img = nova_img(w, h, (0.05, 0.05, 0.06))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx >= 3) & (xx < 100) & (yy >= 3) & (yy < h - 3)
    base = 0.66 + 0.22 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.97
    img[lente, 2] = base[lente]
    for cx in (28, 70):
        d = np.hypot(xx - cx, (yy - 16) * 1.3)
        refl = lente & (d < 13)
        img[refl, :3] = np.clip(0.55 + 0.4 * (1 - d[refl, None] / 13), 0, 1)
    ret(img, 103, 3, w - 3, h - 3, (0.92, 0.46, 0.05))
    img[(xx > 103) & (yy % 4 == 0), :3] *= 0.75
    return img


def tex_boca():
    """Boca oval da frente: tela preta com a borda arredondada."""
    w, h = 128, 32
    img = nova_img(w, h, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:h, 0:w]
    dentro = ((xx - 63.5) / 62.0) ** 2 + ((yy - 15.5) / 15.0) ** 2 < 1.0
    img[dentro] = (0.03, 0.03, 0.035, 1.0)
    tela = dentro & ((xx + yy) % 6 < 2)
    img[tela, :3] = (0.10, 0.10, 0.11)
    borda = dentro & (((xx - 63.5) / 62.0) ** 2 + ((yy - 15.5) / 15.0) ** 2 > 0.80)
    img[borda, :3] = (0.015, 0.015, 0.015)
    return img


def tex_lanterna():
    """Lanterna direita horizontal; de dentro para fora: ré, freio, seta."""
    w, h = 128, 40
    img = nova_img(w, h, (0.05, 0.05, 0.05))
    ret(img, 3, 3, 30, h - 3, (0.82, 0.82, 0.80))
    ret(img, 33, 3, 98, h - 3, (0.74, 0.04, 0.03))
    ret(img, 101, 3, w - 3, h - 3, (0.92, 0.44, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 6 == 0) & (yy > 2) & (yy < h - 2), :3] *= 0.7
    img[(yy > 2) & (yy < 12), :3] = np.clip(img[(yy > 2) & (yy < 12), :3] * 1.25, 0, 1)
    return img


def tex_painel_traseiro():
    """Faixa preta entre as lanternas, com KAIZEN em letras claras."""
    w, h = 256, 40
    img = nova_img(w, h, (0.04, 0.04, 0.045))
    x = (w - largura_texto("KAIZEN", 4, 2)) // 2
    texto(img, "KAIZEN", x, 6, 4, (0.78, 0.78, 0.80), 2)
    return img


def tex_roda():
    """Roda de liga de sete raios finos, prata com aba polida."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    raio_aro = 0.215 / 0.325
    aro = r < raio_aro
    img[aro, :3] = (0.03, 0.03, 0.03)
    raios = aro & (r > 0.15) & (np.cos(ang * 7) > 0.80 - 0.15 * r)
    img[raios, :3] = (0.66, 0.67, 0.70)
    img[aro & (r > raio_aro - 0.06), :3] = (0.82, 0.83, 0.85)
    img[r < 0.18, :3] = (0.60, 0.61, 0.64)
    img[r < 0.07, :3] = (0.12, 0.12, 0.13)
    luz = raios & (yy < c)
    img[luz, :3] = np.clip(img[luz, :3] + 0.1, 0, 1)
    return img


def tex_letreiro_arashi():
    return tex_letreiro("ARASHI 1.8")


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("arashi_farol", tex_farol(), pasta),
        "boca": salvar_png("arashi_boca", tex_boca(), pasta),
        "lanterna": salvar_png("arashi_lanterna", tex_lanterna(), pasta),
        "painel": salvar_png("arashi_painel_traseiro", tex_painel_traseiro(), pasta),
        "placa": salvar_png("arashi_placa", tex_placa("IHT-1990"), pasta),
        "modelo": salvar_png("arashi_letreiro", tex_letreiro_arashi(), pasta),
        "roda": salvar_png("arashi_roda", tex_roda(), pasta),
        "pneu": salvar_png("arashi_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("arashi_flanco", tex_flanco("ASFALTEC SPORT 185-60 R14"), pasta),
    }
    # amarelo sólido com verniz (pouco metal)
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.1, aspereza_pintura=0.3)
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "boca": material("boca", (1, 1, 1), 0.1, 0.7, T["boca"], recorte=True),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "painel": material("painel_traseiro", (1, 1, 1), 0.2, 0.3, T["painel"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "modelo": material("letreiro_arashi", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.7, 0.3, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "estofado": material("estofado", (0.06, 0.055, 0.05), 0.0, 0.8),
        "lona": material("lona", (0.03, 0.03, 0.035), 0.0, 0.85),
        "ambar": material("luz_lateral", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    def afinar(co):
        """Nariz e traseira arredondados em planta; flanco entrando no alto."""
        if co.y > 1.60:
            t = (co.y - 1.60) / 0.40
            co.x *= 1.0 - 0.10 * t * t
        if co.y < -1.60:
            t = (-1.60 - co.y) / 0.36
            co.x *= 1.0 - 0.07 * t * t
        if co.z > 0.58 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.05 * (co.z - 0.58) / 0.22
        return co

    # ---------------------------------------------- frente maciça (até o painel)
    perfil_frente = sem_repetidos([
        (Y_PAINEL, 0.22), (Y_PAINEL, Z_CINT),
        (0.95, 0.795), (1.55, 0.745), (1.88, 0.665), (1.97, 0.60),
        (1.995, 0.38), (1.95, 0.27),
    ] + arco_caixa(EIXO_DIANT, 0.40, 0.27, pontos=15) + [(0.84, 0.22)])
    frente = solido_extrudado("frente", perfil_frente, -W, W, M["pintura"],
                              chanfro=0.05, segmentos=3, ajuste=afinar, tampas_retas=True)
    partes.append(frente)

    # ---------------------------------------------- traseira maciça (deck)
    perfil_tras = sem_repetidos([
        (-1.88, 0.29), (-1.945, 0.38), (-1.96, 0.72), (-1.93, 0.79),
        (-1.60, Z_CINT + 0.01), (Y_COCKPIT_T, Z_CINT),
        (Y_COCKPIT_T, 0.22), (-0.80, 0.22),
    ] + arco_caixa(EIXO_TRAS, 0.41, 0.29, pontos=15))
    traseira = solido_extrudado("traseira", perfil_tras, -W, W, M["pintura"],
                                chanfro=0.05, segmentos=3, ajuste=afinar, tampas_retas=True)
    partes.append(traseira)
    lataria_obj = [frente, traseira]

    # ---------------------------------------------- cockpit aberto
    partes.append(caixa("assoalho", (-W + 0.02, Y_COCKPIT_T - 0.01, 0.22), (W - 0.02, Y_PAINEL + 0.01, 0.50),
                        M["pintura"], 0.03))
    perfil_porta = [(Y_COCKPIT_T - 0.01, 0.22), (Y_COCKPIT_T - 0.01, Z_CINT - 0.005),
                    (Y_PAINEL + 0.01, Z_CINT - 0.005), (Y_PAINEL + 0.01, 0.22)]
    for lado in (1, -1):
        a, b = sorted((lado * (W - PAREDE), lado * W))
        porta = solido_extrudado("porta", perfil_porta, a, b, M["pintura"],
                                 chanfro=0.018, segmentos=2, ajuste=afinar, tampas_retas=True)
        partes.append(porta)
        lataria_obj.append(porta)
        a, b = sorted((lado * (W - PAREDE - 0.01), lado * (W - PAREDE)))
        partes.append(caixa("forro_porta", (a, Y_COCKPIT_T + 0.02, 0.50), (b, Y_PAINEL - 0.02, Z_CINT - 0.03),
                            M["estofado"], 0.0))
    partes.append(caixa("painel", (-W + PAREDE, Y_PAINEL - 0.14, 0.50), (W - PAREDE, Y_PAINEL + 0.02, 0.82),
                        M["plastico"], 0.03))
    partes.append(caixa("console", (-0.10, -0.30, 0.50), (0.10, Y_PAINEL - 0.12, 0.62), M["plastico"], 0.02))
    partes.append(cilindro("alavanca", (0, -0.05, 0.67), 0.012, 0.10, "Z", M["cromo"], 6))
    for lado in (1, -1):
        x = lado * 0.33
        partes.append(caixa("banco", (x - 0.22, -0.62, 0.50), (x + 0.22, -0.16, 0.60), M["estofado"], 0.03))
        encosto = caixa("encosto", (x - 0.20, -0.06, -0.21), (x + 0.20, 0.06, 0.21), M["estofado"], 0.03)
        encosto.location = (x, -0.62, 0.80)
        encosto.rotation_euler = (math.radians(-14), 0, 0)
        partes.append(encosto)
        partes.append(caixa("apoio_cabeca", (x - 0.10, -0.72, 1.01), (x + 0.10, -0.63, 1.09), M["estofado"], 0.025))
    volante = cilindro("volante", (-0.33, Y_PAINEL - 0.20, 0.80), 0.17, 0.03, "Y", M["plastico"], 16)
    volante.rotation_euler = (math.radians(90 - 25), 0, 0)
    partes.append(volante)
    coluna = cilindro("coluna", (-0.33, Y_PAINEL - 0.10, 0.75), 0.03, 0.22, "Y", M["plastico"], 8)
    coluna.rotation_euler = (math.radians(90 - 25), 0, 0)
    partes.append(coluna)
    # Capota de lona recolhida atrás dos bancos.
    partes.append(solido_extrudado("capota_recolhida", [(Y_COCKPIT_T + 0.02, Z_CINT - 0.02),
                  (Y_COCKPIT_T + 0.02, 0.86), (-0.86, 0.89), (-1.02, 0.86), (-1.04, Z_CINT)],
                  -0.70, 0.70, M["lona"], chanfro=0.035, segmentos=3, tampas_retas=True))

    # ---------------------------------------------- para-brisa
    base_pb, topo_pb = (Y_PAINEL + 0.02, Z_CINT), (0.08, 1.13)
    vid = Malha("vidros")
    for (x0, x1, m, d) in ((-0.70, 0.70, M["vidro"], 0.0),):
        vid.face([(x0, base_pb[0] + d, base_pb[1]), (x1, base_pb[0] + d, base_pb[1]),
                  (x1 * 0.97, topo_pb[0] + d, topo_pb[1]), (x0 * 0.97, topo_pb[0] + d, topo_pb[1])], m)
    partes.append(vid.objeto())
    for lado in (1, -1):
        a, b = sorted((lado * 0.68, lado * 0.73))
        partes.append(solido_extrudado("coluna_a", [(base_pb[0] + 0.03, base_pb[1] - 0.02), (base_pb[0] - 0.02, base_pb[1] - 0.02),
                      (topo_pb[0] - 0.02, topo_pb[1]), (topo_pb[0] + 0.03, topo_pb[1])],
                      a, b, M["plastico"], chanfro=0.008, segmentos=1))
    partes.append(solido_extrudado("moldura_topo", [(topo_pb[0] + 0.035, topo_pb[1] - 0.04), (topo_pb[0] - 0.025, topo_pb[1] - 0.04),
                  (topo_pb[0] - 0.03, topo_pb[1] + 0.012), (topo_pb[0] + 0.03, topo_pb[1] + 0.012)],
                  -0.73, 0.73, M["plastico"], chanfro=0.008, segmentos=1))
    partes.append(caixa("retrovisor_int", (-0.07, topo_pb[0] - 0.04, 1.05), (0.07, topo_pb[0] - 0.01, 1.09), M["plastico"], 0.008))

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    yf = 1.992
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.36, lado * 0.72))
        far.quad_frontal(x0, x1, 0.48, 0.56, yf - 0.012, M["farol"], espelhar_uv=(lado < 0))
    det.quad_frontal(-0.36, 0.36, 0.29, 0.41, yf + 0.004, M["boca"])
    partes.append(caixa("emblema", (-0.05, yf - 0.03, 0.49), (0.05, yf + 0.005, 0.54), M["cromo"], 0.01))
    partes.append(caixa("suporte_placa", (-0.215, yf - 0.02, 0.255), (0.215, yf + 0.012, 0.39), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.265, 0.38, yf + 0.014, M["placa"])
    partes.append(caixa("labio", (-0.70, 1.86, 0.20), (0.70, 1.99, 0.25), M["plastico"], 0.015))

    # ---------------------------------------------- traseira
    yt = -1.962
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.30, lado * 0.74))
        lan.quad_traseiro(x0, x1, 0.56, 0.68, yt, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.30, 0.30, 0.56, 0.68, yt, M["painel"])
    det.quad_traseiro(0.40, 0.72, 0.70, 0.735, yt - 0.002, M["modelo"])
    partes.append(caixa("suporte_placa_t", (-0.215, yt - 0.012, 0.37), (0.215, yt + 0.02, 0.51), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.38, 0.50, yt - 0.014, M["placa"])
    partes.append(caixa("difusor", (-0.66, -1.97, 0.22), (0.66, -1.84, 0.30), M["plastico"], 0.015))
    for x in (-0.36, -0.48):
        partes.append(cilindro("escapamento", (x, -1.94, 0.255), 0.03, 0.14, "Y", M["cromo"], 10))
        partes.append(cilindro("escapamento_boca", (x, -2.011, 0.255), 0.021, 0.004, "Y", M["chassi"], 10))

    # ---------------------------------------------- laterais
    lataria = Superficie(*lataria_obj)
    # juntas das portas, do capô e da tampa do porta-malas, coladas na lataria
    for y in (Y_PAINEL - 0.004, Y_COCKPIT_T + 0.004):
        lataria.friso_lateral(det, [(y, 0.28), (y, Z_CINT - 0.03)], 0.008, M["junta"], desloc=0.002, passos=60)
    for x in (0.66, -0.66):
        lataria.friso_topo(det, [(x, Y_PAINEL + 0.08), (x, 1.80)], 0.008, M["junta"], desloc=0.002, passos=70)
        lataria.friso_topo(det, [(x, -1.12), (x, -1.86)], 0.008, M["junta"], desloc=0.002, passos=40)
    for y in (Y_PAINEL + 0.08, -1.12):
        lataria.friso_topo(det, [(-0.66, y), (0.66, y)], 0.008, M["junta"], desloc=0.002, passos=40)
    # maçaneta num rebaixo; retrovisor na cor do carro, com espelho
    lataria.placa_lateral(det, -0.675, -0.545, 0.688, 0.737, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.66, -0.56, 0.70, 0.725, 0.010, M["plastico"], 0.005)
    partes += caixa_lados("retrovisor", 0.78, 0.92, 0.22, 0.32, 0.84, 0.93, M["pintura"], 0.03)
    partes += caixa_lados("retrovisor_base", 0.74, 0.80, 0.24, 0.32, 0.79, 0.85, M["plastico"], 0.008)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.795, lado * 0.905))
        det.quad_traseiro(x0, x1, 0.852, 0.918, 0.216, M["cromo"])
    # luz lateral âmbar e tampa do tanque coladas na lataria
    lataria.placa_lateral(det, 1.73, 1.83, 0.48, 0.52, M["ambar"], 0.003, divisoes=(3, 2))
    lataria.placa_lateral(det, -1.86, -1.74, 0.60, 0.70, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -1.853, -1.747, 0.607, 0.693, M["pintura"], 0.003, uv=False, lados=(1,))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.58, 0.60, yc - 0.40, yc + 0.40, 0.18, 0.66, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.58, 0.74, yc - 0.40, yc + 0.40, 0.66, 0.68, M["chassi"], 0.0)
    partes.append(caixa("chassi", (-0.74, -1.85, 0.19), (0.74, 1.90, 0.225), M["chassi"], 0.0))
    partes.append(cilindro("antena", (-0.74, -1.20, 1.0), 0.004, 0.40, "Z", M["cromo"], 4))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=0.185, raio_aro=0.215,
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.0)
