"""Gera a cegonha: o semirreboque de dois andares que leva carros.

Três eixos com rodado duplo (só visual), pescoço sobre a quinta roda com o
pino-rei, andar de baixo de chapa furada, andar de cima apoiado em colunas, a
seção de trás do andar de cima (que abaixa até o andar de baixo, para os
carros subirem), a rampa traseira (que desce até o chão), pés de apoio,
para-choque zebrado e lanternas. Estilo PS2.

Gera também a colisão (veiculos/dados/carretas/cegonha_colisao.tscn) com as
mesmas medidas: as partes fixas e os pivôs "rampa_traseira" e
"secao_superior", que a Carreta gira entre as posições das rampas.

Coordenadas: as medidas estão no corpo da carreta, como a Godot usa (x para a
direita, y para cima, z para trás, origem no pino-rei, a 1,30 m do chão). O
modelo é feito no Blender com o chão em z = 0 e exportado com a origem no
pino-rei.

    blender --background --python ferramentas/blender/carretas/gerar_cegonha.py [-- --previa]

Saída: assets/modelos/carretas/cegonha.glb e veiculos/dados/carretas/cegonha_colisao.tscn
"""

import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, ".."))  # comum.py
sys.path.insert(0, os.path.join(AQUI, "..", "carros"))  # caminhao.py
import comum  # noqa: E402

comum.geometria(raio_roda=0.45)
from comum import *  # noqa: E402,F403
from comum import np  # noqa: E402
import caminhao  # noqa: E402

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

NOME = "cegonha"
ALTURA_PINO = 1.30
COR_PINTURA = (0.18, 0.32, 0.58)    # azul de transportadora
W = 1.25                            # meia largura dos andares
EIXOS = (8.8, 10.1, 11.4)
RODA_X = 0.95
DUPLA = 0.28
Y_RODA = -0.85                      # centro das rodas (no corpo)
# Andares (no corpo): topo do andar de baixo e do de cima, e onde começam e terminam.
Y_BAIXO = -0.25
Z_BAIXO_F, Z_BAIXO_T = 1.4, 13.2
Y_CIMA = 1.35
Z_CIMA_F = 0.5
HINGE_SECAO = (0.0, Y_CIMA, 8.2)
COMPRIMENTO_SECAO = 5.0
HINGE_RAMPA = (0.0, Y_BAIXO, Z_BAIXO_T)
COMPRIMENTO_RAMPA = 3.0
LARGURA_RAMPA = 1.15                # meia largura
POSTES_Z = (1.6, 4.0, 6.4, 8.05)

RAIZ = comum.RAIZ
SAIDA_GLB = os.path.join(RAIZ, "assets", "modelos", "carretas", NOME + ".glb")
SAIDA_COLISAO = os.path.join(RAIZ, "veiculos", "dados", "carretas", NOME + "_colisao.tscn")

# Caixas de colisão: (nome, pivô ou None, centro, tamanho), no corpo (ou no pivô).
COLISAO = []


def bl(x, y, z):
    """Do corpo da carreta (Godot) para o Blender (chão em z = 0)."""
    return (x, -z, y + ALTURA_PINO)


def caixa_corpo(nome, a, b, m, chanfro=0.01, colide=False, pivo=None, segmentos=1):
    """Caixa entre os cantos a e b (no corpo, ou no pivô, se houver). Com
    `segmentos` 2 ou mais, o chanfro é arredondado (e com tampas retas); a
    colisão é sempre a caixa inteira."""
    pa, pb = bl(*a), bl(*b)
    c0 = tuple(min(pa[i], pb[i]) for i in range(3))
    c1 = tuple(max(pa[i], pb[i]) for i in range(3))
    if segmentos > 1:
        perfil = [(c0[1], c0[2]), (c1[1], c0[2]), (c1[1], c1[2]), (c0[1], c1[2])]
        ob = solido_extrudado(nome, perfil, c0[0], c1[0], m, chanfro=chanfro,
                              segmentos=segmentos, tampas_retas=True)
    else:
        ob = caixa(nome, c0, c1, m, chanfro)
    if colide:
        colisao(nome, a, b, pivo)
    return ob


def colisao(nome, a, b, pivo=None):
    """Guarda a caixa de colisão entre os cantos a e b."""
    centro = tuple((a[i] + b[i]) / 2 for i in range(3))
    tamanho = tuple(abs(a[i] - b[i]) for i in range(3))
    COLISAO.append((nome, pivo, centro, tamanho))


def tex_chapa():
    """Chapa furada dos andares."""
    n = 64
    img = nova_img(n, n, (0.50, 0.51, 0.53))
    yy, xx = np.mgrid[0:n, 0:n]
    furos = (np.hypot((xx % 16) - 8, (yy % 16) - 8) < 3.2)
    img[furos, :3] = (0.08, 0.08, 0.09)
    return img


def chapa_piso(nome, x0, x1, y_topo, z0, z1, m, passo=0.4):
    """Piso de chapa furada (só a face de cima, um pouco acima de y_topo): a
    caixa embaixo fica de aço liso, sem a textura esticada nas bordas."""
    malha = Malha(nome)
    a, b = bl(x0, y_topo + 0.003, z1), bl(x1, y_topo + 0.003, z0)
    pts = [(a[0], a[1], a[2]), (b[0], a[1], a[2]), (b[0], b[1], a[2]), (a[0], b[1], a[2])]
    u, v = (x1 - x0) / passo, (z1 - z0) / passo
    malha.face(pts, m, [(0, 0), (u, 0), (u, v), (0, v)])
    return malha.objeto()


def pivo(nome, partes, hinge):
    """Junta as partes num objeto com a origem na dobradiça."""
    ob = unir(nome, partes)
    h = bl(*hinge)
    ob.data.transform(Matrix.Translation((-h[0], -h[1], -h[2])))
    ob.location = h
    return ob


def construir():
    pasta = pasta_temporaria()
    T = {
        "chapa": salvar_png("cegonha_chapa", tex_chapa(), pasta),
        "zebrado": salvar_png("cegonha_zebrado", caminhao.tex_zebrado(), pasta),
        "lanterna": salvar_png("cegonha_lanterna", caminhao.tex_lanterna(), pasta),
        "ambar": salvar_png("cegonha_ambar", caminhao.tex_ambar(), pasta),
        "placa": salvar_png("cegonha_placa", tex_placa("IHC-1984"), pasta),
        "nome": salvar_png("cegonha_letreiro", tex_letreiro("TRANSILHA", 4, (0.95, 0.95, 0.95)), pasta),
        "roda": salvar_png("cegonha_roda", caminhao.tex_roda((0.78, 0.79, 0.80), 0.28, 6), pasta),
        "pneu": salvar_png("cegonha_pneu", tex_pneu(), pasta),
        "flanco": salvar_png("cegonha_flanco", tex_flanco("ASFALTEC CARGA 1000-20"), pasta),
    }
    M = materiais_basicos(COR_PINTURA, metal_pintura=0.08, aspereza_pintura=0.40)   # sólida de frota
    M.update({
        "chapa": material("chapa_furada", (1, 1, 1), 0.6, 0.5, T["chapa"]),
        "zebrado": material("zebrado", (1, 1, 1), 0.1, 0.5, T["zebrado"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "ambar": material("ambar", (1, 1, 1), 0.1, 0.2, T["ambar"], emissao=0.5),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_cegonha", (1, 1, 1), 0.3, 0.3, T["nome"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.5, 0.35, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
        "aco": material("aco_cinza", (0.30, 0.30, 0.32), 0.6, 0.45),
        "flanco": material("flanco", (1, 1, 1), 0.0, 0.8, T["flanco"]),
    })
    partes = []
    det = Malha("detalhes")

    # ---------------------------------------------- pescoço e pino-rei
    # Pescoço e degrau numa peça só (um L de lado), sem o vinco entre os dois;
    # a colisão continua as duas caixas.
    perfil = [bl(0, y, z)[1:] for z, y in ((-0.6, 0.0), (1.0, 0.0), (1.0, -0.25), (1.4, -0.25), (1.4, 0.50), (-0.6, 0.50))]
    partes.append(solido_extrudado("pescoco", perfil, -W, W, M["pintura"], chanfro=0.045, segmentos=3, tampas_retas=True))
    colisao("pescoco", (-W, 0.0, -0.6), (W, 0.50, 1.0))
    colisao("degrau_pescoco", (-W, -0.25, 1.0), (W, 0.50, 1.4))
    partes.append(caixa_corpo("chapa_pino", (-0.55, -0.02, -0.4), (0.55, 0.0, 0.6), M["aco"], 0.0))
    p = bl(0.0, -0.10, 0.0)
    partes.append(cilindro("pino_rei", p, 0.05, 0.16, "Z", M["aco"], 10))
    # Letreiro nas laterais do pescoço.
    for lado in (1, -1):
        x = lado * (W + 0.004)
        y0, y1 = -(0.9), 0.3
        z0, z1 = ALTURA_PINO + 0.12, ALTURA_PINO + 0.38
        pts = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        det.face(pts if lado == 1 else [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], M["nome"], uvs)

    # ---------------------------------------------- andar de baixo
    partes.append(caixa_corpo("andar_baixo", (-W, Y_BAIXO - 0.15, Z_BAIXO_F), (W, Y_BAIXO, Z_BAIXO_T), M["aco"], 0.0, True))
    partes.append(chapa_piso("piso_baixo", -W, W, Y_BAIXO, Z_BAIXO_F, Z_BAIXO_T, M["chapa"]))
    for lado in (1, -1):
        a, b = sorted((lado * 0.40, lado * 0.55))
        partes.append(caixa_corpo("viga", (a, Y_BAIXO - 0.55, Z_BAIXO_F), (b, Y_BAIXO - 0.15, Z_BAIXO_T), M["chassi"], 0.0))
        a, b = sorted((lado * (W - 0.08), lado * W))
        partes.append(caixa_corpo("borda_baixo", (a, Y_BAIXO, Z_BAIXO_F), (b, Y_BAIXO + 0.12, Z_BAIXO_T), M["pintura"], 0.015, True, segmentos=2))
        partes.append(caixa_corpo("longarina_lateral", (a, Y_BAIXO - 0.30, Z_BAIXO_F), (b, Y_BAIXO - 0.15, Z_BAIXO_T), M["pintura"], 0.015, segmentos=2))
    for z in np.linspace(Z_BAIXO_F + 0.4, Z_BAIXO_T - 0.4, 8):
        partes.append(caixa_corpo("travessa", (-W, Y_BAIXO - 0.30, z - 0.04), (W, Y_BAIXO - 0.15, z + 0.04), M["chassi"], 0.0))

    # ---------------------------------------------- colunas e andar de cima
    for lado in (1, -1):
        a, b = sorted((lado * (W - 0.12), lado * W))
        for z in POSTES_Z:
            partes.append(caixa_corpo("coluna", (a, Y_BAIXO, z - 0.06), (b, Y_CIMA - 0.10, z + 0.06), M["pintura"], 0.015, True, segmentos=2))
    z_fixo_t = HINGE_SECAO[2]
    partes.append(caixa_corpo("andar_cima", (-W, Y_CIMA - 0.10, Z_CIMA_F), (W, Y_CIMA, z_fixo_t), M["aco"], 0.0, True))
    partes.append(chapa_piso("piso_cima", -W, W, Y_CIMA, Z_CIMA_F, z_fixo_t, M["chapa"]))
    for lado in (1, -1):
        a, b = sorted((lado * (W - 0.08), lado * W))
        partes.append(caixa_corpo("borda_cima", (a, Y_CIMA, Z_CIMA_F), (b, Y_CIMA + 0.12, z_fixo_t), M["pintura"], 0.015, True, segmentos=2))
        partes.append(caixa_corpo("longarina_cima", (a, Y_CIMA - 0.28, Z_CIMA_F), (b, Y_CIMA - 0.10, z_fixo_t), M["pintura"], 0.015, segmentos=2))
    partes.append(caixa_corpo("batente_cima", (-W, Y_CIMA, Z_CIMA_F), (W, Y_CIMA + 0.16, Z_CIMA_F + 0.10), M["pintura"], 0.015, True, segmentos=2))
    for lado in (1, -1):
        partes.append(caixa_corpo("luz_alta", (lado * W - 0.05, Y_CIMA + 0.12, Z_CIMA_F - 0.02), (lado * W + 0.05, Y_CIMA + 0.20, Z_CIMA_F + 0.04), M["ambar"], 0.005))

    # ---------------------------------------------- seção de trás do andar de cima (pivô)
    hx, hy, hz = HINGE_SECAO
    sec = []
    L = COMPRIMENTO_SECAO
    sec.append(caixa_corpo("secao", (-W, hy - 0.10, hz), (W, hy, hz + L), M["aco"], 0.0, True, "secao_superior"))
    sec.append(chapa_piso("piso_secao", -W, W, hy, hz, hz + L, M["chapa"]))
    for lado in (1, -1):
        a, b = sorted((lado * (W - 0.08), lado * W))
        sec.append(caixa_corpo("borda_secao", (a, hy, hz), (b, hy + 0.12, hz + L), M["pintura"], 0.015, True, "secao_superior", segmentos=2))
        sec.append(caixa_corpo("longarina_secao", (a, hy - 0.28, hz), (b, hy - 0.10, hz + L), M["pintura"], 0.015, segmentos=2))
    sec.append(caixa_corpo("pistao_secao", (-0.06, hy - 0.9, hz + 1.0), (0.06, hy - 0.12, hz + 1.12), M["aco"], 0.0))

    # ---------------------------------------------- rampa traseira (pivô)
    rx, ry, rz = HINGE_RAMPA
    ram = []
    ram.append(caixa_corpo("rampa", (-LARGURA_RAMPA, ry - 0.08, rz), (LARGURA_RAMPA, ry, rz + COMPRIMENTO_RAMPA), M["aco"], 0.0, True, "rampa_traseira"))
    ram.append(chapa_piso("piso_rampa", -LARGURA_RAMPA, LARGURA_RAMPA, ry, rz, rz + COMPRIMENTO_RAMPA, M["chapa"]))
    for lado in (1, -1):
        a, b = sorted((lado * (LARGURA_RAMPA - 0.06), lado * LARGURA_RAMPA))
        ram.append(caixa_corpo("borda_rampa", (a, ry - 0.08, rz), (b, ry + 0.06, rz + COMPRIMENTO_RAMPA), M["zebrado"], 0.004))

    # ---------------------------------------------- traseira, pés e para-lamas
    zt = Z_BAIXO_T
    partes.append(caixa_corpo("parachoque_t", (-1.10, -0.95, zt - 0.20), (1.10, -0.80, zt - 0.10), M["zebrado"], 0.008))
    for lado in (1, -1):
        partes.append(caixa_corpo("suporte_parachoque", (lado * 0.48 - 0.04, -0.82, zt - 0.40), (lado * 0.48 + 0.04, Y_BAIXO - 0.15, zt - 0.30), M["chassi"], 0.0))
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.66, lado * 1.06))
        partes.append(caixa_corpo("caixa_lanterna", (x0 - 0.02, Y_BAIXO - 0.62, zt - 0.30), (x1 + 0.02, Y_BAIXO - 0.42, zt - 0.12), M["chassi"], 0.006))
        a, b = bl(x0, Y_BAIXO - 0.60, zt - 0.115), bl(x1, Y_BAIXO - 0.44, zt - 0.115)
        lan.quad_traseiro(min(a[0], b[0]), max(a[0], b[0]), a[2], b[2], a[1], M["lanterna"], espelhar_uv=(lado < 0))
        aro_retangular(det, min(a[0], b[0]), max(a[0], b[0]), a[2], b[2], a[1], 0.012, 0.012, M["borracha"], frente=False)
    # Luzes laterais âmbar na longarina, fora das rodas.
    for z in (3.0, 5.2, 7.3, 12.7):
        for lado in (1, -1):
            a, b = sorted((lado * W, lado * (W + 0.02)))
            partes.append(caixa_corpo("luz_lateral", (a, Y_BAIXO - 0.27, z - 0.06), (b, Y_BAIXO - 0.18, z + 0.06), M["ambar"], 0.004))
    a, b = bl(-0.20, Y_BAIXO - 0.62, zt - 0.115), bl(0.20, Y_BAIXO - 0.47, zt - 0.115)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1] - 0.003, M["placa"])
    for z in EIXOS:
        for lado in (1, -1):
            a, b = sorted((lado * (RODA_X - DUPLA - 0.18), lado * (RODA_X + 0.17)))
            partes.append(caixa_corpo("paralama", (a, Y_BAIXO - 0.20, z - 0.55), (b, Y_BAIXO - 0.15, z + 0.55), M["chassi"], 0.004))
    # Pés de apoio (o jogo os esconde quando a carreta engata).
    pes = []
    for lado in (1, -1):
        x = lado * 1.0
        pes.append(caixa_corpo("pe", (x - 0.06, -1.22, 1.54), (x + 0.06, -0.40, 1.66), M["chassi"], 0.006))
        pes.append(caixa_corpo("sapata", (x - 0.15, -1.30, 1.45), (x + 0.15, -1.24, 1.75), M["chassi"], 0.004))
    pes.append(caixa_corpo("travessa_pes", (-1.0, -0.80, 1.57), (1.0, -0.74, 1.63), M["chassi"], 0.0))
    pes.append(caixa_corpo("manivela", (1.06, -0.62, 1.56), (1.20, -0.58, 1.64), M["aco"], 0.0))

    partes.append(det.objeto())
    unir("carroceria", partes)
    lan.objeto().name = "lanternas"
    unir("pes", pes)
    pivo("secao_superior", sec, HINGE_SECAO)
    pivo("rampa_traseira", ram, HINGE_RAMPA)
    rodas(M)


def rodas(M):
    kw = dict(mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"],
              mat_interno=M["chassi"], largura=0.26, raio_aro=0.28, lados=18, mat_flanco=M["flanco"])
    for i, z in enumerate(EIXOS):
        for sufixo, lado in (("e", -1), ("d", 1)):
            nome = "roda_%d%s" % (i + 1, sufixo)
            fora = comum.roda(nome, Vector(bl(lado * RODA_X, Y_RODA, z)), lado, **kw)
            dentro = comum.roda(nome + "_dupla", Vector(bl(lado * (RODA_X - DUPLA), Y_RODA, z)), lado, **kw)
            bpy.ops.object.select_all(action="DESELECT")
            fora.select_set(True)
            dentro.select_set(True)
            bpy.context.view_layer.objects.active = fora
            bpy.ops.object.join()
            fora.name = nome


def gravar_colisao():
    """Escreve a cena de colisão para a Godot."""
    formas = []
    blocos = []
    pivos = {"secao_superior": HINGE_SECAO, "rampa_traseira": HINGE_RAMPA}
    fixos = [c for c in COLISAO if c[1] is None]
    for i, (nome, pv, centro, tamanho) in enumerate(COLISAO):
        formas.append('[sub_resource type="BoxShape3D" id="forma_%d"]\nsize = Vector3(%.4f, %.4f, %.4f)\n' % (i, *tamanho))
    linhas = ['[gd_scene load_steps=%d format=3]\n' % (len(COLISAO) + 1)]
    linhas += formas
    linhas.append('[node name="ColisaoCegonha" type="Node3D"]\n')

    def no(nome, pai, centro, i):
        return ('[node name="%s" type="CollisionShape3D" parent="%s"]\n'
                'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.4f, %.4f, %.4f)\n'
                'shape = SubResource("forma_%d")\n' % (nome, pai, *centro, i))

    for i, (nome, pv, centro, tamanho) in enumerate(COLISAO):
        if pv is None:
            blocos.append(no("%s_%d" % (nome, i), ".", centro, i))
    for nome_pivo, h in pivos.items():
        blocos.append('[node name="%s" type="Node3D" parent="."]\n'
                      'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.4f, %.4f, %.4f)\n' % (nome_pivo, *h))
        for i, (nome, pv, centro, tamanho) in enumerate(COLISAO):
            if pv == nome_pivo:
                local = tuple(centro[k] - h[k] for k in range(3))
                blocos.append(no("%s_%d" % (nome, i), nome_pivo, local, i))
    os.makedirs(os.path.dirname(SAIDA_COLISAO), exist_ok=True)
    with open(SAIDA_COLISAO, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas + blocos))
    print("Colisão:", SAIDA_COLISAO, len(COLISAO), "caixas,", len(fixos), "fixas")


def deslocar(dz):
    for o in bpy.data.objects:
        if o.parent is None:
            o.location.z += dz


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    gravar_colisao()
    # A origem do modelo é o pino-rei.
    deslocar(-ALTURA_PINO)
    os.makedirs(os.path.dirname(SAIDA_GLB), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=SAIDA_GLB, export_format="GLB", export_yup=True,
                              export_apply=True, export_image_format="AUTO")
    print("Exportado:", SAIDA_GLB)
    deslocar(ALTURA_PINO)
    if "--previa" in args:
        # Centraliza a carreta para a prévia (o pino-rei fica na frente).
        for o in bpy.data.objects:
            if o.parent is None:
                o.location.y += 6.6
        previa(NOME, 14.0, alvo_z=1.4)
