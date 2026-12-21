"""Pares de faróis dianteiros. +Y aponta para a frente no Blender."""
from pathlib import Path
import math
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # comum.py
from comum import RAIZ, caixa, cilindro, material, unir

DESTINO = Path(RAIZ) / "assets/modelos/personalizacao/farois"

# Com argumentos depois de "--", gera só as peças cujo nome começa por um deles
# (ex.: -- bridger_mesa_).
_ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def pedida(nome):
    return not _ARGS or any(nome.startswith(a) for a in _ARGS)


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


def carcara_quadruplo(lado, m):
    for x in (-.088,.088):
        projetor(x,0,.064,m["vidro"],m)
    barra("friso_inferior",0,-.070,.33,.010,.022,m["friso"])


def carcara_fume(lado, m):
    barra("lente_fume",0,.006,.35,.128,.017,m["mascara"])
    projetor(lado*.075,.006,.052,m["vidro"],m)
    barra("refletor",-lado*.065,.006,.15,.050,.021,m["metal"])
    barra("seta",-lado*.160,.006,.022,.110,.022,m["ambar"])
    barra("guia",lado*.010,-.064,.30,.010,.024,m["friso"])
def boiadeiro_retangular(lado, m):
    for z in (-.072,.072):
        barra("moldura",0,z,.29,.13,.019,m["metal"])
        barra("lente",0,z,.27,.11,.026,m["vidro"])
        barra("nervura",0,z,.27,.006,.030,m["friso"])


def boiadeiro_milha(lado, m):
    projetor(-lado*.015,.035,.120,m["marfim"],m)
    barra("seta",0,-.125,.25,.035,.022,m["ambar"])
def capataz_quadruplo(lado, m):
    for x in (-.100,.100):
        barra("moldura",x,0,.185,.135,.019,m["metal"])
        barra("lente",x,0,.165,.115,.026,m["vidro"])


def capataz_redondo(lado, m):
    for x in (-.110,.040):
        projetor(lado*x,.005,.066,m["vidro"],m)
    barra("pisca",lado*.160,.005,.050,.120,.022,m["ambar"])
def arashi_projetores(lado, m):
    barra("moldura",0,0,.36,.080,.016,m["mascara"])
    for x in (-.075,.065):
        projetor(lado*x,0,.034,m["vidro"],m)
    barra("pisca",lado*.155,0,.040,.050,.022,m["ambar"])


def arashi_fume(lado, m):
    barra("lente_fume",0,0,.36,.078,.018,m["mascara"])
    barra("refletor",-lado*.020,.004,.26,.034,.021,m["metal"])
    barra("guia",-lado*.020,-.026,.28,.008,.024,m["friso"])
    barra("pisca",lado*.150,0,.050,.060,.022,m["ambar"])
def kumo_redondos(lado, m):
    for x in (-.070,.060):
        projetor(lado*x,.005,.055,m["vidro"],m)
    barra("pisca",lado*.130,.005,.030,.110,.022,m["ambar"])


def kumo_fume(lado, m):
    barra("lente_fume",0,0,.30,.140,.018,m["mascara"])
    barra("refletor",-lado*.030,.010,.18,.080,.021,m["metal"])
    barra("pisca",lado*.120,0,.050,.120,.022,m["ambar"])
def brise_amarelos(lado, m):
    projetor(0,0,.105,m["marfim"],m)


def brise_grade_pedra(lado, m):
    projetor(0,0,.100,m["vidro"],m)
    for d in (-.05,0,.05):
        barra("grade_v",d,0,.008,.20,.032,m["friso"])
        barra("grade_h",0,d,.20,.008,.033,m["friso"])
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
def escapade_duplos(lado, m):
    for x in (-.095,.075):
        barra("moldura",lado*x,0,.17,.17,.016,m["metal"])
        projetor(lado*x,0,.068,m["vidro"],m)
    barra("pisca",lado*.180,0,.030,.15,.022,m["ambar"])


def escapade_amarelos(lado, m):
    barra("lente",-lado*.020,0,.36,.17,.020,m["marfim"])
    barra("divisao",-lado*.020,0,.006,.17,.024,m["friso"])
    barra("pisca",lado*.180,0,.030,.15,.022,m["ambar"])
def granit_quatro_redondos(lado, m):
    barra("fundo",0,0,.40,.13,.014,m["mascara"])
    for x in (-.125,-.010):
        projetor(lado*x,0,.052,m["vidro"],m)
    barra("pisca",lado*.160,0,.060,.10,.022,m["ambar"])


def granit_amarelos(lado, m):
    for x in (-.115,.0):
        barra("lente",lado*x,0,.105,.11,.020,m["marfim"])
    barra("pisca",lado*.160,0,.060,.10,.022,m["ambar"])
def marmor_projetores(lado, m):
    for x, r in ((-.100,.056),(.090,.062)):
        projetor(lado*x,0,r,m["vidro"],m)


def marmor_retangulares(lado, m):
    barra("moldura",0,0,.400,.140,.012,m["metal"])
    barra("lente",lado*(-.040),0,.300,.112,.022,m["vidro"])
    barra("pisca",lado*.155,0,.068,.112,.022,m["ambar"])
def basalt_projetores(lado, m):
    for x in (-.125,.035):
        projetor(lado*x,0,.054,m["vidro"],m)
    barra("pisca",lado*.180,0,.070,.105,.022,m["ambar"])


def basalt_contorno(lado, m):
    barra("lente",lado*(-.040),-.012,.370,.082,.020,m["vidro"])
    barra("assinatura",lado*(-.040),.047,.370,.016,.024,m["friso"])
    barra("pisca",lado*.180,0,.070,.105,.022,m["ambar"])
def rattler_quatro(lado, m):
    for x in (-.058,.058):
        projetor(lado*x,0,.050,m["vidro"],m)


def rattler_escondidos(lado, m):
    barra("tampa",0,0,.240,.180,.014,m["mascara"])
    for z in (-.06,-.02,.02,.06):
        barra("filete",0,z,.230,.010,.018,m["metal"])
def kingsnake_escondidos(lado, m):
    barra("moldura",0,0,.500,.160,.012,m["metal"])
    pintura = bpy.data.materials.get("pintura") or material("pintura",(.50,.40,.24),.5,.25)
    barra("tampa",0,0,.470,.130,.018,pintura)
    barra("filete",0,0,.470,.008,.021,m["metal"])


def kingsnake_redondos(lado, m):
    barra("moldura",0,0,.500,.160,.010,m["metal"])
    for x in (-.120,.120):
        projetor(lado*x,0,.066,m["vidro"],m)
def sidewinder_quatro_finos(lado, m):
    barra("fundo",0,0,.400,.065,.010,m["mascara"])
    for x in (-.100,.100):
        barra("lente",lado*x,0,.180,.048,.020,m["vidro"])


def sidewinder_fume(lado, m):
    barra("lente",0,.004,.392,.050,.016,m["mascara"])
    barra("assinatura",0,-.024,.380,.010,.020,m["friso"])
def torre_abertos(lado, m):
    barra("nicho",0,0,.240,.130,.010,m["mascara"])
    projetor(lado*(-.010),0,.058,m["vidro"],m)


def torre_amarelos(lado, m):
    barra("nicho",0,0,.240,.130,.010,m["mascara"])
    projetor(lado*(-.010),0,.058,m["marfim"],m)
def bastione_retangulares(lado, m):
    for x in (-.090,.090):
        for z in (-.072,.072):
            barra("lente",lado*x,z,.160,.120,.016,m["vidro"])


def bastione_amarelos(lado, m):
    for x in (-.090,.090):
        projetor(lado*x,0,.074,m["marfim"],m)
def rocca_projetores(lado, m):
    for x in (-.090,.090):
        projetor(lado*x,0,.070,m["vidro"],m)


def rocca_fume(lado, m):
    barra("lente",0,.010,.340,.200,.016,m["mascara"])
    for z in (-.090,.110):
        barra("assinatura",0,z,.320,.012,.022,m["friso"])
def jaguatirica_duplos(lado, m):
    projetor(lado*(-.065),0,.046,m["vidro"],m)
    projetor(lado*.060,0,.046,m["vidro"],m)


def jaguatirica_amarelos(lado, m):
    projetor(lado*(-.010),0,.062,m["marfim"],m)
def onca_quatro_redondos(lado, m):
    for x in (-.090,.090):
        for z in (-.070,.070):
            projetor(lado*x,z,.050,m["vidro"],m)


def onca_amarelos(lado, m):
    for x in (-.090,.090):
        projetor(lado*x,0,.072,m["marfim"],m)
def maracaja_duplos(lado, m):
    for x in (-.062,.062):
        projetor(lado*x,0,.052,m["vidro"],m)


def maracaja_amarelos(lado, m):
    projetor(0,0,.064,m["marfim"],m)


def huashan_amarelos(lado, m):
    for x in (-.088,.090):
        projetor(lado*x,0,.072,m["marfim"],m)


def huashan_retangulares(lado, m):
    barra("moldura",-lado*.020,0,.300,.150,.019,m["metal"])
    barra("lente",-lado*.020,0,.280,.130,.026,m["vidro"])
    for d in (-.09,-.045,0,.045,.09):
        barra("nervura",-lado*.020+d,0,.005,.115,.030,m["friso"])
    barra("pisca",lado*.150,0,.040,.130,.022,m["ambar"])


def kunlun_amarelos(lado, m):
    projetor(0,.025,.105,m["marfim"],m)
    barra("seta",0,-.115,.090,.026,.022,m["ambar"])


def kunlun_grade(lado, m):
    projetor(0,.025,.105,m["vidro"],m)
    for z in (-.040,.025,.090):
        barra("grade_protetora",0,z,.230,.010,.048,m["metal"])
    barra("haste",0,.025,.010,.230,.048,m["metal"])
    barra("seta",0,-.115,.090,.026,.022,m["ambar"])


def taishan_amarelos(lado, m):
    for x in (-.110,.110):
        projetor(lado*x,0,.095,m["marfim"],m)


def taishan_quadrados(lado, m):
    for x in (-.110,.110):
        barra("moldura",lado*x,0,.195,.185,.019,m["metal"])
        barra("lente",lado*x,0,.170,.160,.026,m["vidro"])
        barra("friso",lado*x,0,.170,.008,.030,m["friso"])


def kitsune_projetores(lado, m):
    barra("moldura",0,0,.47,.078,.016,m["mascara"])
    for x in (-.150,-.060,.030):
        projetor(lado*x,0,.032,m["vidro"],m)
    barra("pisca",lado*.180,0,.070,.050,.022,m["ambar"])


def kitsune_fume(lado, m):
    barra("lente_fume",0,0,.47,.078,.018,m["mascara"])
    barra("refletor",-lado*.040,.004,.34,.034,.021,m["metal"])
    barra("guia",-lado*.040,-.026,.36,.008,.024,m["friso"])
    barra("pisca",lado*.190,0,.060,.060,.022,m["ambar"])


def ookami_projetores(lado, m):
    barra("moldura",0,0,.39,.090,.016,m["mascara"])
    for x in (-.110,-.010):
        projetor(lado*x,0,.038,m["vidro"],m)
    barra("pisca",lado*.150,0,.070,.060,.022,m["ambar"])


def ookami_amarelos(lado, m):
    barra("moldura",0,0,.39,.096,.019,m["metal"])
    barra("lente",-lado*.030,0,.300,.076,.026,m["marfim"])
    barra("pisca",lado*.160,0,.050,.076,.022,m["ambar"])


def taka_amarelos(lado, m):
    for x in (-.090,.090):
        projetor(lado*x,0,.072,m["marfim"],m)


def taka_quatro_retangulares(lado, m):
    for x in (-.090,.090):
        for z in (-.065,.065):
            barra("moldura",lado*x,z,.165,.115,.012,m["metal"])
            barra("lente",lado*x,z,.150,.100,.016,m["vidro"])


def gerar(nome, desenho, x, y, z, largura, altura, movel=False):
    if not pedida(nome):
        return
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


def mesa_amarelos(lado, m):
    projetor(0,0,.098,m["marfim"],m)


def mesa_halogenos(lado, m):
    projetor(0,0,.098,m["vidro"],m)
    for h in (-.04,0,.04):
        barra("grade_protetora",0,h,.20,.010,.044,m["metal"])


def grillo_amarelos(lado, m):
    projetor(0,0,.066,m["marfim"],m)


def grillo_viseira(lado, m):
    projetor(0,-.010,.060,m["vidro"],m)
    barra("viseira",0,.055,.150,.030,.050,m["mascara"])


def wren_amarelos(lado, m):
    projetor(0,0,.066,m["marfim"],m)


def wren_rali(lado, m):
    projetor(0,0,.060,m["vidro"],m)
    for h in (-.025,.025):
        barra("grade_pedra",0,h,.150,.008,.044,m["metal"])
    for x in (-.025,.025):
        barra("grade_pedra",x,0,.008,.150,.044,m["metal"])


def izoard_quatro(lado, m):
    for x in (-.105,.095):
        projetor(lado*x,0,.050,m["vidro"],m)
    barra("seta",lado*.190,0,.030,.090,.020,m["ambar"])


def izoard_amarelos(lado, m):
    barra("refletor",-lado*.030,0,.330,.095,.015,m["metal"])
    barra("lente_amarela",-lado*.030,0,.310,.080,.022,m["marfim"])
    barra("seta",lado*.180,0,.040,.080,.020,m["ambar"])


def peroba_milha(lado, m):
    projetor(0,.015,.118,m["marfim"],m)
    barra("seta",0,-.128,.22,.030,.022,m["ambar"])


def peroba_grade(lado, m):
    projetor(0,0,.120,m["vidro"],m)
    for d in (-.06,0,.06):
        barra("grade_v",d,0,.012,.25,.040,m["mascara"])
        barra("grade_h",0,d,.25,.012,.042,m["mascara"])


def jatoba_retangulares(lado, m):
    # a caixa cobre a caneca e o aro redondos de fábrica
    caixa("caixa",(-.180,-.05,-.165),(.180,.004,.165),m["metal"],.012)
    for z in (-.076,.076):
        barra("moldura",0,z,.320,.140,.012,m["mascara"])
        barra("lente",0,z,.298,.118,.020,m["vidro"])
        barra("nervura",0,z,.298,.006,.024,m["friso"])


def jatoba_pedreira(lado, m):
    projetor(0,0,.100,m["marfim"],m)
    for d in (-.05,0,.05):
        barra("grade_v",d,0,.009,.205,.046,m["mascara"])
        barra("grade_h",0,d,.205,.009,.048,m["mascara"])


def angico_redondos(lado, m):
    for x in (-.112,.048):
        projetor(lado*x,0,.076,m["vidro"],m)
    barra("pisca",lado*.150,0,.045,.200,.022,m["ambar"])


def angico_amarelos(lado, m):
    barra("moldura",-lado*.028,0,.290,.220,.014,m["metal"])
    barra("lente",-lado*.028,0,.268,.198,.022,m["marfim"])
    for x in (-.067,0,.067):
        barra("nervura",lado*(x-.028),0,.006,.198,.026,m["metal"])
    barra("pisca",lado*.150,0,.048,.220,.022,m["ambar"])


def coyote_milha(lado, m):
    projetor(0,.020,.112,m["marfim"],m)
    barra("seta",0,-.118,.22,.028,.022,m["ambar"])


def coyote_duplos(lado, m):
    for x in (-.065,.065):
        projetor(lado*x,0,.058,m["vidro"],m)


def grizzly_retangulares(lado, m):
    # a caixa cobre as duas canecas redondas de fábrica
    caixa("caixa",(-.255,-.19,-.130),(.255,.004,.130),m["metal"],.012)
    for x in (-.122,.122):
        barra("moldura",lado*x,0,.228,.205,.016,m["mascara"])
        barra("lente",lado*x,0,.205,.180,.024,m["vidro"])
        barra("nervura",lado*x,0,.205,.006,.028,m["friso"])


def grizzly_milha(lado, m):
    caixa("caixa",(-.255,-.19,-.130),(.255,.004,.130),m["mascara"],.012)
    for x in (-.125,.125):
        projetor(lado*x,0,.108,m["marfim"],m)
        for h in (-.04,0,.04):
            barra("grade_protetora",lado*x,h,.19,.009,.046,m["metal"])


def amboss_projetores(lado, m):
    for x in (-.135,.035):
        projetor(lado*x,0,.085,m["vidro"],m)
    barra("pisca",lado*.200,0,.090,.215,.022,m["ambar"])
    projetor(-lado*.450,-.135,.050,m["vidro"],m)


def amboss_amarelos(lado, m):
    barra("moldura",-lado*.045,0,.405,.225,.014,m["metal"])
    barra("lente",-lado*.045,0,.380,.200,.022,m["marfim"])
    for x in (-.125,0,.125):
        barra("nervura",lado*(x-.045),0,.006,.200,.026,m["metal"])
    barra("pisca",lado*.210,0,.080,.225,.022,m["ambar"])
    barra("neblina_moldura",-lado*.450,-.135,.200,.100,.014,m["mascara"])
    barra("neblina",-lado*.450,-.135,.180,.080,.022,m["marfim"])


def vaqueano_amarelos(lado, m):
    projetor(0,.010,.130,m["marfim"],m)
    barra("seta",0,-.135,.22,.030,.022,m["ambar"])


def loschtrog_redondos(lado, m):
    for x in (-.120,.040):
        projetor(lado*x,0,.080,m["vidro"],m)
    barra("pisca",lado*.185,0,.080,.200,.022,m["ambar"])
    projetor(-lado*.450,-.085,.048,m["vidro"],m)


def loschtrog_amarelos(lado, m):
    barra("moldura",-lado*.040,0,.370,.205,.014,m["metal"])
    barra("lente",-lado*.040,0,.345,.180,.022,m["marfim"])
    for x in (-.115,0,.115):
        barra("nervura",lado*(x-.040),0,.006,.180,.026,m["metal"])
    barra("pisca",lado*.190,0,.070,.205,.022,m["ambar"])
    barra("neblina_moldura",-lado*.450,-.085,.200,.090,.014,m["mascara"])
    barra("neblina",-lado*.450,-.085,.180,.070,.022,m["marfim"])


def kame_milha(lado, m):
    barra("moldura",0,.020,.26,.20,.019,m["metal"])
    projetor(0,.020,.085,m["marfim"],m)
    barra("seta",0,-.118,.26,.040,.022,m["ambar"])


def kame_duplos(lado, m):
    for x in (-.065,.065):
        barra("moldura",lado*x,.020,.12,.20,.019,m["metal"])
        barra("lente",lado*x,.020,.10,.18,.026,m["vidro"])
    barra("seta",0,-.118,.26,.040,.022,m["ambar"])


def kabuto_redondos(lado, m):
    for x in (-.130,.130):
        barra("moldura",lado*x,0,.246,.226,.014,m["metal"])
        projetor(lado*x,0,.100,m["vidro"],m)


def kabuto_amarelos(lado, m):
    for x in (-.130,.130):
        barra("moldura",lado*x,0,.246,.226,.014,m["metal"])
        barra("lente",lado*x,0,.222,.200,.022,m["marfim"])
        barra("nervura",lado*x,0,.222,.006,.026,m["metal"])


def alg_milha(lado, m):
    for x in (-.105,.105):
        projetor(lado*x,0,.085,m["marfim"],m)


def alg_quadrados(lado, m):
    for x in (-.105,.105):
        barra("moldura",lado*x,0,.19,.17,.019,m["metal"])
        barra("lente",lado*x,0,.17,.15,.026,m["vidro"])
        barra("nervura",lado*x,0,.17,.006,.030,m["friso"])


DESTINO.mkdir(parents=True,exist_ok=True)
for nome, desenho in (("rali_duplo",sabia_rali),("lamina_tripla",sabia_lamina)):
    gerar("vetra_sabia_"+nome,desenho,.5875,2.046,.64,.361,.185)
for nome, desenho in (("classico_gradeado",tropeiro_classico),("quadra_prismatico",tropeiro_quadrado)):
    gerar("montana_tropeiro_"+nome,desenho,.635,2.186,.5825,.397,.20)
for nome, desenho in (("quadruplo",carcara_quadruplo),("fume",carcara_fume)):
    gerar("vetra_carcara_"+nome,desenho,.585,2.036,.6225,.376,.161)
for nome, desenho in (("retangular_duplo",boiadeiro_retangular),("milha",boiadeiro_milha)):
    gerar("montana_boiadeiro_"+nome,desenho,.675,2.317,.70,.316,.316)
for nome, desenho in (("quadruplo",capataz_quadruplo),("redondo_duplo",capataz_redondo)):
    gerar("montana_capataz_"+nome,desenho,.64,2.249,.595,.406,.156)
for nome, desenho in (("projetores",arashi_projetores),("fume",arashi_fume)):
    gerar("kaizen_arashi_"+nome,desenho,.54,1.984,.52,.366,.086)
for nome, desenho in (("redondos",kumo_redondos),("fume",kumo_fume)):
    gerar("kaizen_kumo_"+nome,desenho,.53,1.816,.77,.306,.146)
for nome, desenho in (("amarelos",brise_amarelos),("grade_pedra",brise_grade_pedra)):
    gerar("lucienne_brise_"+nome,desenho,.53,1.780,.585,.236,.236)
for nome, desenho in (("projetores",velours_projetores),("fume",velours_fume)):
    gerar("lucienne_velours_"+nome,desenho,.57,2.218,.585,.426,.106)
for nome, desenho in (("duplos",escapade_duplos),("amarelos",escapade_amarelos)):
    gerar("lucienne_escapade_"+nome,desenho,.60,2.208,.61,.406,.186)
for nome, desenho in (("quatro_redondos",granit_quatro_redondos),("amarelos",granit_amarelos)):
    gerar("steiner_granit_"+nome,desenho,.62,2.187,.645,.406,.136)
for nome, desenho in (("projetores",marmor_projetores),("retangulares",marmor_retangulares)):
    gerar("steiner_marmor_"+nome,desenho,.62,2.257,.635,.406,.146)
for nome, desenho in (("projetores",basalt_projetores),("contorno",basalt_contorno)):
    gerar("steiner_basalt_"+nome,desenho,.59,2.307,.64,.466,.136)
for nome, desenho in (("quatro",rattler_quatro),("escondidos",rattler_escondidos)):
    gerar("halvorsen_rattler_"+nome,desenho,.70,2.287,.61,.246,.186)
for nome, desenho in (("escondidos",kingsnake_escondidos),("redondos",kingsnake_redondos)):
    gerar("halvorsen_kingsnake_"+nome,desenho,.57,2.427,.68,.506,.166)
for nome, desenho in (("quatro_finos",sidewinder_quatro_finos),("fume",sidewinder_fume)):
    gerar("halvorsen_sidewinder_"+nome,desenho,.60,2.307,.6325,.406,.071)
for nome, desenho in (("abertos",torre_abertos),("amarelos",torre_amarelos)):
    gerar("castellani_torre_"+nome,desenho,.62,2.207,.565,.246,.136)
for nome, desenho in (("retangulares",bastione_retangulares),("amarelos",bastione_amarelos)):
    gerar("castellani_bastione_"+nome,desenho,.595,1.67,.677,.368,.320,True)
for nome, desenho in (("projetores",rocca_projetores),("fume",rocca_fume)):
    gerar("castellani_rocca_"+nome,desenho,.595,1.67,.702,.368,.320,True)
for nome, desenho in (("duplos",jaguatirica_duplos),("amarelos",jaguatirica_amarelos)):
    gerar("brava_jaguatirica_"+nome,desenho,.585,2.020,.54,.276,.146)
for nome, desenho in (("quatro_redondos",onca_quatro_redondos),("amarelos",onca_amarelos)):
    gerar("brava_onca_"+nome,desenho,.595,1.67,.722,.368,.320,True)
for nome, desenho in (("duplos",maracaja_duplos),("amarelos",maracaja_amarelos)):
    gerar("brava_maracaja_"+nome,desenho,.49,1.887,.54,.266,.146)
for nome, desenho in (("bifocal",hayate_bifocal),("persiana",hayate_persiana)):
    gerar("kaizen_hayate_"+nome,desenho,.595,1.67,.752,.368,.320,True)
for nome, desenho in (("amarelos",mesa_amarelos),("halogenos",mesa_halogenos)):
    gerar("bridger_mesa_"+nome,desenho,.565,1.866,.915,.236,.236)
for nome, desenho in (("amarelos",grillo_amarelos),("viseira",grillo_viseira)):
    gerar("ricci_grillo_"+nome,desenho,.41,1.382,.62,.156,.156)
for nome, desenho in (("amarelos",wren_amarelos),("rali",wren_rali)):
    gerar("ashcombe_wren_"+nome,desenho,.42,1.482,.70,.156,.156)
for nome, desenho in (("quatro",izoard_quatro),("amarelos",izoard_amarelos)):
    gerar("vernay_izoard_"+nome,desenho,.53,1.884,.6225,.426,.121)
def inga_duplos(lado, m):
    barra("moldura",0,0,.290,.170,.016,m["metal"])
    for x in (-.068,.068):
        projetor(lado*x,0,.062,m["vidro"],m)


def inga_amarelos(lado, m):
    projetor(0,0,.118,m["marfim"],m)
    for d in (-.05,0,.05):
        barra("grade_v",d,0,.010,.24,.040,m["mascara"])


def raicho_quatro(lado, m):
    for x in (-.068,.068):
        barra("moldura",lado*x,0,.130,.200,.016,m["metal"])
        barra("lente",lado*x,0,.110,.180,.024,m["vidro"])
    barra("pisca",lado*.140,-.095,.020,.020,.022,m["ambar"])


def raicho_amarelos(lado, m):
    barra("moldura",-lado*.020,0,.250,.200,.016,m["metal"])
    barra("lente",-lado*.020,0,.230,.180,.024,m["marfim"])
    barra("nervura",-lado*.020,0,.230,.006,.028,m["metal"])
    barra("pisca",lado*.135,0,.026,.200,.022,m["ambar"])


def caribou_redondos(lado, m):
    barra("moldura",0,0,.380,.520,.016,m["metal"])
    for z in (-.12,.12):
        projetor(0,z,.105,m["vidro"],m)


def caribou_amarelos(lado, m):
    barra("moldura",0,0,.380,.520,.016,m["metal"])
    for z in (-.12,.12):
        barra("lente",0,z,.320,.200,.024,m["marfim"])
        barra("nervura",0,z,.320,.006,.028,m["metal"])


for nome, desenho in (("milha",peroba_milha),("grade_protetora",peroba_grade)):
    gerar("imbuia_peroba_"+nome,desenho,.88,3.245,1.05,.30,.30)
gerar("imbuia_jatoba_retangulares",jatoba_retangulares,.88,3.486,1.20,.350,.320)
gerar("imbuia_jatoba_grade_pedra",jatoba_pedreira,.88,3.456,1.20,.205,.205)
for nome, desenho in (("redondos",angico_redondos),("amarelos",angico_amarelos)):
    gerar("imbuia_angico_"+nome,desenho,.8775,3.268,1.08,.350,.236)
for nome, desenho in (("duplos",inga_duplos),("amarelos",inga_amarelos)):
    gerar("imbuia_inga_"+nome,desenho,.88,3.245,1.05,.30,.30)
for nome, desenho in (("quatro",raicho_quatro),("amarelos",raicho_amarelos)):
    gerar("tetsuyama_raicho_"+nome,desenho,.64,2.096,.96,.30,.22)
for nome, desenho in (("redondos",caribou_redondos),("amarelos",caribou_amarelos)):
    gerar("harlan_caribou_"+nome,desenho,.94,3.232,1.30,.40,.54)
for nome, desenho in (("milha",coyote_milha),("duplos",coyote_duplos)):
    gerar("harlan_coyote_"+nome,desenho,.75,2.826,.98,.28,.28)
for nome, desenho in (("retangulares",grizzly_retangulares),("milha",grizzly_milha)):
    gerar("harlan_grizzly_"+nome,desenho,.88,3.478,1.56,.50,.25)
for nome, desenho in (("projetores",amboss_projetores),("amarelos",amboss_amarelos)):
    gerar("eisenhardt_amboss_"+nome,desenho,.91,3.244,.74,.536,.276)
for nome, desenho in (("retangulares",boiadeiro_retangular),("amarelos",vaqueano_amarelos)):
    gerar("montana_vaqueano_"+nome,desenho,.675,2.467,.70,.316,.316)
for nome, desenho in (("redondos",loschtrog_redondos),("amarelos",loschtrog_amarelos)):
    gerar("eisenhardt_loschtrog_"+nome,desenho,.89,3.264,.69,.496,.256)
for nome, desenho in (("milha",kame_milha),("duplos",kame_duplos)):
    gerar("tetsuyama_kame_"+nome,desenho,.77,2.584,1.07,.30,.30)
for nome, desenho in (("redondos",kabuto_redondos),("amarelos",kabuto_amarelos)):
    gerar("tetsuyama_kabuto_"+nome,desenho,.81,3.030,1.19,.530,.250)
for nome, desenho in (("milha",alg_milha),("quadrados",alg_quadrados)):
    gerar("norrvik_alg_"+nome,desenho,.91,3.756,.78,.44,.22)
for nome, desenho in (("amarelos",huashan_amarelos),("retangulares",huashan_retangulares)):
    gerar("hongxing_huashan_"+nome,desenho,.60,2.109,.615,.366,.176)
for nome, desenho in (("amarelos",kunlun_amarelos),("grade",kunlun_grade)):
    gerar("hongxing_kunlun_"+nome,desenho,.63,1.958,.76,.306,.286)
for nome, desenho in (("amarelos",taishan_amarelos),("quadrados",taishan_quadrados)):
    gerar("hongxing_taishan_"+nome,desenho,.66,2.497,.73,.446,.226)
for nome, desenho in (("projetores",kitsune_projetores),("fume",kitsune_fume)):
    gerar("morikawa_kitsune_"+nome,desenho,.54,2.048,.5425,.486,.091)
for nome, desenho in (("projetores",ookami_projetores),("amarelos",ookami_amarelos)):
    gerar("morikawa_ookami_"+nome,desenho,.60,2.158,.58,.406,.106)
for nome, desenho in (("amarelos",taka_amarelos),("quatro_retangulares",taka_quatro_retangulares)):
    gerar("morikawa_taka_"+nome,desenho,.595,1.58,.712,.368,.320,True)
