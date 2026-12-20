"""Gera o bitrem florestal Araponga: duas carretas de dois eixos com as peças da
florestal simples (gerar_florestal.py), mais curtas e um pouco mais altas.

Fueiros creme e, embaixo das toras, tábuas verdes com letras creme: o contrário
da florestal, como no bitrem graneleiro. O nome só se lê inteiro com as duas
engatadas, um pedaço em cada uma:
  à esquerda, da frente para trás    ARA | PONGA
  à direita, de trás para a frente   ARAPO | NGA
Na da frente, atrás das toras, o chassi desce e leva a quinta roda, entre os dois
eixos (bitrem.py tem o que é comum aos bitrens).

O jogo mexe nos mesmos objetos da florestal (pes, lanternas, roda_<eixo><e|d>,
feixe_1 … e cinta_1 …): cada carreta tem duas baias e quatro feixes, 1 e 2 na
camada de baixo, da frente para trás, e 3 e 4 na de cima.

    python3 ferramentas/blender/carretas/gerar_bitrem_florestal.py

Saída: assets/modelos/carretas/bitrem_florestal_<dianteira|traseira>.glb e as
colisões em veiculos/dados/carretas/.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerar_florestal as f  # noqa: E402
import carreta  # noqa: E402
from araponga import CREME, VERDE, sombra  # noqa: E402
from bitrem import EIXOS_D, EIXOS_T, Y_QUADRO, Y_RODA, Y_VIGA, Y_VIGA_BAIXA, Z_BAIXO, Z_FIM_D, Z_PES, Z_PESCOCO, chassi_dianteiro, colisao_dianteira, tex_longo  # noqa: E402
from carreta import bl, caixa_corpo, cilindro_corpo  # noqa: E402
from comum import Malha, largura_texto, material, np, pasta_temporaria, salvar_png, texto, unir  # noqa: E402

import bpy  # noqa: E402

MEDIDAS = dict(Z_F=-0.55, Z0=-0.28, BAIAS=2, ALTURA_BAIXO=1.08, ALTURA_CIMA=2.14, Y_FUEIRO=2.54)
# As mesas deixam um vão por letra; as cintas descem no meio de um deles.
DIANTEIRA = dict(MEDIDAS, Z_T=4.90, MESAS=[0.35, 1.65, 2.90, 4.20], CINTAS=[1.00, 3.55])
TRASEIRA = dict(MEDIDAS, Z_T=6.45, MESAS=[0.10, 1.30, 2.50, 3.70, 4.90, 6.10], CINTAS=[1.90, 4.30])
Y_TABUA = (0.245, 0.945)            # a tábua do nome, rente aos fueiros
X_TABUA = (1.150, 1.186)
LETRA = 0.66
FRASE = "UMA PUXA A OUTRA"


def tex_frase():
    e = 4
    img = np.zeros((11 * e, largura_texto(FRASE, e) + 2 * e, 4), dtype=np.float32)
    texto(img, FRASE, e, 3 * e, e, sombra(CREME))
    return img


def materiais(placa):
    pasta = pasta_temporaria()
    png = lambda n, im: salvar_png("bitrem_florestal_" + n, im, pasta)
    M = f.materiais(placa, mesa=tuple(c * 0.92 for c in CREME), letras=CREME, frase=tex_frase())
    M["tabua_nome"] = material("tabua_verde", (1, 1, 1), 0.0, 0.6, png("tabua", f.tex_tabua_nome(VERDE, CREME, sombra(tuple(c * 0.6 for c in VERDE)))))
    M["longo"] = material("veiculo_longo", (1, 1, 1), 0.0, 0.5, png("longo", tex_longo()))
    return M


def quadro_lateral(det, lado, zc, yc, meio, m, u0=0.0, u1=1.0):
    """Um adesivo quadrado na tábua, lido de fora."""
    x = lado * (X_TABUA[1] + 0.004)
    a, b = zc + lado * meio, zc - lado * meio
    q = [(x, yc - meio, a), (x, yc - meio, b), (x, yc + meio, b), (x, yc + meio, a)]
    det.face([bl(*p) for p in q], m, [(u0, 0), (u1, 0), (u1, 1), (u0, 1)])


def tabuas(M, det, ordem, passaro=None):
    """A tábua de cada lado e as letras, uma por vão. `ordem`: {lado: índices na
    palavra ARAPONGA, da frente para trás}. `passaro`: o Z do emblema."""
    partes = []
    za, zb = f.Z_F + 0.13, f.Z_T - 0.09
    (y0, y1), yc = Y_TABUA, sum(Y_TABUA) / 2
    for lado, letras in ordem.items():
        a, b = sorted((lado * X_TABUA[0], lado * X_TABUA[1]))
        partes.append(caixa_corpo("tabua_base", (a, y0, za), (b, y1, zb), M["pintura"], 0.005))
        x = lado * (X_TABUA[1] + 0.002)
        q = [(x, y0 + 0.008, zb), (x, y0 + 0.008, za), (x, y1 - 0.008, za), (x, y1 - 0.008, zb)]
        n = (zb - za) / 4.2
        det.face([bl(*p) for p in (q if lado == 1 else [q[1], q[0], q[3], q[2]])], M["tabua_nome"], [(0, 0), (n, 0), (n, 1), (0, 1)])
        for k, zc in zip(letras, [(p + q) / 2 for p, q in zip(f.MESAS, f.MESAS[1:])]):
            quadro_lateral(det, lado, zc, yc, LETRA / 2, M["letreiro"], k / 8, (k + 1) / 8)
        if passaro is not None:
            x = lado * (X_TABUA[1] + 0.004)
            r = 0.30
            # Olhando para a frente da carreta nos dois lados.
            pts = [(x, yc - r, passaro + r), (x, yc - r, passaro - r), (x, yc + r, passaro - r), (x, yc + r, passaro + r)]
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
            det.face([bl(*p) for p in (pts if lado == 1 else pts[::-1])], M["emblema"], uv if lado == 1 else uv[::-1])
    return partes


def terminar(M, det, partes, eixos, semente):
    partes.append(det.objeto())
    unir("carroceria", partes)
    f.carga(M, semente)
    carreta.pes_de_apoio(M, Z_PES, y_topo=0.02)
    carreta.rodas(M, eixos, Y_RODA)
    f.colisao_da_carga()


def dianteira():
    f.medir(**DIANTEIRA)
    M = materiais("IHF-1987")
    det = Malha("detalhes")
    partes = chassi_dianteiro(M, det, f.Z_F + 0.05) + carreta.pino_rei(M, f.Z_F + 0.06)
    for z in (-0.25, 0.95, 2.10, 3.30, 4.45):   # nenhuma em cima da quinta roda
        partes.append(caixa_corpo("travessa", (-0.42, Y_QUADRO - 0.13, z - 0.035), (0.42, Y_QUADRO - 0.012, z + 0.035), M["chassi_pintado"]))
    partes += f.mesas(M) + f.painel_da_frente(M, det) + f.catracas(M)
    partes += tabuas(M, det, {-1: (0, 1, 2), 1: (7, 6, 5)}, passaro=-0.06)
    partes += f.caixa_de_correntes(M, 2.50, 3.10) + f.tanques_de_ar(M, (2.95, 3.80)) + f.estepe(M, 4.10)
    partes += carreta.eixos(M, EIXOS_D, Y_RODA, Y_VIGA_BAIXA)
    partes += carreta.para_lamas(M, EIXOS_D, Y_RODA)
    partes += carreta.traseira(M, det, Z_FIM_D, -0.10, parabarro=(-0.36, 0.20))
    # A placa, embaixo da travessa de trás do chassi.
    partes.append(caixa_corpo("suporte_placa", (-0.21, -0.395, Z_FIM_D - 0.105), (0.21, -0.225, Z_FIM_D - 0.085), M["chassi"], 0.004))
    a, b = bl(-0.20, -0.38, Z_FIM_D - 0.081), bl(0.20, -0.245, Z_FIM_D - 0.081)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["placa"])
    partes += f.luzes_laterais(M, f.MESAS[1:3]) + f.tomadas(M)
    # As tomadas de ar e de luz para a carreta de trás, no fim do chassi alto.
    partes.append(caixa_corpo("suporte_tomadas_tras", (-0.36, Y_QUADRO - 0.14, 4.92), (0.36, Y_QUADRO + 0.05, 4.95), M["chassi_pintado"], 0.006))
    for x, m in ((-0.24, "vermelho"), (-0.10, "amarelo"), (0.22, "aco")):
        partes.append(cilindro_corpo("tomada_tras", (x, 0.02, 4.97), 0.028, 0.05, "Z", M[m], 10))
    terminar(M, det, partes, EIXOS_D, 10)
    colisao_dianteira(f.Z_T)


def traseira():
    f.medir(**TRASEIRA)
    M = materiais("IHF-1988")
    det = Malha("detalhes")
    z_t = f.Z_T
    partes = carreta.longarinas(M, f.Z_F + 0.05, z_t - 0.10, Y_QUADRO, 0.0, Y_VIGA, z_pescoco=Z_PESCOCO, z_baixo=Z_BAIXO)
    partes += carreta.pino_rei(M, f.Z_F + 0.06) + f.travessas(M, 6)
    partes += f.mesas(M) + f.painel_da_frente(M, det) + f.catracas(M)
    partes += tabuas(M, det, {-1: (3, 4, 5, 6, 7), 1: (4, 3, 2, 1, 0)})
    partes += f.caixa_de_correntes(M, 2.50, 3.10) + f.tanques_de_ar(M, (2.95,)) + f.estepe(M, 3.05)
    partes += carreta.eixos(M, EIXOS_T, Y_RODA, Y_VIGA)
    partes += carreta.para_lamas(M, EIXOS_T, Y_RODA)
    partes += carreta.traseira(M, det, z_t, Y_QUADRO)
    partes += f.travessa_de_tras(M, det)
    # VEÍCULO LONGO, em pé na travessa, atrás das toras.
    partes.append(caixa_corpo("chapa_longo", (-1.08, 0.13, z_t - 0.012), (-0.48, 0.46, z_t + 0.004), M["aco_escuro"], 0.004))
    a, b = bl(-1.07, 0.14, z_t + 0.008), bl(-0.49, 0.45, z_t + 0.008)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["longo"])
    for x in (-0.98, -0.58):
        partes.append(caixa_corpo("haste_longo", (x - 0.025, 0.02, z_t - 0.06), (x + 0.025, 0.30, z_t - 0.010), M["aco_escuro"]))
    partes += f.luzes_laterais(M, (1.30, 3.70, 6.10)) + f.tomadas(M)
    terminar(M, det, partes, EIXOS_T, 20)
    carreta.colisao("chassi", (-0.52, Y_VIGA, Z_BAIXO), (0.52, Y_QUADRO, z_t - 0.1))


if __name__ == "__main__":
    for parte in (dianteira, traseira):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        carreta.COLISAO.clear()
        parte()
        carreta.exportar("bitrem_florestal_" + parte.__name__)
