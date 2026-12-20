"""Gera o bitrem tanque Portomar: duas carretas de dois eixos com as peças do
tanque simples (gerar_tanque.py), mais curtas e com o oval mais alto.

Pintado como um cargueiro: azul-marinho em cima, zarcão embaixo e a linha-d'água
branca. O nome só se lê inteiro com as duas engatadas, e cada lado parte no mesmo
lugar:
  à esquerda, da frente para trás    PORTO | MAR
  à direita, de trás para a frente   PORTO | MAR
Na da frente, atrás do tanque, o chassi desce e leva a quinta roda, entre os dois
eixos (bitrem.py tem o que é comum aos bitrens).

O jogo mexe nos mesmos objetos do tanque (pes, lanternas, roda_<eixo><e|d>), e
em tampa_1 e tampa_2: cada carreta tem duas bocas.

    python3 ferramentas/blender/carretas/gerar_bitrem_tanque.py

Saída: assets/modelos/carretas/bitrem_tanque_<dianteira|traseira>.glb e as
colisões em veiculos/dados/carretas/.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerar_tanque as t  # noqa: E402
import carreta  # noqa: E402
from bitrem import EIXOS_D, EIXOS_T, Y_QUADRO, Y_RODA, Y_VIGA, Y_VIGA_BAIXA, Z_BAIXO, Z_FIM_D, Z_PES, Z_PESCOCO, chassi_dianteiro, colisao_dianteira, tex_longo  # noqa: E402
from carreta import bl, caixa_corpo, cilindro_corpo, srgb  # noqa: E402
from comum import Malha, material, pasta_temporaria, salvar_png, tex_letreiro, til, unir  # noqa: E402
from portomar import BRANCO  # noqa: E402

import bpy  # noqa: E402

CASCO = (0.026, 0.062, 0.130)       # o marinho do casco, mais vivo que o do chassi
MEDIDAS = dict(Z_F=-0.55, B=1.0, EXP=2.6, Y_MEIO=1.15, Y_LINHA=0.74, COMPARTIMENTOS=2, CHAPAS=4, ALTURA_CORRIMAO=0.50)
DIANTEIRA = dict(MEDIDAS, Z_T=4.95, VAOS_PASSARELA=4, VAOS_CORRIMAO=4)
TRASEIRA = dict(MEDIDAS, Z_T=6.45, VAOS_PASSARELA=5, VAOS_CORRIMAO=5)
Y_NOME, ALTURA_NOME = 0.95, 0.84
FRASE = "DOIS CASCOS E UM CAPITAO"


def materiais(placa):
    pasta = pasta_temporaria()
    png = lambda n, im: salvar_png("bitrem_tanque_" + n, im, pasta)
    M = t.materiais(placa)
    M["casco_claro"] = material("casco_marinho", (1, 1, 1), 0.10, 0.38, png("casco", t.tex_casco(CASCO, 4, 0.06)))
    M["anel"] = material("anel_marinho", tuple(c * 1.25 for c in CASCO), 0.15, 0.40)
    M["linha"] = M["branco"]
    M["proporcao"] = {}
    for parte in ("PORTO", "MAR"):
        img, M["proporcao"][parte] = carreta.tex_nome(parte, BRANCO, estencil=True)
        M[parte] = material("letreiro_" + parte.lower(), (1, 1, 1), 0.05, 0.45, png(parte.lower(), img), recorte=True)
    frase = tex_letreiro(FRASE, 8, srgb(BRANCO))
    til(frase, FRASE.index("TAO") + 1, 8, (*srgb(BRANCO), 1.0))
    M["frase"] = material("frase", (1, 1, 1), 0.0, 0.55, png("frase", frase), recorte=True)
    M["longo"] = material("veiculo_longo", (1, 1, 1), 0.0, 0.5, png("longo", tex_longo()))
    return M


def pintura(M, nomes, z_ancora, z_fogo):
    """A linha-d'água, o pedaço do nome em cada lado (`nomes`: {lado: (texto,
    meio em Z)}), a âncora do lado do MAR e o losango."""
    p = Malha("pintura_casco")
    for lado, (texto, zc) in nomes.items():
        t.no_casco(p, lado, t.Z0 + 0.04, t.Z1 - 0.04, t.Y_LINHA, t.Y_LINHA + 0.075, M["linha"])
        comp = ALTURA_NOME * M["proporcao"][texto]
        t.no_casco(p, lado, zc - comp / 2, zc + comp / 2, Y_NOME, Y_NOME + ALTURA_NOME, M[texto])
        if texto == "MAR":
            t.no_casco(p, lado, z_ancora - 0.42, z_ancora + 0.42, Y_NOME, Y_NOME + 0.84, M["ancora"])
        t.no_casco(p, lado, z_fogo - 0.20, z_fogo + 0.20, 1.17, 1.57, M["fogo"])
    t.na_calota(p, -1, 0.0, 1.18, 0.55, M["ancora"])
    t.na_calota(p, 1, 0.12, 1.20, 0.50, M["ancora"])
    return p


def terminar(M, det, partes, eixos):
    partes.append(det.objeto())
    unir("carroceria", partes)
    carreta.pes_de_apoio(M, Z_PES, y_topo=0.02)
    carreta.rodas(M, eixos, Y_RODA)
    t.colisao_do_tanque()


def dianteira():
    t.medir(**DIANTEIRA)
    M = materiais("IHT-1987")
    det = Malha("detalhes")
    partes = chassi_dianteiro(M, det, t.Z_F + 0.15) + carreta.pino_rei(M, t.Z_F + 0.16) + t.travessas(M, t.Z_T, 5)
    partes += t.casco(M) + t.aneis(M)
    partes.append(pintura(M, {-1: ("PORTO", 2.45), 1: ("MAR", 3.15)}, 0.95, 0.12).objeto(angulo_suave=48))
    partes += t.em_cima(M)
    partes += t.bercos(M, (0.55, 2.35, 3.55, 4.55))
    partes += t.tubos_de_mangote(M, 1.2, 4.9, (2.45, 4.45))
    partes += t.descarga(M, 3.95, ("vermelho_liso", "amarelo"))
    partes += t.barra_lateral(M, 1, 2.60, 3.80) + t.barra_lateral(M, -1, 2.60, 3.70)
    partes += t.ferramentas(M, 3.95) + t.estepe(M, 3.25)
    partes += carreta.eixos(M, EIXOS_D, Y_RODA, Y_VIGA_BAIXA)
    partes += carreta.para_lamas(M, EIXOS_D, Y_RODA)
    partes += carreta.traseira(M, det, Z_FIM_D, -0.10, parabarro=(-0.36, 0.20))
    # A placa, embaixo da travessa de trás do chassi.
    partes.append(caixa_corpo("suporte_placa", (-0.21, -0.395, Z_FIM_D - 0.105), (0.21, -0.225, Z_FIM_D - 0.085), M["chassi"], 0.004))
    a, b = bl(-0.20, -0.38, Z_FIM_D - 0.081), bl(0.20, -0.245, Z_FIM_D - 0.081)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["placa"])
    partes += t.luzes(M, (0.5, 2.1))
    # As tomadas de ar e de luz para a carreta de trás, no fim do chassi alto.
    partes.append(caixa_corpo("suporte_tomadas_tras", (-0.36, Y_QUADRO - 0.14, 4.92), (0.36, Y_QUADRO + 0.05, 4.95), M["chassi_pintado"], 0.006))
    for x, m in ((-0.24, "vermelho"), (-0.10, "azul"), (0.22, "aco")):
        partes.append(cilindro_corpo("tomada_tras", (x, 0.02, 4.97), 0.028, 0.05, "Z", M[m], 10))
    terminar(M, det, partes, EIXOS_D)
    colisao_dianteira(t.Z_T)


def traseira():
    t.medir(**TRASEIRA)
    M = materiais("IHT-1988")
    det = Malha("detalhes")
    z_t = t.Z_T
    partes = carreta.longarinas(M, t.Z_F + 0.15, z_t - 0.10, Y_QUADRO, 0.0, Y_VIGA, z_pescoco=Z_PESCOCO, z_baixo=Z_BAIXO)
    partes += carreta.pino_rei(M, t.Z_F + 0.16) + t.travessas(M, z_t, 7)
    partes += t.casco(M) + t.aneis(M)
    partes.append(pintura(M, {-1: ("MAR", 1.35), 1: ("PORTO", 2.55)}, 3.65, 5.55).objeto(angulo_suave=48))
    partes += t.em_cima(M)
    partes += t.bercos(M, (0.55, 2.35, 4.0, 5.65))
    partes += t.tubos_de_mangote(M, 1.2, 5.9, (2.45, 3.75, 5.05))
    partes += t.descarga(M, 2.65, ("verde", "azul"))
    partes += t.ferramentas(M, 2.35) + t.extintores(M, (3.45, 3.72))
    partes += carreta.eixos(M, EIXOS_T, Y_RODA, Y_VIGA)
    partes += carreta.para_lamas(M, EIXOS_T, Y_RODA)
    partes += carreta.traseira(M, det, z_t, Y_QUADRO - 0.02, parabarro=(-0.24, 0.17))
    partes += t.travessa_de_tras(M, det, z_t)
    # A frase na travessa, e a placa VEÍCULO LONGO em cima dela.
    a, b = bl(-0.50, Y_QUADRO - 0.08, z_t - 0.027), bl(0.58, Y_QUADRO + 0.03, z_t - 0.027)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["frase"])
    partes.append(caixa_corpo("chapa_longo", (-0.50, 0.125, z_t - 0.075), (0.08, 0.465, z_t - 0.055), M["aco_escuro"], 0.004))
    a, b = bl(-0.49, 0.135, z_t - 0.051), bl(0.07, 0.455, z_t - 0.051)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["longo"])
    partes.append(caixa_corpo("haste_longo", (-0.24, 0.05, z_t - 0.095), (-0.18, 0.30, z_t - 0.072), M["aco"]))
    partes += t.luzes(M, (0.5, 2.1, 5.3))
    terminar(M, det, partes, EIXOS_T)
    carreta.colisao("chassi", (-0.52, Y_VIGA, Z_BAIXO), (0.52, Y_QUADRO, z_t - 0.1))


if __name__ == "__main__":
    for parte in (dianteira, traseira):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        carreta.COLISAO.clear()
        parte()
        carreta.exportar("bitrem_tanque_" + parte.__name__)
