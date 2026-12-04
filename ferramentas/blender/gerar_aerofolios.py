"""Gera acessórios independentes, relativos à origem dos modelos de fábrica."""
from pathlib import Path
import math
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


def santantonio_boiadeiro():
    """Santantônio cromado atrás da cabine, com dois faróis de milha."""
    from comum import caixa, cilindro
    cromo = material("tubo_cromado", (0.80, 0.81, 0.83), 1.0, 0.15)
    preto = material("farol_milha_corpo", (0.03, 0.033, 0.036), 0.3, 0.45)
    lente = material("lente_milha", (0.95, 0.92, 0.78), 0.2, 0.1, emissao=0.5)
    y = -0.86
    for lado in (-1, 1):
        x = lado * 0.78
        cilindro("pe", (x, y, 1.27), 0.032, 0.54, "Z", cromo, 12)
        caixa("base", (x - 0.06, y - 0.06, 1.0), (x + 0.06, y + 0.06, 1.02), cromo, 0.004)
        # Escora do alto do pé até a borda da caçamba, para trás.
        cilindro("escora", (x, y - 0.225, 1.27), 0.024, 0.70, "Z", cromo, 10).rotation_euler = (math.radians(39.8), 0, 0)
    cilindro("barra", (0, y, 1.54), 0.032, 1.60, "X", cromo, 12)
    for x in (-0.30, 0.30):
        caixa("suporte", (x - 0.012, y - 0.01, 1.57), (x + 0.012, y + 0.01, 1.60), preto, 0.0)
        cilindro("corpo", (x, y + 0.02, 1.64), 0.075, 0.08, "Y", preto, 16)
        cilindro("aro", (x, y + 0.063, 1.64), 0.073, 0.012, "Y", cromo, 16)
        cilindro("lente", (x, y + 0.068, 1.64), 0.062, 0.01, "Y", lente, 16)


def capota_boiadeiro():
    """Capota alta de fibra sobre a caçamba, na altura do teto, com janelas."""
    from comum import Malha
    fibra = material("pintura", (0.80, 0.70, 0.50), 0.35, 0.32)
    vidro = material("vidro_capota", (0.03, 0.045, 0.06), 0.6, 0.05)
    borracha = material("vedacao", (0.02, 0.02, 0.02), 0.0, 0.9)

    def afinar(co):
        if co.z > 1.05:
            co.x *= 1.0 - 0.12 * (co.z - 1.05) / 0.50
        return co

    solido_extrudado("capota", [(-0.77, 1.0), (-0.77, 1.56), (-2.20, 1.55), (-2.31, 1.50),
                     (-2.31, 1.0)], -0.90, 0.90, fibra, 0.03, segmentos=2, ajuste=afinar)
    solido_extrudado("vedacao", [(-0.77, 0.995), (-0.77, 1.015), (-2.33, 1.015),
                     (-2.33, 0.995)], -0.925, 0.925, borracha, 0.004, segmentos=1)
    m = Malha("janelas_capota")
    for lado in (1, -1):
        def px(z):
            return lado * (0.90 * (1.0 - 0.12 * max(0.0, z - 1.05) / 0.50) + 0.006)
        pts = [(px(1.12), -0.95, 1.12), (px(1.12), -2.05, 1.12), (px(1.45), -2.05, 1.45), (px(1.45), -0.95, 1.45)]
        m.face(pts if lado == -1 else list(reversed(pts)), vidro)
    pts = [(-0.62, -2.316, 1.12), (0.62, -2.316, 1.12), (0.62, -2.316, 1.44), (-0.62, -2.316, 1.44)]
    m.face(pts, vidro)
    m.objeto()


DESTINO.mkdir(parents=True, exist_ok=True)
for nome, construir in (("vetra_sabia_aba_de_teto", aba_sabia),
                        ("montana_tropeiro_spoiler", spoiler_tropeiro),
                        ("kaizen_hayate_asa_gt", asa_hayate),
                        ("vetra_sabia_ponte_rali", ponte_sabia),
                        ("montana_tropeiro_asa_turismo", asa_turismo_tropeiro),
                        ("kaizen_hayate_cauda_integrada", cauda_hayate),
                        ("montana_boiadeiro_santantonio", santantonio_boiadeiro),
                        ("montana_boiadeiro_capota_alta", capota_boiadeiro)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    bpy.ops.export_scene.gltf(filepath=str(DESTINO / (nome + ".glb")), export_format="GLB")
