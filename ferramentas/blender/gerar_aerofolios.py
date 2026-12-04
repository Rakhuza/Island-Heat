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


# --- Kaizen Kumo: van kei -----------------------------------------------------

def bagageiro_kumo():
    """Bagageiro de teto com grade tubular, malas e uma escada atrás."""
    from comum import caixa, cilindro
    preto = material("bagageiro_preto", (0.03, 0.033, 0.036), 0.3, 0.45)
    lona = material("mala_lona", (0.35, 0.30, 0.20), 0.0, 0.85)
    vermelho = material("mala_vermelha", (0.55, 0.08, 0.05), 0.0, 0.8)
    for x in (-0.60, 0.60):
        cilindro("trilho", (x, -0.10, 1.92), 0.018, 2.70, "Y", preto, 8)
        for y in (-1.35, -0.10, 1.15):
            caixa("pe", (x - 0.025, y - 0.03, 1.81), (x + 0.025, y + 0.03, 1.92), preto, 0.004)
    for y in (-1.40, -0.75, -0.10, 0.55, 1.20):
        cilindro("travessa", (0, y, 1.92), 0.015, 1.20, "X", preto, 8)
    caixa("mala", (-0.50, -1.10, 1.92), (0.10, -0.30, 2.14), lona, 0.03)
    caixa("mala_2", (0.18, -0.95, 1.92), (0.52, -0.40, 2.06), vermelho, 0.03)
    caixa("caixa", (-0.40, 0.20, 1.92), (0.40, 0.90, 2.02), preto, 0.02)
    for x in (-0.40, -0.22):
        cilindro("escada", (x + 0.80, -1.70, 1.45), 0.014, 0.80, "Z", preto, 6)
    for z in (1.10, 1.28, 1.46, 1.64, 1.82):
        cilindro("degrau", (0.49, -1.70, z), 0.012, 0.18, "X", preto, 6)


def entregas_kumo():
    """Kit de entregas: caixa luminosa no teto e faixa com ENTREGAS nas laterais."""
    from comum import Malha, caixa, salvar_png, pasta_temporaria, tex_letreiro
    branco = material("caixa_entregas", (0.95, 0.95, 0.92), 0.1, 0.4)
    laranja = material("faixa_laranja", (0.95, 0.42, 0.05), 0.1, 0.45, emissao=0.15)
    caixa("caixa_teto", (-0.42, 0.95, 1.82), (0.42, 1.25, 2.04), branco, 0.02)
    caixa("faixa_caixa", (-0.425, 0.945, 1.88), (0.425, 1.255, 1.96), laranja, 0.0)
    texto_ = material("letreiro_entregas", (1, 1, 1), 0.1, 0.5,
                      salvar_png("kumo_entregas", tex_letreiro("ENTREGAS", 4, (0.95, 0.95, 0.92)),
                                 pasta_temporaria()), recorte=True)
    m = Malha("faixas_entregas")
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    x = 0.747
    for (y0, y1, z0, z1, mat) in ((-1.58, 1.60, 0.75, 0.93, laranja),):
        m.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], mat, uvs)
        m.face([(-x, y1, z0), (-x, y0, z0), (-x, y0, z1), (-x, y1, z1)], mat, uvs)
    x2 = x + 0.002
    m.face([(x2, -0.80, 0.765), (x2, 0.40, 0.765), (x2, 0.40, 0.915), (x2, -0.80, 0.915)], texto_, uvs)
    m.face([(-x2, 0.40, 0.765), (-x2, -0.80, 0.765), (-x2, -0.80, 0.915), (-x2, 0.40, 0.915)], texto_, uvs)
    m.face([(0.36, 1.256, 1.89), (-0.36, 1.256, 1.89), (-0.36, 1.256, 1.95), (0.36, 1.256, 1.95)], texto_, uvs)
    m.objeto()


DESTINO.mkdir(parents=True, exist_ok=True)
for nome, construir in (("vetra_sabia_aba_de_teto", aba_sabia),
                        ("montana_tropeiro_spoiler", spoiler_tropeiro),
                        ("kaizen_hayate_asa_gt", asa_hayate),
                        ("vetra_sabia_ponte_rali", ponte_sabia),
                        ("montana_tropeiro_asa_turismo", asa_turismo_tropeiro),
                        ("kaizen_hayate_cauda_integrada", cauda_hayate),
                        ("kaizen_kumo_bagageiro", bagageiro_kumo),
                        ("kaizen_kumo_entregas", entregas_kumo)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    bpy.ops.export_scene.gltf(filepath=str(DESTINO / (nome + ".glb")), export_format="GLB")
