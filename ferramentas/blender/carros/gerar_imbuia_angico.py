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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # comum.py
import comum  # noqa: E402

comum.geometria(eixo_diant=2.40, eixo_tras=-1.70, raio_roda=0.50)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402
import caminhao  # noqa: E402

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


def tex_chapa():
    """Assoalho de chapa xadrez, gasto."""
    n = 128
    img = nova_img(n, n, (0.20, 0.20, 0.21))
    yy, xx = np.mgrid[0:n, 0:n]
    a = ((xx + yy) % 16 < 3) & ((xx - yy) % 32 < 14)
    b = ((xx - yy) % 16 < 3) & ((xx + yy + 16) % 32 < 14)
    img[a | b, :3] = (0.36, 0.36, 0.37)
    rng = np.random.default_rng(4)
    img[..., :3] *= (0.85 + 0.25 * rng.random((8, 8)).repeat(16, 0).repeat(16, 1))[..., None]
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
        "roda": salvar_png("angico_roda", caminhao.tex_roda((0.78, 0.78, 0.76), 0.30, 6), pasta),
        "pneu": salvar_png("angico_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("angico_flanco", tex_flanco("ASFALTEC CARGA 900-20"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.05, aspereza_pintura=0.40)
    M.update({
        "grade": material("grade", (1, 1, 1), 0.2, 0.5, T["grade"]),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "chapa": material("chapa_xadrez", (1, 1, 1), 0.6, 0.5, T["chapa"]),
        "corrente": material("corrente", (1, 1, 1), 0.7, 0.45, T["corrente"], recorte=True, repetir=True),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, T["zebrado"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (1, 1, 1), 0.1, 0.2, T["ambar"], emissao=0.5),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_angico", (1, 1, 1), 0.1, 0.5, T["nome"], recorte=True),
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
    arco = [p for p in arco_caixa(EIXO_DIANT, 0.63, 0.84, pontos=11, expoente=2.2) if p[0] > Y_CAB_F + 0.02]
    perfil = sem_repetidos([(Y_CAB_F - 0.02, 0.84), (Y_CAB_F - 0.02, 1.36), (Y_FRENTE - 0.05, 1.33), (Y_FRENTE, 1.28), (Y_FRENTE, 0.84)] + arco)
    saia = solido_extrudado("paralamas", perfil, -1.12, 1.12, M["pintura"], chanfro=0.045, segmentos=2, tampas_retas=True)
    partes.append(saia)

    # motor: fecha o vão entre as caixas de roda
    partes.append(caixa("motor", (-0.56, Y_CAB_F, 0.70), (0.56, Y_FRENTE - 0.14, 1.34), M["chassi"], 0.0))

    def afinar(co):
        co.x *= 1.0 - 0.10 * max(0.0, co.z - 1.30) / 0.32
        return co
    capo = solido_extrudado("capo", [(Y_CAB_F - 0.02, 1.28), (Y_FRENTE - 0.10, 1.28), (Y_FRENTE - 0.13, 1.50), (Y_FRENTE - 0.20, 1.545), (Y_CAB_F - 0.02, 1.63)],
                            -0.94, 0.94, M["pintura"], chanfro=0.045, segmentos=2, ajuste=afinar, tampas_retas=True)
    partes.append(capo)
    sup_capo = Superficie(capo)
    sup_saia = Superficie(saia)
    # moldura preta inteira: grade no meio e um farol em cada ponta
    partes.append(caixa("moldura_frente", (-1.08, Y_FRENTE - 0.02, 0.90), (1.08, Y_FRENTE + 0.02, 1.26), M["plastico"], 0.01))
    y_g = Y_FRENTE + 0.024
    det.quad_frontal(-0.66, 0.66, 0.925, 1.235, y_g, M["grade"])
    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.70, lado * 1.055))
        far.quad_frontal(x0, x1, 0.96, 1.20, y_g, M["farol"], espelhar_uv=(lado < 0))
        aro_retangular(det, x0, x1, 0.96, 1.20, Y_FRENTE + 0.018, 0.018, 0.012, M["cromo"])
    # respiro do capô e trincos de borracha
    for z in (0, 1, 2):
        sup_capo.friso_topo(det, [(-0.30, Y_CAB_F + 0.16 + 0.06 * z), (0.30, Y_CAB_F + 0.16 + 0.06 * z)], 0.028, M["plastico"], desloc=0.003, passos=2)
    partes += sup_capo.peca_lateral("trinco", 2.62, 2.70, 1.33, 1.46, 0.015, M["borracha"], 0.0)
    sup_saia.friso_lateral(det, [(Y_CAB_F + 0.03, 0.88), (Y_CAB_F + 0.03, 1.30)], 0.010, M["junta"], desloc=0.003, passos=4)

    # ---------------------------------------------- para-choque preto
    y_pc = Y_FRENTE + 0.16
    partes.append(caixa("parachoque_d", (-1.16, Y_FRENTE - 0.06, 0.50), (1.16, y_pc, 0.80), M["plastico"], 0.03))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.46, lado * 0.74))
        partes.append(caixa("milha", (x0, y_pc - 0.01, 0.585), (x1, y_pc + 0.012, 0.715), M["cromo"], 0.0))
        partes.append(caixa("gancho", (lado * 0.36 - 0.04, y_pc - 0.02, 0.40), (lado * 0.36 + 0.04, y_pc + 0.05, 0.50), M["chassi"], 0.0))
    partes.append(caixa("suporte_placa", (-0.215, y_pc - 0.01, 0.575), (0.215, y_pc + 0.008, 0.725), M["chassi"], 0.0))
    det.quad_frontal(-0.20, 0.20, 0.585, 0.715, y_pc + 0.011, M["placa"])

    # ---------------------------------------------- cabine
    baixa = solido_extrudado("cabine_baixa", [(Y_CAB_T, 0.84), (Y_CAB_F, 0.84), (Y_CAB_F, Z_CINT), (Y_CAB_T, Z_CINT)],
                             -W_CAB, W_CAB, M["pintura"], chanfro=0.04, segmentos=2, tampas_retas=True)
    partes.append(baixa)
    sup_cab = Superficie(baixa)
    cab = Cabine(Z_CINT, Z_TETO, W_CAB - 0.01, W_CAB - 0.11)
    para_brisa = [(Y_CAB_F - 0.02, Z_CINT), (Y_CAB_F - 0.26, 2.40)]
    alta = cab.solido(para_brisa + [(Y_CAB_F - 0.40, Z_TETO), (Y_CAB_T + 0.08, Z_TETO), (Y_CAB_T, Z_CINT)], M["pintura"], chanfro=0.05)
    partes.append(alta)
    sup_alta = Superficie(alta)
    vid = Malha("vidros")
    cab.vidro_inclinado(vid, *para_brisa, 0.05, 0.05, M["vedacao"], 0.004, True)
    cab.vidro_inclinado(vid, *para_brisa, 0.09, 0.08, M["vidro"], 0.008, True)
    for jan in ([(1.66, 1.68), (1.51, 2.36), (1.34, 2.36), (1.34, 1.68)],
                [(1.28, 1.68), (1.28, 2.36), (0.62, 2.36), (0.62, 1.68)]):
        cab.janela_lateral(vid, jan, M["vidro"], 0.007)
        cabine_moldura_lateral(cab, vid, jan, 0.014, M["vedacao"], 0.012, 0.007)
    cab.vidro_inclinado(vid, (Y_CAB_T, Z_CINT), (Y_CAB_T + 0.08, Z_TETO), 0.20, 0.35, M["vidro"], 0.008, False)
    partes.append(vid.objeto())
    sup_cab.friso_lateral(det, [(0.52, 1.595), (0.52, 0.90), (1.73, 0.90), (1.73, 1.595)], 0.010, M["junta"], desloc=0.003, passos=6)
    sup_alta.friso_lateral(det, [(0.52, 1.61), (0.52, 2.42)], 0.010, M["junta"], desloc=0.003, passos=6)
    # as três faixas, do capô ao fundo da cabine
    for i in range(3):
        z = 1.20 - 0.062 * i
        sup_cab.friso_lateral(det, [(Y_CAB_T + 0.05, z), (Y_CAB_F - 0.045, z)], 0.050, M[f"faixa{i}"], desloc=0.002, passos=2)
        sup_saia.friso_lateral(det, [(Y_CAB_F + 0.045, z), (Y_FRENTE - 0.06, z)] if i == 0 else
                               [(Y_CAB_F + 0.045, z), (Y_CAB_F + 0.10 + (0.20 if i == 1 else 0.06), z)], 0.050, M[f"faixa{i}"], desloc=0.002, passos=4)
    sup_cab.placa_lateral(det, 0.62, 1.22, 1.36, 1.44, M["nome"], desloc=0.004, divisoes=(2, 1), legivel=True)
    partes += sup_cab.peca_lateral("macaneta", 0.60, 0.78, 1.50, 1.54, 0.022, M["plastico"], 0.0)
    partes.append(caixa("pala", (-0.96, Y_CAB_F - 0.30, 2.40), (0.96, Y_CAB_F - 0.10, 2.43), M["plastico"], 0.006))
    for x in (-0.78, -0.26, 0.26, 0.78):
        partes.append(caixa("luz_teto", (x - 0.05, Y_CAB_F - 0.50, Z_TETO - 0.01), (x + 0.05, Y_CAB_F - 0.41, Z_TETO + 0.04), M["ambar"], 0.0))
    for x in (-0.62, 0.06):
        partes.append(caixa("limpador", (x, Y_CAB_F - 0.04, Z_CINT + 0.07), (x + 0.52, Y_CAB_F - 0.012, Z_CINT + 0.09), M["chassi"], 0.0))
    for lado in (1, -1):
        a, b = sorted((lado * (W_CAB - 0.12), lado * (W_CAB + 0.04)))
        for z in (0.44, 0.68):
            partes.append(caixa("degrau", (a, 0.85, z), (b, 1.50, z + 0.04), M["aco"], 0.0))
        a1, b1 = sorted((lado * (W_CAB - 0.12), lado * (W_CAB - 0.08)))
        for y in (0.85, 1.46):
            partes.append(caixa("pe_degrau", (a1, y, 0.44), (b1, y + 0.04, 0.86), M["chassi"], 0.0))
        a, b = sorted((lado * (W_CAB - 0.06), lado * (W_CAB + 0.20)))
        for z in (1.76, 2.22):
            partes.append(caixa("braco_retrovisor", (a, 1.60, z), (b, 1.625, z + 0.025), M["chassi"], 0.0))
        a, b = sorted((lado * (W_CAB + 0.14), lado * (W_CAB + 0.30)))
        partes.append(caixa("retrovisor", (a, 1.57, 1.74), (b, 1.64, 2.26), M["plastico"], 0.012))
        a, b = sorted((lado * (W_CAB + 0.155), lado * (W_CAB + 0.285)))
        det.quad_traseiro(a, b, 1.76, 2.24, 1.566, M["cromo"])

    # ---------------------------------------------- entre os eixos
    partes.append(cilindro("tanque", (0.82, -0.28, 0.74), 0.25, 1.00, "Y", M["aco"], 16))
    partes.append(cilindro("tampa_tanque", (1.05, 0.0, 0.82), 0.05, 0.04, "X", M["chassi"], 10))
    partes.append(caixa("oleo_hidraulico", (-1.08, -0.80, 0.52), (-0.56, -0.24, 1.00), M["braco"], 0.012))
    partes.append(caixa("baterias", (-1.04, -0.18, 0.54), (-0.56, 0.22, 0.90), M["chassi"], 0.01))
    partes.append(cilindro("escape", (1.02, 0.27, 1.80), 0.05, 1.80, "Z", M["aco"], 10))
    partes.append(cilindro("protetor_escape", (1.02, 0.27, 1.80), 0.08, 0.80, "Z", M["chassi"], 10))

    # ---------------------------------------------- assoalho, protetor da cabine e mancais
    partes.append(caixa("base_assoalho", (-0.86, Y_FIM, 0.90), (0.86, 0.32, Z_ASSOALHO - 0.03), M["chassi"], 0.0))
    for y0 in np.linspace(Y_FIM, 0.32, 5)[:-1]:
        q = [(-0.90, y0, Z_ASSOALHO), (0.90, y0, Z_ASSOALHO), (0.90, y0 + 0.9725, Z_ASSOALHO), (-0.90, y0 + 0.9725, Z_ASSOALHO)]
        det.face(q, M["chapa"], [(0, 0), (2, 0), (2, 1), (0, 1)])
    partes += caixa_lados("viga_lateral", 0.88, 1.16, Y_FIM + 0.05, 0.32, 1.03, 1.10, M["braco"], 0.0)
    partes += caixa_lados("aba_assoalho", 0.86, 0.90, Y_FIM, 0.32, 1.03, Z_ASSOALHO, M["braco"], 0.0)
    # batentes de madeira onde a caçamba assenta
    for y in (-1.95, -0.55):
        partes.append(caixa("batente", (-0.80, y - 0.07, Z_ASSOALHO - 0.02), (0.80, y + 0.07, Z_ASSOALHO + 0.008), M["borracha"], 0.0))
    for x in (-0.86, 0.86):
        partes.append(caixa("poste_protetor", (x - 0.035, 0.255, 1.05), (x + 0.035, 0.315, 2.34), M["braco"], 0.0))
    for z in (1.50, 1.90, 2.29):
        partes.append(caixa("barra_protetor", (-0.86, 0.265, z), (0.86, 0.305, z + 0.05), M["braco"], 0.0))
    partes.append(cilindro("giroflex", (0.60, 0.285, 2.40), 0.075, 0.13, "Z", M["ambar"], 12))
    for pe in (EIXO_BRACO, PE_CILINDRO):
        for lado in (1, -1):
            for dx in (-0.085, 0.085):
                x = lado * BRACO_X + dx
                partes.append(solido_extrudado("mancal", [(pe.y - 0.18, 1.08), (pe.y + 0.18, 1.08), (pe.y + 0.08, pe.z + 0.09), (pe.y - 0.08, pe.z + 0.09)],
                                               x - 0.014, x + 0.014, M["aco"], chanfro=0.0))
            partes.append(cilindro("pino_mancal", (lado * BRACO_X, pe.y, pe.z), 0.045, 0.24, "X", M["chassi"], 10))
    # alavancas do comando, do lado do motorista
    for i in range(3):
        partes.append(caixa("alavanca", (-1.14, -0.02 - 0.07 * i, 1.10), (-1.12, 0.0 - 0.07 * i, 1.34), M["haste"], 0.0))
        partes.append(caixa("bola_alavanca", (-1.15, -0.03 - 0.07 * i, 1.33), (-1.11, 0.01 - 0.07 * i, 1.37), M["plastico"], 0.0))
    # para-lamas de trás: chapa em arco sobre o rodado duplo
    for lado in (1, -1):
        a, b = sorted((lado * (RODA_X - DUPLA - 0.14), lado * (RODA_X + 0.17)))
        for s in (1, -1):
            partes.append(solido_extrudado("paralama_t", [(EIXO_TRAS + s * 0.34, 1.035), (EIXO_TRAS + s * 0.36, 1.015), (EIXO_TRAS + s * 0.60, 0.76), (EIXO_TRAS + s * 0.625, 0.775)][::s],
                                           a, b, M["plastico"], chanfro=0.0))
        partes.append(caixa("parabarro", (a, EIXO_TRAS - 0.66, 0.16), (b, EIXO_TRAS - 0.63, 0.80), M["borracha"], 0.0))

    # ---------------------------------------------- traseira
    partes.append(caixa("parachoque_t", (-1.12, Y_FIM - 0.05, 0.60), (1.12, Y_FIM + 0.04, 0.80), M["chassi"], 0.0))
    det.quad_traseiro(-0.36, 0.36, 0.63, 0.77, Y_FIM - 0.054, M["zebrado"])
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.72, lado * 1.09))
        lan.quad_traseiro(x0, x1, 0.62, 0.78, Y_FIM - 0.054, M["lanterna"], espelhar_uv=(lado < 0))
        x = lado * 0.62
        partes.append(caixa("bainha_patola", (x - 0.075, Y_FIM + 0.10, 0.46), (x + 0.075, Y_FIM + 0.25, 1.05), M["braco"], 0.0))
    partes.append(caixa("suporte_placa_t", (-0.21, Y_FIM - 0.03, 0.86), (0.21, Y_FIM - 0.005, 1.01), M["chassi"], 0.0))
    det.quad_traseiro(-0.20, 0.20, 0.87, 1.00, Y_FIM - 0.034, M["placa"])
    # zebrado na testa do assoalho
    det.quad_traseiro(-0.86, 0.86, 1.04, 1.12, Y_FIM - 0.002, M["zebrado"])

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
        bs.append(solido_extrudado("braco", perfil, x - 0.055, x + 0.055, M["braco"], chanfro=0.0))
        # olhal do cilindro, na barriga do braço
        bs.append(cilindro("olhal", (x, p.y, p.z + OLHAL), 0.07, 0.15, "X", M["aco"], 12))
        xc = lado * CORRENTE_X
        bs.append(cilindro("pino_ponta", (lado * (CORRENTE_X + 0.03), p.y, p.z + BRACO), 0.04, 0.22, "X", M["aco"], 10))
        bs.append(cilindro("polia", (xc, p.y, p.z + BRACO), 0.075, 0.05, "X", M["chassi"], 14))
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
        cs.append(cilindro("camisa", (x, c.y, c.z + 0.56), 0.072, 1.06, "Z", M["chassi"], 12))
        cs.append(cilindro("gola", (x, c.y, c.z + 1.07), 0.082, 0.06, "Z", M["aco"], 12))
        hs.append(cilindro("haste", (x, c.y, c.z + 0.50), 0.042, 1.0, "Z", M["haste"], 10))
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
        gancho = [cilindro("argola", (lado * CORRENTE_X, ponta.y, ponta.z - CORRENTE), 0.06, 0.035, "X", M["aco"], 10) for lado in (1, -1)]
        com_origem(unir(nome, [cm.objeto()] + gancho), ponta)

    ps = []
    for lado in (1, -1):
        x = lado * 0.62
        ps.append(caixa("perna", (x - 0.05, Y_FIM + 0.125, DESCE_PATOLA + 0.03), (x + 0.05, Y_FIM + 0.225, 0.98), M["haste"], 0.0))
        ps.append(caixa("sapata", (x - 0.16, Y_FIM + 0.04, DESCE_PATOLA), (x + 0.16, Y_FIM + 0.31, DESCE_PATOLA + 0.04), M["aco"], 0.0))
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
