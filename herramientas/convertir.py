"""Convierte los gráficos de la nuke de RA2 a DC6 de Diablo II y deja una vista previa con la paleta de Diablo."""
import os, sys, struct
import numpy as np
from PIL import Image
import shp, dc6, dcc

AQUI = os.path.dirname(os.path.abspath(__file__))
RA2 = os.path.join(AQUI, "..", "ra2")
SALIDA = os.path.join(AQUI, "..", "mod", "data", "global", "missiles")
os.makedirs(SALIDA, exist_ok=True)
pal = np.frombuffer(open(os.path.join(AQUI, "..", "d2", "data", "global", "palette", "ACT1", "pal.dat"), "rb").read(),
                    np.uint8).reshape(256, 3)[:, ::-1]           # BGR -> RGB

TRABAJOS = [  # (shp RA2, paleta RA2, nombre DC6, ancla relativa (x, y) en el cuadro)
    ("nkmsldn", "unittem", "ra2nukemissile", (0.5, 0.95)),
    ("nukeball", "anim", "ra2nukeball", (0.5, 0.5)),
    ("nukeanim", "anim", "ra2nukecloud", (0.5, 0.5)),
]
TOPE = (232, 210)    # el efecto más grande del juego original mide ~237x210: más grande y Diablo se cae

def previa(cuadros_idx, nombre):
    H, W = cuadros_idx[0].shape
    cols = min(len(cuadros_idx), 10)
    filas = (len(cuadros_idx) + cols - 1) // cols
    hoja = np.full((filas * H, cols * W, 3), 40, np.uint8)
    for i, f in enumerate(cuadros_idx):
        rgb = pal[f].copy(); rgb[f == 0] = 40
        hoja[(i // cols) * H:(i // cols + 1) * H, (i % cols) * W:(i % cols + 1) * W] = rgb
    im = Image.fromarray(hoja)
    s = min(1.0, 1600 / im.width)
    im.resize((int(im.width * s), int(im.height * s))).save(sys.argv[1] + "/d2_" + nombre + ".png")

for fuente, p_ra2, nombre, (rx, ry) in TRABAJOS:
    W, H, cuadros = shp.leer(open(os.path.join(RA2, fuente + ".shp"), "rb").read())
    if fuente == "nukeanim":
        cuadros = cuadros[:36]       # los 3 últimos son humo gris casi invisible que se quedaba pegado
    P = shp.paleta(open(os.path.join(RA2, p_ra2 + ".pal"), "rb").read())
    # tamaño del contenido (todos los cuadros) para ver si hay que achicar
    ys, xs = np.nonzero(np.any(np.stack(cuadros), axis=0))
    cw, chh = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
    k = min(1.0, TOPE[0] / cw, TOPE[1] / chh)
    if k < 1.0:
        nW, nH = int(W * k), int(H * k)
        nuevos = []
        for c in cuadros:
            rgba = np.dstack([P[c], np.where(c != 0, 255, 0).astype(np.uint8)])
            im = Image.fromarray(rgba, "RGBA").resize((nW, nH), Image.LANCZOS)
            a = np.array(im)
            nuevos.append((a[..., :3], a[..., 3] >= 128))
        idx = [dc6.a_paleta(rgb, m, pal) for rgb, m in nuevos]
        W, H = nW, nH
        print(nombre, f"achicado al {k:.0%}")
    else:
        idx = [dc6.a_paleta(P[c], c != 0, pal) for c in cuadros]
    datos = dcc.codificar(idx, (int(W * rx), int(H * ry)), pal)
    open(os.path.join(SALIDA, nombre + ".dcc"), "wb").write(datos)
    ax, ay = int(W * rx), int(H * ry)
    completos = []
    for img, x, y in dcc.decodificar(datos)[0]:      # vista previa = lo que el juego va a leer
        full = np.zeros((H, W), np.uint8)
        t = y - img.shape[0] + 1
        if img.any():
            full[t + ay:t + ay + img.shape[0], x + ax:x + ax + img.shape[1]] = img
        completos.append(full)
    previa(completos, nombre)
    print(nombre, len(idx), "cuadros", W, "x", H)
