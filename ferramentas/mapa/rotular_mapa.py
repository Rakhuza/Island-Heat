"""Gera docs/imagens/mapa-ilha.png a partir do desenho do mapa.

O desenho (docs/imagens/mapa-ilha-desenho.png) é feito à mão, sem texto.
Este script escreve os nomes das regiões e dos lugares e a legenda.

Uso, na raiz do repositório:
    python3 ferramentas/mapa/rotular_mapa.py

Precisa do Pillow e da fonte DejaVu Sans Bold.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
DESENHO = RAIZ / "docs/imagens/mapa-ilha-desenho.png"
SAIDA = RAIZ / "docs/imagens/mapa-ilha.png"
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Cores usadas no desenho.
RODOVIA = (127, 127, 127)
AVENIDA = (255, 127, 39)
RUA = (195, 195, 195)
ESTRADA_ANTIGA = (255, 174, 201)
PARALELEPIPEDO = (195, 45, 136)
TERRA = (181, 230, 29)
LIGACAO = (163, 73, 164)
AUTODROMO = (34, 177, 76)
AEROPORTO = (255, 242, 0)
PORTO = (163, 73, 164)
MIRANTE = (181, 230, 29)

TEXTO = (20, 20, 20)
CONTORNO = (255, 255, 255)


def fonte(tamanho: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONTE, tamanho)


def escrever(d: ImageDraw.ImageDraw, xy, texto: str, tamanho: int,
             ancora: str = "mm", contorno: int = 3) -> None:
    d.text(xy, texto, font=fonte(tamanho), fill=TEXTO, anchor=ancora,
           stroke_width=contorno, stroke_fill=CONTORNO, align="center")


def ponto(d: ImageDraw.ImageDraw, x: int, y: int, cor, r: int = 6) -> None:
    d.ellipse((x - r, y - r, x + r, y + r), fill=cor, outline=(255, 255, 255), width=2)


def legenda(d: ImageDraw.ImageDraw) -> None:
    x0, y0, x1, y1 = 1300, 400, 1530, 1010
    d.rounded_rectangle((x0, y0, x1, y1), radius=10, fill=(255, 255, 255),
                        outline=(40, 40, 40), width=2)
    f = fonte(13)
    y = y0 + 22
    d.text((x0 + 14, y), "Legenda", font=fonte(17), fill=TEXTO, anchor="lm")
    y += 32
    linhas = [
        (RODOVIA, "Rodovia duplicada"),
        (AVENIDA, "Avenida"),
        (RUA, "Rua asfaltada"),
        (ESTRADA_ANTIGA, "Estrada antiga"),
        (PARALELEPIPEDO, "Paralelepípedo"),
        (TERRA, "Estrada de terra"),
    ]
    for cor, nome in linhas:
        if cor == RODOVIA:
            # Uma pista para cada sentido.
            d.line((x0 + 14, y - 4, x0 + 54, y - 4), fill=cor, width=4)
            d.line((x0 + 14, y + 4, x0 + 54, y + 4), fill=cor, width=4)
        else:
            d.line((x0 + 14, y, x0 + 54, y), fill=cor, width=6)
        d.text((x0 + 58, y), nome, font=f, fill=TEXTO, anchor="lm")
        y += 31

    # Viaduto ou ponte: a rodovia por cima, com a via de baixo à mostra.
    d.line((x0 + 14, y - 4, x0 + 54, y - 4), fill=RODOVIA, width=4)
    d.line((x0 + 14, y + 4, x0 + 54, y + 4), fill=RODOVIA, width=4)
    d.rectangle((x0 + 26, y - 6, x0 + 42, y + 6), fill=AVENIDA, outline=(0, 0, 0), width=2)
    d.text((x0 + 58, y), "Viaduto ou ponte", font=f, fill=TEXTO, anchor="lm")
    y += 31

    # Ligação com a rodovia: a elipse do desenho.
    d.line((x0 + 14, y, x0 + 54, y), fill=RODOVIA, width=5)
    d.ellipse((x0 + 22, y - 9, x0 + 46, y + 9), outline=LIGACAO, width=3)
    d.text((x0 + 58, y - 8), "Ligação com", font=f, fill=TEXTO, anchor="lm")
    d.text((x0 + 58, y + 9), "a rodovia", font=f, fill=TEXTO, anchor="lm")
    y += 44
    d.text((x0 + 14, y), "Sem ligação, a rodovia", font=fonte(12), fill=(70, 70, 70), anchor="lm")
    y += 17
    d.text((x0 + 14, y), "passa por ponte ou", font=fonte(12), fill=(70, 70, 70), anchor="lm")
    y += 17
    d.text((x0 + 14, y), "trincheira.", font=fonte(12), fill=(70, 70, 70), anchor="lm")
    y += 30

    circulos = [
        (AUTODROMO, "Autódromo da capital"),
        ((237, 28, 36), "Autódromo da ponta"),
        (AEROPORTO, "Aeroporto"),
        (PORTO, "Porto"),
        (MIRANTE, "Mirante"),
    ]
    for cor, nome in circulos:
        cx = x0 + 34
        d.ellipse((cx - 10, y - 10, cx + 10, y + 10), outline=cor, width=4)
        d.text((x0 + 58, y), nome, font=f, fill=TEXTO, anchor="lm")
        y += 31

    ponto(d, x0 + 34, y, (40, 40, 40))
    d.text((x0 + 58, y), "Pátio e leilões", font=f, fill=TEXTO, anchor="lm")
    y += 31
    ponto(d, x0 + 34, y, (200, 30, 40))
    d.text((x0 + 58, y), "Núcleo urbano", font=f, fill=TEXTO, anchor="lm")


def main() -> None:
    img = Image.open(DESENHO).convert("RGB")
    d = ImageDraw.Draw(img)

    escrever(d, (40, 40), "Island Heat — mapa da ilha", 24, ancora="lm")

    # Regiões.
    escrever(d, (330, 420), "CAPITAL", 40)
    escrever(d, (330, 458), "planalto", 20)
    escrever(d, (760, 385), "DISTRITO\nINDUSTRIAL", 24)
    escrever(d, (880, 440), "SERRA", 34)
    escrever(d, (960, 600), "BAIXADA", 28)
    escrever(d, (250, 815), "ZONA RURAL", 30)

    # Lugares.
    escrever(d, (414, 235), "Autódromo da capital", 16)
    escrever(d, (665, 270), "Aeroporto", 16, ancora="lm")
    ponto(d, 1040, 255, (200, 30, 40))
    escrever(d, (1040, 228), "Vila da serra", 16)
    escrever(d, (770, 505), "Estrada antiga", 15)
    escrever(d, (938, 537), "Mirante", 15, ancora="lm")
    escrever(d, (1330, 165), "Autódromo da ponta", 16, ancora="rm")
    ponto(d, 1180, 610, (40, 40, 40))
    escrever(d, (1196, 600), "Pátio e\nleilões", 14, ancora="lm")
    escrever(d, (1140, 660), "Porto", 16, ancora="lm")
    ponto(d, 730, 850, (200, 30, 40))
    escrever(d, (660, 955), "Cidade litorânea", 16)

    legenda(d)
    img.save(SAIDA, optimize=True)
    print(f"salvo em {SAIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
