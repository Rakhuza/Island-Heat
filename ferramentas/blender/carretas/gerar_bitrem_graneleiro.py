"""Gera o bitrem graneleiro Araponga: duas carretas de dois eixos, mais curtas e
mais altas que o graneleiro simples, com as peças dele (gerar_graneleiro.py).

Tábuas verdes com faixas e fueiros creme, o contrário do graneleiro. O nome só
se lê inteiro com as duas engatadas, um pedaço em cada uma:
  à esquerda, da frente para trás    ARA | PONGA
  à direita, de trás para a frente   ARAPO | NGA
Na da frente, atrás da caixa, o chassi desce e leva a quinta roda, entre os dois
eixos, em Z_QUINTA: é nela que a de trás engata.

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
import caminhao  # noqa: E402
import carreta  # noqa: E402
from araponga import CREME, VERDE, sombra  # noqa: E402
from carreta import VIGA, W, bl, caixa_corpo, cilindro_corpo, dos_dois_lados, perfil, tubo_corpo  # noqa: E402
from comum import Malha, largura_texto, material, nova_img, pasta_temporaria, ret, salvar_png, solido_extrudado, texto, unir  # noqa: E402

import bpy  # noqa: E402

Y_RODA = -0.80
Y_QUADRO = g.Y_QUADRO
Z_F = -0.55
Z_QUINTA = 6.5
# O chassi começa a descer do pescoço mais atrás que no graneleiro: a de trás,
# dobrada em cima da da frente, não pode bater nos para-lamas.
Z_PESCOCO, Z_BAIXO = 1.75, 2.25
Z_PES = 2.1
Y_VIGA = -0.28
# A parte baixa da carreta da frente, atrás da caixa.
Y_VIGA_BAIXA, Y_TOPO_BAIXO = -0.42, -0.17
MEDIDAS = dict(Z_F=Z_F, Y_BORDA=2.25, TABUAS=9)
DIANTEIRA = dict(MEDIDAS, Z_T=4.85, VAOS=4, MORROS=(0.8, 3.5))
TRASEIRA = dict(MEDIDAS, Z_T=6.45, VAOS=5, MORROS=(1.2, 4.7))
EIXOS_D, Z_FIM_D = (5.9, 7.15), 8.0     # e o fim do chassi da frente
EIXOS_T = (4.4, 5.65)
BOCA_D, BOCA_T = 3.0, 2.95
NOME = "ARAPONGA"


def tex_longo():
    """A placa de conjunto comprido: letras pretas em fundo amarelo."""
    e = 4
    linhas = ("VEICULO", "LONGO")
    w = largura_texto(linhas[0], e) + 8 * e
    img = nova_img(w, 25 * e, (0.05, 0.05, 0.05))
    ret(img, e, e, w - e, 24 * e, (0.92, 0.70, 0.08))
    preto = (0.05, 0.05, 0.05)
    for i, txt in enumerate(linhas):
        texto(img, txt, (w - largura_texto(txt, e)) // 2, (4 + 10 * i) * e, e, preto)
    # O acento do I, a terceira letra de VEÍCULO.
    x = (w - largura_texto(linhas[0], e)) // 2 + 2 * 6 * e
    ret(img, x + 2 * e, 2 * e, x + 4 * e, 3 * e, (*preto, 1))
    return img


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


def chassi_dianteiro(M):
    """Longarinas que, atrás da caixa, descem para baixo da quinta roda."""
    partes = []
    fundo = [(Z_F + 0.05, 0.0), (Z_PESCOCO, 0.0), (Z_BAIXO, Y_VIGA), (4.75, Y_VIGA), (5.10, Y_VIGA_BAIXA), (Z_FIM_D - 0.10, Y_VIGA_BAIXA)]
    topo = [(Z_FIM_D - 0.10, Y_TOPO_BAIXO), (5.22, Y_TOPO_BAIXO), (4.90, Y_QUADRO), (Z_F + 0.05, Y_QUADRO)]
    e, meio = 0.022, sum(VIGA) / 2
    for lado in (1, -1):
        a, b = sorted((lado * (meio - 0.014), lado * (meio + 0.014)))
        partes.append(solido_extrudado("alma", perfil(fundo + topo), a, b, M["chassi_pintado"], chanfro=0.0))
        a, b = sorted((lado * VIGA[0], lado * VIGA[1]))
        partes.append(solido_extrudado("aba_fundo", perfil(fundo + [(z, y + e) for z, y in reversed(fundo)]), a, b, M["chassi_pintado"], chanfro=0.004, segmentos=1))
        partes.append(solido_extrudado("aba_topo", perfil(topo + [(z, y - e) for z, y in reversed(topo)]), a, b, M["chassi_pintado"], chanfro=0.0))
    # Travessas da parte baixa e a mesa da quinta roda.
    for z in (5.32, 5.90, 7.15, 7.80):
        partes.append(caixa_corpo("travessa_baixa", (-VIGA[0], Y_VIGA_BAIXA + 0.05, z - 0.05), (VIGA[0], Y_TOPO_BAIXO - 0.03, z + 0.05), M["chassi_pintado"], 0.004))
    partes.append(caixa_corpo("mesa_quinta", (-0.56, Y_TOPO_BAIXO - 0.01, Z_QUINTA - 0.42), (0.56, Y_TOPO_BAIXO + 0.012, Z_QUINTA + 0.42), M["chassi"], 0.006))
    # Escoras do fim da caixa até o chassi baixo.
    for lado in (1, -1):
        partes.append(tubo_corpo("escora_caixa", [(lado * 1.05, Y_QUADRO + 0.02, 4.80), (lado * 0.48, Y_TOPO_BAIXO - 0.05, 5.25)], 0.028, M["chassi_pintado"], 6))
    return partes


def dianteira():
    g.medir(**DIANTEIRA)
    M = materiais("IHG-1987")
    det = Malha("detalhes")
    partes = caixa(M, det, portas=False) + chassi_dianteiro(M)
    partes += caminhao.quinta_roda(M, det, bl(0, 0, Z_QUINTA)[1], bl(0, -0.02, 0)[2])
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
    carreta.colisao("chassi", (-0.52, Y_VIGA, Z_BAIXO), (0.52, Y_QUADRO, g.Z_T))
    carreta.colisao("chassi_baixo", (-0.52, Y_VIGA_BAIXA, g.Z_T), (0.52, Y_TOPO_BAIXO, Z_FIM_D - 0.1))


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
