"""Gera quatro faces de roda em GLB. A face externa aponta para +X."""
from math import cos, sin, tau
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # comum.py
from comum import Malha, RAIZ, cilindro, material, solido_extrudado, unir

DESTINO = Path(RAIZ) / "assets/modelos/personalizacao/aros"


def anel(nome, perfil, acabamento, lados=40):
    malha = Malha(nome)
    for i in range(lados):
        a, b = tau * i / lados, tau * (i + 1) / lados
        for (x, r), (xx, rr) in zip(perfil, perfil[1:]):
            malha.face([(x, r*cos(a), r*sin(a)), (x, r*cos(b), r*sin(b)),
                        (xx, rr*cos(b), rr*sin(b)), (xx, rr*cos(a), rr*sin(a))], acabamento)
    return malha.objeto()


def raio(perfil, angulo, acabamento):
    pontos = [(r*cos(angulo)-t*sin(angulo), r*sin(angulo)+t*cos(angulo)) for r,t in perfil]
    return solido_extrudado("raio", pontos, 0.010, 0.022, acabamento, 0.003, segmentos=1)


def construir(nome, cor, quantidade, perfis):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    liga = material("liga", cor, 0.67, 0.31)
    prata = material("borda_usinada", (0.59, 0.64, 0.69), 0.8, 0.25)
    escuro = material("fundo_rebaixado", (0.022, 0.026, 0.03), 0.22, 0.59)
    borracha = material("flanco", (0.016, 0.017, 0.018), 0.0, 0.85)
    # Mascara a face texturizada de fábrica, preservando a banda de rodagem.
    cilindro("flanco", (0, 0, 0), 0.32, 0.002, "X", borracha, 18)
    cilindro("fundo", (0.003, 0, 0), 0.216, 0.004, "X", escuro, 40)
    anel("borda", [(0.001,0.216), (0.022,0.215), (0.025,0.211),
                   (0.025,0.201), (0.020,0.198), (0.005,0.189)], prata)
    for i in range(quantidade):
        for perfil in perfis:
            raio(perfil, tau*i/quantidade, liga)
    cilindro("cubo", (0.018,0,0), 0.052, 0.021, "X", liga, 24)
    cilindro("tampa", (0.030,0,0), 0.022, 0.006, "X", prata, 16)
    for i in range(5):
        a = tau*i/5
        cilindro("parafuso", (0.031,0.037*cos(a),0.037*sin(a)), 0.006, 0.006, "X", escuro, 6)
    unir(nome, list(bpy.context.scene.objects))
    bpy.ops.export_scene.gltf(filepath=str(DESTINO / (nome+".glb")), export_format="GLB")


DESTINO.mkdir(parents=True, exist_ok=True)
construir("estrela_cinco", (0.44,0.49,0.56), 5, [
    [(0.034,-0.022),(0.108,-0.029),(0.201,-0.014),(0.205,0.012),(0.09,0.026),(0.034,0.018)]])
construir("colmeia_bronze", (0.46,0.22,0.066), 10, [
    [(0.039,-0.007),(0.122,-0.009),(0.197,0.051),(0.193,0.064),(0.11,0.011),(0.039,0.007)],
    [(0.11,-0.005),(0.193,-0.064),(0.197,-0.051),(0.122,0.009)]])
construir("turbina_grafite", (0.17,0.20,0.23), 9, [
    [(0.041,-0.012),(0.104,-0.037),(0.192,-0.056),(0.202,-0.020),(0.155,-0.005),(0.078,0.009),(0.041,0.012)]])
construir("rali_branco", (0.82,0.83,0.80), 6, [
    [(0.032,-0.019),(0.085,-0.026),(0.194,-0.053),(0.202,-0.022),(0.105,-0.005),(0.066,0.009),(0.032,0.009)],
    [(0.032,0.019),(0.085,0.026),(0.194,0.053),(0.202,0.022),(0.105,0.005),(0.066,-0.009),(0.032,-0.009)]])
