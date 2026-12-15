"""Gera o Kaizen Hayate, o esportivo japonês leve feito para a serra.

Cupê de 3 portas (liftback) inspirado nos japoneses de tração traseira dos
anos 80: nariz em cunha com faróis escamoteáveis, pintura em dois tons (cor
em cima, preto embaixo), vidro traseiro longo e inclinado, pequeno aerofólio
e rodas de 8 raios. Estilo dos jogos de PS2.

Os faróis escamoteáveis são os objetos escamoteavel_e e escamoteavel_d, com a
origem na dobradiça (borda traseira). Fechados, a tampa fica rente ao capô e
a lente fica virada para baixo; girando cerca de 80° em X, a frente sobe e a
lente fica de frente. Quem gira é o CarroVisual, à noite.

    blender --background --python ferramentas/blender/carros/gerar_kaizen_hayate.py [-- --previa]
    (ou: python gerar_kaizen_hayate.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/kaizen_hayate.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import bmesh, bpy, np  # noqa: E402

NOME = "kaizen_hayate"
COR_PINTURA = (0.92, 0.92, 0.88)   # branco; o jogo aplica a cor do ModeloCarro
RODA_X = 0.76
W = 0.83
Z_DIVISA = 0.47                    # onde termina a cor e começa o preto
ANGULO_ABERTO = 80.0               # igual ao do CarroVisual; usado na prévia


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Lente retangular do farol escamoteável."""
    w, h = 128, 64
    img = nova_img(w, h, (0.05, 0.05, 0.05))
    ret(img, 4, 4, w - 4, h - 4, (0.5, 0.5, 0.52))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx >= 8) & (xx < w - 8) & (yy >= 8) & (yy < h - 8)
    base = 0.72 + 0.2 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 6 == 0) | (yy % 10 == 0)), :3] *= 0.8
    for cx in (40, 88):
        d = np.hypot(xx - cx, (yy - 32) * 1.3)
        b = lente & (d < 16)
        img[b, :3] = np.clip(img[b, :3] + (1 - d[b, None] / 16) * 0.3, 0, 1)
    return img


def tex_nariz():
    """Faixa do nariz: lanternas de canto, entrada de ar e emblema."""
    w, h = 256, 32
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for x0 in (0, w - 56):                           # lanternas de canto
        ret(img, x0 + 2, 3, x0 + 54, h - 3, (0.95, 0.55, 0.08))
        ret(img, x0 + 2 if x0 == 0 else x0 + 30, 3, x0 + 26 if x0 == 0 else x0 + 54, h - 3, (0.85, 0.85, 0.82))
    for y in range(6, h - 4, 5):                     # entrada de ar
        ret(img, 70, y, w - 70, y + 2, (0.12, 0.12, 0.13))
    ret(img, 118, 6, 138, 26, (0.75, 0.76, 0.78))    # emblema "K"
    ret(img, 120, 8, 136, 24, (0.6, 0.05, 0.05))
    texto(img, "K", 124, 9, 2, (0.95, 0.95, 0.95))
    return img


def tex_lanterna():
    """Lanterna direita; à esquerda (lado de dentro) a seta e a ré."""
    w, h = 192, 64
    img = nova_img(w, h, (0.04, 0.04, 0.04))
    ret(img, 3, 3, 46, h - 3, (0.95, 0.5, 0.06))
    ret(img, 48, 3, 78, h - 3, (0.82, 0.82, 0.8))
    ret(img, 80, 3, w - 3, h - 3, (0.72, 0.04, 0.03))
    yy, xx = np.mgrid[0:h, 0:w]
    img[((yy % 4) == 0) & (yy > 3) & (yy < h - 3), :3] *= 0.65
    return img


def tex_garnish():
    """Painel preto entre as lanternas, com o nome da marca."""
    w, h = 192, 48
    img = nova_img(w, h, (0.03, 0.03, 0.03))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(yy % 4) == 0, :3] = 0.07
    nome = "KAIZEN"
    x = (w - largura_texto(nome, 3)) // 2
    texto(img, nome, x, 14, 3, (0.82, 0.83, 0.85))
    return img


def tex_roda():
    """Roda de liga de 8 raios, grafite com aba polida."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    raio_aro = 0.215 / 0.325
    aro = r < raio_aro
    img[aro, :3] = (0.03, 0.03, 0.03)                       # fundo vazado
    raios = aro & (r > 0.14) & (np.abs(np.sin(ang * 4)) < 0.16 + 0.08 * (1 - r))
    img[raios, :3] = (0.30, 0.31, 0.33)
    img[aro & (r > raio_aro - 0.07), :3] = (0.78, 0.79, 0.81)  # aba
    img[r < 0.16, :3] = (0.34, 0.35, 0.37)
    img[r < 0.07, :3] = (0.7, 0.7, 0.72)
    return img


# ------------------------------------------------------------------ geometria

def dividir_perfil(perfil, c):
    """Divide um perfil lateral fechado na altura z = c.
    Retorna a parte de cima (um polígono) e as peças de baixo (lista)."""
    n = len(perfil)
    k = next(i for i, p in enumerate(perfil) if p[1] > c)
    pts = perfil[k:] + perfil[:k]
    cima, pecas, atual = [], [], None
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        if a[1] >= c:
            cima.append(a)
        else:
            atual.append(a)
        if (a[1] - c) * (b[1] - c) < 0:
            t = (c - a[1]) / (b[1] - a[1])
            x = (a[0] + t * (b[0] - a[0]), c)
            cima.append(x)
            if a[1] >= c:
                atual = [x]
            else:
                atual.append(x)
                pecas.append(atual)
                atual = None
    return cima, pecas


def farol_escamoteavel(nome, x0, x1, y_dobra, y_frente, z_capo, M, profundidade=0.13):
    """Farol escamoteável fechado, com a origem na dobradiça."""
    za, zb = z_capo(y_dobra) + 0.004, z_capo(y_frente) + 0.004
    u = Vector((0, y_frente - y_dobra, zb - za))
    comp = u.length
    u.normalize()
    n = Vector((0, -u.z, u.y))           # normal da tampa, para cima
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    xs = (x0, x1)

    def v(ix, a, b):
        return Vector((xs[ix], 0, 0)) + u * a - n * b

    cantos = {}
    for ix in (0, 1):
        for a in (0, comp):
            for b in (0, profundidade):
                cantos[(ix, a, b)] = bm.verts.new(v(ix, a, b))
    L, D = comp, profundidade
    faces = [
        ([(0, 0, 0), (1, 0, 0), (1, L, 0), (0, L, 0)], "pintura"),   # tampa
        ([(0, 0, D), (0, L, D), (1, L, D), (1, 0, D)], "farol"),     # lente (embaixo)
        ([(0, L, 0), (1, L, 0), (1, L, D), (0, L, D)], "pintura"),   # frente
        ([(0, 0, 0), (0, 0, D), (1, 0, D), (1, 0, 0)], "plastico"),  # traseira
        ([(0, 0, 0), (0, L, 0), (0, L, D), (0, 0, D)], "plastico"),  # lados
        ([(1, 0, 0), (1, 0, D), (1, L, D), (1, L, 0)], "plastico"),
    ]
    mats = ["pintura", "farol", "plastico"]
    for chaves, mat in faces:
        f = bm.faces.new([cantos[k] for k in chaves])
        f.material_index = mats.index(mat)
        if mat == "farol":
            for loop in f.loops:
                co = loop.vert.co
                loop[uv].uv = ((co.x - x0) / (x1 - x0) if x1 > x0 else 0.0,
                               co.dot(u) / L)
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(M[m])
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (0, y_dobra, za)
    return ob


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("kaizen_farol", tex_farol(), pasta),
        "nariz": salvar_png("kaizen_nariz", tex_nariz(), pasta),
        "lanterna": salvar_png("kaizen_lanterna", tex_lanterna(), pasta),
        "garnish": salvar_png("kaizen_painel_traseiro", tex_garnish(), pasta),
        "placa": salvar_png("kaizen_placa", tex_placa("KZN-0086"), pasta),
        "modelo": salvar_png("kaizen_letreiro_hayate", tex_letreiro("HAYATE"), pasta),
        "motor": salvar_png("kaizen_letreiro_dohc",
                            tex_letreiro("DOHC 16V", cor=(0.92, 0.92, 0.92)), pasta),
        "roda": salvar_png("kaizen_roda", tex_roda(), pasta),
        "pneu": salvar_png("kaizen_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("kaizen_flanco", tex_flanco("ASFALTEC 185-70 R14"), pasta),
    }
    # branco sólido com verniz (pouco metal)
    M = materiais_basicos(COR_PINTURA, 0.06, 0.3)
    M.update({
        "inferior": material("pintura_inferior", (0.025, 0.025, 0.028), 0.3, 0.35),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.5),
        "nariz": material("nariz", (1, 1, 1), 0.2, 0.3, T["nariz"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "garnish": material("painel_traseiro", (1, 1, 1), 0.3, 0.3, T["garnish"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "modelo": material("letreiro_hayate", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "motor": material("letreiro_dohc", (1, 1, 1), 0.0, 0.5, T["motor"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.6, 0.35, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.85, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.012, 0.010, 0.010), 0.0, 0.9),
    })

    partes = []

    # ---------------------------------------------- carroceria em dois tons
    z_cint = 0.835
    perfil = sem_repetidos([
        (-1.90, 0.30), (-1.95, 0.38), (-1.962, 0.84), (-1.935, 0.89),   # traseira
        (0.62, z_cint),                                                  # cintura
        (1.40, 0.775), (2.05, 0.71), (2.10, 0.69),                       # capô em cunha
        (2.112, 0.42), (2.06, 0.30),                                     # nariz
    ] + arco_caixa(EIXO_DIANT, 0.40, 0.30, pontos=15, expoente=2.8)
        + [(0.86, 0.24), (-0.81, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.40, 0.30, pontos=15, expoente=2.8))

    def z_capo(y):
        if y <= 1.40:
            return 0.775 + (1.40 - y) / 0.78 * (z_cint - 0.775)
        return 0.775 + (y - 1.40) / 0.65 * (0.71 - 0.775)

    def ajuste(co):
        if co.y > 1.85:                       # nariz afinado em planta
            t = (co.y - 1.85) / 0.27
            co.x *= 1.0 - 0.06 * t * t
        if co.y < -1.70:
            t = (-1.70 - co.y) / 0.27
            co.x *= 1.0 - 0.035 * t * t
        if co.z > 0.60 and abs(co.x) > 0.5:
            co.x *= 1.0 - 0.03 * (co.z - 0.60) / 0.24
        return co

    cima, baixo = dividir_perfil(perfil, Z_DIVISA)
    lataria_obj = [solido_extrudado("superior", cima, -W, W, M["pintura"], chanfro=0.035,
                                    segmentos=3, ajuste=ajuste, tampas_retas=True)]
    for peca in baixo:
        lataria_obj.append(solido_extrudado("inferior", peca, -W, W, M["inferior"], chanfro=0.035,
                                            segmentos=3, ajuste=ajuste, tampas_retas=True))
    partes += lataria_obj
    lataria = Superficie(*lataria_obj)

    # ---------------------------------------------- cabine
    cab = Cabine(z_cint, 1.28, 0.78, 0.64)
    para_brisa = ((0.62, z_cint), (-0.05, 1.28))
    tampa = ((-1.80, 0.885), (-0.95, 1.28))
    partes.append(cab.solido([para_brisa[0], para_brisa[1], tampa[1], tampa[0]],
                             M["pintura"], chanfro=0.04))

    # Vidros com borracha; a tampa traseira é toda de vidro.
    vid = Malha("vidros")
    dlo = [(0.52, 0.86), (-0.065, 1.25), (-0.98, 1.25), (-1.50, 0.86)]
    cab.janela_lateral(vid, dlo, M["plastico"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["vedacao"], 0.011, 0.004)
    for jan in ([(0.45, 0.88), (-0.085, 1.235), (-0.40, 1.235), (-0.40, 0.88)],
                [(-0.46, 0.88), (-0.46, 1.235), (-0.97, 1.235), (-1.40, 0.88)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.010, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, *para_brisa, 0.045, 0.07, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *para_brisa, 0.045, 0.07, 0.022, M["vedacao"], True)
    cab.vidro_inclinado(vid, *tampa, 0.045, 0.075, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, *tampa, 0.045, 0.075, 0.022, M["vedacao"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    det.quad_frontal(-0.74, 0.74, 0.545, 0.635, 2.114, M["nariz"])
    partes.append(caixa("parachoque_d", (-0.85, 2.03, 0.25), (0.85, 2.17, 0.45), M["plastico"], 0.04))
    partes += caixa_lados("parachoque_d_lat", 0.80, 0.855, 1.76, 2.10, 0.26, 0.44, M["plastico"], 0.015)
    partes.append(caixa("entrada_ar", (-0.45, 2.165, 0.29), (0.45, 2.175, 0.33), M["chassi"], 0.003))
    det.quad_frontal(-0.20, 0.20, 0.335, 0.445, 2.177, M["placa"])
    # recorte dos faróis no capô (fresta escura em volta da tampa)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.40, lado * 0.79))
        det.quad_topo(x0, x1, 1.665, 1.995, z_capo, M["chassi"], 0.002)
    for nome, lado in (("escamoteavel_e", -1), ("escamoteavel_d", 1)):
        x0, x1 = sorted((lado * 0.41, lado * 0.78))
        farol_escamoteavel(nome, x0, x1, 1.67, 1.99, z_capo, M)

    # ---------------------------------------------- traseira
    yt = -1.965
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.30, lado * 0.80))
        lan.quad_traseiro(x0, x1, 0.585, 0.77, yt, M["lanterna"], espelhar_uv=(lado < 0))
    det.quad_traseiro(-0.30, 0.30, 0.60, 0.755, yt + 0.002, M["garnish"])
    det.quad_traseiro(0.40, 0.75, 0.79, 0.835, yt - 0.002, M["modelo"])
    partes.append(caixa("parachoque_t", (-0.85, -2.04, 0.25), (0.85, -1.92, 0.45), M["plastico"], 0.04))
    partes += caixa_lados("parachoque_t_lat", 0.80, 0.855, -2.00, -1.70, 0.26, 0.44, M["plastico"], 0.015)
    det.quad_traseiro(-0.20, 0.20, 0.30, 0.43, -2.042, M["placa"])
    partes.append(caixa("aerofolio", (-0.70, -1.985, 0.888), (0.70, -1.86, 0.93), M["plastico"], 0.012))
    partes.append(cilindro("escapamento", (0.50, -1.98, 0.22), 0.03, 0.16, "Y", M["chassi"], 8))

    # ---------------------------------------------- laterais
    # juntas das portas, do capô e da tampa, coladas na lataria
    for y in (0.60, -0.44):
        lataria.friso_lateral(det, [(y, 0.275), (y, 0.815)], 0.008, M["junta"], desloc=0.002, passos=80)
    # o capô fica entre os faróis escamoteáveis, que ficam nos paralamas
    for x in (0.392, -0.392):
        lataria.friso_topo(det, [(x, 0.66), (x, 2.04)], 0.008, M["junta"], passos=12)
    lataria.friso_topo(det, [(-0.392, 0.66), (0.392, 0.66)], 0.008, M["junta"], passos=4)
    # maçaneta num rebaixo, retrovisor com espelho
    lataria.placa_lateral(det, -0.395, -0.245, 0.747, 0.798, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.38, -0.26, 0.76, 0.785, 0.012, M["plastico"], 0.005)
    partes += caixa_lados("retrovisor", 0.76, 0.93, 0.40, 0.52, 0.88, 0.96, M["plastico"], 0.025)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.775, lado * 0.915))
        det.quad_traseiro(x0, x1, 0.892, 0.948, 0.396, M["cromo"])
    # tampa do tanque, do lado direito
    lataria.placa_lateral(det, -1.80, -1.67, 0.66, 0.77, M["junta"], 0.0015, uv=False, lados=(1,))
    lataria.placa_lateral(det, -1.793, -1.677, 0.667, 0.763, M["pintura"], 0.003, uv=False, lados=(1,))
    partes += caixa_lados("friso", W - 0.01, W + 0.012, -0.83, 0.88, Z_DIVISA - 0.006, Z_DIVISA + 0.006,
                          M["cromo"], 0.003)
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.58, 0.60, yc - 0.43, yc + 0.43, 0.18, 0.72, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.58, 0.78, yc - 0.43, yc + 0.43, 0.70, 0.73, M["chassi"], 0.0)
    for x in (-0.34, 0.14):
        partes.append(caixa("limpador", (x, 0.56, 0.845), (x + 0.40, 0.59, 0.865), M["plastico"], 0.004))
    partes.append(caixa("assoalho", (-0.68, -1.75, 0.21), (0.68, 1.85, 0.245), M["chassi"], 0.0))
    # "DOHC 16V" na faixa preta, atrás da porta, colado e legível dos dois lados
    lataria.placa_lateral(det, -0.82, -0.50, 0.32, 0.365, M["motor"], 0.003, divisoes=(6, 2),
                          legivel=True)

    partes.append(det.objeto())
    unir("carroceria", partes)
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=0.185, raio_aro=0.215,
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
    executar(NOME, construir, comprimento=4.2)
    if "--previa" in sys.argv:
        previa_abertos()
