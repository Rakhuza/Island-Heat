"""Peças comuns dos geradores de carros do Island Heat (Blender 4.2 ou mais novo).

Cada carro tem o seu script (gerar_<carro>.py), que monta a carroceria com
estas funções e chama executar(). Convenções de todos os modelos:

- Frente do carro em +Y no Blender, que vira -Z na Godot.
- Chão em Z = 0. Centro das rodas a RAIO_RODA, nos eixos EIXO_DIANT e EIXO_TRAS
  (os mesmos de veiculos/carro/carro.gd).
- Objetos exportados: carroceria, farois, lanternas e as rodas roda_de, roda_dd,
  roda_te e roda_td (dianteira/traseira, esquerda/direita), cada roda com a
  origem no centro e o eixo em X.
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
PASTA_MODELOS = os.path.join(RAIZ, "assets", "modelos", "carros")
PASTA_PREVIA = os.path.join(AQUI, "previa")

RAIO_RODA = 0.33
EIXO_DIANT = 1.30
EIXO_TRAS = -1.25


def geometria(eixo_diant=None, eixo_tras=None, raio_roda=None):
    """Troca a geometria das rodas para um carro fora do padrão. Chame antes de
    `from comum import *` no script do carro, para os nomes já virem certos, e
    copie os mesmos valores para o grupo Rodas do ModeloCarro (.tres):
    eixo_dianteiro = eixo_diant, eixo_traseiro = -eixo_tras, raio_roda."""
    global EIXO_DIANT, EIXO_TRAS, RAIO_RODA
    if eixo_diant is not None:
        EIXO_DIANT = eixo_diant
    if eixo_tras is not None:
        EIXO_TRAS = eixo_tras
    if raio_roda is not None:
        RAIO_RODA = raio_roda


# ================================================================== texturas
# Desenhadas em arrays numpy (linha 0 = topo) e salvas como PNG.

FONTE = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "01010", "01010", "00100", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "?": ["01110", "10001", "00001", "00010", "00100", "00000", "00100"],
    " ": ["00000"] * 7,
}


def nova_img(w, h, cor):
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[:, :] = (*cor, 1.0) if len(cor) == 3 else cor
    return img


def ret(img, x0, y0, x1, y1, cor):
    c = (*cor, 1.0) if len(cor) == 3 else cor
    img[int(y0):int(y1), int(x0):int(x1)] = c


def _v_diagonal(img, x, y, escala, cor):
    """V grande desenhado com traços inclinados: em pixels, com degraus,
    ele lembrava um W."""
    c = (*cor, 1.0) if len(cor) == 3 else cor
    h, w = img.shape[:2]
    x0, x1 = max(0, int(x)), min(w, int(x + 5 * escala))
    y0, y1 = max(0, int(y)), min(h, int(y + 7 * escala))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    px, py = xx + 0.5 - x, yy + 0.5 - y
    fundo = np.array((2.5 * escala, 6.5 * escala))
    dentro = np.zeros(px.shape, dtype=bool)
    for topo in (np.array((0.5 * escala, 0.5 * escala)), np.array((4.5 * escala, 0.5 * escala))):
        d = fundo - topo
        t = np.clip(((px - topo[0]) * d[0] + (py - topo[1]) * d[1]) / (d @ d), 0.0, 1.0)
        dist = np.hypot(px - (topo[0] + t * d[0]), py - (topo[1] + t * d[1]))
        dentro |= dist <= escala * 0.55
    img[y0:y1, x0:x1][dentro] = c


def texto(img, txt, x, y, escala, cor, espaco=1):
    for ch in txt:
        if ch == "V" and escala >= 4:
            _v_diagonal(img, x, y, escala, cor)
            x += (5 + espaco) * escala
            continue
        for gy, linha in enumerate(FONTE[ch]):
            for gx, b in enumerate(linha):
                if b == "1":
                    ret(img, x + gx * escala, y + gy * escala,
                        x + (gx + 1) * escala, y + (gy + 1) * escala, cor)
        x += (5 + espaco) * escala
    return x


def largura_texto(txt, escala, espaco=1):
    return len(txt) * (5 + espaco) * escala - espaco * escala


def acento_agudo(img, indice_letra, escala, cor=(0.82, 0.83, 0.85, 1.0)):
    """Acento sobre a letra de índice `indice_letra` de um tex_letreiro."""
    x = escala + indice_letra * 6 * escala
    ret(img, x + 2 * escala, 0, x + 4 * escala, escala * 0.75, cor)


def til(img, indice_letra, escala, cor=(0.82, 0.83, 0.85, 1.0)):
    x = escala + indice_letra * 6 * escala
    ret(img, x + 1 * escala, 0, x + 4 * escala, escala * 0.6, cor)


def tex_letreiro(txt, escala=4, cor=(0.82, 0.83, 0.85)):
    """Letras (cromadas por padrão) em fundo transparente."""
    w = largura_texto(txt, escala) + 2 * escala
    h = 7 * escala + 2 * escala
    img = np.zeros((h, w, 4), dtype=np.float32)
    texto(img, txt, escala, escala, escala, cor)
    return img


def tex_placa(numero, cidade="ILHA - IH"):
    """Placa cinza antiga, de cidade."""
    w, h = 256, 84
    img = nova_img(w, h, (0.12, 0.12, 0.12))
    ret(img, 3, 3, w - 3, h - 3, (0.70, 0.71, 0.72))
    x = (w - largura_texto(cidade, 2)) // 2
    texto(img, cidade, x, 8, 2, (0.1, 0.1, 0.1))
    x = (w - largura_texto(numero, 5)) // 2
    texto(img, numero, x, 32, 5, (0.08, 0.08, 0.08))
    for px in (14, w - 18):
        ret(img, px, 10, px + 4, 14, (0.3, 0.3, 0.3))
    return img


def tex_pneu(letras_brancas=False):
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


def pasta_temporaria():
    return tempfile.mkdtemp(prefix="carro_tex_")


# ================================================================ materiais

def material(nome, cor=(0.5, 0.5, 0.5), metal=0.0, aspereza=0.5, imagem=None,
             emissao=0.0, recorte=False, repetir=False):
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
        # Recorte não repete (a borda de um letreiro vazaria), a não ser com `repetir`.
        tx.extension = "CLIP" if recorte and not repetir else "REPEAT"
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


def materiais_basicos(cor_pintura, metal_pintura=0.35, aspereza_pintura=0.32):
    return {
        "pintura": material("pintura", cor_pintura, metal_pintura, aspereza_pintura),
        "plastico": material("plastico_preto", (0.035, 0.035, 0.037), 0.0, 0.7),
        "borracha": material("borracha", (0.02, 0.02, 0.02), 0.0, 0.9),
        "vidro": material("vidro", (0.03, 0.045, 0.06), 0.6, 0.05),
        "cromo": material("cromado", (0.8, 0.8, 0.82), 1.0, 0.15),
        "chassi": material("chassi", (0.02, 0.02, 0.02), 0.0, 1.0),
    }


# ================================================================ geometria

class Malha:
    """Acumula faces soltas (com material e UV) para criar um objeto."""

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

    def quad_frontal(self, x0, x1, z0, z1, y, m, espelhar_uv=False):
        """Retângulo virado para a frente (+Y). Visto de frente, a direita do
        carro (+X) fica à esquerda da imagem."""
        u0, u1 = (0, 1) if espelhar_uv else (1, 0)
        self.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)][::-1], m,
                  [(u0, 0), (u1, 0), (u1, 1), (u0, 1)][::-1])

    def quad_traseiro(self, x0, x1, z0, z1, y, m, espelhar_uv=False):
        """Retângulo virado para trás (-Y). Visto de trás, +X fica à direita."""
        u0, u1 = (1, 0) if espelhar_uv else (0, 1)
        self.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m,
                  [(u0, 0), (u1, 0), (u1, 1), (u0, 1)])

    def quad_topo(self, x0, x1, y0, y1, z_de_y, m, desloc=0.006):
        """Faixa deitada sobre uma superfície cuja altura é z_de_y(y)."""
        self.face([(x0, y0, z_de_y(y0) + desloc), (x1, y0, z_de_y(y0) + desloc),
                   (x1, y1, z_de_y(y1) + desloc), (x0, y1, z_de_y(y1) + desloc)], m)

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


def _triangular_tampas_iguais(bm, x0, x1, tol=1e-5):
    """Triangula a tampa de x1 e repete os mesmos triângulos (pelos pontos
    Y, Z) na tampa de x0. Se as tampas não casarem ponto a ponto, triangula
    cada uma por si."""
    def tampa(x):
        return [f for f in bm.faces if len(f.verts) > 3
                and all(abs(v.co.x - x) < tol for v in f.verts)]
    t1, t0 = tampa(x1), tampa(x0)
    chave = lambda v: (round(v.co.y, 5), round(v.co.z, 5))
    mapa = {chave(v): v for f in t0 for v in f.verts}
    vs0 = {v for f in t0 for v in f.verts}
    vs1 = {v for f in t1 for v in f.verts}
    casam = (abs(x1 - x0) > tol and len(t0) == len(t1) and len(mapa) == len(vs0) == len(vs1)
             and {chave(v) for v in vs1} == set(mapa))
    if not casam:
        bmesh.ops.triangulate(bm, faces=t0 + t1, quad_method="BEAUTY", ngon_method="EAR_CLIP")
        return
    tri = bmesh.ops.triangulate(bm, faces=t1, quad_method="BEAUTY", ngon_method="EAR_CLIP")["faces"]
    mat = t0[0].material_index if t0 else 0
    bmesh.ops.delete(bm, geom=t0, context="FACES_ONLY")
    for f in tri:
        vs = [mapa[chave(v)] for v in reversed(f.verts)]
        nf = bm.faces.new(vs)
        nf.material_index = mat


def solido_extrudado(nome, perfil_yz, x0, x1, m, chanfro=0.03, segmentos=2,
                     ajuste=None, tampas_retas=False, limitar=True):
    """Extruda um perfil lateral (Y, Z) entre x0 e x1, com arestas chanfradas.
    `ajuste(co)` pode deformar cada vértice depois do chanfro. Com
    `tampas_retas`, a borda das tampas (as laterais) fica sempre marcada como
    aresta viva: com o chanfro de vários segmentos, o primeiro degrau é raso e
    a suavização entortava as normais da borda, que os triângulos compridos da
    tampa espalhavam em listras pela lateral. O chanfro encolhe, no corpo todo,
    até caber no trecho mais curto do perfil; `limitar=False` o mantém (para um
    perfil com uma curva macia de pontos próximos)."""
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
                        profile=0.5, affect="EDGES", clamp_overlap=limitar)
    # Triangula as tampas (polígonos côncavos) para exportar sem surpresas.
    # As duas tampas recebem a mesma triangulação (a de x1 é copiada na de
    # x0): triangulada cada uma por si, a do outro lado sai com outras
    # diagonais e, depois do `ajuste`, as duas laterais ficam diferentes.
    _triangular_tampas_iguais(bm, x0, x1)
    tampas = set()
    if tampas_retas:
        tampas = {f for f in bm.faces
                  if all(abs(v.co.x - x0) < 1e-5 for v in f.verts)
                  or all(abs(v.co.x - x1) < 1e-5 for v in f.verts)}
    if ajuste:
        for v in bm.verts:
            v.co = ajuste(v.co.copy())
    # O resto (as faixas do chanfro e as faces que atravessam o carro) vira
    # triângulo pela diagonal mais curta, que não depende do lado; deixar os
    # quadriláteros tortos para a exportação os corta sempre pelo mesmo canto,
    # espelhado do outro lado.
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3],
                          quad_method="SHORT_EDGE", ngon_method="EAR_CLIP")
    bm.edges.index_update()
    vivas = [e.index for e in bm.edges
             if len(e.link_faces) == 2 and (e.link_faces[0] in tampas) != (e.link_faces[1] in tampas)]
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(35))
    if vivas:
        atributo = me.attributes["sharp_edge"]
        for i in vivas:
            atributo.data[i].value = True
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def caixa(nome, c0, c1, m, chanfro=0.015):
    x0, y0, z0 = c0
    x1, y1, z1 = c1
    perfil = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
    return solido_extrudado(nome, perfil, x0, x1, m, chanfro=chanfro, segmentos=1)


def caixa_lados(nome, x_dentro, x_fora, y0, y1, z0, z1, m, chanfro=0.01):
    """Uma caixa de cada lado do carro, entre |x| = x_dentro e x_fora."""
    pecas = []
    for lado in (1, -1):
        a, b = sorted((lado * x_dentro, lado * x_fora))
        pecas.append(caixa(nome, (a, y0, z0), (b, y1, z1), m, chanfro))
    return pecas


def cilindro(nome, centro, raio, comprimento, eixo, m, lados=10, suave=False):
    """Cilindro no eixo "X", "Y" ou "Z". Com `suave`, o lado é arredondado (as
    tampas continuam retas), sem as facetas."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=raio,
                          radius2=raio, depth=comprimento)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    if suave:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(50))
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    if eixo == "Y":
        ob.rotation_euler = (math.radians(90), 0, 0)
    elif eixo == "X":
        ob.rotation_euler = (0, math.radians(90), 0)
    ob.location = centro
    return ob


def tubo(nome, pontos, raio, m, lados=6, plano=None):
    """Tubo ou mangueira redonda ao longo de uma polilinha de pontos (X, Y, Z).
    Numa curva que sai da vertical, passe em `plano` a normal do plano dela:
    sem isso, os anéis giram no meio da curva e o tubo estrangula."""
    pontos = [Vector(p) for p in pontos]
    bm = bmesh.new()
    aneis = []
    for i, p in enumerate(pontos):
        eixo = (pontos[min(i + 1, len(pontos) - 1)] - pontos[max(i - 1, 0)]).normalized()
        u = eixo.cross(Vector(plano) if plano else Vector((0, 0, 1)) if abs(eixo.z) < 0.9 else Vector((1, 0, 0))).normalized()
        v = eixo.cross(u)
        aneis.append([bm.verts.new(p + raio * (math.cos(2 * math.pi * k / lados) * u + math.sin(2 * math.pi * k / lados) * v))
                      for k in range(lados)])
    for a, b in zip(aneis, aneis[1:]):
        for k in range(lados):
            j = (k + 1) % lados
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(aneis[0][::-1])
    bm.faces.new(aneis[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(60))
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def curva(pontos, passos=3):
    """Passa uma curva macia (Catmull-Rom) pelos pontos (Y, Z) de um perfil."""
    pts = [pontos[0]] + list(pontos) + [pontos[-1]]
    saida = []
    for i in range(1, len(pts) - 2):
        a, b, c, d = pts[i - 1:i + 3]
        for k in range(passos):
            t = k / passos
            saida.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                      + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(2)))
    return saida + [tuple(pontos[-1])]


def arco_caixa(yc, raio, z_base, pontos=9, expoente=3.2):
    """Contorno de caixa de roda (superelipse), da frente para trás.
    Expoente alto = quadradão; 2 = semicírculo."""
    pts = []
    for i in range(pontos):
        t = math.pi * i / (pontos - 1)
        c, s = math.cos(t), math.sin(t)
        y = yc + raio * math.copysign(abs(c) ** (2 / expoente), c)
        z = RAIO_RODA + raio * 0.95 * abs(s) ** (2 / expoente)
        pts.append((y, max(z, z_base)))
    pts[0] = (pts[0][0], z_base)
    pts[-1] = (pts[-1][0], z_base)
    return pts


def sem_repetidos(pts):
    limpo = []
    for p in pts:
        if not limpo or (abs(limpo[-1][0] - p[0]) > 1e-3 or abs(limpo[-1][1] - p[1]) > 1e-3):
            limpo.append(p)
    return limpo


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


class Cabine:
    """Estufa do carro: sólido extrudado cujo flanco se inclina para dentro
    (tumblehome) de meia_base, na cintura, até meia_teto, no teto."""

    def __init__(self, z_base, z_teto, meia_base, meia_teto):
        self.z_base, self.z_teto = z_base, z_teto
        self.meia_base, self.meia_teto = meia_base, meia_teto

    def meia(self, z):
        t = max(0.0, min(1.0, (z - self.z_base) / (self.z_teto - self.z_base)))
        return self.meia_base + (self.meia_teto - self.meia_base) * t

    def ajuste(self, co):
        co.x *= self.meia(co.z) / self.meia_base
        return co

    def solido(self, perfil, m, chanfro=0.03, limitar=True):
        return solido_extrudado("cabine", perfil, -self.meia_base, self.meia_base, m,
                                chanfro=chanfro, segmentos=2, ajuste=self.ajuste, limitar=limitar)

    def janela_lateral(self, malha, pts_yz, m, desloc):
        """Polígono (Y, Z) colado no flanco, dos dois lados. Os pontos vão no
        sentido anti-horário visto pela direita (frente embaixo primeiro)."""
        for lado in (1, -1):
            p3 = [(lado * (self.meia(z) + desloc), y, z) for y, z in pts_yz]
            malha.face(p3 if lado == 1 else list(reversed(p3)), m)

    def vidro_inclinado(self, malha, baixo, cima, margem_t, margem_s, m, desloc, frente):
        """Para-brisa ou vidro traseiro sobre o plano entre baixo=(y,z) e cima=(y,z)."""
        b = Vector((0, *baixo))
        c = Vector((0, *cima))
        sobe = c - b
        normal = Vector((0, sobe.z, -sobe.y)).normalized()
        if normal.y * (1 if frente else -1) < 0:
            normal = -normal

        def ponto(t, s):
            p = b.lerp(c, t)
            return Vector((s * self.meia(p.z), p.y, p.z)) + normal * desloc

        t0, t1 = margem_t, 1 - margem_t
        s0 = 1 - margem_s
        pts = [ponto(t0, -s0), ponto(t0, s0), ponto(t1, s0 * 0.98), ponto(t1, -s0 * 0.98)]
        if frente:
            pts = list(reversed(pts))
        malha.face(pts, m)


class Superficie:
    """Cola detalhes na lataria já construída: lança raios contra os objetos
    dados e devolve o ponto (e a normal) da superfície. Serve para frisos,
    juntas de porta e peças pequenas acompanharem chanfros e flancos
    inclinados, em vez de ficarem soltos como caixas retas."""

    def __init__(self, *objetos):
        from mathutils.bvhtree import BVHTree
        verts, polys = [], []
        for ob in objetos:
            base = len(verts)
            mw = ob.matrix_world
            verts += [mw @ v.co for v in ob.data.vertices]
            polys += [[base + i for i in p.vertices] for p in ob.data.polygons]
        self.arvore = BVHTree.FromPolygons(verts, polys)

    def lateral(self, lado, y, z):
        """Ponto e normal do flanco do lado `lado` (+1 direita, -1 esquerda)."""
        loc, nor, _, _ = self.arvore.ray_cast(Vector((lado * 3.0, y, z)), Vector((-lado, 0, 0)))
        if loc is None:
            raise ValueError(f"sem lataria em y={y:.3f}, z={z:.3f}")
        return loc, nor

    def topo(self, x, y):
        loc, nor, _, _ = self.arvore.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)))
        if loc is None:
            raise ValueError(f"sem lataria em x={x:.3f}, y={y:.3f}")
        return loc, nor

    def traseira(self, x, z):
        loc, nor, _, _ = self.arvore.ray_cast(Vector((x, -6.0, z)), Vector((0, 1, 0)))
        if loc is None:
            raise ValueError(f"sem lataria em x={x:.3f}, z={z:.3f}")
        return loc, nor

    def _faixa(self, malha, pontos, largura, desloc, m):
        """Faixa de `largura` ao longo de pontos já projetados (ponto, normal)."""
        n = len(pontos)
        bordas = []
        for i, (p, nor) in enumerate(pontos):
            a = pontos[max(i - 1, 0)][0]
            b = pontos[min(i + 1, n - 1)][0]
            t = (b - a).normalized()
            lado = nor.cross(t).normalized() * (largura / 2)
            c = p + nor * desloc
            bordas.append((c - lado, c + lado))
        for i in range(n - 1):
            (a0, a1), (b0, b1) = bordas[i], bordas[i + 1]
            f = malha.face([a0, b0, b1, a1], m)
            pts = [a0, b0, b1, a1]
            if (pts[1] - pts[0]).cross(pts[3] - pts[0]).dot(pontos[i][1]) < 0:
                f.normal_flip()

    def friso_lateral(self, malha, pts_yz, largura, m, desloc=0.0015, passos=6):
        """Linha (junta de porta, vinco) colada nos dois flancos, ao longo da
        polilinha (y, z), subdividida em `passos` por trecho."""
        for lado in (1, -1):
            pontos = []
            for k in range(len(pts_yz) - 1):
                (y0, z0), (y1, z1) = pts_yz[k], pts_yz[k + 1]
                for s in range(passos + (1 if k == len(pts_yz) - 2 else 0)):
                    t = s / passos
                    pontos.append(self.lateral(lado, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t))
            self._faixa(malha, pontos, largura, desloc, m)

    def friso_topo(self, malha, pts_xy, largura, m, desloc=0.0015, passos=6):
        """Linha colada por cima (junta do capô), ao longo da polilinha (x, y)."""
        pontos = []
        for k in range(len(pts_xy) - 1):
            (x0, y0), (x1, y1) = pts_xy[k], pts_xy[k + 1]
            for s in range(passos + (1 if k == len(pts_xy) - 2 else 0)):
                t = s / passos
                pontos.append(self.topo(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
        self._faixa(malha, pontos, largura, desloc, m)

    def friso_traseiro(self, malha, pts_xz, largura, m, desloc=0.0015, passos=6):
        """Linha colada na traseira (junta da tampa), ao longo da polilinha (x, z)."""
        pontos = []
        for k in range(len(pts_xz) - 1):
            (x0, z0), (x1, z1) = pts_xz[k], pts_xz[k + 1]
            for s in range(passos + (1 if k == len(pts_xz) - 2 else 0)):
                t = s / passos
                pontos.append(self.traseira(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t))
        self._faixa(malha, pontos, largura, desloc, m)

    def placa_lateral(self, malha, y0, y1, z0, z1, m, desloc=0.002, uv=True, lados=(1, -1),
                      divisoes=(4, 12), legivel=False):
        """Retângulo colado nos flancos (tampa, repetidor de seta), dividido
        em `divisoes` (ao longo de Y, de Z) para acompanhar vincos. Com
        `legivel`, a textura (um letreiro) se lê da frente para trás nos dois
        lados; sem ele, o lado esquerdo sai espelhado."""
        ny, nz = divisoes
        for lado in lados:
            def p(i, k):
                y = y0 + (y1 - y0) * i / ny
                z = z0 + (z1 - z0) * k / nz
                loc, nor = self.lateral(lado, y, z)
                return loc + nor * desloc
            for i in range(ny):
                for k in range(nz):
                    q = [p(i, k), p(i + 1, k), p(i + 1, k + 1), p(i, k + 1)]
                    uvs = ([(i / ny, k / nz), ((i + 1) / ny, k / nz), ((i + 1) / ny, (k + 1) / nz),
                            (i / ny, (k + 1) / nz)] if uv else None)
                    if uvs and legivel and lado < 0:
                        uvs = [(1 - u, v) for u, v in uvs]
                    if lado < 0:
                        q, uvs = q[::-1], (uvs[::-1] if uvs else None)
                    malha.face(q, m, uvs)

    def peca_lateral(self, nome, y0, y1, z0, z1, saliencia, m, chanfro=0.006, lados=(1, -1)):
        """Caixa nos flancos, com a face de dentro embutida na lataria e a de
        fora `saliencia` além do ponto mais saliente do flanco nesse trecho."""
        pecas = []
        for lado in lados:
            xs = [abs(self.lateral(lado, y, z)[0].x) for y in (y0, y1) for z in (z0, z1)]
            dentro, fora = min(xs) - 0.01, max(xs) + saliencia
            a, b = sorted((lado * dentro, lado * fora))
            pecas.append(caixa(nome, (a, y0, z0), (b, y1, z1), m, chanfro))
        return pecas


def poligono_recuado(pts, recuo):
    """Polígono convexo (y, z) com cada lado recuado `recuo` para dentro."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    s = 1 if area > 0 else -1
    linhas = []
    for i in range(n):
        (ya, za), (yb, zb) = pts[i], pts[(i + 1) % n]
        dy, dz = yb - ya, zb - za
        c = math.hypot(dy, dz)
        ny, nz = -dz / c * s, dy / c * s           # normal para dentro
        linhas.append(((ya + ny * recuo, za + nz * recuo), (dy, dz)))
    novo = []
    for i in range(n):
        (p1, d1), (p2, d2) = linhas[i - 1], linhas[i]
        det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
        if abs(det) < 1e-9:
            novo.append(p2)
            continue
        t = ((p2[0] - p1[0]) * (-d2[1]) - (p2[1] - p1[1]) * (-d2[0])) / det
        novo.append((p1[0] + d1[0] * t, p1[1] + d1[1] * t))
    return novo


def moldura_anel(malha, externo, interno, m, normal_fora):
    """Anel entre dois polígonos 3D de mesmo número de pontos, com as faces
    viradas para `normal_fora` (borracha de vidro, aro de farol)."""
    n = len(externo)
    for i in range(n):
        j = (i + 1) % n
        q = [externo[i], externo[j], interno[j], interno[i]]
        f = malha.face(q, m)
        if (Vector(q[1]) - Vector(q[0])).cross(Vector(q[3]) - Vector(q[0])).dot(normal_fora) < 0:
            f.normal_flip()


def cabine_moldura_lateral(cab, malha, pts_yz, largura, m, desloc_fora=0.012, desloc_dentro=0.007):
    """Borracha em volta de uma janela lateral da Cabine: um anel que sai do
    flanco (sem fresta), sobe `desloc_fora` e desce até `desloc_dentro`, onde
    fica o vidro. Dos dois lados."""
    interno = pts_yz
    externo = [p for p in poligono_recuado(pts_yz, -largura)]
    for lado in (1, -1):
        def p3(y, z, d):
            return Vector((lado * (cab.meia(z) + d), y, z))
        fora = Vector((lado, 0, 0))
        base = [p3(y, z, 0.0) for y, z in externo]
        topo_e = [p3(y, z, desloc_fora) for y, z in externo]
        topo_i = [p3(y, z, desloc_fora) for y, z in poligono_recuado(externo, largura * 0.45)]
        borda = [p3(y, z, desloc_dentro) for y, z in interno]
        moldura_anel(malha, topo_e, topo_i, m, fora)
        moldura_anel(malha, topo_i, borda, m, fora)
        # parede de fora, do flanco até o topo da borracha
        n = len(base)
        for i in range(n):
            j = (i + 1) % n
            q = [base[i], base[j], topo_e[j], topo_e[i]]
            f = malha.face(q, m)
            centro = sum(base, Vector()) / n
            meio = (q[0] + q[1]) / 2
            sai = (meio - centro)
            sai.x = 0
            if (q[1] - q[0]).cross(q[3] - q[0]).dot(sai) < 0:
                f.normal_flip()


def cabine_moldura_inclinada(cab, malha, baixo, cima, margem_t, margem_s, largura, m, frente,
                             desloc_fora=0.012, desloc_dentro=0.007):
    """Borracha do para-brisa ou do vidro traseiro, em volta do vidro que
    `Cabine.vidro_inclinado` faz com as mesmas margens."""
    b = Vector((0, *baixo))
    c = Vector((0, *cima))
    sobe = c - b
    normal = Vector((0, sobe.z, -sobe.y)).normalized()
    if normal.y * (1 if frente else -1) < 0:
        normal = -normal
    comp = sobe.length

    def ponto(t, s, d):
        p = b.lerp(c, t)
        return Vector((s * cab.meia(p.z), p.y, p.z)) + normal * d

    def contorno(mt, ms, d):
        t0, t1 = mt, 1 - mt
        s0 = 1 - ms
        return [ponto(t0, -s0, d), ponto(t0, s0, d), ponto(t1, s0 * 0.98, d), ponto(t1, -s0 * 0.98, d)]

    dt = largura / comp
    ds = largura / cab.meia_base
    externo = contorno(margem_t - dt, margem_s - ds, desloc_fora)
    meio = contorno(margem_t - dt * 0.55, margem_s - ds * 0.55, desloc_fora)
    interno = contorno(margem_t, margem_s, desloc_dentro)
    base = contorno(margem_t - dt, margem_s - ds, 0.0)
    moldura_anel(malha, externo, meio, m, normal)
    moldura_anel(malha, meio, interno, m, normal)
    centro = sum(base, Vector()) / 4
    for i in range(4):
        j = (i + 1) % 4
        q = [base[i], base[j], externo[j], externo[i]]
        f = malha.face(q, m)
        sai = (q[0] + q[1]) / 2 - centro
        if (q[1] - q[0]).cross(q[3] - q[0]).dot(sai) < 0:
            f.normal_flip()


def aro_retangular(malha, x0, x1, z0, z1, y_face, prof, borda, m, frente=True):
    """Aro saliente em volta de um retângulo da frente (+Y) ou da traseira
    (-Y): a face de cima a `prof` da superfície `y_face`, com `borda` de
    largura, e as paredes de dentro e de fora. A lente fica no fundo."""
    s = 1 if frente else -1
    yf, yb = y_face + s * prof, y_face
    fora = [(x0 - borda, z0 - borda), (x1 + borda, z0 - borda), (x1 + borda, z1 + borda), (x0 - borda, z1 + borda)]
    dentro = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    nf = Vector((0, s, 0))
    moldura_anel(malha, [Vector((x, yf, z)) for x, z in fora],
                 [Vector((x, yf, z)) for x, z in dentro], m, nf)
    for poli, sentido in ((fora, 1), (dentro, -1)):
        cx = sum(p[0] for p in poli) / 4
        cz = sum(p[1] for p in poli) / 4
        for i in range(4):
            j = (i + 1) % 4
            q = [Vector((poli[i][0], yb, poli[i][1])), Vector((poli[j][0], yb, poli[j][1])),
                 Vector((poli[j][0], yf, poli[j][1])), Vector((poli[i][0], yf, poli[i][1]))]
            f = malha.face(q, m)
            sai = Vector(((poli[i][0] + poli[j][0]) / 2 - cx, 0, (poli[i][1] + poli[j][1]) / 2 - cz)) * sentido
            if (q[1] - q[0]).cross(q[3] - q[0]).dot(sai) < 0:
                f.normal_flip()


def anel_redondo(malha, centro, raio_fora, raio_dentro, prof, m, eixo_y=1, lados=24):
    """Aro redondo saliente (farol redondo, tampa de tanque) virado para +Y
    (eixo_y=1) ou -Y: a coroa a `prof` à frente de `centro` e as paredes."""
    cx, cy, cz = centro
    s = eixo_y

    def circ(r, y):
        return [Vector((cx + r * math.cos(2 * math.pi * i / lados), y,
                        cz + r * math.sin(2 * math.pi * i / lados))) for i in range(lados)]

    nf = Vector((0, s, 0))
    yf = cy + s * prof
    moldura_anel(malha, circ(raio_fora, yf), circ(raio_dentro, yf), m, nf)
    for r, sentido in ((raio_fora, 1), (raio_dentro, -1)):
        a, b = circ(r, cy), circ(r, yf)
        for i in range(lados):
            j = (i + 1) % lados
            q = [a[i], a[j], b[j], b[i]]
            f = malha.face(q, m)
            sai = ((q[0] + q[1]) / 2 - Vector((cx, (q[0].y + q[1].y) / 2, cz))) * sentido
            if (q[1] - q[0]).cross(q[3] - q[0]).dot(sai) < 0:
                f.normal_flip()


def tex_flanco(texto_flanco="", n=1024, h=32, cor_letras=(0.11, 0.11, 0.115)):
    """Flanco do pneu (U = volta, V = do aro para fora): borracha com um friso
    e as letras em relevo, um pouco mais claras (ou brancas, com `cor_letras`)."""
    # As letras se repetem duas vezes na volta; a textura cresce para as duas
    # cópias não se encostarem.
    while texto_flanco and largura_texto(texto_flanco, 2) + 60 > n // 2:
        n *= 2
    img = nova_img(n, h, (0.045, 0.045, 0.047))
    ret(img, 0, h - 7, n, h - 5, (0.075, 0.075, 0.078))
    ret(img, 0, 3, n, 4, (0.07, 0.07, 0.072))
    if texto_flanco:
        for x0 in (40, 40 + n // 2):
            texto(img, texto_flanco, x0, 9, 2, cor_letras)
    return img


def roda(nome, centro, lado, mat_roda, mat_pneu, mat_borracha, mat_interno,
         largura=0.19, raio_aro=0.225, lados=18, mat_flanco=None):
    """Pneu por revolução (eixo X) com a face da roda texturizada para fora.
    Com `mat_flanco`, o flanco de fora leva essa textura (tex_flanco) e o
    pneu ganha um ombro arredondado."""
    w = largura / 2
    r = RAIO_RODA - 0.005
    if mat_flanco is None:
        perfil = [(-w * 0.95, raio_aro), (-w, r - 0.035), (-w * 0.80, r), (w * 0.80, r),
                  (w, r - 0.035), (w * 0.95, raio_aro)]
    else:
        perfil = [(-w * 0.95, raio_aro), (-w, r - 0.042), (-w * 0.94, r - 0.013), (-w * 0.80, r),
                  (w * 0.80, r), (w * 0.94, r - 0.013), (w, r - 0.042), (w * 0.95, raio_aro)]
    banda = next(k for k in range(len(perfil) - 1) if perfil[k][1] == r and perfil[k + 1][1] == r)
    flanco = len(perfil) - 2
    m = Malha(nome)
    for i in range(lados):
        a0 = 2 * math.pi * i / lados
        a1 = 2 * math.pi * (i + 1) / lados
        for k in range(len(perfil) - 1):
            (xa, ra), (xb, rb) = perfil[k], perfil[k + 1]
            p = [(xa, ra, a0), (xa, ra, a1), (xb, rb, a1), (xb, rb, a0)]
            pts = [(x, math.cos(a) * rr, math.sin(a) * rr) for x, rr, a in p]
            if k == banda:
                u0, u1 = i / lados * 3, (i + 1) / lados * 3
                m.face(pts, mat_pneu, [(u0, 0), (u1, 0), (u1, 1), (u0, 1)])
            elif k == flanco and mat_flanco is not None:
                # uma volta = a textura inteira (que já traz o texto duas vezes)
                u0, u1 = i / lados, (i + 1) / lados
                if lado > 0:
                    u0, u1 = -u0, -u1
                m.face(pts, mat_flanco, [(u0, 1), (u1, 1), (u1, 0), (u0, 0)])
            else:
                m.face(pts, mat_borracha)
    for externa in (True, False):
        x = (w * 0.95 - 0.012) if externa else -(w * 0.95 - 0.012)
        rr = r if externa else raio_aro
        pts, uvs = [], []
        for i in range(lados):
            a = 2 * math.pi * i / lados
            pts.append((x, math.cos(a) * rr, math.sin(a) * rr))
            uvs.append((0.5 + 0.5 * math.cos(a) * (rr / r), 0.5 + 0.5 * math.sin(a) * (rr / r)))
        if externa:
            m.face(pts, mat_roda, uvs)
        else:
            m.face(list(reversed(pts)), mat_interno)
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


def quatro_rodas(x, **kw):
    for nome, y, lado in (("roda_de", EIXO_DIANT, -1), ("roda_dd", EIXO_DIANT, 1),
                          ("roda_te", EIXO_TRAS, -1), ("roda_td", EIXO_TRAS, 1)):
        roda(nome, Vector((lado * x, y, RAIO_RODA)), lado, **kw)


# ================================================================= execução

def previa(nome_carro, comprimento=4.2, alvo_z=0.6):
    pasta = os.path.join(PASTA_PREVIA, nome_carro)
    os.makedirs(pasta, exist_ok=True)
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
    bpy.context.active_object.data.materials.append(
        material("asfalto_previa", (0.16, 0.16, 0.17), 0, 0.85))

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
    alvo.location = (0, 0, alvo_z)
    cena.collection.objects.link(alvo)
    c = o_cam.constraints.new("TRACK_TO")
    c.target = alvo
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"

    k = comprimento / 4.0
    vistas = {
        "1_frente_34": (5.2 * k, 6.2 * k, 1.9 + alvo_z - 0.6),
        "2_traseira_34": (-5.0 * k, -6.4 * k, 2.1 + alvo_z - 0.6),
        "3_lateral": (9.5 * k, 0.0, 1.0),
        "4_frente": (0.0, 9.0 * k, 0.9),
        "5_traseira": (0.0, -9.0 * k, 1.0),
    }
    for nome, pos in vistas.items():
        o_cam.location = pos
        cena.render.filepath = os.path.join(pasta, nome + ".png")
        bpy.ops.render.render(write_still=True)


def executar(nome_carro, construir, comprimento=4.2, alvo_z=0.6):
    """Limpa a cena, constrói o carro, exporta o .glb e, com --previa, renderiza."""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construir()
    tris = 0
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            tris += len(o.data.loop_triangles)
    print(f"{nome_carro}: {tris} triângulos")
    saida = os.path.join(PASTA_MODELOS, nome_carro + ".glb")
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=saida, export_format="GLB", export_yup=True,
                              export_apply=True, export_image_format="AUTO")
    print("Exportado:", saida)
    if "--previa" in args:
        previa(nome_carro, comprimento, alvo_z)
