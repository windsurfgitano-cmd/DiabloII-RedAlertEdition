"""Arma Missiles.txt, skills.txt y Sounds.txt del mod: Bone Spirit del Nigromante pasa a ser la nuke de RA2."""
import os, shutil

AQUI = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(AQUI, "..", "d2", "data", "global", "excel")
MOD = os.path.join(AQUI, "..", "mod", "data", "global", "excel")
os.makedirs(MOD, exist_ok=True)

# ---- ajustes del arma (cámbialos aquí y vuelve a correr armar.sh) ----
RADIO = 24          # radio de la explosión (Meteor trae 6)
RADIO_NIVEL = 1
DANO_MIN, DANO_MAX = 600, 1000      # daño de fuego base; sube 150/200 por nivel
TORMENTA = 250      # cuadros que dura la tormenta (10 s)
RADIO_TORMENTA = 9  # Blizzard trae 7
CADA_RAYO = 4       # cuadros entre rayos (RA2 usa 5)
RAYO_MIN, RAYO_MAX = 90, 220        # daño eléctrico por rayo; sube 20/45 por nivel
V3_VEL = 16         # velocidad del V3 (Fire Ball trae 20)
V3_RADIO = 6        # radio de la explosión (Fire Ball trae 4)
V3_MIN, V3_MAX = 40, 90             # daño de fuego base; sube 12/22 por nivel
CAIDA = 100         # cuadros (25 por segundo) que tarda en caer el misil


def leer(nombre):
    lineas = open(os.path.join(ORIG, nombre), encoding="latin-1", newline="").read().split("\r\n")
    if lineas[-1] == "":
        lineas.pop()
    filas = [l.split("\t") for l in lineas]
    return filas[0], filas[1:]


def escribir(nombre, cab, filas):
    with open(os.path.join(MOD, nombre), "w", encoding="latin-1", newline="") as f:
        f.write("\r\n".join("\t".join(r) for r in [cab] + filas) + "\r\n")


def fila(cab, filas, col, valor):
    i = cab.index(col)
    return next(r for r in filas if r[i] == valor)


def poner(cab, r, **kv):
    for k, v in kv.items():
        k = k.replace("__", " ")
        r[cab.index(k)] = str(v)


# ---------- Sonidos: se reemplazan los WAV de Bone Spirit (2 = lanzamiento, 3 = explosión); Sounds.txt queda intacto ----------
SONIDOS = {"lanzamiento": r"skill\necromancer\bonespirit2.wav", "explosion": r"skill\necromancer\bonespirit3.wav",
           "tormenta": r"skill\necromancer\bonewalldestroyed.wav", "rayo": r"skill\necromancer\bonespirit1.wav",
           "v3lanza": r"skill\necromancer\bonespear1.wav", "v3explota": r"skill\necromancer\bonespear2.wav",
           "tesla": r"skill\sorceress\chargedbolt1.wav"}

cab, filas = leer("Sounds.txt")
for nombre in ("necromancer_bonespirit_2", "necromancer_bonespirit_3", "necromancer_bonewall_death",
               "necromancer_bonespirit_1", "necromancer_bonespear_1", "necromancer_bonespear_2"):   # sin loop, fuerte y sin bajar con la distancia
    r = fila(cab, filas, "Sound", nombre)
    poner(cab, r, Loop=0, **{"Fade Out": 0, "Block 1": -1}, Falloff=0, Volume=255, Priority=255)
escribir("Sounds.txt", cab, filas)

# ---------- Missiles ----------
cab, filas = leer("Missiles.txt")
sig = max(int(r[1]) for r in filas if r[1].isdigit()) + 1
def clon(de, nombre, **kv):
    global sig
    r = list(fila(cab, filas, "Missile", de))
    poner(cab, r, Missile=nombre, Id=sig, **kv)
    filas.append(r); sig += 1

def reemplazar(de, sobre, **kv):
    """Copia la fila 'de' encima de la fila existente 'sobre' (mantiene su nombre e Id)."""
    r = list(fila(cab, filas, "Missile", de))
    viejo = fila(cab, filas, "Missile", sobre)
    poner(cab, r, Missile=sobre, Id=viejo[1], **kv)
    filas[filas.index(viejo)] = r

clon("meteor", "ra2nukefall", CelFile="ra2nukemissile", AnimLen=1, Range=CAIDA, CollideKill=0, LastCollide=0)
clon("meteorfire", "ra2radiacion", CelFile="PoisonSparks", AnimLen=31, SubStart=10, SubStop=19, Range=250,
     Light=6, Flicker=1, Red=64, Green=255, Blue=64, EType="pois", EMin=400, Emax=800, ELen=50,
     **{f"MinELev{i}": 40 for i in range(1, 6)}, **{f"MaxELev{i}": 80 for i in range(1, 6)},
     EDmgSymPerCalc="", ApplyMastery=0, HitShift=8, TravelSound="object_poison_loop")
# radiación visible: el impacto reparte estas "llamas" del lado del cliente (como el fuego de Meteor), pero verdes
clon("firemedium", "ra2radmedia", CelFile="PoisonSparks", AnimLen=31, SubStart=10, SubStop=19, Range=250, LevRange=0,
     Light=5, Flicker=1, Red=64, Green=255, Blue=64, EType="pois", TravelSound="")
reemplazar("meteorcenter", "bonespirit", Skill="Bone Spirit", Range=CAIDA, CltParam1=CAIDA - 1,
           CltSubMissile1="ra2nukefall", CltSubMissile2="", HitSubMissile1="ra2radiacion",
           CltHitSubMissile1="bonespiritexplode", CltHitSubMissile2="whitelightmissile",
           CltHitSubMissile3="ra2radmedia", CltHitSubMissile4="firesmall",
           cHitPar1=1, cHitPar2=20, cHitPar3=12, ProgSound="necromancer_bonespirit_3",
           Light=24, Red=255, Green=200, Blue=120)
reemplazar("meteorexplode", "bonespiritexplode", CelFile="ra2nukecloud", AnimLen=36, animrate=614, Range=60,
           Trans=0, Light=24, Red=255, Green=160, Blue=64)
# ---- Weather Control (reemplaza Bone Wall): nubes de RA2 arriba y rayos cayendo al azar, mecánica de Blizzard ----
clon("blizzardcenter", "ra2tormenta", CelFile="ra2nubes", AnimLen=59, animrate=512, LoopAnim=1, Range=TORMENTA,
     Trans=0, Light=12, Red=120, Green=140, Blue=255, TravelSound="", SubMissile1="ra2rayocae",
     CltSubMissile1="ra2rayocae", CltSubMissile2="")
clon("blizzard1", "ra2rayocae", CelFile="null", AnimLen=1, Skill="Bone Wall", TravelSound="",
     HitSound="necromancer_bonespirit_1", CltHitSubMissile1="ra2rayoanim", CltHitSubMissile2="ra2rayoexpl")
clon("blizzardexplode1", "ra2rayoanim", CelFile="ra2rayo", AnimLen=3, animrate=512, Range=6, Trans=1,
     Light=14, Red=200, Green=220, Blue=255)
clon("blizzardexplode1", "ra2rayoexpl", CelFile="ra2rayoexpl", AnimLen=31, Range=31, Trans=1)
# ---- V3 (reemplaza Bone Spear): el cohete de RA2 vuela y explota en área como Fire Ball ----
clon("explodingarrowexp", "ra2v3expl", CelFile="ra2v3expl", AnimLen=21, Range=21, TravelSound="",
     Light=18, Red=255, Green=170, Blue=70)
clon("explodingarrowexp", "ra2v3humo", CelFile="ra2v3humo", AnimLen=26, Range=26, TravelSound="", Light=0)
reemplazar("fireball", "bonespear", CelFile="ra2v3", AnimLen=1, Trans=0, NumDirections=16, Vel=V3_VEL, MaxVel=V3_VEL,
           Range=60, Skill="Bone Spear", sHitPar1=V3_RADIO, Light=6, Red=255, Green=180, Blue=90,
           TravelSound="necromancer_bonespear_1", HitSound="necromancer_bonespear_2",
           ExplosionMissile="ra2v3expl", CltHitSubMissile1="ra2v3humo")
# ---- Tesla Trooper (reemplaza al Skeleton Mage): siempre dispara electricidad ----
for k in (1, 2, 3):
    reemplazar("necromage4", f"necromage{k}")
escribir("Missiles.txt", cab, filas)

# ---------- Skills: Bone Spirit = mecánica de Meteor con datos del Nigromante ----------
cab, filas = leer("skills.txt")
met = fila(cab, filas, "skill", "Meteor")
bone = fila(cab, filas, "skill", "Bone Spirit")
QUEDAN = ["skill", "Id", "charclass", "skilldesc", "maxlvl",
          "leftskill", "mana", "lvlmana", "minmana", "manashift", "cost mult", "cost add", "InGame", "stsound",
          "ItemEffect", "ItemCastSound", "*eol"]
nuevo = list(met)
for c in QUEDAN:
    if c in cab:
        nuevo[cab.index(c)] = bone[cab.index(c)]
poner(cab, nuevo, srvmissilea="bonespirit", srvmissileb="bonespirit", srvmissilec="bonespirit",
      cltmissilea="bonespirit", reqlevel=1, reqskill1="", reqskill2="", reqskill3="", dosound="necromancer_bonespirit_2", castoverlay="", ItemCastOverlay="",
      Param1=RADIO, Param2=RADIO_NIVEL, Param8=0, EDmgSymPerCalc="", delay=25,
      EMin=DANO_MIN, EMax=DANO_MAX, **{f"EMinLev{i}": 150 for i in range(1, 6)},
      **{f"EMaxLev{i}": 200 for i in range(1, 6)})
filas[filas.index(bone)] = nuevo

# Bone Wall = mecánica de Blizzard (rayos al azar en un área) con datos del Nigromante
bliz = fila(cab, filas, "skill", "Blizzard")
pared = fila(cab, filas, "skill", "Bone Wall")
nuevo = list(bliz)
for c in QUEDAN:
    if c in cab:
        nuevo[cab.index(c)] = pared[cab.index(c)]
poner(cab, nuevo, srvmissilea="ra2tormenta", srvmissileb="ra2tormenta", srvmissilec="ra2tormenta",
      cltmissilea="ra2tormenta", reqlevel=1, reqskill1="", reqskill2="", reqskill3="", castoverlay="",
      ItemCastOverlay="", dosound="necromancer_bonewall_death", Param1=RADIO_TORMENTA, Param3=CADA_RAYO, Param8=0,
      EDmgSymPerCalc="", delay=50, EType="ltng", EMin=RAYO_MIN, EMax=RAYO_MAX, ELen=0,
      **{f"EMinLev{i}": 20 for i in range(1, 6)}, **{f"EMaxLev{i}": 45 for i in range(1, 6)})
filas[filas.index(pared)] = nuevo

lanza = fila(cab, filas, "skill", "Bone Spear")
nuevo = list(fila(cab, filas, "skill", "Fire Ball"))
for c in QUEDAN:
    if c in cab:
        nuevo[cab.index(c)] = lanza[cab.index(c)]
poner(cab, nuevo, srvmissile="bonespear", cltmissile="bonespear", reqlevel=1, reqskill1="", reqskill2="",
      reqskill3="", castoverlay="", ItemCastOverlay="", Param8=0, EDmgSymPerCalc="", HitShift=8, EType="fire",
      EMin=V3_MIN, EMax=V3_MAX, **{f"EMinLev{i}": 12 for i in range(1, 6)}, **{f"EMaxLev{i}": 22 for i in range(1, 6)})
filas[filas.index(lanza)] = nuevo
# todas las habilidades del Nigromante disponibles desde nivel 1 y sin requisitos previos
for r in filas:
    if r[cab.index("charclass")] == "nec":
        poner(cab, r, reqlevel=1, reqskill1="", reqskill2="", reqskill3="")
escribir("skills.txt", cab, filas)

# ---------- SkillDesc: la descripción muestra el daño real (líneas de Meteor/Blizzard), con ícono y nombre propios ----------
cab, filas = leer("SkillDesc.txt")
for mia, de in (("bone spirit", "meteor"), ("bone wall", "blizzard"), ("bone spear", "fire ball")):
    r = fila(cab, filas, "skilldesc", mia)
    src = fila(cab, filas, "skilldesc", de)
    i = cab.index("descdam")
    r[i:] = src[i:]
escribir("SkillDesc.txt", cab, filas)

# ---------- Monstruos: invocaciones del Nigromante con gráficos de RA2 (1 pieza TR; ver unidad.py) ----------
# (monstruo, token, modos que existen, piezas ocultas que el juego necesita)
INVOCACIONES = [
    ("necromage", "ET", {"DT", "NU", "WL", "GH", "A1", "S1", "DD"}, ("S4", "S5")),     # Tesla Trooper: tirador eléctrico
    ("necroskeleton", "ED", {"DT", "NU", "WL", "GH", "A1", "S1", "DD"}, ()),           # Terror Drone: enjambre cuerpo a cuerpo
    ("claygolem", "EB", {"DT", "NU", "WL", "A1", "S1", "DD", "SQ"}, ()),                # Brute: mole física que frena a golpes
    ("irongolem", "EP", {"DT", "NU", "WL", "A1", "S1", "DD", "SQ"}, ()),                # Apocalypse: fortaleza blindada
    ("bloodgolem", "ER", {"DT", "NU", "WL", "A1", "S1", "DD", "SQ"}, ()),               # Tanque Rinoceronte
    ("firegolem", "EK", {"DT", "NU", "WL", "A1", "S1", "DD", "SQ"}, ()),                # Tanque Tesla
]
ELEMENTO = "pos,cld,fir,lht"
cab, filas = leer("MonStats.txt")
for mon, tok, _, _ in INVOCACIONES:
    poner(cab, fila(cab, filas, "Id", mon), Code=tok)
escribir("MonStats.txt", cab, filas)
cab, filas = leer("monstats2.txt")
for mon, tok, modos, ocultas in INVOCACIONES:
    r = fila(cab, filas, "Id", mon)
    for p in ("HD", "TR", "LG", "RA", "LA", "RH", "LH", "SH", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"):
        pv = {"RA": "Rav", "LA": "Lav"}.get(p, p + "v")
        poner(cab, r, **{p: 1 if p == "TR" or p in ocultas else 0,
                         pv: "lit" if p == "TR" else (ELEMENTO if p in ocultas else "")})
    for m in ("DT", "NU", "WL", "GH", "A1", "A2", "BL", "SC", "S1", "S2", "S3", "S4", "DD", "KB", "SQ", "RN"):
        poner(cab, r, **{"m" + m: 1 if m in modos else 0, "d" + m: 8})   # nuestros COF tienen 8 direcciones
    poner(cab, r, TotalPieces=1 + len(ocultas), BaseW="hth")
    # altura de la barra de vida/nombre según el tamaño real de cada unidad
    poner(cab, r, pixHeight={"ET": 80, "ED": 50, "EB": 110, "EP": 110, "ER": 95, "EK": 95}[tok])
escribir("monstats2.txt", cab, filas)

# sonidos al lugar donde Diablo los busca
for n, ruta in SONIDOS.items():
    destino = os.path.join(AQUI, "..", "mod", "data", "global", "sfx", *ruta.split("\\"))
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    shutil.copy(os.path.join(AQUI, "..", "ra2", "snd", "pcm_" + n + ".wav"), destino)
print("tablas listas")
