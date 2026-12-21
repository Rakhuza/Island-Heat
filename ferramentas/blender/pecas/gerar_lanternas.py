"""Gera quarenta e oito pares de lanternas. O nó lanternas reúne apenas as lentes de freio."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # comum.py
from comum import RAIZ, caixa, cilindro, material, unir

DESTINO = Path(RAIZ) / "assets/modelos/personalizacao/lanternas"

# Com argumentos depois de "--", gera só as peças cujo nome começa por um deles
# (ex.: -- bridger_mesa_).
_ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def pedida(nome):
    return not _ARGS or any(nome.startswith(a) for a in _ARGS)


class Lanterna:
    """Coordenadas locais em metros: x positivo aponta para fora da carroceria."""

    def __init__(self, lado, centro, materiais):
        self.lado = lado
        self.x, self.y, self.z = centro
        self.materiais = materiais

    def barra(self, x, z, largura, altura, acabamento, profundidade=.017):
        centro = self.lado * (self.x + x)
        return caixa(acabamento, (centro-largura/2, self.y-profundidade, self.z+z-altura/2),
                     (centro+largura/2, self.y-profundidade+.010, self.z+z+altura/2),
                     self.materiais[acabamento], min(.005, altura/5))

    def disco(self, x, z, raio, acabamento, profundidade):
        return cilindro(acabamento, (self.lado*(self.x+x), self.y-profundidade+.005, self.z+z),
                        raio,.010,"Y",self.materiais[acabamento],24)


def sabia_blocos(l):
    for x in (-.073,.062):
        l.barra(x,.028,.120,.123,"freio")
    l.barra(.149,.028,.035,.123,"ambar")
    l.barra(-.089,-.066,.092,.039,"cristal")
    l.barra(.056,-.066,.175,.039,"rubi")


def sabia_contorno(l):
    l.barra(.150,0,.032,.169,"freio")
    for z in (-.073,.073):
        l.barra(-.012,z,.301,.026,"freio")
    l.barra(-.089,0,.106,.043,"cristal")
    l.barra(.048,0,.123,.043,"ambar")


def tropeiro_medalhoes(l):
    for x in (-.211,-.051,.109):
        l.disco(x,0,.069,"cromo",.015)
        l.disco(x,0,.058,"freio",.022)
        l.disco(x,0,.029,"rubi",.026)
    l.barra(.236,.025,.075,.047,"ambar")
    l.barra(.236,-.029,.075,.038,"cristal")


def tropeiro_aletas(l):
    for x in (-.226,-.084,.058):
        l.barra(x,0,.123,.118,"cromo")
        l.barra(x,0,.111,.105,"freio",.023)
        l.barra(x,0,.114,.010,"grafite",.030)
    l.barra(.217,.026,.128,.047,"ambar")
    l.barra(.217,-.031,.128,.042,"cristal")


def hayate_duplo_anel(l):
    for x in (-.025,.147):
        l.disco(x,0,.080,"freio",.020)
        l.disco(x,0,.054,"rubi",.026)
        l.disco(x,0,.032,"grafite",.031)
    l.barra(-.166,.030,.079,.041,"ambar")
    l.barra(-.166,-.031,.079,.041,"cristal")


def hayate_degraus(l):
    for i in range(4):
        x = -.132 + i*.091
        z = -.027 + i*.018
        l.barra(x,z,.077,.061,"freio")
        l.barra(x,z+.041,.075,.009,"rubi")
    l.barra(-.209,-.021,.034,.090,"cristal")
    l.barra(.214,.019,.036,.095,"ambar")


def carcara_faixa(l):
    l.barra(.015,.040,.330,.060,"freio")
    l.barra(.015,-.025,.330,.040,"rubi")
    l.barra(.015,-.072,.330,.012,"freio")
    l.barra(-.180,0,.040,.180,"cristal")
    l.barra(.200,0,.022,.180,"ambar")


def carcara_grade(l):
    for i in range(4):
        for j in range(2):
            l.barra(-.120+i*.085,.042-j*.084,.074,.070,"freio" if j == 0 else "rubi")
    l.barra(.200,0,.024,.180,"ambar")
def seriema_redondas(l):
    l.barra(0,0,.200,.232,"cromo",.012)
    for z, cor in ((.073,"ambar"),(0,"freio"),(-.073,"cristal")):
        l.disco(0,z,.034,"grafite",.020)
        l.disco(0,z,.029,cor,.026)


def seriema_barra(l):
    l.barra(-.012,.010,.150,.205,"freio")
    for z in (-.06,0,.06):
        l.barra(-.012,z+.010,.150,.010,"rubi",.026)
    l.barra(.088,.010,.024,.205,"ambar")
def boiadeiro_blocos(l):
    for z in (.105,0):
        l.barra(0,z,.070,.090,"freio")
    l.barra(0,-.105,.070,.090,"ambar")
    l.barra(0,-.150,.070,.012,"cristal",.024)


def boiadeiro_fita(l):
    l.barra(0,.03,.066,.26,"freio")
    for z in (-.08,-.02,.04,.10):
        l.barra(0,z,.074,.008,"cromo",.027)
    l.barra(0,-.135,.066,.040,"cristal")
def capataz_frisos(l):
    l.barra(.020,.0,.540,.105,"freio")
    for x in (-.20,-.12,-.04,.04,.12,.20):
        l.barra(x,.0,.008,.112,"cromo",.027)
    l.barra(-.278,.0,.050,.105,"cristal")
    l.barra(.296,.0,.016,.105,"ambar",.024)


def capataz_blocos(l):
    for x in (-.090,.090):
        l.barra(x,.0,.165,.110,"freio")
        l.barra(x,.035,.165,.012,"rubi",.026)
    l.barra(-.245,.0,.110,.110,"cristal")
    l.barra(.250,.0,.105,.110,"ambar")
def arashi_redondas(l):
    for x, cor in ((-.165,"cristal"),(-.055,"freio"),(.055,"freio"),(.165,"ambar")):
        l.disco(x,0,.050,"grafite",.020)
        l.disco(x,0,.042,cor,.026)


def arashi_faixa(l):
    l.barra(.0,.0,.42,.090,"freio")
    l.barra(.0,.028,.42,.012,"rubi",.026)
    l.barra(-.178,.0,.050,.090,"cristal",.025)
    l.barra(.195,.0,.026,.090,"ambar",.025)
def kumo_blocos(l):
    for z, cor in ((.150,"ambar"),(.050,"freio"),(-.050,"freio"),(-.150,"cristal")):
        l.barra(0,z,.120,.090,cor)


def kumo_redondas(l):
    l.barra(0,0,.140,.450,"grafite",.016)
    for z, cor in ((.150,"ambar"),(.050,"freio"),(-.050,"freio"),(-.150,"cristal")):
        l.disco(0,z,.046,cor,.026)
def brise_redondas(l):
    l.disco(0,.075,.044,"ambar",.024)
    l.disco(0,-.020,.052,"freio",.026)
    l.disco(0,-.100,.030,"cristal",.024)


def brise_faixas(l):
    for z, cor, h in ((.095,"ambar",.060),(.010,"freio",.095),(-.090,"cristal",.070)):
        l.barra(0,z,.105,h,cor)
def velours_fume(l):
    l.barra(0,0,.56,.140,"grafite",.016)
    l.barra(.020,.010,.38,.080,"freio",.022)
    l.barra(-.230,.010,.070,.080,"cristal",.022)
    l.barra(.250,.010,.040,.080,"ambar",.022)


def velours_frisos(l):
    l.barra(.0,.0,.54,.120,"freio")
    for z in (-.030,.0,.030):
        l.barra(.0,z,.54,.006,"rubi",.026)
    l.barra(-.225,.0,.080,.120,"cristal",.025)
    l.barra(.245,.0,.040,.120,"ambar",.025)
def escapade_fume(l):
    l.barra(0,0,.18,.33,"grafite",.016)
    l.barra(0,.100,.15,.060,"ambar",.022)
    l.barra(0,.005,.15,.110,"freio",.022)
    l.barra(0,-.095,.15,.060,"cristal",.022)


def escapade_redondas(l):
    for z, cor in ((.105,"ambar"),(.0,"freio"),(-.105,"cristal")):
        l.disco(0,z,.050,"grafite",.020)
        l.disco(0,z,.042,cor,.026)
def granit_vermelhas(l):
    l.barra(.020,.0,.46,.130,"freio")
    l.barra(-.215,.0,.060,.130,"cristal",.025)
    l.barra(.235,.0,.030,.130,"ambar",.025)


def granit_grade(l):
    l.barra(0,0,.50,.140,"grafite",.016)
    for i in range(6):
        l.barra(-.180+i*.072,.0,.060,.100,"freio" if i else "cristal",.024)
def marmor_fumes(l):
    l.barra(.030,.0,.440,.124,"rubi",.016)
    for z in (-.032,.032):
        l.barra(.030,z,.400,.026,"freio",.022)
    l.barra(-.230,.0,.050,.110,"cristal",.022)


def marmor_cromadas(l):
    l.barra(0,0,.546,.156,"cromo",.012)
    for i in range(5):
        l.barra(-.150+i*.095,.0,.080,.120,"freio" if i < 4 else "ambar",.022)
    l.barra(-.235,.0,.050,.120,"cristal",.022)
def basalt_cristal(l):
    l.barra(0,0,.410,.236,"cristal",.016)
    l.barra(.020,-.070,.350,.060,"freio",.022)
    l.barra(.020,.075,.350,.040,"ambar",.022)


def basalt_vermelhas(l):
    l.barra(0,0,.410,.236,"rubi",.016)
    l.barra(.020,-.060,.370,.080,"freio",.022)
    l.barra(-.130,.060,.110,.050,"cristal",.022)
    l.barra(.130,.060,.110,.050,"ambar",.022)
def rattler_faixa(l):
    l.barra(0,0,.546,.146,"cromo",.012)
    l.barra(0,0,.520,.110,"freio",.020)


def rattler_redondas(l):
    l.barra(0,0,.546,.146,"grafite",.012)
    for x in (-.13,.13):
        l.disco(x,0,.060,"cromo",.016)
        l.disco(x,0,.050,"freio",.021)
def kingsnake_verticais(l):
    l.barra(0,0,.646,.146,"cromo",.012)
    for i in range(5):
        l.barra(-.240+i*.120,0,.080,.120,"freio",.020)


def kingsnake_fume(l):
    l.barra(0,0,.646,.146,"grafite",.012)
    l.barra(0,0,.620,.120,"rubi",.016)
    l.barra(.030,0,.540,.030,"freio",.022)
def sidewinder_inteira(l):
    l.barra(0,0,.566,.146,"grafite",.012)
    l.barra(0,0,.540,.120,"rubi",.016)
    l.barra(0,.030,.520,.030,"freio",.022)
    l.barra(0,-.030,.520,.030,"freio",.022)


def sidewinder_cristal(l):
    l.barra(0,0,.566,.146,"cristal",.014)
    for x in (-.180,-.060,.060):
        l.disco(x,0,.042,"freio",.020)
    l.disco(.180,0,.042,"ambar",.020)
def torre_tres_redondas(l):
    for x in (-.125,0,.125):
        l.disco(x,0,.052,"cromo",.014)
        l.disco(x,0,.042,"freio",.019)


def torre_retangulares(l):
    l.barra(0,0,.386,.110,"cromo",.012)
    l.barra(.030,0,.300,.080,"freio",.018)
    l.barra(-.150,0,.060,.080,"cristal",.018)
def bastione_redondas(l):
    l.barra(0,0,.486,.146,"grafite",.012)
    for x in (-.120,.120):
        l.disco(x,0,.060,"cromo",.015)
        l.disco(x,0,.050,"freio",.020)


def bastione_fume(l):
    l.barra(0,0,.486,.146,"grafite",.012)
    l.barra(0,0,.460,.120,"rubi",.016)
    l.barra(.020,0,.400,.030,"freio",.022)
def rocca_redondas(l):
    l.barra(0,0,.586,.186,"grafite",.012)
    for x, acab in ((-.190,"cristal"),(0,"freio"),(.190,"freio")):
        l.disco(x,0,.072,"cromo",.015)
        l.disco(x,0,.062,acab,.020)


def rocca_faixa(l):
    l.barra(0,0,.586,.186,"grafite",.012)
    l.barra(0,0,.560,.150,"rubi",.016)
    for z in (-.040,.040):
        l.barra(.020,z,.500,.026,"freio",.022)
def jaguatirica_redondas(l):
    l.barra(0,0,.366,.126,"cromo",.012)
    for x in (-.090,.090):
        l.disco(x,0,.052,"grafite",.015)
        l.disco(x,0,.044,"freio",.020)


def jaguatirica_fume(l):
    l.barra(0,0,.366,.126,"grafite",.012)
    l.barra(.010,0,.340,.100,"rubi",.016)
    l.barra(.020,0,.300,.026,"freio",.022)
def onca_fume(l):
    l.barra(0,0,.546,.166,"grafite",.012)
    l.barra(0,0,.520,.130,"rubi",.016)
    l.barra(.020,0,.460,.030,"freio",.022)


def onca_redondas(l):
    l.barra(0,0,.546,.166,"grafite",.012)
    for x, acab in ((-.170,"cristal"),(0,"freio"),(.170,"freio")):
        l.disco(x,0,.066,"cromo",.015)
        l.disco(x,0,.056,acab,.020)
def maracaja_quadradas(l):
    l.barra(0,0,.306,.126,"grafite",.012)
    l.barra(.070,0,.140,.100,"freio",.020)
    l.barra(-.085,0,.100,.100,"cristal",.020)


def maracaja_fume(l):
    l.barra(0,0,.306,.126,"grafite",.012)
    l.barra(0,0,.280,.100,"rubi",.016)
    l.barra(.020,0,.240,.026,"freio",.022)


def huashan_redondas(l):
    for z in (.075,-.035):
        l.disco(0,z,.058,"cromo",.015)
        l.disco(0,z,.049,"freio",.022)
    l.barra(0,-.120,.150,.036,"cristal")


def huashan_fume(l):
    l.barra(0,0,.190,.280,"rubi",.016)
    l.barra(0,.050,.170,.110,"freio",.022)
    l.barra(0,-.105,.170,.040,"cristal",.020)


def kunlun_blecaute(l):
    for x in (-.035,.035):
        l.barra(x,.030,.050,.024,"freio")
    l.barra(0,-.035,.100,.020,"ambar")


def kunlun_quadradas(l):
    l.barra(-.038,0,.072,.120,"freio")
    l.barra(.040,.025,.068,.070,"ambar")
    l.barra(.040,-.040,.068,.040,"cristal")


def taishan_fume(l):
    l.barra(0,.030,.080,.400,"rubi",.016)
    l.barra(0,.080,.060,.200,"freio",.022)
    l.barra(0,-.195,.080,.060,"ambar",.020)


def taishan_blocos(l):
    for z in (.165,.060,-.045):
        l.barra(0,z,.076,.090,"cromo")
        l.barra(0,z,.064,.078,"freio",.023)
    l.barra(0,-.150,.076,.090,"cristal")


def kitsune_fume(l):
    l.barra(0,0,.360,.096,"rubi",.016)
    l.barra(.040,0,.260,.030,"freio",.022)
    l.barra(-.150,0,.050,.070,"cristal",.020)


def kitsune_blocos(l):
    for x in (-.020,.080):
        l.barra(x,0,.090,.090,"freio")
    l.barra(-.135,0,.090,.090,"cristal")
    l.barra(.160,0,.040,.090,"ambar")


def ookami_fume(l):
    l.barra(0,0,.460,.120,"rubi",.016)
    l.barra(.020,.020,.400,.036,"freio",.022)
    l.barra(-.170,-.035,.090,.030,"cristal",.020)


def ookami_redondas(l):
    for x, acab in ((-.150,"cristal"),(0,"freio"),(.150,"freio")):
        l.disco(x,0,.060,"cromo",.015)
        l.disco(x,0,.051,acab,.020)


def taka_redondas(l):
    for x, acab in ((-.140,"cristal"),(0,"freio"),(.140,"freio")):
        l.disco(x,0,.064,"cromo",.015)
        l.disco(x,0,.055,acab,.020)


def taka_fume(l):
    l.barra(0,0,.420,.140,"rubi",.016)
    l.barra(.040,.020,.320,.040,"freio",.022)
    l.barra(-.165,-.030,.070,.040,"ambar",.020)


def gerar(nome, desenho, centro, largura, altura):
    if not pedida(nome):
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materiais = {
        "grafite": material("grafite",(.021,.024,.027),.23,.37),
        "cromo": material("cromo",(.52,.55,.57),.80,.26),
        "freio": material("lente_freio",(.50,.012,.008),.15,.22,emissao=.6),
        "rubi": material("rubi",(.16,.006,.009),.23,.24),
        "ambar": material("ambar",(.69,.21,.017),.26,.25),
        "cristal": material("cristal",(.58,.65,.63),.30,.23),
    }
    for lado in (-1,1):
        lanterna = Lanterna(lado, centro, materiais)
        lanterna.barra(0,0,largura,altura,"grafite",.009)
        desenho(lanterna)
    objetos = list(bpy.context.scene.objects)
    freios = [o for o in objetos if o.active_material == materiais["freio"]]
    unir("acabamento", [o for o in objetos if o not in freios])
    unir("lanternas", freios)
    bpy.ops.export_scene.gltf(filepath=str(DESTINO/(nome+".glb")), export_format="GLB")


def mesa_quadradas(l):
    l.barra(0,0,.146,.256,"grafite",.012)
    l.barra(0,.060,.120,.110,"freio",.020)
    l.barra(0,-.068,.120,.080,"cristal",.020)


def mesa_cromadas(l):
    l.barra(0,0,.146,.256,"grafite",.012)
    for z, acab in ((.062,"freio"),(-.062,"ambar")):
        l.disco(0,z,.064,"cromo",.015)
        l.disco(0,z,.054,acab,.020)


def grillo_redondas(l):
    l.barra(0,0,.106,.186,"grafite",.012)
    for z, acab in ((.045,"ambar"),(-.045,"freio")):
        l.disco(0,z,.042,"cromo",.015)
        l.disco(0,z,.034,acab,.020)


def grillo_cromadas(l):
    l.barra(0,0,.106,.186,"cromo",.012)
    l.barra(0,.050,.080,.060,"ambar",.018)
    l.barra(0,-.030,.080,.090,"freio",.020)


def wren_duplas(l):
    l.barra(0,0,.096,.096,"grafite",.012)
    l.disco(-.010,0,.040,"cromo",.015)
    l.disco(-.010,0,.032,"freio",.020)
    l.disco(.040,-.030,.016,"ambar",.020)


def wren_fume(l):
    l.barra(0,0,.096,.096,"grafite",.012)
    l.disco(0,0,.044,"rubi",.016)
    l.disco(0,0,.026,"freio",.020)


def izoard_fume(l):
    l.barra(0,0,.376,.146,"grafite",.012)
    l.barra(-.040,0,.280,.110,"rubi",.016)
    l.barra(-.040,0,.260,.030,"freio",.022)
    l.barra(.145,0,.060,.110,"ambar",.018)


def izoard_faixa(l):
    l.barra(0,0,.376,.146,"grafite",.012)
    for z in (-.035,.035):
        l.barra(0,z,.350,.040,"freio",.020)
    l.barra(.150,0,.040,.020,"cristal",.022)


def peroba_redondas(l):
    for x, cor in ((-.110,"freio"),(0,"ambar"),(.110,"cristal")):
        l.disco(x,0,.052,"cromo",.018)
        l.disco(x,0,.044,cor,.024)


def peroba_tripla(l):
    l.barra(-.060,0,.200,.110,"freio")
    for z in (-.03,.03):
        l.barra(-.060,z,.200,.008,"rubi",.026)
    l.barra(.090,.026,.090,.050,"ambar")
    l.barra(.090,-.030,.090,.040,"cristal")


def jatoba_gradeadas(l):
    for x, cor in ((-.125,"freio"),(0,"ambar"),(.125,"cristal")):
        l.disco(x,0,.056,"cromo",.016)
        l.disco(x,0,.048,cor,.024)
    for z in (-.034,0,.034):
        l.barra(0,z,.390,.008,"grafite",.044)
    for x in (-.190,.190):
        l.barra(x,0,.012,.120,"grafite",.044)


def jatoba_blocos(l):
    for x, cor in ((-.140,"freio"),(-.046,"freio"),(.048,"ambar"),(.141,"cristal")):
        l.barra(x,0,.084,.134,cor)


def angico_redondas(l):
    l.barra(0,0,.370,.160,"cromo",.012)
    for x, cor in ((-.118,"freio"),(0,"freio"),(.118,"ambar")):
        l.disco(x,0,.056,"grafite",.020)
        l.disco(x,0,.049,cor,.026)
    l.barra(0,-.069,.150,.016,"cristal",.020)


def angico_frisos(l):
    l.barra(-.050,0,.250,.140,"freio")
    for z in (-.035,0,.035):
        l.barra(-.050,z,.256,.009,"cromo",.024)
    l.barra(.125,.036,.085,.066,"ambar")
    l.barra(.125,-.036,.085,.066,"cristal")


def coyote_redondas(l):
    for x, cor in ((-.090,"freio"),(.090,"ambar")):
        l.disco(x,0,.055,"cromo",.018)
        l.disco(x,0,.047,cor,.024)


def coyote_faixa(l):
    l.barra(0,.022,.320,.060,"freio")
    l.barra(-.080,-.040,.150,.040,"ambar")
    l.barra(.080,-.040,.150,.040,"cristal")


def grizzly_redondas(l):
    l.barra(0,0,.376,.190,"cromo",.012)
    for x, cor in ((-.118,"freio"),(0,"freio"),(.118,"ambar")):
        l.disco(x,0,.054,"grafite",.020)
        l.disco(x,0,.047,cor,.026)


def grizzly_aletas(l):
    l.barra(-.045,0,.270,.160,"freio")
    for z in (-.040,0,.040):
        l.barra(-.045,z,.280,.012,"cromo",.024)
    l.barra(.140,.042,.070,.076,"ambar")
    l.barra(.140,-.042,.070,.076,"cristal")


def amboss_blocos(l):
    for x, cor in ((-.145,"cristal"),(-.050,"freio"),(.045,"freio"),(.148,"ambar")):
        l.barra(x,.018,.088,.130,cor)
    l.barra(0,-.072,.400,.028,"rubi")


def amboss_redondas(l):
    for x, cor in ((-.150,"cristal"),(-.050,"freio"),(.050,"freio"),(.150,"ambar")):
        l.disco(x,0,.047,"cromo",.016)
        l.disco(x,0,.041,cor,.024)


def vaqueano_blocos(l):
    for z in (.120,.040):
        l.barra(0,z,.070,.070,"freio")
    l.barra(0,-.045,.070,.080,"ambar")
    l.barra(0,-.130,.070,.070,"cristal")


def vaqueano_redondas(l):
    for z, cor in ((.115,"freio"),(.015,"freio"),(-.085,"ambar")):
        l.disco(0,z,.040,"cromo",.016)
        l.disco(0,z,.034,cor,.024)
    l.barra(0,-.150,.060,.030,"cristal")


def loschtrog_blocos(l):
    for x, cor in ((-.140,"cristal"),(-.045,"freio"),(.050,"freio"),(.145,"ambar")):
        l.barra(x,0,.085,.110,cor)


def loschtrog_redondas(l):
    for x, cor in ((-.150,"cristal"),(-.050,"freio"),(.050,"freio"),(.150,"ambar")):
        l.disco(x,0,.050,"cromo",.016)
        l.disco(x,0,.044,cor,.024)


def kame_blocos(l):
    for x, cor in ((-.110,"freio"),(-.020,"freio"),(.070,"ambar")):
        l.barra(x,0,.080,.100,cor)
    l.barra(.140,0,.040,.100,"cristal")


def kame_redondas(l):
    for x, cor in ((-.100,"freio"),(0,"ambar"),(.100,"cristal")):
        l.disco(x,0,.048,"grafite",.018)
        l.disco(x,0,.040,cor,.024)


def kabuto_fileira(l):
    l.barra(0,0,.456,.196,"cromo",.012)
    for i in range(4):
        l.disco(-.165+i*.092,.030,.040,"grafite",.018)
        l.disco(-.165+i*.092,.030,.035,"freio",.025)
    l.disco(.190,.030,.030,"ambar",.022)
    l.barra(0,-.062,.400,.030,"rubi",.020)


def kabuto_blocos(l):
    for x, cor in ((-.150,"cristal"),(-.003,"freio"),(.147,"ambar")):
        l.barra(x,0,.138,.160,"cromo",.014)
        l.barra(x,0,.118,.140,cor,.022)


def alg_redondas(l):
    for x, cor in ((-.125,"freio"),(-.040,"freio"),(.045,"ambar"),(.130,"cristal")):
        l.disco(x,0,.040,"cromo",.018)
        l.disco(x,0,.033,cor,.024)


def alg_barra(l):
    l.barra(-.050,.040,.270,.080,"freio")
    l.barra(-.050,-.045,.270,.060,"rubi")
    l.barra(.140,.040,.070,.080,"ambar")
    l.barra(.140,-.045,.070,.060,"cristal")


DESTINO.mkdir(parents=True, exist_ok=True)
for nome, desenho in (("blocos",sabia_blocos),("contorno",sabia_contorno)):
    gerar("vetra_sabia_"+nome, desenho, (.61,-1.997,.675),.382,.231)
for nome, desenho in (("medalhoes",tropeiro_medalhoes),("aletas",tropeiro_aletas)):
    gerar("montana_tropeiro_"+nome, desenho, (.525,-2.307,.6725),.630,.146)
for nome, desenho in (("faixa",carcara_faixa),("grade",carcara_grade)):
    gerar("vetra_carcara_"+nome, desenho, (.58,-2.279,.67),.442,.222)
for nome, desenho in (("tres_redondas",seriema_redondas),("barra",seriema_barra)):
    gerar("vetra_seriema_"+nome, desenho, (.665,-1.990,.74),.216,.246)
for nome, desenho in (("blocos",boiadeiro_blocos),("fita",boiadeiro_fita)):
    gerar("montana_boiadeiro_"+nome, desenho, (.8075,-2.326,.785),.091,.336)
for nome, desenho in (("frisos",capataz_frisos),("blocos",capataz_blocos)):
    gerar("montana_capataz_"+nome, desenho, (.535,-2.292,.665),.636,.136)
for nome, desenho in (("redondas",arashi_redondas),("faixa",arashi_faixa)):
    gerar("kaizen_arashi_"+nome, desenho, (.52,-1.964,.62),.446,.126)
for nome, desenho in (("blocos",kumo_blocos),("redondas",kumo_redondas)):
    gerar("kaizen_kumo_"+nome, desenho, (.65,-1.678,.775),.146,.456)
for nome, desenho in (("redondas",brise_redondas),("faixas",brise_faixas)):
    gerar("lucienne_brise_"+nome, desenho, (.62,-1.826,.63),.126,.266)
for nome, desenho in (("fume",velours_fume),("frisos",velours_frisos)):
    gerar("lucienne_velours_"+nome, desenho, (.54,-2.271,.71),.566,.146)
for nome, desenho in (("fume",escapade_fume),("redondas",escapade_redondas)):
    gerar("lucienne_escapade_"+nome, desenho, (.71,-2.276,.715),.186,.336)
for nome, desenho in (("vermelhas",granit_vermelhas),("grade",granit_grade)):
    gerar("steiner_granit_"+nome, desenho, (.57,-2.246,.73),.506,.146)
for nome, desenho in (("fumes",marmor_fumes),("cromadas",marmor_cromadas)):
    gerar("steiner_marmor_"+nome, desenho, (.57,-2.306,.725),.546,.156)
for nome, desenho in (("cristal",basalt_cristal),("vermelhas",basalt_vermelhas)):
    gerar("steiner_basalt_"+nome, desenho, (.63,-2.366,.74),.426,.246)
for nome, desenho in (("faixa",rattler_faixa),("redondas",rattler_redondas)):
    gerar("halvorsen_rattler_"+nome, desenho, (.53,-2.246,.69),.546,.146)
for nome, desenho in (("verticais",kingsnake_verticais),("fume",kingsnake_fume)):
    gerar("halvorsen_kingsnake_"+nome, desenho, (.52,-2.426,.65),.646,.146)
for nome, desenho in (("inteira",sidewinder_inteira),("cristal",sidewinder_cristal)):
    gerar("halvorsen_sidewinder_"+nome, desenho, (.56,-2.326,.71),.566,.146)
for nome, desenho in (("tres_redondas",torre_tres_redondas),("retangulares",torre_retangulares)):
    gerar("castellani_torre_"+nome, desenho, (.55,-2.206,.70),.386,.126)
for nome, desenho in (("redondas",bastione_redondas),("fume",bastione_fume)):
    gerar("castellani_bastione_"+nome, desenho, (.62,-2.156,.69),.486,.146)
for nome, desenho in (("redondas",rocca_redondas),("faixa",rocca_faixa)):
    gerar("castellani_rocca_"+nome, desenho, (.59,-2.206,.67),.586,.186)
for nome, desenho in (("redondas",jaguatirica_redondas),("fume",jaguatirica_fume)):
    gerar("brava_jaguatirica_"+nome, desenho, (.56,-1.956,.62),.366,.126)
for nome, desenho in (("fume",onca_fume),("redondas",onca_redondas)):
    gerar("brava_onca_"+nome, desenho, (.57,-2.156,.68),.546,.166)
for nome, desenho in (("quadradas",maracaja_quadradas),("fume",maracaja_fume)):
    gerar("brava_maracaja_"+nome, desenho, (.51,-1.786,.56),.306,.126)
for nome, desenho in (("duplo_anel",hayate_duplo_anel),("degraus",hayate_degraus)):
    gerar("kaizen_hayate_"+nome, desenho, (.55,-1.968,.6775),.5,.186)
for nome, desenho in (("quadradas",mesa_quadradas),("cromadas",mesa_cromadas)):
    gerar("bridger_mesa_"+nome, desenho, (.69,-1.744,.865),.146,.256)
for nome, desenho in (("redondas",grillo_redondas),("cromadas",grillo_cromadas)):
    gerar("ricci_grillo_"+nome, desenho, (.47,-1.508,.55),.106,.186)
for nome, desenho in (("duplas",wren_duplas),("fume",wren_fume)):
    gerar("ashcombe_wren_"+nome, desenho, (.285,-1.524,.445),.096,.096)
for nome, desenho in (("fume",izoard_fume),("faixa",izoard_faixa)):
    gerar("vernay_izoard_"+nome, desenho, (.585,-1.812,.73),.376,.146)
def inga_redondas(l):
    l.barra(0,0,.380,.160,"cromo",.012)
    for x, cor in ((-.120,"freio"),(0,"freio"),(.120,"ambar")):
        l.disco(x,0,.056,"grafite",.020)
        l.disco(x,0,.049,cor,.026)


def inga_blocos(l):
    for x, cor in ((-.135,"freio"),(-.045,"freio"),(.045,"ambar"),(.135,"cristal")):
        l.barra(x,0,.080,.130,cor)


def raicho_blocos(l):
    for x, cor in ((-.110,"freio"),(-.020,"freio"),(.075,"ambar")):
        l.barra(x,0,.082,.112,cor)
    l.barra(.142,0,.040,.112,"cristal")


def raicho_redondas(l):
    for x, cor in ((-.105,"freio"),(0,"ambar"),(.105,"cristal")):
        l.disco(x,0,.050,"grafite",.018)
        l.disco(x,0,.042,cor,.024)


def caribou_redondas(l):
    l.barra(0,0,.400,.160,"cromo",.012)
    for x, cor in ((-.095,"freio"),(.095,"freio")):
        l.disco(x,0,.068,"grafite",.020)
        l.disco(x,0,.060,cor,.026)
    l.barra(.185,0,.020,.120,"ambar",.020)


def caribou_faixa(l):
    l.barra(-.040,0,.300,.110,"freio")
    for z in (-.030,.030):
        l.barra(-.040,z,.306,.008,"cromo",.024)
    l.barra(.150,.030,.085,.050,"ambar")
    l.barra(.150,-.030,.085,.050,"cristal")


for nome, desenho in (("redondas",peroba_redondas),("tripla",peroba_tripla)):
    gerar("imbuia_peroba_"+nome, desenho, (.85,-4.078,.79),.346,.146)
for nome, desenho in (("gradeadas",jatoba_gradeadas),("blocos",jatoba_blocos)):
    gerar("imbuia_jatoba_"+nome, desenho, (.83,-3.048,.61),.380,.160)
for nome, desenho in (("redondas",angico_redondas),("frisos",angico_frisos)):
    gerar("imbuia_angico_"+nome, desenho, (.905,-3.628,.70),.370,.160)
for nome, desenho in (("redondas",inga_redondas),("blocos",inga_blocos)):
    gerar("imbuia_inga_"+nome, desenho, (.84,-4.528,.79),.380,.160)
for nome, desenho in (("blocos",raicho_blocos),("redondas",raicho_redondas)):
    gerar("tetsuyama_raicho_"+nome, desenho, (.72,-2.266,.62),.340,.140)
for nome, desenho in (("redondas",caribou_redondas),("faixa",caribou_faixa)):
    gerar("harlan_caribou_"+nome, desenho, (.91,-6.006,.75),.400,.160)
for nome, desenho in (("redondas",coyote_redondas),("faixa",coyote_faixa)):
    gerar("harlan_coyote_"+nome, desenho, (.78,-3.128,.70),.336,.136)
for nome, desenho in (("redondas",grizzly_redondas),("aletas",grizzly_aletas)):
    gerar("harlan_grizzly_"+nome, desenho, (.88,-3.566,.86),.376,.196)
for nome, desenho in (("blocos",vaqueano_blocos),("redondas",vaqueano_redondas)):
    gerar("montana_vaqueano_"+nome, desenho, (.8075,-2.486,.775),.091,.356)
for nome, desenho in (("blocos",loschtrog_blocos),("redondas",loschtrog_redondas)):
    gerar("eisenhardt_loschtrog_"+nome, desenho, (1.00,-3.746,.965),.416,.146)
for nome, desenho in (("blocos",amboss_blocos),("redondas",amboss_redondas)):
    gerar("eisenhardt_amboss_"+nome, desenho, (.87,-2.286,.82),.436,.196)
for nome, desenho in (("blocos",kame_blocos),("redondas",kame_redondas)):
    gerar("tetsuyama_kame_"+nome, desenho, (.82,-3.726,.74),.336,.136)
for nome, desenho in (("fileira",kabuto_fileira),("blocos",kabuto_blocos)):
    gerar("tetsuyama_kabuto_"+nome, desenho, (.84,-2.226,.82),.456,.196)
for nome, desenho in (("redondas",alg_redondas),("barra",alg_barra)):
    gerar("norrvik_alg_"+nome, desenho, (.88,-3.556,.84),.376,.196)
for nome, desenho in (("redondas",huashan_redondas),("fume",huashan_fume)):
    gerar("hongxing_huashan_"+nome, desenho, (.685,-2.127,.65),.216,.306)
for nome, desenho in (("blecaute",kunlun_blecaute),("quadradas",kunlun_quadradas)):
    gerar("hongxing_kunlun_"+nome, desenho, (.74,-1.947,.65),.166,.146)
for nome, desenho in (("fume",taishan_fume),("blocos",taishan_blocos)):
    gerar("hongxing_taishan_"+nome, desenho, (.83,-2.730,.7525),.096,.471)
for nome, desenho in (("fume",kitsune_fume),("blocos",kitsune_blocos)):
    gerar("morikawa_kitsune_"+nome, desenho, (.61,-1.846,.5875),.386,.121)
for nome, desenho in (("fume",ookami_fume),("redondas",ookami_redondas)):
    gerar("morikawa_ookami_"+nome, desenho, (.58,-2.186,.67),.486,.146)
for nome, desenho in (("redondas",taka_redondas),("fume",taka_fume)):
    gerar("morikawa_taka_"+nome, desenho, (.60,-1.906,.70),.446,.166)
