"""Gera o baú Transilha: o semirreboque fechado de três eixos, de carga geral.

Furgão de alumínio branco, de chapas rebitadas, com as faixas da Transilha que
correm a lateral e sobem em diagonal, o nome e o emblema da ilha, cantos
arredondados na frente, duas portas com varões atrás, forro de compensado e
22 paletes em 11 fileiras. Estilo PS2.

O jogo mexe em alguns objetos do .glb:
  porta_e, porta_d      as portas, com a origem na dobradiça: giram em torno de
                        Y até encostar na lateral (ABERTURA graus)
  paletes_1 … _11       uma fileira de dois paletes cada, da frente para trás:
                        aparecem conforme carrega
  pes, lanternas, roda_<eixo><e|d>  como na cegonha

Gera também a colisão (veiculos/dados/carretas/bau_colisao.tscn).

    python3 ferramentas/blender/carretas/gerar_bau.py [-- --previa]
    blender --background --python ferramentas/blender/carretas/gerar_bau.py [-- --previa]

Saída: assets/modelos/carretas/bau.glb e a colisão.
"""

import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, ".."))
import comum  # noqa: E402

comum.geometria(raio_roda=0.5)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import carreta  # noqa: E402
from carreta import W, bl, caixa_corpo, cilindro_corpo, dos_dois_lados, tubo_corpo  # noqa: E402
import caminhao  # noqa: E402

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

NOME = "bau"
AZUL = (0.18, 0.32, 0.58)           # o da cegonha
AZUL_ESCURO = (0.022, 0.065, 0.22)
LARANJA = (0.80, 0.24, 0.025)
BRANCO = (0.80, 0.80, 0.77)
EIXOS = (8.3, 9.55, 10.8)
Y_RODA = -0.80
Z_F, Z_T = -0.55, 12.15
Y_VIGA = -0.28                      # fundo das longarinas
Y_QUADRO = 0.06                     # topo das longarinas
Y_PISO = 0.20                       # assoalho, a 1,50 m do chão
Y_SAIA = 0.50                       # topo da saia de alumínio frisado
Y_TOPO = 2.80                       # topo das laterais (4,10 m do chão)
CANTO = 0.17                        # raio dos cantos da frente
X_FORRO = W - 0.055                 # face de dentro das paredes
DOBRADICA = (W + 0.030, Z_T + 0.034)  # (x, z) do pino das portas
ABERTURA = 267.0
FILEIRAS = 11
PASSO_PALETE = 1.115
PAINEL = 1.2                        # largura de cada chapa


def srgb(c):
    """Cor de material (linear) → cor de textura (sRGB)."""
    return tuple(v ** (1 / 2.2) for v in c)


# ================================================================ texturas

def tex_chapa():
    """Uma chapa da lateral (1,2 × 0,6 m): emenda sobreposta e duas fileiras
    de rebites, e uma fileira mais leve no montante do meio."""
    w, h = 512, 256
    img = nova_img(w, h, srgb(BRANCO))
    yy, xx = np.mgrid[0:h, 0:w]
    img[..., :3] *= (1.0 + 0.012 * np.sin(xx / w * 2 * np.pi * 2 + 0.6))[..., None]
    img[:, 0:2, :3] *= 0.62
    img[:, 2:4, :3] *= 1.06
    for cx, passo, forca in ((10, 32, 0.30), (26, 32, 0.30), (w // 2, 64, 0.20)):
        for cy in range(passo // 2, h, passo):
            d = np.hypot(xx - cx, yy - cy)
            luz = ((xx - cx) + (yy - cy)) / 5.0
            m = d < 3.6
            img[m, :3] *= (1.0 - forca * np.clip(0.35 + luz[m], 0, 1))[..., None]
    return np.clip(img, 0, 1)


def tex_frisos():
    """Saia de alumínio frisado (0,4 × 0,3 m), com a poeira da estrada embaixo."""
    w, h = 256, 128
    yy, xx = np.mgrid[0:h, 0:w]
    img = nova_img(w, h, (0.70, 0.71, 0.72))
    onda = np.sin(xx / w * 2 * np.pi * 8)
    img[..., :3] *= (0.90 + 0.13 * onda)[..., None]
    po = np.clip((yy - h * 0.35) / (h * 0.65), 0, 1)[..., None] * 0.45
    img[..., :3] = img[..., :3] * (1 - po) + np.array((0.45, 0.40, 0.33)) * po * (0.93 + 0.1 * onda)[..., None]
    return np.clip(img, 0, 1)


def tex_forro():
    """Parede de dentro (1,2 × 2,6 m): compensado até a metade, alumínio em
    cima, um montante e as ripas de amarrar."""
    w, h = 256, 512
    rng = np.random.default_rng(4)
    yy, xx = np.mgrid[0:h, 0:w]
    img = nova_img(w, h, (0.72, 0.73, 0.74))
    madeira = np.array((0.66, 0.50, 0.33))
    veio = 1 + 0.05 * np.sin(xx * 0.10 + 2.5 * np.sin(yy * 0.018)) + 0.02 * rng.random((h, w))
    baixo = yy > h * 0.46
    img[baixo, :3] = (madeira * veio[..., None])[baixo]
    ret(img, 0, int(h * 0.45), w, int(h * 0.465), (0.38, 0.39, 0.40))
    ret(img, 0, 0, 12, h, (0.52, 0.53, 0.55))
    ret(img, 12, 0, 15, h, (0.30, 0.31, 0.32))
    for y in (0.62, 0.80):
        ret(img, 0, int(h * y), w, int(h * y) + 12, (0.50, 0.36, 0.22))
    return np.clip(img, 0, 1)


def tex_nome(txt="TRANSILHA", h=256):
    """O nome em letras de fôrma grossas e inclinadas, cada uma na sua largura
    (a fonte em pixels do comum.py só serve para letreiro pequeno). Devolve a
    imagem e a proporção largura ÷ altura."""
    def arco(cx, cy, rx, ry, g0, g1):
        return [(cx + rx * math.cos(math.radians(g)), cy + ry * math.sin(math.radians(g))) for g in np.linspace(g0, g1, 17)]
    e = 0.105                        # meia grossura do traço, em alturas de letra
    tracos = {                       # largura e linhas, da base (0) ao topo (1)
        "T": (0.78, [[(e, 1 - e), (0.78 - e, 1 - e)], [(0.39, e), (0.39, 1 - e)]]),
        "R": (0.80, [[(e, e), (e, 1 - e)], [(e, 1 - e), (0.48, 1 - e)] + arco(0.46, 0.685, 0.23, 0.21, 90, -90) + [(e, 0.475)], [(0.46, 0.40), (0.70, -0.1)]]),
        "A": (0.90, [[(e, -0.1), (0.45, 1.05), (0.90 - e, -0.1)], [(0.27, 0.30), (0.63, 0.30)]]),
        "N": (0.82, [[(e, e), (e, 1 - e)], [(e * 0.9, 1.03), (0.82 - e * 0.9, -0.03)], [(0.82 - e, e), (0.82 - e, 1 - e)]]),
        "S": (0.76, [[(0.64, 0.80)] + arco(0.38, 0.70, 0.265, 0.195, 35, 270) + arco(0.38, 0.30, 0.265, 0.195, 90, -145)]),
        "I": (0.21, [[(e, e), (e, 1 - e)]]),
        "L": (0.64, [[(e, 1 - e), (e, e)], [(e, e), (0.64 - e, e)]]),
        "H": (0.80, [[(e, e), (e, 1 - e)], [(0.80 - e, e), (0.80 - e, 1 - e)], [(e, 0.5), (0.80 - e, 0.5)]]),
    }
    folga, inclina, margem = 0.135, 0.20, 0.06
    largura = sum(tracos[c][0] for c in txt) + folga * (len(txt) - 1) + inclina + 2 * margem
    altura = 1 + 2 * margem
    q = 2                            # amostras por pixel, para a borda sair lisa
    H = h * q
    L = int(round(H * largura / altura))
    yy, xx = np.mgrid[0:H, 0:L].astype(np.float32)
    y = 1 + margem - (yy + 0.5) / H * altura
    x = (xx + 0.5) / L * largura - margem - inclina * y
    cobre = np.zeros((H, L), dtype=bool)
    x0 = 0.0
    for c in txt:
        larg, linhas = tracos[c]
        for linha in linhas:
            trechos = list(zip(linha, linha[1:]))
            for k, ((xa, ya), (xb, yb)) in enumerate(trechos):
                vx, vy = xb - xa, yb - ya
                comp = math.hypot(vx, vy)
                vx, vy = vx / comp, vy / comp
                ao_longo = (x - x0 - xa) * vx + (y - ya) * vy
                lado = (x - x0 - xa) * -vy + (y - ya) * vx
                # Pontas retas, meio traço além do ponto; as juntas, redondas.
                antes, depois = e if k == 0 else 0.0, e if k == len(trechos) - 1 else 0.0
                traco = (np.abs(lado) < e) & (ao_longo > -antes) & (ao_longo < comp + depois)
                if k:
                    traco |= np.hypot(x - x0 - xa, y - ya) < e
                cobre |= traco & (y > 0) & (y < 1) & (x > x0) & (x < x0 + larg)
        x0 += larg + folga
    alfa = cobre[: H // q * q, : L // q * q].reshape(H // q, q, L // q, q).mean(axis=(1, 3))
    img = np.zeros((*alfa.shape, 4), dtype=np.float32)
    img[..., :3] = srgb(AZUL_ESCURO)
    img[..., 3] = alfa
    return img, largura / altura


def tex_emblema(n=512):
    """O emblema da Transilha: a ilha de dois picos ao pôr do sol, com a
    estrada que desce a serra até o mar."""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx + 0.5) / n * 2 - 1, 1 - (yy + 0.5) / n * 2
    r = np.hypot(x, y)
    img = np.zeros((n, n, 4), dtype=np.float32)
    img[r < 0.97] = (*srgb(AZUL_ESCURO), 1)
    img[r < 0.88] = (*srgb(BRANCO), 1)
    d = r < 0.83
    t = np.clip((y + 0.2) / 1.0, 0, 1)[..., None]
    ceu = np.array(srgb((0.90, 0.50, 0.08))) * (1 - t) + np.array(srgb(LARANJA)) * t
    img[d, :3] = ceu[d]
    img[d & (np.hypot(x - 0.30, y - 0.26) < 0.24), :3] = (1.0, 0.90, 0.62)
    # Os dois picos, o de trás mais claro.
    fundo = y < np.maximum(0.40 - 1.05 * np.abs(x - 0.36), 0.12 - 0.5 * np.abs(x - 0.1))
    frente = y < np.maximum(0.60 - 1.15 * np.abs(x + 0.20), 0.10 - 0.45 * np.abs(x))
    img[d & fundo & (y > -0.42), :3] = srgb(AZUL)
    img[d & frente & (y > -0.42), :3] = srgb(AZUL_ESCURO)
    # A estrada, mais larga conforme chega perto.
    s = np.clip((0.40 - y) / 0.76, 0, 1)
    eixo = -0.20 + 0.20 * np.sin(s * 8.2) * (0.25 + s)
    img[d & (np.abs(x - eixo) < 0.012 + 0.075 * s ** 1.4) & (y < 0.40) & (y > -0.42), :3] = srgb(BRANCO)
    # O mar, com duas ondas.
    mar = y < -0.36 + 0.02 * np.sin(x * 14)
    img[d & mar, :3] = srgb(AZUL)
    for y0 in (-0.52, -0.67):
        img[d & (np.abs(y - y0 - 0.025 * np.sin(x * 16 + y0 * 20)) < 0.018), :3] = srgb(BRANCO)
    return img.reshape(n // 2, 2, n // 2, 2, 4).mean(axis=(1, 3))


def tex_aviso():
    """O adesivo da frota, na porta da direita."""
    linhas, e = ("COMO ESTOU", "DIRIGINDO?", "0800 TRANSILHA"), 4
    w = largura_texto(linhas[2], e) + 8 * e
    img = nova_img(w, 35 * e, srgb(BRANCO))
    ret(img, 0, 0, w, e, srgb(AZUL_ESCURO))
    ret(img, 0, 34 * e, w, 35 * e, srgb(AZUL_ESCURO))
    for i, (t, cor) in enumerate(zip(linhas, (AZUL_ESCURO, AZUL_ESCURO, LARANJA))):
        texto(img, t, (w - largura_texto(t, e)) // 2, (4 + 10 * i) * e, e, srgb(cor))
    return img


def tex_papelao():
    """Uma caixa de papelão: fita no meio, seta para cima e a marca."""
    n = 128
    rng = np.random.default_rng(8)
    img = nova_img(n, n, (0.70, 0.53, 0.35))
    img[..., :3] *= (0.97 + 0.05 * rng.random((n, 1)))[..., None]
    ret(img, 0, n // 2 - 7, n, n // 2 + 7, (0.80, 0.67, 0.47))
    for a, b in ((0, 3), (n - 3, n)):
        ret(img, a, 0, b, n, (0.42, 0.30, 0.18))
        ret(img, 0, a, n, b, (0.42, 0.30, 0.18))
    ret(img, 16, 22, 50, 42, (0.30, 0.24, 0.20))
    ret(img, 19, 25, 47, 39, (0.72, 0.56, 0.38))
    for x in (92, 106):
        ret(img, x, 22, x + 4, 44, (0.30, 0.24, 0.20))
        ret(img, x - 4, 26, x + 8, 29, (0.30, 0.24, 0.20))
    return img


def tex_saco():
    """Sacos empilhados vistos de lado: cada fiada com a sombra embaixo."""
    w, h = 128, 64
    yy, xx = np.mgrid[0:h, 0:w]
    img = nova_img(w, h, (0.82, 0.79, 0.70))
    corte = (xx + (yy // 32) * 32) % 64
    borda = np.minimum(np.minimum(corte, 63 - corte) / 7.0, np.minimum(yy % 32, 31 - yy % 32) / 6.0)
    img[..., :3] *= (0.45 + 0.55 * np.clip(borda, 0, 1) ** 0.6)[..., None]
    faixa = (np.abs(yy % 32 - 15) < 4) & (corte > 14) & (corte < 50)
    img[faixa, :3] = srgb((0.10, 0.28, 0.14))
    return img


def tex_engradado():
    """Engradados de bebida: grade de plástico com as alças."""
    n = 64
    img = nova_img(n, n, srgb((0.62, 0.05, 0.03)))
    ret(img, 0, n - 4, n, n, (0.20, 0.03, 0.03))
    ret(img, 0, 0, 3, n, (0.30, 0.04, 0.03))
    for x in (9, 23, 37, 51):
        ret(img, x, 30, x + 8, 54, (0.16, 0.09, 0.05))
    ret(img, 20, 10, 46, 19, (0.20, 0.04, 0.03))
    return img


def materiais():
    pasta = pasta_temporaria()
    png = lambda n, t: salvar_png("bau_" + n, t, pasta)
    M = materiais_basicos(AZUL, metal_pintura=0.08, aspereza_pintura=0.40)
    nome, proporcao = tex_nome()
    M["proporcao_nome"] = proporcao
    M.update({
        "chassi_pintado": material("chassi_azul", tuple(c * 0.45 for c in AZUL), 0.05, 0.60),
        "aco": material("aco_cinza", (0.40, 0.41, 0.43), 0.6, 0.42),
        "aco_escuro": material("aco_escuro", (0.07, 0.07, 0.075), 0.4, 0.6),
        "aluminio": material("aluminio", (0.60, 0.61, 0.63), 0.55, 0.40),
        "chapa": material("chapa_branca", (1, 1, 1), 0.05, 0.42, png("chapa", tex_chapa())),
        "branco": material("branco_liso", BRANCO, 0.05, 0.42),
        "frisos": material("aluminio_frisado", (1, 1, 1), 0.35, 0.45, png("frisos", tex_frisos())),
        "forro": material("forro", (1, 1, 1), 0.0, 0.75, png("forro", tex_forro())),
        "piso": material("assoalho", (1, 1, 1), 0.0, 0.8, png("piso", caminhao.tex_madeira((0.46, 0.33, 0.21)))),
        "faixa_escura": material("faixa_azul_escura", AZUL_ESCURO, 0.05, 0.40),
        "faixa_azul": material("faixa_azul", AZUL, 0.05, 0.40),
        "faixa_laranja": material("faixa_laranja", LARANJA, 0.05, 0.40),
        "nome": material("letreiro_bau", (1, 1, 1), 0.05, 0.42, png("letreiro", nome), recorte=True),
        "emblema": material("emblema", (1, 1, 1), 0.0, 0.42, png("emblema", tex_emblema()), recorte=True),
        "aviso": material("aviso", (1, 1, 1), 0.0, 0.5, png("aviso", tex_aviso())),
        "parabarro": material("parabarro", (1, 1, 1), 0.0, 0.8, png("parabarro", tex_letreiro("TRANSILHA", 4, (0.80, 0.80, 0.78))), recorte=True),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, png("zebrado", caminhao.tex_zebrado())),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, png("lanterna", caminhao.tex_lanterna()), emissao=0.3),
        "ambar": material("ambar", (0.92, 0.36, 0.03), 0.1, 0.2, emissao=0.4),
        "vermelho": material("luz_vermelha", (0.60, 0.02, 0.02), 0.1, 0.2, emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, png("placa", tex_placa("IHB-1988"))),
        "roda": material("roda", (1, 1, 1), 0.3, 0.45, png("roda", caminhao.tex_roda((0.78, 0.79, 0.80), 0.30, 6, fina=True))),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, png("pneu", tex_pneu())),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, png("flanco", tex_flanco("ASFALTEC CARGA 1100-22"))),
        "madeira": material("madeira_palete", (0.50, 0.36, 0.21), 0.0, 0.85),
        "papelao": material("papelao", (1, 1, 1), 0.0, 0.8, png("papelao", tex_papelao())),
        "sacos": material("sacos", (1, 1, 1), 0.0, 0.85, png("sacos", tex_saco())),
        "engradado": material("engradado", (1, 1, 1), 0.0, 0.5, png("engradado", tex_engradado())),
        "tambor": material("tambor", (0.04, 0.16, 0.34), 0.2, 0.45),
        "cinta": material("cinta", (0.05, 0.05, 0.05), 0.0, 0.6),
    })
    return M


# ================================================================ a caixa

def contorno(sai=0.0, z_t=Z_T):
    """O contorno da caixa visto de cima, da porta direita à esquerda pela
    frente: lista de (x, z, comprimento percorrido). `sai` afasta para fora."""
    pts = [(W + sai, z_t)]
    cz = Z_F + CANTO
    for lado in (1, -1):
        for k in range(6):
            g = math.radians(90 * k / 5) if lado == 1 else math.radians(90 - 90 * k / 5)
            pts.append((lado * (W - CANTO + (CANTO + sai) * math.cos(g)), cz - (CANTO + sai) * math.sin(g)))
    pts.append((-W - sai, z_t))
    s, saida = 0.0, []
    for i, p in enumerate(pts):
        if i:
            s += math.dist(p, pts[i - 1])
        saida.append((*p, s))
    return saida


def parede(malha, y0, y1, m, esc_u, esc_v, sai=0.0, v0=None, por_dentro=False, z_t=Z_T):
    """Faixa da parede entre y0 e y1 acompanhando o contorno."""
    pts = contorno(sai, z_t)
    base = y0 if v0 is None else v0
    for (xa, za, sa), (xb, zb, sb) in zip(pts, pts[1:]):
        q = [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)]
        uv = [(sa / esc_u, (y0 - base) / esc_v), (sb / esc_u, (y0 - base) / esc_v), (sb / esc_u, (y1 - base) / esc_v), (sa / esc_u, (y1 - base) / esc_v)]
        if por_dentro:
            q, uv = q[::-1], uv[::-1]
        malha.face([bl(*p) for p in q], m, uv)


def trilho(malha, y0, y1, sai, m, entra=0.03):
    """Perfil que contorna a caixa, saindo `sai` da chapa."""
    parede(malha, y0, y1, m, 1, 1, sai)
    fora, dentro = contorno(sai), contorno(-entra)
    for i in range(len(fora) - 1):
        (xa, za, _), (xb, zb, _) = fora[i], fora[i + 1]
        (xc, zc, _), (xd, zd, _) = dentro[i], dentro[i + 1]
        malha.face([bl(*p) for p in ((xa, y1, za), (xb, y1, zb), (xd, y1, zd), (xc, y1, zc))], m)
        malha.face([bl(*p) for p in ((xc, y0, zc), (xd, y0, zd), (xb, y0, zb), (xa, y0, za))], m)


def faixas(M, malha):
    """As três faixas: contornam a frente, correm a lateral e sobem em
    diagonal até o teto."""
    g = math.radians(52)
    z_dobra, y_base, y_fim = 8.35, 0.60, Y_TOPO - 0.085
    sobe = (math.cos(g) / math.sin(g))
    sai = 0.0035
    d = 0.0
    for largura, folga, m in ((0.30, 0.05, "faixa_escura"), (0.17, 0.05, "faixa_azul"), (0.09, 0.0, "faixa_laranja")):
        ya, yb = y_base + d, y_base + d + largura
        za, zb = [z_dobra - v * math.tan(g / 2) for v in (d, d + largura)]
        # A frente e os cantos: até o começo do trecho reto de cada lado.
        pts = contorno(sai)[1:-1]
        for (xa, z0, _), (xb, z1, _) in zip(pts, pts[1:]):
            malha.face([bl(*p) for p in ((xa, ya, z0), (xb, ya, z1), (xb, yb, z1), (xa, yb, z0))], M[m])
        z0 = Z_F + CANTO
        for lado in (1, -1):
            x = lado * (W + sai)
            reto = [(x, ya, za), (x, ya, z0), (x, yb, z0), (x, yb, zb)]
            diag = [(x, y_fim, za + (y_fim - ya) * sobe), (x, ya, za), (x, yb, zb), (x, y_fim, zb + (y_fim - yb) * sobe)]
            for q in (reto, diag):
                malha.face([bl(*p) for p in (q if lado == 1 else q[::-1])], M[m])
        d += largura + folga


def quad_lateral(malha, lado, z0, z1, y0, y1, m, sai=0.005):
    """Adesivo na lateral, lido de fora."""
    x = lado * (W + sai)
    if lado == 1:
        q = [(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)]
    else:
        q = [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]
    malha.face([bl(*p) for p in q], m, [(0, 0), (1, 0), (1, 1), (0, 1)])


def caixa_do_bau(M, det):
    partes = []
    m = Malha("chapas")
    parede(m, Y_SAIA, Y_TOPO, M["chapa"], PAINEL, 0.6)
    parede(m, Y_PISO, Y_SAIA, M["frisos"], 0.4, Y_SAIA - Y_PISO, sai=0.004)
    trilho(m, Y_QUADRO - 0.03, Y_PISO + 0.03, 0.014, M["pintura"])
    trilho(m, Y_SAIA - 0.02, Y_SAIA + 0.02, 0.012, M["aluminio"])
    trilho(m, Y_TOPO - 0.085, Y_TOPO + 0.02, 0.016, M["aluminio"], entra=0.05)
    partes.append(m.objeto(angulo_suave=40))
    adesivos = Malha("faixas")
    faixas(M, adesivos)
    partes.append(adesivos.objeto(angulo_suave=40))

    # Teto abaulado, com as nervuras.
    teto = Malha("teto")
    us = np.linspace(-1, 1, 7)
    cont = contorno(-0.02)
    z_frente = lambda x: Z_F + CANTO - math.sqrt(max(0.0, CANTO ** 2 - max(0.0, abs(x) - (W - CANTO)) ** 2)) + 0.02
    alt = lambda u: Y_TOPO + 0.012 + 0.055 * (1 - u * u)
    for a, b in zip(us, us[1:]):
        xa, xb = a * (W - 0.02), b * (W - 0.02)
        teto.face([bl(*p) for p in ((xa, alt(a), Z_T - 0.02), (xb, alt(b), Z_T - 0.02), (xb, alt(b), z_frente(xb)), (xa, alt(a), z_frente(xa)))], M["branco"])
        # Por dentro.
        teto.face([bl(*p) for p in ((xb, Y_TOPO - 0.05, Z_T - 0.05), (xa, Y_TOPO - 0.05, Z_T - 0.05), (xa, Y_TOPO - 0.05, Z_F + 0.06), (xb, Y_TOPO - 0.05, Z_F + 0.06))], M["branco"])
        # Testeira de trás, entre o arco e o quadro da porta.
        teto.face([bl(*p) for p in ((xa, Y_TOPO - 0.02, Z_T - 0.02), (xb, Y_TOPO - 0.02, Z_T - 0.02), (xb, alt(b), Z_T - 0.02), (xa, alt(a), Z_T - 0.02))], M["aluminio"])
        teto.face([bl(*p) for p in ((xb, Y_TOPO - 0.02, z_frente(xb)), (xa, Y_TOPO - 0.02, z_frente(xa)), (xa, alt(a), z_frente(xa)), (xb, alt(b), z_frente(xb)))], M["aluminio"])
    partes.append(teto.objeto(angulo_suave=40))
    for i in range(1, 11):
        z = Z_F + (Z_T - Z_F) * i / 11
        partes.append(tubo_corpo("nervura", [(u * (W - 0.03), alt(u) + 0.004, z) for u in us], 0.014, M["aluminio"], 4, plano=(0, 1, 0)))

    # Forro: as duas paredes, o fundo (a parede da frente) e o assoalho.
    f = Malha("forro")
    y0, y1 = Y_PISO + 0.012, Y_TOPO - 0.05
    z0, z1 = Z_F + 0.06, Z_T - 0.05
    n = (z1 - z0) / PAINEL
    for lado in (1, -1):
        x = lado * X_FORRO
        q = [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]
        f.face([bl(*p) for p in (q if lado == 1 else q[::-1])], M["forro"], [(0, 0), (n, 0), (n, 1), (0, 1)] if lado == 1 else [(0, 1), (n, 1), (n, 0), (0, 0)])
    f.face([bl(*p) for p in ((-X_FORRO, y0, z0), (X_FORRO, y0, z0), (X_FORRO, y1, z0), (-X_FORRO, y1, z0))], M["forro"], [(0, 0), (2, 0), (2, 1), (0, 1)])
    q = [(-X_FORRO, Y_PISO + 0.012, z1), (X_FORRO, Y_PISO + 0.012, z1), (X_FORRO, Y_PISO + 0.012, z0), (-X_FORRO, Y_PISO + 0.012, z0)]
    f.face([bl(*p) for p in q], M["piso"], [(0, 0), (0, 3), (5, 3), (5, 0)])
    q = [(-W + 0.02, Y_PISO - 0.03, z0), (W - 0.02, Y_PISO - 0.03, z0), (W - 0.02, Y_PISO - 0.03, z1), (-W + 0.02, Y_PISO - 0.03, z1)]
    f.face([bl(*p) for p in q], M["piso"], [(0, 0), (0, 3), (5, 3), (5, 0)])
    partes.append(f.objeto())

    # Quadro da porta: dois montantes, a soleira e a verga.
    partes += dos_dois_lados("montante_porta", X_FORRO - 0.03, W + 0.019, Y_QUADRO - 0.034, Y_TOPO + 0.024, Z_T - 0.09, Z_T - 0.004, M["aluminio"], 0.008, 2)
    partes.append(caixa_corpo("soleira", (-X_FORRO + 0.03, Y_QUADRO - 0.03, Z_T - 0.09), (X_FORRO - 0.03, Y_PISO + 0.016, Z_T + 0.006), M["aco"], 0.006))
    partes.append(caixa_corpo("verga", (-X_FORRO + 0.03, Y_TOPO - 0.11, Z_T - 0.09), (X_FORRO - 0.03, Y_TOPO + 0.012, Z_T - 0.006), M["aluminio"], 0.006))
    # Batentes de borracha, que encostam na doca.
    for x in (-0.88, 0.88):
        partes.append(caixa_corpo("batente", (x - 0.14, Y_QUADRO - 0.07, Z_T - 0.004), (x + 0.14, Y_QUADRO + 0.07, Z_T + 0.085), M["borracha"], 0.014, 2))

    # Nome e emblema.
    alt_nome = 1.12
    comp = alt_nome * M["proporcao_nome"]
    z0 = 0.10
    for lado in (1, -1):
        quad_lateral(det, lado, z0, z0 + comp, 1.42, 1.42 + alt_nome, M["nome"])
        quad_lateral(det, lado, 10.45, 10.45 + 1.30, 0.86, 0.86 + 1.30, M["emblema"])
    print("nome: %.2f m" % comp)
    a, b = bl(-0.62, 1.42, Z_F - 0.005), bl(0.62, 2.66, Z_F - 0.005)
    det.quad_frontal(a[0], b[0], a[2], b[2], a[1], M["emblema"])
    return partes


def porta(M, lado):
    """Uma porta, com a origem no pino da dobradiça."""
    det = Malha("det_porta")
    partes = []
    y0, y1 = Y_PISO + 0.024, Y_TOPO - 0.118
    xa, xb = 0.006, X_FORRO - 0.036
    z0, z1 = Z_T - 0.052, Z_T - 0.004
    cx = lambda a, b: sorted((lado * a, lado * b))
    a, b = cx(xa, xb)
    partes.append(caixa_corpo("folha", (a + 0.004, y0 + 0.004, z0), (b - 0.004, y1 - 0.004, z1 - 0.008), M["branco"], 0.0))
    # Moldura em volta da folha e duas travessas.
    for pa, pb, qa, qb in ((xa, xa + 0.05, y0, y1), (xb - 0.05, xb, y0, y1)):
        a, b = cx(pa, pb)
        partes.append(caixa_corpo("moldura", (a, qa, z0 - 0.002), (b, qb, z1 + 0.002), M["aluminio"], 0.004))
    for y in (y0, y1 - 0.05):
        a, b = cx(xa + 0.05, xb - 0.05)
        partes.append(caixa_corpo("moldura", (a, y, z0 - 0.002), (b, y + 0.05, z1 + 0.002), M["aluminio"], 0.004))
    a, b = cx(0.0, 0.016)
    partes.append(caixa_corpo("vedacao", (a, y0 + 0.01, z0 + 0.004), (b, y1 - 0.01, z1 + 0.006), M["borracha"], 0.0))
    # Dobradiças: a tira na porta e o pino no canto.
    for y in (y0 + 0.16, y0 + 0.85, y1 - 0.85, y1 - 0.16):
        a, b = cx(xb - 0.20, DOBRADICA[0])
        partes.append(caixa_corpo("dobradica", (a, y - 0.035, z1 + 0.001), (b, y + 0.035, z1 + 0.014), M["aco"], 0.003))
        partes.append(cilindro_corpo("pino", (lado * DOBRADICA[0], y, DOBRADICA[1] - 0.014), 0.017, 0.11, "Y", M["aco"], 8))
    # Dois varões por porta, com as guias, os cames e a alavanca.
    z_varao = Z_T + 0.022
    for i, x in enumerate((0.24, 0.80)):
        partes.append(cilindro_corpo("varao", (lado * x, (y0 + y1) / 2, z_varao), 0.015, y1 - y0 + 0.07, "Y", M["aco"], 8))
        for y in (y0 + 0.10, y0 + 0.62, y0 + 1.25, y1 - 0.62, y1 - 0.10):
            partes.append(caixa_corpo("guia", (lado * x - 0.04, y - 0.022, z1 - 0.004), (lado * x + 0.04, y + 0.022, z_varao + 0.004), M["aco_escuro"], 0.004))
        y = y0 + 0.78 + 0.13 * i
        a, b = cx(x - 0.01, x + 0.36 if i == 0 else x - 0.36)
        partes.append(caixa_corpo("alavanca", (a, y - 0.017, z_varao + 0.002), (b, y + 0.017, z_varao + 0.017), M["aco"], 0.004))
        fim = lado * (x + 0.33 if i == 0 else x - 0.33)
        partes.append(caixa_corpo("trava", (fim - 0.035, y - 0.05, z1), (fim + 0.035, y + 0.028, z_varao + 0.004), M["aco_escuro"], 0.005))
    # Faixas baixas, que continuam as da lateral, e o adesivo.
    for ya, yb, m in ((0.60, 0.90, "faixa_escura"), (0.95, 1.12, "faixa_azul"), (1.17, 1.26, "faixa_laranja")):
        a, b = cx(xa + 0.05, xb - 0.05)
        p, q = bl(a, ya, z1 - 0.004), bl(b, yb, z1 - 0.004)
        det.quad_traseiro(p[0], q[0], p[2], q[2], p[1], M[m])
    if lado == 1:
        p, q = bl(0.28, 1.66, z1 - 0.003), bl(0.76, 1.66 + 0.48 * 35 / 92, z1 - 0.003)
        det.quad_traseiro(p[0], q[0], p[2], q[2], p[1], M["aviso"])
    else:
        p, q = bl(-0.76, 1.50, z1 - 0.003), bl(-0.28, 1.98, z1 - 0.003)
        det.quad_traseiro(p[0], q[0], p[2], q[2], p[1], M["emblema"])
    partes.append(det.objeto())
    ob = unir("porta_" + ("d" if lado == 1 else "e"), partes)
    h = bl(lado * DOBRADICA[0], 0.0, DOBRADICA[1])
    ob.data.transform(Matrix.Translation((-h[0], -h[1], -h[2])))
    ob.location = h
    return ob


# ================================================================ carga

def bloco(malha, a, b, m, nu, nv, topo=None):
    """Caixa texturizada: nu × nv repetições na largura (a profundidade segue a
    proporção)."""
    (xa, ya, za), (xb, yb, zb) = a, b
    prof = max(1, round(nu * (zb - za) / (xb - xa)))
    lados = [([(xa, ya, zb), (xb, ya, zb), (xb, yb, zb), (xa, yb, zb)], nu), ([(xb, ya, za), (xa, ya, za), (xa, yb, za), (xb, yb, za)], nu),
             ([(xb, ya, zb), (xb, ya, za), (xb, yb, za), (xb, yb, zb)], prof), ([(xa, ya, za), (xa, ya, zb), (xa, yb, zb), (xa, yb, za)], prof)]
    for q, n in lados:
        malha.face([bl(*p) for p in q], m, [(0, 0), (n, 0), (n, nv), (0, nv)])
    malha.face([bl(*p) for p in ((xa, yb, zb), (xb, yb, zb), (xb, yb, za), (xa, yb, za))], topo or m, [(0, 0), (nu, 0), (nu, prof), (0, prof)])


def palete(M, malha, x, z, tipo, rng):
    """Um palete de 1,14 × 1,00 m com a carga por cima (1 t)."""
    partes = []
    y = Y_PISO + 0.014
    lx, lz = 0.57, 0.50
    for dx in (-lx + 0.06, 0.0, lx - 0.06):
        partes.append(caixa_corpo("pe_palete", (x + dx - 0.05, y, z - lz), (x + dx + 0.05, y + 0.10, z + lz), M["madeira"]))
    for k in range(5):
        zc = z - lz + 0.07 + k * (2 * lz - 0.14) / 4
        partes.append(caixa_corpo("ripa", (x - lx, y + 0.10, zc - 0.07), (x + lx, y + 0.125, zc + 0.07), M["madeira"]))
    y += 0.126
    if tipo == "papelao":
        fiadas = int(rng.integers(4, 6))
        h = 0.36
        bloco(malha, (x - 0.55, y, z - 0.48), (x + 0.55, y + h * fiadas, z + 0.48), M["papelao"], 3, fiadas)
        for dx in (-0.28, 0.28):
            for zz in (z - 0.484, z + 0.484):
                partes.append(caixa_corpo("cinta", (x + dx - 0.012, y, zz - 0.003), (x + dx + 0.012, y + h * fiadas, zz + 0.003), M["cinta"]))
            partes.append(caixa_corpo("cinta", (x + dx - 0.012, y + h * fiadas, z - 0.484), (x + dx + 0.012, y + h * fiadas + 0.005, z + 0.484), M["cinta"]))
    elif tipo == "sacos":
        n = int(rng.integers(3, 5))
        for k in range(n):
            r = 0.012 * (k % 2)
            bloco(malha, (x - 0.55 + r, y + 0.30 * k, z - 0.48 + r), (x + 0.55 - r, y + 0.30 * (k + 1), z + 0.48 - r), M["sacos"], 1, 1)
    elif tipo == "engradado":
        fiadas = int(rng.integers(4, 6))
        bloco(malha, (x - 0.54, y, z - 0.48), (x + 0.54, y + 0.30 * fiadas, z + 0.48), M["engradado"], 3, fiadas)
    else:
        for dx in (-0.285, 0.285):
            for dz in (-0.245, 0.245):
                partes.append(cilindro_corpo("tambor", (x + dx, y + 0.44, z + dz), 0.238, 0.88, "Y", M["tambor"], 12))
                for yy in (0.30, 0.58):
                    partes.append(cilindro_corpo("anel", (x + dx, y + yy, z + dz), 0.246, 0.03, "Y", M["tambor"], 12))
                partes.append(cilindro_corpo("tampa", (x + dx, y + 0.885, z + dz), 0.19, 0.012, "Y", M["aco"], 12))
    return partes


def paletes(M):
    rng = np.random.default_rng(21)
    tipos = ["papelao", "sacos", "papelao", "engradado", "tambor"]
    for i in range(FILEIRAS):
        z = Z_F + 0.12 + PASSO_PALETE * (i + 0.5)
        m = Malha("carga_palete")
        partes = []
        for k, x in enumerate((-0.59, 0.59)):
            partes += palete(M, m, x, z + 0.02 * (k - 0.5), tipos[(i * 2 + k * 3 + i // 3) % 5], rng)
        if m.bm.faces:
            partes.append(m.objeto())
        unir("paletes_%d" % (i + 1), partes)


# ================================================================ chassi

def embaixo(M):
    """Caixas de ferramentas, tanques de ar, estepe e mangueiras."""
    partes = []
    for lado, za, zb in ((1, 2.95, 4.15), (-1, 2.95, 3.85)):
        a, b = sorted((lado * 0.66, lado * 1.19))
        partes.append(caixa_corpo("ferramentas", (a, -0.55, za), (b, -0.03, zb), M["pintura"], 0.02, 2))
        a, b = sorted((lado * 1.185, lado * 1.205))
        partes.append(caixa_corpo("tampa_ferramentas", (a, -0.50, za + 0.05), (b, -0.08, zb - 0.05), M["pintura"], 0.006, 2))
        a, b = sorted((lado * 1.20, lado * 1.222))
        zc = (za + zb) / 2
        partes.append(caixa_corpo("fecho", (a, -0.31, zc - 0.05), (b, -0.25, zc + 0.05), M["aco"], 0.004))
        for z in (za + 0.15, zb - 0.15):
            a, b = sorted((lado * 0.72, lado * 1.12))
            partes.append(caixa_corpo("suporte_caixa", (a, -0.05, z - 0.03), (b, Y_QUADRO + 0.02, z + 0.03), M["chassi_pintado"]))
    for z in (4.75, 5.55):
        partes.append(cilindro_corpo("tanque_ar", (-0.86, -0.20, z), 0.125, 0.66, "Z", M["aluminio"], 18))
        for dz in (-0.18, 0.18):
            partes.append(caixa_corpo("suporte_ar", (-0.89, -0.10, z + dz - 0.02), (-0.83, Y_QUADRO + 0.02, z + dz + 0.02), M["chassi_pintado"]))
    # Dois estepes deitados sob o quadro, num berço de tubo.
    for z in (5.15, 6.35):
        estepe = comum.roda("estepe", Vector((0, 0, 0)), 1, mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
                            mat_interno=M["chassi"], largura=0.24, raio_aro=0.30, lados=20, mat_flanco=M["flanco"])
        estepe.rotation_euler = (0, math.radians(90), 0)
        estepe.location = bl(0.72, -0.18, z)
        partes.append(estepe)
        for dz in (-0.22, 0.22):
            partes.append(tubo_corpo("berco_estepe", [(0.50, Y_QUADRO, z + dz), (0.50, -0.325, z + dz), (1.19, -0.325, z + dz), (1.23, Y_QUADRO, z + dz)], 0.016, M["aco_escuro"], 6, plano=(0, 1, 0)))
    return partes


def construir():
    M = materiais()
    det = Malha("detalhes")
    partes = []
    partes += carreta.longarinas(M, Z_F + 0.05, Z_T - 0.10, Y_QUADRO, 0.0, Y_VIGA)
    partes += carreta.pino_rei(M, Z_F + 0.06)
    for i in range(25):
        z = Z_F + 0.22 + (Z_T - Z_F - 0.40) * i / 24
        partes.append(caixa_corpo("travessa", (-W + 0.02, Y_QUADRO, z - 0.03), (W - 0.02, Y_PISO - 0.035, z + 0.03), M["chassi_pintado"]))
    partes += caixa_do_bau(M, det)
    partes += embaixo(M)
    partes += carreta.eixos(M, EIXOS, Y_RODA, Y_VIGA)
    partes += carreta.para_lamas(M, EIXOS, Y_RODA)
    partes += carreta.traseira(M, det, Z_T, Y_QUADRO - 0.01)
    partes.append(caixa_corpo("suporte_placa", (-0.21, -0.26, Z_T - 0.085), (0.21, -0.09, Z_T - 0.065), M["chassi"], 0.004))
    a, b = bl(-0.20, -0.245, Z_T - 0.061), bl(0.20, -0.11, Z_T - 0.061)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["placa"])

    # Luzes: âmbar ao longo do trilho de baixo e, no alto, na frente e atrás.
    for z in (0.6, 3.0, 5.4, 7.8, 10.2):
        partes += dos_dois_lados("luz_lateral", W + 0.006, W + 0.030, Y_PISO - 0.085, Y_PISO - 0.025, z - 0.05, z + 0.05, M["ambar"], 0.006)
    for x in (-0.95, -0.16, 0.0, 0.16, 0.95):
        partes.append(caixa_corpo("luz_frente", (x - 0.05, Y_TOPO - 0.06, Z_F - 0.034), (x + 0.05, Y_TOPO - 0.01, Z_F - 0.004), M["ambar"], 0.006))
        partes.append(caixa_corpo("luz_tras", (x - 0.05, Y_TOPO - 0.075, Z_T - 0.012), (x + 0.05, Y_TOPO - 0.025, Z_T + 0.014), M["vermelho"], 0.006))
    # Tomadas de ar e de luz na frente.
    for x, m in ((-0.30, "vermelho"), (-0.18, "pintura"), (0.22, "aco")):
        partes.append(cilindro_corpo("tomada", (x, 0.13, Z_F - 0.03), 0.028, 0.05, "Z", M[m], 10))

    partes.append(det.objeto())
    unir("carroceria", partes)
    porta(M, 1)
    porta(M, -1)
    paletes(M)
    carreta.pes_de_apoio(M, 2.2, y_topo=Y_QUADRO + 0.02)
    carreta.rodas(M, EIXOS, Y_RODA)

    carreta.colisao("caixa", (-W, Y_QUADRO, Z_F), (W, Y_TOPO + 0.05, Z_T))
    carreta.colisao("chassi", (-0.52, Y_VIGA, 1.9), (0.52, Y_QUADRO, Z_T - 0.1))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    carreta.exportar(NOME)
    if "--previa" in args:
        carreta.deslocar(dy=(Z_F + Z_T) / 2)
        comum.previa(NOME, 14.0, alvo_z=1.9)
