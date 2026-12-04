"""V3 de RA2 (voxel) -> misil de Diablo en 16 direcciones + sus explosiones. Uso: python3 v3.py [carpeta_previas]"""
import os, sys
import numpy as np
from PIL import Image
import shp, dc6, dcc, vxl

AQUI = os.path.dirname(os.path.abspath(__file__))
RA2 = os.path.join(AQUI, "..", "ra2")
SALIDA = os.path.join(AQUI, "..", "mod", "data", "global", "missiles")
os.makedirs(SALIDA, exist_ok=True)
pal = np.frombuffer(open(os.path.join(AQUI, "..", "d2", "data", "global", "palette", "ACT1", "pal.dat"), "rb").read(),
                    np.uint8).reshape(256, 3)[:, ::-1]
PU = shp.paleta(open(os.path.join(RA2, "unittem.pal"), "rb").read())
PA = shp.paleta(open(os.path.join(RA2, "anim.pal"), "rb").read())
PREVIA = sys.argv[1] if len(sys.argv) > 1 else None
# orden de las 16 direcciones de Diablo: índice del archivo para cada paso de 22,5° en sentido horario desde el Sur
ORDEN16 = [4, 8, 0, 9, 5, 10, 1, 11, 6, 12, 2, 13, 7, 14, 3, 15]
ALTURA = 40          # píxeles sobre el suelo a los que vuela (Bone Spear usa ~40)
ESCALA = 1.4         # píxeles por voxel

sec = vxl.leer(open(os.path.join(RA2, "v3rocket.vxl"), "rb").read())[0]
dirs, anclas = [None] * 16, [None] * 16
vistas = []
for paso, idx_archivo in enumerate(ORDEN16):
    rumbo = 90 + 22.5 * paso                  # 90 = Sur, sentido horario
    rgb, m, (ax, ay) = vxl.render(sec, PU, rumbo, ESCALA)
    dirs[idx_archivo] = [dc6.a_paleta(rgb, m, pal)]
    anclas[idx_archivo] = (ax, ay + ALTURA)
    vistas.append(np.where(m[..., None], rgb, 40).astype(np.uint8))
datos = dcc.codificar_dirs(dirs, anclas, pal)
assert len(dcc.decodificar(datos)) == 16
open(os.path.join(SALIDA, "ra2v3.dcc"), "wb").write(datos)
print("ra2v3 16 direcciones")


def explosion(fuente, nombre):
    W, H, c = shp.leer(open(os.path.join(RA2, fuente + ".shp"), "rb").read())
    idx = [dc6.a_paleta(PA[f], f != 0, pal) for f in c]
    open(os.path.join(SALIDA, nombre + ".dcc"), "wb").write(dcc.codificar(idx, (W // 2, H // 2), pal))
    print(nombre, len(idx), "cuadros", W, "x", H)

explosion("explolrg", "ra2v3expl")
explosion("twlt070", "ra2v3humo")
if PREVIA:
    W = sum(v.shape[1] + 6 for v in vistas); H = max(v.shape[0] for v in vistas)
    hoja = Image.new("RGB", (W, H), (40, 40, 40)); x = 0
    for v in vistas:
        hoja.paste(Image.fromarray(v), (x, 0)); x += v.shape[1] + 6
    hoja.save(os.path.join(PREVIA, "d2_ra2v3.png"))
