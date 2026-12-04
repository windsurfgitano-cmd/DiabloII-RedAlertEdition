"""Saca de TUS copias de Diablo II (LoD 1.14) y Red Alert 2 / Yuri's Revenge los archivos originales que usa el mod.
Nada de esto se distribuye: cada persona lo extrae de sus propios juegos.

Uso: python3 extraer.py <carpeta de Diablo II> <carpeta de RA2/YR> [idioma=esp] [destino=..]
     (necesita smpq y ffmpeg instalados)"""
import os, sys, shutil, subprocess, tempfile
import mix, audio

D2_ARCHIVOS = [
    "data/global/excel/Sounds.txt", "data/global/excel/MonSounds.txt", "data/global/excel/monstats2.txt",
    "data/global/excel/SkillDesc.txt", "data/global/excel/skills.txt", "data/global/excel/Missiles.txt",
    "data/global/excel/MonStats.txt", "data/global/AnimData.D2", "data/global/ui/SPELLS/NeSkillicon.DC6",
    "data/global/palette/ACT1/pal.dat",
]
D2_TEXTOS = ["patchstring.tbl", "expansionstring.tbl", "string.tbl"]
RA2_ARCHIVOS = (
    "rulesmd.ini artmd.ini soundmd.ini anim.pal unittem.pal cameo.pal "
    "nkmsldn.shp nukeball.shp nukeanim.shp wclbolt1.shp wclbolt2.shp wclbolt3.shp wccloud1.shp wccloud2.shp "
    "wccloud3.shp explolb.shp explolrg.shp twlt070.shp shk.shp yurix.shp brute.shp dron.shp "
    "v3rocket.vxl v3rocket.hva mtnk.vxl mtnk.hva mtnktur.vxl mtnktur.hva mtnkbarl.vxl mtnkbarl.hva "
    "htnk.vxl htnk.hva htnktur.vxl htnktur.hva htnkbarl.vxl htnkbarl.hva ttnk.vxl ttnk.hva ttnktur.vxl ttnktur.hva"
).split()
CAMEOS = ("nukeicon bolticon v3icon psisicon gapicon psyticon ironicon zepicon caosicon diskicon "
          "teleicon gtncicon pupticon flkticon fspicon vrusicon ivanicon trkaicon nwalicon desoicon ntchicon "
          "indpicon rfixicon dronicon bruticon shkicon htnkicon mtnkicon ttnkicon yuriicon").split()
# sonidos de la nuke, el clima y el V3: (nombre final, audio de RA2, filtro de ffmpeg)
SONIDOS = [
    ("snuksire", "snuksire", None), ("snuklaun", "snuklaun", None), ("snukintr", "snukintr", None),
    ("snukexpl", "snukexpl", None), ("explosion", "snukexpl", "bass=g=5,volume=9dB,alimiter=limit=0.95"),
    ("tormenta", "sweaintr", None), ("rayo", "sweastra", None), ("tesla", "itesatta", None),
    ("v3lanza", "vv3latta", None), ("v3explota", "gexpifva", None),
]


def d2(carpeta, destino, idioma):
    mpqs = [os.path.join(carpeta, m + ".mpq") for m in ("patch_d2", "d2exp", "d2data")]
    tmp = tempfile.mkdtemp()
    pedidos = D2_ARCHIVOS + [f"data/local/lng/{idioma}/{t}" for t in D2_TEXTOS] + ["data/global/monsters/SK/COF/palshift.dat"]
    for ruta in pedidos:
        for m in mpqs:                       # el primero que lo tenga gana (como en el juego)
            r = subprocess.run(["smpq", "-x", m, ruta], cwd=tmp, capture_output=True)
            hallado = [os.path.join(dp, f) for dp, _, fs in os.walk(tmp) for f in fs]
            if r.returncode == 0 and hallado:
                if ruta.endswith("palshift.dat"):
                    final = os.path.join(destino, "ra2", "d2extra", "sk_palshift.dat")
                else:
                    final = os.path.join(destino, "d2", *ruta.split("/"))
                os.makedirs(os.path.dirname(final), exist_ok=True)
                shutil.move(hallado[0], final)
                shutil.rmtree(tmp); os.makedirs(tmp)
                print("d2 ", ruta)
                break
        else:
            sys.exit(f"no encontré {ruta} en los MPQ de Diablo II")


def ra2(carpeta, destino):
    def abrir(n):
        p = os.path.join(carpeta, n)
        return mix.Mix(open(p, "rb").read()) if os.path.exists(p) else None
    base = [m for m in map(abrir, ("ra2md.mix", "ra2.mix", "langmd.mix", "language.mix")) if m]
    out = os.path.join(destino, "ra2")
    os.makedirs(os.path.join(out, "snd"), exist_ok=True)
    for n in RA2_ARCHIVOS:
        d = mix.buscar(base, n)
        if d is None:
            sys.exit(f"no encontré {n} en los MIX de RA2")
        open(os.path.join(out, n), "wb").write(d); print("ra2", n)
    cam = [mix.Mix(d) for d in (mix.buscar(base, "cameomd.mix"), mix.buscar(base, "cameo.mix")) if d]
    for n in CAMEOS:
        nombre = n if "." in n else n + ".shp"
        d = next((c.leer(nombre) for c in cam if c.leer(nombre)), None)
        if d is None:
            sys.exit(f"no encontré el cameo {nombre}")
        open(os.path.join(out, nombre), "wb").write(d); print("ra2", nombre)
    a = mix.Mix(mix.buscar(base, "audiomd.mix"))
    idx, bag = a.leer("audio.idx"), a.leer("audio.bag")
    tmp = tempfile.mkdtemp()
    for final, origen, filtro in SONIDOS:
        crudo = os.path.join(tmp, origen + ".wav")
        open(crudo, "wb").write(audio.wav(idx, bag, origen))
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", crudo] + (["-af", filtro] if filtro else []) + \
              ["-ac", "1", "-ar", "22050", "-acodec", "pcm_s16le", os.path.join(out, "snd", "pcm_" + final + ".wav")]
        subprocess.run(cmd, check=True); print("snd", final)
    # la nuke despega con la sirena de fondo
    s = os.path.join(out, "snd")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(s, "pcm_snuksire.wav"), "-i", os.path.join(s, "pcm_snuklaun.wav"),
                    "-filter_complex", "[0]atrim=0:4.4,afade=t=out:st=3.6:d=0.8[s];[1]adelay=300[l];"
                    "[s][l]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.97",
                    "-ac", "1", "-ar", "22050", "-sample_fmt", "s16", os.path.join(s, "pcm_lanzamiento.wav")], check=True)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    idioma = sys.argv[3] if len(sys.argv) > 3 else "esp"
    destino = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    d2(sys.argv[1], destino, idioma)
    ra2(sys.argv[2], destino)
    print("listo: ahora corre herramientas/armar.sh")
