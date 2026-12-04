"""Oito pares de faróis dianteiros. +Y aponta para a frente no Blender."""
from pathlib import Path
import math
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import RAIZ, caixa, cilindro, material, unir

DESTINO = Path(RAIZ) / "assets/modelos/personalizacao/farois"


def acabamentos():
    return {
        "mascara": material("grafite", (.024,.029,.034), .22,.38),
        "metal": material("refletor", (.54,.59,.63), .78,.24),
        "vidro": material("lente_cristal", (.57,.73,.8), .38,.18, emissao=.22),
        "marfim": material("lente_quente", (.92,.76,.42), .31,.22, emissao=.30),
        "ambar": material("lente_ambar", (.91,.32,.045), .30,.20, emissao=.30),
        "friso": material("assinatura_clara", (.84,.91,.94), .13,.26, emissao=.55),
    }


def barra(nome, x, z, largura, altura, frente, acabamento):
    return caixa(nome, (x-largura/2, frente-.009, z-altura/2),
                 (x+largura/2, frente, z+altura/2), acabamento, .003)


def projetor(x, z, raio, lente, m):
    cilindro("aro", (x,.012,z), raio,.019,"Y",m["metal"],24)
    cilindro("junta", (x,.023,z), raio*.87,.006,"Y",m["mascara"],24)
    cilindro("lente", (x,.028,z), raio*.74,.009,"Y",lente,24)
    cilindro("nucleo", (x,.034,z), raio*.45,.006,"Y",lente,20)


def sabia_rali(lado, m):
    for x in (-.087,.087):
        projetor(x,0,.075,m["marfim"],m)


def sabia_lamina(lado, m):
    for i in range(3):
        barra("lamina",lado*(-.053+i*.098),.011,.085,.069,.022,m["vidro"])
    barra("seta",lado*(-.150),.008,.026,.107,.019,m["ambar"])
    barra("guia_inferior",0,-.054,.312,.014,.025,m["friso"])


def tropeiro_classico(lado, m):
    for x in (-.097,.097):
        projetor(x,0,.087,m["marfim"],m)
        for h in (-.03,0,.03):
            barra("grade_protetora",x,h,.135,.009,.042,m["metal"])


def tropeiro_quadrado(lado, m):
    for x in (-.096,.096):
        barra("moldura",x,0,.173,.153,.019,m["metal"])
        barra("lente_prismatica",x,0,.149,.129,.026,m["vidro"])
        for d in (-.045,-.015,.015,.045):
            barra("nervura",x+d,0,.005,.114,.030,m["friso"])


def hayate_bifocal(lado, m):
    projetor(lado*.069,0,.090,m["vidro"],m)
    projetor(-lado*.101,0,.061,m["ambar"],m)


def hayate_persiana(lado, m):
    for i in range(3):
        z=(i-1)*.072
        barra("refletor",0,z,.294,.050,.015,m["metal"])
        barra("lamela",0,z+.004,.268,.030,.022,m["friso"])


def velours_projetores(lado, m):
    barra("moldura",0,0,.42,.100,.016,m["mascara"])
    for x in (-.120,.010):
        projetor(lado*x,0,.040,m["vidro"],m)
    barra("guia",-lado*.055,-.038,.30,.008,.022,m["friso"])
    barra("pisca",lado*.170,0,.060,.070,.022,m["ambar"])


def velours_fume(lado, m):
    barra("lente_fume",0,0,.42,.100,.018,m["mascara"])
    barra("refletor",-lado*.040,.004,.28,.050,.021,m["metal"])
    barra("pisca",lado*.170,0,.060,.070,.022,m["ambar"])


def gerar(nome, desenho, x, y, z, largura, altura, movel=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = acabamentos()
    for lado, sufixo in ((-1,"e"), (1,"d")):
        anteriores = set(bpy.context.scene.objects)
        barra("base",0,0,largura,altura,.006,m["mascara"])
        desenho(lado,m)
        partes = [o for o in bpy.context.scene.objects if o not in anteriores]
        conjunto = unir("lente_"+sufixo, partes)
        if movel:
            # A lente de fábrica fica na face inferior da tampa fechada.
            u = Vector((0,1,-.1)).normalized()
            normal = Vector((0,-u.z,u.y))
            centro = Vector((lado*x,0,0)) + u*(.32*math.sqrt(1.01)/2) - normal*.134
            base = Matrix((Vector((1,0,0)), -normal, u)).transposed()
            conjunto.data.transform(Matrix.Translation(centro) @ base.to_4x4())
            conjunto.location = (0,y,z)
        else:
            conjunto.data.transform(Matrix.Translation((lado*x,y,z)))
    bpy.ops.export_scene.gltf(filepath=str(DESTINO/(nome+".glb")), export_format="GLB")


DESTINO.mkdir(parents=True,exist_ok=True)
for nome, desenho in (("rali_duplo",sabia_rali),("lamina_tripla",sabia_lamina)):
    gerar("vetra_sabia_"+nome,desenho,.5875,2.046,.64,.361,.185)
for nome, desenho in (("classico_gradeado",tropeiro_classico),("quadra_prismatico",tropeiro_quadrado)):
    gerar("montana_tropeiro_"+nome,desenho,.635,2.186,.5825,.397,.20)
for nome, desenho in (("projetores",velours_projetores),("fume",velours_fume)):
    gerar("lucienne_velours_"+nome,desenho,.57,2.218,.585,.426,.106)
for nome, desenho in (("bifocal",hayate_bifocal),("persiana",hayate_persiana)):
    gerar("kaizen_hayate_"+nome,desenho,.595,1.67,.752,.368,.320,True)
