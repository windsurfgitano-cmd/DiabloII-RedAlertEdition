"""Sonidos de RA2 para las invocaciones (voz al aparecer, disparo, muerte) y para las habilidades del Nigromante.
Saca los audios de audiomd.mix, los pasa a PCM 22 kHz mono (lo que lee Diablo) y agrega filas a Sounds.txt y
MonSounds.txt del mod. Corre después de tablas.py (que deja Sounds.txt y MonStats.txt en mod/)."""
import os, subprocess, tempfile
import mix, audio

AQUI = os.path.dirname(os.path.abspath(__file__))
J = os.path.join(os.environ.get("RA2_DIR", os.path.expanduser("~/Juegos/ra2/yr-cncnet")), "")   # carpeta de RA2/YR
ORIG = os.path.join(AQUI, "..", "d2", "data", "global", "excel")
MOD = os.path.join(AQUI, "..", "mod", "data", "global", "excel")
SFX = os.path.join(AQUI, "..", "mod", "data", "global", "sfx", "ra2")

# grupos de sonido: nombre -> (volumen, [archivos de RA2]); si hay varios, el juego elige uno al azar
GRUPOS = {
    "ra2_tesla_hola": (230, ["itessea", "itessec", "itessed", "itessee"]),
    "ra2_tesla_grito": (200, ["itesata", "itesatb", "itesatc", "itesatd", "itesate"]),
    "ra2_tesla_tiro": (220, ["itesatta"]),
    "ra2_tesla_muere": (220, ["itesdia", "itesdib", "itesdic", "itesdid"]),
    "ra2_dron_hola": (220, ["vtersela", "vterselb"]),
    "ra2_dron_tiro": (200, ["vteratta"]),
    "ra2_dron_muere": (220, ["vterdiea", "vterdieb"]),
    "ra2_brute_hola": (240, ["ibrusea", "ibruseb", "ibrusec", "ibrused", "ibrusee"]),
    "ra2_brute_grito": (220, ["ibruata", "ibruatb", "ibruatc", "ibruatd", "ibruate"]),
    "ra2_brute_golpe": (230, ["ibruatta", "ibruattb", "ibruattc", "ibruattd", "ibruatte", "ibruattf"]),
    "ra2_brute_muere": (230, ["ibrudia", "ibrudib", "ibrudic", "ibrudid", "ibrudie"]),
    "ra2_apoc_hola": (240, ["vaposea", "vaposeb", "vaposec", "vaposed", "vaposee"]),
    "ra2_apoc_grito": (220, ["vapoata", "vapoatb", "vapoatc", "vapoatd", "vapoate", "vapoatf"]),
    "ra2_apoc_tiro": (255, ["vapoat1a"]),
    "ra2_tanque_muere": (240, ["vgendiea", "vgendieb", "vgendiec", "vgendied", "vgendiee", "vgendief"]),
    "ra2_rino_hola": (230, ["vgrssea", "vgrsseb", "vgrssec"]),
    "ra2_rino_tiro": (240, ["vrhiatta", "vrhiattb", "vrhiattc", "vrhiattd"]),
    "ra2_ttank_hola": (230, ["vtessea", "vtesseb", "vtessec", "vtessed", "vtessee"]),
    "ra2_ttank_tiro": (230, ["vtesatta", "vtesattb"]),
    # habilidades
    "ra2_sensor": (230, ["bpsydet"]),
    "ra2_pulso": (220, ["gpsyampa", "gpsyampb", "gpsyampc"]),
    "ra2_cortina": (240, ["siroon"]),
    "ra2_kirov": (255, ["vkirsea", "vkirseb", "vkirsec", "vkirsed"]),
    "ra2_caos": (230, ["vchaatta"]),
    "ra2_disco": (230, ["vfloatta"]),
    "ra2_magnetron": (230, ["vmagatta"]),
    "ra2_mutador": (240, ["sgenon"]),
    "ra2_dominador": (255, ["spsydom"]),
    "ra2_flak": (220, ["vflaat1a", "vflaat1b"]),
    "ra2_escudo": (230, ["sforceon"]),
    "ra2_virus": (220, ["iviratta"]),
    "ra2_ivan": (230, ["icrasea", "icraseb", "icrasec", "icrased", "icrasee", "icrasef"]),
    "ra2_desolador": (240, ["idesat1a"]),
}
# MonSounds: Id nuevo -> (monstruo de MonStats, columnas)
MONSONIDOS = {
    "ra2tesla": ("necromage", dict(Skill1="ra2_tesla_hola", Attack1="ra2_tesla_grito", Att1Prb=25,
                                   Weapon1="ra2_tesla_tiro", Wea1Vol=255, Weapon2="ra2_tesla_tiro", Wea2Vol=255,
                                   DeathSound="ra2_tesla_muere")),
    "ra2dron": ("necroskeleton", dict(Skill1="ra2_dron_hola", Weapon1="ra2_dron_tiro", Wea1Vol=255, Wea1Del=4,
                                      Weapon2="ra2_dron_tiro", Wea2Vol=255, DeathSound="ra2_dron_muere")),
    "ra2brute": ("claygolem", dict(Skill1="ra2_brute_hola", Attack1="ra2_brute_grito", Att1Prb=30,
                                   Attack2="ra2_brute_grito", Att2Prb=30, Weapon1="ra2_brute_golpe", Wea1Vol=255,
                                   Wea1Del=6, DeathSound="ra2_brute_muere")),
    "ra2apoc": ("irongolem", dict(Skill1="ra2_apoc_hola", Attack1="ra2_apoc_grito", Att1Prb=20,
                                  Weapon1="ra2_apoc_tiro", Wea1Vol=255, Wea1Del=1, DeathSound="ra2_tanque_muere")),
    "ra2rino": ("bloodgolem", dict(Skill1="ra2_rino_hola", Weapon1="ra2_rino_tiro", Wea1Vol=255, Wea1Del=1,
                                   DeathSound="ra2_tanque_muere")),
    "ra2ttank": ("firegolem", dict(Skill1="ra2_ttank_hola", Weapon1="ra2_ttank_tiro", Wea1Vol=255, Wea1Del=1,
                                   DeathSound="ra2_tanque_muere")),
}
# sonido al lanzar cada habilidad (columna stsound de skills.txt)
HABILIDADES = {
    "Amplify Damage": "ra2_sensor", "Weaken": "ra2_pulso", "Iron Maiden": "ra2_cortina", "Terror": "ra2_kirov",
    "Confuse": "ra2_caos", "Life Tap": "ra2_disco", "Attract": "ra2_magnetron", "Decrepify": "ra2_mutador",
    "Lower Resist": "ra2_dominador", "Teeth": "ra2_flak", "Bone Armor": "ra2_escudo", "Poison Dagger": "ra2_virus",
    "Corpse Explosion": "ra2_ivan", "Poison Nova": "ra2_desolador",
}


def leer(ruta):
    lineas = open(ruta, encoding="latin-1", newline="").read().split("\r\n")
    if lineas[-1] == "":
        lineas.pop()
    f = [l.split("\t") for l in lineas]
    return f[0], f[1:]


def escribir(ruta, cab, filas):
    with open(ruta, "w", encoding="latin-1", newline="") as f:
        f.write("\r\n".join("\t".join(r) for r in [cab] + filas) + "\r\n")


def main():
    ms = [mix.Mix(open(J + x, "rb").read()) for x in ("ra2md.mix", "ra2.mix", "langmd.mix", "language.mix")]
    m = mix.Mix(mix.buscar(ms, "audiomd.mix"))
    idx, bag = m.leer("audio.idx"), m.leer("audio.bag")
    os.makedirs(SFX, exist_ok=True)
    tmp = tempfile.mkdtemp()
    for _, (_, archivos) in GRUPOS.items():
        for a in archivos:
            destino = os.path.join(SFX, a + ".wav")
            if os.path.exists(destino):
                continue
            crudo = os.path.join(tmp, a + ".wav")
            open(crudo, "wb").write(audio.wav(idx, bag, a))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", crudo, "-ac", "1", "-ar", "22050",
                            "-acodec", "pcm_s16le", destino], check=True)
    # Sounds.txt: filas nuevas al final (la primera de cada grupo dice cuántas variantes le siguen)
    ruta = os.path.join(MOD, "Sounds.txt")
    cab, filas = leer(ruta)
    plantilla = next(r for r in filas if r[0] == "golemclay_spawn")
    filas = [r for r in filas if not r[0].startswith("ra2_")]
    n = int(filas[-1][1]) + 1
    for nombre, (vol, archivos) in GRUPOS.items():
        for i, a in enumerate(archivos):
            r = list(plantilla)
            r[0] = nombre if i == 0 else f"{nombre}_{i + 1}"
            r[1] = str(n); n += 1
            r[2] = "ra2\\" + a + ".wav"
            r[cab.index("Volume")] = str(vol)
            r[cab.index("Group Size")] = str(len(archivos)) if i == 0 and len(archivos) > 1 else "0"
            filas.append(r)
    escribir(ruta, cab, filas)
    # MonSounds.txt
    cab, filas = leer(os.path.join(ORIG, "MonSounds.txt"))
    for id_, (mon, cols) in MONSONIDOS.items():
        base = next(r for r in filas if r[0] == mon)
        r = list(base); r[0] = id_
        for k, v in cols.items():
            r[cab.index(k)] = str(v)
        filas.append(r)
    escribir(os.path.join(MOD, "MonSounds.txt"), cab, filas)
    # MonStats.txt: cada invocación usa su fila nueva
    ruta = os.path.join(MOD, "MonStats.txt")
    cab, filas = leer(ruta)
    for id_, (mon, _) in MONSONIDOS.items():
        r = next(x for x in filas if x[0] == mon)
        r[cab.index("MonSound")] = id_
        r[cab.index("UMonSound")] = id_
    escribir(ruta, cab, filas)
    # skills.txt: sonido al lanzar
    ruta = os.path.join(MOD, "skills.txt")
    cab, filas = leer(ruta)
    for r in filas:
        if r[0] in HABILIDADES:
            r[cab.index("stsound")] = HABILIDADES[r[0]]
    escribir(ruta, cab, filas)
    print("sonidos:", sum(len(a) for _, a in GRUPOS.values()), "audios de RA2")


if __name__ == "__main__":
    main()
