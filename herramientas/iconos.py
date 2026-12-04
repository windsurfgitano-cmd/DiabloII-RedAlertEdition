"""Íconos del árbol de habilidades del Nigromante: cameos de RA2 en lugar de los de Diablo.
Cada habilidad usa 2 cuadros (IconCel = normal, IconCel+1 = apretado)."""
import os, sys
import numpy as np
from PIL import Image, ImageEnhance
import shp, dc6

AQUI = os.path.dirname(os.path.abspath(__file__))
RA2 = os.path.join(AQUI, "..", "ra2")
ORIG = os.path.join(AQUI, "..", "d2", "data", "global", "ui", "SPELLS", "NeSkillicon.DC6")
SALIDA = os.path.join(AQUI, "..", "mod", "data", "global", "ui", "SPELLS")
os.makedirs(SALIDA, exist_ok=True)
pal = np.frombuffer(open(os.path.join(AQUI, "..", "d2", "data", "global", "palette", "ACT1", "pal.dat"), "rb").read(),
                    np.uint8).reshape(256, 3)[:, ::-1]
PC = shp.paleta(open(os.path.join(RA2, "cameo.pal"), "rb").read())
# habilidad -> cameo de RA2 (el cuadro sale de la columna IconCel de SkillDesc.txt)
CAMEOS = {
    "Amplify Damage": "psisicon", "Dim Vision": "gapicon", "Weaken": "psyticon", "Iron Maiden": "ironicon",
    "Terror": "zepicon", "Confuse": "caosicon", "Life Tap": "diskicon", "Attract": "teleicon",
    "Decrepify": "gtncicon", "Lower Resist": "pupticon",
    "Teeth": "flkticon", "Bone Armor": "fspicon", "Poison Dagger": "vrusicon", "Corpse Explosion": "ivanicon",
    "Bone Wall": "bolticon", "Poison Explosion": "trkaicon", "Bone Spear": "v3icon", "Bone Prison": "nwalicon",
    "Poison Nova": "desoicon", "Bone Spirit": "nukeicon",
    "Skeleton Mastery": "ntchicon", "Raise Skeleton": "dronicon", "Clay Golem": "bruticon",
    "Golem Mastery": "indpicon", "Raise Skeletal Mage": "shkicon", "BloodGolem": "htnkicon",
    "Summon Resist": "rfixicon", "IronGolem": "mtnkicon", "FireGolem": "ttnkicon", "Revive": "yuriicon",
}
import csv
def _excel(n):
    f = list(csv.reader(open(os.path.join(AQUI, "..", "d2", "data", "global", "excel", n), encoding="latin-1"), delimiter="\t"))
    return f[0], f[1:]
_hs, _sk = _excel("skills.txt")
_hd, _de = _excel("SkillDesc.txt")
_cel = {r[0]: int(r[_hd.index("IconCel")]) for r in _de}
ICONOS = {_cel[r[_hs.index("skilldesc")]]: CAMEOS[r[0]] for r in _sk if r[0] in CAMEOS}
assert len(ICONOS) == 30, len(ICONOS)

cab, cuadros = dc6.leer(open(ORIG, "rb").read())
previa = []
for cel, cameo in ICONOS.items():
    W, H, c = shp.leer(open(os.path.join(RA2, cameo + ".shp"), "rb").read())
    rgb = Image.fromarray(PC[c[0]][:48, :60] if c[0].shape[0] >= 48 else PC[c[0]]).resize((48, 48), Image.LANCZOS)     # 60x48 -> 48x48
    for k, im in enumerate((rgb, ImageEnhance.Brightness(rgb).enhance(0.6))):   # normal y apretado
        a = np.array(im)
        cuadros[cel + k]["img"] = dc6.a_paleta(a, np.ones(a.shape[:2], bool), pal)
        previa.append(pal[cuadros[cel + k]["img"]])
open(os.path.join(SALIDA, "NeSkillicon.DC6"), "wb").write(dc6.escribir_tal_cual(cab, cuadros))
if len(sys.argv) > 1:
    Image.fromarray(np.hstack(previa)).resize((48 * len(previa) * 3, 144), Image.NEAREST).save(
        os.path.join(sys.argv[1], "iconos.png"))
print("íconos listos")
