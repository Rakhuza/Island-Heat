"""Gera o modelo 3D do Vetra Sabiá, o carro inicial do Island Heat.

Hatch quadrado de 2 portas inspirado nos populares brasileiros dos anos 80/90,
no estilo de jogos de PS2: poucos polígonos, chanfros nas arestas e detalhes
(faróis, grade, lanternas, placa e rodas) em texturas pequenas.

Uso (Blender 4.2 ou mais novo):
    blender --background --python ferramentas/blender/gerar_vetra_sabia.py
ou, com o módulo bpy instalado no Python:
    python gerar_vetra_sabia.py [-- --previa]

Saída: assets/modelos/carros/vetra_sabia.glb (e, com --previa, imagens em
ferramentas/blender/previa/).

Convenções (iguais às de veiculos/carro/carro.gd):
- Frente do carro em +Y no Blender, que vira -Z na Godot.
- Chão em Z = 0. Centro das rodas a 0,33 m (RAIO_RODA).
- Entre-eixos: dianteiro em Y = 1,30, traseiro em Y = -1,25.
- Objetos exportados: carroceria, farois, lanternas e as rodas
  roda_de, roda_dd, roda_te, roda_td (dianteira/traseira, esquerda/direita),
  cada roda com a origem no centro e o eixo em X.
- O material "pintura" é a cor do carro, que o jogo pode trocar.
"""

import math
import os
import sys
import tempfile

import bpy  # antes do bmesh (necessário com o módulo bpy do pip)
import bmesh
import numpy as np
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, "..", ".."))
SAIDA = os.path.join(RAIZ, "assets", "modelos", "carros", "vetra_sabia.glb")
PASTA_PREVIA = os.path.join(AQUI, "previa")

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
FAZER_PREVIA = "--previa" in ARGS

# ------------------------------------------------------------------ medidas
RAIO_RODA = 0.33
LARGURA_PNEU = 0.19
EIXO_DIANT = 1.30
EIXO_TRAS = -1.25
RODA_X = 0.79          # centro da roda (a física usa 0,82; o jogo compensa)
MEIA_LARGURA = 0.85    # carroceria
COR_PINTURA = (0.85, 0.32, 0.10)  # laranja do protótipo

# ================================================================== texturas
# Desenhadas em arrays numpy (linha 0 = topo) e salvas como PNG.

FONTE = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    " ": ["00000"] * 7,
}


def nova_img(w, h, cor):
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[:, :] = (*cor, 1.0) if len(cor) == 3 else cor
    return img


def ret(img, x0, y0, x1, y1, cor):
    c = (*cor, 1.0) if len(cor) == 3 else cor
    img[int(y0):int(y1), int(x0):int(x1)] = c


def texto(img, txt, x, y, escala, cor, espaco=1):
    for ch in txt:
        glifo = FONTE[ch]
        for gy, linha in enumerate(glifo):
            for gx, b in enumerate(linha):
                if b == "1":
                    ret(img, x + gx * escala, y + gy * escala,
                        x + (gx + 1) * escala, y + (gy + 1) * escala, cor)
        x += (5 + espaco) * escala
    return x


def largura_texto(txt, escala, espaco=1):
    return len(txt) * (5 + espaco) * escala - espaco * escala


def tex_farol():
    w, h = 128, 64
    img = nova_img(w, h, (0.55, 0.56, 0.58))          # moldura cromada
    ret(img, 4, 4, w - 4, h - 4, (0.08, 0.08, 0.09))
    yy, xx = np.mgrid[0:h, 0:w]
    lente = (xx >= 7) & (xx < w - 7) & (yy >= 7) & (yy < h - 7)
    base = 0.62 + 0.25 * (1 - yy / h)
    img[lente, 0] = base[lente] * 0.95
    img[lente, 1] = base[lente] * 0.96
    img[lente, 2] = base[lente] * 1.0
    prisma = lente & ((xx % 8 == 0) | (yy % 8 == 0))
    img[prisma, :3] *= 0.75
    for cx in (36, 92):                                 # refletores
        d = np.hypot(xx - cx, (yy - 32) * 1.2)
        brilho = lente & (d < 18)
        img[brilho, :3] = np.clip(img[brilho, :3] + (1 - d[brilho, None] / 18) * 0.35, 0, 1)
    return img


def tex_grade():
    w, h = 256, 64
    img = nova_img(w, h, (0.03, 0.03, 0.035))
    for y in range(8, h - 6, 9):                        # filetes horizontais
        ret(img, 4, y, w - 4, y + 4, (0.13, 0.13, 0.14))
        ret(img, 4, y, w - 4, y + 1, (0.22, 0.22, 0.23))
    ret(img, 104, 14, 152, 50, (0.6, 0.61, 0.63))        # emblema
    ret(img, 107, 17, 149, 47, (0.05, 0.05, 0.06))
    for i in range(18):                                 # "V" estilizado
        x = 112 + i
        ret(img, x, 21 + i * 1.2, x + 3, 25 + i * 1.2, (0.75, 0.76, 0.78))
        x2 = 144 - i - 3
        ret(img, x2, 21 + i * 1.2, x2 + 3, 25 + i * 1.2, (0.75, 0.76, 0.78))
    ret(img, 0, 0, w, 3, (0.4, 0.4, 0.42))
    ret(img, 0, h - 3, w, h, (0.4, 0.4, 0.42))
    return img


def tex_lanterna():
    """Lanterna traseira direita (a esquerda usa o UV espelhado).
    Da esquerda (lado de dentro) para a direita: ré, freio, seta."""
    w, h = 128, 64
    img = nova_img(w, h, (0.05, 0.05, 0.05))
    ret(img, 3, 3, 40, h - 3, (0.80, 0.80, 0.78))       # ré
    ret(img, 42, 3, 98, h - 3, (0.75, 0.05, 0.04))      # freio
    ret(img, 100, 3, w - 3, h - 3, (0.95, 0.45, 0.05))  # seta
    yy, xx = np.mgrid[0:h, 0:w]
    sulco = ((yy % 6) == 0) & (xx > 3) & (xx < w - 3)
    img[sulco, :3] *= 0.6
    brilho = yy < 14
    img[brilho, :3] = np.clip(img[brilho, :3] * 1.2, 0, 1)
    return img


def tex_seta_dianteira():
    w, h = 32, 16
    img = nova_img(w, h, (0.95, 0.55, 0.1))
    yy, xx = np.mgrid[0:h, 0:w]
    img[(xx % 4) == 0, :3] *= 0.75
    ret(img, 0, 0, w, 1, (0.1, 0.1, 0.1))
    ret(img, 0, h - 1, w, h, (0.1, 0.1, 0.1))
    return img


def tex_placa():
    """Placa cinza antiga, de cidade."""
    w, h = 256, 84
    img = nova_img(w, h, (0.12, 0.12, 0.12))
    ret(img, 3, 3, w - 3, h - 3, (0.70, 0.71, 0.72))
    cidade = "ILHA - IH"
    x = (w - largura_texto(cidade, 2)) // 2
    texto(img, cidade, x, 8, 2, (0.1, 0.1, 0.1))
    num = "IHT-1987"
    x = (w - largura_texto(num, 5)) // 2
    texto(img, num, x, 32, 5, (0.08, 0.08, 0.08))
    for px in (14, w - 18):                              # parafusos
        ret(img, px, 10, px + 4, 14, (0.3, 0.3, 0.3))
    return img


def tex_letreiro(txt, escala=4):
    """Letras cromadas em fundo transparente."""
    w = largura_texto(txt, escala) + 2 * escala
    h = 7 * escala + 2 * escala
    img = np.zeros((h, w, 4), dtype=np.float32)
    texto(img, txt, escala, escala, escala, (0.82, 0.83, 0.85))
    return img


def tex_letreiro_sabia():
    img = tex_letreiro("SABIA 1.6")
    # acento agudo no segundo A
    e = 4
    x = e + 4 * 6 * e
    ret(img, x + 2 * e, 0, x + 4 * e, e * 0.75, (0.82, 0.83, 0.85, 1.0))
    return img


def tex_roda():
    """Roda de aço com calota central, vista de frente."""
    n = 128
    img = nova_img(n, n, (0.05, 0.05, 0.05))
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / c                    # 0 no centro, 1 na borda
    ang = np.arctan2(yy - c, xx - c)
    aco = (0.42, 0.43, 0.45)
    img[r < 1.0, :3] = (0.07, 0.07, 0.07)
    img[r < 0.97, :3] = aco
    img[(r > 0.90) & (r < 0.97), :3] = (0.55, 0.56, 0.58)   # aba do aro
    img[(r > 0.80) & (r < 0.84), :3] = (0.25, 0.25, 0.27)   # degrau
    furos = (r > 0.58) & (r < 0.74) & (np.cos(ang * 8) > 0.55)
    img[furos, :3] = (0.03, 0.03, 0.03)
    img[r < 0.46, :3] = (0.70, 0.71, 0.73)              # calota
    img[(r > 0.42) & (r < 0.46), :3] = (0.35, 0.35, 0.37)
    luz = (r < 0.42) & (yy < c)
    img[luz, :3] = np.clip(img[luz, :3] + 0.12, 0, 1)
    for i in range(4):                                  # porcas
        a = i * math.pi / 2 + math.pi / 4
        px, py = c + math.cos(a) * 0.30 * c, c + math.sin(a) * 0.30 * c
        img[np.hypot(xx - px, yy - py) < 3.2, :3] = (0.2, 0.2, 0.22)
    vv = (r < 0.18)
    img[vv, :3] = (0.12, 0.12, 0.13)
    for i in range(7):                                  # "V" no centro
        img[int(c - 5 + i), int(c - 6 + i * 0.8):int(c - 4 + i * 0.8), :3] = 0.85
        img[int(c - 5 + i), int(c + 4 - i * 0.8):int(c + 6 - i * 0.8), :3] = 0.85
    return img


def tex_pneu():
    """Banda de rodagem (U = volta, V = largura)."""
    w, h = 128, 32
    img = nova_img(w, h, (0.07, 0.07, 0.07))
    for x in range(0, w, 8):
        ret(img, x, 4, x + 3, 14, (0.03, 0.03, 0.03))
        ret(img, x + 4, 18, x + 7, 28, (0.03, 0.03, 0.03))
    ret(img, 0, 15, w, 17, (0.03, 0.03, 0.03))
    return img


def salvar_png(nome, arr, pasta):
    caminho = os.path.join(pasta, nome + ".png")
    h, w = arr.shape[:2]
    img = bpy.data.images.new(nome, w, h, alpha=True)
    img.pixels.foreach_set(np.flipud(arr).ravel())
    img.filepath_raw = caminho
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    img = bpy.data.images.load(caminho)
    img.name = nome
    img.pack()
    return img


# ================================================================ materiais

def material(nome, cor=(0.5, 0.5, 0.5), metal=0.0, aspereza=0.5, imagem=None,
             emissao=0.0, recorte=False):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*cor, 1.0)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = aspereza
    if imagem is not None:
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = imagem
        tx.interpolation = "Linear"
        tx.extension = "CLIP" if recorte else "REPEAT"
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        if emissao > 0:
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
        if recorte:
            arred = nt.nodes.new("ShaderNodeMath")
            arred.operation = "ROUND"
            nt.links.new(tx.outputs["Alpha"], arred.inputs[0])
            nt.links.new(arred.outputs[0], bsdf.inputs["Alpha"])
    elif emissao > 0:
        bsdf.inputs["Emission Color"].default_value = (*cor, 1.0)
    if emissao > 0:
        bsdf.inputs["Emission Strength"].default_value = emissao
    return m


# ================================================================ geometria

class Malha:
    """Acumula vértices e faces (com material e UV) para criar um objeto."""

    def __init__(self, nome):
        self.nome = nome
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []

    def mat(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def face(self, pts, m, uvs=None):
        vs = [self.bm.verts.new(Vector(p)) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self.mat(m)
        if uvs:
            for loop, uv in zip(f.loops, uvs):
                loop[self.uv].uv = uv
        return f

    def objeto(self, angulo_suave=35.0):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        me = bpy.data.meshes.new(self.nome)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(angulo_suave))
        ob = bpy.data.objects.new(self.nome, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def solido_extrudado(nome, perfil_yz, x0, x1, m, chanfro=0.03, segmentos=2,
                     ajuste=None):
    """Extruda um perfil lateral (Y, Z) entre x0 e x1, com arestas chanfradas.
    `ajuste(v)` pode deformar cada vértice depois do chanfro."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in perfil_yz]
    b = [bm.verts.new((x1, y, z)) for y, z in perfil_yz]
    n = len(perfil_yz)
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if chanfro > 0:
        arestas = [e for e in bm.edges if e.calc_face_angle(0) > math.radians(20)]
        bmesh.ops.bevel(bm, geom=arestas, offset=chanfro, segments=segmentos,
                        profile=0.5, affect="EDGES", clamp_overlap=True)
    # Triangula as tampas (polígonos côncavos) para exportar sem surpresas.
    tampas = [f for f in bm.faces if len(f.verts) > 4]
    bmesh.ops.triangulate(bm, faces=tampas, quad_method="BEAUTY", ngon_method="EAR_CLIP")
    if ajuste:
        for v in bm.verts:
            v.co = ajuste(v.co.copy())
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(35))
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def caixa(nome, c0, c1, m, chanfro=0.015):
    x0, y0, z0 = c0
    x1, y1, z1 = c1
    perfil = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
    return solido_extrudado(nome, perfil, x0, x1, m, chanfro=chanfro, segmentos=1)


def cilindro(nome, centro, raio, comprimento, eixo, m, lados=10):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=raio,
                          radius2=raio, depth=comprimento)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    if eixo == "Y":
        ob.rotation_euler = (math.radians(90), 0, 0)
    elif eixo == "X":
        ob.rotation_euler = (0, math.radians(90), 0)
    ob.location = centro
    return ob


def arco_caixa(yc, raio, z_base, pontos=9, expoente=3.2):
    """Contorno de caixa de roda quadradão (superelipse), da frente para trás."""
    pts = []
    for i in range(pontos):
        t = math.pi * i / (pontos - 1)       # 0 = frente, pi = trás
        c, s = math.cos(t), math.sin(t)
        y = yc + raio * math.copysign(abs(c) ** (2 / expoente), c)
        z = RAIO_RODA + raio * 0.95 * abs(s) ** (2 / expoente)
        pts.append((y, max(z, z_base)))
    pts[0] = (pts[0][0], z_base)
    pts[-1] = (pts[-1][0], z_base)
    return pts


def unir(nome, objetos):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objetos:
        if not o.data.uv_layers:
            o.data.uv_layers.new(name="UVMap")
        o.select_set(True)
    bpy.context.view_layer.objects.active = objetos[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = nome
    ob.data.name = nome
    return ob


# ================================================================== o carro

def construir():
    pasta_tex = tempfile.mkdtemp(prefix="vetra_tex_")
    T = {
        "farol": salvar_png("vetra_farol", tex_farol(), pasta_tex),
        "grade": salvar_png("vetra_grade", tex_grade(), pasta_tex),
        "lanterna": salvar_png("vetra_lanterna", tex_lanterna(), pasta_tex),
        "seta": salvar_png("vetra_seta", tex_seta_dianteira(), pasta_tex),
        "placa": salvar_png("vetra_placa", tex_placa(), pasta_tex),
        "nome": salvar_png("vetra_letreiro_vetra", tex_letreiro("VETRA"), pasta_tex),
        "modelo": salvar_png("vetra_letreiro_sabia", tex_letreiro_sabia(), pasta_tex),
        "roda": salvar_png("vetra_roda", tex_roda(), pasta_tex),
        "pneu": salvar_png("vetra_pneu", tex_pneu(), pasta_tex),
    }

    M = {
        "pintura": material("pintura", COR_PINTURA, 0.35, 0.32),
        "plastico": material("plastico_preto", (0.035, 0.035, 0.037), 0.0, 0.7),
        "borracha": material("borracha", (0.02, 0.02, 0.02), 0.0, 0.9),
        "vidro": material("vidro", (0.03, 0.045, 0.06), 0.6, 0.05),
        "cromo": material("cromado", (0.8, 0.8, 0.82), 1.0, 0.15),
        "chassi": material("chassi", (0.02, 0.02, 0.02), 0.0, 1.0),
        "farol": material("farol", (1, 1, 1), 0.2, 0.15, T["farol"], emissao=0.4),
        "grade": material("grade", (1, 1, 1), 0.3, 0.5, T["grade"]),
        "lanterna": material("lanterna", (1, 1, 1), 0.1, 0.2, T["lanterna"], emissao=0.3),
        "seta": material("seta", (1, 1, 1), 0.1, 0.2, T["seta"]),
        "placa": material("placa", (1, 1, 1), 0.2, 0.6, T["placa"]),
        "nome": material("letreiro_vetra", (1, 1, 1), 1.0, 0.2, T["nome"], recorte=True),
        "modelo": material("letreiro_sabia", (1, 1, 1), 1.0, 0.2, T["modelo"], recorte=True),
        "roda": material("roda", (1, 1, 1), 0.7, 0.35, T["roda"]),
        "pneu": material("pneu", (1, 1, 1), 0.0, 0.9, T["pneu"]),
    }

    partes = []
    W = MEIA_LARGURA

    # ---------------------------------------------- carroceria inferior
    # Perfil lateral (Y, Z), da traseira de baixo, subindo, indo para a frente
    # pela linha de cintura e voltando por baixo com as caixas de roda.
    z_soleira = 0.24
    # Contorno: traseira subindo, linha de cintura e capô para a frente,
    # e de volta por baixo, de +Y para -Y, passando pelas caixas de roda.
    frente_arco = arco_caixa(EIXO_DIANT, 0.42, 0.29)
    tras_arco = arco_caixa(EIXO_TRAS, 0.42, 0.30)
    perfil = [
        (-1.93, 0.30), (-1.975, 0.38), (-1.985, 0.86), (-1.955, 0.925),
        (0.80, 0.925), (1.30, 0.895), (1.96, 0.80), (2.02, 0.775),
        (2.035, 0.38), (1.99, 0.29),
    ] + frente_arco + [(0.84, z_soleira), (-0.80, z_soleira)] + tras_arco
    # remove pontos repetidos encostados
    limpo = []
    for p in perfil:
        if not limpo or (abs(limpo[-1][0] - p[0]) > 1e-3 or abs(limpo[-1][1] - p[1]) > 1e-3):
            limpo.append(p)
    perfil = limpo

    def ajuste_inferior(co):
        # Cantos da frente e da traseira chanfrados em planta.
        if co.y > 1.78:
            t = (co.y - 1.78) / 0.26
            co.x *= 1.0 - 0.07 * t * t
        if co.y < -1.75:
            t = (-1.75 - co.y) / 0.24
            co.x *= 1.0 - 0.04 * t * t
        # Leve curvatura do flanco (tumblehome) acima do vinco.
        if co.z > 0.62 and abs(co.x) > 0.5:
            co.x *= 1.0 - 0.035 * (co.z - 0.62) / 0.31
        return co

    partes.append(solido_extrudado("inferior", perfil, -W, W, M["pintura"],
                                   chanfro=0.035, segmentos=2, ajuste=ajuste_inferior))

    # ---------------------------------------------- cabine (estufa)
    z_cint = 0.915
    gh_base, gh_teto = 0.80, 0.68
    z_teto = 1.37
    perfil_cab = [(0.80, z_cint), (0.20, z_teto), (-1.55, z_teto), (-1.935, z_cint + 0.01)]

    def ajuste_cabine(co):
        t = max(0.0, min(1.0, (co.z - z_cint) / (z_teto - z_cint)))
        co.x *= 1.0 - (1.0 - gh_teto / gh_base) * t
        return co

    partes.append(solido_extrudado("cabine", perfil_cab, -gh_base, gh_base, M["pintura"],
                                   chanfro=0.03, segmentos=2, ajuste=ajuste_cabine))

    # ---------------------------------------------- vidros e molduras
    vid = Malha("vidros")

    def x_cabine(z):
        t = (z - z_cint) / (z_teto - z_cint)
        return gh_base - (gh_base - gh_teto) * t

    def janela_lateral(pts, m, desloc):
        for lado in (1, -1):
            p3 = [(lado * (x_cabine(z) + desloc), y, z) for y, z in pts]
            if lado == 1:
                vid.face(p3, m)
            else:
                vid.face(list(reversed(p3)), m)

    # Moldura preta contínua (forma a coluna B) e os vidros por cima.
    moldura = [(0.79, 0.935), (0.245, 1.33), (-1.08, 1.33), (-1.42, 0.935)]
    janela_lateral(moldura, M["plastico"], 0.004)
    porta = [(0.70, 0.965), (0.255, 1.295), (-0.27, 1.295), (-0.27, 0.965)]
    quarto = [(-0.40, 0.965), (-0.40, 1.295), (-1.03, 1.295), (-1.30, 0.965)]
    janela_lateral(porta, M["vidro"], 0.008)
    janela_lateral(quarto, M["vidro"], 0.008)

    def vidro_inclinado(baixo_y, baixo_z, cima_y, cima_z, margem_t, margem_s, m, desloc, frente):
        """Para-brisa/vidro traseiro sobre o plano inclinado da cabine."""
        b = Vector((0, baixo_y, baixo_z))
        c = Vector((0, cima_y, cima_z))
        sobe = c - b
        normal = Vector((0, sobe.z, -sobe.y)).normalized()
        if not frente:
            normal = -normal
        def ponto(t, s):
            p = b.lerp(c, t)
            meia = gh_base + (gh_teto - gh_base) * ((p.z - z_cint) / (z_teto - z_cint))
            return Vector((s * meia, p.y, p.z)) + normal * desloc
        t0, t1 = margem_t, 1 - margem_t
        s0 = 1 - margem_s
        pts = [ponto(t0, -s0), ponto(t0, s0), ponto(t1, s0 * 0.98), ponto(t1, -s0 * 0.98)]
        if frente:
            pts = list(reversed(pts))
        vid.face(pts, m)

    vidro_inclinado(0.80, z_cint, 0.20, z_teto, 0.03, 0.05, M["plastico"], 0.004, True)
    vidro_inclinado(0.80, z_cint, 0.20, z_teto, 0.07, 0.10, M["vidro"], 0.008, True)
    vidro_inclinado(-1.935, z_cint + 0.01, -1.55, z_teto, 0.04, 0.06, M["plastico"], 0.004, False)
    vidro_inclinado(-1.935, z_cint + 0.01, -1.55, z_teto, 0.10, 0.14, M["vidro"], 0.008, False)
    partes.append(vid.objeto())

    # ---------------------------------------------- frente
    det = Malha("detalhes")
    yf = 2.042

    def quad_frontal(x0, x1, z0, z1, y, m, espelhar_uv=False):
        # Visto de frente, a direita do carro (+X) fica à esquerda da imagem.
        u0, u1 = (0, 1) if espelhar_uv else (1, 0)
        det.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)][::-1], m,
                 [(u0, 0), (u1, 0), (u1, 1), (u0, 1)][::-1])

    def quad_traseiro(x0, x1, z0, z1, y, m, espelhar_uv=False):
        # Visto de trás, a direita do carro (+X) fica à direita da imagem.
        u0, u1 = (1, 0) if espelhar_uv else (0, 1)
        det.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m,
                 [(u0, 0), (u1, 0), (u1, 1), (u0, 1)])

    # moldura preta do conjunto ótico
    partes.append(caixa("painel_frontal", (-0.78, 2.005, 0.53), (0.78, 2.035, 0.745), M["plastico"], 0.008))
    quad_frontal(-0.38, 0.38, 0.555, 0.725, yf - 0.005, M["grade"])

    far = Malha("farois")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.41, lado * 0.765))
        far.face([(x0, yf, 0.55), (x1, yf, 0.55), (x1, yf, 0.73), (x0, yf, 0.73)][::-1],
                 M["farol"], [(0, 0), (1, 0), (1, 1), (0, 1)][::-1])

    # para-choque dianteiro com friso e setas
    partes.append(caixa("parachoque_d", (-0.875, 1.97, 0.23), (0.875, 2.09, 0.46), M["plastico"], 0.03))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.84, lado * 0.895))
        partes.append(caixa("parachoque_d_lat", (x0, 1.72, 0.24), (x1, 2.06, 0.45), M["plastico"], 0.015))
        xs0, xs1 = sorted((lado * 0.55, lado * 0.78))
        quad_frontal(xs0, xs1, 0.36, 0.42, 2.092, M["seta"])
    for x0, x1 in ((-0.88, -0.23), (0.23, 0.88)):
        partes.append(caixa("friso_d", (x0, 2.085, 0.30), (x1, 2.10, 0.325), M["borracha"], 0.004))
    partes.append(caixa("suporte_placa", (-0.215, 2.085, 0.265), (0.215, 2.095, 0.415), M["plastico"], 0.004))
    quad_frontal(-0.20, 0.20, 0.275, 0.405, 2.097, M["placa"])

    # ---------------------------------------------- traseira
    yt = -1.995
    lan = Malha("lanternas")
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.42, lado * 0.80))
        u0, u1 = ((0, 1) if lado == 1 else (1, 0))
        lan.face([(x0, yt, 0.56), (x1, yt, 0.56), (x1, yt, 0.79), (x0, yt, 0.79)],
                 M["lanterna"], [(u0, 0), (u1, 0), (u1, 1), (u0, 1)])
    partes.append(caixa("moldura_lanternas", (-0.815, -1.99, 0.545), (0.815, -1.975, 0.805), M["plastico"], 0.005))
    quad_traseiro(-0.20, 0.20, 0.585, 0.715, yt, M["placa"])
    quad_traseiro(-0.19, 0.19, 0.735, 0.79, yt, M["nome"])
    quad_traseiro(-0.80, -0.50, 0.835, 0.875, yt + 0.01, M["modelo"])

    partes.append(caixa("parachoque_t", (-0.875, -2.07, 0.23), (0.875, -1.95, 0.45), M["plastico"], 0.03))
    for lado in (1, -1):
        x0, x1 = sorted((lado * 0.84, lado * 0.895))
        partes.append(caixa("parachoque_t_lat", (x0, -2.04, 0.24), (x1, -1.70, 0.44), M["plastico"], 0.015))
    partes.append(caixa("friso_t", (-0.88, -2.08, 0.33), (0.88, -2.065, 0.355), M["borracha"], 0.004))
    escap = cilindro("escapamento", (-0.52, -2.04, 0.21), 0.032, 0.22, "Y", M["chassi"], 8)
    partes.append(escap)

    # ---------------------------------------------- laterais
    for lado in (1, -1):
        xs = lado * (W + 0.004)
        # friso lateral entre as caixas de roda
        x0, x1 = sorted((lado * (W - 0.01), lado * (W + 0.018)))
        partes.append(caixa("friso_lat", (x0, -0.84, 0.47), (x1, 0.89, 0.535), M["borracha"], 0.008))
        # vincos das portas
        for y in (0.86, -0.32):
            x0, x1 = sorted((lado * (W - 0.03), lado * (W + 0.006)))
            partes.append(caixa("vinco", (x0, y - 0.006, 0.30), (x1, y + 0.006, 0.90), M["chassi"], 0.0))
        # maçaneta
        x0, x1 = sorted((lado * (W - 0.02), lado * (W + 0.018)))
        partes.append(caixa("macaneta", (x0, -0.26, 0.80), (x1, -0.12, 0.83), M["plastico"], 0.006))
        # retrovisor
        x0, x1 = sorted((lado * 0.78, lado * 0.97))
        partes.append(caixa("retrovisor", (x0, 0.56, 0.96), (x1, 0.68, 1.06), M["plastico"], 0.015))
        # paralamas internos (fecham o vão das caixas de roda)
        xi = lado * 0.60
        for yc in (EIXO_DIANT, EIXO_TRAS):
            x0, x1 = sorted((xi, xi + lado * 0.02))
            partes.append(caixa("paralama_int", (x0, yc - 0.45, 0.18), (x1, yc + 0.45, 0.80), M["chassi"], 0.0))
            x0, x1 = sorted((lado * 0.60, lado * 0.80))
            partes.append(caixa("paralama_teto", (x0, yc - 0.45, 0.71), (x1, yc + 0.45, 0.74), M["chassi"], 0.0))
    # calhas de chuva ao longo do teto
    for lado in (1, -1):
        x0, x1 = sorted((lado * (gh_teto - 0.005), lado * (gh_teto + 0.02)))
        partes.append(caixa("calha", (x0, -1.50, z_teto - 0.035), (x1, 0.17, z_teto - 0.01), M["plastico"], 0.004))
    # tampa do tanque (lado direito)
    partes.append(caixa("tanque", (W - 0.03, -1.62, 0.70), (W + 0.006, -1.48, 0.82), M["pintura"], 0.008))
    partes.append(caixa("tanque_vinco", (W - 0.035, -1.625, 0.695), (W + 0.002, -1.475, 0.825), M["chassi"], 0.0))
    # limpadores
    for x in (-0.32, 0.18):
        partes.append(caixa("limpador", (x, 0.72, 0.93), (x + 0.42, 0.75, 0.95), M["plastico"], 0.004))
    # assoalho
    partes.append(caixa("assoalho", (-0.80, -1.90, 0.20), (0.80, 1.95, 0.24), M["chassi"], 0.0))

    partes.append(det.objeto())
    carroceria = unir("carroceria", partes)
    far.objeto().name = "farois"
    lan.objeto().name = "lanternas"

    # ---------------------------------------------- rodas
    for nome, y, lado in (("roda_de", EIXO_DIANT, -1), ("roda_dd", EIXO_DIANT, 1),
                          ("roda_te", EIXO_TRAS, -1), ("roda_td", EIXO_TRAS, 1)):
        roda(nome, Vector((lado * RODA_X, y, RAIO_RODA)), lado, M)

    return carroceria


def roda(nome, centro, lado, M, lados=18):
    """Pneu por revolução (eixo X) com a face da roda texturizada."""
    w = LARGURA_PNEU / 2
    # Perfil (x, r) de dentro para fora, pela banda de rodagem.
    perfil = [(-w * 0.95, 0.225), (-w, 0.29), (-w * 0.80, 0.325), (w * 0.80, 0.325),
              (w, 0.29), (w * 0.95, 0.225)]
    m = Malha(nome)
    for i in range(lados):
        a0 = 2 * math.pi * i / lados
        a1 = 2 * math.pi * (i + 1) / lados
        for k in range(len(perfil) - 1):
            (xa, ra), (xb, rb) = perfil[k], perfil[k + 1]
            p = [(xa, ra, a0), (xa, ra, a1), (xb, rb, a1), (xb, rb, a0)]
            pts = [(x, math.cos(a) * r, math.sin(a) * r) for x, r, a in p]
            if k == 2:   # banda de rodagem
                u0, u1 = i / lados * 3, (i + 1) / lados * 3
                m.face(pts, M["pneu"], [(u0, 0), (u1, 0), (u1, 1), (u0, 1)])
            else:
                m.face(pts, M["borracha"])
    # Faces da roda: externa (texturizada) e interna (escura), em leque.
    for externa in (True, False):
        x = (w * 0.95 if externa else -w * 0.95) - 0.012 * (1 if externa else -1)
        r = 0.325 if externa else 0.225
        cx = x
        pts = []
        uvs = []
        for i in range(lados):
            a = 2 * math.pi * i / lados
            pts.append((cx, math.cos(a) * r, math.sin(a) * r))
            uvs.append((0.5 + 0.5 * math.cos(a) * (r / 0.325), 0.5 + 0.5 * math.sin(a) * (r / 0.325)))
        if externa:
            m.face(pts, M["roda"], uvs)
        else:
            m.face(list(reversed(pts)), M["chassi"])
    ob = m.objeto(angulo_suave=50)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if lado < 0:
        bmesh.ops.scale(bm, vec=(-1, 1, 1), verts=bm.verts)
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.location = centro
    return ob


# ================================================================= prévia

def previa():
    os.makedirs(PASTA_PREVIA, exist_ok=True)
    cena = bpy.context.scene
    cena.render.engine = "CYCLES"
    cena.cycles.device = "CPU"
    cena.cycles.samples = 32
    cena.cycles.use_denoising = True
    cena.render.resolution_x = 960
    cena.render.resolution_y = 540
    cena.view_settings.view_transform = "AgX"

    mundo = bpy.data.worlds.new("mundo")
    cena.world = mundo
    mundo.use_nodes = True
    fundo = mundo.node_tree.nodes["Background"]
    fundo.inputs["Color"].default_value = (0.55, 0.62, 0.72, 1)
    fundo.inputs["Strength"].default_value = 0.9

    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    chao = bpy.context.active_object
    chao.data.materials.append(material("asfalto_previa", (0.16, 0.16, 0.17), 0, 0.85))

    sol = bpy.data.lights.new("sol", "SUN")
    sol.energy = 3.5
    sol.angle = math.radians(4)
    o_sol = bpy.data.objects.new("sol", sol)
    o_sol.rotation_euler = (math.radians(50), 0, math.radians(35))
    cena.collection.objects.link(o_sol)

    cam = bpy.data.cameras.new("cam")
    cam.lens = 50
    o_cam = bpy.data.objects.new("cam", cam)
    cena.collection.objects.link(o_cam)
    cena.camera = o_cam
    alvo = bpy.data.objects.new("alvo", None)
    alvo.location = (0, 0, 0.6)
    cena.collection.objects.link(alvo)
    c = o_cam.constraints.new("TRACK_TO")
    c.target = alvo
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"

    vistas = {
        "1_frente_34": (5.2, 6.2, 1.9),
        "2_traseira_34": (-5.0, -6.4, 2.1),
        "3_lateral": (9.5, 0.0, 1.0),
        "4_frente": (0.0, 9.0, 0.9),
        "5_traseira": (0.0, -9.0, 1.0),
    }
    for nome, pos in vistas.items():
        o_cam.location = pos
        cena.render.filepath = os.path.join(PASTA_PREVIA, nome + ".png")
        bpy.ops.render.render(write_still=True)


# ================================================================= principal

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    tris = sum(len(o.data.loop_triangles) for o in bpy.data.objects
               if o.type == "MESH" and (o.data.calc_loop_triangles() or True))
    print(f"Vetra Sabiá: {tris} triângulos")
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=SAIDA, export_format="GLB", export_yup=True,
                              export_apply=True, export_image_format="AUTO")
    print("Exportado:", SAIDA)
    if FAZER_PREVIA:
        previa()


if __name__ == "__main__":
    main()
