"""Gera o bitrem baú Transilha: duas carretas de dois eixos com as peças do baú
simples (gerar_bau.py), mais curtas.

As faixas correm as duas e sobem no fim da de trás, que dali em diante é toda
azul-escura, com as portas. O nome só se lê inteiro com as duas engatadas, e
cada lado parte no mesmo lugar:
  à esquerda, da frente para trás    TRANS | ILHA
  à direita, de trás para a frente   TRANS | ILHA
Na da frente, atrás do baú, o chassi desce e leva a quinta roda, entre os dois
eixos (bitrem.py tem o que é comum aos bitrens). Ele não deixa o baú da frente
encostar na doca: os paletes dele passam por dentro do de trás.

O jogo mexe nos mesmos objetos do baú (porta_e e porta_d, só na de trás;
paletes_1 … _5 na da frente e _6 na de trás; pes, lanternas, roda_<eixo><e|d>) e
nos da passagem entre as duas:
  porta_enrolar   uma em cada carreta, a de trás da primeira e a da frente da
                  segunda, com a origem em cima: abre encolhendo em Y
  ponte           a chapa da carreta da frente, em pé contra a porta, com a
                  origem na dobradiça: desce para trás, girando 90° em X, até
                  apoiar na soleira da outra

    python3 ferramentas/blender/carretas/gerar_bitrem_bau.py

Saída: assets/modelos/carretas/bitrem_bau_<dianteira|traseira>.glb e as
colisões em veiculos/dados/carretas/.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerar_bau as u  # noqa: E402
import carreta  # noqa: E402
from bitrem import EIXOS_D, EIXOS_T, Y_QUADRO, Y_RODA, Y_VIGA, Y_VIGA_BAIXA, Z_BAIXO, Z_FIM_D, Z_PES, Z_PESCOCO, Z_QUINTA, chassi_dianteiro, colisao_dianteira, tex_longo  # noqa: E402
from carreta import W, bl, caixa_corpo, cilindro_corpo, dos_dois_lados  # noqa: E402
from comum import Malha, material, nova_img, np, pasta_temporaria, ret, salvar_png, unir  # noqa: E402
from transilha import AZUL_ESCURO  # noqa: E402

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

DIANTEIRA = dict(Z_F=-0.55, Z_T=4.85, CANTO=0.17, FILEIRAS=5, PASSO_PALETE=1.04, NERVURAS=4, Z_DOBRA=None, CAUDA=False, PASSAGEM_F=False)
# A frente da de trás é quase quadrada, para o vão deixar passar dois paletes.
TRASEIRA = dict(Z_F=-0.55, Z_T=6.45, CANTO=0.05, FILEIRAS=6, PASSO_PALETE=1.115, NERVURAS=5, Z_DOBRA=4.55, CAUDA=True, PASSAGEM_F=True)
# Carga pesada: cada palete leva perto de 1,75 t.
TIPOS = ("sacos", "tambor", "engradado", "sacos", "papelao")
Y_NOME, ALTURA_NOME, EMBLEMA = 1.48, 1.0, 1.0
Y_VAO = (u.Y_PISO + 0.016, u.Y_TOPO - 0.11)


def tex_enrolar():
    """Uma lâmina da porta de enrolar (0,11 m de altura)."""
    w, h = 64, 32
    yy = np.mgrid[0:h, 0:w][0] / h
    img = nova_img(w, h, (0.66, 0.67, 0.69))
    img[..., :3] *= (0.80 + 0.30 * np.sin(np.pi * yy) ** 0.7)[..., None]
    ret(img, 0, h - 3, w, h, (0.24, 0.25, 0.26))
    return np.clip(img, 0, 1)


def materiais(placa):
    pasta = pasta_temporaria()
    png = lambda n, im: salvar_png("bitrem_bau_" + n, im, pasta)
    M = u.materiais(placa)
    M["proporcao"] = {}
    for parte in ("TRANS", "ILHA"):
        img, M["proporcao"][parte] = carreta.tex_nome(parte, AZUL_ESCURO, inclina=0.20)
        M[parte] = material("letreiro_" + parte.lower(), (1, 1, 1), 0.05, 0.42, png(parte.lower(), img), recorte=True)
    M["enrolar"] = material("porta_enrolar", (1, 1, 1), 0.35, 0.45, png("enrolar", tex_enrolar()))
    M["longo"] = material("veiculo_longo", (1, 1, 1), 0.0, 0.5, png("longo", tex_longo()))
    return M


def lateral(M, det, lado, texto, z_vao, para):
    """O pedaço do nome junto do vão entre as carretas, que fica em z_vao, e o
    emblema depois de ILHA. `para` é o lado para onde o nome corre (±1 em Z)."""
    comp = ALTURA_NOME * M["proporcao"][texto]
    a, b = sorted((z_vao, z_vao + para * comp))
    u.quad_lateral(det, lado, a, b, Y_NOME, Y_NOME + ALTURA_NOME, M[texto])
    if texto == "ILHA":
        a, b = sorted((z_vao + para * (comp + 0.10), z_vao + para * (comp + 0.10 + EMBLEMA)))
        u.quad_lateral(det, lado, a, b, Y_NOME, Y_NOME + EMBLEMA, M["emblema"])
    print(texto, "%.2f m, de %.2f a %.2f" % (comp, a, b))


def porta_enrolar(M, z):
    """A porta de enrolar no vão, com a origem em cima."""
    y0, y1 = Y_VAO
    x = u.MEIO_VAO
    m = Malha("laminas")
    n = (y1 - y0) / 0.11
    for dz, s in ((0.012, 1), (-0.012, -1)):
        q = [(-s * x, y0, z + dz), (s * x, y0, z + dz), (s * x, y1, z + dz), (-s * x, y1, z + dz)]
        m.face([bl(*p) for p in q], M["enrolar"], [(0, 0), (8, 0), (8, n), (0, n)])
    partes = [m.objeto(), caixa_corpo("barra", (-x, y0, z - 0.020), (x, y0 + 0.07, z + 0.020), M["aco"], 0.004)]
    partes.append(caixa_corpo("puxador", (-0.14, y0 + 0.09, z - 0.026), (0.14, y0 + 0.12, z + 0.026), M["aco_escuro"], 0.004))
    ob = unir("porta_enrolar", partes)
    o = bl(0.0, y1, z)
    ob.data.transform(Matrix.Translation((-o[0], -o[1], -o[2])))
    ob.location = o
    return ob


def ponte(M):
    """A chapa que liga os dois assoalhos, em pé. Deitada, passa 7 cm da
    soleira da carreta de trás."""
    y, z = u.Y_PISO + 0.035, u.Z_T + 0.030
    comp = Z_QUINTA - 0.55 + 0.07 - z
    partes = [caixa_corpo("chapa_ponte", (-1.08, y + 0.02, z - 0.008), (1.08, y + comp, z + 0.008), M["aco"], 0.004)]
    partes.append(caixa_corpo("borda_ponte", (-1.08, y + comp - 0.09, z + 0.008), (1.08, y + comp - 0.01, z + 0.011), M["faixa_laranja"]))
    for x in (-0.72, 0.0, 0.72):
        partes.append(caixa_corpo("reforco_ponte", (x - 0.03, y + 0.06, z + 0.008), (x + 0.03, y + comp - 0.11, z + 0.028), M["aco_escuro"], 0.004))
    partes.append(cilindro_corpo("pino_ponte", (0, y, z), 0.016, 2.16, "X", M["aco_escuro"], 8))
    ob = unir("ponte", partes)
    o = bl(0.0, y, z)
    ob.data.transform(Matrix.Translation((-o[0], -o[1], -o[2])))
    ob.location = o
    return ob


def quadro_da_frente(M):
    """Os montantes, a verga e a soleira do vão na frente da carreta de trás."""
    z = u.Z_F
    partes = dos_dois_lados("montante_frente", u.MEIO_VAO, W - 0.006, u.Y_PISO, u.Y_TOPO - 0.02, z - 0.004, z + 0.085, M["aluminio"], 0.006)
    partes.append(caixa_corpo("verga_frente", (-u.MEIO_VAO, Y_VAO[1], z - 0.004), (u.MEIO_VAO, u.Y_TOPO - 0.02, z + 0.085), M["aluminio"], 0.006))
    partes.append(caixa_corpo("soleira_frente", (-u.MEIO_VAO, u.Y_PISO - 0.04, z - 0.004), (u.MEIO_VAO, Y_VAO[0], z + 0.085), M["aco"], 0.006))
    return partes


def terminar(M, det, partes, eixos):
    partes.append(det.objeto())
    unir("carroceria", partes)
    u.paletes(M, TIPOS, 33)
    carreta.pes_de_apoio(M, Z_PES, y_topo=Y_QUADRO + 0.02)
    carreta.rodas(M, eixos, Y_RODA)
    carreta.colisao("caixa", (-W, Y_QUADRO, u.Z_F), (W, u.Y_TOPO + 0.05, u.Z_T))


def dianteira():
    u.medir(**DIANTEIRA)
    M = materiais("IHB-1991")
    det = Malha("detalhes")
    partes = chassi_dianteiro(M, det, u.Z_F + 0.05, u.Z_T) + carreta.pino_rei(M, u.Z_F + 0.06) + u.travessas(M, 12)
    partes += u.caixa_do_bau(M)
    u.emblema_da_frente(M, det)
    lateral(M, det, -1, "TRANS", u.Z_T - 0.30, -1)
    lateral(M, det, 1, "ILHA", u.Z_T - 0.30, -1)
    partes += u.ferramentas(M, 1, 3.60, 4.60) + u.ferramentas(M, -1, 3.40, 4.60)
    partes += u.estepes(M, (2.95,)) + u.tanques_de_ar(M, (2.80,))
    partes += carreta.eixos(M, EIXOS_D, Y_RODA, Y_VIGA_BAIXA)
    partes += carreta.para_lamas(M, EIXOS_D, Y_RODA)
    partes += carreta.traseira(M, det, Z_FIM_D, -0.10, parabarro=(-0.36, 0.20))
    # A placa, embaixo da travessa de trás do chassi.
    partes.append(caixa_corpo("suporte_placa", (-0.21, -0.395, Z_FIM_D - 0.105), (0.21, -0.225, Z_FIM_D - 0.085), M["chassi"], 0.004))
    a, b = bl(-0.20, -0.38, Z_FIM_D - 0.081), bl(0.20, -0.245, Z_FIM_D - 0.081)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["placa"])
    partes += u.luzes_laterais(M, (0.6, 2.5, 4.4)) + u.luzes_do_alto(M, tras=False) + u.tomadas(M)
    # As tomadas para a carreta de trás, embaixo da soleira.
    for x, m in ((-0.30, "vermelho"), (-0.18, "pintura"), (0.22, "aco")):
        partes.append(cilindro_corpo("tomada_tras", (x, 0.12, u.Z_T + 0.025), 0.028, 0.05, "Z", M[m], 10))
    terminar(M, det, partes, EIXOS_D)
    porta_enrolar(M, u.Z_T - 0.030)
    ponte(M)
    colisao_dianteira(u.Z_T)


def traseira():
    u.medir(**TRASEIRA)
    M = materiais("IHB-1992")
    det = Malha("detalhes")
    partes = carreta.longarinas(M, u.Z_F + 0.05, u.Z_T - 0.10, Y_QUADRO, 0.0, Y_VIGA, z_pescoco=Z_PESCOCO, z_baixo=Z_BAIXO)
    partes += carreta.pino_rei(M, u.Z_F + 0.06) + u.travessas(M, 15)
    partes += u.caixa_do_bau(M) + quadro_da_frente(M) + u.batentes(M)
    lateral(M, det, -1, "ILHA", -0.30, 1)
    lateral(M, det, 1, "TRANS", -0.30, 1)
    partes += u.estepes(M, (2.95,)) + u.tanques_de_ar(M, (2.80,))
    partes += carreta.eixos(M, EIXOS_T, Y_RODA, Y_VIGA)
    partes += carreta.para_lamas(M, EIXOS_T, Y_RODA)
    partes += carreta.traseira(M, det, u.Z_T, Y_QUADRO - 0.01)
    partes += u.placa_de_tras(M, det)
    partes += u.luzes_laterais(M, (0.4, 2.4, 4.4, 6.0)) + u.luzes_do_alto(M, frente=False) + u.tomadas(M)
    for lado in (1, -1):
        u.porta(M, lado, "faixa_escura", M["longo"] if lado == -1 else None)
    terminar(M, det, partes, EIXOS_T)
    porta_enrolar(M, u.Z_F + 0.045)
    carreta.colisao("chassi", (-0.52, Y_VIGA, Z_BAIXO), (0.52, Y_QUADRO, u.Z_T - 0.1))


if __name__ == "__main__":
    for parte in (dianteira, traseira):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        carreta.COLISAO.clear()
        parte()
        carreta.exportar("bitrem_bau_" + parte.__name__)
