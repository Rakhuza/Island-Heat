"""Gera acessórios independentes, relativos à origem dos modelos de fábrica."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import RAIZ, caixa, material, solido_extrudado

DESTINO = Path(RAIZ) / "assets/modelos/personalizacao"


def aba_sabia():
    borracha = material("poliuretano_grafite", (0.055, 0.060, 0.064), aspereza=0.54)

    def afinar_pontas(co):
        ponta = max(0, (abs(co.x) - 0.54) / 0.13)
        co.y += 0.055 * ponta
        co.z -= 0.022 * ponta
        return co

    solido_extrudado("aba_de_teto", [(-1.475, 1.356), (-1.545, 1.387),
                     (-1.80, 1.407), (-1.82, 1.385), (-1.59, 1.345)],
                     -0.67, 0.67, borracha, 0.007, ajuste=afinar_pontas)


def spoiler_tropeiro():
    esmalte = material("esmalte_preto", (0.036, 0.039, 0.041), 0.30, 0.31)

    def baixar_extremos(co):
        ponta = max(0, (abs(co.x) - 0.55) / 0.27)
        co.z -= max(0, co.z - 0.86) * ponta * 0.65
        co.y += ponta * 0.025
        return co

    solido_extrudado("spoiler_rabo_de_pato", [(-2.054, 0.862), (-2.127, 0.898),
                     (-2.294, 1.008), (-2.319, 1.009), (-2.297, 0.867)],
                     -0.82, 0.82, esmalte, 0.009, ajuste=baixar_extremos)


def asa_hayate():
    metal = material("suportes_aluminio", (0.31, 0.33, 0.35), 0.78, 0.32)
    grafite = material("asa_grafite", (0.046, 0.055, 0.066), 0.42, 0.32)
    for lado in (-1, 1):
        x = lado * 0.49
        solido_extrudado("pedestal", [(-1.866, 0.921), (-1.952, 0.921),
                         (-2.005, 1.112), (-1.952, 1.119)], x-0.016, x+0.016, metal, 0.005)
        x = lado * 0.855
        solido_extrudado("placa_lateral", [(-1.811, 1.117), (-1.858, 1.167),
                         (-2.107, 1.196), (-2.083, 1.088), (-1.879, 1.082)],
                         x-0.009, x+0.009, grafite, 0.004)
    solido_extrudado("asa", [(-1.827, 1.121), (-1.870, 1.138), (-2.093, 1.163),
                     (-2.085, 1.145), (-1.91, 1.110)], -0.855, 0.855, grafite, 0.005)


def ponte_sabia():
    """Asa de rali no pé do vidro traseiro, apoiada nas bordas da tampa."""
    preto = material("ponte_grafite", (0.035, 0.041, 0.046), 0.20, 0.38)
    for lado in (-1, 1):
        x = lado * 0.66
        solido_extrudado("base_lateral", [(-1.88, 0.948), (-1.95, 0.903),
                         (-2.085, 1.029), (-2.005, 1.041)], x-0.038, x+0.038, preto, 0.011)
    solido_extrudado("ponte", [(-1.971, 1.040), (-1.999, 1.066), (-2.161, 1.080),
                     (-2.171, 1.054), (-2.061, 1.019)], -0.738, 0.738, preto, 0.009)


def asa_turismo_tropeiro():
    """Lâmina acetinada sobre dois pedestais fundidos, com pontas recuadas."""
    prata = material("aluminio_acetinado", (0.53, 0.56, 0.58), 0.77, 0.32)
    preto = material("bases_pretas", (0.034, 0.037, 0.042), 0.32, 0.4)
    for lado in (-1, 1):
        x = lado * 0.48
        solido_extrudado("pedestal_fundido", [(-1.978, 0.854), (-2.148, 0.862),
                         (-2.185, 1.042), (-2.118, 1.044)], x-0.037, x+0.037, preto, 0.012)

    def dobrar_pontas(co):
        ponta = max(0, (abs(co.x) - 0.62) / 0.21)
        co.y -= 0.06 * ponta
        co.z -= 0.036 * ponta
        return co

    solido_extrudado("lamina_turismo", [(-2.05, 1.040), (-2.085, 1.069),
                     (-2.283, 1.078), (-2.297, 1.053), (-2.160, 1.027)],
                     -0.83, 0.83, prata, 0.009, ajuste=dobrar_pontas)


def cauda_hayate():
    """Extensão em cunha que envolve o pequeno spoiler de fábrica."""
    marfim = material("cauda_marfim", (0.75, 0.75, 0.72), 0.26, 0.34)

    def envolver_laterais(co):
        ponta = max(0, (abs(co.x) - 0.60) / 0.19)
        co.y += 0.095 * ponta
        co.z -= max(0, co.z - 0.898) * 0.70 * ponta
        return co

    solido_extrudado("cauda_integrada", [(-1.827, 0.883), (-1.856, 0.938),
                     (-1.941, 0.963), (-2.106, 1.051), (-2.143, 1.047),
                     (-2.117, 0.956), (-1.980, 0.897)], -0.79, 0.79, marfim,
                     0.011, ajuste=envolver_laterais)


# --- Castellani Torre: GT dos anos 60 --------------------------------------------

def numero_corrida_torre():
    """Círculos brancos com o número 7 nas portas e no capô, como nas provas de longa duração."""
    from comum import Malha, np, nova_img, texto, largura_texto, salvar_png, pasta_temporaria
    n = 64
    img = nova_img(n, n, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.hypot(xx - 31.5, yy - 31.5)
    img[d < 31] = (0.96, 0.96, 0.94, 1)
    x = (n - largura_texto("7", 6, 2)) // 2
    texto(img, "7", x, 11, 6, (0.03, 0.03, 0.03), 2)
    numero = material("numero_7", (1, 1, 1), 0.1, 0.5, salvar_png("torre_numero", img, pasta_temporaria()),
                      recorte=True)
    m = Malha("numero_corrida")
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    y0, y1, z0, z1 = -0.38, -0.02, 0.42, 0.78
    for lado in (1, -1):
        x = lado * 0.866
        if lado == 1:
            m.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], numero, uvs)
        else:
            m.face([(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], numero, uvs)
    # No capô: plano entre (0.36, 0.83) e (1.10, 0.80), um pouco acima.
    def z(y):
        return 0.83 + (0.80 - 0.83) * (y - 0.36) / 0.74 + 0.008
    m.face([(-0.17, 0.72, z(0.72)), (0.17, 0.72, z(0.72)), (0.17, 1.06, z(1.06)), (-0.17, 1.06, z(1.06))],
           numero, [(1, 1), (0, 1), (0, 0), (1, 0)])
    m.objeto()


def bagageiro_torre():
    """Bagageiro cromado sobre a tampa traseira com uma mala de couro presa por tiras."""
    cromo = material("cromo_bagageiro", (0.88, 0.89, 0.91), 1.0, 0.15)
    couro = material("mala_couro", (0.42, 0.22, 0.10), 0.0, 0.6)
    tira = material("tira_couro", (0.18, 0.09, 0.04), 0.0, 0.7)
    for x in (-0.42, 0.42):
        caixa("trilho", (x - 0.012, -2.06, 0.892), (x + 0.012, -1.60, 0.904), cromo, 0.004)
        for y in (-2.02, -1.64):
            caixa("pe", (x - 0.01, y - 0.01, 0.86), (x + 0.01, y + 0.01, 0.895), cromo, 0.0)
    for y in (-2.02, -1.83, -1.64):
        caixa("travessa", (-0.43, y - 0.01, 0.894), (0.43, y + 0.01, 0.904), cromo, 0.003)
    caixa("mala", (-0.32, -1.98, 0.905), (0.32, -1.68, 1.04), couro, 0.02)
    for x in (-0.18, 0.18):
        caixa("tira", (x - 0.025, -1.985, 0.90), (x + 0.025, -1.675, 1.045), tira, 0.004)
    caixa("alca", (-0.06, -1.70, 1.04), (0.06, -1.66, 1.06), tira, 0.004)


DESTINO.mkdir(parents=True, exist_ok=True)
for nome, construir in (("vetra_sabia_aba_de_teto", aba_sabia),
                        ("montana_tropeiro_spoiler", spoiler_tropeiro),
                        ("kaizen_hayate_asa_gt", asa_hayate),
                        ("vetra_sabia_ponte_rali", ponte_sabia),
                        ("montana_tropeiro_asa_turismo", asa_turismo_tropeiro),
                        ("kaizen_hayate_cauda_integrada", cauda_hayate),
                        ("castellani_torre_numero_corrida", numero_corrida_torre),
                        ("castellani_torre_bagageiro", bagageiro_torre)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    bpy.ops.export_scene.gltf(filepath=str(DESTINO / (nome + ".glb")), export_format="GLB")
