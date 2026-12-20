"""Peças comuns das carretas (docs/carretas.md), por cima do comum.py.

Chassi de duas longarinas com pescoço, eixos com rodado duplo, feixes de
molas, para-lamas, pés de apoio, traseira (para-choque zebrado, lanternas,
placa e para-barros), o nome da marca em letras grandes e a cena de colisão
para a Godot.

Coordenadas: as medidas estão no corpo da carreta, como a Godot usa (x para a
direita, y para cima, z para trás, origem no pino-rei, a ALTURA_PINO do chão).
bl() converte para o Blender (chão em z = 0).

Importe depois de chamar comum.geometria(raio_roda=...).
"""

import math
import os
import sys

import bpy
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "carros"))  # caminhao.py

import comum  # noqa: E402
import caminhao  # noqa: E402
from comum import np, Malha, aro_retangular, caixa, cilindro, solido_extrudado, tubo  # noqa: E402

ALTURA_PINO = 1.30
RODA_X = 0.95       # centro do pneu de fora
DUPLA = 0.28        # do pneu de fora ao de dentro
LARGURA_PNEU = 0.26
W = 1.25            # meia largura da carroceria
VIGA = (0.39, 0.52)  # abas das longarinas (dentro, fora)

# Caixas de colisão: (nome, centro, tamanho, pivô ou None, giro em X em graus), no
# corpo; e os pivôs que a Carreta gira: nome → dobradiça.
COLISAO = []
PIVOS = {}


def bl(x, y, z):
    """Do corpo da carreta (Godot) para o Blender (chão em z = 0)."""
    return (x, -z, y + ALTURA_PINO)


def colisao(nome, a, b, pivo=None, giro=0.0):
    """Guarda a caixa de colisão entre os cantos a e b, girada `giro` graus em X
    em torno do centro. Com `pivo` (em PIVOS), ela gira com a dobradiça dele."""
    COLISAO.append((nome, tuple((a[i] + b[i]) / 2 for i in range(3)), tuple(abs(a[i] - b[i]) for i in range(3)), pivo, giro))


def caixa_corpo(nome, a, b, m, chanfro=0.0, segmentos=1):
    """Caixa entre os cantos a e b, no corpo. Com `segmentos` 2 ou mais, o
    chanfro é arredondado."""
    pa, pb = bl(*a), bl(*b)
    c0 = tuple(min(pa[i], pb[i]) for i in range(3))
    c1 = tuple(max(pa[i], pb[i]) for i in range(3))
    if segmentos > 1:
        perfil = [(c0[1], c0[2]), (c1[1], c0[2]), (c1[1], c1[2]), (c0[1], c1[2])]
        return solido_extrudado(nome, perfil, c0[0], c1[0], m, chanfro=chanfro, segmentos=segmentos, tampas_retas=True)
    return caixa(nome, c0, c1, m, chanfro)


def dos_dois_lados(nome, x0, x1, y0, y1, z0, z1, m, chanfro=0.0, segmentos=1):
    """A mesma caixa em x0..x1 à direita e espelhada à esquerda."""
    pecas = []
    for lado in (1, -1):
        a, b = sorted((lado * x0, lado * x1))
        pecas.append(caixa_corpo(nome, (a, y0, z0), (b, y1, z1), m, chanfro, segmentos))
    return pecas


def perfil(pontos):
    """Perfil lateral (z, y) no corpo → (Y, Z) do Blender."""
    return [bl(0, y, z)[1:] for z, y in pontos]


def tubo_corpo(nome, pontos, raio, m, lados=6, plano=None):
    return tubo(nome, [bl(*p) for p in pontos], raio, m, lados, plano)


def cilindro_corpo(nome, centro, raio, comprimento, eixo, m, lados=16):
    """Cilindro redondo, com o eixo no corpo ("X", "Y" para cima ou "Z")."""
    return cilindro(nome, bl(*centro), raio, comprimento, {"X": "X", "Y": "Z", "Z": "Y"}[eixo], m, lados, suave=True)


def srgb(c):
    """Cor de material (linear) → cor de textura (sRGB)."""
    return tuple(v ** (1 / 2.2) for v in c)


def tex_nome(txt, cor, inclina=0.0, estencil=False, h=256):
    """Um nome em letras de fôrma grossas, cada uma na sua largura, para o
    tamanho da carreta inteira (a fonte em pixels do comum.py só serve para
    letreiro pequeno). `inclina` deita as letras; `estencil` abre nelas os
    cortes de molde. Devolve a imagem e a proporção largura ÷ altura."""
    def arco(cx, cy, rx, ry, g0, g1):
        return [(cx + rx * math.cos(math.radians(g)), cy + ry * math.sin(math.radians(g))) for g in np.linspace(g0, g1, 17)]
    e = 0.105                        # meia grossura do traço, em alturas de letra
    tigela = [(e, 1 - e), (0.48, 1 - e)] + arco(0.46, 0.685, 0.23, 0.21, 90, -90) + [(e, 0.475)]
    tracos = {                       # largura e linhas, da base (0) ao topo (1)
        "T": (0.78, [[(e, 1 - e), (0.78 - e, 1 - e)], [(0.39, e), (0.39, 1 - e)]]),
        "R": (0.80, [[(e, e), (e, 1 - e)], tigela, [(0.46, 0.40), (0.70, -0.1)]]),
        "P": (0.80, [[(e, e), (e, 1 - e)], tigela]),
        "A": (0.90, [[(e, -0.1), (0.45, 1.05), (0.90 - e, -0.1)], [(0.27, 0.30), (0.63, 0.30)]]),
        "N": (0.82, [[(e, e), (e, 1 - e)], [(e * 0.9, 1.03), (0.82 - e * 0.9, -0.03)], [(0.82 - e, e), (0.82 - e, 1 - e)]]),
        "M": (0.98, [[(e, e), (e, 1 - e)], [(e * 0.9, 1.05), (0.49, 0.28), (0.98 - e * 0.9, 1.05)], [(0.98 - e, e), (0.98 - e, 1 - e)]]),
        "O": (0.84, [[(0.735, 0.5)] + arco(0.42, 1 - e - 0.315, 0.315, 0.315, 0, 180) + arco(0.42, e + 0.315, 0.315, 0.315, 180, 360) + [(0.735, 0.5)]]),
        "S": (0.76, [[(0.64, 0.80)] + arco(0.38, 0.70, 0.265, 0.195, 35, 270) + arco(0.38, 0.30, 0.265, 0.195, 90, -145)]),
        "I": (0.21, [[(e, e), (e, 1 - e)]]),
        "L": (0.64, [[(e, 1 - e), (e, e)], [(e, e), (0.64 - e, e)]]),
        "H": (0.80, [[(e, e), (e, 1 - e)], [(0.80 - e, e), (0.80 - e, 1 - e)], [(e, 0.5), (0.80 - e, 0.5)]]),
    }
    cortes = {"O": 0.42, "P": 2 * e + 0.035, "R": 2 * e + 0.035, "A": 0.45} if estencil else {}
    folga, margem = 0.135, 0.06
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
        letra = np.zeros((H, L), dtype=bool)
        for linha in linhas:
            trechos = list(zip(linha, linha[1:]))
            for k, ((xa, ya), (xb, yb)) in enumerate(trechos):
                vx, vy = xb - xa, yb - ya
                comp = math.hypot(vx, vy)
                if comp < 1e-9:
                    continue
                vx, vy = vx / comp, vy / comp
                ao_longo = (x - x0 - xa) * vx + (y - ya) * vy
                lado = (x - x0 - xa) * -vy + (y - ya) * vx
                # Pontas retas, meio traço além do ponto; as juntas, redondas.
                antes, depois = e if k == 0 else 0.0, e if k == len(trechos) - 1 else 0.0
                traco = (np.abs(lado) < e) & (ao_longo > -antes) & (ao_longo < comp + depois)
                if k:
                    traco |= np.hypot(x - x0 - xa, y - ya) < e
                letra |= traco & (y > 0) & (y < 1) & (x > x0) & (x < x0 + larg)
        if c in cortes:
            letra &= np.abs(x - x0 - cortes[c]) > 0.035
        cobre |= letra
        x0 += larg + folga
    alfa = cobre[: H // q * q, : L // q * q].reshape(H // q, q, L // q, q).mean(axis=(1, 3))
    img = np.zeros((*alfa.shape, 4), dtype=np.float32)
    img[..., :3] = srgb(cor)
    img[..., 3] = alfa
    return img, largura / altura


def longarinas(M, z_f, z_t, y_topo, y_pescoco, y_fundo, z_pescoco=1.3, z_baixo=1.9):
    """As duas vigas em I: rasas sobre a quinta roda e altas dali para trás."""
    partes = []
    fundo = [(z_f, y_pescoco), (z_pescoco, y_pescoco), (z_baixo, y_fundo), (z_t, y_fundo)]
    e = 0.022
    meio = sum(VIGA) / 2
    for lado in (1, -1):
        a, b = sorted((lado * (meio - 0.014), lado * (meio + 0.014)))
        partes.append(solido_extrudado("alma", perfil(fundo + [(z_t, y_topo), (z_f, y_topo)]), a, b, M["chassi_pintado"], chanfro=0.0))
        a, b = sorted((lado * VIGA[0], lado * VIGA[1]))
        partes.append(solido_extrudado("aba_fundo", perfil(fundo + [(z, y + e) for z, y in reversed(fundo)]), a, b, M["chassi_pintado"], chanfro=0.004, segmentos=1))
        partes.append(caixa_corpo("aba_topo", (a, y_topo - e, z_f), (b, y_topo, z_t), M["chassi_pintado"]))
    return partes


def pino_rei(M, z_f, z_t=0.7):
    """Chapa do pescoço que assenta na quinta roda, e o pino."""
    return [caixa_corpo("chapa_pino", (-0.62, -0.018, z_f), (0.62, -0.002, z_t), M["aco"], 0.004),
            cilindro_corpo("pino_rei", (0, -0.07, 0), 0.028, 0.14, "Y", M["aco"], 14),
            cilindro_corpo("flange_pino", (0, -0.12, 0), 0.042, 0.025, "Y", M["aco"], 14)]


def eixos(M, posicoes, y_roda, y_viga):
    """Eixo, feixe de molas e suportes de cada par de rodas."""
    partes = []
    x = sum(VIGA) / 2
    meio = (posicoes[1] - posicoes[0]) / 2 if len(posicoes) > 1 else 0.6
    for z in posicoes:
        partes.append(cilindro_corpo("eixo", (0, y_roda, z), 0.065, 2 * (RODA_X - DUPLA), "X", M["chassi"], 12))
        for lado in (1, -1):
            # Feixe de molas: três lâminas em arco, cada uma mais curta.
            for k in range(3):
                h = meio - 0.10 - k * 0.12
                y = y_roda + 0.14 - k * 0.022
                pts = [(z + h * t, y + 0.07 * t * t) for t in (-1, -0.5, 0, 0.5, 1)]
                a, b = sorted((lado * (x - 0.04), lado * (x + 0.04)))
                partes.append(solido_extrudado("lamina", perfil(pts + [(p, q - 0.018) for p, q in reversed(pts)]), a, b, M["aco_escuro"], chanfro=0.0))
            a, b = sorted((lado * (x - 0.05), lado * (x + 0.05)))
            partes.append(caixa_corpo("grampo_mola", (a, y_roda - 0.08, z - 0.06), (b, y_roda + 0.17, z + 0.06), M["chassi"], 0.004))
    bordas = [posicoes[0] - meio] + [z + meio for z in posicoes]
    for z in bordas:
        for lado in (1, -1):
            a, b = sorted((lado * (x - 0.055), lado * (x + 0.055)))
            pts = [(z - 0.13, y_viga), (z + 0.13, y_viga), (z + 0.06, y_roda + 0.12), (z - 0.06, y_roda + 0.12)]
            partes.append(solido_extrudado("suporte_mola", perfil(pts), a, b, M["chassi_pintado"], chanfro=0.006, segmentos=1))
    return partes


def para_lamas(M, posicoes, y_roda, raio=0.60, grossura=0.016, x0=0.54, x1=1.21):
    """Para-lamas em arco, um por roda, com aba virada na borda de fora."""
    partes = []
    angulos = [math.radians(g) for g in range(20, 161, 14)]
    for z in posicoes:
        fora = [(z + raio * math.cos(g), y_roda + raio * math.sin(g)) for g in angulos]
        def dentro(r):
            return [(z + r * math.cos(g), y_roda + r * math.sin(g)) for g in reversed(angulos)]
        for lado in (1, -1):
            a, b = sorted((lado * x0, lado * x1))
            partes.append(solido_extrudado("paralama", perfil(fora + dentro(raio - grossura)), a, b, M["plastico"], chanfro=0.0))
            a, b = sorted((lado * (x1 - 0.012), lado * (x1 + 0.008)))
            partes.append(solido_extrudado("aba_paralama", perfil(fora + dentro(raio - 0.05)), a, b, M["plastico"], chanfro=0.0))
    return partes


def rodas(M, posicoes, y_roda, raio_aro=0.30, lados=20):
    """roda_1e, roda_1d, roda_2e…: o pneu de dentro gira junto com o de fora."""
    kw = dict(mat_roda=M["roda"], mat_pneu=M["pneu"], mat_borracha=M["borracha"], mat_interno=M["chassi"],
              largura=LARGURA_PNEU, raio_aro=raio_aro, lados=lados, mat_flanco=M["flanco"])
    for i, z in enumerate(posicoes):
        for sufixo, lado in (("e", -1), ("d", 1)):
            nome = "roda_%d%s" % (i + 1, sufixo)
            fora = comum.roda(nome, Vector(bl(lado * RODA_X, y_roda, z)), lado, **kw)
            dentro = comum.roda(nome + "_dupla", Vector(bl(lado * (RODA_X - DUPLA), y_roda, z)), lado, **kw)
            bpy.ops.object.select_all(action="DESELECT")
            fora.select_set(True)
            dentro.select_set(True)
            bpy.context.view_layer.objects.active = fora
            bpy.ops.object.join()
            fora.name = nome


def pes_de_apoio(M, z, x=0.9, y_topo=0.10):
    """Objeto "pes": o jogo o esconde quando a carreta engata."""
    chao = -ALTURA_PINO
    pes = []
    for lado in (1, -1):
        cx = lado * x
        pes.append(caixa_corpo("pe_fora", (cx - 0.065, -0.62, z - 0.065), (cx + 0.065, y_topo, z + 0.065), M["chassi_pintado"], 0.01, 2))
        pes.append(caixa_corpo("pe_dentro", (cx - 0.045, chao + 0.05, z - 0.045), (cx + 0.045, -0.60, z + 0.045), M["aco"], 0.006))
        pes.append(caixa_corpo("sapata", (cx - 0.16, chao, z - 0.16), (cx + 0.16, chao + 0.05, z + 0.16), M["aco_escuro"], 0.012))
        pes.append(tubo_corpo("escora", [(cx, -0.50, z + 0.05), (cx * 0.62, -0.02, z + 0.70)], 0.022, M["chassi_pintado"], 6))
    pes.append(cilindro_corpo("eixo_pes", (0, -0.36, z), 0.022, 2 * x, "X", M["aco"], 8))
    pes.append(tubo_corpo("manivela", [(x + 0.06, -0.36, z), (x + 0.16, -0.36, z), (x + 0.16, -0.58, z), (x + 0.25, -0.58, z)], 0.013, M["aco"], 6, plano=(0, 1, 0)))
    return comum.unir("pes", pes)


def traseira(M, det, z_t, y_quadro, meia_lanterna=(0.62, 1.10), parabarro=(-0.24, 0.43)):
    """Para-choque zebrado, caixas de lanterna, placa e para-barros (o topo
    dele e a distância até z_t). Devolve as peças e cria o objeto "lanternas"
    (a luz de freio)."""
    partes = [caixa_corpo("parachoque_t", (-1.18, -0.86, z_t - 0.12), (1.18, -0.70, z_t - 0.04), M["zebrado"], 0.0)]
    # A zebra só cobre a face de trás; o resto da barra é aço.
    partes[0].data.materials[0] = M["chassi_pintado"]
    a, b = bl(-1.17, -0.85, z_t - 0.037), bl(1.17, -0.71, z_t - 0.037)
    det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["zebrado"])
    for lado in (1, -1):
        x = lado * 0.455
        partes.append(solido_extrudado("braco_parachoque", perfil([(z_t - 0.55, -0.28), (z_t - 0.30, -0.28), (z_t - 0.10, -0.74), (z_t - 0.10, -0.86), (z_t - 0.20, -0.86)]),
                                       x - 0.03, x + 0.03, M["chassi_pintado"], chanfro=0.0))
    lan = Malha("lanternas")
    y0, y1 = y_quadro - 0.27, y_quadro - 0.07
    for lado in (1, -1):
        x0, x1 = sorted((lado * meia_lanterna[0], lado * meia_lanterna[1]))
        partes.append(caixa_corpo("caixa_lanterna", (x0 - 0.03, y0 - 0.03, z_t - 0.16), (x1 + 0.03, y1 + 0.03, z_t - 0.02), M["chassi"], 0.012, 2))
        a, b = bl(x0, y0, z_t - 0.016), bl(x1, y1, z_t - 0.016)
        lan.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["lanterna"], espelhar_uv=(lado < 0))
        aro_retangular(det, a[0], b[0], a[2], b[2], a[1], 0.012, 0.014, M["borracha"], frente=False)
    lan.objeto().name = "lanternas"
    # Para-barros atrás do último eixo, com a marca.
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.56, lado * 1.22))
        partes.append(caixa_corpo("parabarro", (x0, -1.08, z_t - parabarro[1] - 0.01), (x1, parabarro[0], z_t - parabarro[1]), M["borracha"]))
        a, b = bl(x0 + 0.07, -0.62, z_t - parabarro[1] + 0.004), bl(x1 - 0.07, -0.49, z_t - parabarro[1] + 0.004)
        det.quad_traseiro(a[0], b[0], a[2], b[2], a[1], M["parabarro"])
    return partes


def gravar_colisao(nome, caminho):
    """Escreve a cena de colisão para a Godot: as caixas fixas e, em cada pivô,
    as que giram com ele."""
    linhas = ["[gd_scene load_steps=%d format=3]\n" % (len(COLISAO) + 1)]
    for i, (_, _, t, _, _) in enumerate(COLISAO):
        linhas.append('[sub_resource type="BoxShape3D" id="forma_%d"]\nsize = Vector3(%.4f, %.4f, %.4f)\n' % (i, *t))
    linhas.append('[node name="Colisao%s" type="Node3D"]\n' % nome.title().replace("_", ""))
    def no(i, n, c, giro, pai):
        g = math.radians(giro)
        base = "1, 0, 0, 0, 1, 0, 0, 0, 1" if giro == 0.0 else "1, 0, 0, 0, %.5f, %.5f, 0, %.5f, %.5f" % (math.cos(g), -math.sin(g), math.sin(g), math.cos(g))
        return ('[node name="%s_%d" type="CollisionShape3D" parent="%s"]\n'
                "transform = Transform3D(%s, %.4f, %.4f, %.4f)\n"
                'shape = SubResource("forma_%d")\n' % (n, i, pai, base, *c, i))
    for i, (n, c, _, pivo, giro) in enumerate(COLISAO):
        if pivo is None:
            linhas.append(no(i, n, c, giro, "."))
    for nome_pivo, h in PIVOS.items():
        linhas.append('[node name="%s" type="Node3D" parent="."]\n'
                      "transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.4f, %.4f, %.4f)\n" % (nome_pivo, *h))
        for i, (n, c, _, pivo, giro) in enumerate(COLISAO):
            if pivo == nome_pivo:
                linhas.append(no(i, n, tuple(c[k] - h[k] for k in range(3)), giro, nome_pivo))
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(linhas))
    print("Colisão:", caminho, len(COLISAO), "caixas")


def deslocar(dy=0.0, dz=0.0):
    for o in bpy.data.objects:
        if o.parent is None:
            o.location.y += dy
            o.location.z += dz


def exportar(nome):
    """Grava o .glb com a origem no pino-rei e a colisão."""
    tris = 0
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            tris += len(o.data.loop_triangles)
    print("%s: %d triângulos" % (nome, tris))
    gravar_colisao(nome, os.path.join(comum.RAIZ, "veiculos", "dados", "carretas", nome + "_colisao.tscn"))
    saida = os.path.join(comum.RAIZ, "assets", "modelos", "carretas", nome + ".glb")
    deslocar(dz=-ALTURA_PINO)
    bpy.ops.export_scene.gltf(filepath=saida, export_format="GLB", export_yup=True,
                              export_apply=True, export_image_format="AUTO")
    print("Exportado:", saida)
    deslocar(dz=ALTURA_PINO)
