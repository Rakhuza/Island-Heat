"""Gera o porta-contêiner Portomar: o semirreboque de três eixos que leva um
contêiner de 40 pés (gerar_conteiner.py).

Só o esqueleto: duas longarinas cor de zarcão, com reforços soldados, e as
mesas azul-marinho que seguram o contêiner pelas quatro cantoneiras, com
travas giratórias de punho amarelo. Protetores laterais com o nome em letras
de estêncil e a âncora da Portomar. Estilo PS2.

O jogo mexe em alguns objetos do .glb:
  trava_1 … trava_4     as travas: 1 e 2 na frente (esquerda e direita), 3 e 4
                        atrás; a origem é o eixo, e girar 90° em torno de Y
                        (no jogo) destrava. No modelo elas estão travadas
  pes, lanternas, roda_<eixo><e|d>  como na cegonha

O contêiner assenta com o centro do fundo em (0, Y_APOIO, Z_CONTEINER).
Gera também a colisão (veiculos/dados/carretas/porta_conteiner_colisao.tscn).

    python3 ferramentas/blender/carretas/gerar_porta_conteiner.py [-- --previa]
    blender --background --python ferramentas/blender/carretas/gerar_porta_conteiner.py [-- --previa]

Saída: assets/modelos/carretas/porta_conteiner.glb e a colisão.
"""

import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, ".."))
import comum  # noqa: E402

comum.geometria(raio_roda=0.5)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import carreta  # noqa: E402
from carreta import VIGA, bl, caixa_corpo, cilindro_corpo, dos_dois_lados, perfil, srgb, tubo_corpo  # noqa: E402
import caminhao  # noqa: E402
from portomar import ACO_CLARO, BRANCO, MARINHO, ZARCAO, tex_ancora  # noqa: E402

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

NOME = "porta_conteiner"
EIXOS = (8.3, 9.55, 10.8)
Y_RODA = -0.80
Z_F, Z_T = -0.52, 11.98
Y_VIGA = -0.30                      # fundo das longarinas
Y_QUADRO = 0.04                     # topo das longarinas
Y_APOIO = 0.13                      # onde o contêiner assenta (1,43 m do chão)
Z_CONTEINER = 5.665                 # o meio dele
# O centro das cantoneiras, a partir do meio do contêiner.
TRAVA_X, TRAVA_Z = 1.219 - 0.081, 6.096 - 0.089
Z_TRAVAS = (Z_CONTEINER - TRAVA_Z, Z_CONTEINER + TRAVA_Z)
APOIOS = (2.75, 5.62, 7.72)         # mesas do meio, só de apoio
FRASE = "MAR CALMO NAO FAZ MARINHEIRO"


# ================================================================ texturas

def tex_frase():
    e = 8
    img = tex_letreiro(FRASE, e, srgb(BRANCO))
    til(img, FRASE.index("NAO") + 1, e, (*srgb(BRANCO), 1.0))
    return img


def tex_protetor():
    """A chapa do protetor lateral: zarcão com solda nas pontas, riscos e
    ferrugem nas bordas."""
    w, h = 512, 64
    rng = np.random.default_rng(8)
    yy, xx = np.mgrid[0:h, 0:w]
    img = nova_img(w, h, srgb(ZARCAO))
    img[..., :3] *= (0.97 + 0.06 * np.repeat(rng.random((h, 1)), w, axis=1))[..., None]
    borda = np.minimum(np.minimum(yy, h - 1 - yy), np.minimum(xx, w - 1 - xx))
    img[..., :3] *= (1 - 0.30 * np.exp(-borda / 3.0))[..., None]
    for _ in range(40):
        x, y, c = rng.integers(0, w), rng.integers(0, h), rng.integers(4, 26)
        img[y:y + c, x, :3] *= 0.86
    return np.clip(img, 0, 1)


def materiais():
    pasta = pasta_temporaria()
    png = lambda n, t: salvar_png("porta_conteiner_" + n, t, pasta)
    M = materiais_basicos(ZARCAO, metal_pintura=0.05, aspereza_pintura=0.45)
    nome, M["proporcao_nome"] = carreta.tex_nome("PORTOMAR", BRANCO, estencil=True, h=192)
    M.update({
        "chassi_pintado": M["pintura"],
        "marinho": material("mesa_marinho", tuple(c * 1.3 for c in MARINHO), 0.05, 0.50),
        "aco": material("aco_cinza", (0.40, 0.41, 0.43), 0.6, 0.42),
        "aco_claro": material("aco_claro", ACO_CLARO, 0.45, 0.36),
        "aco_escuro": material("aco_escuro", (0.07, 0.07, 0.075), 0.4, 0.6),
        "amarelo": material("punho_amarelo", (0.80, 0.50, 0.03), 0.05, 0.45),
        "azul": material("tomada_azul", (0.03, 0.13, 0.40), 0.05, 0.45),
        "protetor": material("protetor", (1, 1, 1), 0.05, 0.5, png("protetor", tex_protetor())),
        "nome": material("letreiro_porta_conteiner", (1, 1, 1), 0.05, 0.45, png("letreiro", nome), recorte=True),
        "ancora": material("ancora", (1, 1, 1), 0.0, 0.45, png("ancora", tex_ancora()), recorte=True),
        "frase": material("frase", (1, 1, 1), 0.0, 0.55, png("frase", tex_frase()), recorte=True),
        "parabarro": material("parabarro", (1, 1, 1), 0.0, 0.8, png("parabarro", tex_letreiro("PORTOMAR", 4, (0.80, 0.80, 0.78))), recorte=True),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, png("zebrado", caminhao.tex_zebrado())),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, png("lanterna", caminhao.tex_lanterna()), emissao=0.3),
        "ambar": material("ambar", (0.92, 0.36, 0.03), 0.1, 0.2, emissao=0.4),
        "vermelho": material("luz_vermelha", (0.60, 0.02, 0.02), 0.1, 0.2, emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, png("placa", tex_placa("IHC-4040"))),
        "roda": material("roda", (1, 1, 1), 0.3, 0.45, png("roda", caminhao.tex_roda(srgb(BRANCO), 0.30, 6, fina=True))),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, png("pneu", tex_pneu())),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, png("flanco", tex_flanco("CAICARA CARGA 1100-22"))),
    })
    return M


# ================================================================ o esqueleto

def quadro(M):
    """Longarinas com as chapas de reforço soldadas, travessas e o X."""
    partes = carreta.longarinas(M, Z_TRAVAS[0] - 0.05, Z_TRAVAS[1] + 0.05, Y_QUADRO, 0.0, Y_VIGA)
    partes += carreta.pino_rei(M, Z_TRAVAS[0] - 0.04)
    for z in (0.95, 2.1, 3.6, 4.6, 6.4, 7.1, 8.9, 10.2, 11.3):
        partes.append(caixa_corpo("travessa", (-0.42, Y_QUADRO - 0.17, z - 0.04), (0.42, Y_QUADRO - 0.03, z + 0.04), M["pintura"]))
    # Nervuras na alma, por fora.
    for z in np.arange(2.35, 7.6, 0.55):
        partes += dos_dois_lados("nervura", sum(VIGA) / 2, VIGA[1] - 0.004, Y_VIGA + 0.02, Y_QUADRO - 0.02, z - 0.008, z + 0.008, M["pintura"])
    # Contraventamento entre as mesas, rente ao topo.
    for za, zb in ((2.95, 5.40), (5.84, 7.55)):
        for s in (1, -1):
            partes.append(tubo_corpo("diagonal", [(-s * 0.42, Y_QUADRO - 0.07, za), (s * 0.42, Y_QUADRO - 0.07, zb)], 0.024, M["pintura"], 6))
    return partes


def mesa(M, z, meia, x, y_fundo, y_topo, m):
    """Uma travessa que passa por cima das longarinas, de lado a lado, mais
    fina nas pontas."""
    pts = [(-x, y_topo), (x, y_topo), (x, y_topo - 0.13), (0.62, y_fundo), (-0.62, y_fundo), (-x, y_topo - 0.13)]
    ml = Malha("mesa")
    pf, pt = [bl(a, b, z - meia) for a, b in pts], [bl(a, b, z + meia) for a, b in pts]
    ml.face(pf, m)
    ml.face(pt[::-1], m)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        ml.face([pf[j], pf[i], pt[i], pt[j]], m)
    return ml.objeto()


def mesas(M):
    """As duas mesas das pontas, com as travas, e as três de apoio."""
    partes = []
    for z in Z_TRAVAS:
        # A da frente é rasa: passa por cima da quinta roda do cavalo.
        fundo = 0.0 if z < 0 else Y_QUADRO - 0.19
        partes.append(mesa(M, z, 0.095, 1.225, fundo, Y_APOIO - 0.012, M["marinho"]))
        for lado in (1, -1):
            a, b = sorted((lado * (TRAVA_X - 0.092), lado * (TRAVA_X + 0.088)))
            partes.append(caixa_corpo("sapata_trava", (a, Y_APOIO - (0.13 if z < 0 else 0.16), z - 0.108), (b, Y_APOIO, z + 0.108), M["marinho"], 0.010, 2))
    for z in APOIOS:
        partes.append(mesa(M, z, 0.055, 1.17, Y_QUADRO - 0.13, Y_APOIO, M["marinho"]))
    # Guias na frente: duas orelhas que centram o contêiner na descida.
    z = Z_TRAVAS[0] - 0.108
    for lado in (1, -1):
        a, b = sorted((lado * 0.72, lado * 0.90))
        partes.append(solido_extrudado("guia", perfil([(z + 0.02, Y_APOIO - 0.12), (z + 0.02, Y_APOIO - 0.01), (z - 0.006, Y_APOIO + 0.04), (z - 0.035, Y_APOIO + 0.14), (z - 0.055, Y_APOIO + 0.14), (z - 0.035, Y_APOIO - 0.12)]),
                                       a, b, M["amarelo"], chanfro=0.0))
    return partes


def travas(M):
    """trava_1…4: a cabeça que entra na cantoneira, o eixo e o punho."""
    n = 0
    for z, s in zip(Z_TRAVAS, (-1, 1)):
        for lado in (-1, 1):
            n += 1
            x, y = lado * TRAVA_X, Y_APOIO
            cabeca = Malha("cabeca")
            # Travada, atravessada no furo (que é comprido em Z).
            base = [(0.050, 0.028), (0.050, 0.028), (0.020, 0.014)]
            ys = [0.030, 0.052, 0.094]
            aneis = [[bl(x + a * i, y + h, z + b * j) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for (a, b), h in zip(base, ys)]
            for q, t in zip(aneis, aneis[1:]):
                for i in range(4):
                    j = (i + 1) % 4
                    cabeca.face([q[i], q[j], t[j], t[i]], M["aco_claro"])
            cabeca.face(aneis[-1], M["aco_claro"])
            cabeca.face(aneis[0][::-1], M["aco_claro"])
            partes = [cabeca.objeto(), cilindro_corpo("colo", (x, y + 0.012, z), 0.026, 0.040, "Y", M["aco_claro"], 10)]
            if s < 0:
                # Na frente, o punho sai por um rasgo da sapata: embaixo dela
                # passam as rodas do cavalo.
                partes.append(tubo_corpo("punho", [(x, y - 0.065, z), (x, y - 0.065, z - 0.13), (x, y - 0.045, z - 0.18)], 0.013, M["amarelo"], 6, plano=(1, 0, 0)))
            else:
                partes += [cilindro_corpo("eixo_trava", (x, y - 0.19, z), 0.020, 0.10, "Y", M["aco"], 8),
                           cilindro_corpo("porca", (x, y - 0.232, z), 0.036, 0.030, "Y", M["aco"], 6),
                           tubo_corpo("punho", [(x, y - 0.205, z), (x, y - 0.205, z - 0.10), (x, y - 0.225, z - 0.20)], 0.013, M["amarelo"], 6, plano=(1, 0, 0))]
            ob = unir("trava_%d" % n, partes)
            h = bl(x, y, z)
            ob.data.transform(Matrix.Translation((-h[0], -h[1], -h[2])))
            ob.location = h


def protetores(M, det):
    """Os protetores laterais, com o nome e a âncora."""
    partes = []
    za, zb, y0, y1 = 3.05, 7.45, -0.60, -0.14
    for lado in (1, -1):
        a, b = sorted((lado * 1.180, lado * 1.205))
        partes.append(caixa_corpo("chapa_protetor", (a, y0 + 0.03, za + 0.02), (b, y1 - 0.03, zb - 0.02), M["pintura"]))
        for y in (y0, y1):
            partes.append(tubo_corpo("tubo_protetor", [(lado * 1.192, y, za), (lado * 1.192, y, zb)], 0.030, M["marinho"], 10))
        for z in (za, zb):
            partes.append(tubo_corpo("ponta_protetor", [(lado * 1.192, y0 - 0.03, z), (lado * 1.192, y1 + 0.03, z)], 0.026, M["marinho"], 8))
        def quadro(z0, z1, ya, yb, m, sai):
            x = lado * (1.205 + sai)
            q = [(x, ya, z1), (x, ya, z0), (x, yb, z0), (x, yb, z1)]
            if lado < 0:
                q = [q[1], q[0], q[3], q[2]]
            det.face([bl(*p) for p in q], m, [(0, 0), (1, 0), (1, 1), (0, 1)])
        quadro(za + 0.02, zb - 0.02, y0 + 0.03, y1 - 0.03, M["protetor"], 0.0015)
        alt = 0.335
        comp = alt * M["proporcao_nome"]
        zc, yc = (za + zb) / 2, (y0 + y1) / 2
        # A âncora antes do nome, e o conjunto no meio da chapa.
        folga, d = 0.22, 0.36
        ini = zc + lado * (comp + folga + d) / 2   # a esquerda de quem olha
        ca = ini - lado * d / 2
        quadro(ca - d / 2, ca + d / 2, yc - d / 2, yc + d / 2, M["ancora"], 0.004)
        cn = ini - lado * (d + folga + comp / 2)
        quadro(cn - comp / 2, cn + comp / 2, yc - alt / 2, yc + alt / 2, M["nome"], 0.004)
        for z in (za + 0.30, zc + 0.05, zb - 0.30):
            a, b = sorted((lado * 1.135, lado * 1.182))
            partes.append(caixa_corpo("haste_protetor", (a, y0 + 0.02, z - 0.035), (b, -0.01, z + 0.035), M["marinho"], 0.004))
            a, b = sorted((lado * 0.50, lado * 1.182))
            partes.append(caixa_corpo("mao_protetor", (a, -0.07, z - 0.03), (b, -0.01, z + 0.03), M["marinho"]))
    return partes


def embaixo(M):
    """Tanques de ar, caixa de ferramentas, o estepe e as mangueiras."""
    partes = []
    for z in (3.75, 4.60):
        partes.append(cilindro_corpo("tanque_ar", (-0.80, -0.30, z), 0.125, 0.70, "Z", M["aco_claro"], 16))
        for dz in (-0.22, 0.22):
            partes.append(caixa_corpo("cinta_ar", (-0.93, -0.18, z + dz - 0.015), (-0.50, -0.15, z + dz + 0.015), M["marinho"]))
    partes.append(caixa_corpo("ferramentas", (0.62, -0.60, 2.50), (1.17, -0.12, 2.96), M["marinho"], 0.02, 2))
    partes.append(caixa_corpo("fecho", (1.165, -0.26, 2.69), (1.190, -0.20, 2.77), M["aco"], 0.004))
    partes.append(caixa_corpo("suporte_ferramentas", (0.50, -0.14, 2.58), (1.05, -0.06, 2.88), M["marinho"]))
    estepe = comum.roda("estepe", Vector((0, 0, 0)), 1, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                        mat_interno=M["chassi"], largura=0.24, raio_aro=0.30, lados=20, mat_flanco=M["flanco"])
    estepe.rotation_euler = (0, math.radians(90), 0)
    estepe.location = bl(0.0, -0.46, 5.95)
    partes.append(estepe)
    for dz in (-0.22, 0.22):
        z = 5.95 + dz
        partes.append(tubo_corpo("berco_estepe", [(-0.46, Y_VIGA, z), (-0.46, -0.605, z), (0.46, -0.605, z), (0.46, Y_VIGA, z)], 0.016, M["aco_escuro"], 6, plano=(0, 1, 0)))
    # As mangueiras de ar, presas por dentro da longarina direita.
    for k, m in enumerate(("borracha", "azul", "borracha")):
        y = Y_QUADRO - 0.08 - 0.035 * k
        partes.append(tubo_corpo("mangueira", [(0.36, y, Z_F + 0.25), (0.36, y, 8.0)], 0.011, M[m], 5))
    return partes


def atras(M, det):
    """Para-choque, lanternas, a frase na mesa de trás, placa e luzes."""
    partes = carreta.traseira(M, det, Z_T, -0.115)
    partes.append(caixa_corpo("travessa_tras", (-1.18, -0.16, Z_TRAVAS[1] + 0.08), (1.18, 0.0, Z_T - 0.04), M["marinho"], 0.012, 2))
    prop = largura_texto(FRASE, 8) + 16
    alt = 0.105
    comp = alt * prop / 72
    a, b = bl(-comp / 2, -0.133, Z_T - 0.036), bl(comp / 2, -0.133 + alt, Z_T - 0.036)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["frase"])
    partes.append(caixa_corpo("suporte_placa", (-0.21, -0.375, Z_T - 0.085), (0.21, -0.205, Z_T - 0.065), M["chassi"], 0.004))
    a, b = bl(-0.20, -0.36, Z_T - 0.061), bl(0.20, -0.225, Z_T - 0.061)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["placa"])
    for x in (-1.11, 1.11):
        partes.append(caixa_corpo("luz_tras", (x - 0.045, -0.125, Z_T - 0.045), (x + 0.045, -0.065, Z_T - 0.018), M["vermelho"], 0.006))
    return partes


def construir():
    M = materiais()
    det = Malha("detalhes")
    partes = quadro(M) + mesas(M) + protetores(M, det) + embaixo(M) + atras(M, det)
    partes += carreta.eixos(M, EIXOS, Y_RODA, Y_VIGA)
    partes += carreta.para_lamas(M, EIXOS, Y_RODA)
    # Braços que seguram os para-lamas nas longarinas, por cima deles.
    for z in EIXOS:
        partes += dos_dois_lados("mao_paralama", 0.50, 1.12, -0.205, -0.165, z - 0.025, z + 0.025, M["marinho"])
    # Luzes âmbar na ponta das mesas e as tomadas na frente.
    for z in APOIOS:
        partes += dos_dois_lados("luz_lateral", 1.165, 1.188, Y_APOIO - 0.10, Y_APOIO - 0.04, z - 0.045, z + 0.045, M["ambar"], 0.006)
    partes += dos_dois_lados("luz_frente", 1.00, 1.10, Y_APOIO - 0.10, Y_APOIO - 0.05, Z_TRAVAS[0] - 0.125, Z_TRAVAS[0] - 0.09, M["ambar"], 0.006)
    partes.append(caixa_corpo("suporte_tomadas", (-0.34, 0.0, Z_F + 0.04), (0.34, 0.10, Z_F + 0.10), M["marinho"], 0.006))
    for x, m in ((-0.24, "vermelho"), (-0.10, "azul"), (0.22, "aco")):
        partes.append(cilindro_corpo("tomada", (x, 0.05, Z_F + 0.02), 0.028, 0.05, "Z", M[m], 10))

    partes.append(det.objeto())
    unir("carroceria", partes)
    travas(M)
    carreta.pes_de_apoio(M, 2.2, y_topo=-0.02)
    carreta.rodas(M, EIXOS, Y_RODA)

    carreta.colisao("mesa_frente", (-1.225, -0.02, Z_TRAVAS[0] - 0.10), (1.225, Y_APOIO, Z_TRAVAS[0] + 0.10))
    carreta.colisao("mesa_tras", (-1.225, -0.16, Z_TRAVAS[1] - 0.11), (1.225, Y_APOIO, Z_T))
    for z in APOIOS:
        carreta.colisao("apoio", (-1.17, 0.0, z - 0.06), (1.17, Y_APOIO, z + 0.06))
    carreta.colisao("chassi", (-0.52, Y_VIGA, 1.9), (0.52, Y_QUADRO, Z_T - 0.1))
    carreta.colisao("pescoco", (-0.52, 0.0, Z_F + 0.06), (0.52, Y_QUADRO, 1.9))
    carreta.colisao("protetor_d", (1.14, -0.63, 3.02), (1.222, -0.11, 7.48))
    carreta.colisao("protetor_e", (-1.222, -0.63, 3.02), (-1.14, -0.11, 7.48))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    carreta.exportar(NOME)
    if "--previa" in args:
        carreta.deslocar(dy=(Z_F + Z_T) / 2)
        comum.previa(NOME, 14.0, alvo_z=1.2)
