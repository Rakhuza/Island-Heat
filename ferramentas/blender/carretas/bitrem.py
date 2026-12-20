"""O que os bitrens têm em comum, de qualquer marca: duas carretas de dois eixos,
e a da frente com a quinta roda atrás, entre os eixos, em Z_QUINTA, onde a de
trás engata (docs/carretas.md). Medidas no corpo de cada carreta, com a origem
no pino-rei dela.

Importe depois de chamar comum.geometria(raio_roda=0.5).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import caminhao  # noqa: E402
import carreta  # noqa: E402
from carreta import VIGA, bl, caixa_corpo, perfil, tubo_corpo  # noqa: E402
from comum import largura_texto, nova_img, ret, solido_extrudado, texto  # noqa: E402

Y_RODA = -0.80
Y_QUADRO = 0.06                     # topo das longarinas
Y_VIGA = -0.28                      # e o fundo
Z_QUINTA = 6.5
# O chassi desce do pescoço mais atrás que nas carretas simples: a de trás,
# dobrada em cima da da frente, não pode bater nos para-lamas.
Z_PESCOCO, Z_BAIXO = 1.75, 2.25
Z_PES = 2.1
# A parte baixa da carreta da frente, atrás da caixa, e o fim dela.
Y_VIGA_BAIXA, Y_TOPO_BAIXO = -0.42, -0.17
Z_FIM_D = 8.0
EIXOS_D, EIXOS_T = (5.9, 7.15), (4.4, 5.65)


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


def chassi_dianteiro(M, det, z_f, z_caixa=None):
    """As longarinas da carreta da frente, de z_f para trás, que atrás da caixa
    descem, e a quinta roda em cima delas. Com `z_caixa` (o fim de uma caixa
    quadrada), duas escoras a seguram."""
    partes = []
    fundo = [(z_f, 0.0), (Z_PESCOCO, 0.0), (Z_BAIXO, Y_VIGA), (4.75, Y_VIGA), (5.10, Y_VIGA_BAIXA), (Z_FIM_D - 0.10, Y_VIGA_BAIXA)]
    topo = [(Z_FIM_D - 0.10, Y_TOPO_BAIXO), (5.22, Y_TOPO_BAIXO), (4.90, Y_QUADRO), (z_f, Y_QUADRO)]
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
    partes += caminhao.quinta_roda(M, det, bl(0, 0, Z_QUINTA)[1], bl(0, -0.02, 0)[2])
    if z_caixa is not None:
        for lado in (1, -1):
            partes.append(tubo_corpo("escora_caixa", [(lado * 1.05, Y_QUADRO + 0.02, z_caixa - 0.05), (lado * 0.48, Y_TOPO_BAIXO - 0.05, 5.25)], 0.028, M["chassi_pintado"], 6))
    return partes


def colisao_dianteira(z_caixa):
    """O chassi embaixo da caixa, que acaba em z_caixa, e a parte baixa."""
    carreta.colisao("chassi", (-0.52, Y_VIGA, Z_BAIXO), (0.52, Y_QUADRO, z_caixa))
    carreta.colisao("chassi_baixo", (-0.52, Y_VIGA_BAIXA, z_caixa), (0.52, Y_TOPO_BAIXO, Z_FIM_D - 0.1))
