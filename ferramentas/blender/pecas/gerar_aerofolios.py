"""Gera acessórios independentes, relativos à origem dos modelos de fábrica."""
from pathlib import Path
import math
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # comum.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "carros"))  # estrela da Hongxing
from comum import np, RAIZ, caixa, cilindro, material, solido_extrudado

DESTINO = Path(RAIZ) / "assets/modelos/personalizacao/aerofolio"

# Com argumentos depois de "--", gera só as peças cujo nome começa por um deles
# (ex.: -- bridger_mesa_).
_ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def pedida(nome):
    return not _ARGS or any(nome.startswith(a) for a in _ARGS)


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


def aba_carcara():
    """Aba na ponta da tampa do porta-malas, na cor do carro, com as pontas descendo."""
    pintura = material("pintura", (0.70, 0.04, 0.04), 0.35, 0.32)

    def baixar_pontas(co):
        ponta = max(0, (abs(co.x) - 0.60) / 0.14)
        co.y += 0.03 * ponta
        co.z -= 0.02 * ponta
        return co

    solido_extrudado("aba_porta_malas", [(-1.97, 0.918), (-2.04, 0.952),
                     (-2.245, 0.992), (-2.265, 0.968), (-2.18, 0.928)],
                     -0.74, 0.74, pintura, 0.007, ajuste=baixar_pontas)


def asa_pista_carcara():
    """Asa de pista na tampa do porta-malas, com placas laterais."""
    preto = material("asa_pista_grafite", (0.035, 0.040, 0.045), 0.25, 0.36)

    def p(pts):  # desenho do hatch levado para a traseira do sedã
        return [(y - 0.21, z + 0.03) for y, z in pts]

    for lado in (-1, 1):
        x = lado * 0.62
        solido_extrudado("pedestal", p([(-1.87, 0.93), (-1.94, 0.885),
                         (-2.06, 1.005), (-1.99, 1.018)]), x-0.032, x+0.032, preto, 0.009)
        x = lado * 0.748
        solido_extrudado("placa_lateral", p([(-1.93, 0.995), (-1.95, 1.075),
                         (-2.175, 1.08), (-2.18, 1.005)]), x-0.008, x+0.008, preto, 0.003)
    solido_extrudado("asa", p([(-1.955, 1.016), (-1.982, 1.042), (-2.15, 1.054),
                     (-2.162, 1.030), (-2.05, 0.997)]), -0.74, 0.74, preto, 0.007)
def rack_seriema():
    """Rack de teto com quatro faróis de milha virados para a frente."""
    from comum import caixa, cilindro
    preto = material("rack_preto", (0.03, 0.033, 0.036), 0.3, 0.45)
    cromo = material("aro_cromado", (0.78, 0.79, 0.81), 1.0, 0.15)
    lente = material("lente_milha", (0.95, 0.92, 0.78), 0.2, 0.1, emissao=0.5)
    for lado in (-1, 1):
        x = lado * 0.56
        caixa("trilho", (x - 0.018, -0.42, 1.385), (x + 0.018, 0.16, 1.405), preto, 0.005)
        for y in (-0.38, 0.10):
            caixa("pe", (x - 0.03, y - 0.03, 1.36), (x + 0.03, y + 0.03, 1.39), preto, 0.005)
    caixa("barra_farois", (-0.66, 0.11, 1.40), (0.66, 0.15, 1.43), preto, 0.006)
    caixa("barra_tras", (-0.60, -0.41, 1.40), (0.60, -0.38, 1.42), preto, 0.005)
    for x in (-0.47, -0.16, 0.16, 0.47):
        caixa("suporte", (x - 0.012, 0.12, 1.43), (x + 0.012, 0.14, 1.46), preto, 0.0)
        cilindro("corpo", (x, 0.13, 1.50), 0.068, 0.07, "Y", preto, 16)
        cilindro("aro", (x, 0.168, 1.50), 0.066, 0.012, "Y", cromo, 16)
        cilindro("lente", (x, 0.172, 1.50), 0.056, 0.01, "Y", lente, 16)


def capota_seriema():
    """Capota marítima de lona sobre a caçamba, com botões nas bordas."""
    from comum import caixa
    lona = material("lona_preta", (0.025, 0.027, 0.03), 0.0, 0.85)
    botao = material("botao", (0.6, 0.61, 0.63), 0.9, 0.3)

    def abaular(co):
        if co.z > 0.94:
            co.z += 0.018 * max(0.0, 1.0 - (co.x / 0.80) ** 2)
        return co

    solido_extrudado("capota", [(-1.975, 0.925), (-1.975, 0.948), (-0.635, 0.948),
                     (-0.635, 0.925)], -0.815, 0.815, lona, 0.006, ajuste=abaular)
    for lado in (-1, 1):
        for i in range(6):
            y = -1.88 + i * 0.235
            caixa("botao", (lado * 0.83 - 0.008, y - 0.012, 0.915), (lado * 0.83 + 0.008, y + 0.012, 0.935), botao, 0.0)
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
def hardtop_arashi():
    """Hardtop removível na cor do carro, com vidro traseiro e janelas laterais."""
    from comum import Malha
    pintura = material("pintura", (0.92, 0.70, 0.08), 0.35, 0.32)
    vidro = material("vidro_hardtop", (0.03, 0.045, 0.06), 0.6, 0.05)

    def afinar(co):
        if co.z > 0.85:
            co.x *= 1.0 - 0.13 * (co.z - 0.85) / 0.32
        return co

    solido_extrudado("hardtop", [(0.11, 1.11), (0.06, 1.17), (-0.56, 1.17), (-1.09, 0.81),
                     (-0.84, 0.81), (-0.40, 1.10), (0.0, 1.10)], -0.77, 0.77, pintura,
                     0.03, segmentos=2, ajuste=afinar)
    m = Malha("vidros_hardtop")
    def x_em(z):
        return 0.77 * (1.0 - 0.13 * max(0.0, z - 0.85) / 0.32) + 0.015
    for lado in (1, -1):
        pts = [(0.06, 0.83), (0.04, 1.12), (-0.50, 1.12), (-0.86, 0.86), (-0.86, 0.83)]
        vs = [(lado * x_em(z), y, z) for y, z in pts]
        m.face(vs if lado == 1 else list(reversed(vs)), vidro)
    z0, z1, y0, y1 = 0.86, 1.10, -1.03, -0.675
    m.face([(-0.50, y0, z0), (0.50, y0, z0), (0.44, y1, z1), (-0.44, y1, z1)], vidro)
    m.objeto()


def ducktail_arashi():
    """Aba de porta-malas levantada na ponta do deck, na cor do carro."""
    pintura = material("pintura", (0.92, 0.70, 0.08), 0.35, 0.32)

    def afinar(co):
        t = max(0.0, (abs(co.x) - 0.55) / 0.20)
        co.z -= 0.02 * t
        return co

    solido_extrudado("aba", [(-1.62, 0.805), (-1.93, 0.795), (-1.975, 0.855), (-1.80, 0.835)],
                     -0.75, 0.75, pintura, 0.012, ajuste=afinar)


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
# --- Lucienne Brise: compacto popular ------------------------------------------

def teto_lona_brise():
    """Teto solar de lona aberto: vão escuro no teto e a lona enrolada atrás."""
    from comum import Malha, cilindro, caixa
    lona = material("lona_teto", (0.06, 0.06, 0.065), 0.0, 0.85)
    vao = material("vao_teto", (0.015, 0.015, 0.018), 0.0, 0.9)
    cromo = material("moldura_teto", (0.80, 0.81, 0.83), 1.0, 0.15)
    m = Malha("vao")
    m.face([(-0.46, -0.92, 1.453), (0.46, -0.92, 1.453), (0.46, 0.02, 1.453), (-0.46, 0.02, 1.453)], vao)
    m.objeto()
    for x0, x1, y0, y1 in ((-0.49, 0.49, 0.02, 0.05), (-0.49, -0.46, -0.92, 0.05), (0.46, 0.49, -0.92, 0.05)):
        caixa("moldura", (x0, y0, 1.445), (x1, y1, 1.462), cromo, 0.003)
    cilindro("lona_enrolada", (0, -0.97, 1.49), 0.055, 0.98, "X", lona, 12)
    for x in (-0.40, 0.0, 0.40):
        caixa("tira", (x - 0.015, -1.03, 1.445), (x + 0.015, -0.91, 1.548), lona, 0.0)


def bagageiro_brise():
    """Bagageiro cromado de tubos com uma mala de couro amarrada."""
    from comum import cilindro, caixa
    cromo = material("bagageiro_cromo", (0.80, 0.81, 0.83), 1.0, 0.15)
    couro = material("mala_couro", (0.42, 0.22, 0.10), 0.0, 0.6)
    cinta = material("cinta", (0.08, 0.06, 0.05), 0.0, 0.8)
    for x in (-0.52, 0.52):
        cilindro("trilho", (x, -0.55, 1.53), 0.014, 1.20, "Y", cromo, 8)
        for y in (-1.10, 0.0):
            cilindro("pe", (x, y, 1.49), 0.012, 0.08, "Z", cromo, 6)
    for y in (-1.15, -0.85, -0.55, -0.25, 0.05):
        cilindro("travessa", (0, y, 1.53), 0.011, 1.04, "X", cromo, 6)
    caixa("mala", (-0.40, -0.95, 1.54), (0.30, -0.30, 1.72), couro, 0.03)
    for y in (-0.80, -0.45):
        caixa("cinta", (-0.41, y - 0.02, 1.535), (0.31, y + 0.02, 1.725), cinta, 0.0)
# --- Lucienne Velours: sedã médio ---------------------------------------------

def teto_solar_velours():
    """Teto solar de vidro escuro com moldura preta."""
    from comum import Malha, caixa
    vidro = material("vidro_teto", (0.03, 0.045, 0.06), 0.6, 0.05)
    preto = material("moldura_teto", (0.03, 0.033, 0.036), 0.3, 0.45)
    for x0, x1, y0, y1 in ((-0.46, 0.46, -0.79, -0.75), (-0.46, 0.46, -0.20, -0.16),
                           (-0.46, -0.42, -0.79, -0.16), (0.42, 0.46, -0.79, -0.16)):
        caixa("moldura", (x0, y0, 1.398), (x1, y1, 1.410), preto, 0.003)
    m = Malha("vidro_teto")
    m.face([(-0.42, -0.75, 1.406), (0.42, -0.75, 1.406), (0.42, -0.20, 1.406), (-0.42, -0.20, 1.406)], vidro)
    m.objeto()


def aba_velours():
    """Aba discreta na ponta do porta-malas, na cor do carro."""
    pintura = material("pintura", (0.22, 0.32, 0.42), 0.35, 0.32)

    def pontas(co):
        t = max(0.0, (abs(co.x) - 0.60) / 0.18)
        co.z -= 0.012 * t
        return co

    solido_extrudado("aba", [(-1.96, 0.902), (-2.19, 0.897), (-2.225, 0.94), (-2.08, 0.925)],
                     -0.78, 0.78, pintura, 0.01, ajuste=pontas)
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


# --- Steiner Granit: sedã esportivo -------------------------------------------

def asa_campeonato_granit():
    """Asa alta de campeonato de turismo sobre o porta-malas, com placas laterais."""
    preto = material("asa_campeonato", (0.035, 0.040, 0.045), 0.25, 0.36)
    for lado in (-1, 1):
        x = lado * 0.66
        solido_extrudado("pedestal", [(-1.98, 0.905), (-2.12, 0.905), (-2.15, 1.12), (-2.06, 1.12)],
                         x - 0.025, x + 0.025, preto, 0.006)
        x = lado * 0.815
        solido_extrudado("placa_lateral", [(-1.92, 1.06), (-1.94, 1.20), (-2.26, 1.20), (-2.27, 1.07)],
                         x - 0.008, x + 0.008, preto, 0.003)
    solido_extrudado("asa", [(-1.93, 1.13), (-1.96, 1.165), (-2.24, 1.18), (-2.25, 1.15), (-2.06, 1.115)],
                     -0.81, 0.81, preto, 0.008)


def kit_corrida_granit():
    """Números nas portas, faixas tricolores nas laterais e a faixa no para-brisa."""
    from comum import Malha, nova_img, ret, texto, largura_texto, salvar_png, pasta_temporaria
    pasta = pasta_temporaria()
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
    img[(d > 28) & (d < 31)] = (0.05, 0.05, 0.05, 1)
    x = (n - largura_texto("23", 5, 2)) // 2
    texto(img, "23", x, 15, 5, (0.03, 0.03, 0.03), 2)
    numero = material("numero_23", (1, 1, 1), 0.1, 0.5, salvar_png("granit_numero", img, pasta), recorte=True)
    faixas = nova_img(16, 24, (0.20, 0.55, 0.85))
    ret(faixas, 0, 8, 16, 16, (0.05, 0.12, 0.40))
    ret(faixas, 0, 16, 16, 24, (0.80, 0.08, 0.08))
    faixa = material("faixas_tricolor", (1, 1, 1), 0.1, 0.45, salvar_png("granit_faixas", faixas, pasta))
    w, h = 256, 32
    banner = nova_img(w, h, (0.95, 0.95, 0.93))
    x = (w - largura_texto("STEINER", 4, 2)) // 2
    texto(banner, "STEINER", x, 2, 4, (0.05, 0.12, 0.40), 2)
    faixa_pb = material("faixa_parabrisa", (1, 1, 1), 0.1, 0.5, salvar_png("granit_parabrisa", banner, pasta))
    m = Malha("kit_corrida")
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    xs = 0.863
    for lado in (1, -1):
        x = lado * xs
        yz = [(-2.20, 0.76), (2.10, 0.76), (2.10, 0.79), (-2.20, 0.79)]
        pts = [(x, y, z) for y, z in yz]
        m.face(pts if lado == 1 else [(x, y, z) for y, z in
               [(2.10, 0.76), (-2.20, 0.76), (-2.20, 0.79), (2.10, 0.79)]], faixa, uvs)
        y0, y1, z0, z1 = -0.06, 0.26, 0.42, 0.74
        x2 = lado * (xs + 0.014)          # por fora do friso lateral
        if lado == 1:
            m.face([(x2, y0, z0), (x2, y1, z0), (x2, y1, z1), (x2, y0, z1)], numero, uvs)
        else:
            m.face([(x2, y1, z0), (x2, y0, z0), (x2, y0, z1), (x2, y1, z1)], numero, uvs)
    # Faixa no alto do para-brisa: plano entre (0.55, 0.865) e (0.02, 1.36), um pouco para fora.
    def p(t, x):
        y = 0.55 + (0.02 - 0.55) * t
        z = 0.865 + (1.36 - 0.865) * t
        return (x, y + 0.012, z + 0.010)
    m.face([p(0.86, 0.60), p(0.86, -0.60), p(0.97, -0.58), p(0.97, 0.58)], faixa_pb, uvs)
    m.objeto()
# --- Steiner Marmor: cupê GT ---------------------------------------------------

def teto_vinil_marmor():
    """Capa de vinil preto sobre o teto, com granulado e friso cromado na borda."""
    from comum import salvar_png, pasta_temporaria
    rng = np.random.default_rng(78)
    n = 64
    from comum import nova_img
    img = nova_img(n, n, (0, 0, 0))
    tom = 0.045 + rng.random((n, n)) * 0.025
    img[..., 0] = tom
    img[..., 1] = tom
    img[..., 2] = tom * 1.08
    img[::8, :, :3] *= 0.7
    vinil = material("vinil", (1, 1, 1), 0.0, 0.75, salvar_png("marmor_vinil", img, pasta_temporaria()))
    cromo = material("friso_vinil", (0.82, 0.83, 0.85), 0.9, 0.18)
    solido_extrudado("vinil", [(-0.17, 1.285), (-0.22, 1.312), (-0.97, 1.312), (-1.03, 1.285)],
                     -0.712, 0.712, vinil, 0.010)
    for lado in (-1, 1):
        x = lado * 0.700
        solido_extrudado("friso", [(-0.18, 1.270), (-0.20, 1.285), (-1.00, 1.285), (-1.02, 1.270)],
                         x - 0.014, x + 0.014, cromo, 0.004)


def kit_esportivo_marmor():
    """Aba de borracha no porta-malas e defletor preto sob o avental dianteiro."""
    preto = material("kit_esportivo", (0.03, 0.03, 0.035), 0.05, 0.6)
    solido_extrudado("aba", [(-2.00, 0.895), (-2.27, 0.89), (-2.295, 0.975), (-2.17, 0.955)],
                     -0.80, 0.80, preto, 0.010)
    solido_extrudado("defletor", [(2.08, 0.15), (2.32, 0.15), (2.33, 0.23), (2.10, 0.23)],
                     -0.82, 0.82, preto, 0.012)
# --- Steiner Basalt: perua executiva -------------------------------------------

def aba_teto_basalt():
    """Aba na ponta do teto, sobre a tampa traseira, na cor do carro."""
    pintura = material("pintura", (0.12, 0.13, 0.14), 0.45, 0.28)
    solido_extrudado("aba", [(-2.02, 1.405), (-2.02, 1.43), (-2.25, 1.435), (-2.31, 1.385), (-2.22, 1.39)],
                     -0.70, 0.70, pintura, 0.010)


def kit_aerodinamico_basalt():
    """Saias na cor do carro sobre o revestimento cinza e lábio preto na frente."""
    pintura = material("pintura", (0.12, 0.13, 0.14), 0.45, 0.28)
    preto = material("labio", (0.03, 0.03, 0.035), 0.05, 0.6)
    for lado in (-1, 1):
        a, b = sorted((lado * 0.893, lado * 0.912))
        solido_extrudado("saia", [(-0.79, 0.215), (0.84, 0.215), (0.84, 0.47), (-0.79, 0.47)],
                         a, b, pintura, 0.008)
    solido_extrudado("labio", [(2.12, 0.165), (2.39, 0.165), (2.40, 0.225), (2.14, 0.225)],
                     -0.84, 0.84, preto, 0.010)
    solido_extrudado("labio_t", [(-2.20, 0.18), (-2.44, 0.18), (-2.44, 0.225), (-2.20, 0.225)],
                     -0.84, 0.84, preto, 0.010)
# --- Halvorsen Rattler: muscle car fastback ---------------------------------------

def faixas_rattler():
    """Duas faixas pretas foscas sobre o capô (passando pela tomada), o teto e a tampa."""
    preto = material("faixa", (0.025, 0.025, 0.03), 0.0, 0.7)
    capo = [(2.20, 0.808), (1.82, 0.826), (1.81, 0.883), (1.24, 0.883), (1.23, 0.853),
            (0.44, 0.868), (0.44, 0.845), (1.50, 0.82), (2.20, 0.785)]
    teto = [(-0.13, 1.247), (-0.67, 1.247), (-0.67, 1.228), (-0.13, 1.228)]
    tampa = [(-1.78, 0.898), (-2.14, 0.908), (-2.21, 0.918), (-2.21, 0.895), (-1.78, 0.875)]
    for lado in (-1, 1):
        a, b = sorted((lado * 0.06, lado * 0.20))
        for nome, perfil in (("capo", capo), ("teto", teto), ("tampa", tampa)):
            solido_extrudado("faixa_" + nome, perfil, a, b, preto, 0.002)


def kit_arrancada_rattler():
    """Blower saindo do capô, com correia na frente e a boca cromada em cima."""
    metal = material("blower", (0.70, 0.71, 0.73), 0.9, 0.3)
    cromo = material("cromo_blower", (0.86, 0.87, 0.89), 1.0, 0.15)
    preto = material("blower_fundo", (0.03, 0.03, 0.035), 0.1, 0.6)
    caixa("blower", (-0.15, 1.38, 0.86), (0.15, 1.76, 1.00), metal, 0.02)
    for y in (1.44, 1.52, 1.60, 1.68):
        caixa("aleta", (-0.16, y, 0.88), (0.16, y + 0.025, 0.99), metal, 0.004)
    caixa("correia", (-0.10, 1.76, 0.84), (0.10, 1.80, 0.97), preto, 0.01)
    caixa("boca", (-0.13, 1.44, 1.00), (0.13, 1.70, 1.10), cromo, 0.015)
    caixa("boca_fundo", (-0.11, 1.70, 1.015), (0.11, 1.705, 1.085), preto, 0.0)
# --- Halvorsen Kingsnake: cupê de luxo ------------------------------------------

def estepe_continental_kingsnake():
    """Estepe em pé atrás do para-choque, com capa na cor do carro e aro cromado."""
    pintura = material("pintura", (0.50, 0.40, 0.24), 0.5, 0.25)
    cromo = material("cromo_estepe", (0.88, 0.89, 0.91), 1.0, 0.15)
    pneu = material("pneu_estepe", (0.05, 0.05, 0.05), 0.0, 0.9)
    cilindro("pneu", (0.0, -2.66, 0.66), 0.30, 0.20, "Y", pneu, 24)
    cilindro("capa", (0.0, -2.68, 0.66), 0.285, 0.21, "Y", pintura, 24)
    cilindro("aro", (0.0, -2.79, 0.66), 0.29, 0.012, "Y", cromo, 24)
    cilindro("tampa", (0.0, -2.80, 0.66), 0.11, 0.02, "Y", cromo, 16)
    caixa("extensao", (-0.40, -2.84, 0.40), (0.40, -2.48, 0.50), cromo, 0.02)
    caixa("suporte", (-0.10, -2.62, 0.48), (0.10, -2.56, 0.62), cromo, 0.01)


def chifres_kingsnake():
    """Par de chifres texanos no capô, logo atrás da grade."""
    marfim = material("chifre", (0.90, 0.85, 0.70), 0.0, 0.45)
    couro = material("couro_chifre", (0.30, 0.16, 0.07), 0.0, 0.7)
    caixa("base", (-0.10, 2.22, 0.88), (0.10, 2.32, 0.97), couro, 0.02)
    passos = 9
    for lado in (-1, 1):
        for i in range(passos):
            t0, t1 = i / passos, (i + 1) / passos
            x0, x1 = 0.09 + 0.76 * t0, 0.09 + 0.76 * t1
            z = 0.925 + 0.16 * t1 ** 3
            esp = 0.032 * (1 - 0.7 * t1)
            a, b = sorted((lado * x0, lado * x1))
            caixa("chifre", (a, 2.27 - esp, z - esp), (b, 2.27 + esp, z + esp), marfim, 0.004)
# --- Halvorsen Sidewinder: muscle hatch -----------------------------------------

def asa_alta_sidewinder():
    """Asa alta sobre a ponta da tampa, em dois pés, na cor do carro."""
    pintura = material("pintura", (0.04, 0.14, 0.50), 0.45, 0.25)
    preto = material("asa_pe", (0.03, 0.03, 0.035), 0.1, 0.5)
    for x in (-0.55, 0.55):
        caixa("pe", (x - 0.03, -2.22, 0.88), (x + 0.03, -2.14, 1.09), preto, 0.01)
    solido_extrudado("asa", [(-2.06, 1.085), (-2.34, 1.095), (-2.35, 1.125), (-2.08, 1.11)],
                     -0.80, 0.80, pintura, 0.010)
    for x in (-0.81, 0.81):
        caixa("placa", (x - 0.01, -2.36, 1.04), (x + 0.01, -2.04, 1.15), pintura, 0.004)


def faixas_laterais_sidewinder():
    """Três filetes (amarelo, laranja e vermelho) na lateral, cortados nas caixas de roda."""
    cores = ((0.95, 0.78, 0.10), (0.95, 0.42, 0.06), (0.78, 0.06, 0.04))
    trechos = ((1.76, 1.95), (-0.80, 0.86), (-2.08, -1.70))
    for i, cor in enumerate(cores):
        m = material("faixa_%d" % i, cor, 0.0, 0.5)
        z = 0.595 + i * 0.022
        for y0, y1 in trechos:
            for lado in (-1, 1):
                a, b = sorted((lado * 0.860, lado * 0.892))
                caixa("faixa", (a, y0, z), (b, y1, z + 0.016), m, 0.0)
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
# --- Castellani Bastione: supercarro em cunha ------------------------------------

def asa_v_bastione():
    """Asa alta sobre a traseira, em dois pés que abrem em V a partir do centro."""
    pintura = material("pintura", (0.86, 0.62, 0.04), 0.3, 0.22)
    preto = material("asa_pe", (0.03, 0.03, 0.035), 0.1, 0.5)
    passos = 5
    for lado in (-1, 1):
        for i in range(passos):
            t0, t1 = i / passos, (i + 1) / passos
            x0, x1 = 0.08 + 0.30 * t0, 0.08 + 0.30 * t1
            z0, z1 = 0.90 + 0.22 * t0, 0.90 + 0.22 * t1
            a, b = sorted((lado * x0, lado * (x1 + 0.03)))
            caixa("pe", (a, -2.06, z0), (b, -2.00, z1 + 0.01), preto, 0.004)
    solido_extrudado("asa", [(-1.90, 1.115), (-2.22, 1.125), (-2.23, 1.155), (-1.93, 1.14)],
                     -0.84, 0.84, pintura, 0.010)
    for x in (-0.85, 0.85):
        caixa("placa", (x - 0.01, -2.24, 1.07), (x + 0.01, -1.88, 1.18), pintura, 0.004)


def paralamas_bastione():
    """Paralamas alargados quadrados sobre as quatro rodas e lábio dianteiro fundo."""
    pintura = material("pintura", (0.86, 0.62, 0.04), 0.3, 0.22)
    preto = material("labio_fundo", (0.03, 0.03, 0.035), 0.05, 0.6)
    for yc, raio in ((1.30, 0.40), (-1.25, 0.42)):
        topo = 0.28 + raio
        for lado in (-1, 1):
            a, b = sorted((lado * 0.90, lado * 0.98))
            caixa("alargador_topo", (a, yc - raio - 0.06, topo - 0.03), (b, yc + raio + 0.06, topo + 0.04), pintura, 0.012)
            for y0, y1 in ((yc - raio - 0.10, yc - raio + 0.02), (yc + raio - 0.02, yc + raio + 0.10)):
                caixa("alargador_lado", (a, y0, 0.24), (b, y1, topo + 0.04), pintura, 0.012)
    caixa("labio", (-0.86, 2.04, 0.185), (0.86, 2.33, 0.235), preto, 0.012)
# --- Castellani Rocca: supercarro de motor central --------------------------------

def asa_baixa_rocca():
    """Asa larga e baixa na ponta da tampa do motor, em dois pés curtos."""
    pintura = material("pintura", (0.86, 0.86, 0.84), 0.3, 0.22)
    preto = material("asa_pe", (0.03, 0.03, 0.035), 0.1, 0.5)
    for x in (-0.50, 0.50):
        caixa("pe", (x - 0.04, -2.12, 0.93), (x + 0.04, -2.04, 1.03), preto, 0.01)
    solido_extrudado("asa", [(-1.96, 1.025), (-2.24, 1.035), (-2.25, 1.065), (-1.98, 1.05)],
                     -0.86, 0.86, pintura, 0.010)
    for x in (-0.87, 0.87):
        caixa("placa", (x - 0.01, -2.26, 0.98), (x + 0.01, -1.94, 1.09), preto, 0.004)


def kit_competicao_rocca():
    """Splitter na frente, saias pretas, difusor com aletas atrás e o gancho de reboque vermelho."""
    preto = material("kit_competicao", (0.03, 0.03, 0.035), 0.05, 0.6)
    vermelho = material("gancho", (0.80, 0.06, 0.04), 0.1, 0.5)
    caixa("splitter", (-0.90, 2.08, 0.18), (0.90, 2.42, 0.215), preto, 0.008)
    for lado in (-1, 1):
        a, b = sorted((lado * 0.93, lado * 0.965))
        caixa("saia", (a, -0.80, 0.20), (b, 0.86, 0.30), preto, 0.008)
    caixa("difusor", (-0.70, -2.36, 0.19), (0.70, -2.04, 0.215), preto, 0.006)
    for x in (-0.56, -0.28, 0.0, 0.28, 0.56):
        caixa("aleta", (x - 0.008, -2.36, 0.21), (x + 0.008, -2.04, 0.30), preto, 0.0)
    caixa("gancho", (0.52, 2.30, 0.24), (0.58, 2.36, 0.30), vermelho, 0.006)
# --- Brava Jaguatirica: cupê de fibra ---------------------------------------------

def faixas_gt_jaguatirica():
    """Faixa branca nas portas com BRAVA GT na ponta de trás."""
    from comum import Malha, nova_img, ret, texto, largura_texto, salvar_png, pasta_temporaria
    w, h = 256, 24
    img = nova_img(w, h, (0.95, 0.95, 0.93))
    ret(img, 0, 0, w, 3, (0.03, 0.03, 0.03))
    ret(img, 0, h - 3, w, h, (0.03, 0.03, 0.03))
    x = w - largura_texto("BRAVA GT", 2, 2) - 8
    texto(img, "BRAVA GT", x, 7, 2, (0.03, 0.03, 0.03), 2)
    faixa = material("faixa_gt", (1, 1, 1), 0.1, 0.5, salvar_png("jaguatirica_faixa_gt", img, pasta_temporaria()))
    m = Malha("faixas_gt")
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    y0, y1, z0, z1 = -0.80, 0.88, 0.44, 0.52
    for lado in (1, -1):
        x = lado * 0.826
        if lado == 1:
            m.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], faixa, uvs)
        else:
            m.face([(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], faixa, uvs)
    m.objeto()


def kit_esporte_jaguatirica():
    """Aba levantada na ponta da tampa do motor e defletor preto sob o nariz."""
    pintura = material("pintura", (0.20, 0.45, 0.10), 0.35, 0.22)
    preto = material("defletor", (0.03, 0.03, 0.035), 0.05, 0.6)
    solido_extrudado("aba", [(-1.70, 0.835), (-1.93, 0.822), (-1.955, 0.875), (-1.89, 0.87), (-1.70, 0.85)],
                     -0.66, 0.66, pintura, 0.010)
    caixa("defletor", (-0.70, 1.86, 0.215), (0.70, 2.07, 0.26), preto, 0.012)


# --- Brava Onça: esportivo de luxo -------------------------------------------------

def persiana_onca():
    """Persiana preta sobre o vidro traseiro, com uma nervura no meio."""
    preto = material("persiana", (0.03, 0.03, 0.035), 0.2, 0.5)
    y0, z0, y1, z1 = -1.55, 0.905, -0.82, 1.18
    comp = ((y1 - y0) ** 2 + (z1 - z0) ** 2) ** 0.5
    ny, nz = -(z1 - z0) / comp, (y1 - y0) / comp
    for i in range(11):
        t = 0.10 + i * 0.08
        y = y0 + (y1 - y0) * t + ny * 0.022
        z = z0 + (z1 - z0) * t + nz * 0.022
        meia = 0.827 + (0.669 - 0.827) * (z - 0.84) / 0.34 - 0.10
        caixa("lamina", (-meia, y - 0.012, z - 0.005), (meia, y + 0.012, z + 0.005), preto, 0.0)
    pts = [(y0 + (y1 - y0) * 0.08 + ny * 0.02, z0 + (z1 - z0) * 0.08 + nz * 0.02),
           (y0 + (y1 - y0) * 0.92 + ny * 0.02, z0 + (z1 - z0) * 0.92 + nz * 0.02)]
    solido_extrudado("nervura", [(pts[0][0], pts[0][1] - 0.01), (pts[1][0], pts[1][1] - 0.01),
                                 (pts[1][0], pts[1][1] + 0.012), (pts[0][0], pts[0][1] + 0.012)],
                     -0.03, 0.03, preto, 0.004)


def kit_turbo_onca():
    """Aba na ponta da tampa, lábio preto na frente e TURBO dourado nas portas."""
    from comum import Malha, nova_img, texto, largura_texto, salvar_png, pasta_temporaria
    pintura = material("pintura", (0.07, 0.07, 0.08), 0.55, 0.20)
    preto = material("labio_turbo", (0.03, 0.03, 0.035), 0.05, 0.6)
    solido_extrudado("aba", [(-1.80, 0.905), (-2.12, 0.905), (-2.14, 0.97), (-2.05, 0.965), (-1.80, 0.92)],
                     -0.74, 0.74, pintura, 0.010)
    caixa("labio", (-0.84, 2.10, 0.215), (0.84, 2.34, 0.27), preto, 0.012)
    w, h = 128, 32
    img = nova_img(w, h, (0, 0, 0))
    img[..., 3] = 0.0
    x = (w - largura_texto("TURBO", 4, 2)) // 2
    texto(img, "TURBO", x, 2, 4, (0.85, 0.66, 0.22), 2)
    letras = material("turbo_dourado", (1, 1, 1), 0.9, 0.25, salvar_png("onca_turbo", img, pasta_temporaria()),
                      recorte=True)
    m = Malha("turbo")
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    y0, y1, z0, z1 = -0.60, -0.08, 0.645, 0.745
    for lado in (1, -1):
        x = lado * 0.874
        if lado == 1:
            m.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], letras, uvs)
        else:
            m.face([(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], letras, uvs)
    m.objeto()
# --- Brava Maracajá: buggy de praia ------------------------------------------------

def capota_maracaja():
    """Capota de lona esticada do santantônio até o alto do para-brisa."""
    lona = material("lona", (0.78, 0.72, 0.58), 0.0, 0.8)
    solido_extrudado("capota", [(0.29, 1.10), (0.29, 1.125), (-0.84, 1.215), (-0.84, 1.19)],
                     -0.72, 0.72, lona, 0.012)
    for x in (-0.72, 0.72):
        caixa("borda", (x - 0.012, -0.84, 1.10), (x + 0.012, 0.29, 1.215), lona, 0.004)


def prancha_maracaja():
    """Prancha de surfe amarrada no santantônio e estepe deitado no capô."""
    prancha = material("prancha", (0.95, 0.92, 0.80), 0.0, 0.35)
    faixa = material("prancha_faixa", (0.85, 0.20, 0.10), 0.0, 0.4)
    tira = material("tira", (0.04, 0.04, 0.045), 0.0, 0.7)
    pneu = material("pneu_estepe", (0.05, 0.05, 0.05), 0.0, 0.9)
    roda = material("roda_estepe", (0.92, 0.92, 0.90), 0.4, 0.4)
    solido_extrudado("prancha", [(-1.30, 1.215), (0.48, 1.215), (0.72, 1.265), (0.60, 1.275), (-1.25, 1.275)],
                     -0.23, 0.23, prancha, 0.03)
    caixa("faixa", (-0.03, -1.20, 1.274), (0.03, 0.58, 1.279), faixa, 0.0)
    for x in (-0.18, 0.18):
        caixa("pe_rack", (x - 0.03, 0.22, 1.10), (x + 0.03, 0.28, 1.22), tira, 0.004)
    for y in (-0.80, 0.25):
        caixa("tira", (-0.25, y - 0.025, 1.20), (0.25, y + 0.025, 1.285), tira, 0.004)
    cilindro("estepe", (0.0, 1.32, 0.82), 0.30, 0.20, "Z", pneu, 24)
    cilindro("estepe_roda", (0.0, 1.32, 0.83), 0.19, 0.20, "Z", roda, 20)


# --- Bridger Mesa: jipe curto ----------------------------------------------------

def guincho_mesa():
    """Guincho no para-choque e quebra-mato de tubo na frente da grade."""
    preto = material("tubo_preto", (0.035, 0.037, 0.040), 0.35, 0.45)
    aco = material("guincho_aco", (0.40, 0.41, 0.42), 0.7, 0.4)
    yf = 1.84
    caixa("base_guincho", (-0.26, yf + 0.15, 0.44), (0.26, yf + 0.30, 0.50), preto, 0.01)
    cilindro("tambor", (0.0, yf + 0.23, 0.56), 0.075, 0.38, "X", aco, 14)
    for x in (-0.21, 0.21):
        caixa("flange", (x - 0.02, yf + 0.15, 0.48), (x + 0.02, yf + 0.31, 0.66), preto, 0.006)
    caixa("rolete", (-0.08, yf + 0.30, 0.50), (0.08, yf + 0.34, 0.60), aco, 0.008)
    for x in (-0.44, 0.44):
        cilindro("montante", (x, yf + 0.17, 0.83), 0.028, 0.50, "Z", preto, 10)
    cilindro("travessa_alta", (0.0, yf + 0.17, 1.08), 0.028, 0.92, "X", preto, 10)
    cilindro("travessa_meio", (0.0, yf + 0.17, 0.80), 0.024, 0.88, "X", preto, 10)


def rack_milha_mesa():
    """Rack de teto com quatro faróis de milha na frente (acendem com os faróis)."""
    preto = material("rack_preto", (0.035, 0.037, 0.040), 0.35, 0.45)
    cromo = material("milha_cromo", (0.80, 0.80, 0.82), 1.0, 0.15)
    lente = material("lente_milha", (0.95, 0.90, 0.70), 0.2, 0.15, emissao=0.6)
    z = 1.74
    for x in (-0.68, 0.68):
        caixa("trilho", (x - 0.025, -1.55, z + 0.05), (x + 0.025, 0.22, z + 0.09), preto, 0.006)
        for y in (-1.45, -0.55, 0.12):
            caixa("pe", (x - 0.03, y - 0.03, z - 0.01), (x + 0.03, y + 0.03, z + 0.06), preto, 0.004)
    for y in (-1.20, -0.50):
        caixa("travessa", (-0.68, y - 0.02, z + 0.06), (0.68, y + 0.02, z + 0.09), preto, 0.004)
    caixa("barra_luzes", (-0.70, 0.18, z + 0.06), (0.70, 0.24, z + 0.11), preto, 0.006)
    for x in (-0.48, -0.16, 0.16, 0.48):
        caixa("suporte", (x - 0.02, 0.20, z + 0.10), (x + 0.02, 0.24, z + 0.15), preto, 0.004)
        cilindro("corpo", (x, 0.27, z + 0.20), 0.085, 0.10, "Y", cromo, 16)
        cilindro("lente", (x, 0.325, z + 0.20), 0.072, 0.012, "Y", lente, 16)


# --- Ricci Grillo: microcarro ---------------------------------------------------

def tampa_aberta_grillo():
    """Tampa do motor entreaberta, presa por duas hastes, para o motor respirar."""
    pintura = material("pintura", (0.30, 0.62, 0.80), 0.2, 0.3)
    haste = material("haste_cromo", (0.80, 0.80, 0.82), 1.0, 0.15)
    escuro = material("motor_escuro", (0.03, 0.03, 0.03), 0.0, 0.9)
    caixa("vao", (-0.28, -1.535, 0.46), (0.28, -1.50, 0.72), escuro, 0.0)
    solido_extrudado("tampa", [(-1.50, 0.72), (-1.53, 0.73), (-1.72, 0.97), (-1.69, 0.985)],
                     -0.29, 0.29, pintura, 0.008)
    for x in (-0.25, 0.25):
        h = cilindro("haste", (x, -1.60, 0.62), 0.008, 0.30, "Z", haste, 6)
        h.rotation_euler = (math.radians(-35), 0, 0)


def bagageiro_grillo():
    """Bagageiro cromado sobre a tampa do motor, com uma mala de couro."""
    cromo = material("bagageiro_cromo", (0.80, 0.80, 0.82), 1.0, 0.15)
    couro = material("mala_couro", (0.40, 0.22, 0.10), 0.0, 0.6)
    tira = material("mala_tira", (0.10, 0.06, 0.03), 0.0, 0.7)
    for x in (-0.34, 0.34):
        caixa("trilho", (x - 0.012, -1.50, 0.84), (x + 0.012, -1.12, 0.86), cromo, 0.004)
        for y in (-1.46, -1.16):
            caixa("pe", (x - 0.01, y - 0.01, 0.74), (x + 0.01, y + 0.01, 0.85), cromo, 0.003)
    for y in (-1.48, -1.31, -1.14):
        caixa("travessa", (-0.34, y - 0.01, 0.84), (0.34, y + 0.01, 0.86), cromo, 0.003)
    caixa("mala", (-0.26, -1.44, 0.86), (0.26, -1.18, 1.02), couro, 0.02)
    for x in (-0.14, 0.14):
        caixa("tira", (x - 0.02, -1.45, 0.855), (x + 0.02, -1.17, 1.025), tira, 0.004)


# --- Ashcombe Wren: roadster minimalista ------------------------------------------

def capota_wren():
    """Capota de lona do alto do para-brisa até atrás do santantônio, com janelinha."""
    from comum import Malha
    lona = material("lona", (0.10, 0.10, 0.09), 0.0, 0.85)
    vidro = material("vidro", (0.03, 0.045, 0.06), 0.6, 0.05)
    solido_extrudado("capota", [(0.30, 0.93), (0.20, 0.99), (-0.86, 1.00), (-1.22, 0.70),
                                (-1.18, 0.68), (-0.84, 0.97), (0.20, 0.96), (0.30, 0.90)],
                     -0.38, 0.38, lona, 0.012)
    m = Malha("janela_capota")
    m.face([(-0.22, -1.07, 0.80), (0.22, -1.07, 0.80), (0.22, -0.92, 0.95), (-0.22, -0.92, 0.95)][::-1], vidro)
    m.objeto()


def kit_corrida_wren():
    """Círculos brancos com o número 3 nas laterais e tiras de couro no capô."""
    from comum import Malha, nova_img, pasta_temporaria, salvar_png, texto
    n = 64
    img = nova_img(n, n, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:n, 0:n]
    img[np.hypot(xx - 31.5, yy - 31.5) < 30] = (0.95, 0.95, 0.93, 1)
    texto(img, "3", 22, 11, 6, (0.05, 0.05, 0.05), 1)
    numero = material("numero_corrida", (1, 1, 1), 0.0, 0.5,
                      salvar_png("wren_numero", img, pasta_temporaria()), recorte=True)
    couro = material("tira_couro", (0.22, 0.11, 0.05), 0.0, 0.6)
    m = Malha("numeros")
    uvs = [(1, 0), (0, 0), (0, 1), (1, 1)]
    y0, y1, z0, z1 = -0.42, -0.08, 0.36, 0.70
    for lado in (1, -1):
        x = lado * 0.392
        if lado == 1:
            m.face([(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], numero, uvs)
        else:
            m.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], numero, uvs)
    m.objeto()
    for y in (0.78, 1.10):
        caixa("tira", (-0.30, y - 0.025, 0.665), (0.30, y + 0.025, 0.685), couro, 0.004)
        for x in (-0.31, 0.31):
            caixa("fivela", (x - 0.02, y - 0.03, 0.60), (x + 0.02, y + 0.03, 0.69), couro, 0.004)


# --- Vernay Izoard: hot hatch ----------------------------------------------------

def teto_solar_izoard():
    """Teto solar de vidro fumê basculado, com o defletor preto na frente."""
    vidro = material("teto_fume", (0.04, 0.05, 0.06), 0.6, 0.05)
    preto = material("moldura_teto", (0.035, 0.035, 0.037), 0.0, 0.6)
    caixa("moldura", (-0.40, -0.62, 1.345), (0.40, 0.02, 1.36), preto, 0.004)
    solido_extrudado("vidro_teto", [(-0.58, 1.36), (0.0, 1.36), (0.0, 1.375), (-0.58, 1.43)],
                     -0.36, 0.36, vidro, 0.004)
    solido_extrudado("defletor", [(0.02, 1.35), (0.10, 1.35), (0.12, 1.39), (0.08, 1.39)],
                     -0.42, 0.42, preto, 0.004)


def adesivos_rali_izoard():
    """Faixas tricolores nas laterais, número nas portas e VERNAY no para-brisa."""
    from comum import Malha, nova_img, pasta_temporaria, salvar_png, texto, largura_texto
    pasta = pasta_temporaria()
    img = nova_img(128, 16, (0, 0, 0))
    img[..., 3] = 0.0
    x = (128 - largura_texto("VERNAY", 2, 2)) // 2
    texto(img, "VERNAY", x, 1, 2, (0.95, 0.95, 0.95), 2)
    faixa_pb = material("faixa_parabrisa", (1, 1, 1), 0.0, 0.5, salvar_png("izoard_pb", img, pasta), recorte=True)
    pb = material("faixa_azul", (0.05, 0.12, 0.45), 0.0, 0.5)
    n = 64
    img = nova_img(n, n, (0.95, 0.95, 0.93))
    texto(img, "12", 13, 18, 4, (0.05, 0.05, 0.05), 2)
    numero = material("numero_rali", (1, 1, 1), 0.0, 0.5, salvar_png("izoard_numero", img, pasta))
    cores = (material("faixa_azul2", (0.05, 0.12, 0.45), 0.0, 0.5),
             material("faixa_branca", (0.92, 0.92, 0.90), 0.0, 0.5),
             material("faixa_vermelha", (0.70, 0.04, 0.04), 0.0, 0.5))
    m = Malha("adesivos")
    uvs = [(1, 0), (0, 0), (0, 1), (1, 1)]
    for lado in (1, -1):
        x = lado * 0.815
        for i, cor in enumerate(cores):
            z0 = 0.40 + i * 0.045
            q = [(x, 0.70, z0), (x, -0.70, z0), (x, -0.70, z0 + 0.035), (x, 0.70, z0 + 0.035)]
            m.face(q if lado == 1 else list(reversed(q)), cor)
        q = [(x + lado * 0.002, 0.05, 0.56), (x + lado * 0.002, -0.35, 0.56),
             (x + lado * 0.002, -0.35, 0.82), (x + lado * 0.002, 0.05, 0.82)]
        m.face(q if lado == 1 else list(reversed(q)), numero, uvs if lado == 1 else [(0, 0), (1, 0), (1, 1), (0, 1)][::-1])
    # Faixa do para-brisa, no alto do vidro.
    b, c = (0.70, 0.92), (0.16, 1.31)
    def ponto(t, s):
        y = b[0] + (c[0] - b[0]) * t
        z = b[1] + (c[1] - b[1]) * t
        return (s, y + 0.012, z + 0.012)
    q = [ponto(0.80, 0.60), ponto(0.80, -0.60), ponto(0.97, -0.60), ponto(0.97, 0.60)]
    m.face(q[::-1], pb)
    # lida de fora, pela frente: o começo do texto fica do lado +X (à esquerda de quem olha)
    m.face([ponto(0.86, 0.50), ponto(0.86, -0.50), ponto(0.95, -0.50), ponto(0.95, 0.50)][::-1], faixa_pb,
           [(0, 1), (1, 1), (1, 0), (0, 0)])
    m.objeto()


# --- Caminhões: peças que se repetem ----------------------------------------

def _defletor_teto(cor, y_frente, y_tras, z_teto, meia, altura):
    """Defletor de fibra sobre a cabine, na cor do caminhão."""
    fibra = material("pintura", cor, 0.25, 0.40)
    preto = material("suporte_defletor", (0.035, 0.037, 0.040), 0.35, 0.45)
    topo = z_teto + altura

    def afinar(co):
        if co.z > z_teto + 0.1:
            co.x *= 1.0 - 0.10 * (co.z - z_teto - 0.1) / max(altura - 0.1, 0.01)
        return co

    comprimento = y_frente - y_tras
    solido_extrudado("defletor", [(y_frente, z_teto + 0.02), (y_frente - 0.12 * comprimento, z_teto + 0.12),
                     (y_tras + 0.35 * comprimento, topo - 0.06), (y_tras + 0.04, topo),
                     (y_tras, topo - 0.06), (y_tras, z_teto + 0.02)], -meia, meia, fibra, 0.03,
                     segmentos=2, ajuste=afinar)
    for x in (-meia * 0.7, meia * 0.7):
        caixa("pe_defletor", (x - 0.04, y_tras + 0.05, z_teto - 0.02), (x + 0.04, y_frente - 0.15, z_teto + 0.03), preto, 0.006)


def _toldo(cor_lona, y_frente, y_tras, z_base, z_topo, meia):
    """Toldo de lona alto em arcos sobre a carroceria, com as cordas."""
    lona = material("lona", cor_lona, 0.0, 0.85)
    corda = material("corda", (0.75, 0.66, 0.42), 0.0, 0.9)

    def abaular(co):
        if co.z > z_topo - 0.05:
            co.z += 0.12 * (1.0 - (co.x / meia) ** 2)
        return co

    solido_extrudado("toldo", [(y_tras - 0.02, z_base), (y_tras - 0.02, z_topo), (y_frente, z_topo), (y_frente, z_base)],
                     -meia, meia, lona, 0.05, segmentos=2, ajuste=abaular)
    passo = (y_frente - y_tras) / 5
    for i in range(1, 5):
        y = y_tras + i * passo
        for lado in (-1, 1):
            a, b = sorted((lado * meia, lado * (meia + 0.02)))
            caixa("corda", (a, y - 0.012, z_base - 0.25), (b, y + 0.012, z_base + 0.20), corda, 0.0)


# --- Harlan Coyote: caminhão leve ----------------------------------------------

def defletor_coyote():
    _defletor_teto((0.25, 0.42, 0.30), 0.80, -0.24, 2.05, 0.84, 0.48)


def toldo_coyote():
    _toldo((0.62, 0.55, 0.38), -0.47, -3.10, 1.48, 2.18, 1.10)


# --- Harlan Grizzly: cavalo mecânico 6x4 ---------------------------------------

def defletor_grizzly():
    """Carenagem alta atrás das buzinas, sobre a cabine e o leito."""
    _defletor_teto((0.23, 0.085, 0.04), 0.16, -1.00, 2.92, 0.98, 0.78)


def kit_comboio_grizzly():
    """Kit comboio: quebra-mato cromado, fileiras de luzes âmbar no para-choque,
    sob a cabine e no leito, e antenas de rádio nos retrovisores."""
    cromo = material("comboio_cromo", (0.82, 0.83, 0.85), 1.0, 0.15)
    ambar = material("lente_comboio_ambar", (0.95, 0.45, 0.05), 0.1, 0.2, emissao=0.8)
    preto = material("comboio_preto", (0.035, 0.037, 0.040), 0.35, 0.45)
    y = 3.76
    # quebra-mato: dois montantes, três travessas e as alças na frente dos faróis
    for lado in (-1, 1):
        cilindro("montante", (lado * 0.46, y, 1.19), 0.035, 1.22, "Z", cromo, 12)
        cilindro("montante_fora", (lado * 1.10, y, 1.36), 0.030, 0.62, "Z", cromo, 12)
        a, b = sorted((lado * 0.42, lado * 0.50))
        caixa("pe_quebra_mato", (a, 3.60, 0.60), (b, y + 0.02, 0.70), preto, 0.006)
        for z in (1.07, 1.65):
            cilindro("alca", (lado * 0.78, y, z), 0.028, 0.66, "X", cromo, 12)
    for z in (1.07, 1.43, 1.78):
        cilindro("travessa", (0, y, z), 0.032, 0.94, "X", cromo, 12)
    # luzes: para-choque, régua sob a cabine e o leito, borda de cima do leito
    for x in (-1.05, -0.75, -0.30, 0.0, 0.30, 0.75, 1.05):
        cilindro("luz_parachoque", (x, 3.648, 0.49), 0.030, 0.025, "Y", ambar, 12)
    for lado in (-1, 1):
        a, b = sorted((lado * 1.00, lado * 1.14))
        caixa("regua_luzes", (a, -0.98, 1.00), (b, 0.95, 1.04), cromo, 0.0)
        for i in range(9):
            cilindro("luz_regua", (lado * 1.148, -0.90 + i * 0.22, 1.02), 0.026, 0.025, "X", ambar, 10)
        for i in range(4):
            cilindro("luz_leito", (lado * 1.125, -0.88 + i * 0.22, 2.76), 0.026, 0.025, "X", ambar, 10)
        # antena no braço do retrovisor, com a mola na base
        cilindro("mola_antena", (lado * 1.20, 1.21, 2.80), 0.018, 0.14, "Z", cromo, 8)
        cilindro("antena", (lado * 1.20, 1.21, 3.45), 0.007, 1.20, "Z", preto, 6)


# --- Eisenhardt Amboss: cavalo mecânico cara-chata -----------------------------

def defletor_amboss():
    """Defletor alto da largura da cabine, até a altura do andar de cima da cegonha."""
    _defletor_teto((0.016, 0.115, 0.125), 2.62, 1.04, 3.12, 1.10, 0.66)


def saias_amboss():
    """Saias entre os eixos, extensores atrás da cabine e lábio: o vento passa liso."""
    fibra = material("pintura", (0.016, 0.115, 0.125), 0.1, 0.33)
    cinza = material("saias_cinza", (0.115, 0.12, 0.125), 0.0, 0.6)
    preto = material("saias_preto", (0.035, 0.037, 0.040), 0.2, 0.5)
    prata = material("saias_prata", (0.60, 0.62, 0.64), 0.4, 0.35)
    solido_extrudado("labio", [(2.95, 0.34), (3.26, 0.34), (3.30, 0.38), (3.23, 0.47), (2.95, 0.47)],
                     -1.22, 1.22, cinza, 0.012)
    for lado in (-1, 1):
        a, b = sorted((lado * 1.205, lado * 1.255))
        # a saia acompanha as duas caixas de roda
        solido_extrudado("saia", [(-0.88, 0.40), (-0.78, 1.00), (0.96, 1.00), (1.02, 0.40)], a, b, fibra, 0.012)
        caixa("friso_saia", (a - 0.004 if lado < 0 else a, -0.74, 0.80), (b if lado < 0 else b + 0.004, 0.93, 0.87), prata, 0.0)
        caixa("borda_saia", (a, -0.88, 0.33), (b, 1.02, 0.41), preto, 0.006)
        # extensor: uma aba vertical que continua a lateral da cabine
        a, b = sorted((lado * 1.165, lado * 1.215))
        solido_extrudado("extensor", [(1.02, 1.12), (0.56, 1.16), (0.50, 1.24), (0.50, 2.86), (0.58, 2.98), (1.02, 3.02)],
                         a, b, fibra, 0.014)


# --- Montana Vaqueano: ambulância ----------------------------------------------

def quebra_mato_vaqueano():
    """Quebra-mato de tubo cromado na frente do para-choque, com dois faróis de milha."""
    cromo = material("quebra_mato_cromo", (0.82, 0.83, 0.85), 1.0, 0.15)
    preto = material("quebra_mato_preto", (0.035, 0.037, 0.040), 0.35, 0.45)
    lente = material("lente_milha", (0.95, 0.90, 0.75), 0.2, 0.15, emissao=1.0)
    y = 2.66
    for lado in (-1, 1):
        cilindro("montante", (lado * 0.40, y, 0.66), 0.032, 0.70, "Z", cromo, 12)
        a, b = sorted((lado * 0.36, lado * 0.44))
        caixa("pe_quebra_mato", (a, 2.50, 0.30), (b, y + 0.02, 0.40), preto, 0.006)
        cilindro("alca", (lado * 0.62, y - 0.02, 0.62), 0.028, 0.46, "Z", cromo, 12)
        cilindro("alca_cima", (lado * 0.51, y - 0.01, 0.85), 0.026, 0.24, "X", cromo, 12)
        cilindro("milha", (lado * 0.22, y + 0.03, 1.08), 0.085, 0.08, "Y", preto, 18)
        cilindro("lente", (lado * 0.22, y + 0.075, 1.08), 0.072, 0.012, "Y", lente, 18)
        caixa("suporte_milha", (lado * 0.22 - 0.02, y - 0.02, 1.00), (lado * 0.22 + 0.02, y + 0.02, 1.02), preto, 0.0)
    for z in (0.62, 1.00):
        cilindro("travessa", (0, y, z), 0.032, 0.84, "X", cromo, 12)
    for x in (-0.13, 0.0, 0.13):
        cilindro("grade", (x, y, 0.81), 0.018, 0.38, "Z", cromo, 8)


def faixas_resgate_vaqueano():
    """Faixa quadriculada vermelha e branca de resgate, nos dois lados embaixo."""
    vermelho = material("quadriculado_vermelho", (0.72, 0.05, 0.04), 0.0, 0.4)
    branco = material("quadriculado_branco", (0.92, 0.92, 0.90), 0.0, 0.4)
    lado_q = 0.075
    for lado in (-1, 1):
        a, b = sorted((lado * 0.921, lado * 0.925))
        for y0, y1 in ((-2.40, -1.90), (-0.90, 1.00), (2.00, 2.36)):
            n = int((y1 - y0) / lado_q)
            for i in range(n):
                for k, z in enumerate((0.46, 0.46 + lado_q)):
                    cor = vermelho if (i + k) % 2 == 0 else branco
                    caixa("quadrado", (a, y0 + i * lado_q, z), (b, y0 + (i + 1) * lado_q, z + lado_q), cor, 0.0)


# --- Eisenhardt Löschtrog: caminhão de bombeiros -------------------------------

def holofotes_loschtrog():
    """Torre de iluminação de cena atrás, na esquerda: mastro e quatro holofotes."""
    vermelho = material("pintura", (0.68, 0.045, 0.035), 0.1, 0.30)
    aluminio = material("mastro_aluminio", (0.66, 0.67, 0.69), 0.85, 0.35)
    preto = material("holofote_preto", (0.035, 0.037, 0.040), 0.35, 0.45)
    lente = material("lente_holofote", (0.95, 0.95, 0.90), 0.2, 0.15, emissao=1.2)
    x, y = -0.75, -3.35
    caixa("base_mastro", (x - 0.14, y - 0.14, 2.44), (x + 0.14, y + 0.14, 2.56), vermelho, 0.015)
    cilindro("mastro", (x, y, 2.95), 0.055, 0.80, "Z", aluminio, 12)
    cilindro("mastro_fino", (x, y, 3.45), 0.040, 0.30, "Z", aluminio, 12)
    caixa("travessa_holofotes", (x - 0.42, y - 0.03, 3.58), (x + 0.42, y + 0.03, 3.62), preto, 0.006)
    for dx in (-0.32, -0.11, 0.11, 0.32):
        caixa("holofote", (x + dx - 0.085, y - 0.06, 3.62), (x + dx + 0.085, y + 0.08, 3.76), preto, 0.012)
        caixa("lente_holofote", (x + dx - 0.07, y + 0.08, 3.635), (x + dx + 0.07, y + 0.09, 3.745), lente, 0.0)


def desfile_loschtrog():
    """Kit de desfile: sino de bronze na frente, para-choque e frisos cromados."""
    cromo = material("desfile_cromo", (0.82, 0.83, 0.85), 1.0, 0.15)
    bronze = material("sino_bronze", (0.78, 0.55, 0.22), 0.95, 0.25)
    preto = material("desfile_preto", (0.035, 0.037, 0.040), 0.35, 0.45)
    caixa("capa_parachoque", (-1.23, 3.252, 0.50), (1.23, 3.262, 0.56), cromo, 0.0)
    caixa("capa_parachoque_b", (-1.23, 3.252, 0.88), (1.23, 3.262, 0.95), cromo, 0.0)
    caixa("suporte_sino", (0.92, 3.10, 0.96), (0.98, 3.30, 1.00), preto, 0.004)
    cilindro("haste_sino", (0.95, 3.28, 1.10), 0.012, 0.20, "Z", preto, 8)
    caixa("garfo_sino", (0.85, 3.27, 1.19), (1.05, 3.29, 1.21), preto, 0.0)
    cilindro("sino_boca", (0.95, 3.30, 1.00), 0.13, 0.04, "Z", bronze, 20)
    cilindro("sino", (0.95, 3.30, 1.07), 0.11, 0.12, "Z", bronze, 20)
    cilindro("sino_topo", (0.95, 3.30, 1.15), 0.07, 0.06, "Z", bronze, 16)
    for lado in (-1, 1):
        a, b = sorted((lado * 1.222, lado * 1.232))
        caixa("friso_corpo", (a, -3.70, 2.33), (b, 0.40, 2.36), cromo, 0.0)
        caixa("friso_cabine", (a - lado * 0.02, 0.60, 1.42), (b - lado * 0.02, 3.05, 1.45), cromo, 0.0)


# --- Tetsuyama Kame: guincho de plataforma -------------------------------------

def giroflex_kame():
    """Barra de giroflex âmbar sobre a cabine, de guincho."""
    preto = material("barra_preta", (0.035, 0.037, 0.040), 0.35, 0.45)
    ambar = material("lente_giroflex_ambar", (0.95, 0.50, 0.05), 0.1, 0.2, emissao=0.8)
    cromo = material("giroflex_cromo", (0.80, 0.80, 0.82), 1.0, 0.15)
    z = 2.30
    for x in (-0.55, 0.55):
        caixa("pe_giroflex", (x - 0.04, 2.00, z - 0.01), (x + 0.04, 2.10, z + 0.06), preto, 0.004)
    caixa("barra", (-0.70, 1.98, z + 0.06), (0.70, 2.14, z + 0.12), preto, 0.01)
    for x in (-0.48, -0.16, 0.16, 0.48):
        cilindro("cupula", (x, 2.06, z + 0.19), 0.07, 0.14, "Z", ambar, 16)
        cilindro("base_cupula", (x, 2.06, z + 0.13), 0.075, 0.02, "Z", cromo, 16)


def defletor_kame():
    _defletor_teto((0.90, 0.90, 0.88), 2.30, 1.08, 2.30, 0.92, 0.40)


# --- Tetsuyama Kabuto: cavalo mecânico cara-chata ------------------------------

def defletor_kabuto():
    """Defletor atrás das três luzes verdes do teto."""
    _defletor_teto((0.76, 0.40, 0.018), 2.42, 1.08, 2.92, 0.98, 0.66)


def dekotora_kabuto():
    """Kit dekotora, o caminhão japonês enfeitado: para-choque de proa, viseira
    e painéis laterais cromados, letreiro luminoso no teto e fileiras de luzes
    coloridas (que acendem com os faróis, pelos materiais lente_*)."""
    from comum import Malha, largura_texto, nova_img, pasta_temporaria, ret, salvar_png, tex_placa, texto
    cromo = material("deko_cromo", (0.82, 0.83, 0.85), 1.0, 0.13)
    preto = material("deko_preto", (0.035, 0.037, 0.040), 0.3, 0.45)
    cores = [material("lente_deko_" + nome, cor, 0.1, 0.2, emissao=0.9) for nome, cor in (
        ("vermelha", (0.85, 0.05, 0.04)), ("ambar", (0.95, 0.45, 0.04)), ("verde", (0.05, 0.70, 0.22)),
        ("azul", (0.06, 0.25, 0.90)), ("roxa", (0.50, 0.08, 0.80)))]

    # letreiro luminoso do teto, atrás das luzes verdes
    img = nova_img(256, 64, (0.96, 0.93, 0.84))
    ret(img, 0, 0, 256, 5, (0.72, 0.04, 0.03))
    ret(img, 0, 59, 256, 64, (0.72, 0.04, 0.03))
    texto(img, "KABUTO", (256 - largura_texto("KABUTO", 6, 2)) // 2, 11, 6, (0.72, 0.04, 0.03), 2)
    pasta = pasta_temporaria()
    luminoso = material("lente_deko_letreiro", (1, 1, 1), 0.0, 0.5, salvar_png("deko_letreiro", img, pasta), emissao=0.7)
    placa = material("deko_placa", (1, 1, 1), 0.2, 0.6, salvar_png("deko_placa", tex_placa("IHT-1989"), pasta))
    m = Malha("letreiros")
    caixa("caixa_letreiro", (-0.86, 2.06, 3.04), (0.86, 2.30, 3.46), cromo, 0.02)
    m.quad_frontal(-0.80, 0.80, 3.08, 3.42, 2.304, luminoso)
    for x in (-0.60, 0.60):
        caixa("pe_letreiro", (x - 0.04, 2.12, 2.88), (x + 0.04, 2.24, 3.06), cromo, 0.0)

    # viseira cromada sobre o para-brisa, com uma fileira de luzes
    solido_extrudado("viseira", [(2.62, 2.74), (3.10, 2.72), (3.13, 2.76), (3.13, 2.86), (2.62, 3.00)],
                     -1.11, 1.11, cromo, 0.02, segmentos=2)
    for i in range(9):
        cilindro("luz_viseira", (-0.96 + i * 0.24, 3.135, 2.81), 0.038, 0.025, "Y", cores[1 if i % 2 else 2], 12)

    # para-choque de proa, com duas fileiras de luzes e a placa
    solido_extrudado("proa", [(2.74, 0.26), (3.30, 0.26), (3.44, 0.36), (3.44, 0.74), (3.14, 0.95), (2.74, 0.95)],
                     -1.27, 1.27, cromo, 0.03, segmentos=2)
    for i in range(10):
        x = -1.08 + i * 0.24
        if abs(x) > 0.25:
            cilindro("luz_proa", (x, 3.445, 0.60), 0.060, 0.030, "Y", cores[0 if i % 2 else 1], 14)
        cilindro("luz_proa_baixa", (x, 3.445, 0.42), 0.034, 0.030, "Y", cores[3 if i % 2 else 4], 10)
    m.quad_frontal(-0.20, 0.20, 0.53, 0.66, 3.446, placa)

    for lado in (-1, 1):
        # painel entre os eixos, sobre as grades, com duas fileiras
        a, b = sorted((lado * 1.145, lado * 1.215))
        solido_extrudado("painel_lateral", [(-0.72, 0.36), (-0.60, 1.02), (0.80, 1.02), (0.86, 0.36)], a, b, cromo, 0.014)
        for i in range(7):
            y = -0.54 + i * 0.21
            cilindro("luz_painel", (lado * 1.222, y, 0.86), 0.046, 0.028, "X", cores[i % 5], 12)
            cilindro("luz_painel_baixa", (lado * 1.222, y, 0.50), 0.030, 0.028, "X", cores[1], 10)
        # fileira no alto da cabine
        for i in range(6):
            cilindro("luz_cabine", (lado * 1.105, 1.22 + i * 0.22, 2.78), 0.032, 0.030, "X", cores[4 if i % 2 else 0], 10)
    m.objeto()


# --- Norrvik Älg: cavalo mecânico ----------------------------------------------

def defletor_alg():
    _defletor_teto((0.58, 0.09, 0.08), 1.18, -0.82, 3.05, 1.08, 0.62)


def kit_campeonato_alg():
    """Kit do campeonato de caminhões: lábio sob o para-choque, saias entre os
    eixos, aba no teto e o número nas portas."""
    from comum import Malha
    preto = material("kit_preto", (0.035, 0.037, 0.040), 0.35, 0.45)
    branco = material("kit_branco", (0.92, 0.92, 0.90), 0.1, 0.4)
    caixa("labio", (-1.20, 3.50, 0.38), (1.20, 3.90, 0.47), preto, 0.01)
    for lado in (-1, 1):
        a, b = sorted((lado * 1.18, lado * 1.25))
        caixa("saia", (a, -1.05, 0.38), (b, 1.55, 0.92), preto, 0.01)
    caixa("aba_teto", (-1.10, -0.95, 3.18), (1.10, -0.55, 3.22), preto, 0.01)
    for x in (-0.80, 0.80):
        caixa("pe_aba", (x - 0.03, -0.80, 3.04), (x + 0.03, -0.70, 3.19), preto, 0.004)
    # Números nas portas: um círculo branco com 7.
    m = Malha("numeros")
    for lado in (-1, 1):
        x = lado * 1.226
        pts = []
        import math as _m
        for i in range(16):
            a = 2 * _m.pi * i / 16
            pts.append((x, 0.80 + 0.26 * _m.cos(a), 1.48 + 0.26 * _m.sin(a)))
        m.face(pts if lado > 0 else list(reversed(pts)), branco)
        sete = [(x, 0.66, 1.62), (x, 0.94, 1.62), (x, 0.94, 1.56), (x, 0.78, 1.30), (x, 0.70, 1.30), (x, 0.86, 1.56), (x, 0.66, 1.56)]
        # do lado esquerdo o 7 é espelhado na frente-trás para ser lido certo de fora
        # (o espelho já inverte a ordem dos pontos, e a face fica virada para -X)
        sete = [(p[0] + lado * 0.003, p[1] if lado > 0 else 1.60 - p[1], p[2]) for p in sete]
        m.face(sete, preto)
    m.objeto()


# --- Imbuia Peroba: caminhão médio -------------------------------------------

def defletor_peroba():
    """Defletor de fibra sobre a cabine: o ar passa por cima da carroceria."""
    fibra = material("pintura", (0.30, 0.50, 0.66), 0.25, 0.40)
    preto = material("suporte_defletor", (0.035, 0.037, 0.040), 0.35, 0.45)

    def afinar(co):
        if co.z > 2.70:
            co.x *= 1.0 - 0.10 * (co.z - 2.70) / 0.45
        return co

    solido_extrudado("defletor", [(1.48, 2.57), (1.30, 2.70), (0.55, 3.05), (0.08, 3.12),
                     (0.02, 3.06), (0.02, 2.57)], -0.98, 0.98, fibra, 0.03, segmentos=2, ajuste=afinar)
    for x in (-0.70, 0.70):
        caixa("pe_defletor", (x - 0.04, 0.10, 2.53), (x + 0.04, 1.30, 2.58), preto, 0.006)


def lona_peroba():
    """Lona esticada sobre a carroceria, amarrada nos ganchos das guardas."""
    lona = material("lona", (0.16, 0.30, 0.20), 0.0, 0.85)
    corda = material("corda", (0.75, 0.66, 0.42), 0.0, 0.9)

    def abaular(co):
        co.z += 0.10 * (1.0 - (co.x / 1.25) ** 2)
        return co

    solido_extrudado("lona", [(-4.08, 1.70), (-4.08, 1.86), (-0.15, 1.86), (-0.15, 1.70)],
                     -1.25, 1.25, lona, 0.04, segmentos=2, ajuste=abaular)
    for y in (-3.70, -3.05, -2.40, -1.75, -1.10, -0.45):
        for lado in (-1, 1):
            a, b = sorted((lado * 1.25, lado * 1.27))
            caixa("corda", (a, y - 0.012, 1.40), (b, y + 0.012, 1.88), corda, 0.0)
        caixa("corda_topo", (-1.24, y - 0.012, 1.955), (1.24, y + 0.012, 1.975), corda, 0.0)


# --- Imbuia Jatobá: basculante de obra ----------------------------------------
# A proteção da caçamba passa por cima da cabine: aqui não cabe defletor de teto.

def kit_pedreira_jatoba():
    """Kit de pedreira: quebra-mato de tubo com dois faróis, tela contra pedra,
    giroflex no teto e a bandeirola alta que avisa as máquinas grandes."""
    from comum import Malha, nova_img, pasta_temporaria, ret, salvar_png
    tubo = material("pedreira_tubo", (0.045, 0.047, 0.050), 0.5, 0.45)
    lente = material("lente_pedreira", (0.95, 0.88, 0.62), 0.1, 0.15, emissao=0.6)
    ambar = material("lente_pedreira_ambar", (0.95, 0.45, 0.05), 0.1, 0.2, emissao=0.8)
    cromo = material("pedreira_cromo", (0.80, 0.80, 0.82), 1.0, 0.18)
    laranja = material("bandeirola", (0.95, 0.22, 0.02), 0.0, 0.7)
    img = nova_img(64, 64, (0, 0, 0))
    img[..., 3] = 0.0
    for k in range(0, 64, 16):
        ret(img, k, 0, k + 3, 64, (0.10, 0.10, 0.11, 1))
        ret(img, 0, k, 64, k + 3, (0.10, 0.10, 0.11, 1))
    tela = material("tela_pedreira", (1, 1, 1), 0.5, 0.5, salvar_png("tela_pedreira", img, pasta_temporaria()), recorte=True, repetir=True)

    y = 3.74
    for lado in (-1, 1):
        cilindro("montante", (lado * 0.60, y, 1.22), 0.038, 1.04, "Z", tubo, 12)
        a, b = sorted((lado * 0.55, lado * 0.65))
        caixa("pe_quebra_mato", (a, 3.58, 0.74), (b, y + 0.03, 0.86), tubo, 0.006)
        # alça em volta do farol
        cilindro("montante_fora", (lado * 1.12, y, 1.21), 0.030, 0.44, "Z", tubo, 12)
        for z in (1.00, 1.42):
            cilindro("alca", (lado * 0.86, y, z), 0.030, 0.55, "X", tubo, 12)
    for z in (1.00, 1.35, 1.72):
        cilindro("travessa", (0, y, z), 0.036, 1.26, "X", tubo, 12)
    m = Malha("tela")
    q = [(-0.58, y, 1.02), (0.58, y, 1.02), (0.58, y, 1.34), (-0.58, y, 1.34)]
    uv = [(0, 0), (6, 0), (6, 1.7), (0, 1.7)]
    m.face(q[::-1], tela, uv[::-1])
    m.face(q, tela, uv)
    m.objeto()
    for x in (-0.32, 0.32):
        cilindro("caixa_farol", (x, y + 0.02, 1.84), 0.095, 0.12, "Y", tubo, 18)
        cilindro("aro_farol", (x, y + 0.082, 1.84), 0.095, 0.012, "Y", cromo, 18)
        cilindro("lente", (x, y + 0.090, 1.84), 0.080, 0.012, "Y", lente, 18)
    # giroflex na frente do teto, antes da proteção da caçamba
    cilindro("base_giroflex", (-0.72, 2.74, 2.875), 0.095, 0.04, "Z", tubo, 16)
    cilindro("giroflex", (-0.72, 2.74, 2.96), 0.080, 0.14, "Z", ambar, 16)
    # bandeirola no canto do para-choque
    cilindro("mola", (1.12, 3.54, 0.99), 0.022, 0.16, "Z", cromo, 8)
    cilindro("haste", (1.12, 3.54, 2.24), 0.009, 2.40, "Z", tubo, 6)
    b = Malha("bandeirola")
    t = [(1.12, 3.54, 3.42), (1.12, 3.08, 3.27), (1.12, 3.54, 3.12)]
    b.face(t, laranja)
    b.face(t[::-1], laranja)
    b.objeto()


def kit_estradeiro_jatoba():
    """Kit estradeiro, para quem leva a carga longe: lábio sob o para-choque e
    saias entre os eixos, com a faixa creme da cabine."""
    fibra = material("pintura", (0.72, 0.17, 0.022), 0.05, 0.45)
    creme = material("estradeiro_creme", (0.80, 0.74, 0.58), 0.05, 0.45)
    preto = material("estradeiro_preto", (0.035, 0.037, 0.040), 0.2, 0.55)
    ambar = material("lente_estradeiro_ambar", (0.95, 0.45, 0.05), 0.1, 0.2, emissao=0.8)
    solido_extrudado("labio", [(3.30, 0.36), (3.60, 0.36), (3.65, 0.41), (3.60, 0.585), (3.30, 0.585)],
                     -1.20, 1.20, creme, 0.014)
    for lado in (-1, 1):
        a, b = sorted((lado * 1.130, lado * 1.180))
        solido_extrudado("saia", [(-0.36, 0.44), (-0.46, 0.80), (-0.46, 1.08), (1.46, 1.08), (1.46, 0.44)], a, b, fibra, 0.014)
        a, b = sorted((lado * 1.170, lado * 1.185))
        caixa("faixa_saia", (a, -0.44, 0.86), (b, 1.44, 0.95), creme, 0.0)
        a, b = sorted((lado * 1.125, lado * 1.188))
        caixa("borda_saia", (a, -0.37, 0.38), (b, 1.47, 0.45), preto, 0.006)
        for i in range(5):
            cilindro("luz_saia", (lado * 1.188, -0.22 + i * 0.38, 0.62), 0.030, 0.022, "X", ambar, 12)


# --- Imbuia Angico: poliguindaste -----------------------------------------------

def defletor_angico():
    """Defletor baixo atrás das luzes do teto: livra a caçamba, não os braços."""
    _defletor_teto((0.70, 0.60, 0.42), 1.28, 0.44, 2.50, 0.90, 0.40)


def kit_servico_angico():
    """Kit de serviço: barra de giroflex, faróis de trabalho virados para a
    caçamba, cones, caixas de ferramentas e o para-choque zebrado."""
    from comum import Malha, pasta_temporaria, salvar_png
    import caminhao
    preto = material("servico_preto", (0.035, 0.037, 0.040), 0.35, 0.45)
    ambar = material("lente_servico_ambar", (0.95, 0.50, 0.05), 0.1, 0.2, emissao=0.8)
    branca = material("lente_servico", (0.92, 0.93, 0.90), 0.1, 0.15, emissao=0.6)
    cromo = material("servico_cromo", (0.80, 0.80, 0.82), 1.0, 0.18)
    chapa = material("servico_aluminio", (0.50, 0.51, 0.53), 0.8, 0.38)
    cone = material("cone_laranja", (0.95, 0.20, 0.02), 0.0, 0.6)
    branco = material("cone_branco", (0.90, 0.90, 0.88), 0.0, 0.5)
    zebra = material("servico_zebrado", (1, 1, 1), 0.1, 0.5,
                     salvar_png("servico_zebrado", caminhao.tex_zebrado((0.04, 0.04, 0.04), (0.85, 0.58, 0.04)), pasta_temporaria()))
    # barra de giroflex no teto
    z, y = 2.50, 0.95
    for x in (-0.55, 0.55):
        caixa("pe_giroflex", (x - 0.04, y - 0.05, z - 0.01), (x + 0.04, y + 0.05, z + 0.06), preto, 0.004)
    caixa("barra", (-0.72, y - 0.08, z + 0.06), (0.72, y + 0.08, z + 0.11), preto, 0.01)
    for x in (-0.60, -0.36, 0.36, 0.60):
        cilindro("base_cupula", (x, y, z + 0.12), 0.080, 0.02, "Z", cromo, 14)
        cilindro("cupula", (x, y, z + 0.18), 0.072, 0.12, "Z", ambar, 14)
    caixa("letreiro_apagado", (-0.22, y - 0.05, z + 0.11), (0.22, y + 0.05, z + 0.21), ambar, 0.01)
    # faróis de trabalho na grade de proteção, virados para trás
    for x in (-0.36, 0.20):
        caixa("pe_trabalho", (x - 0.02, 0.26, 2.32), (x + 0.02, 0.30, 2.40), preto, 0.0)
        caixa("caixa_trabalho", (x - 0.11, 0.245, 2.38), (x + 0.11, 0.315, 2.52), preto, 0.008)
        caixa("lente_trabalho", (x - 0.095, 0.238, 2.395), (x + 0.095, 0.247, 2.505), branca, 0.0)
    # pilha de cones atrás da cabine, do lado do motorista
    caixa("berco_cones", (-1.145, 0.12, 1.10), (-0.915, 0.34, 1.13), preto, 0.0)
    for i in range(3):
        b = 1.13 + 0.10 * i
        caixa("pe_cone", (-1.14, 0.125, b), (-0.92, 0.335, b + 0.025), cone, 0.0)
        bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.085, radius2=0.018, depth=0.42, location=(-1.03, 0.23, b + 0.235))
        bpy.context.object.data.materials.append(cone)
        bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.062, radius2=0.045, depth=0.09, location=(-1.03, 0.23, b + 0.255))
        bpy.context.object.data.materials.append(branco)
    # caixas de ferramentas atrás das rodas, com fecho
    for lado in (-1, 1):
        a, b = sorted((lado * 0.74, lado * 1.12))
        caixa("caixa_ferramentas", (a, -3.28, 0.52), (b, -2.46, 0.98), chapa, 0.015)
        a, b = sorted((lado * 1.115, lado * 1.135))
        caixa("porta_ferramentas", (a, -3.22, 0.57), (b, -2.52, 0.93), chapa, 0.008)
        a, b = sorted((lado * 1.13, lado * 1.15))
        caixa("fecho", (a, -2.91, 0.72), (b, -2.83, 0.78), preto, 0.0)
    m = Malha("zebrado")
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.78, s * 1.13))
        m.quad_frontal(x0, x1, 0.555, 0.745, 3.404, zebra, espelhar_uv=(s < 0))
    m.objeto()


# --- Hongxing Huashan: sedã popular --------------------------------------------

def kit_rali_huashan():
    """Barra com quatro faróis de longo alcance no teto e o número 83 nas portas."""
    from comum import Malha, largura_texto, nova_img, pasta_temporaria, salvar_png, texto
    preto = material("barra_rali", (0.03, 0.033, 0.036), 0.3, 0.45)
    lente = material("lente_rali", (0.95, 0.88, 0.62), 0.1, 0.15, emissao=0.6)
    for x in (-0.55, 0.55):
        caixa("pe_barra", (x - 0.03, 0.02, 1.44), (x + 0.03, 0.12, 1.52), preto, 0.005)
    cilindro("barra", (0, 0.07, 1.53), 0.02, 1.26, "X", preto, 8)
    for x in (-0.45, -0.15, 0.15, 0.45):
        cilindro("caixa_farol", (x, 0.12, 1.565), 0.075, 0.09, "Y", preto, 16)
        cilindro("lente", (x, 0.166, 1.565), 0.062, 0.01, "Y", lente, 16)
    n = 64
    img = nova_img(n, n, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.hypot(xx - 31.5, yy - 31.5)
    img[d < 31] = (0.96, 0.96, 0.94, 1)
    img[(d > 28) & (d < 31)] = (0.05, 0.05, 0.05, 1)
    x = (n - largura_texto("83", 4, 2)) // 2
    texto(img, "83", x, 18, 4, (0.03, 0.03, 0.03), 2)
    numero = material("numero_83", (1, 1, 1), 0.1, 0.5,
                      salvar_png("huashan_numero", img, pasta_temporaria()), recorte=True)
    m = Malha("numeros_rali")
    _decal_lateral(m, numero, 0.02, 0.28, 0.50, 0.76, 0.835)
    m.objeto()


def bagageiro_huashan():
    """Bagageiro cromado nas calhas, com caixa de papelão, galão e um fardo de lona."""
    cromo = material("bagageiro_cromado", (0.80, 0.80, 0.82), 1.0, 0.18)
    papelao = material("papelao", (0.62, 0.47, 0.30), 0.0, 0.9)
    galao = material("galao_vermelho", (0.70, 0.07, 0.04), 0.1, 0.5)
    lona = material("lona_azul", (0.10, 0.28, 0.62), 0.0, 0.8)
    corda = material("corda", (0.75, 0.70, 0.55), 0.0, 0.9)
    bico = material("bico_preto", (0.03, 0.03, 0.03), 0.0, 0.7)
    for x in (-0.66, 0.66):
        for y in (-0.88, 0.02):
            caixa("pe", (x - 0.025, y - 0.03, 1.42), (x + 0.025, y + 0.03, 1.50), cromo, 0.005)
        cilindro("trilho", (x * 0.95, -0.43, 1.50), 0.015, 1.04, "Y", cromo, 8)
    for y in (-0.88, -0.43, 0.02):
        cilindro("travessa", (0, y, 1.50), 0.013, 1.26, "X", cromo, 8)
    caixa("caixa", (-0.52, -0.84, 1.515), (0.02, -0.30, 1.75), papelao, 0.01)
    caixa("fita_caixa", (-0.53, -0.58, 1.515), (0.03, -0.56, 1.755), corda, 0.0)
    caixa("galao", (0.14, -0.80, 1.515), (0.40, -0.52, 1.80), galao, 0.03)
    caixa("alca_galao", (0.20, -0.70, 1.80), (0.34, -0.62, 1.83), galao, 0.01)
    cilindro("bico_galao", (0.36, -0.58, 1.83), 0.02, 0.05, "Z", bico, 8)
    cilindro("fardo", (0.0, -0.12, 1.60), 0.09, 0.95, "X", lona, 12)
    for x in (-0.30, 0.30):
        cilindro("amarra", (x, -0.12, 1.60), 0.093, 0.03, "X", corda, 12)


# --- Hongxing Kunlun: jipe 4x4 -------------------------------------------------

def quebra_mato_kunlun():
    """Quebra-mato tubular preto na frente, com o guincho no para-choque."""
    aco = material("quebra_mato_aco", (0.04, 0.04, 0.045), 0.45, 0.5)
    vermelho = material("gancho_guincho", (0.70, 0.07, 0.04), 0.2, 0.45)
    cabo = material("cabo_aco", (0.45, 0.46, 0.47), 0.8, 0.4)
    for x in (-0.84, -0.42, 0.42, 0.84):
        cilindro("vertical", (x, 2.16, 0.775), 0.025, 0.47, "Z", aco, 8)
        caixa("pe", (x - 0.03, 2.05, 0.44), (x + 0.03, 2.16, 0.51), aco, 0.005)
    for z in (0.76, 1.00):
        cilindro("horizontal", (0, 2.16, z), 0.025, 1.73, "X", aco, 8)
    cilindro("tambor", (0, 2.04, 0.61), 0.075, 0.42, "X", aco, 12)
    caixa("motor_guincho", (0.22, 1.98, 0.55), (0.36, 2.10, 0.68), aco, 0.01)
    cilindro("enrolado", (0, 2.04, 0.61), 0.065, 0.30, "X", cabo, 12)
    caixa("cabo", (-0.01, 2.10, 0.58), (0.01, 2.18, 0.60), cabo, 0.0)
    caixa("gancho", (-0.03, 2.17, 0.54), (0.03, 2.22, 0.62), vermelho, 0.01)


def expedicao_kunlun():
    """Snorkel na coluna direita, dois galões atrás e uma pá presa no capô."""
    preto = material("snorkel_preto", (0.03, 0.03, 0.032), 0.1, 0.6)
    galao = material("galao_verde", (0.17, 0.20, 0.10), 0.1, 0.6)
    aco = material("suporte_aco", (0.05, 0.05, 0.05), 0.4, 0.55)
    madeira = material("cabo_madeira", (0.45, 0.30, 0.15), 0.0, 0.8)
    lamina = material("lamina_pa", (0.30, 0.31, 0.30), 0.7, 0.45)
    cilindro("entrada", (0.90, 0.84, 1.00), 0.05, 0.20, "X", preto, 10)
    cilindro("tubo", (0.98, 0.80, 1.40), 0.05, 0.82, "Z", preto, 10)
    caixa("cabeca", (0.92, 0.68, 1.79), (1.04, 0.92, 1.89), preto, 0.03)
    for z in (1.20, 1.60):
        caixa("presilha", (0.86, 0.77, z), (0.99, 0.83, z + 0.03), aco, 0.004)
    for x0 in (0.10, 0.38):
        caixa("galao", (x0, -2.10, 0.80), (x0 + 0.24, -1.96, 1.18), galao, 0.02)
        caixa("alca", (x0 + 0.05, -2.08, 1.18), (x0 + 0.19, -1.98, 1.21), galao, 0.005)
        caixa("tampa", (x0 + 0.17, -2.07, 1.18), (x0 + 0.22, -2.02, 1.22), aco, 0.003)
    caixa("suporte_galoes", (0.08, -2.12, 0.78), (0.64, -1.94, 0.81), aco, 0.004)
    caixa("cinta_galoes", (0.08, -2.115, 1.02), (0.64, -2.105, 1.05), aco, 0.0)
    cilindro("cabo_pa", (-0.48, 1.12, 1.085), 0.018, 0.80, "Y", madeira, 8)
    caixa("lamina", (-0.58, 1.50, 1.065), (-0.38, 1.76, 1.09), lamina, 0.01)
    for y in (0.85, 1.35):
        caixa("presilha_pa", (-0.52, y - 0.02, 1.06), (-0.44, y + 0.02, 1.11), aco, 0.003)


# --- Hongxing Taishan: limusine oficial ----------------------------------------

def bandeirinhas_taishan():
    """Duas bandeirinhas vermelhas com a estrela, em mastros cromados nos para-lamas."""
    from comum import Malha, nova_img, pasta_temporaria, salvar_png
    from gerar_hongxing_huashan import DOURADO, estrela
    cromo = material("mastro_cromado", (0.80, 0.80, 0.82), 1.0, 0.15)
    img = nova_img(48, 32, (0.75, 0.05, 0.04))
    estrela(img, 10, 9, 6, DOURADO)
    bandeira = material("bandeira_estrela", (1, 1, 1), 0.0, 0.6,
                        salvar_png("taishan_bandeira", img, pasta_temporaria()))
    m = Malha("bandeiras")
    for lado in (1, -1):
        x = lado * 0.78
        caixa("base_mastro", (x - 0.025, 2.28, 0.86), (x + 0.025, 2.33, 0.89), cromo, 0.005)
        cilindro("mastro", (x, 2.305, 1.06), 0.006, 0.36, "Z", cromo, 6)
        cilindro("ponta", (x, 2.305, 1.245), 0.012, 0.02, "Z", cromo, 6)
        y0, y1, z0, z1 = 2.10, 2.30, 1.08, 1.21
        # dos dois lados da bandeira; a estrela fica junto do mastro
        m.face([(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], bandeira,
               [(0, 0), (1, 0), (1, 1), (0, 1)])
        m.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], bandeira,
               [(1, 0), (0, 0), (0, 1), (1, 1)])
    m.objeto()


def alto_falantes_taishan():
    """Dois alto-falantes de comitiva no teto e o giroflex vermelho entre eles."""
    cromo = material("alto_falante_cromado", (0.80, 0.80, 0.82), 1.0, 0.18)
    preto = material("suporte_preto", (0.03, 0.03, 0.035), 0.3, 0.5)
    vermelho = material("lente_giroflex", (0.85, 0.04, 0.03), 0.1, 0.15, emissao=1.2)
    caixa("base", (-0.50, -0.10, 1.515), (0.50, 0.10, 1.54), preto, 0.01)
    for x in (-0.36, 0.36):
        caixa("pe", (x - 0.04, -0.04, 1.54), (x + 0.04, 0.04, 1.60), preto, 0.005)
        cilindro("corneta", (x, 0.04, 1.65), 0.07, 0.26, "Y", cromo, 14)
        cilindro("boca", (x, 0.18, 1.65), 0.11, 0.03, "Y", cromo, 14)
        cilindro("fundo", (x, -0.10, 1.65), 0.05, 0.05, "Y", preto, 10)
    cilindro("giroflex", (0, -0.02, 1.60), 0.07, 0.12, "Z", vermelho, 12)
    cilindro("tampa_giroflex", (0, -0.02, 1.67), 0.075, 0.02, "Z", cromo, 12)


# --- Morikawa Kitsune: hatch esportivo -----------------------------------------

def aba_teto_kitsune():
    """Aba no fim do teto, sobre o vidro traseiro deitado, na cor do carro."""
    pintura = material("pintura", (0.72, 0.05, 0.04), 0.35, 0.32)

    def baixar_pontas(co):
        ponta = max(0, (abs(co.x) - 0.50) / 0.12)
        co.z -= 0.015 * ponta
        return co

    solido_extrudado("aba", [(-0.76, 1.272), (-0.80, 1.300), (-1.06, 1.312), (-1.08, 1.290), (-0.90, 1.262)],
                     -0.62, 0.62, pintura, 0.008, ajuste=baixar_pontas)


def kit_pista_kitsune():
    """Splitter, gancho de reboque vermelho e a faixa MORIKAWA no alto do para-brisa."""
    from comum import Malha, largura_texto, nova_img, pasta_temporaria, salvar_png, texto
    preto = material("splitter", (0.03, 0.03, 0.035), 0.05, 0.6)
    vermelho = material("gancho_reboque", (0.80, 0.08, 0.04), 0.2, 0.45)
    solido_extrudado("splitter", [(2.00, 0.235), (2.20, 0.235), (2.21, 0.25), (2.00, 0.255)],
                     -0.80, 0.80, preto, 0.004)
    caixa("gancho_base", (0.52, 2.12, 0.30), (0.60, 2.17, 0.33), vermelho, 0.005)
    caixa("gancho", (0.54, 2.16, 0.27), (0.58, 2.20, 0.36), vermelho, 0.008)
    w, h = 256, 32
    img = nova_img(w, h, (0.95, 0.95, 0.93))
    x = (w - largura_texto("MORIKAWA", 4, 2)) // 2
    texto(img, "MORIKAWA", x, 2, 4, (0.70, 0.05, 0.04), 2)
    faixa = material("faixa_parabrisa", (1, 1, 1), 0.1, 0.5, salvar_png("kitsune_parabrisa", img, pasta_temporaria()))
    m = Malha("faixa_parabrisa")

    def p(t, x):                     # plano do para-brisa, de (0.55, 0.80) a (-0.10, 1.28)
        return (x, 0.55 - 0.65 * t + 0.012, 0.80 + 0.48 * t + 0.010)
    m.face([p(0.85, 0.58), p(0.85, -0.58), p(0.97, -0.56), p(0.97, 0.56)], faixa,
           [(0, 0), (1, 0), (1, 1), (0, 1)])
    m.objeto()


# --- Morikawa Ookami: sedã de rali ---------------------------------------------

def kit_rali_ookami():
    """Painel de quatro faróis de rali na ponta do capô e tomada de ar no teto."""
    preto = material("painel_rali", (0.03, 0.03, 0.035), 0.3, 0.45)
    lente = material("lente_rali", (0.95, 0.90, 0.70), 0.1, 0.15, emissao=0.6)
    pintura = material("pintura", (0.06, 0.12, 0.38), 0.4, 0.3)
    solido_extrudado("painel", [(1.96, 0.70), (2.10, 0.69), (2.12, 0.84), (2.04, 0.85)],
                     -0.58, 0.58, preto, 0.012)
    for x in (-0.42, -0.14, 0.14, 0.42):
        cilindro("aro", (x, 2.115, 0.77), 0.064, 0.02, "Y", preto, 16)
        cilindro("lente", (x, 2.126, 0.77), 0.054, 0.01, "Y", lente, 16)
    solido_extrudado("tomada_teto", [(-0.35, 1.355), (0.02, 1.355), (0.04, 1.40), (-0.30, 1.375)],
                     -0.16, 0.16, pintura, 0.01)
    caixa("boca_teto", (-0.13, 0.036, 1.36), (0.13, 0.046, 1.395), preto, 0.003)


def pintura_equipe_ookami():
    """Faixas brancas e vermelhas nas laterais, o número 5 nas portas e MORIKAWA no para-brisa."""
    from comum import Malha, largura_texto, nova_img, pasta_temporaria, ret, salvar_png, texto
    pasta = pasta_temporaria()
    faixas = nova_img(8, 32, (0.95, 0.95, 0.93))
    ret(faixas, 0, 0, 8, 7, (0.80, 0.06, 0.04))
    faixa = material("faixas_equipe", (1, 1, 1), 0.1, 0.45, salvar_png("ookami_faixas", faixas, pasta))
    n = 64
    img = nova_img(n, n, (0, 0, 0))
    img[..., 3] = 0.0
    yy, xx = np.mgrid[0:n, 0:n]
    img[(np.abs(xx - 31.5) < 26) & (np.abs(yy - 31.5) < 30)] = (0.96, 0.96, 0.94, 1)
    x = (n - largura_texto("5", 6)) // 2
    texto(img, "5", x, 11, 6, (0.80, 0.06, 0.04))
    numero = material("numero_5", (1, 1, 1), 0.1, 0.5, salvar_png("ookami_numero", img, pasta), recorte=True)
    w, h = 256, 32
    banner = nova_img(w, h, (0.95, 0.95, 0.93))
    x = (w - largura_texto("MORIKAWA", 4, 2)) // 2
    texto(banner, "MORIKAWA", x, 2, 4, (0.06, 0.12, 0.38), 2)
    faixa_pb = material("faixa_parabrisa", (1, 1, 1), 0.1, 0.5, salvar_png("ookami_parabrisa", banner, pasta))
    m = Malha("pintura_equipe")
    for y0, y1 in ((-2.10, -1.70), (-0.80, 0.84), (1.74, 2.08)):     # entre as caixas de roda
        _decal_lateral(m, faixa, y0, y1, 0.40, 0.50, 0.856)
    _decal_lateral(m, numero, -0.10, 0.30, 0.52, 0.74, 0.857)

    def p(t, x):                     # plano do para-brisa, de (0.52, 0.82) a (-0.02, 1.36)
        return (x, 0.52 - 0.54 * t + 0.012, 0.82 + 0.54 * t + 0.010)
    m.face([p(0.85, 0.60), p(0.85, -0.60), p(0.97, -0.58), p(0.97, 0.58)], faixa_pb,
           [(0, 0), (1, 0), (1, 1), (0, 1)])
    m.objeto()


# --- Morikawa Taka: cupê de motor central --------------------------------------

def teto_t_taka():
    """Teto T: dois painéis de vidro fumê no teto, com a barra no meio."""
    from comum import Malha
    fume = material("vidro_fume", (0.02, 0.025, 0.03), 0.7, 0.05)
    moldura = material("moldura_teto", (0.03, 0.03, 0.035), 0.2, 0.5)
    m = Malha("teto_t")
    z = 1.193
    for x0, x1 in ((-0.52, -0.07), (0.07, 0.52)):
        m.face([(x0, -0.82, z), (x1, -0.82, z), (x1, -0.28, z), (x0, -0.28, z)], moldura)
        m.face([(x0 + 0.03, -0.79, z + 0.002), (x1 - 0.03, -0.79, z + 0.002),
                (x1 - 0.03, -0.31, z + 0.002), (x0 + 0.03, -0.31, z + 0.002)], fume)
    m.objeto()


def asa_pista_taka():
    """Asa alta preta na tampa do motor, em dois pés, com placas laterais."""
    preto = material("asa_pista_grafite", (0.035, 0.040, 0.045), 0.25, 0.36)
    for x in (-0.52, 0.52):
        solido_extrudado("pe", [(-1.58, 0.91), (-1.70, 0.91), (-1.80, 1.10), (-1.72, 1.10)],
                         x - 0.025, x + 0.025, preto, 0.006)
    solido_extrudado("asa", [(-1.66, 1.10), (-1.68, 1.125), (-1.92, 1.14), (-1.95, 1.115), (-1.80, 1.09)],
                     -0.80, 0.80, preto, 0.008)
    for x in (-0.81, 0.81):
        caixa("placa", (x - 0.008, -1.96, 1.05), (x + 0.008, -1.64, 1.16), preto, 0.004)


DESTINO.mkdir(parents=True, exist_ok=True)
# --- Imbuia Ingá: caminhão-pipa -------------------------------------------------

def kit_estradeiro_inga():
    """Kit estradeiro: lábio sob o para-choque, saias entre a cabine e os eixos
    de trás e a aba que fecha o vão entre a cabine e o tanque."""
    fibra = material("pintura", (0.84, 0.85, 0.82), 0.08, 0.40)
    azul = material("estradeiro_azul", (0.07, 0.20, 0.46), 0.05, 0.40)
    preto = material("estradeiro_preto", (0.035, 0.037, 0.040), 0.2, 0.55)
    solido_extrudado("labio", [(3.12, 0.40), (3.36, 0.40), (3.42, 0.44), (3.40, 0.505), (3.12, 0.505)],
                     -1.12, 1.12, azul, 0.012)
    for lado in (-1, 1):
        a, b = sorted((lado * 1.10, lado * 1.15))
        solido_extrudado("saia", [(-0.92, 0.42), (-0.98, 0.80), (-0.98, 1.08), (-0.02, 1.08), (-0.02, 0.42)], a, b, fibra, 0.012)
        a, b = sorted((lado * 1.145, lado * 1.16))
        caixa("faixa_saia", (a, -0.95, 0.88), (b, -0.05, 0.95), azul, 0.0)
        a, b = sorted((lado * 1.095, lado * 1.162))
        caixa("borda_saia", (a, -0.97, 0.36), (b, -0.01, 0.43), preto, 0.006)
        # aba vertical atrás da cabine, até a altura do tanque
        a, b = sorted((lado * 1.02, lado * 1.07))
        solido_extrudado("aba", [(0.02, 1.10), (-0.22, 1.30), (-0.30, 1.60), (-0.30, 2.40), (-0.18, 2.52), (0.02, 2.52)], a, b, fibra, 0.012)


def canhao_inga():
    """Canhão d'água na frente do tanque, com a plataforma e o guarda-corpo do
    operador e o cano que desce até a bomba."""
    tubo = material("canhao_galvanizado", (0.62, 0.63, 0.64), 0.8, 0.35)
    vermelho = material("canhao_vermelho", (0.62, 0.05, 0.04), 0.1, 0.4)
    preto = material("canhao_preto", (0.035, 0.037, 0.040), 0.3, 0.5)
    z = 2.66
    caixa("plataforma", (-0.42, -0.70, z), (0.42, -0.20, z + 0.04), preto, 0.004)
    for x in (-0.38, 0.38):
        cilindro("pe_plataforma", (x, -0.45, z - 0.05), 0.02, 0.12, "Z", preto, 8)
    cilindro("coluna", (0, -0.38, z + 0.20), 0.07, 0.36, "Z", tubo, 16)
    cilindro("giro", (0, -0.38, z + 0.40), 0.10, 0.06, "Z", vermelho, 18)
    cilindro("corpo", (0, -0.20, z + 0.48), 0.07, 0.40, "Y", tubo, 16)
    cilindro("bocal", (0, 0.06, z + 0.48), 0.05, 0.14, "Y", vermelho, 16)
    cilindro("ponta", (0, 0.15, z + 0.48), 0.065, 0.04, "Y", tubo, 16)
    for x in (-0.12, 0.12):
        cilindro("manopla", (x, -0.40, z + 0.48), 0.018, 0.16, "X", preto, 8)
    for lado in (-1, 1):
        cilindro("guarda_corpo", (lado * 0.42, -0.45, z + 0.40), 0.018, 0.80, "Z", tubo, 8)
    cilindro("travessa_guarda", (0, -0.70, z + 0.78), 0.018, 0.84, "X", tubo, 8)
    for y in (-0.70, -0.20):
        cilindro("travessa_lado", (0, y, z + 0.42), 0.016, 0.84, "X", tubo, 8)
    # o cano de recalque sobe pela frente do tanque, do lado direito
    cilindro("cano", (0.62, -0.30, 1.70), 0.045, 1.98, "Z", tubo, 12)
    cilindro("curva", (0.31, -0.30, z + 0.02), 0.045, 0.62, "X", tubo, 12)


# --- Tetsuyama Raichō: baú refrigerado pequeno ---------------------------------

def saias_raicho():
    """Saias de fibra entre as rodas, por fora dos protetores, com a faixa azul."""
    fibra = material("pintura", (0.58, 0.74, 0.86), 0.08, 0.40)
    azul = material("saias_azul", (0.06, 0.24, 0.52), 0.05, 0.40)
    preto = material("saias_preto", (0.035, 0.037, 0.040), 0.2, 0.55)
    for lado in (-1, 1):
        a, b = sorted((lado * 0.99, lado * 1.03))
        solido_extrudado("saia", [(-0.96, 0.38), (-1.00, 0.62), (-1.00, 0.86), (1.03, 0.86), (1.03, 0.62), (1.00, 0.38)], a, b, fibra, 0.012)
        a, b = sorted((lado * 1.025, lado * 1.036))
        caixa("faixa_saia", (a, -0.94, 0.70), (b, 0.98, 0.75), azul, 0.0)
        a, b = sorted((lado * 0.985, lado * 1.038))
        caixa("borda_saia", (a, -0.98, 0.33), (b, 1.02, 0.39), preto, 0.005)


def quebra_mato_raicho():
    """Quebra-mato de tubo preto na frente da cabine, com dois faróis de milha."""
    tubo = material("quebra_mato_preto", (0.035, 0.037, 0.040), 0.4, 0.4)
    lente = material("lente_quebra_mato", (0.95, 0.85, 0.55), 0.1, 0.15, emissao=0.6)
    cromo = material("quebra_mato_cromo", (0.80, 0.80, 0.82), 1.0, 0.18)
    y = 2.32
    for lado in (-1, 1):
        cilindro("montante", (lado * 0.36, y, 0.86), 0.030, 0.84, "Z", tubo, 12)
        a, b = sorted((lado * 0.32, lado * 0.40))
        caixa("pe_quebra_mato", (a, 2.16, 0.46), (b, y + 0.02, 0.54), tubo, 0.006)
        cilindro("alca", (lado * 0.57, y, 0.72), 0.026, 0.42, "X", tubo, 12)
        cilindro("alca", (lado * 0.57, y, 1.12), 0.026, 0.42, "X", tubo, 12)
        cilindro("montante_fora", (lado * 0.78, y, 0.92), 0.024, 0.42, "Z", tubo, 12)
        cilindro("caixa_milha", (lado * 0.20, y + 0.02, 1.22), 0.075, 0.10, "Y", tubo, 18)
        cilindro("aro_milha", (lado * 0.20, y + 0.075, 1.22), 0.075, 0.012, "Y", cromo, 18)
        cilindro("lente_milha", (lado * 0.20, y + 0.082, 1.22), 0.064, 0.010, "Y", lente, 18)
    for z in (0.72, 1.12):
        cilindro("travessa", (0, y, z), 0.030, 0.72, "X", tubo, 12)
    cilindro("barra_milha", (0, y + 0.01, 1.22), 0.022, 0.62, "X", tubo, 10)


# --- Harlan Caribou: baú refrigerado médio --------------------------------------

def saias_caribou():
    """Saias sob o baú, entre a cabine e o eixo de trás, com o filete vermelho:
    o defletor de teto ficaria na frente da máquina de frio."""
    branco = material("saias_branco", (0.80, 0.81, 0.80), 0.05, 0.40)
    vermelho = material("saias_vermelho", (0.50, 0.06, 0.04), 0.05, 0.40)
    preto = material("saias_preto", (0.035, 0.037, 0.040), 0.2, 0.55)
    for lado in (-1, 1):
        a, b = sorted((lado * 1.29, lado * 1.33))
        solido_extrudado("saia", [(-2.62, 0.42), (-2.66, 0.70), (-2.66, 1.10), (-0.24, 1.10), (-0.24, 0.42)], a, b, branco, 0.012)
        a, b = sorted((lado * 1.325, lado * 1.336))
        caixa("filete_saia", (a, -2.62, 0.92), (b, -0.28, 0.97), vermelho, 0.0)
        a, b = sorted((lado * 1.285, lado * 1.338))
        caixa("borda_saia", (a, -2.64, 0.36), (b, -0.22, 0.43), preto, 0.005)


def kit_comboio_caribou():
    """Kit comboio: quebra-mato cromado, luzes âmbar no para-choque e uma
    régua de luzes sobre a pala."""
    cromo = material("comboio_cromo", (0.82, 0.83, 0.85), 1.0, 0.15)
    ambar = material("lente_comboio_ambar", (0.95, 0.45, 0.05), 0.1, 0.2, emissao=0.8)
    preto = material("comboio_preto", (0.035, 0.037, 0.040), 0.35, 0.45)
    y = 3.56
    for lado in (-1, 1):
        cilindro("montante", (lado * 0.44, y, 1.18), 0.035, 0.80, "Z", cromo, 12)
        cilindro("montante_fora", (lado * 1.14, y, 1.22), 0.030, 0.56, "Z", cromo, 12)
        a, b = sorted((lado * 0.40, lado * 0.48))
        caixa("pe_quebra_mato", (a, 3.36, 0.62), (b, y + 0.02, 0.76), preto, 0.006)
        for z in (0.96, 1.50):
            cilindro("alca", (lado * 0.79, y, z), 0.028, 0.70, "X", cromo, 12)
    for z in (0.96, 1.26, 1.58):
        cilindro("travessa", (0, y, z), 0.032, 0.88, "X", cromo, 12)
    for x in (-0.95, -0.75, 0.75, 0.95):
        cilindro("luz_parachoque", (x, 3.385, 0.66), 0.035, 0.02, "Y", ambar, 14)
    caixa("regua", (-0.80, 1.26, 2.74), (0.80, 1.36, 2.80), preto, 0.006)
    for i in range(7):
        x = -0.66 + i * 0.22
        cilindro("luz_regua", (x, 1.37, 2.77), 0.032, 0.02, "Y", ambar, 12)


for nome, construir in (("vetra_sabia_aba_de_teto", aba_sabia),
                        ("montana_tropeiro_spoiler", spoiler_tropeiro),
                        ("kaizen_hayate_asa_gt", asa_hayate),
                        ("vetra_sabia_ponte_rali", ponte_sabia),
                        ("montana_tropeiro_asa_turismo", asa_turismo_tropeiro),
                        ("kaizen_hayate_cauda_integrada", cauda_hayate),
                        ("vetra_carcara_aba_alongada", aba_carcara),
                        ("vetra_carcara_asa_de_pista", asa_pista_carcara),
                        ("vetra_seriema_rack_milha", rack_seriema),
                        ("vetra_seriema_capota_maritima", capota_seriema),
                        ("montana_boiadeiro_santantonio", santantonio_boiadeiro),
                        ("montana_boiadeiro_capota_alta", capota_boiadeiro),
                        ("montana_capataz_giroflex_policia", giroflex_capataz),
                        ("montana_capataz_luminoso_taxi", luminoso_taxi_capataz),
                        ("kaizen_arashi_hardtop", hardtop_arashi),
                        ("kaizen_arashi_ducktail", ducktail_arashi),
                        ("kaizen_kumo_bagageiro", bagageiro_kumo),
                        ("kaizen_kumo_entregas", entregas_kumo),
                        ("lucienne_brise_teto_lona", teto_lona_brise),
                        ("lucienne_brise_bagageiro", bagageiro_brise),
                        ("lucienne_velours_teto_solar", teto_solar_velours),
                        ("lucienne_velours_aba", aba_velours),
                        ("lucienne_escapade_bicicletas", bicicletas_escapade),
                        ("lucienne_escapade_caixa_teto", caixa_teto_escapade),
                        ("steiner_granit_asa_campeonato", asa_campeonato_granit),
                        ("steiner_granit_kit_corrida", kit_corrida_granit),
                        ("steiner_marmor_teto_vinil", teto_vinil_marmor),
                        ("steiner_marmor_kit_esportivo", kit_esportivo_marmor),
                        ("steiner_basalt_aba_teto", aba_teto_basalt),
                        ("steiner_basalt_kit_aerodinamico", kit_aerodinamico_basalt),
                        ("halvorsen_rattler_faixas", faixas_rattler),
                        ("halvorsen_rattler_kit_arrancada", kit_arrancada_rattler),
                        ("halvorsen_kingsnake_estepe_continental", estepe_continental_kingsnake),
                        ("halvorsen_kingsnake_chifres", chifres_kingsnake),
                        ("halvorsen_sidewinder_asa_alta", asa_alta_sidewinder),
                        ("halvorsen_sidewinder_faixas_laterais", faixas_laterais_sidewinder),
                        ("castellani_torre_numero_corrida", numero_corrida_torre),
                        ("castellani_torre_bagageiro", bagageiro_torre),
                        ("castellani_bastione_asa_v", asa_v_bastione),
                        ("castellani_bastione_paralamas", paralamas_bastione),
                        ("castellani_rocca_asa_baixa", asa_baixa_rocca),
                        ("castellani_rocca_kit_competicao", kit_competicao_rocca),
                        ("brava_jaguatirica_faixas_gt", faixas_gt_jaguatirica),
                        ("brava_jaguatirica_kit_esporte", kit_esporte_jaguatirica),
                        ("brava_onca_persiana", persiana_onca),
                        ("brava_onca_kit_turbo", kit_turbo_onca),
                        ("brava_maracaja_capota", capota_maracaja),
                        ("brava_maracaja_prancha", prancha_maracaja),
                        ("bridger_mesa_guincho", guincho_mesa),
                        ("bridger_mesa_rack_milha", rack_milha_mesa),
                        ("ricci_grillo_tampa_aberta", tampa_aberta_grillo),
                        ("ricci_grillo_bagageiro", bagageiro_grillo),
                        ("ashcombe_wren_capota", capota_wren),
                        ("ashcombe_wren_kit_corrida", kit_corrida_wren),
                        ("vernay_izoard_teto_solar", teto_solar_izoard),
                        ("vernay_izoard_adesivos_rali", adesivos_rali_izoard),
                        ("imbuia_peroba_defletor_teto", defletor_peroba),
                        ("imbuia_peroba_lona", lona_peroba),
                        ("imbuia_jatoba_kit_pedreira", kit_pedreira_jatoba),
                        ("imbuia_jatoba_kit_estradeiro", kit_estradeiro_jatoba),
                        ("imbuia_angico_defletor_teto", defletor_angico),
                        ("imbuia_angico_kit_servico", kit_servico_angico),
                        ("harlan_coyote_defletor_teto", defletor_coyote),
                        ("harlan_coyote_toldo", toldo_coyote),
                        ("harlan_grizzly_defletor_teto", defletor_grizzly),
                        ("harlan_grizzly_kit_comboio", kit_comboio_grizzly),
                        ("eisenhardt_amboss_defletor_teto", defletor_amboss),
                        ("eisenhardt_amboss_saias", saias_amboss),
                        ("imbuia_inga_kit_estradeiro", kit_estradeiro_inga),
                        ("imbuia_inga_canhao", canhao_inga),
                        ("tetsuyama_raicho_saias", saias_raicho),
                        ("tetsuyama_raicho_quebra_mato", quebra_mato_raicho),
                        ("harlan_caribou_saias", saias_caribou),
                        ("harlan_caribou_kit_comboio", kit_comboio_caribou),
                        ("montana_vaqueano_quebra_mato", quebra_mato_vaqueano),
                        ("montana_vaqueano_faixas_resgate", faixas_resgate_vaqueano),
                        ("eisenhardt_loschtrog_holofotes", holofotes_loschtrog),
                        ("eisenhardt_loschtrog_desfile", desfile_loschtrog),
                        ("tetsuyama_kame_giroflex", giroflex_kame),
                        ("tetsuyama_kame_defletor_teto", defletor_kame),
                        ("tetsuyama_kabuto_defletor_teto", defletor_kabuto),
                        ("tetsuyama_kabuto_dekotora", dekotora_kabuto),
                        ("norrvik_alg_defletor_teto", defletor_alg),
                        ("norrvik_alg_kit_campeonato", kit_campeonato_alg),
                        ("hongxing_huashan_kit_rali", kit_rali_huashan),
                        ("hongxing_huashan_bagageiro", bagageiro_huashan),
                        ("hongxing_kunlun_quebra_mato", quebra_mato_kunlun),
                        ("hongxing_kunlun_expedicao", expedicao_kunlun),
                        ("hongxing_taishan_bandeirinhas", bandeirinhas_taishan),
                        ("hongxing_taishan_alto_falantes", alto_falantes_taishan),
                        ("morikawa_kitsune_aba_teto", aba_teto_kitsune),
                        ("morikawa_kitsune_kit_pista", kit_pista_kitsune),
                        ("morikawa_ookami_kit_rali", kit_rali_ookami),
                        ("morikawa_ookami_pintura_equipe", pintura_equipe_ookami),
                        ("morikawa_taka_teto_t", teto_t_taka),
                        ("morikawa_taka_asa_pista", asa_pista_taka)):
    if not pedida(nome):
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    bpy.ops.export_scene.gltf(filepath=str(DESTINO / (nome + ".glb")), export_format="GLB")
