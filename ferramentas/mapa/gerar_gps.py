"""Gera o mapa do GPS da ilha (o desenho do mini mapa do HUD).

Lê o relevo, as vias, os viadutos e as construções já gerados e desenha:

  assets/terreno/gps_ilha.png    mapa estilo GPS (tema escuro): mar, terra,
                                 construções e as vias com a cor do seu tipo,
                                 mais largas que de verdade para lerem bem de
                                 longe. Cobre o mesmo retângulo do relevo, com
                                 PIXEL_M metros por pixel.
  assets/terreno/gps_ilha.json   nomes das regiões e dos lugares, com a
                                 posição no mapa (UV de 0 a 1), e a legenda
                                 das cores das vias, para o mapa grande.

Uso, na raiz do repositório, depois de gerar_relevo.py e gerar_predios.py:
    python3 ferramentas/mapa/gerar_gps.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_predios as gp  # noqa: E402
import gerar_relevo as gr  # noqa: E402
from scipy import ndimage  # noqa: E402

SAIDA = gr.SAIDA_DADOS / "gps_ilha.png"
SAIDA_NOMES = gr.SAIDA_DADOS / "gps_ilha.json"

# Nome de cada região do desenho no mapa grande (o rótulo fica no ponto mais
# para dentro dela).
NOMES_REGIOES = {"capital": "Capital", "distrito": "Distrito industrial", "serra": "Serra",
                 "rural": "Zona rural", "baixada": "Baixada"}
# Lugares, em pixels do desenho (os reservados e os núcleos vêm do gerar_predios.py).
# Os nomes ficam à direita do ponto, salvo os de LUGARES_A_ESQUERDA.
LUGARES_A_ESQUERDA = {"Autódromo da capital"}
LUGARES = [
    ("Autódromo da capital", gp.RESERVADOS["autodromo_capital"][0]),
    ("Aeroporto", gp.RESERVADOS["aeroporto"][0]),
    ("Porto", gp.RESERVADOS["porto"][0]),
    ("Autódromo da ponta", gp.RESERVADOS["autodromo_ponta"][0]),
    ("Mirante", gp.RESERVADOS["mirante"][0]),
    ("Vila da serra", gp.VILA_DA_SERRA[0]),
    ("Cidade litorânea", gp.NUCLEOS_LITORAL[0][0]),
    ("Península", gp.NUCLEOS_LITORAL[2][0]),
]
NOMES_VIAS = {"rodovia": "Rodovia", "ligacao": "Alça", "avenida": "Avenida", "rua": "Rua",
              "estrada_antiga": "Estrada antiga", "paralelepipedo": "Paralelepípedo", "terra": "Terra"}
PIXEL_M = 3.0          # metros por pixel do mapa
SUPERAMOSTRA = 2       # desenha maior e reduz, para as bordas ficarem lisas

COR_MAR = (22, 36, 52)
COR_TERRA = (40, 44, 50)
COR_PRAIA = (58, 58, 56)
COR_PREDIO = (62, 67, 76)
# Cor e largura no mapa (metros) de cada tipo de via, na ordem em que são
# desenhadas (as de cima por último).
VIAS = [
    ("terra", (138, 112, 76), 9.0),
    ("paralelepipedo", (150, 140, 138), 10.0),
    ("rua", (196, 198, 204), 13.0),
    ("estrada_antiga", (226, 196, 130), 14.0),
    ("avenida", (240, 208, 96), 20.0),
    ("ligacao", (240, 150, 70), 14.0),
    ("rodovia", (244, 128, 48), 18.0),
]
CONTORNO_M = 3.0       # borda escura em volta das vias
COR_CONTORNO = (18, 20, 24)


def main() -> None:
    info = json.loads((gr.SAIDA_DADOS / "relevo_ilha.json").read_text())
    mpp = float(info["metros_por_pixel"])
    largura_px, altura_px = int(info["largura_px"]), int(info["altura_px"])
    u = np.fromfile(gr.SAIDA_DADOS / "relevo_ilha.r16", "<u2").reshape(altura_px, largura_px)
    h = info["altura_min_m"] + u / 65535.0 * (info["altura_max_m"] - info["altura_min_m"])
    vias = json.loads((gr.SAIDA_DADOS / "vias.json").read_text())
    viadutos = json.loads((gr.SAIDA_DADOS / "viadutos.json").read_text())
    predios = json.loads((gr.SAIDA_DADOS / "predios.json").read_text())

    # Tamanho do mapa: o mesmo retângulo do relevo.
    largura_m, altura_m = largura_px * mpp, altura_px * mpp
    w, a = round(largura_m / PIXEL_M), round(altura_m / PIXEL_M)
    esc = SUPERAMOSTRA * w / largura_px  # pixels do desenho por pixel do relevo
    m_px = SUPERAMOSTRA / PIXEL_M         # pixels do desenho por metro

    # Mar e terra, a partir do relevo (a praia fica entre 0 e 2,5 m).
    fundo = np.zeros((altura_px, largura_px, 3), np.uint8)
    fundo[:] = COR_MAR
    fundo[h > 0.0] = COR_PRAIA
    fundo[h > 2.5] = COR_TERRA
    img = Image.fromarray(fundo).resize((w * SUPERAMOSTRA, a * SUPERAMOSTRA), Image.BILINEAR)
    d = ImageDraw.Draw(img)

    for x, y, rumo, frente, fundo_m, _, _, _ in predios["predios"]:
        ang = np.radians(rumo)
        ux, uy = np.cos(ang), np.sin(ang)
        nx, ny = -uy, ux
        cx, cy = x * esc, y * esc
        fa, fb = frente / 2 * m_px, fundo_m / 2 * m_px
        d.polygon([(cx + ux * fa + nx * fb, cy + uy * fa + ny * fb), (cx - ux * fa + nx * fb, cy - uy * fa + ny * fb),
                   (cx - ux * fa - nx * fb, cy - uy * fa - ny * fb), (cx + ux * fa - nx * fb, cy + uy * fa - ny * fb)],
                  fill=COR_PREDIO)

    # Os viadutos entram como trechos de rodovia.
    linhas = {nome: [] for nome, _, _ in VIAS}
    for v in vias["vias"]:
        if v["tipo"] in linhas:
            linhas[v["tipo"]].append([(p[0] * esc, p[1] * esc) for p in v["pontos"]])
    for t in viadutos["tabuleiros"]:
        linhas["rodovia"].append([(t["de"][0] * esc, t["de"][1] * esc), (t["ate"][0] * esc, t["ate"][1] * esc)])

    # Primeiro o contorno de todas, depois as cores: os cruzamentos ficam limpos.
    for nome, _, largura in VIAS:
        _linhas(d, linhas[nome], (largura + 2 * CONTORNO_M) * m_px, COR_CONTORNO)
    for nome, cor, largura in VIAS:
        _linhas(d, linhas[nome], largura * m_px, cor)

    img = img.resize((w, a), Image.LANCZOS)
    img.save(SAIDA, optimize=True)
    print(f"{SAIDA.name}: {w} × {a} px, {PIXEL_M} m por pixel")
    nomes(largura_px, altura_px)


def nomes(largura_px: int, altura_px: int) -> None:
    """Regiões e lugares com a posição em UV do mapa, e a legenda das vias."""
    _, reg = gr.regioes(gr.ler_desenho())
    lista = []
    for chave, nome in NOMES_REGIOES.items():
        mascara = reg[chave]
        # O ponto mais longe da borda da região (o centro pode cair fora dela).
        dist = ndimage.distance_transform_edt(mascara)
        y, x = np.unravel_index(np.argmax(dist), dist.shape)
        lista.append({"nome": nome, "tipo": "regiao", "uv": [round(x / largura_px, 4), round(y / altura_px, 4)]})
    for nome, (x, y) in LUGARES:
        lista.append({"nome": nome, "tipo": "lugar",
                      "uv": [round(x * gr.FATOR / largura_px, 4), round(y * gr.FATOR / altura_px, 4)],
                      "lado": "esquerda" if nome in LUGARES_A_ESQUERDA else "direita"})
    legenda = [{"nome": NOMES_VIAS[n], "cor": "#%02x%02x%02x" % cor} for n, cor, _ in reversed(VIAS)]
    dados = {"descricao": "Nomes do mapa grande (posição em UV de gps_ilha.png) e legenda das vias. "
                          "Gerado por ferramentas/mapa/gerar_gps.py.",
             "lugares": lista, "legenda": legenda}
    SAIDA_NOMES.write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n")
    print(f"{SAIDA_NOMES.name}: {len(lista)} nomes")


def _linhas(d: ImageDraw.ImageDraw, linhas: list, largura: float, cor) -> None:
    """Polilinhas com pontas e emendas redondas."""
    r = largura / 2.0
    lw = max(1, round(largura))
    for pts in linhas:
        d.line(pts, fill=cor, width=lw, joint="curve")
        for x, y in (pts[0], pts[-1]):
            d.ellipse((x - r, y - r, x + r, y + r), fill=cor)


if __name__ == "__main__":
    main()
