"""Gera o Tetsuyama Raichō, o baú refrigerado pequeno da Tetsuyama.

Caminhão leve japonês de cabine avançada ("cara-chata") de 1988, mais novo e
mais estreito que o Kame: cabine de cantos arredondados, azul-gelo, com o
painel preto de TETSUYAMA entre os faróis retangulares e o para-choque preto.
Atrás, o baú frigorífico branco de paredes grossas, com cantoneiras de
alumínio, a faixa azul, REFRIGERADO e os flocos de neve dos dois lados, a
máquina de frio em cima da cabine, na frente do baú, e duas portas com
varões atrás. Embaixo, os protetores laterais, o tanque e o rodado duplo.
Estilo PS2.

O jogo mexe em alguns objetos do .glb:
  porta_e, porta_d      as portas, com a origem na dobradiça: giram em torno do
                        eixo vertical até encostar na lateral (ABERTURA graus)
  paletes_1, paletes_2  uma fileira de dois paletes cada, da frente para trás:
                        aparecem conforme carrega (CargaPaletes)
  ventoinha             a hélice da máquina de frio, com a origem no eixo
                        (o jogo a gira em torno do eixo da frente)

    blender --background --python ferramentas/blender/carros/gerar_tetsuyama_raicho.py [-- --previa]
    python3 ferramentas/blender/carros/gerar_tetsuyama_raicho.py [-- --previa]

Saída: assets/modelos/carros/tetsuyama_raicho.glb
"""

import math
import os
import sys
from functools import partial

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=1.45, eixo_tras=-1.40, raio_roda=0.35)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import caminhao  # noqa: E402

cilindro = partial(comum.cilindro, suave=True)   # tudo o que é redondo, sem facetas

NOME = "tetsuyama_raicho"
COR_PINTURA = (0.58, 0.74, 0.86)    # azul-gelo
AZUL = (0.06, 0.24, 0.52)
CELESTE = (0.42, 0.70, 0.90)
RODA_X = 0.74
DUPLA = 0.20
W = 0.86                            # meia largura da cabine
Y_CAB_T = 0.80
Y_CAB_F = 2.08
Z_CAB_B = 0.55
Z_JANELA = 1.30
Z_TETO = 2.06
# o baú
W_BAU = 0.99
Y_BAU_F = 0.70
Y_BAU_T = -2.30
Z_BAU_B = 0.86
Z_BAU_T = 2.86
PAREDE = 0.07                       # isolamento das paredes
Z_PISO = 1.00                       # o assoalho, por dentro
ABERTURA = 267.0
FILEIRAS = 2
PASSO = 1.30


def meio_carga():
    """O meio da carga, ao longo do caminhão (Y)."""
    return ((Y_BAU_F - PAREDE) + (Y_BAU_T + 0.06)) / 2


# ------------------------------------------------------------------ texturas

def tex_nome():
    """RAICHŌ, em azul, para a porta (o mácron é um traço reto sobre o O)."""
    img = tex_letreiro("RAICHO", 3, AZUL)
    til(img, 5, 3, (*AZUL, 1.0))
    return img


def tex_painel():
    """Painel da frente: grade de frisos com TETSUYAMA no meio."""
    w, h = 256, 64
    img = nova_img(w, h, (0.05, 0.05, 0.06))
    for y in range(6, h - 4, 7):
        ret(img, 6, y, w - 6, y + 3, (0.20, 0.21, 0.23))
    x = (w - largura_texto("TETSUYAMA", 2, 2)) // 2
    ret(img, x - 8, 22, x + largura_texto("TETSUYAMA", 2, 2) + 8, 42, (0.05, 0.05, 0.06))
    texto(img, "TETSUYAMA", x, 25, 2, (0.86, 0.87, 0.90), 2)
    return img


def tex_farol():
    """Farol retangular canelado, com o pisca âmbar na ponta de fora (u = 0)."""
    w, h = 128, 64
    img = nova_img(w, h, (0.05, 0.05, 0.06))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx > 30) & (xx < w - 4) & (yy > 4) & (yy < h - 4)
    base = 0.72 + 0.22 * (1 - yy / h)
    for c, k in enumerate((0.95, 0.96, 1.0)):
        img[..., c][lente] = (base * k)[lente]
    img[lente & (xx % 7 == 0), :3] *= 0.82
    img[np.hypot((xx - 80) / 1.4, yy - 26) < 10, :3] = 1.0
    ret(img, 4, 4, 27, h - 4, (0.92, 0.42, 0.05))
    return img


def floco(img, cx, cy, r, cor, grossura=3):
    """Floco de neve de seis braços, com os galhinhos."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float32)
    for k in range(6):
        a = math.radians(90 + 60 * k)
        dx, dy = math.cos(a), -math.sin(a)
        for t0, t1, s in ((0.0, 1.0, 0), (0.45, 0.72, 1), (0.45, 0.72, -1), (0.70, 0.88, 1), (0.70, 0.88, -1)):
            if s == 0:
                ax, ay, bx, by = cx, cy, cx + dx * r, cy + dy * r
            else:
                b = math.radians(90 + 60 * k + 40 * s)
                ax, ay = cx + dx * r * t0, cy + dy * r * t0
                bx, by = ax + math.cos(b) * r * (t1 - t0), ay - math.sin(b) * r * (t1 - t0)
            vx, vy = bx - ax, by - ay
            t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / (vx * vx + vy * vy), 0, 1)
            d = np.hypot(xx - (ax + t * vx), yy - (ay + t * vy))
            img[d < grossura, :3] = cor


def tex_lateral():
    """A lateral do baú: branco, a faixa celeste embaixo com o filete azul,
    REFRIGERADO e um floco em cada ponta."""
    w, h = 768, 512
    img = nova_img(w, h, (0.93, 0.94, 0.95))
    yy, xx = np.mgrid[0:h, 0:w]
    # frisos verticais das chapas, bem leves
    img[(xx % 96) < 2, :3] *= 0.93
    ret(img, 0, int(h * 0.74), w, int(h * 0.90), CELESTE)
    ret(img, 0, int(h * 0.71), w, int(h * 0.73), AZUL)
    ret(img, 0, int(h * 0.92), w, int(h * 0.94), AZUL)
    txt = "REFRIGERADO"
    e = 7
    x = (w - largura_texto(txt, e)) // 2
    texto(img, txt, x, int(h * 0.42), e, AZUL)
    for cx in (70, w - 70):
        floco(img, cx, int(h * 0.50), 52, CELESTE, 5)
    return np.clip(img, 0, 1)


def tex_maquina():
    """A frente da máquina de frio: chapa com venezianas e a marca."""
    w, h = 256, 128
    img = nova_img(w, h, (0.88, 0.89, 0.90))
    for y in range(10, 40, 6):
        ret(img, 150, y, 246, y + 3, (0.55, 0.56, 0.58))
    x = 150
    texto(img, "FRIO", x + 4, 56, 4, AZUL)
    ret(img, 150, 96, 246, 104, CELESTE)
    return img


def tex_papelao():
    """Caixas de papelão de congelados: fita e o floco azul."""
    n = 128
    rng = np.random.default_rng(8)
    img = nova_img(n, n, (0.74, 0.60, 0.42))
    img[..., :3] *= (0.97 + 0.05 * rng.random((n, 1)))[..., None]
    for a, b in ((0, 3), (n - 3, n)):
        ret(img, a, 0, b, n, (0.45, 0.33, 0.20))
        ret(img, 0, a, n, b, (0.45, 0.33, 0.20))
    ret(img, 0, n // 2 - 6, n, n // 2 + 6, (0.82, 0.71, 0.52))
    floco(img, 32, 32, 18, (0.15, 0.35, 0.70), 2)
    return img


def tex_isopor():
    """Caixas de isopor brancas, com a tampa e a etiqueta."""
    n = 64
    img = nova_img(n, n, (0.92, 0.92, 0.90))
    ret(img, 0, 0, n, 6, (0.84, 0.84, 0.82))
    ret(img, 0, n - 2, n, n, (0.70, 0.70, 0.68))
    ret(img, 0, 0, 2, n, (0.78, 0.78, 0.76))
    ret(img, 20, 24, 44, 40, (0.95, 0.95, 0.95))
    ret(img, 22, 26, 42, 30, (0.85, 0.15, 0.10))
    return img


# ------------------------------------------------------------------ peças

def com_origem(ob, pivo):
    """Põe a origem do objeto em `pivo`, sem tirá-lo do lugar."""
    ob.data.transform(Matrix.Translation(-Vector(pivo)))
    ob.location = Vector(pivo)
    return ob


def bloco(malha, a, b, m, nu, nv):
    """Caixa texturizada entre os cantos a e b: nu × nv repetições nos lados."""
    (xa, ya, za), (xb, yb, zb) = a, b
    prof = max(1, round(nu * (yb - ya) / (xb - xa)))
    malha.face([(xa, ya, za), (xb, ya, za), (xb, ya, zb), (xa, ya, zb)], m, [(0, 0), (nu, 0), (nu, nv), (0, nv)])
    malha.face([(xb, yb, za), (xa, yb, za), (xa, yb, zb), (xb, yb, zb)], m, [(0, 0), (nu, 0), (nu, nv), (0, nv)])
    malha.face([(xb, ya, za), (xb, yb, za), (xb, yb, zb), (xb, ya, zb)], m, [(0, 0), (prof, 0), (prof, nv), (0, nv)])
    malha.face([(xa, yb, za), (xa, ya, za), (xa, ya, zb), (xa, yb, zb)], m, [(0, 0), (prof, 0), (prof, nv), (0, nv)])
    malha.face([(xa, ya, zb), (xb, ya, zb), (xb, yb, zb), (xa, yb, zb)], m, [(0, 0), (nu, 0), (nu, prof), (0, prof)])


def palete(M, malha, x, y, tipo):
    """Um palete de 1,14 × 0,84 m com a carga por cima (até 750 kg)."""
    partes = []
    z = Z_PISO + 0.012
    lx, ly = 0.42, 0.57
    for dx in (-lx + 0.05, 0.0, lx - 0.05):
        partes.append(caixa("pe_palete", (x + dx - 0.045, y - ly, z), (x + dx + 0.045, y + ly, z + 0.09), M["madeira"], 0.0))
    for k in range(5):
        yc = y - ly + 0.07 + k * (2 * ly - 0.14) / 4
        partes.append(caixa("ripa", (x - lx, yc - 0.06, z + 0.09), (x + lx, yc + 0.06, z + 0.112), M["madeira"], 0.0))
    z += 0.113
    if tipo == "papelao":
        bloco(malha, (x - 0.40, y - 0.54, z), (x + 0.40, y + 0.54, z + 1.20), M["papelao"], 2, 4)
        for dx in (-0.20, 0.20):
            partes.append(caixa("cinta", (x + dx - 0.012, y - 0.545, z + 1.20), (x + dx + 0.012, y + 0.545, z + 1.205), M["cinta"], 0.0))
    else:
        bloco(malha, (x - 0.40, y - 0.54, z), (x + 0.40, y + 0.54, z + 1.08), M["isopor"], 2, 4)
    return partes


def paletes(M):
    for i in range(FILEIRAS):
        y = meio_carga() + PASSO * ((FILEIRAS - 1) * 0.5 - i)
        m = Malha("carga_palete")
        partes = []
        for k, x in enumerate((-0.44, 0.44)):
            partes += palete(M, m, x, y, ("papelao", "isopor")[(i + k) % 2])
        partes.append(m.objeto())
        unir("paletes_%d" % (i + 1), partes)


def porta(M, lado):
    """Uma porta de trás, com a origem no pino da dobradiça."""
    partes = []
    det = Malha("det_porta")
    xa, xb = 0.004, W_BAU - 0.055
    z0, z1 = Z_BAU_B + 0.06, Z_BAU_T - 0.07
    y0, y1 = Y_BAU_T - 0.055, Y_BAU_T - 0.008
    cx = lambda a, b: sorted((lado * a, lado * b))
    a, b = cx(xa, xb)
    partes.append(caixa("folha", (a, y0, z0), (b, y1, z1), M["bau"], 0.006))
    a, b = cx(0.0, 0.018)
    partes.append(caixa("vedacao", (a, y0 - 0.004, z0 + 0.01), (b, y1, z1 - 0.01), M["borracha"], 0.0))
    for z in (z0 + 0.20, (z0 + z1) / 2, z1 - 0.20):
        a, b = cx(xb - 0.16, W_BAU - 0.012)
        partes.append(caixa("dobradica", (a, y0 - 0.014, z - 0.03), (b, y0, z + 0.03), M["inox"], 0.002))
    x = lado * 0.30
    partes.append(cilindro("varao", (x, y0 - 0.035, (z0 + z1) / 2), 0.014, z1 - z0 + 0.10, "Z", M["inox"], 8))
    for z in (z0 + 0.10, (z0 + z1) / 2, z1 - 0.10):
        partes.append(caixa("guia", (x - 0.035, y0 - 0.055, z - 0.02), (x + 0.035, y0, z + 0.02), M["inox"], 0.003))
    zm = z0 + 0.85
    a, b = cx(0.30, 0.62)
    partes.append(caixa("alavanca", (a, y0 - 0.06, zm - 0.015), (b, y0 - 0.045, zm + 0.015), M["inox"], 0.003))
    if lado == 1:
        det.quad_traseiro(0.40, 0.80, z1 - 0.62, z1 - 0.22, y0 - 0.002, M["floco"])
    partes.append(det.objeto())
    ob = unir("porta_" + ("d" if lado == 1 else "e"), partes)
    return com_origem(ob, (lado * (W_BAU - 0.012), y0 - 0.008, Z_BAU_B))


def ventoinha(M, y, z):
    """A hélice de cinco pás, com a origem no eixo, de frente para +Y."""
    m = Malha("ventoinha")
    for k in range(5):
        a = 2 * math.pi * k / 5
        pts = []
        for r, da in ((0.04, -0.20), (0.17, -0.16), (0.19, 0.10), (0.04, 0.30)):
            pts.append((r * math.cos(a + da), y + 0.012 * math.sin(a * 3 + da), z + r * math.sin(a + da)))
        m.face(pts, M["chassi"])
        m.face(pts[::-1], M["chassi"])
    ob = m.objeto()
    cubo = cilindro("cubo_ventoinha", (0, y, z), 0.045, 0.05, "Y", M["aco"], 12)
    return com_origem(unir("ventoinha", [ob, cubo]), (0, y, z))


def construir():
    pasta = pasta_temporaria()
    T = {
        "painel": salvar_png("raicho_painel", tex_painel(), pasta),
        "farol": salvar_png("raicho_farol", tex_farol(), pasta),
        "lateral": salvar_png("raicho_lateral", tex_lateral(), pasta),
        "maquina": salvar_png("raicho_maquina", tex_maquina(), pasta),
        "papelao": salvar_png("raicho_papelao", tex_papelao(), pasta),
        "isopor": salvar_png("raicho_isopor", tex_isopor(), pasta),
        "zebrado": salvar_png("raicho_zebrado", caminhao.tex_zebrado((0.05, 0.05, 0.05), (0.95, 0.75, 0.10)), pasta),
        "lanterna": salvar_png("raicho_lanterna", caminhao.tex_lanterna(), pasta),
        "placa": salvar_png("raicho_placa", tex_placa("IHT-1988"), pasta),
        "nome": salvar_png("raicho_letreiro", tex_nome(), pasta),
        "roda": salvar_png("raicho_roda", caminhao.tex_roda((0.82, 0.82, 0.82), 0.22, 6, fina=True), pasta),
        "pneu": salvar_png("raicho_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("raicho_flanco", tex_flanco("ASFALTEC CARGA 700-15"), pasta),
    }
    flocos = nova_img(128, 128, (0, 0, 0, 0))
    floco(flocos, 64, 64, 56, AZUL, 5)
    flocos[..., 3] = (flocos[..., 2] > 0.3).astype(np.float32)
    T["floco"] = salvar_png("raicho_floco", flocos, pasta)
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.08, aspereza_pintura=0.40)
    M.update({
        "painel": material("painel", (1, 1, 1), 0.3, 0.4, T["painel"]),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "bau": material("bau_branco", (0.92, 0.93, 0.94), 0.15, 0.35),
        "lateral": material("bau_lateral", (1, 1, 1), 0.15, 0.35, T["lateral"]),
        "maquina": material("maquina_frio", (1, 1, 1), 0.2, 0.4, T["maquina"]),
        "floco": material("floco", (1, 1, 1), 0.1, 0.4, T["floco"], recorte=True),
        "aluminio": material("aluminio", (0.74, 0.75, 0.77), 0.9, 0.3),
        "inox": material("inox", (0.80, 0.81, 0.83), 1.0, 0.2),
        "piso_bau": material("piso_bau", (0.50, 0.52, 0.55), 0.7, 0.5),
        "forro": material("forro", (0.86, 0.88, 0.90), 0.05, 0.5),
        "madeira": material("madeira_palete", (0.60, 0.46, 0.30), 0.0, 0.85),
        "papelao": material("papelao", (1, 1, 1), 0.0, 0.85, T["papelao"]),
        "isopor": material("isopor", (1, 1, 1), 0.0, 0.7, T["isopor"]),
        "cinta": material("cinta", (0.15, 0.35, 0.70), 0.0, 0.6),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, T["zebrado"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (0.92, 0.42, 0.05), 0.1, 0.2, emissao=0.5),
        "vermelho": material("luz_vermelha", (0.65, 0.02, 0.02), 0.1, 0.2, emissao=0.3),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_raicho", (1, 1, 1), 0.3, 0.3, T["nome"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.4, 0.4, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "aco": material("aco_cinza", (0.30, 0.30, 0.32), 0.6, 0.45),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.12, 0.16, 0.20), 0.0, 0.9),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi e eixos
    partes += caixa_lados("longarina", 0.34, 0.40, Y_BAU_T + 0.10, Y_CAB_F - 0.15, 0.40, 0.56, M["chassi"], 0.0)
    for y in (-2.0, -1.0, 0.0, 0.9, 1.9):
        partes.append(caixa("travessa", (-0.34, y - 0.04, 0.43), (0.34, y + 0.04, 0.53), M["chassi"], 0.0))
    partes.append(cilindro("eixo_t", (0, EIXO_TRAS, RAIO_RODA), 0.06, 2 * RODA_X - 0.2, "X", M["chassi"], 8))
    partes.append(cilindro("diferencial", (0, EIXO_TRAS, RAIO_RODA), 0.15, 0.22, "Y", M["chassi"], 12))
    partes.append(cilindro("cardan", (0, (EIXO_TRAS + 1.0) / 2, 0.40), 0.035, 1.0 - EIXO_TRAS - 0.3, "Y", M["chassi"], 8))
    for lado in (1, -1):
        partes.append(caixa("feixe_t", (lado * 0.37 - 0.035, EIXO_TRAS - 0.45, 0.42), (lado * 0.37 + 0.035, EIXO_TRAS + 0.45, 0.47), M["chassi"], 0.0))

    # ---------------------------------------------- cabine avançada, de cantos redondos
    perfil_baixo = sem_repetidos([
        (Y_CAB_T, Z_CAB_B), (Y_CAB_T, Z_JANELA), (Y_CAB_F - 0.03, Z_JANELA), (Y_CAB_F + 0.01, 1.12), (Y_CAB_F + 0.01, 0.66), (Y_CAB_F - 0.06, Z_CAB_B),
    ] + arco_caixa(EIXO_DIANT, 0.42, Z_CAB_B, pontos=11, expoente=2.4) + [(Y_CAB_T + 0.05, Z_CAB_B)])

    def arredondar(co):
        # os cantos da frente viram em curva, vistos de cima
        if co.y > Y_CAB_F - 0.20:
            k = (co.y - (Y_CAB_F - 0.20)) / 0.21
            co.x *= 1.0 - 0.07 * k * k
        return co
    cabine_baixa = solido_extrudado("cabine_baixa", perfil_baixo, -W, W, M["pintura"], chanfro=0.07, segmentos=3, ajuste=arredondar, tampas_retas=True)
    partes.append(cabine_baixa)
    sup_baixa = Superficie(cabine_baixa)
    cab = Cabine(Z_JANELA, Z_TETO, W, W - 0.07)
    para_brisa = [(Y_CAB_F - 0.03, Z_JANELA), (Y_CAB_F - 0.13, 1.96)]
    curva = []
    y, z = para_brisa[1]
    for g in (35, 60, 82):
        y, z = y - 0.05 * math.sin(math.radians(g)), z + 0.05 * math.cos(math.radians(g))
        curva.append((y, z))
    cab_alta = cab.solido(para_brisa + curva + [(Y_CAB_T + 0.02, Z_TETO), (Y_CAB_T, Z_JANELA)], M["pintura"], chanfro=0.08, limitar=False)
    partes.append(cab_alta)
    sup_alta = Superficie(cab_alta)
    vid = Malha("vidros")
    cab.vidro_inclinado(vid, *para_brisa, 0.04, 0.05, M["vedacao"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.06, 0.07, M["vidro"], 0.008, True)
    for jan in ([(1.98, 1.36), (1.92, 1.92), (1.36, 1.92), (1.36, 1.36)],
                [(1.28, 1.46), (1.28, 1.92), (0.92, 1.92), (0.92, 1.46)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.012, M["vedacao"], 0.012, 0.007)
    sup_baixa.friso_lateral(det, [(1.32, 1.295), (1.32, 1.06), (2.00, 1.06)], 0.010, M["junta"], desloc=0.002, passos=14)
    sup_alta.friso_lateral(det, [(1.32, 1.305), (1.32, 1.95)], 0.010, M["junta"], desloc=0.002, passos=10)
    # a faixa azul da porta e o nome
    sup_baixa.friso_lateral(det, [(Y_CAB_T + 0.04, 1.18), (Y_CAB_F - 0.12, 1.18)], 0.05, M["cinta"], desloc=0.003, passos=8)
    sup_baixa.placa_lateral(det, 1.42, 1.86, 0.98, 1.10, M["nome"], desloc=0.004, divisoes=(2, 1), legivel=True)
    cab.vidro_inclinado(vid, (Y_CAB_T, Z_JANELA), (Y_CAB_T + 0.02, Z_TETO), 0.20, 0.40, M["vidro"], 0.008, False)
    partes.append(vid.objeto())

    def na_frente(malha, x0, x1, z0, z1, m, nx=2, nz=4, espelhar=False):
        xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
        zs = [z0 + (z1 - z0) * j / nz for j in range(nz + 1)]
        for i in range(nx):
            for j in range(nz):
                cantos = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
                pts = []
                for x, zz in cantos:
                    loc, nor, _, _ = sup_baixa.arvore.ray_cast(Vector((x, 6.0, zz)), Vector((0, -1, 0)))
                    pts.append(tuple(loc + nor * 0.003))
                uvs = [((x1 - x) / (x1 - x0), (zz - z0) / (z1 - z0)) for x, zz in cantos]
                if espelhar:
                    uvs = [(1 - u, v) for u, v in uvs]
                malha.face(pts[::-1], m, uvs[::-1])
    na_frente(det, -0.46, 0.46, 0.84, 1.08, M["painel"], nx=4)
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.50, lado * 0.78))
        na_frente(far, x0, x1, 0.86, 1.06, M["farol"], espelhar=lado < 0)   # o pisca fica por fora
        # aro cromado, por dentro da máscara dos faróis personalizados
        aro_retangular(det, x0, x1, 0.86, 1.06, Y_CAB_F + 0.013, 0.006, 0.008, M["cromo"])
    # moldura cromada em volta do painel
    aro_retangular(det, -0.46, 0.46, 0.84, 1.08, Y_CAB_F + 0.013, 0.008, 0.012, M["cromo"])
    # para-choque arredondado, com os piscas embutidos e o gancho de reboque
    y_pc = Y_CAB_F + 0.10
    partes.append(solido_extrudado("parachoque_d", [(Y_CAB_F - 0.05, 0.44), (y_pc - 0.03, 0.44), (y_pc, 0.47), (y_pc, 0.59), (y_pc - 0.03, 0.62), (Y_CAB_F - 0.05, 0.62)],
                                   -0.90, 0.90, M["chassi"], chanfro=0.03, segmentos=3, tampas_retas=True, limitar=False))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.58, lado * 0.74))
        aro_retangular(det, x0, x1, 0.50, 0.56, y_pc + 0.001, 0.008, 0.008, M["cromo"])
        det.quad_frontal(x0, x1, 0.50, 0.56, y_pc + 0.002, M["ambar"])
        partes.append(tubo("gancho", [(lado * 0.42, y_pc - 0.06, 0.46), (lado * 0.42, y_pc - 0.05, 0.39), (lado * 0.42, y_pc - 0.01, 0.36), (lado * 0.42, y_pc + 0.03, 0.375), (lado * 0.42, y_pc + 0.04, 0.41)], 0.016, M["aco"], 8))
    partes.append(caixa("suporte_placa", (-0.215, Y_CAB_F + 0.098, 0.46), (0.215, Y_CAB_F + 0.108, 0.61), M["plastico"], 0.004))
    det.quad_frontal(-0.20, 0.20, 0.47, 0.60, Y_CAB_F + 0.111, M["placa"])
    # limpadores: pivô, braço e palheta, deitados no vidro
    y_vid = lambda z: Y_CAB_F - 0.03 - 0.10 * (z - Z_JANELA) / (1.96 - Z_JANELA)
    for x in (-0.44, 0.02):
        partes.append(cilindro("pivo_limpador", (x, y_vid(1.335) + 0.012, 1.335), 0.016, 0.04, "Y", M["chassi"], 10))
        partes.append(tubo("braco_limpador", [(x, y_vid(1.335) + 0.030, 1.335), (x + 0.18, y_vid(1.375) + 0.028, 1.375), (x + 0.26, y_vid(1.39) + 0.022, 1.390)], 0.007, M["chassi"], 5))
        partes.append(tubo("palheta", [(x + 0.04, y_vid(1.385) + 0.016, 1.385), (x + 0.40, y_vid(1.398) + 0.016, 1.398)], 0.009, M["chassi"], 5))
    partes += sup_baixa.peca_lateral("macaneta", 1.38, 1.52, 1.22, 1.26, 0.020, M["cromo"], 0.006)
    partes += sup_alta.peca_lateral("calha", Y_CAB_T + 0.05, Y_CAB_F - 0.36, 1.995, 2.015, 0.020, M["chassi"], 0.004)
    for lado in (1, -1):
        a, b = sorted((lado * (W - 0.14), lado * (W + 0.01)))
        partes.append(caixa("degrau", (a, Y_CAB_T + 0.10, 0.38), (b, 1.02, 0.415), M["aco"], 0.005))
        for k in range(4):
            partes.append(caixa("friso_degrau", (a + 0.02, Y_CAB_T + 0.13 + 0.05 * k, 0.411), (b - 0.02, Y_CAB_T + 0.15 + 0.05 * k, 0.421), M["chassi"], 0.0))
        # retrovisor num arco de tubo
        x = lado * (W + 0.18)
        partes.append(tubo("braco_retrovisor", [(lado * (W - 0.03), 1.95, 1.53), (lado * (W + 0.10), 1.95, 1.47), (x, 1.95, 1.49), (x, 1.95, 1.88), (lado * (W + 0.10), 1.95, 1.90), (lado * (W - 0.04), 1.95, 1.86)], 0.011, M["cromo"], 8, plano=(0, 1, 0)))
        a, b = sorted((lado * (W + 0.15), lado * (W + 0.23)))
        partes.append(solido_extrudado("retrovisor", [(1.89, 1.50), (1.95, 1.52), (1.95, 1.86), (1.89, 1.88)], a, b, M["chassi"], chanfro=0.015, segmentos=2))
        a, b = sorted((lado * (W + 0.162), lado * (W + 0.218)))
        det.quad_traseiro(a, b, 1.53, 1.85, 1.887, M["cromo"])
        # espelho de ponta, para ver o para-choque, no canto da frente
        partes.append(cilindro("espelho_ponta", (lado * (W - 0.02), Y_CAB_F + 0.08, 1.92), 0.06, 0.03, "Y", M["chassi"], 14))
        partes.append(tubo("haste_espelho", [(lado * (W - 0.06), Y_CAB_F - 0.10, 1.90), (lado * (W - 0.02), Y_CAB_F + 0.06, 1.92)], 0.008, M["chassi"], 6))

    # ---------------------------------------------- o baú frigorífico
    partes.append(caixa("contrachassi", (-0.42, Y_BAU_T + 0.12, 0.56), (0.42, Y_BAU_F - 0.08, Z_BAU_B), M["chassi"], 0.0))
    for y in np.linspace(Y_BAU_T + 0.20, Y_BAU_F - 0.15, 6):
        partes.append(caixa("travessa_bau", (-W_BAU + 0.04, float(y) - 0.04, Z_BAU_B - 0.10), (W_BAU - 0.04, float(y) + 0.04, Z_BAU_B), M["chassi"], 0.0))
    # paredes: frente, teto e o piso, com as laterais pintadas pela textura
    partes.append(caixa("frente_bau", (-W_BAU, Y_BAU_F - PAREDE, Z_BAU_B), (W_BAU, Y_BAU_F, Z_BAU_T), M["bau"], 0.012))
    partes.append(caixa("teto_bau", (-W_BAU, Y_BAU_T, Z_BAU_T - PAREDE), (W_BAU, Y_BAU_F, Z_BAU_T), M["bau"], 0.012))
    partes.append(caixa("piso_bau", (-W_BAU, Y_BAU_T, Z_BAU_B), (W_BAU, Y_BAU_F, Z_PISO), M["bau"], 0.0))
    det.face([(-W_BAU + PAREDE, Y_BAU_T + 0.01, Z_PISO + 0.002), (W_BAU - PAREDE, Y_BAU_T + 0.01, Z_PISO + 0.002),
              (W_BAU - PAREDE, Y_BAU_F - PAREDE, Z_PISO + 0.002), (-W_BAU + PAREDE, Y_BAU_F - PAREDE, Z_PISO + 0.002)], M["piso_bau"])
    for lado in (1, -1):
        a, b = sorted((lado * (W_BAU - PAREDE), lado * W_BAU))
        partes.append(caixa("parede_bau", (a, Y_BAU_T, Z_BAU_B), (b, Y_BAU_F, Z_BAU_T), M["bau"], 0.0))
        # forro por dentro e a pintura por fora
        xd = lado * (W_BAU - PAREDE - 0.002)
        q = [(xd, Y_BAU_T + 0.01, Z_PISO), (xd, Y_BAU_F - PAREDE, Z_PISO), (xd, Y_BAU_F - PAREDE, Z_BAU_T - PAREDE), (xd, Y_BAU_T + 0.01, Z_BAU_T - PAREDE)]
        det.face(q if lado < 0 else q[::-1], M["forro"])
        xf = lado * (W_BAU + 0.003)
        q = [(xf, Y_BAU_T + 0.02, Z_BAU_B + 0.02), (xf, Y_BAU_F - 0.02, Z_BAU_B + 0.02), (xf, Y_BAU_F - 0.02, Z_BAU_T - 0.02), (xf, Y_BAU_T + 0.02, Z_BAU_T - 0.02)]
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if lado > 0:   # de fora, a frente fica à direita: U cresce com Y
            det.face(q, M["lateral"], uv)
        else:
            det.face(q[::-1], M["lateral"], [(1, 1), (0, 1), (0, 0), (1, 0)])   # U cresce para trás
    # o teto por dentro
    det.face([(-W_BAU + PAREDE, Y_BAU_F - PAREDE, Z_BAU_T - PAREDE - 0.002), (W_BAU - PAREDE, Y_BAU_F - PAREDE, Z_BAU_T - PAREDE - 0.002),
              (W_BAU - PAREDE, Y_BAU_T + 0.01, Z_BAU_T - PAREDE - 0.002), (-W_BAU + PAREDE, Y_BAU_T + 0.01, Z_BAU_T - PAREDE - 0.002)], M["forro"])
    det.quad_traseiro(-W_BAU + PAREDE, W_BAU - PAREDE, Z_PISO, Z_BAU_T - PAREDE, Y_BAU_F - PAREDE - 0.002, M["forro"])
    # cantoneiras de alumínio e os perfis de cima e de baixo
    for x in (-W_BAU, W_BAU):
        for y in (Y_BAU_T, Y_BAU_F):
            partes.append(caixa("cantoneira", (x - 0.025, y - 0.025, Z_BAU_B), (x + 0.025, y + 0.025, Z_BAU_T + 0.01), M["aluminio"], 0.006))
    for lado in (1, -1):
        for z in (Z_BAU_B, Z_BAU_T - 0.02):
            a, b = sorted((lado * (W_BAU - 0.01), lado * (W_BAU + 0.03)))
            partes.append(caixa("perfil_bau", (a, Y_BAU_T, z - 0.01), (b, Y_BAU_F, z + 0.05), M["aluminio"], 0.006))
    for y in (Y_BAU_T, Y_BAU_F):
        partes.append(caixa("perfil_topo", (-W_BAU, y - 0.025, Z_BAU_T - 0.02), (W_BAU, y + 0.025, Z_BAU_T + 0.03), M["aluminio"], 0.006))
    # o batente de trás: moldura de inox em volta das portas
    yb = Y_BAU_T
    partes.append(caixa("batente_baixo", (-W_BAU, yb - 0.02, Z_BAU_B), (W_BAU, yb + 0.02, Z_BAU_B + 0.06), M["inox"], 0.004))
    partes.append(caixa("batente_alto", (-W_BAU, yb - 0.02, Z_BAU_T - 0.07), (W_BAU, yb + 0.02, Z_BAU_T), M["inox"], 0.004))
    for lado in (1, -1):
        a, b = sorted((lado * (W_BAU - 0.055), lado * W_BAU))
        partes.append(caixa("batente_lado", (a, yb - 0.02, Z_BAU_B), (b, yb + 0.02, Z_BAU_T), M["inox"], 0.004))
    # luzes de posição no alto do baú
    for lado in (1, -1):
        partes.append(caixa("luz_alta_t", (lado * 0.70 - 0.05, Y_BAU_T - 0.025, Z_BAU_T - 0.10), (lado * 0.70 + 0.05, Y_BAU_T - 0.005, Z_BAU_T - 0.05), M["vermelho"], 0.004))
        partes.append(caixa("luz_alta_f", (lado * 0.80 - 0.05, Y_BAU_F + 0.005, Z_BAU_T - 0.10), (lado * 0.80 + 0.05, Y_BAU_F + 0.025, Z_BAU_T - 0.05), M["ambar"], 0.004))
        for y in (0.20, -1.90):
            partes.append(caixa("luz_lateral", (lado * (W_BAU + 0.03) - 0.012, y - 0.05, Z_BAU_B + 0.10), (lado * (W_BAU + 0.03) + 0.012, y + 0.05, Z_BAU_B + 0.15), M["ambar"], 0.0))

    # ---------------------------------------------- a máquina de frio, em cima da cabine
    yf, ym0 = Y_BAU_F + 0.34, Y_BAU_F
    zm0, zm1 = 2.14, 2.80
    perfil_maq = [(ym0, zm0), (yf - 0.06, zm0), (yf, zm0 + 0.08), (yf, zm1 - 0.06), (yf - 0.06, zm1), (ym0, zm1)]
    partes.append(solido_extrudado("maquina", perfil_maq, -0.66, 0.66, M["bau"], chanfro=0.02, segmentos=2))
    det.quad_frontal(-0.62, 0.62, zm0 + 0.10, zm1 - 0.08, yf + 0.002, M["maquina"])
    # o bocal da hélice, com a grade de anéis, do lado direito da frente
    xv, zv = 0.30, (zm0 + zm1) / 2
    partes.append(cilindro("bocal", (xv, yf - 0.02, zv), 0.235, 0.06, "Y", M["chassi"], 28))
    for r in (0.07, 0.14, 0.21):
        pts = [(xv + r * math.cos(2 * math.pi * k / 24), yf + 0.03, zv + r * math.sin(2 * math.pi * k / 24)) for k in range(25)]
        partes.append(tubo("grade_bocal", pts, 0.006, M["aco"], 4, plano=(0, 1, 0)))
    for g in (0, 90):
        a = math.radians(g)
        partes.append(tubo("cruz_bocal", [(xv - 0.22 * math.cos(a), yf + 0.03, zv - 0.22 * math.sin(a)), (xv + 0.22 * math.cos(a), yf + 0.03, zv + 0.22 * math.sin(a))], 0.006, M["aco"], 4))
    ventoinha(M, yf - 0.005, zv).location.x = xv
    # dreno da água do degelo, descendo pela frente do baú
    partes.append(tubo("dreno", [(0.55, Y_BAU_F + 0.03, zm0 + 0.02), (0.55, Y_BAU_F + 0.05, zm0 - 0.10), (0.62, Y_BAU_F + 0.06, 1.0), (0.62, Y_BAU_F + 0.06, Z_BAU_B)], 0.012, M["borracha"], 6))

    # ---------------------------------------------- embaixo: protetores, tanque e para-lamas
    for lado in (1, -1):
        a, b = sorted((lado * (W_BAU - 0.06), lado * (W_BAU - 0.02)))
        for z in (0.42, 0.62):
            partes.append(caixa("protetor_lateral", (a, -0.98, z), (b, 1.00, z + 0.06), M["aluminio"], 0.006))
        for y in (-0.95, 0.0, 0.95):
            partes.append(caixa("suporte_protetor", (a, y - 0.025, 0.42), (b, y + 0.025, Z_BAU_B - 0.10), M["chassi"], 0.0))
        a, b = sorted((lado * (RODA_X - DUPLA - 0.12), lado * (RODA_X + 0.12)))
        partes.append(caixa("parabarro", (a, EIXO_TRAS - 0.42, 0.08), (b, EIXO_TRAS - 0.40, 0.80), M["borracha"], 0.0))
        partes.append(caixa("friso_parabarro", (a - 0.004, EIXO_TRAS - 0.425, 0.075), (b + 0.004, EIXO_TRAS - 0.395, 0.12), M["aco"], 0.0))
    partes.append(cilindro("tanque", (-0.58, 0.10, 0.48), 0.17, 0.62, "Y", M["aco"], 16))
    for y in (-0.21, 0.41):
        partes.append(cilindro("fundo_tanque", (-0.58, y, 0.48), 0.150, 0.025, "Y", M["aco"], 16))
    for y in (-0.08, 0.28):
        partes.append(cilindro("cinta_tanque", (-0.58, y, 0.48), 0.176, 0.035, "Y", M["chassi"], 16))
    partes.append(cilindro("tampa_tanque", (-0.76, 0.28, 0.52), 0.045, 0.025, "X", M["chassi"], 14))
    partes.append(cilindro("escapamento", (0.55, -0.40, 0.36), 0.04, 0.9, "Y", M["aco"], 10))

    # ---------------------------------------------- traseira
    ypc = Y_BAU_T + 0.10
    partes.append(caixa("parachoque_t", (-0.92, ypc - 0.10, 0.36), (0.92, ypc, 0.52), M["chassi"], 0.008))   # a faixa zebrada só na face de trás
    det.quad_traseiro(-0.91, 0.91, 0.37, 0.51, ypc - 0.102, M["zebrado"])
    for lado in (1, -1):
        partes.append(caixa("suporte_parachoque", (lado * 0.38 - 0.03, ypc - 0.08, 0.40), (lado * 0.38 + 0.03, ypc + 0.20, 0.62), M["chassi"], 0.0))
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.56, lado * 0.88))
        partes.append(caixa("caixa_lanterna", (x0 - 0.02, ypc - 0.06, 0.54), (x1 + 0.02, ypc + 0.04, 0.70), M["chassi"], 0.008))
        lan.quad_traseiro(x0, x1, 0.56, 0.68, ypc - 0.064, M["lanterna"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.56, 0.68, ypc - 0.064, 0.010, 0.010, M["cromo"], frente=False)
    partes.append(caixa("suporte_placa_t", (-0.215, ypc - 0.05, 0.53), (0.215, ypc - 0.04, 0.68), M["chassi"], 0.004))
    det.quad_traseiro(-0.20, 0.20, 0.54, 0.67, ypc - 0.054, M["placa"])
    # degrau de trás, embaixo do batente
    partes.append(caixa("degrau_t", (-0.30, Y_BAU_T + 0.02, 0.66), (0.30, Y_BAU_T + 0.16, 0.70), M["aco"], 0.004))

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    caminhao.rodas(M, RODA_X, DUPLA, 0.19, 0.22, lados=24)
    for lado in (1, -1):
        porta(M, lado)
    paletes(M)


if __name__ == "__main__":
    executar(NOME, construir, comprimento=5.2, alvo_z=1.2)
