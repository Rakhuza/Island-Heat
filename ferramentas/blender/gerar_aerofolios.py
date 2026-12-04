"""Gera acessórios independentes, relativos à origem dos modelos de fábrica."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import RAIZ, material, solido_extrudado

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


# --- Lucienne Escapade: perua --------------------------------------------------

def bicicletas_escapade():
    """Suporte com duas bicicletas sobre as barras de teto de fábrica."""
    from comum import caixa, cilindro
    preto = material("suporte_bike", (0.03, 0.033, 0.036), 0.3, 0.45)
    pneu = material("pneu_bike", (0.02, 0.02, 0.02), 0.0, 0.9)
    aro = material("aro_bike", (0.70, 0.71, 0.73), 0.9, 0.25)
    for y in (-1.70, -0.40):
        caixa("travessa", (-0.68, y - 0.025, 1.53), (0.68, y + 0.025, 1.56), preto, 0.006)
    for x, cor in ((-0.30, (0.10, 0.35, 0.70)), (0.30, (0.90, 0.75, 0.10))):
        quadro = material("quadro_bike_%d" % int(x * 10 + 10), cor, 0.4, 0.35)
        caixa("trilho", (x - 0.03, -1.80, 1.56), (x + 0.03, -0.25, 1.58), preto, 0.004)
        for y in (-1.53, -0.50):
            cilindro("pneu", (x, y, 1.86), 0.30, 0.035, "X", pneu, 16)
            cilindro("aro", (x, y, 1.86), 0.25, 0.04, "X", aro, 16)
        caixa("tubo_sup", (x - 0.018, -1.25, 2.06), (x + 0.018, -0.72, 2.09), quadro, 0.006)
        caixa("tubo_inf", (x - 0.018, -1.08, 1.84), (x + 0.018, -0.70, 1.87), quadro, 0.006)
        caixa("selim_tubo", (x - 0.018, -1.12, 1.84), (x + 0.018, -1.08, 2.14), quadro, 0.004)
        caixa("selim", (x - 0.05, -1.20, 2.14), (x + 0.05, -1.04, 2.17), preto, 0.01)
        caixa("garfo", (x - 0.018, -0.72, 1.86), (x + 0.018, -0.68, 2.16), quadro, 0.004)
        caixa("guidao", (x - 0.20, -0.72, 2.16), (x + 0.20, -0.68, 2.19), preto, 0.006)
        caixa("traseira", (x - 0.018, -1.55, 1.85), (x + 0.018, -1.08, 1.88), quadro, 0.004)


def caixa_teto_escapade():
    """Caixa de teto arredondada sobre as barras de fábrica."""
    from comum import caixa
    cinza = material("caixa_teto_cinza", (0.12, 0.13, 0.14), 0.3, 0.35)
    preto = material("caixa_teto_preto", (0.03, 0.033, 0.036), 0.3, 0.45)

    def afinar(co):
        if co.y > -0.70:
            t = (co.y + 0.70) / 0.38
            co.z -= 0.08 * t * t * max(0.0, co.z - 1.58) / 0.22
        return co

    solido_extrudado("caixa", [(-1.80, 1.555), (-1.82, 1.70), (-1.72, 1.80), (-0.60, 1.79),
                     (-0.34, 1.68), (-0.32, 1.57)], -0.46, 0.46, cinza, 0.05, segmentos=3, ajuste=afinar)
    for y in (-1.60, -0.55):
        caixa("garra", (-0.66, y - 0.03, 1.53), (0.66, y + 0.03, 1.565), preto, 0.006)


DESTINO.mkdir(parents=True, exist_ok=True)
for nome, construir in (("vetra_sabia_aba_de_teto", aba_sabia),
                        ("montana_tropeiro_spoiler", spoiler_tropeiro),
                        ("kaizen_hayate_asa_gt", asa_hayate),
                        ("vetra_sabia_ponte_rali", ponte_sabia),
                        ("montana_tropeiro_asa_turismo", asa_turismo_tropeiro),
                        ("kaizen_hayate_cauda_integrada", cauda_hayate),
                        ("lucienne_escapade_bicicletas", bicicletas_escapade),
                        ("lucienne_escapade_caixa_teto", caixa_teto_escapade)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    bpy.ops.export_scene.gltf(filepath=str(DESTINO / (nome + ".glb")), export_format="GLB")
