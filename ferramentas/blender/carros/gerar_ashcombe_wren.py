"""Gera o Ashcombe Wren, o roadster minimalista da Ashcombe.

Roadster inglês de dois lugares dos anos 60, quase só chassi e motor:
carroceria estreita de alumínio com o nariz afinado e a grade pequena,
rodas de fora da carroceria com braços de suspensão à mostra, paralamas de
moto na frente e paralamas abaulados atrás, faróis redondos em cuias
sobre hastes, cockpit aberto sem portas nem teto, para-brisa baixinho,
escape lateral, estepe na traseira e rodas de oito raios. Estilo PS2.

Fora do padrão de rodas: entre-eixos de 2,25 m, meia bitola de 0,66 m e
roda de 0,30 m (ver comum.geometria e o grupo Rodas do .tres).

A capota de lona e o para-brisa de corrida são peças de estilo (categoria
aerofólio).

    blender --background --python ferramentas/blender/carros/gerar_ashcombe_wren.py [-- --previa]
    (ou: python gerar_ashcombe_wren.py [-- --previa], com o módulo bpy instalado)

Saída: assets/modelos/carros/ashcombe_wren.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=1.15, eixo_tras=-1.10, raio_roda=0.30)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
from mathutils import Vector  # noqa: E402

NOME = "ashcombe_wren"
COR_PINTURA = (0.05, 0.24, 0.13)    # verde inglês de corrida
RODA_X = 0.66
LARGURA_PNEU = 0.17
W = 0.40
YF = 1.72
YT = -1.52


# ------------------------------------------------------------------ texturas

def tex_farol():
    """Farol redondo com aro cromado, fundo transparente."""
    n = 64
    img = nova_img(n, n, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.hypot(xx - 31.5, yy - 31.5)
    img[d < 31] = (0.86, 0.87, 0.89, 1)
    lente = d < 26
    base = 0.66 + 0.25 * (1 - yy / n)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente]
    img[lente & ((xx % 5 == 0) | (yy % 5 == 0)), :3] *= 0.86
    refl = lente & (d < 10)
    img[refl, :3] = np.clip(img[refl, :3] + (1 - d[refl, None] / 10) * 0.3, 0, 1)
    return img


def tex_grade():
    """Grade pequena de colmeia com moldura cromada."""
    w, h = 64, 48
    img = nova_img(w, h, (0.80, 0.80, 0.82))
    ret(img, 3, 3, w - 3, h - 3, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:h, 0:w]
    colmeia = ((xx + (yy // 4 % 2) * 3) % 6 < 2) & (yy % 4 < 2)
    img[colmeia & (xx > 3) & (xx < w - 3) & (yy > 3) & (yy < h - 3), :3] = (0.55, 0.56, 0.58)
    return img


def tex_lanterna():
    """Lanterna redonda pequena, fundo transparente."""
    n = 40
    img = nova_img(n, n, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.hypot(xx - 19.5, yy - 19.5)
    img[d < 19] = (0.82, 0.82, 0.84, 1)
    img[d < 15] = (0.62, 0.04, 0.04, 1)
    return img


def tex_emblema():
    """Emblema redondo amarelo com o A da Ashcombe."""
    n = 32
    img = nova_img(n, n, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.hypot(xx - 15.5, yy - 15.5)
    img[d < 15] = (0.85, 0.85, 0.87, 1)
    img[d < 13] = (0.90, 0.72, 0.10, 1)
    texto(img, "A", 11, 9, 2, (0.05, 0.20, 0.10), 1)
    return img


def tex_roda():
    """Roda de liga de oito raios, prata, com porca central; pneu fino."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    ang = np.arctan2(yy - c, xx - c)
    raio_aro = 0.19 / (RAIO_RODA - 0.005)
    img[r < 1.0, :3] = (0.06, 0.06, 0.06)
    aro = r < raio_aro
    img[aro, :3] = (0.12, 0.12, 0.13)
    raio = aro & (np.cos(ang * 8) > 0.55) & (r > 0.18)
    img[raio, :3] = (0.78, 0.79, 0.80)
    img[aro & (r > raio_aro - 0.07), :3] = (0.80, 0.81, 0.82)
    img[r < 0.20, :3] = (0.84, 0.85, 0.86)
    img[r < 0.09, :3] = (0.62, 0.63, 0.65)
    return img


# ------------------------------------------------------------------ o carro

def arco(nome, yc, x0, x1, r_fora, r_dentro, a0, a1, m, pontos=9):
    """Faixa em arco sobre a roda, de a0 a a1 graus (0 = frente), entre x0 e x1."""
    fora = []
    dentro = []
    for i in range(pontos):
        a = math.radians(a0 + (a1 - a0) * i / (pontos - 1))
        fora.append((yc + r_fora * math.cos(a), RAIO_RODA + r_fora * math.sin(a)))
        dentro.append((yc + r_dentro * math.cos(a), RAIO_RODA + r_dentro * math.sin(a)))
    return solido_extrudado(nome, fora + list(reversed(dentro)), x0, x1, m, chanfro=0.01, segmentos=1)


def construir():
    pasta = pasta_temporaria()
    T = {
        "farol": salvar_png("wren_farol", tex_farol(), pasta),
        "grade": salvar_png("wren_grade", tex_grade(), pasta),
        "lanterna": salvar_png("wren_lanterna", tex_lanterna(), pasta),
        "emblema": salvar_png("wren_emblema", tex_emblema(), pasta),
        "placa": salvar_png("wren_placa", tex_placa("IHA-1963"), pasta),
        "roda": salvar_png("wren_roda", tex_roda(), pasta),
        "pneu": salvar_png("wren_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("wren_flanco", tex_flanco("VALCORSA 165-80 R15"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.1, aspereza_pintura=0.28)   # sólido com verniz
    M.update({
        "farol": material("farol", (1, 1, 1), 0.3, 0.1, T["farol"], emissao=0.4, recorte=True),
        "grade": material("grade", (1, 1, 1), 0.4, 0.4, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.3, 0.15, T["lanterna"], emissao=0.25, recorte=True),
        "emblema": material("emblema_ashcombe", (1, 1, 1), 0.6, 0.3, T["emblema"], recorte=True),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "roda": material("roda", (1, 1, 1), 0.6, 0.3, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "aluminio": material("aluminio", (0.66, 0.67, 0.69), 0.9, 0.3),
        "banco": material("banco", (0.30, 0.14, 0.06), 0.0, 0.6),
        "tubo": material("tubo", (0.05, 0.05, 0.055), 0.4, 0.4),
        "madeira": material("madeira", (0.35, 0.18, 0.07), 0.0, 0.4),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "junta": material("junta", (0.012, 0.05, 0.025), 0.0, 0.9),
    })

    partes = []

    def afinar(co):
        """Nariz afinado em planta e flanco levemente para dentro em cima."""
        if co.y > 0.55:
            t = min(1.0, (co.y - 0.55) / (YF - 0.55))
            co.x *= 1.0 - 0.38 * t
        if co.z > 0.50:
            co.x *= 1.0 - 0.06 * (co.z - 0.50) / 0.20
        return co

    # ---------------------------------------------- corpo estreito
    perfil = [(YT + 0.05, 0.20), (YT, 0.28), (YT, 0.58), (YT + 0.10, 0.66), (-0.95, 0.68),
              (0.32, 0.70), (1.20, 0.64), (YF - 0.06, 0.52), (YF, 0.46), (YF, 0.30), (YF - 0.06, 0.20)]
    corpo = solido_extrudado("corpo", perfil, -W, W, M["pintura"],
                             chanfro=0.05, segmentos=3, ajuste=afinar, tampas_retas=True)
    partes.append(corpo)
    lataria = Superficie(corpo)
    # Nariz de alumínio sem pintura.
    nariz = solido_extrudado("nariz", [(0.90, 0.205), (YF - 0.055, 0.205), (YF + 0.005, 0.30),
                                       (YF + 0.005, 0.465), (YF - 0.055, 0.525), (1.20, 0.645),
                                       (0.90, 0.665)], -W - 0.006, W + 0.006, M["aluminio"],
                             chanfro=0.05, segmentos=3, ajuste=afinar, tampas_retas=True)
    partes.append(nariz)
    frente_nariz = Superficie(nariz)

    # ---------------------------------------------- cockpit aberto
    partes.append(caixa("cockpit", (-0.29, -0.80, 0.40), (0.29, 0.28, 0.705), M["chassi"], 0.0))
    for x in (-0.17, 0.17):
        partes.append(caixa("assento", (x - 0.14, -0.62, 0.40), (x + 0.14, -0.20, 0.52), M["banco"], 0.03))
        partes.append(solido_extrudado("encosto", [(-0.70, 0.42), (-0.60, 0.42), (-0.68, 0.86), (-0.78, 0.86)],
                                       x - 0.14, x + 0.14, M["banco"], 0.03))
    partes.append(cilindro("coluna", (-0.17, 0.16, 0.66), 0.018, 0.24, "Y", M["chassi"], 8))
    volante = cilindro("volante", (-0.17, 0.05, 0.74), 0.15, 0.022, "Y", M["madeira"], 16)
    volante.rotation_euler = (math.radians(-20), 0, 0)
    partes.append(volante)
    vid = Malha("vidros")
    # Para-brisa baixinho com moldura cromada.
    for x in (-0.36, 0.36):
        partes.append(cilindro("moldura", (x, 0.30, 0.80), 0.014, 0.22, "Z", M["cromo"], 8))
    partes.append(cilindro("moldura_topo", (0.0, 0.29, 0.91), 0.014, 0.72, "X", M["cromo"], 8))
    vid.face([(-0.35, 0.31, 0.70), (0.35, 0.31, 0.70), (0.35, 0.29, 0.905), (-0.35, 0.29, 0.905)], M["vidro"])
    vid.face([(0.35, 0.305, 0.70), (-0.35, 0.305, 0.70), (-0.35, 0.285, 0.905), (0.35, 0.285, 0.905)], M["vidro"])
    partes.append(vid.objeto())
    partes.append(cilindro("retrovisor", (-0.36, 0.28, 0.95), 0.05, 0.02, "Y", M["cromo"], 12))
    # espelho redondo virado para o motorista
    espelho = Malha("espelho")
    espelho.face([(-0.36 + 0.042 * math.cos(2 * math.pi * i / 12), 0.268,
                   0.95 + 0.042 * math.sin(2 * math.pi * i / 12)) for i in range(12)], M["vidro"])
    partes.append(espelho.objeto())
    # debrum de couro em volta do cockpit
    borda = [(-0.305, -0.80), (0.305, -0.80), (0.305, 0.27), (-0.305, 0.27), (-0.305, -0.80)]
    debrum = Malha("debrum")
    lataria.friso_topo(debrum, borda, 0.03, M["banco"], desloc=0.009, passos=10)
    partes.append(debrum.objeto())
    # Santantônio baixo atrás dos bancos.
    for x in (-0.30, 0.30):
        partes.append(cilindro("santantonio", (x, -0.86, 0.80), 0.022, 0.30, "Z", M["tubo"], 8))
    partes.append(cilindro("santantonio_topo", (0.0, -0.86, 0.95), 0.022, 0.62, "X", M["tubo"], 8))

    # ---------------------------------------------- paralamas
    for lado in (1, -1):
        a, b = sorted((lado * (RODA_X - 0.11), lado * (RODA_X + 0.11)))
        partes.append(arco("paralama_moto", EIXO_DIANT, a, b, 0.37, 0.34, 15, 165, M["pintura"]))
        a, b = sorted((lado * (W - 0.02), lado * (RODA_X + 0.12)))
        partes.append(arco("paralama_tras", EIXO_TRAS, a, b, 0.40, 0.34, 0, 180, M["pintura"], 11))
        # Estribo de ligação entre o paralama traseiro e o corpo.
        partes.append(caixa("estribo", (min(lado * W, lado * (RODA_X - 0.10)), -0.70, 0.30),
                            (max(lado * W, lado * (RODA_X - 0.10)), -0.62, 0.36), M["pintura"], 0.01))
        # Braços da suspensão dianteira.
        for z in (0.24, 0.40):
            partes.append(cilindro("braco", (lado * (W + RODA_X - 0.10) / 2, EIXO_DIANT, z), 0.016,
                                   RODA_X - 0.10 - W + 0.04, "X", M["tubo"], 6))
        partes.append(cilindro("amortecedor", (lado * (RODA_X - 0.16), EIXO_DIANT - 0.06, 0.40), 0.03, 0.24,
                               "Z", M["cromo"], 8))

    # ---------------------------------------------- frente
    det = Malha("detalhes")
    # Grade e emblema acompanham o nariz de alumínio (o emblema ficava meio
    # enterrado embaixo e solto em cima, na parte inclinada).
    def na_frente(x0, x1, z0, z1, m, desloc, nx=2, nz=4):
        xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
        zs = [z0 + (z1 - z0) * j / nz for j in range(nz + 1)]
        for i in range(nx):
            for j in range(nz):
                cantos = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
                pts = []
                for x, z in cantos:
                    loc, nor, _, _ = frente_nariz.arvore.ray_cast(Vector((x, 6.0, z)), Vector((0, -1, 0)))
                    pts.append(tuple(loc + nor * desloc))
                uvs = [((x1 - x) / (x1 - x0), (z - z0) / (z1 - z0)) for x, z in cantos]
                det.face(pts[::-1], m, uvs[::-1])
    na_frente(-0.15, 0.15, 0.30, 0.44, M["grade"], 0.003, nx=2, nz=2)
    na_frente(-0.04, 0.04, 0.47, 0.55, M["emblema"], 0.003, nx=1, nz=4)
    # juntas do capô pintado, atrás do nariz de alumínio
    for x in (0.22, -0.22):
        lataria.friso_topo(det, [(x, 0.36), (x, 1.00)], 0.006, M["junta"], desloc=0.002, passos=20)
    lataria.friso_topo(det, [(-0.22, 0.36), (0.22, 0.36)], 0.006, M["junta"], desloc=0.002, passos=6)
    far = Malha("farois")
    for lado in (1, -1):
        x = lado * 0.42
        partes.append(cilindro("cuia_farol", (x, 1.40, 0.70), 0.085, 0.16, "Y", M["cromo"], 16))
        partes.append(caixa("haste_farol", (min(x, lado * 0.22), 1.36, 0.60), (max(x, lado * 0.22), 1.42, 0.63),
                            M["cromo"], 0.006))
        x0, x1 = sorted((x - 0.075, x + 0.075))
        far.quad_frontal(x0, x1, 0.625, 0.775, 1.482, M["farol"], espelhar_uv=(lado < 0))
        # aro cromado em relevo na boca da cuia, por dentro da máscara dos
        # faróis personalizados (x ±0,078, até y 1,488)
        anel_redondo(det, (x, 1.479, 0.70), 0.077, 0.066, 0.006, M["cromo"])
    partes.append(caixa("suporte_placa", (-0.17, YF - 0.05, 0.12), (0.17, YF + 0.02, 0.21), M["plastico"], 0.003))
    det.quad_frontal(-0.16, 0.16, 0.125, 0.205, YF + 0.022, M["placa"])

    # ---------------------------------------------- traseira
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.24, lado * 0.33))
        lan.quad_traseiro(x0, x1, 0.40, 0.49, YT - 0.004, M["lanterna"], espelhar_uv=(lado < 0))
        # aro cromado em relevo, por dentro da máscara das lanternas
        # personalizadas (até y -1,530)
        anel_redondo(det, (lado * 0.285, YT, 0.445), 0.046, 0.038, 0.005, M["cromo"], eixo_y=-1)
    # estepe 4 cm mais alto, para não tapar o alto da placa
    partes.append(cilindro("estepe", (0.0, YT - 0.10, 0.56), 0.29, LARGURA_PNEU, "Y", M["borracha"], 18))
    partes.append(cilindro("estepe_roda", (0.0, YT - 0.19, 0.56), 0.18, 0.02, "Y", M["roda"], 16))
    partes.append(caixa("suporte_placa_t", (-0.17, YT - 0.04, 0.16), (0.17, YT, 0.25), M["plastico"], 0.003))
    det.quad_traseiro(-0.16, 0.16, 0.165, 0.245, YT - 0.042, M["placa"])

    # ---------------------------------------------- escape lateral e chassi
    partes.append(cilindro("escape_coletor", (0.43, 0.75, 0.40), 0.03, 0.30, "Z", M["cromo"], 8))
    partes.append(cilindro("escape", (0.45, -0.05, 0.27), 0.04, 1.55, "Y", M["cromo"], 10))
    partes.append(caixa("assoalho", (-0.38, -1.45, 0.15), (0.38, 1.60, 0.20), M["chassi"], 0.0))
    partes.append(cilindro("eixo_tras", (0.0, EIXO_TRAS, RAIO_RODA), 0.05, 2 * RODA_X - 0.14, "X", M["chassi"], 8))
    for x in (-0.20, 0.20):
        partes.append(caixa("trava_capo", (x - 0.03, 1.02, 0.66), (x + 0.03, 1.06, 0.69), M["cromo"], 0.004))
    # bocal do tanque cromado na tampa traseira
    loc, _ = lataria.topo(0.20, -1.25)
    partes.append(cilindro("tampa_tanque", (0.20, -1.25, loc.z + 0.004), 0.045, 0.014, "Z", M["cromo"], 20))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    quatro_rodas(RODA_X, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                 mat_interno=M["chassi"], largura=LARGURA_PNEU, raio_aro=0.19, lados=24,
                 mat_flanco=M["flanco"])


if __name__ == "__main__":
    executar(NOME, construir, comprimento=3.4)
