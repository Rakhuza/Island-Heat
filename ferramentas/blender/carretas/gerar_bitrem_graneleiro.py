"""Gera o bitrem graneleiro Araponga: duas carretas de dois eixos, mais curtas e
mais altas que o graneleiro simples, com as peças dele (gerar_graneleiro.py).

Tábuas verdes com faixas e fueiros creme, o contrário do graneleiro. O nome só
se lê inteiro com as duas engatadas, um pedaço em cada uma:
  à esquerda, da frente para trás    ARA | PONGA
  à direita, de trás para a frente   ARAPO | NGA
Na da frente, atrás da caixa, o chassi desce e leva a quinta roda, entre os dois
eixos: é nela que a de trás engata (bitrem.py tem o que é comum aos bitrens).

O jogo mexe nos mesmos objetos do graneleiro (lona, lona_enrolada, carga, pes,
lanternas, roda_<eixo><e|d>), e em boca_1: cada carreta tem uma boca.

    python3 ferramentas/blender/carretas/gerar_bitrem_graneleiro.py

Saída: assets/modelos/carretas/bitrem_graneleiro_<dianteira|traseira>.glb e as
colisões em veiculos/dados/carretas/.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerar_graneleiro as g  # noqa: E402
import carreta  # noqa: E402
from araponga import CREME, VERDE  # noqa: E402
from bitrem import EIXOS_D, EIXOS_T, Y_QUADRO, Y_RODA, Y_VIGA, Y_VIGA_BAIXA, Z_BAIXO, Z_FIM_D, Z_PES, Z_PESCOCO, chassi_dianteiro, colisao_dianteira, tex_longo  # noqa: E402
from carreta import bl, caixa_corpo, cilindro_corpo  # noqa: E402
from comum import Malha, material, pasta_temporaria, salvar_png, unir  # noqa: E402

import bpy  # noqa: E402

Z_F = -0.55
MEDIDAS = dict(Z_F=Z_F, Y_BORDA=2.25, TABUAS=9)
DIANTEIRA = dict(MEDIDAS, Z_T=4.85, VAOS=4, MORROS=(0.8, 3.5))
TRASEIRA = dict(MEDIDAS, Z_T=6.45, VAOS=5, MORROS=(1.2, 4.7))
BOCA_D, BOCA_T = 3.0, 2.95


def materiais(placa, frase=None):
    M = g.materiais(tabua=VERDE, faixa=CREME, letras=CREME, frase=frase, placa=placa)
    M["fueiro"] = material("fueiro_creme", tuple(c * 0.92 for c in CREME), 0.05, 0.50)
    M["longo"] = material("veiculo_longo", (1, 1, 1), 0.0, 0.5, salvar_png("bitrem_longo", tex_longo(), pasta_temporaria()))
    return M


def nome(M, det, ordem):
    """Uma letra por vão, nas cinco tábuas do meio. `ordem` é a lista, da frente
    para trás, do índice de cada letra à esquerda e à direita (None = vazio)."""
    ys = g.alturas_tabuas(g.Y_PISO + 0.03, g.Y_BORDA)[2:7]
    for lado, letras in ((-1, ordem[0]), (1, ordem[1])):
        for i, k in enumerate(letras):
            if k is not None:
                g.letra(M, det, lado, k, (g.FUEIROS[i] + g.FUEIROS[i + 1]) / 2, ys)


def emblema_lateral(M, det):
    """O pássaro no primeiro vão da carreta da frente, dos dois lados."""
    ys = g.alturas_tabuas(g.Y_PISO + 0.03, g.Y_BORDA)[2:7]
    z, y = (g.FUEIROS[0] + g.FUEIROS[1]) / 2, (ys[0][0] + ys[-1][1]) / 2
    r, x = 0.47, g.X_TABUA[1] + 0.003
    for lado in (1, -1):
        # Por tábua, como as letras, para as frestas aparecerem.
        for y0, y1 in ys:
            ya, yb = max(y0, y - r), min(y1, y + r)
            if yb <= ya:
                continue
            va, vb = (ya - y + r) / (2 * r), (yb - y + r) / (2 * r)
            # Olhando para a frente da carreta nos dois lados.
            za, zb = z + r, z - r
            pts = [(lado * x, ya, za), (lado * x, ya, zb), (lado * x, yb, zb), (lado * x, yb, za)]
            uv = [(0, va), (1, va), (1, vb), (0, vb)]
            det.face([bl(*p) for p in (pts if lado == 1 else pts[::-1])], M["emblema"], uv if lado == 1 else uv[::-1])


def caixa(M, det, portas):
    """O que as duas têm igual: assoalho, tábuas, lona, arcos e grãos."""
    partes = g.assoalho(M) + g.caixa_de_tabuas(M, det, portas=portas, reforco=False) + g.arcos(M)
    partes += carreta.pino_rei(M, Z_F + 0.06)
    a, b = bl(-0.30, 1.00, Z_F - 0.012), bl(0.30, 1.60, Z_F - 0.012)
    det.quad_frontal(a[0], b[0], a[2], b[2], a[1], M["emblema"])
    return partes


def terminar(M, det, partes, eixos):
    partes.append(det.objeto())
    unir("carroceria", partes)
    g.lona(M)
    g.lona_enrolada(M)
    g.graos(M)
    carreta.pes_de_apoio(M, Z_PES, y_topo=Y_QUADRO + 0.02)
    carreta.rodas(M, eixos, Y_RODA)
    g.colisao_da_caixa()


def dianteira():
    g.medir(**DIANTEIRA)
    M = materiais("IHG-1987")
    det = Malha("detalhes")
    partes = caixa(M, det, portas=False) + chassi_dianteiro(M, det, Z_F + 0.05, z_caixa=g.Z_T)
    emblema_lateral(M, det)
    nome(M, det, ((None, 0, 1, 2), (None, 7, 6, 5)))
    partes += g.boca(M, 1, BOCA_D)
    partes += g.cozinha(M, 3.75, 4.85) + g.tanque_de_ar(M, 2.95) + g.estepe(M, 4.15, -1)
    partes += carreta.eixos(M, EIXOS_D, Y_RODA, Y_VIGA_BAIXA)
    partes += carreta.para_lamas(M, EIXOS_D, Y_RODA)
    partes += carreta.traseira(M, det, Z_FIM_D, -0.10, parabarro=(-0.36, 0.20))
    partes += g.frase_e_placa(M, det, Z_FIM_D, frase=False)
    partes += g.luzes(M)
    # As tomadas de ar e de luz para a carreta de trás.
    for x, m in ((-0.30, "vermelho"), (-0.18, "barril"), (0.22, "aco")):
        partes.append(cilindro_corpo("tomada_tras", (x, 0.16, g.Z_T + 0.02), 0.028, 0.05, "Z", M[m], 10))
    terminar(M, det, partes, EIXOS_D)
    colisao_dianteira(g.Z_T)


def traseira():
    g.medir(**TRASEIRA)
    M = materiais("IHG-1988", g.tex_frase("QUEM MANDA E A DA FRENTE", (11,)))
    det = Malha("detalhes")
    z_t = g.Z_T
    partes = caixa(M, det, portas=True)
    partes += carreta.longarinas(M, Z_F + 0.05, z_t - 0.10, Y_QUADRO, 0.0, Y_VIGA, z_pescoco=Z_PESCOCO, z_baixo=Z_BAIXO)
    nome(M, det, ((3, 4, 5, 6, 7), (4, 3, 2, 1, 0)))
    partes += g.boca(M, 1, BOCA_T)
    partes += g.ferramentas(M, 2.40, 3.40) + g.tanque_de_ar(M, 3.45, 1)
    partes += carreta.eixos(M, EIXOS_T, Y_RODA, Y_VIGA)
    partes += carreta.para_lamas(M, EIXOS_T, Y_RODA)
    partes += carreta.traseira(M, det, z_t, Y_QUADRO, parabarro=(-0.24, 0.17))
    partes += g.frase_e_placa(M, det, z_t)
    partes += g.luzes(M)
    # VEÍCULO LONGO, na porta da esquerda.
    partes.append(caixa_corpo("chapa_longo", (-1.13, 0.47, z_t - 0.044), (-0.53, 0.82, z_t - 0.030), M["aco"], 0.004))
    a, b = bl(-1.12, 0.48, z_t - 0.027), bl(-0.54, 0.81, z_t - 0.027)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["longo"])
    terminar(M, det, partes, EIXOS_T)
    carreta.colisao("chassi", (-0.52, Y_VIGA, Z_BAIXO), (0.52, Y_QUADRO, z_t - 0.1))


if __name__ == "__main__":
    for parte in (dianteira, traseira):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        carreta.COLISAO.clear()
        parte()
        carreta.exportar("bitrem_graneleiro_" + parte.__name__)
