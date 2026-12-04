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


# --- Montana Capataz: frota de polícia ou de táxi --------------------------

def _decal_lateral(malha, m, y0, y1, z0, z1, x=0.897):
    """Retângulo com textura nos dois flancos, legível dos dois lados."""
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    malha.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], m, uvs)
    malha.face([(-x, y1, z0), (-x, y0, z0), (-x, y0, z1), (-x, y1, z1)], m, uvs)


def _letreiro_png(nome, texto_, cor, acento=None):
    from comum import acento_agudo, pasta_temporaria, salvar_png, tex_letreiro
    img = tex_letreiro(texto_, 4, cor)
    if acento is not None:
        acento_agudo(img, acento, 4, (*cor, 1.0))
    return salvar_png(nome, img, pasta_temporaria())


def giroflex_capataz():
    """Giroflex vermelho e azul no teto e POLÍCIA com faixa azul nas portas."""
    from comum import Malha, caixa, nova_img, pasta_temporaria, salvar_png
    preto = material("giroflex_base", (0.03, 0.033, 0.036), 0.3, 0.45)
    vermelho = material("lente_vermelha", (0.85, 0.04, 0.03), 0.1, 0.15, emissao=1.2)
    azul = material("lente_azul", (0.05, 0.15, 0.90), 0.1, 0.15, emissao=1.2)
    branco = material("lente_branca", (0.95, 0.95, 0.92), 0.1, 0.15, emissao=0.6)
    caixa("base", (-0.55, -0.44, 1.355), (0.55, -0.26, 1.39), preto, 0.01)
    for x0, x1, m in ((-0.53, -0.08, vermelho), (-0.08, 0.08, branco), (0.08, 0.53, azul)):
        caixa("lente", (x0, -0.42, 1.39), (x1, -0.28, 1.46), m, 0.012)
    for x in (-0.50, 0.50):
        caixa("pe", (x - 0.03, -0.47, 1.33), (x + 0.03, -0.23, 1.36), preto, 0.005)
    faixa = material("faixa_azul", (0.04, 0.10, 0.38), 0.1, 0.5)
    texto_ = material("letreiro_policia", (1, 1, 1), 0.1, 0.5,
                      _letreiro_png("capataz_policia", "POLICIA", (0.04, 0.10, 0.38), 3), recorte=True)
    m = Malha("faixas_policia")
    _decal_lateral(m, faixa, -1.36, 0.45, 0.565, 0.595)
    _decal_lateral(m, texto_, -0.36, 0.34, 0.62, 0.71, 0.898)
    m.objeto()


def luminoso_taxi_capataz():
    """Luminoso TÁXI no teto e faixa xadrez com TÁXI nas portas."""
    from comum import Malha, nova_img, pasta_temporaria, ret, salvar_png
    amarelo = material("luminoso", (0.98, 0.82, 0.20), 0.1, 0.3, emissao=0.6)
    preto = material("luminoso_base", (0.03, 0.033, 0.036), 0.3, 0.45)
    solido_extrudado("base", [(-0.28, 1.35), (-0.46, 1.35), (-0.46, 1.375), (-0.28, 1.375)],
                     -0.34, 0.34, preto, 0.006)
    solido_extrudado("luminoso", [(-0.30, 1.375), (-0.44, 1.375), (-0.42, 1.50), (-0.32, 1.50)],
                     -0.30, 0.30, amarelo, 0.012)
    letra = material("letreiro_taxi", (1, 1, 1), 0.1, 0.5,
                     _letreiro_png("capataz_taxi", "TAXI", (0.03, 0.03, 0.03), 1), recorte=True)
    img = nova_img(64, 8, (0.95, 0.95, 0.93))
    for i in range(0, 64, 4):
        ret(img, i, 0 if (i // 4) % 2 == 0 else 4, i + 4, 4 if (i // 4) % 2 == 0 else 8, (0.03, 0.03, 0.03))
    xadrez = material("xadrez", (1, 1, 1), 0.1, 0.5, salvar_png("capataz_xadrez", img, pasta_temporaria()))
    m = Malha("faixas_taxi")
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    m.face([(0.20, -0.296, 1.39), (-0.20, -0.296, 1.39), (-0.20, -0.296, 1.48), (0.20, -0.296, 1.48)], letra, uvs)
    m.face([(-0.20, -0.444, 1.39), (0.20, -0.444, 1.39), (0.20, -0.444, 1.48), (-0.20, -0.444, 1.48)], letra, uvs)
    for y0, y1 in ((-1.36, -0.50), (-0.50, 0.45)):
        _decal_lateral(m, xadrez, y0, y1, 0.56, 0.60)
    _decal_lateral(m, letra, -0.30, 0.20, 0.63, 0.71, 0.898)
    m.objeto()


DESTINO.mkdir(parents=True, exist_ok=True)
for nome, construir in (("vetra_sabia_aba_de_teto", aba_sabia),
                        ("montana_tropeiro_spoiler", spoiler_tropeiro),
                        ("kaizen_hayate_asa_gt", asa_hayate),
                        ("vetra_sabia_ponte_rali", ponte_sabia),
                        ("montana_tropeiro_asa_turismo", asa_turismo_tropeiro),
                        ("kaizen_hayate_cauda_integrada", cauda_hayate),
                        ("montana_capataz_giroflex_policia", giroflex_capataz),
                        ("montana_capataz_luminoso_taxi", luminoso_taxi_capataz)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    bpy.ops.export_scene.gltf(filepath=str(DESTINO / (nome + ".glb")), export_format="GLB")
