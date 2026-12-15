"""Gera o Castellani Bastione, o supercarro em cunha da Castellani.

Supercarro italiano de duas portas do meio dos anos 70, com V12 central:
baixíssimo e anguloso, nariz em cunha com faróis escamoteáveis (sobem à
noite, como no Kaizen Hayate), para-brisa quase deitado, cabine curta,
tomada NACA na porta, entradas de ar enormes atrás das portas e tomadas
elevadas sobre os ombros, tampa do motor com venezianas, traseira alta com
grade preta entre as lanternas, escape quádruplo e rodas de cinco furos
com pneus largos. Estilo PS2.

Os faróis escamoteáveis são os objetos escamoteavel_e e escamoteavel_d,
com a origem na dobradiça, iguais aos do Hayate (mesmo comprimento e
inclinação de capô), para que as peças de faróis móveis sirvam.

A asa em V e o kit de paralamas são peças de estilo (categoria aerofólio).
Usa o pneu do Tropeiro.

    blender --background --python ferramentas/blender/carros/gerar_castellani_bastione.py [-- --previa]
    (ou: python gerar_castellani_bastione.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/castellani_bastione.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import bpy, np  # noqa: E402
from gerar_kaizen_hayate import farol_escamoteavel  # noqa: E402

NOME = "castellani_bastione"
COR_PINTURA = (0.86, 0.62, 0.04)    # amarelo
RODA_X = 0.79
LARGURA_PNEU = 0.22
W = 0.92
Z_TETO = 1.08
YF = 2.20
YT = -2.15
ANGULO_ABERTO = 80.0                # igual ao do CarroVisual; usado na prévia


def z_capo(y):
    """Capô em cunha: cai 0,1 a cada metro até o nariz, como no Hayate."""
    return 0.62 + (YF - y) * 0.1


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Lente do farol escamoteável: dois redondos lado a lado."""
    w, h = 128, 96
    img = nova_img(w, h, (0.04, 0.04, 0.045))
    yy, xx = np.mgrid[0:h, 0:w]
    for cx in (34, 94):
        d = np.hypot(xx - cx, yy - 48)
        img[d < 26] = (0.84, 0.85, 0.87, 1)
        lente = d < 22
        base = 0.66 + 0.24 * (1 - yy / h)
        img[lente, 0] = base[lente] * 0.95
        img[lente, 1] = base[lente] * 0.96
        img[lente, 2] = base[lente]
        img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.86
    return img


def tex_frente():
    """Faixa do nariz: lanternas de posição e piscas nas pontas, entrada de ar no meio."""
    w, h = 256, 24
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for x in range(70, 186, 5):
        ret(img, x, 3, x + 3, h - 3, (0.10, 0.10, 0.11))
    for x0, cor in ((4, (0.88, 0.50, 0.08)), (34, (0.90, 0.90, 0.86)),
                    (190, (0.90, 0.90, 0.86)), (220, (0.88, 0.50, 0.08))):
        ret(img, x0, 4, x0 + 30, h - 4, cor)
    return img


def tex_lanterna():
    """Lanterna direita: três blocos (ré, freio, seta) com moldura escura."""
    w, h = 192, 48
    img = nova_img(w, h, (0.05, 0.05, 0.055))
    ret(img, 4, 4, 60, h - 4, (0.80, 0.80, 0.78))
    ret(img, 64, 4, 140, h - 4, (0.62, 0.04, 0.04))
    ret(img, 144, 4, w - 4, h - 4, (0.80, 0.42, 0.06))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 6 == 0) & (yy > 4) & (yy < h - 4), :3] *= 0.7
    return img


def tex_grade_traseira():
    w, h = 192, 48
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for y in range(3, h - 2, 5):
        ret(img, 2, y, w - 2, y + 2, (0.12, 0.12, 0.13))
    x = (w - largura_texto("CASTELLANI", 2, 2)) // 2
    ret(img, x - 4, 18, w - x + 4, 30, (0.02, 0.02, 0.025))
    texto(img, "CASTELLANI", x, 20, 2, (0.85, 0.85, 0.87), 2)
    return img


def tex_veneziana():
    w, h = 64, 64
    img = nova_img(w, h, (0.02, 0.02, 0.025))
    for x in range(2, w - 2, 6):
        ret(img, x, 2, x + 3, h - 2, (0.14, 0.14, 0.15))
    return img


def tex_roda():
    """Roda de cinco furos grandes (disco de magnésio) com aba e porca central."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    raio_aro = 0.21 / 0.325
    aro = r < raio_aro
    img[aro, :3] = (0.62, 0.60, 0.52)
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2
        fx, fy = c + math.cos(a) * 0.38 * c, c + math.sin(a) * 0.38 * c
        img[np.hypot(xx - fx, yy - fy) < 0.15 * c, :3] = (0.05, 0.05, 0.05)
    img[aro & (r > raio_aro - 0.06), :3] = (0.82, 0.83, 0.85)
    img[r < 0.13, :3] = (0.80, 0.81, 0.83)
    img[r < 0.06, :3] = (0.95, 0.80, 0.10)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("bastione_farol", tex_farol(), pasta),
        "frente": salvar_png("bastione_frente", tex_frente(), pasta),
        "lanterna": salvar_png("bastione_lanterna", tex_lanterna(), pasta),
        "grade_t": salvar_png("bastione_grade_traseira", tex_grade_traseira(), pasta),
        "veneziana": salvar_png("bastione_veneziana", tex_veneziana(), pasta),
        "placa": salvar_png("bastione_placa", tex_placa("IHT-1974"), pasta),
        "roda": salvar_png("bastione_roda", tex_roda(), pasta),
        "pneu": salvar_png("bastione_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("bastione_flanco", tex_flanco("VALCORSA GT 225-50 R15"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.1, aspereza_pintura=0.22)   # sólido com verniz
    M.update({
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "frente": material("frente", (1, 1, 1), 0.2, 0.3, T["frente"], emissao=0.15),
        "lanterna": material("lanterna", (1, 1, 1), 0.2, 0.15, T["lanterna"], emissao=0.25),
        "grade_t": material("grade_traseira", (1, 1, 1), 0.3, 0.4, T["grade_t"]),
        "veneziana": material("veneziana", (1, 1, 1), 0.3, 0.5, T["veneziana"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "roda": material("roda", (1, 1, 1), 0.7, 0.3, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "ambar": material("pisca", (0.92, 0.45, 0.05), 0.1, 0.3, emissao=0.3),
        "vermelho": material("refletor", (0.55, 0.03, 0.03), 0.1, 0.3, emissao=0.2),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    def cunha(co):
        """Nariz afinado em planta e flanco que fecha no alto."""
        if co.y > 1.90:
            t = min(1.0, (co.y - 1.90) / 0.30)
            co.x *= 1.0 - 0.05 * t * t
        if co.y < -1.95:
            t = min(1.0, (-1.95 - co.y) / 0.20)
            co.x *= 1.0 - 0.02 * t * t
        if co.z > 0.56 and abs(co.x) > 0.45:
            co.x *= 1.0 - 0.05 * (co.z - 0.56) / 0.34
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.04, 0.30), (YT, 0.40), (YT, 0.89), (YT + 0.02, 0.90),
        (-1.50, 0.90), (-0.70, 0.86), (0.70, z_capo(0.70)),
        (YF, z_capo(YF)), (YF + 0.01, 0.55), (YF, 0.40), (YF - 0.06, 0.28),
    ] + arco_caixa(EIXO_DIANT, 0.40, 0.28, pontos=15, expoente=2.0) + [(0.84, 0.23), (-0.80, 0.23)]
        + arco_caixa(EIXO_TRAS, 0.42, 0.28, pontos=15, expoente=2.0))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.035, segmentos=3, ajuste=cunha, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine baixa
    cab = Cabine(0.77, Z_TETO, W * 0.93, W * 0.70)
    pb = [(0.70, 0.77), (-0.26, Z_TETO)]
    vt = [(-1.50, 0.90), (-0.72, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.03))

    vid = Malha("vidros")
    # Contorno preto da janela com borracha em volta e no vidro; borracha
    # saliente no para-brisa e no vidro traseiro.
    dlo = [(0.62, 0.785), (-0.23, 1.065), (-0.66, 1.065), (-0.66, 0.855)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["vedacao"], 0.011, 0.004)
    jan = [(0.52, 0.80), (-0.22, 1.05), (-0.62, 1.05), (-0.62, 0.865)]
    cab.janela_lateral(vid, jan, M["vidro"], 0.007)
    cabine_moldura_lateral(cab, vid, jan, 0.010, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, *pb, 0.04, 0.07, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.04, 0.07, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.55, 0.28, M["vidro"], 0.006, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.55, 0.28, 0.020, M["vedacao"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")
    # Venezianas na tampa do motor, rente à inclinação da cabine e ao deque.
    det.quad_topo(-0.55, 0.55, -2.05, -1.55, lambda y: 0.90, M["veneziana"], 0.004)

    # ---------------------------------------------- frente
    det.quad_frontal(-0.80, 0.80, 0.44, 0.52, YF + 0.012, M["frente"])
    partes.append(caixa("labio", (-0.84, YF - 0.12, 0.24), (0.84, YF + 0.03, 0.30), M["plastico"], 0.02))
    partes.append(caixa("suporte_placa", (-0.215, YF + 0.005, 0.305), (0.215, YF + 0.015, 0.425), M["plastico"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.31, 0.42, YF + 0.017, M["placa"])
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
        x0, x1 = sorted((lado * 0.38, lado * 0.86))
        lan.quad_traseiro(x0, x1, 0.62, 0.76, yl, M["lanterna"], espelhar_uv=(lado < 0))
        # aro preto em relevo, por dentro da máscara das lanternas
        # personalizadas (x 0,377–0,863, z 0,617–0,763, até y -2,162)
        aro_retangular(det, x0 + 0.0025, x1 - 0.0025, 0.6225, 0.7575, YT, 0.008, 0.0025,
                       M["plastico"], frente=False)
    det.quad_traseiro(-0.38, 0.38, 0.56, 0.82, yl, M["grade_t"])
    partes.append(caixa("saia_t", (-0.88, YT - 0.06, 0.24), (0.88, YT + 0.10, 0.42), M["plastico"], 0.03))
    partes.append(caixa("recesso_placa", (-0.22, YT - 0.003, 0.43), (0.22, YT + 0.02, 0.55), M["plastico"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.435, 0.545, YT - 0.006, M["placa"])
    for x in (-0.20, -0.08, 0.08, 0.20):
        partes.append(cilindro("escapamento", (x, YT - 0.05, 0.30), 0.035, 0.16, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais
    # juntas das portas, da tampa dianteira (entre os faróis escamoteáveis)
    # e da tampa do motor, coladas na lataria
    for y, z1 in ((0.625, 0.765), (-0.695, 0.845)):
        lataria.friso_lateral(det, [(y, 0.335), (y, z1)], 0.008, M["junta"], desloc=0.002, passos=70)
    for x in (0.385, -0.385):
        lataria.friso_topo(det, [(x, 0.74), (x, 2.14)], 0.008, M["junta"], desloc=0.002, passos=14)
    lataria.friso_topo(det, [(-0.385, 0.74), (0.385, 0.74)], 0.008, M["junta"], desloc=0.002, passos=4)
    for x in (0.62, -0.62):
        lataria.friso_topo(det, [(x, -1.52), (x, -2.10)], 0.008, M["junta"], desloc=0.002, passos=10)
    for y in (-1.52, -2.10):
        lataria.friso_topo(det, [(-0.62, y), (0.62, y)], 0.008, M["junta"], desloc=0.002, passos=8)
    # Tomada NACA na porta e a entrada grande atrás dela, rentes ao flanco
    # (que fecha nessa altura) em vez de caixas saltadas; aletas na cor do carro.
    lataria.placa_lateral(det, -0.10, 0.40, 0.60, 0.66, M["chassi"], 0.002, uv=False, divisoes=(8, 2))
    # A entrada desce até 0,60 só onde há lataria: sobre a roda de trás o
    # fundo acompanha o arco (antes a caixa ficava solta na frente do pneu).
    def fundo(y):
        z = 0.60
        while True:
            try:
                lataria.lateral(1, y, z)
                return z + 0.012
            except ValueError:
                z += 0.005
    faixas = [-1.30 + i * 0.015 for i in range(37)]
    bases = [fundo(y + 0.0075) for y in faixas[:-1]]
    for y0, y1, z0 in zip(faixas, faixas[1:], bases):
        lataria.placa_lateral(det, y0, y1, z0, 0.84, M["chassi"], 0.002, uv=False, divisoes=(1, 6))
    for z in (0.646, 0.706, 0.766):
        y0 = next(y for y, z0 in zip(faixas, bases) if z0 < z - 0.012)
        lataria.friso_lateral(det, [(y0, z), (-0.76, z)], 0.012, M["pintura"], desloc=0.006, passos=10)
    # Tomadas elevadas sobre os ombros, abertas para a frente.
    for lado in (1, -1):
        a, b = sorted((lado * 0.56, lado * 0.84))
        partes.append(solido_extrudado("tomada_ombro", [(-0.76, 0.875), (-1.20, 0.90), (-1.20, 1.00), (-0.76, 0.98)],
                                       a, b, M["pintura"], 0.015, segmentos=2, tampas_retas=True))
        det.face([(a, -0.755, 0.89), (b, -0.755, 0.89), (b, -0.755, 0.97), (a, -0.755, 0.97)]
                 if lado < 0 else
                 [(b, -0.755, 0.89), (a, -0.755, 0.89), (a, -0.755, 0.97), (b, -0.755, 0.97)], M["chassi"])
    partes += caixa_lados("soleira", W - 0.02, W + 0.015, -0.78, 0.84, 0.23, 0.33, M["plastico"], 0.008)
    partes += caixa_lados("retrovisor", 0.76, 0.93, 0.36, 0.48, 0.86, 0.93, M["plastico"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.775, lado * 0.915))
        det.quad_traseiro(x0, x1, 0.872, 0.918, 0.356, M["cromo"])
    # repetidores nas pontas dos paralamas e tampa do tanque à direita
    lataria.placa_lateral(det, 1.92, 2.04, 0.45, 0.48, M["ambar"], 0.003, divisoes=(3, 2))
    lataria.placa_lateral(det, -2.02, -1.92, 0.62, 0.65, M["vermelho"], 0.003, divisoes=(3, 2))
    lataria.placa_lateral(det, -1.90, -1.77, 0.72, 0.82, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -1.893, -1.777, 0.727, 0.813, M["pintura"], 0.003, uv=False, lados=(1,))
    for yc, raio in ((EIXO_DIANT, 0.40), (EIXO_TRAS, 0.42)):
        topo = 0.28 + raio
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - raio + 0.01, yc + raio - 0.01, 0.16, topo, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.88, yc - raio + 0.02, yc + raio - 0.02, topo - 0.02, topo, M["chassi"], 0.0)
    partes.append(caixa("limpador", (-0.30, 0.66, 0.775), (0.20, 0.69, 0.795), M["plastico"], 0.004))
    partes.append(caixa("chassi", (-0.72, -2.00, 0.19), (0.72, 2.05, 0.235), M["chassi"], 0.0))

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
    executar(NOME, construir, comprimento=4.38)
    if "--previa" in sys.argv:
        previa_abertos()
