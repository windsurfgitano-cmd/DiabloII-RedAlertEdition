"""Gráficos del Weather Control de RA2 para Diablo: rayo (partido en dos mitades apiladas para mantener su tamaño),
nubes de tormenta flotando arriba y la explosión del rayo. Uso: python3 tormenta.py <carpeta_vistas_previas>"""
import os, sys
import numpy as np
from PIL import Image
import shp, dc6, dcc

AQUI = os.path.dirname(os.path.abspath(__file__))
RA2 = os.path.join(AQUI, "..", "ra2")
SALIDA = os.path.join(AQUI, "..", "mod", "data", "global", "missiles")
os.makedirs(SALIDA, exist_ok=True)
pal = np.frombuffer(open(os.path.join(AQUI, "..", "d2", "data", "global", "palette", "ACT1", "pal.dat"), "rb").read(),
                    np.uint8).reshape(256, 3)[:, ::-1]
P = shp.paleta(open(os.path.join(RA2, "anim.pal"), "rb").read())
PREVIA = sys.argv[1] if len(sys.argv) > 1 else None
ALTURA_NUBES = 300      # píxeles sobre el suelo donde flotan las nubes


PU = shp.paleta(open(os.path.join(RA2, "unittem.pal"), "rb").read())     # AltPalette=yes en RA2 (nubes)


def indices(cuadros, p=None):
    p = P if p is None else p
    return [dc6.a_paleta(p[c], c != 0, pal) for c in cuadros]


def guardar(nombre, idx, ancla):
    datos = dcc.codificar(idx, ancla, pal)
    dcc.decodificar(datos)              # que se pueda leer de vuelta
    open(os.path.join(SALIDA, nombre + ".dcc"), "wb").write(datos)
    if PREVIA:
        f = idx[len(idx) // 2]
        rgb = pal[f].copy(); rgb[f == 0] = 40
        Image.fromarray(rgb).save(os.path.join(PREVIA, "d2_" + nombre + ".png"))
    print(nombre, len(idx), "cuadros", idx[0].shape[1], "x", idx[0].shape[0])


# rayo: el cuadro mide 108x370 pero el rayo ocupa la mitad de arriba (~183) y su pie es el centro: cabe entero
W, H, c = shp.leer(open(os.path.join(RA2, "wclbolt1.shp"), "rb").read())
idx = indices(c)
pie = max(np.nonzero(np.any(np.stack(idx), axis=(0, 2)))[0]) + 1     # última fila con píxeles
guardar("ra2rayo", [f[:pie] for f in idx], (W // 2, pie))
# explosión del rayo en el suelo
W, H, c = shp.leer(open(os.path.join(RA2, "explolb.shp"), "rb").read())
guardar("ra2rayoexpl", indices(c), (W // 2, H // 2))
# nubes (loop): flotan ALTURA_NUBES píxeles arriba del centro de la tormenta
W, H, c = shp.leer(open(os.path.join(RA2, "wccloud1.shp"), "rb").read())
guardar("ra2nubes", indices(c, PU), (W // 2, H // 2 + ALTURA_NUBES))
