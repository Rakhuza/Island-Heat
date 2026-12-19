"""Gera o Imbuia Angico, o poliguindaste da Imbuia Diesel (leva caçambas de
entulho).

Caminhão médio bicudo 4x2 de 1982, o sucessor quadrado da Peroba: capô largo
de uma peça só com os para-lamas, grade preta com IMBUIA e faróis retangulares,
cabine de para-brisa inteiro, bege com as três faixas dos anos 80, para-choque
preto. Atrás, o assoalho de chapa, dois braços hidráulicos que giram para trás,
correntes e as sapatas que apoiam a traseira no chão. Rodado duplo só visual.

O que se mexe são objetos à parte, todos com os dois lados juntos:
  braco      origem no eixo dos braços, apontando para cima (o jogo o gira em X)
  cilindro   camisa, origem no mancal dela, apontando para cima
  haste      um metro de altura, mesma origem (o jogo a estica)
  corrente_f, corrente_t   penduradas (para baixo) da origem, na ponta do braço
  patolas    as sapatas, erguidas (descem DESCE_PATOLA)
O .glb sai na pose de repouso (braços para a frente, sem caçamba), que é a do
tráfego. As medidas do movimento vão no ModeloPoliguindaste. Estilo PS2.

    blender --background --python ferramentas/blender/carros/gerar_imbuia_angico.py [-- --previa]

Saída: assets/modelos/carros/imbuia_angico.glb
"""

import math
import os
import sys
from functools import partial

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=2.40, eixo_tras=-1.70, raio_roda=0.50)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402
import caminhao  # noqa: E402

cilindro = partial(comum.cilindro, suave=True)   # tudo o que é redondo, sem facetas

NOME = "imbuia_angico"
COR_PINTURA = (0.70, 0.60, 0.42)    # bege
RODA_X = 0.96
DUPLA = 0.28
W_CAB = 1.08
Y_CAB_T = 0.35
Y_CAB_F = 1.80
Y_FRENTE = 3.24
Z_CINT = 1.60
Z_TETO = 2.50
Y_FIM = -3.57
Z_ASSOALHO = 1.15
# movimento dos braços
EIXO_BRACO = Vector((0, -2.87, 1.17))
BRACO = 2.60
BRACO_X = 1.04                      # meio de cada braço
CORRENTE = 1.336
CORRENTE_X = 0.935
PE_CILINDRO = Vector((0, -1.37, 1.17))
DESCE_PATOLA = 0.32
OLHAL = 0.90
ANGULO_REPOUSO = -38.67
FAIXAS = ((0.26, 0.10, 0.04), (0.62, 0.20, 0.03), (0.80, 0.46, 0.05))


def tex_grade():
    """Grade preta de barras deitadas, com IMBUIA em cromado."""
    w, h = 320, 112
    img = nova_img(w, h, (0.025, 0.025, 0.028))
    for gy in range(8, h - 6, 12):
        ret(img, 6, gy, w - 6, gy + 4, (0.13, 0.13, 0.14))
        ret(img, 6, gy, w - 6, gy + 1, (0.24, 0.24, 0.25))
    tw = largura_texto("IMBUIA", 5, 2)
    x = (w - tw) // 2
    ret(img, x - 12, 32, x + tw + 12, 79, (0.025, 0.025, 0.028))
    texto(img, "IMBUIA", x, 38, 5, (0.82, 0.83, 0.85), 2)
    return img


def tex_farol():
    """Farol retangular canelado, com o pisca na ponta de fora (u = 0)."""
    w, h = 128, 64
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    yy, xx = np.mgrid[0:h, 0:w]
    base = 0.72 + 0.22 * (1 - yy / h)
    lente = (xx > 34) & (xx < w - 4) & (yy > 4) & (yy < h - 5)
    for c, k in enumerate((0.95, 0.96, 1.0)):
        img[..., c][lente] = (base * k)[lente]
    img[lente & (xx % 8 == 0), :3] *= 0.80
    img[np.hypot((xx - 78) / 1.3, yy - 26) < 9, :3] = 1.0
    ret(img, 4, 5, 30, h - 5, (0.92, 0.42, 0.05))
    img[(xx < 30) & (xx > 4) & (yy % 8 == 0), :3] *= 0.7
    return img


def tex_milha():
    """Farol de milha canelado."""
    w, h = 64, 32
    img = nova_img(w, h, (0.80, 0.81, 0.84))
    yy, xx = np.mgrid[0:h, 0:w]
    img[..., :3] *= (0.82 + 0.25 * (1 - yy / h))[..., None]
    img[xx % 6 == 0, :3] *= 0.78
    img[np.hypot((xx - 32) / 1.6, yy - 13) < 6, :3] = 1.0
    ret(img, 0, 0, w, 2, (0.3, 0.3, 0.32))
    ret(img, 0, h - 2, w, h, (0.3, 0.3, 0.32))
    return np.clip(img, 0, 1)


def tex_chapa():
    """Assoalho de chapa xadrez: gotas em relevo, cruzadas, com o aço gasto."""
    n, c = 256, 32
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    rng = np.random.default_rng(4)
    g = rng.random((8, 8))
    t = np.arange(n) * 8 / n
    i, f = t.astype(int), t % 1.0
    j = (i + 1) % 8
    g = g[:, i] * (1 - f) + g[:, j] * f
    gasto = g[i] * (1 - f)[:, None] + g[j] * f[:, None]
    img = nova_img(n, n, (0.185, 0.185, 0.195))
    img[..., :3] *= (0.75 + 0.55 * gasto + 0.06 * rng.random((n, n)))[..., None]
    for k in (0, 1):
        # uma gota por casa, alternando a diagonal
        for dx, dy, s in ((c / 4, c / 4, 1), (3 * c / 4, 3 * c / 4, 1), (3 * c / 4, c / 4, -1), (c / 4, 3 * c / 4, -1)):
            u, v = (xx - dx - 0.7 * (1 - k) + c / 2) % c - c / 2, (yy - dy - 0.9 * (1 - k) + c / 2) % c - c / 2
            a, b = (u + s * v) / 1.414, (u - s * v) / 1.414
            gota = np.hypot(a / 8.0, b / 2.6) < 1.0
            if k == 0:
                img[gota, :3] *= 0.45       # a sombra
            else:
                img[gota, :3] = (np.array((0.40, 0.40, 0.415)) * (0.8 + 0.5 * gasto)[..., None])[gota]
    return np.clip(img, 0, 1)


def tex_corrente():
    """Elos de corrente em fundo transparente (um elo de frente, um de lado)."""
    w, h = 32, 64
    img = np.zeros((h, w, 4), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot((xx - 15.5) / 11.0, (yy - 20) / 20.0)
    elo = (d < 1.0) & (d > 0.55)
    img[elo] = (0.62, 0.62, 0.64, 1)
    img[(np.abs(xx - 15.5) < 4) & (yy > 32)] = (0.46, 0.46, 0.48, 1)
    img[(np.abs(xx - 15.5) < 4) & (yy < 6)] = (0.46, 0.46, 0.48, 1)
    return img


def com_origem(ob, pivo):
    """Põe a origem do objeto em `pivo`, sem tirá-lo do lugar."""
    ob.data.transform(Matrix.Translation(-Vector(pivo)))
    ob.location = Vector(pivo)
    return ob


def construir():
    pasta = pasta_temporaria()
    T = {
        "grade": salvar_png("angico_grade", tex_grade(), pasta),
        "farol": salvar_png("angico_farol", tex_farol(), pasta),
        "chapa": salvar_png("angico_chapa", tex_chapa(), pasta),
        "corrente": salvar_png("angico_corrente", tex_corrente(), pasta),
        "zebrado": salvar_png("angico_zebrado", caminhao.tex_zebrado((0.04, 0.04, 0.04), (0.85, 0.58, 0.04)), pasta),
        "lanterna": salvar_png("angico_lanterna", caminhao.tex_lanterna(), pasta),
        "ambar": salvar_png("angico_ambar", caminhao.tex_ambar(), pasta),
        "placa": salvar_png("angico_placa", tex_placa("IHA-1982"), pasta),
        "nome": salvar_png("angico_letreiro", tex_letreiro("ANGICO 160", 4, (0.05, 0.05, 0.06)), pasta),
        "roda": salvar_png("angico_roda", caminhao.tex_roda((0.78, 0.78, 0.76), 0.30, 6, fina=True), pasta),
        "milha": salvar_png("angico_milha", tex_milha(), pasta),
        "pneu": salvar_png("angico_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("angico_flanco", tex_flanco("ASFALTEC CARGA 900-20"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.05, aspereza_pintura=0.40)
    M.update({
        "grade": material("grade", (1, 1, 1), 0.2, 0.5, T["grade"]),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "chapa": material("chapa_xadrez", (1, 1, 1), 0.6, 0.5, T["chapa"]),
        "corrente": material("corrente", (1, 1, 1), 0.3, 0.45, T["corrente"], recorte=True, repetir=True),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, T["zebrado"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (1, 1, 1), 0.1, 0.2, T["ambar"], emissao=0.5),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_angico", (1, 1, 1), 0.1, 0.5, T["nome"], recorte=True),
        "milha": material("milha", (1, 1, 1), 0.2, 0.15, T["milha"], emissao=0.2),
        "vermelho": material("luz_vermelha", (0.65, 0.02, 0.02), 0.1, 0.2, emissao=0.3),
        "roda": material("roda", (1, 1, 1), 0.3, 0.45, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
        "aco": material("aco_cinza", (0.28, 0.28, 0.30), 0.6, 0.45),
        "braco": material("braco_amarelo", (0.80, 0.50, 0.03), 0.15, 0.45),
        "haste": material("haste_pistao", (0.75, 0.76, 0.78), 1.0, 0.15),
        "vedacao": material("vedacao", (0.012, 0.012, 0.013), 0.0, 0.42),
        "junta": material("junta", (0.16, 0.13, 0.08), 0.0, 0.9),
    })
    for i, cor in enumerate(FAIXAS):
        M[f"faixa{i}"] = material(f"faixa_{i}", cor, 0.05, 0.4)
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- chassi e eixos
    partes += caixa_lados("longarina", 0.42, 0.50, Y_FIM, Y_FRENTE - 0.05, 0.64, 0.90, M["chassi"], 0.0)
    for y in (-3.45, -2.6, -0.8, 0.4, 2.9):
        partes.append(caixa("travessa", (-0.42, y - 0.05, 0.68), (0.42, y + 0.05, 0.86), M["chassi"], 0.0))
    partes.append(cilindro("eixo_d", (0, EIXO_DIANT, RAIO_RODA), 0.06, 2 * RODA_X - 0.2, "X", M["chassi"], 8))
    partes.append(cilindro("eixo_t", (0, EIXO_TRAS, RAIO_RODA), 0.08, 2 * RODA_X - 0.2, "X", M["chassi"], 8))
    partes.append(cilindro("diferencial", (0, EIXO_TRAS, RAIO_RODA), 0.22, 0.30, "Y", M["chassi"], 12))
    partes.append(cilindro("cardan", (0, 0.0, 0.60), 0.05, 3.0, "Y", M["chassi"], 8))

    # ---------------------------------------------- frente: para-lamas e capô numa peça
    arco = [p for p in arco_caixa(EIXO_DIANT, 0.63, 0.84, pontos=17, expoente=2.2) if p[0] > Y_CAB_F + 0.02]
    perfil = sem_repetidos([(Y_CAB_F - 0.02, 0.84), (Y_CAB_F - 0.02, 1.36), (Y_FRENTE - 0.05, 1.33), (Y_FRENTE, 1.28), (Y_FRENTE, 0.84)] + arco)
    saia = solido_extrudado("paralamas", perfil, -1.12, 1.12, M["pintura"], chanfro=0.045, segmentos=3, tampas_retas=True)
    partes.append(saia)
    # alargador preto na beirada da caixa de roda
    fora = [q for q in arco_caixa(EIXO_DIANT, 0.655, 0.842, pontos=17, expoente=2.2) if q[0] > Y_CAB_F + 0.005]
    dentro = [q for q in arco_caixa(EIXO_DIANT, 0.606, 0.842, pontos=17, expoente=2.2) if q[0] > Y_CAB_F + 0.005]
    for lado in (1, -1):
        a, b = sorted((lado * (1.12 - 0.06), lado * (1.12 + 0.014)))
        partes.append(solido_extrudado("alargador", sem_repetidos(fora + dentro[::-1]), a, b, M["plastico"], chanfro=0.0))

    # motor: fecha o vão entre as caixas de roda
    partes.append(caixa("motor", (-0.56, Y_CAB_F, 0.70), (0.56, Y_FRENTE - 0.14, 1.34), M["chassi"], 0.0))

    def afinar(co):
        co.x *= 1.0 - 0.10 * max(0.0, co.z - 1.30) / 0.32
        return co
    capo = solido_extrudado("capo", [(Y_CAB_F - 0.02, 1.28), (Y_FRENTE - 0.10, 1.28), (Y_FRENTE - 0.122, 1.44), (Y_FRENTE - 0.145, 1.495), (Y_FRENTE - 0.190, 1.530), (Y_FRENTE - 0.255, 1.546), (Y_CAB_F - 0.02, 1.63)],
                            -0.94, 0.94, M["pintura"], chanfro=0.050, segmentos=3, ajuste=afinar, tampas_retas=True, limitar=False)
    partes.append(capo)
    sup_capo = Superficie(capo)
    sup_saia = Superficie(saia)
    # moldura preta inteira: grade no meio e um farol em cada ponta
    partes.append(caixa("moldura_frente", (-1.08, Y_FRENTE - 0.02, 0.90), (1.08, Y_FRENTE + 0.02, 1.26), M["plastico"], 0.014))
    y_g = Y_FRENTE + 0.024
    det.quad_frontal(-0.66, 0.66, 0.925, 1.235, y_g, M["grade"])
    # barras da grade em relevo; as do meio param no letreiro
    for gy in range(8, 106, 12):
        z = 1.235 - 0.31 * (gy + 2) / 112
        for x0, x1 in (((-0.63, 0.63),) if gy < 30 or gy > 78 else ((-0.63, -0.50), (0.50, 0.63))):
            partes.append(caixa("barra_grade", (x0, Y_FRENTE + 0.01, z - 0.006), (x1, Y_FRENTE + 0.036, z + 0.006), M["plastico"], 0.0))
    aro_retangular(det, -0.655, 0.655, 0.93, 1.23, Y_FRENTE + 0.018, 0.016, 0.008, M["cromo"])
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.70, lado * 1.055))
        far.quad_frontal(x0, x1, 0.96, 1.20, y_g, M["farol"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.96, 1.20, Y_FRENTE + 0.018, 0.018, 0.012, M["cromo"])
    # respiro do capô e trincos de borracha
    for k in range(4):
        y = Y_CAB_F + 0.15 + 0.065 * k
        z = sup_capo.topo(0.0, y)[0].z
        partes.append(solido_extrudado("respiro_capo", [(y - 0.022, z - 0.01), (y - 0.022, z + 0.014), (y + 0.022, z + 0.002), (y + 0.022, z - 0.01)], -0.32, 0.32, M["plastico"], chanfro=0.0))
    # vincos do capô e junta dele com os para-lamas
    for x in (-0.58, 0.58):
        sup_capo.friso_topo(det, [(x, Y_CAB_F + 0.02), (x * 0.94, Y_FRENTE - 0.30)], 0.012, M["junta"], desloc=0.003, passos=4)
    partes += sup_capo.peca_lateral("base_trinco", 2.605, 2.715, 1.345, 1.375, 0.018, M["aco"], 0.0)
    partes += sup_capo.peca_lateral("trinco", 2.63, 2.69, 1.36, 1.465, 0.022, M["borracha"], 0.006)
    sup_saia.friso_lateral(det, [(Y_CAB_F + 0.03, 0.88), (Y_CAB_F + 0.03, 1.30)], 0.010, M["junta"], desloc=0.003, passos=4)

    # ---------------------------------------------- para-choque preto
    y_pc = Y_FRENTE + 0.16
    partes.append(solido_extrudado("parachoque_d", [(Y_FRENTE - 0.06, 0.50), (y_pc - 0.03, 0.50), (y_pc, 0.56), (y_pc, 0.80), (Y_FRENTE - 0.06, 0.80)],
                                   -1.16, 1.16, M["plastico"], chanfro=0.04, segmentos=3, tampas_retas=True, limitar=False))
    partes.append(caixa("friso_parachoque", (-1.06, y_pc - 0.01, 0.745), (1.06, y_pc + 0.008, 0.765), M["cromo"], 0.0))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.46, lado * 0.74))
        partes.append(caixa("milha", (x0 - 0.012, y_pc - 0.02, 0.578), (x1 + 0.012, y_pc + 0.014, 0.722), M["chassi"], 0.008))
        det.quad_frontal(x0, x1, 0.590, 0.710, y_pc + 0.016, M["milha"])
        partes.append(tubo("gancho", [(lado * 0.36, y_pc - 0.08, 0.52), (lado * 0.36, y_pc - 0.06, 0.44), (lado * 0.36, y_pc - 0.01, 0.405), (lado * 0.36, y_pc + 0.04, 0.42), (lado * 0.36, y_pc + 0.055, 0.465)], 0.020, M["aco"], 8))
    partes.append(caixa("suporte_placa", (-0.215, y_pc - 0.01, 0.575), (0.215, y_pc + 0.008, 0.725), M["chassi"], 0.0))
    det.quad_frontal(-0.20, 0.20, 0.585, 0.715, y_pc + 0.011, M["placa"])

    # ---------------------------------------------- cabine
    baixa = solido_extrudado("cabine_baixa", [(Y_CAB_T, 0.84), (Y_CAB_F, 0.84), (Y_CAB_F, Z_CINT), (Y_CAB_T, Z_CINT)],
                             -W_CAB, W_CAB, M["pintura"], chanfro=0.05, segmentos=3, tampas_retas=True)
    partes.append(baixa)
    sup_cab = Superficie(baixa)
    cab = Cabine(Z_CINT, Z_TETO, W_CAB - 0.01, W_CAB - 0.11)
    para_brisa = [(Y_CAB_F - 0.02, Z_CINT), (Y_CAB_F - 0.26, 2.40)]
    # a frente do teto vira em curva
    y, z = para_brisa[1]
    curva_teto = []
    for g in (30, 50, 70, 84):
        y, z = y - 0.0511 * math.sin(math.radians(g)), z + 0.0511 * math.cos(math.radians(g))
        curva_teto.append((y, z))
    alta = cab.solido(para_brisa + curva_teto + [(Y_CAB_T + 0.08, Z_TETO), (Y_CAB_T, Z_CINT)], M["pintura"], chanfro=0.05, limitar=False)
    partes.append(alta)
    # vinco que cobre o vão entre as metades da cabine
    partes.append(caminhao.cinta_cabine(W_CAB + 0.004, Y_CAB_T - 0.004, Y_CAB_F + 0.004, 0.05, Z_CINT, M["pintura"], sobe=0.014, desce=0.016))
    sup_alta = Superficie(alta)
    vid = Malha("vidros")
    cab.vidro_inclinado(vid, *para_brisa, 0.05, 0.05, M["vedacao"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.09, 0.08, M["vidro"], 0.008, True)
    for jan in ([(1.66, 1.68), (1.51, 2.36), (1.34, 2.36), (1.34, 1.68)],
                [(1.28, 1.68), (1.28, 2.36), (0.62, 2.36), (0.62, 1.68)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.014, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, (Y_CAB_T, Z_CINT), (Y_CAB_T + 0.08, Z_TETO), 0.17, 0.325, M["vedacao"], 0.004, False)
    cab.vidro_inclinado(vid, (Y_CAB_T, Z_CINT), (Y_CAB_T + 0.08, Z_TETO), 0.20, 0.35, M["vidro"], 0.008, False)
    partes.append(vid.objeto())
    sup_cab.friso_lateral(det, [(0.52, 1.58), (0.52, 0.90), (1.73, 0.90), (1.73, 1.58)], 0.010, M["junta"], desloc=0.003, passos=6)
    sup_alta.friso_lateral(det, [(0.52, 1.62), (0.52, 2.415), (1.46, 2.415)], 0.010, M["junta"], desloc=0.003, passos=6)
    # as três faixas, do capô ao fundo da cabine
    for i in range(3):
        z = 1.20 - 0.062 * i
        sup_cab.friso_lateral(det, [(Y_CAB_T + 0.05, z), (Y_CAB_F - 0.045, z)], 0.050, M[f"faixa{i}"], desloc=0.002, passos=2)
        sup_saia.friso_lateral(det, [(Y_CAB_F + 0.045, z), (Y_FRENTE - 0.06, z)] if i == 0 else
                               [(Y_CAB_F + 0.045, z), (Y_CAB_F + 0.10 + (0.20 if i == 1 else 0.06), z)], 0.050, M[f"faixa{i}"], desloc=0.002, passos=4)
    sup_cab.placa_lateral(det, 0.62, 1.22, 1.36, 1.44, M["nome"], desloc=0.004, divisoes=(2, 1), legivel=True)
    partes += sup_cab.peca_lateral("macaneta", 0.60, 0.78, 1.50, 1.54, 0.024, M["plastico"], 0.008)
    partes += sup_alta.peca_lateral("calha", 0.56, 1.50, 2.385, 2.403, 0.022, M["plastico"], 0.004)
    for lado in (1, -1):      # pega-mão atrás da porta
        x = lambda z: lado * (cab.meia(z) + 0.0)
        partes.append(tubo("pega_mao", [(x(1.70), 0.475, 1.70), (x(1.71) + lado * 0.05, 0.475, 1.71), (x(1.75) + lado * 0.058, 0.475, 1.75),
                                        (x(2.15) + lado * 0.058, 0.475, 2.15), (x(2.19) + lado * 0.05, 0.475, 2.19), (x(2.20), 0.475, 2.20)], 0.012, M["plastico"], 8))
    # pala caída, com abas
    yv = Y_CAB_F - 0.26
    partes.append(solido_extrudado("pala", [(yv - 0.09, 2.425), (yv - 0.09, 2.458), (yv + 0.03, 2.460), (yv + 0.15, 2.430), (yv + 0.205, 2.365), (yv + 0.190, 2.357), (yv + 0.135, 2.412), (yv + 0.03, 2.436)],
                                   -0.93, 0.93, M["plastico"], chanfro=0.0))
    for lado in (1, -1):
        a, b = sorted((lado * 0.922, lado * 0.938))
        partes.append(solido_extrudado("aba_pala", [(yv - 0.09, 2.458), (yv + 0.15, 2.430), (yv + 0.205, 2.365), (yv + 0.17, 2.335), (yv - 0.02, 2.335)], a, b, M["plastico"], chanfro=0.0))
    for x in (-0.78, -0.26, 0.26, 0.78):
        y = Y_CAB_F - 0.475
        partes.append(caixa("base_luz_teto", (x - 0.070, y - 0.065, Z_TETO - 0.03), (x + 0.070, y + 0.065, Z_TETO + 0.010), M["plastico"], 0.005))
        partes.append(solido_extrudado("luz_teto", [(y - 0.050, Z_TETO + 0.006), (y - 0.036, Z_TETO + 0.042), (y, Z_TETO + 0.053), (y + 0.036, Z_TETO + 0.042), (y + 0.050, Z_TETO + 0.006)],
                                       x - 0.052, x + 0.052, M["ambar"], chanfro=0.010, segmentos=1))
    y_vid = lambda z: Y_CAB_F - 0.02 - 0.24 * (z - Z_CINT) / (2.40 - Z_CINT)
    for x in (-0.70, 0.08):
        partes.append(cilindro("pivo_limpador", (x, y_vid(1.635) + 0.012, 1.635), 0.019, 0.05, "Y", M["chassi"], 10))
        partes.append(tubo("braco_limpador", [(x, y_vid(1.635) + 0.034, 1.635), (x + 0.22, y_vid(1.685) + 0.032, 1.685), (x + 0.32, y_vid(1.70) + 0.026, 1.700)], 0.008, M["chassi"], 5))
        partes.append(tubo("palheta", [(x + 0.06, y_vid(1.695) + 0.018, 1.695), (x + 0.60, y_vid(1.710) + 0.018, 1.710)], 0.010, M["chassi"], 5))
    for lado in (1, -1):
        a, b = sorted((lado * (W_CAB - 0.12), lado * (W_CAB + 0.04)))
        for z in (0.44, 0.68):
            partes.append(caixa("degrau", (a, 0.85, z), (b, 1.50, z + 0.04), M["aco"], 0.006))
            for k in range(5):
                partes.append(caixa("friso_degrau", (a + 0.02, 0.90 + 0.12 * k, z + 0.036), (b - 0.02, 0.95 + 0.12 * k, z + 0.046), M["chassi"], 0.0))
        a1, b1 = sorted((lado * (W_CAB - 0.12), lado * (W_CAB - 0.08)))
        for y in (0.85, 1.46):
            partes.append(caixa("pe_degrau", (a1, y, 0.44), (b1, y + 0.04, 0.86), M["chassi"], 0.0))
        # retrovisor num arco de tubo
        x = lado * (W_CAB + 0.22)
        partes.append(tubo("braco_retrovisor", [(lado * (W_CAB - 0.05), 1.60, 1.78), (lado * (W_CAB + 0.17), 1.61, 1.715), (x, 1.61, 1.735), (x, 1.61, 2.275), (lado * (W_CAB + 0.17), 1.61, 2.295), (lado * (W_CAB - 0.12), 1.545, 2.24)], 0.013, M["chassi"], 8, plano=(0, 1, 0)))
        a, b = sorted((lado * (W_CAB + 0.14), lado * (W_CAB + 0.30)))
        partes.append(solido_extrudado("retrovisor", [(1.57, 1.755), (1.64, 1.775), (1.64, 2.235), (1.57, 2.255)], a, b, M["plastico"], chanfro=0.020, segmentos=2))
        a, b = sorted((lado * (W_CAB + 0.158), lado * (W_CAB + 0.282)))
        det.quad_traseiro(a, b, 1.78, 2.23, 1.5665, M["cromo"])

    # ---------------------------------------------- entre os eixos
    partes.append(cilindro("tanque", (0.82, -0.28, 0.74), 0.25, 1.00, "Y", M["aco"], 24))
    for y in (-0.785, 0.225):
        partes.append(cilindro("fundo_tanque", (0.82, y, 0.74), 0.225, 0.03, "Y", M["aco"], 24))
    for y in (-0.60, 0.04):
        partes.append(cilindro("cinta_tanque", (0.82, y, 0.74), 0.257, 0.045, "Y", M["chassi"], 24))
    partes.append(cilindro("gargalo_tanque", (1.055, -0.28, 0.84), 0.040, 0.05, "X", M["aco"], 14))
    partes.append(cilindro("tampa_tanque", (1.085, -0.28, 0.84), 0.052, 0.035, "X", M["chassi"], 16))
    partes.append(caixa("oleo_hidraulico", (-1.08, -0.80, 0.52), (-0.56, -0.24, 1.00), M["braco"], 0.022))
    partes.append(cilindro("tampa_oleo", (-0.98, -0.66, 1.005), 0.045, 0.04, "Z", M["chassi"], 14))
    partes.append(caixa("visor_oleo", (-1.090, -0.345, 0.62), (-1.075, -0.305, 0.90), M["vedacao"], 0.0))
    partes.append(caixa("nivel_oleo", (-1.093, -0.335, 0.63), (-1.080, -0.315, 0.78), M["ambar"], 0.0))
    partes.append(cilindro("filtro_oleo", (-1.085, -0.60, 0.70), 0.060, 0.06, "X", M["chassi"], 16))
    partes.append(caixa("baterias", (-1.04, -0.18, 0.54), (-0.56, 0.22, 0.86), M["chassi"], 0.01))
    partes.append(caixa("tampa_baterias", (-1.055, -0.195, 0.85), (-0.545, 0.235, 0.90), M["plastico"], 0.010))
    for y in (-0.09, 0.13):
        partes.append(caixa("fecho_baterias", (-1.065, y - 0.015, 0.78), (-1.035, y + 0.015, 0.88), M["aco"], 0.0))
    # chaminé, com a ponta virada para fora
    partes.append(cilindro("escape", (1.02, 0.27, 1.74), 0.050, 1.68, "Z", M["aco"], 14))
    partes.append(cilindro("protetor_escape", (1.02, 0.27, 1.80), 0.080, 0.90, "Z", M["chassi"], 18))
    for k in range(6):
        partes.append(caixa("fenda_escape", (1.094, 0.245, 1.42 + 0.14 * k), (1.104, 0.295, 1.50 + 0.14 * k), M["vedacao"], 0.0))
    for z in (1.37, 2.23):
        partes.append(cilindro("cinta_escape", (1.02, 0.27, z), 0.085, 0.03, "Z", M["aco"], 18))
    partes.append(tubo("ponta_escape", [(1.02, 0.27, 2.55), (1.02, 0.27, 2.59), (1.030, 0.27, 2.63), (1.060, 0.27, 2.67), (1.105, 0.27, 2.69), (1.145, 0.27, 2.70)], 0.054, M["aco"], 14, plano=(0, 1, 0)))

    # ---------------------------------------------- assoalho, protetor da cabine e mancais
    partes.append(caixa("base_assoalho", (-0.86, Y_FIM, 0.90), (0.86, 0.32, Z_ASSOALHO - 0.03), M["chassi"], 0.0))
    for y0 in np.linspace(Y_FIM, 0.32, 5)[:-1]:
        q = [(-0.862, y0, Z_ASSOALHO), (0.862, y0, Z_ASSOALHO), (0.862, y0 + 0.9725, Z_ASSOALHO), (-0.862, y0 + 0.9725, Z_ASSOALHO)]
        det.face(q, M["chapa"], [(0, 0), (2, 0), (2, 1), (0, 1)])
    partes += caixa_lados("viga_lateral", 0.88, 1.16, Y_FIM + 0.05, 0.32, 1.03, 1.10, M["braco"], 0.014)
    partes += caixa_lados("mao_francesa", 0.50, 1.10, -2.46, -2.41, 0.93, 1.04, M["chassi"], 0.0)
    partes += caixa_lados("mao_francesa", 0.50, 1.10, -0.95, -0.90, 0.93, 1.04, M["chassi"], 0.0)
    # luzes laterais na viga
    for y, cor in ((0.10, "ambar"), (-0.95, "ambar"), (-2.35, "ambar"), (-3.40, "vermelho")):
        partes += caixa_lados("luz_lateral", 1.150, 1.172, y - 0.05, y + 0.05, 1.048, 1.082, M[cor], 0.0)
    partes += caixa_lados("aba_assoalho", 0.86, 0.90, Y_FIM + 0.004, 0.32, 1.03, Z_ASSOALHO + 0.012, M["braco"], 0.0)
    # batentes de madeira onde a caçamba assenta
    for y in (-1.95, -0.55):
        partes.append(caixa("batente", (-0.80, y - 0.07, Z_ASSOALHO - 0.02), (0.80, y + 0.07, Z_ASSOALHO + 0.008), M["borracha"], 0.0))
    # grade de proteção da cabine, de tubo, com tela
    partes.append(tubo("arco_protetor", [(-0.86, 0.285, 1.05), (-0.86, 0.285, 2.20), (-0.845, 0.285, 2.265), (-0.805, 0.285, 2.305), (-0.74, 0.285, 2.318),
                                         (0.74, 0.285, 2.318), (0.805, 0.285, 2.305), (0.845, 0.285, 2.265), (0.86, 0.285, 2.20), (0.86, 0.285, 1.05)], 0.034, M["braco"], 12, plano=(0, 1, 0)))
    for z in (1.50, 1.90):
        partes.append(cilindro("barra_protetor", (0, 0.285, z), 0.024, 1.72, "X", M["braco"], 12))
    for x in (-0.43, 0.0, 0.43):
        partes.append(cilindro("montante_protetor", (x, 0.285, 1.73), 0.018, 1.18, "Z", M["braco"], 10))
    for x in (-0.86, 0.86):
        partes.append(caixa("pe_protetor", (x - 0.075, 0.20, 1.09), (x + 0.075, 0.318, 1.175), M["braco"], 0.010))
    partes.append(cilindro("base_giroflex", (0.60, 0.285, 2.365), 0.085, 0.04, "Z", M["plastico"], 18))
    partes.append(cilindro("giroflex", (0.60, 0.285, 2.430), 0.072, 0.10, "Z", M["ambar"], 18))
    partes.append(cilindro("topo_giroflex", (0.60, 0.285, 2.488), 0.055, 0.02, "Z", M["ambar"], 18))
    for pe in (EIXO_BRACO, PE_CILINDRO):
        for lado in (1, -1):
            for dx in (-0.085, 0.085):
                x = lado * BRACO_X + dx
                partes.append(solido_extrudado("mancal", [(pe.y - 0.18, 1.08), (pe.y + 0.18, 1.08)] + [(pe.y + 0.095 * math.cos(math.radians(g)), pe.z + 0.095 * math.sin(math.radians(g))) for g in (30, 60, 90, 120, 150)],
                                               x - 0.014, x + 0.014, M["aco"], chanfro=0.0))
            partes.append(cilindro("pino_mancal", (lado * BRACO_X, pe.y, pe.z), 0.045, 0.24, "X", M["chassi"], 16))
            partes.append(cilindro("porca_mancal", (lado * (BRACO_X + 0.115), pe.y, pe.z), 0.030, 0.03, "X", M["aco"], 6))
    # alavancas do comando, do lado do motorista
    partes.append(caixa("bloco_comando", (-1.155, -0.22, 1.095), (-1.095, 0.06, 1.165), M["chassi"], 0.008))
    for i in range(3):
        y = -0.01 - 0.07 * i
        partes.append(cilindro("alavanca", (-1.125, y, 1.25), 0.008, 0.20, "Z", M["haste"], 8))
        partes.append(cilindro("bola_alavanca", (-1.125, y, 1.355), 0.020, 0.036, "Z", M["vermelho"] if i == 0 else M["plastico"], 12))
    # mangueiras de óleo, por cima da viga, até o pé de cada cilindro
    for lado in (1, -1):
        partes.append(tubo("mangueira_oleo", [(lado * 1.125, -0.20 if lado < 0 else 0.10, 1.125), (lado * 1.125, -0.40, 1.113), (lado * 1.130, -0.95, 1.113),
                                              (lado * 1.125, -1.12, 1.130), (lado * 1.085, -1.24, 1.190), (lado * 1.045, -1.30, 1.225)], 0.013, M["borracha"], 6))
    # para-lamas de trás: chapa em arco sobre o rodado duplo
    for lado in (1, -1):
        a, b = sorted((lado * (RODA_X - DUPLA - 0.14), lado * (RODA_X + 0.17)))
        for s in (1, -1):
            graus = [56 - 9.5 * k for k in range(5)]
            chapa = [(EIXO_TRAS + s * r * math.cos(math.radians(g)), RAIO_RODA + r * math.sin(math.radians(g))) for r, gs in ((0.640, graus), (0.622, graus[::-1])) for g in gs]
            partes.append(solido_extrudado("paralama_t", chapa[::s], a, b, M["plastico"], chanfro=0.0))
        partes.append(caixa("parabarro", (a, EIXO_TRAS - 0.66, 0.16), (b, EIXO_TRAS - 0.63, 0.80), M["borracha"], 0.0))
        partes.append(caixa("friso_parabarro", (a - 0.004, EIXO_TRAS - 0.665, 0.155), (b + 0.004, EIXO_TRAS - 0.625, 0.205), M["aco"], 0.0))

    # ---------------------------------------------- traseira
    partes.append(caixa("parachoque_t", (-1.12, Y_FIM - 0.05, 0.60), (1.12, Y_FIM + 0.04, 0.80), M["chassi"], 0.010))
    det.quad_traseiro(-0.36, 0.36, 0.63, 0.77, Y_FIM - 0.054, M["zebrado"])
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.72, lado * 1.09))
        lan.quad_traseiro(x0, x1, 0.62, 0.78, Y_FIM - 0.054, M["lanterna"], espelhar_uv=(lado < 0))
        x = lado * 0.62
        partes.append(caixa("bainha_patola", (x - 0.075, Y_FIM + 0.10, 0.46), (x + 0.075, Y_FIM + 0.25, 1.05), M["braco"], 0.010))
        partes.append(caixa("gola_patola", (x - 0.088, Y_FIM + 0.088, 0.455), (x + 0.088, Y_FIM + 0.262, 0.50), M["braco"], 0.006))
    partes.append(caixa("suporte_placa_t", (-0.21, Y_FIM - 0.03, 0.86), (0.21, Y_FIM - 0.005, 1.01), M["chassi"], 0.0))
    det.quad_traseiro(-0.20, 0.20, 0.87, 1.00, Y_FIM - 0.034, M["placa"])
    # zebrado na testa do assoalho
    det.quad_traseiro(-0.86, 0.86, 1.04, 1.149, Y_FIM - 0.002, M["zebrado"])

    partes.append(det.objeto())
    unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"
    caminhao.rodas(M, RODA_X, DUPLA, 0.25, 0.30, lados=24)

    # ============================================== o que se mexe
    # braços: do eixo para cima, afinando até a ponta
    p = EIXO_BRACO
    bs = []
    perfil = [(p.y - 0.13, p.z - 0.08), (p.y + 0.15, p.z - 0.08), (p.y + 0.20, p.z + 0.80), (p.y + 0.09, p.z + BRACO - 0.10),
              (p.y + 0.07, p.z + BRACO + 0.08), (p.y - 0.07, p.z + BRACO + 0.08), (p.y - 0.09, p.z + BRACO - 0.10), (p.y - 0.11, p.z + 0.80)]
    for lado in (1, -1):
        x = lado * BRACO_X
        bs.append(solido_extrudado("braco", perfil, x - 0.055, x + 0.055, M["braco"], chanfro=0.012, segmentos=1))
        # chapas de reforço dos dois lados e o cubo do eixo
        for s in (1, -1):
            a, b = sorted((x + s * 0.050, x + s * 0.063))
            bs.append(solido_extrudado("reforco", [(p.y - 0.085, p.z + 0.16), (p.y + 0.115, p.z + 0.16), (p.y + 0.150, p.z + 0.78), (p.y + 0.075, p.z + 2.02), (p.y - 0.065, p.z + 2.02), (p.y - 0.075, p.z + 0.78)],
                                           a, b, M["braco"], chanfro=0.0))
        bs.append(cilindro("cubo", (x, p.y, p.z), 0.085, 0.135, "X", M["aco"], 18))
        # olhal do cilindro, na barriga do braço
        bs.append(cilindro("olhal", (x, p.y, p.z + OLHAL), 0.07, 0.155, "X", M["aco"], 18))
        xc = lado * CORRENTE_X
        bs.append(cilindro("pino_ponta", (lado * (CORRENTE_X + 0.03), p.y, p.z + BRACO), 0.04, 0.22, "X", M["aco"], 16))
        bs.append(cilindro("polia", (xc, p.y, p.z + BRACO), 0.075, 0.05, "X", M["chassi"], 20))
        # zebrado de aviso na ponta, por fora
        dz = Malha("aviso")
        xf = x + lado * 0.058
        q = [(xf, p.y - 0.085, p.z + 2.15), (xf, p.y + 0.085, p.z + 2.15), (xf, p.y + 0.085, p.z + 2.50), (xf, p.y - 0.085, p.z + 2.50)]
        uv = [(0, 0), (0, 1), (0.35, 1), (0.35, 0)]
        dz.face(q if lado > 0 else q[::-1], M["zebrado"], uv if lado > 0 else uv[::-1])
        bs.append(dz.objeto())
    com_origem(unir("braco", bs), p)

    c = PE_CILINDRO
    cs, hs = [], []
    for lado in (1, -1):
        x = lado * BRACO_X
        cs.append(cilindro("camisa", (x, c.y, c.z + 0.56), 0.072, 1.06, "Z", M["chassi"], 18))
        cs.append(cilindro("pe_camisa", (x, c.y, c.z), 0.066, 0.12, "X", M["aco"], 16))
        cs.append(tubo("cano_cilindro", [(x, c.y + 0.07, c.z + 0.12), (x, c.y + 0.092, c.z + 0.16), (x, c.y + 0.092, c.z + 0.94), (x, c.y + 0.07, c.z + 0.98)], 0.010, M["aco"], 6))
        cs.append(cilindro("gola", (x, c.y, c.z + 1.07), 0.082, 0.06, "Z", M["aco"], 18))
        hs.append(cilindro("haste", (x, c.y, c.z + 0.50), 0.042, 1.0, "Z", M["haste"], 16))
    com_origem(unir("cilindro", cs), c)
    com_origem(unir("haste", hs), c)

    ponta = p + Vector((0, 0, BRACO))
    for nome in ("corrente_f", "corrente_t"):
        cm = Malha(nome)
        for lado in (1, -1):
            x = lado * CORRENTE_X
            r, n = 0.045, CORRENTE / 0.18
            z0, z1 = ponta.z - CORRENTE, ponta.z
            uv = [(0, 0), (1, 0), (1, n), (0, n)]
            for a, b in (((x - r, 0), (x + r, 0)), ((x, -r), (x, r))):
                q = [(a[0], ponta.y + a[1], z0), (b[0], ponta.y + b[1], z0), (b[0], ponta.y + b[1], z1), (a[0], ponta.y + a[1], z1)]
                cm.face(q, M["corrente"], uv)
                cm.face(q[::-1], M["corrente"], uv[::-1])
        gancho = [tubo("argola", [(lado * CORRENTE_X, ponta.y + 0.052 * math.sin(2 * math.pi * k / 12), ponta.z - CORRENTE + 0.052 * math.cos(2 * math.pi * k / 12)) for k in range(13)], 0.014, M["aco"], 6) for lado in (1, -1)]
        com_origem(unir(nome, [cm.objeto()] + gancho), ponta)

    ps = []
    for lado in (1, -1):
        x = lado * 0.62
        ps.append(caixa("perna", (x - 0.05, Y_FIM + 0.125, DESCE_PATOLA + 0.03), (x + 0.05, Y_FIM + 0.225, 0.98), M["haste"], 0.008))
        ps.append(caixa("sapata", (x - 0.16, Y_FIM + 0.04, DESCE_PATOLA), (x + 0.16, Y_FIM + 0.31, DESCE_PATOLA + 0.04), M["aco"], 0.008))
    unir("patolas", ps)

    # Pose de repouso: braços para a frente, como o caminhão anda vazio.
    t = math.radians(ANGULO_REPOUSO)
    objs = bpy.data.objects
    objs["braco"].rotation_euler = (t, 0, 0)
    sobe = Vector((0, -math.sin(t), math.cos(t)))
    v = p + sobe * OLHAL - c
    for nome in ("cilindro", "haste"):
        objs[nome].rotation_euler = (math.atan2(-v.y, v.z), 0, 0)
    objs["haste"].scale = (1, 1, v.length)
    for nome in ("corrente_f", "corrente_t"):
        objs[nome].location = p + sobe * BRACO


if __name__ == "__main__":
    executar(NOME, construir, comprimento=7.2, alvo_z=1.4)
