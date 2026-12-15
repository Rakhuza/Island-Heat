"""Gera o Castellani Torre, o GT de motor dianteiro da Castellani.

Cupê italiano de duas portas do começo dos anos 60, com V12 na frente:
nariz baixo e afinado, faróis redondos em nichos com moldura cromada, grade
oval com o emblema, capô longo com tomada de ar, três saídas de ar atrás
da roda dianteira, cabine pequena e recuada, fastback curto até a traseira
cortada (Kamm) com aba integrada, lanternas redondas, para-choquinhos
cromados, escape quádruplo e rodas raiadas com porca central. Estilo PS2.

O número de corrida e o bagageiro de viagem são peças de estilo
(categoria aerofólio). Usa o pneu do Sabiá.

    blender --background --python ferramentas/blender/carros/gerar_castellani_torre.py [-- --previa]
    (ou: python gerar_castellani_torre.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/castellani_torre.glb
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
from mathutils import Vector  # noqa: E402

NOME = "castellani_torre"
COR_PINTURA = (0.62, 0.03, 0.03)    # vermelho de corrida
RODA_X = 0.76
W = 0.86
Z_TETO = 1.16
YF = 2.20
YT = -2.20


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol direito: redondo grande no fundo do nicho, com aro cromado."""
    w, h = 96, 48
    img = nova_img(w, h, (0.12, 0.10, 0.10))
    yy, xx = np.mgrid[0:h, 0:w]
    img[:, :, :3] = np.clip(img[:, :, :3] + (1 - yy[..., None] / h) * 0.10, 0, 1)
    d = np.hypot(xx - 50, yy - 24)
    img[d < 21] = (0.86, 0.87, 0.89, 1)
    lente = d < 18
    base = 0.66 + 0.26 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.86
    refl = lente & (d < 9)
    img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 9) * 0.3, 0, 1)
    ret(img, 80, 20, 92, 28, (0.85, 0.45, 0.08))
    return img


def tex_grade():
    """Grade oval de colmeia cromada com o escudo da marca no meio."""
    w, h = 128, 48
    img = nova_img(w, h, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:h, 0:w]
    e = ((xx - 63.5) / 63) ** 2 + ((yy - 23.5) / 23) ** 2
    dentro = e < 1
    img[dentro] = (0.02, 0.02, 0.025, 1)
    favo = dentro & (((xx + (yy // 6) * 3) % 6 < 1) | (yy % 6 < 1))
    img[favo] = (0.70, 0.71, 0.73, 1)
    img[(e > 0.86) & dentro] = (0.90, 0.91, 0.93, 1)
    # Escudo amarelo com a torre preta.
    escudo = (np.abs(xx - 63.5) < 7) & (yy > 12) & (yy < 34) & (yy - 26 < 8 - np.abs(xx - 63.5))
    img[escudo] = (0.95, 0.80, 0.10, 1)
    img[escudo & (np.abs(xx - 63.5) < 3) & (yy > 16) & (yy < 28)] = (0.03, 0.03, 0.03, 1)
    img[escudo & (np.abs(xx - 63.5) < 5) & (yy > 15) & (yy < 18)] = (0.03, 0.03, 0.03, 1)
    return img


def tex_lanterna():
    """Lanterna direita: duas redondas com aro cromado, a de fora maior; fundo transparente."""
    w, h = 128, 40
    img = nova_img(w, h, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:h, 0:w]
    for cx, r in ((34, 17), (96, 18)):
        d = np.hypot(xx - cx, yy - 19.5)
        img[d < r] = (0.86, 0.87, 0.89, 1)
        img[d < r - 3] = (0.66, 0.05, 0.04, 1)
        img[(d < r - 3) & (d < 6)] = (0.80, 0.80, 0.78, 1) if cx == 34 else (0.78, 0.40, 0.06, 1)
    return img


def tex_roda():
    """Roda raiada com aro cromado e porca central de duas orelhas."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    aro = r < 0.225 / 0.325
    img[aro, :3] = (0.10, 0.10, 0.11)
    for k, fase in ((36, 0.0), (36, 0.08)):
        raio = aro & (r > 0.18) & (np.abs(np.sin(k * ang / 2 + fase + r * 2.5)) < 0.12)
        img[raio, :3] = (0.80, 0.81, 0.83)
    img[aro & (r > 0.60), :3] = (0.90, 0.91, 0.93)
    img[r < 0.18, :3] = (0.84, 0.85, 0.87)
    orelha = (r < 0.30) & (np.abs(yy - c) < 3) & (r > 0.10)
    img[orelha, :3] = (0.92, 0.93, 0.95)
    img[r < 0.08, :3] = (0.95, 0.80, 0.10)
    return img


# ------------------------------------------------------------------ o carro

def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("torre_farol", tex_farol(), pasta),
        "grade": salvar_png("torre_grade", tex_grade(), pasta),
        "lanterna": salvar_png("torre_lanterna", tex_lanterna(), pasta),
        "placa": salvar_png("torre_placa", tex_placa("IHT-1962"), pasta),
        "marca": salvar_png("torre_marca", tex_letreiro("CASTELLANI"), pasta),
        "roda": salvar_png("torre_roda", tex_roda(), pasta),
        "pneu": salvar_png("torre_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("torre_flanco", tex_flanco("VALCORSA GT 185-70 R15"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.1, aspereza_pintura=0.22)   # sólido com verniz
    M.update({
        "farol": material("farol", (1, 1, 1), 0.3, 0.1, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.7, 0.2, T["grade"], recorte=True),
        "lanterna": material("lanterna", (1, 1, 1), 0.3, 0.15, T["lanterna"], emissao=0.25, recorte=True),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "marca": material("letreiro_castellani", (1, 1, 1), 1.0, 0.2, T["marca"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.8, 0.2, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "junta": material("junta", (0.10, 0.008, 0.008), 0.0, 0.9),
    })

    partes = []

    def curvas(co):
        """Nariz bem afinado, cauda que fecha um pouco e flanco arredondado no alto."""
        if co.y > 1.60:
            t = min(1.0, (co.y - 1.60) / 0.60)
            co.x *= 1.0 - 0.12 * t * t
        if co.y < -1.80:
            t = min(1.0, (-1.80 - co.y) / 0.40)
            co.x *= 1.0 - 0.06 * t * t
        if co.z > 0.58 and abs(co.x) > 0.40:
            co.x *= 1.0 - 0.06 * ((co.z - 0.58) / 0.30) ** 1.5
        return co

    # ---------------------------------------------- carroceria inferior
    perfil = sem_repetidos([
        (YT + 0.06, 0.30), (YT, 0.42), (YT, 0.84), (YT + 0.02, 0.88), (YT + 0.10, 0.875),
        (-1.56, 0.86), (0.36, 0.83), (1.10, 0.80), (1.80, 0.75), (2.10, 0.70),
        (YF, 0.66), (YF + 0.01, 0.56), (YF, 0.42), (YF - 0.06, 0.30),
    ] + arco_caixa(EIXO_DIANT, 0.43, 0.30, pontos=15, expoente=2.2) + [(0.84, 0.24), (-0.80, 0.24)]
        + arco_caixa(EIXO_TRAS, 0.43, 0.30, pontos=15, expoente=2.2))
    inferior = solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                chanfro=0.05, segmentos=3, ajuste=curvas, tampas_retas=True)
    partes.append(inferior)
    lataria = Superficie(inferior)

    # ---------------------------------------------- cabine pequena e recuada
    cab = Cabine(0.83, Z_TETO, W * 0.91, W * 0.70)
    pb = [(0.36, 0.83), (-0.14, Z_TETO)]
    vt = [(-1.56, 0.86), (-0.66, Z_TETO)]
    partes.append(cab.solido([pb[0], pb[1], vt[1], vt[0]], M["pintura"], chanfro=0.04))

    vid = Malha("vidros")
    # Contorno cromado saliente nas janelas; friso cromado no para-brisa e
    # no vidro traseiro.
    dlo = [(0.31, 0.85), (-0.12, 1.14), (-0.64, 1.14), (-1.30, 0.88)]
    cab.janela_lateral(vid, dlo, M["cromo"], 0.004)
    cabine_moldura_lateral(cab, vid, dlo, 0.012, M["cromo"], 0.011, 0.004)
    for jan in ([(0.25, 0.865), (-0.11, 1.125), (-0.58, 1.125), (-0.58, 0.865)],
                [(-0.64, 0.87), (-0.64, 1.125), (-0.70, 1.125), (-1.18, 0.90)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
    cab.vidro_inclinado(vid, *pb, 0.045, 0.07, M["vidro"], 0.007, True)
    cabine_moldura_inclinada(cab, vid, *pb, 0.045, 0.07, 0.024, M["cromo"], True)
    cab.vidro_inclinado(vid, vt[0], vt[1], 0.14, 0.20, M["vidro"], 0.007, False)
    cabine_moldura_inclinada(cab, vid, vt[0], vt[1], 0.14, 0.20, 0.024, M["cromo"], False)
    partes.append(vid.objeto())

    det = Malha("detalhes")

    # ---------------------------------------------- frente
    # O nariz é abaulado (vai de y 2,15 a 2,21 conforme a altura): farol,
    # grade e placa acompanham a frente em vez de ficarem planos e meio
    # enterrados (antes os faróis sumiam dentro da lataria).
    def frente(x, z):
        loc, _, _, _ = lataria.arvore.ray_cast(Vector((x, 6.0, z)), Vector((0, -1, 0)))
        return loc.y

    def na_frente(malha, x0, x1, z0, z1, m, desloc, espelhar_uv=False, nx=4, nz=6):
        u0, u1 = (0, 1) if espelhar_uv else (1, 0)
        xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
        zs = [z0 + (z1 - z0) * j / nz for j in range(nz + 1)]
        for i in range(nx):
            for j in range(nz):
                cantos = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
                pts = [(x, frente(x, z) + desloc, z) for x, z in cantos][::-1]
                uvs = [(u0 + (u1 - u0) * (x - x0) / (x1 - x0), (z - z0) / (z1 - z0)) for x, z in cantos][::-1]
                malha.face(pts, m, uvs)

    def moldura_frente(malha, x0, x1, z0, z1, borda, m, desloc=0.007):
        """Aro saliente em volta de um retângulo, colado no nariz abaulado."""
        X0, X1, Z0, Z1 = x0 - borda, x1 + borda, z0 - borda, z1 + borda
        for a, b, c, d in ((X0, x0, Z0, Z1), (x1, X1, Z0, Z1), (x0, x1, Z0, z0), (x0, x1, z1, Z1)):
            na_frente(malha, a, b, c, d, m, desloc, nx=1, nz=6 if d - c > 0.05 else 1)
        # paredes de dentro e de fora, até a lataria
        for borda_pts, para_dentro in (([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], True),
                                       ([(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)], False)):
            for k in range(4):
                (xa, za), (xb, zb) = borda_pts[k], borda_pts[(k + 1) % 4]
                for t in range(6):
                    pa = (xa + (xb - xa) * t / 6, za + (zb - za) * t / 6)
                    pb = (xa + (xb - xa) * (t + 1) / 6, za + (zb - za) * (t + 1) / 6)
                    base = -0.006 if not para_dentro else 0.0015
                    q = [(pa[0], frente(*pa) + base, pa[1]), (pb[0], frente(*pb) + base, pb[1]),
                         (pb[0], frente(*pb) + desloc, pb[1]), (pa[0], frente(*pa) + desloc, pa[1])]
                    malha.face(q if para_dentro else q[::-1], m)

    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.50, lado * 0.74))
        na_frente(far, x0, x1, 0.50, 0.63, M["farol"], 0.0015, espelhar_uv=(lado < 0))
        # Moldura cromada em volta do nicho do farol (fora da máscara dos
        # faróis personalizados, que cobrem só a lente).
        moldura_frente(det, x0, x1, 0.50, 0.63, 0.012, M["cromo"])
        partes.append(caixa("parachoquinho", (x0 + 0.02, YF - 0.02, 0.38), (x1 + 0.02, YF + 0.05, 0.42),
                            M["cromo"], 0.012))
    partes.append(caixa("boca", (-0.40, YF - 0.06, 0.39), (0.40, YF - 0.01, 0.58), M["chassi"], 0.03))
    na_frente(det, -0.40, 0.40, 0.39, 0.58, M["grade"], 0.002, nx=8, nz=8)
    na_frente(det, -0.17, 0.17, 0.32, 0.38, M["placa"], 0.002, nx=2, nz=4)
    # Tomada de ar no capô.
    partes.append(solido_extrudado("tomada", [(1.10, 0.795), (1.70, 0.765), (1.70, 0.79), (1.20, 0.815)],
                                   -0.14, 0.14, M["pintura"], 0.015, segmentos=2, tampas_retas=True))
    det.quad_frontal(-0.11, 0.11, 0.768, 0.786, 1.702, M["chassi"])

    # ---------------------------------------------- traseira (cortada)
    yl = YT - 0.004
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.36, lado * 0.74))
        lan.quad_traseiro(x0, x1, 0.64, 0.76, yl, M["lanterna"], espelhar_uv=(lado < 0))
        partes.append(caixa("parachoquinho_t", (x0, YT - 0.06, 0.44), (x1, YT + 0.02, 0.48), M["cromo"], 0.012))
    det.quad_traseiro(-0.30, 0.30, 0.79, 0.83, yl, M["marca"])
    partes.append(solido_extrudado("aba", [(-1.95, 0.866), (YT + 0.01, 0.875), (YT - 0.01, 0.915),
                                           (YT + 0.06, 0.91), (-1.95, 0.88)], -0.70, 0.70, M["pintura"], 0.01,
                                   segmentos=2, tampas_retas=True))
    partes.append(caixa("recesso_placa", (-0.22, YT - 0.003, 0.50), (0.22, YT + 0.02, 0.63), M["chassi"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.51, 0.62, YT - 0.006, M["placa"])
    for x in (-0.44, -0.34, 0.34, 0.44):
        partes.append(cilindro("escapamento", (x, YT - 0.02, 0.26), 0.03, 0.18, "Y", M["cromo"], 10))

    # ---------------------------------------------- laterais
    # juntas da porta, do capô longo e da tampa do porta-malas, coladas na lataria
    for y, z1 in ((0.305, 0.815), (-0.655, 0.84)):
        lataria.friso_lateral(det, [(y, 0.325), (y, z1)], 0.008, M["junta"], desloc=0.002, passos=70)
    for x in (0.60, -0.60):
        lataria.friso_topo(det, [(x, 0.40), (x, 2.06)], 0.008, M["junta"], desloc=0.002, passos=50)
        lataria.friso_topo(det, [(x * 0.92, -1.58), (x * 0.92, -1.94)], 0.008, M["junta"], desloc=0.002, passos=12)
    lataria.friso_topo(det, [(-0.60, 0.40), (0.60, 0.40)], 0.008, M["junta"], desloc=0.002, passos=10)
    lataria.friso_topo(det, [(-0.552, -1.58), (0.552, -1.58)], 0.008, M["junta"], desloc=0.002, passos=10)
    # três saídas de ar rentes ao flanco arredondado (antes eram caixas saltadas)
    for y in (0.56, 0.66, 0.76):
        lataria.placa_lateral(det, y, y + 0.05, 0.52, 0.68, M["chassi"], 0.002, uv=False, divisoes=(2, 8))
    lataria.placa_lateral(det, -0.555, -0.425, 0.727, 0.773, M["junta"], 0.0015, uv=False)
    partes += lataria.peca_lateral("macaneta", -0.54, -0.44, 0.74, 0.76, 0.010, M["cromo"], 0.005)
    partes += caixa_lados("retrovisor", 0.70, 0.84, 0.50, 0.58, 0.86, 0.92, M["cromo"], 0.03)
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.715, lado * 0.825))
        det.quad_traseiro(x0, x1, 0.872, 0.908, 0.496, M["vidro"])
    loc, _ = lataria.topo(-0.68, -1.80)
    partes.append(cilindro("tampa_tanque", (-0.68, -1.80, loc.z + 0.004), 0.05, 0.014, "Z", M["cromo"], 20))
    for yc in (EIXO_DIANT, EIXO_TRAS):
        partes += caixa_lados("paralama_int", 0.60, 0.62, yc - 0.42, yc + 0.42, 0.18, 0.72, M["chassi"], 0.0)
        partes += caixa_lados("paralama_teto", 0.60, 0.82, yc - 0.40, yc + 0.40, 0.71, 0.74, M["chassi"], 0.0)
    for x in (-0.34, 0.02):
        partes.append(caixa("limpador", (x, 0.32, 0.84), (x + 0.36, 0.35, 0.86), M["cromo"], 0.004))
    partes.append(caixa("chassi", (-0.70, -2.00, 0.20), (0.70, 2.00, 0.245), M["chassi"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"],
                 mat_borracha=M["borracha"], mat_interno=M["chassi"],
                 mat_flanco=M["flanco"], lados=24)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=4.42)
