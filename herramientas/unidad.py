"""Unidades de RA2 -> monstruos de Diablo II de 1 pieza (TR): un DCC + un COF por modo, en 8 direcciones.
Infantería/vehículos SHP (con sus secuencias) y tanques voxel (renderizados desde 8 ángulos).
Uso: python3 unidad.py <nombre|todas> [carpeta_previas]"""
import os, sys, struct, shutil
import numpy as np
from PIL import Image
import shp, dc6, dcc, vxl

AQUI = os.path.dirname(os.path.abspath(__file__))
RA2 = os.path.join(AQUI, "..", "ra2")
pal = np.frombuffer(open(os.path.join(AQUI, "..", "d2", "data", "global", "palette", "ACT1", "pal.dat"), "rb").read(),
                    np.uint8).reshape(256, 3)[:, ::-1]
PU = shp.paleta(open(os.path.join(RA2, "unittem.pal"), "rb").read())
PA = shp.paleta(open(os.path.join(RA2, "anim.pal"), "rb").read())
# dirección de Diablo (índice del archivo) -> faceta de RA2 (0 = N, antihorario de a 45°) y rumbo en pantalla
D2_A_RA2 = [3, 1, 7, 5, 4, 2, 0, 6]          # 0 SW, 1 NW, 2 NE, 3 SE, 4 S, 5 W, 6 N, 7 E
D2_RUMBO = [135, 225, 315, 45, 90, 180, 270, 0]   # 0 = Este, 90 = Sur (para los voxel)
EVENTO_GOLPE, EVENTO_MISIL = 1, 2

# sec = (inicio, cuadros, paso_por_faceta) de RA2; paso 0 = la misma animación para todas las direcciones
UNIDADES = {
    "tesla": dict(fuente="shp", archivo="shk", token="ET", escala=2.4, modos={
        "NU": dict(sec=(0, 1, 1), vel=128),
        "WL": dict(sec=(8, 6, 6), vel=128),
        "A1": dict(sec=(164, 6, 6), vel=160, evento=(3, EVENTO_MISIL)),
        "GH": dict(sec=(0, 1, 1), repetir=4, vel=184),
        "DT": dict(sec=(134, 15, 0), vel=208),
        "DD": dict(sec=(148, 1, 0), vel=152),
        "S1": dict(aparecer=True, vel=160),
    }),
    "yuri": dict(fuente="shp", archivo="yurix", token="EY", escala=2.3, modos={
        "NU": dict(sec=(0, 1, 1), vel=128),
        "WL": dict(sec=(8, 6, 6), vel=128),
        "A1": dict(sec=(169, 6, 6), vel=160, evento=(3, EVENTO_GOLPE)),
        "GH": dict(sec=(0, 1, 1), repetir=4, vel=184),
        "DT": dict(sec=(134, 20, 0), vel=208),
        "DD": dict(sec=(153, 1, 0), vel=152),
        "S1": dict(aparecer=True, vel=160),
        "SQ": dict(aparecer=True, vel=160),
    }),
    "brute": dict(fuente="shp", archivo="brute", token="EB", escala=2.9, modos={
        "NU": dict(sec=(0, 1, 1), vel=128),
        "WL": dict(sec=(8, 6, 6), vel=128),
        "A1": dict(sec=(116, 10, 10), vel=200, evento=(6, EVENTO_GOLPE)),
        "DT": dict(sec=(86, 15, 0), vel=208),
        "DD": dict(sec=(100, 1, 0), vel=152),
        "S1": dict(aparecer=True, vel=160),
        "SQ": dict(aparecer=True, vel=160),
    }),
    "drone": dict(fuente="shp", archivo="dron", token="ED", escala=1.6, modos={
        "NU": dict(sec=(0, 1, 6), vel=128),
        "WL": dict(sec=(0, 6, 6), vel=200),
        "A1": dict(sec=(48, 4, 4), repetir=2, vel=200, evento=(2, EVENTO_GOLPE)),
        "GH": dict(sec=(0, 1, 6), repetir=4, vel=184),
        "DT": dict(sec=(0, 1, 6), explota=True, vel=256),
        "DD": dict(sec=(0, 1, 6), oscuro=0.3, vel=128),
        "S1": dict(aparecer=True, vel=160),
        "SQ": dict(aparecer=True, vel=160),
    }),
    "apoc": dict(fuente="vxl", archivo=["mtnk", "mtnktur", "mtnkbarl"], token="EP", escala=2.65, modos={
        "NU": dict(vel=128),
        "WL": dict(sacudir=[0, -1, 0, 1], vel=128),
        "A1": dict(retroceso=[0, 4, 3, 2, 1, 0], vel=160, evento=(1, EVENTO_GOLPE)),
        "DT": dict(explota=True, vel=256),
        "DD": dict(oscuro=0.35, vel=128),
        "S1": dict(aparecer=True, vel=160),
        "SQ": dict(aparecer=True, vel=160),
    }),
    "rino": dict(fuente="vxl", archivo=["htnk", "htnktur", "htnkbarl"], token="ER", escala=2.5, modos={
        "NU": dict(vel=128),
        "WL": dict(sacudir=[0, -1, 0, 1], vel=128),
        "A1": dict(retroceso=[0, 4, 3, 2, 1, 0], vel=160, evento=(1, EVENTO_GOLPE)),
        "DT": dict(explota=True, vel=256),
        "DD": dict(oscuro=0.35, vel=128),
        "S1": dict(aparecer=True, vel=160),
        "SQ": dict(aparecer=True, vel=160),
    }),
    "teslatanque": dict(fuente="vxl", archivo=["ttnk", "ttnktur"], token="EK", escala=2.4, modos={
        "NU": dict(vel=128),
        "WL": dict(sacudir=[0, -1, 0, 1], vel=128),
        "A1": dict(retroceso=[0, 4, 3, 2, 1, 0], vel=160, evento=(1, EVENTO_GOLPE)),
        "DT": dict(explota=True, vel=256),
        "DD": dict(oscuro=0.35, vel=128),
        "S1": dict(aparecer=True, vel=160),
        "SQ": dict(aparecer=True, vel=160),
    }),
}
MARGEN = 80          # espacio alrededor de la unidad para la explosión de muerte


def _rgba_shp(img, k):
    rgba = np.dstack([PU[img], np.where(img != 0, 255, 0).astype(np.uint8)])
    im = Image.fromarray(rgba, "RGBA")
    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)            # sin borronear el pixel art
    return np.array(im.resize((round(im.width * k / 2), round(im.height * k / 2)), Image.LANCZOS))


def _lienzo(rgba, ancla):
    """Agranda el cuadro con un margen fijo para que entren la explosión y los desplazamientos."""
    h, w = rgba.shape[:2]
    out = np.zeros((h + 2 * MARGEN, w + 2 * MARGEN, 4), np.uint8)
    out[MARGEN:MARGEN + h, MARGEN:MARGEN + w] = rgba
    return out, (ancla[0] + MARGEN, ancla[1] + MARGEN)


def _mover(rgba, dx, dy):
    out = np.zeros_like(rgba)
    h, w = rgba.shape[:2]
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = rgba[max(-dy, 0):h - max(dy, 0), max(-dx, 0):w - max(dx, 0)]
    return out


def _oscurecer(rgba, f):
    out = rgba.copy(); out[..., :3] = (out[..., :3] * f).astype(np.uint8); return out


EXPLOSION = None
def _explosion():
    global EXPLOSION
    if EXPLOSION is None:
        W, H, c = shp.leer(open(os.path.join(RA2, "explolrg.shp"), "rb").read())
        EXPLOSION = [np.dstack([PA[f], np.where(f != 0, 255, 0).astype(np.uint8)]) for f in c]
    return EXPLOSION


def _encima(base, capa, centro):
    """Pega 'capa' (RGBA) sobre 'base' centrada en 'centro'."""
    out = base.copy()
    h, w = capa.shape[:2]
    x0, y0 = centro[0] - w // 2, centro[1] - h // 2
    H, W = base.shape[:2]
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    c = capa[ya - y0:yb - y0, xa - x0:xb - x0]
    m = c[..., 3] > 0
    out[ya:yb, xa:xb][m] = c[m]
    return out


def _aparecer(base, n=8):
    """La unidad aparece de a poco (tramado), como teletransportada."""
    rng = np.random.default_rng(7)
    umbral = rng.random(base.shape[:2])
    out = []
    for i in range(1, n + 1):
        f = base.copy(); f[..., 3] = np.where(umbral < i / n, base[..., 3], 0); out.append(f)
    return out


def cuadros_modo(u, datos, m, d):
    """Cuadros RGBA (mismo lienzo) y ancla de un modo en una dirección."""
    k = u["escala"]
    if u["fuente"] == "vxl":
        rgb, mask, ancla = vxl.render(datos, PU, D2_RUMBO[d], k)
        base = np.dstack([rgb, np.where(mask, 255, 0).astype(np.uint8)])
    else:
        W, H, c = datos
        sec = m.get("sec") or u["modos"]["NU"]["sec"]
        ini, n, paso = sec
        f = D2_A_RA2[d]
        quieto = c[u["modos"]["NU"]["sec"][0] + 4 * u["modos"]["NU"]["sec"][2]]
        pie_y = np.nonzero(quieto.any(1))[0].max()
        ancla = (round(W / 2 * k), round((pie_y + 1) * k))
        idx = [ini + f * paso + j for j in range(n)] * m.get("repetir", 1)
        cuadros = [_rgba_shp(c[i], k) for i in idx]
        base = cuadros[0]
    base, ancla = _lienzo(base, ancla)
    if u["fuente"] == "shp" and not any(x in m for x in ("aparecer", "explota", "vacio")):
        return [_lienzo(cu, (0, 0))[0] for cu in cuadros], ancla
    centro = (ancla[0], ancla[1] - 20)
    if "sacudir" in m:
        return [_mover(base, 0, dy) for dy in m["sacudir"]], ancla
    if "retroceso" in m:
        r = np.radians(D2_RUMBO[d])
        return [_mover(base, -round(np.cos(r) * p), -round(np.sin(r) * p / 2)) for p in m["retroceso"]], ancla
    if "explota" in m:
        ex = _explosion()
        out = []
        for i, e in enumerate(ex):
            unidad = _oscurecer(base, max(0.25, 1 - i / 8)) if i < len(ex) // 2 else np.zeros_like(base)
            out.append(_encima(unidad, e, centro))
        return out, ancla
    if "oscuro" in m:
        return [_oscurecer(base, m["oscuro"])], ancla
    if "vacio" in m:
        return [np.zeros_like(base)], ancla
    if "aparecer" in m:
        return _aparecer(base), ancla
    return [base], ancla


def cof(fpd, caja, vel, eventos):
    xmin, xmax, ymin, ymax = caja
    cab = struct.pack("<BBBB", 1, fpd, 8, 20) + bytes.fromhex("009c0000") + struct.pack("<iiiii", xmin, xmax, ymin, ymax, vel)
    capa = struct.pack("<BBBBB", 1, 1, 1, 0, 0) + b"hth\0"       # pieza TR, con sombra, seleccionable
    return cab + capa + bytes(eventos) + bytes([1]) * (8 * fpd)


def armar(nombre, previa=None):
    u = UNIDADES[nombre]
    tok = u["token"]
    if u["fuente"] == "vxl":
        datos = [vxl.leer(open(os.path.join(RA2, a + ".vxl"), "rb").read())[0] for a in u["archivo"]]
    else:
        datos = shp.leer(open(os.path.join(RA2, u["archivo"] + ".shp"), "rb").read())
    base = os.path.join(AQUI, "..", "mod", "data", "global", "monsters", tok)
    for sub in ("COF", "TR"):
        os.makedirs(os.path.join(base, sub), exist_ok=True)
    # tonos de color de Diablo para el monstruo (sin este archivo el juego lo dibuja parpadeando)
    shutil.copy(os.path.join(RA2, "d2extra", "sk_palshift.dat"), os.path.join(base, "COF", "palshift.dat"))
    vistas = []
    for modo, m in u["modos"].items():
        dirs, anclas = [], []
        for d in range(8):
            fr, ancla = cuadros_modo(u, datos, m, d)
            dirs.append([dc6.a_paleta(f[..., :3], f[..., 3] >= 128, pal) for f in fr])
            anclas.append(ancla)
        n = min(len(x) for x in dirs)
        dirs = [x[:n] for x in dirs]
        datos_dcc = dcc.codificar_dirs(dirs, anclas, pal, sin_iguales=True)
        dec = dcc.decodificar(datos_dcc)
        open(os.path.join(base, "TR", f"{tok}TRLIT{modo}HTH.dcc"), "wb").write(datos_dcc)
        xs = [x for dd in dec for img, x, y in dd] + [x + img.shape[1] for dd in dec for img, x, y in dd]
        ys = [y - img.shape[0] for dd in dec for img, x, y in dd] + [y for dd in dec for img, x, y in dd]
        ev = [0] * n
        if "evento" in m:
            ev[m["evento"][0]] = m["evento"][1]
        open(os.path.join(base, "COF", f"{tok}{modo}HTH.cof"), "wb").write(
            cof(n, (min(xs), max(xs), min(ys), max(ys)), m["vel"], ev))
        ANIMDATA[f"{tok}{modo}HTH"] = (n, m["vel"], ev)
        vistas.append(pal[dirs[4][n // 2]])
        print(nombre, modo, n, "cuadros x 8 direcciones")
    if previa:
        h = max(v.shape[0] for v in vistas)
        fila = np.hstack([np.pad(v, ((h - v.shape[0], 0), (0, 6), (0, 0)), constant_values=40) for v in vistas])
        Image.fromarray(fila.astype(np.uint8)).save(os.path.join(previa, f"unidad_{nombre}.png"))


ANIMDATA = {}
def escribir_animdata():
    """AnimData.D2 dice cuántos cuadros tiene cada animación; si no coincide con el COF el juego lee basura
    (parpadeo, monstruo invisible, error 'line #1437'). Se agregan/reemplazan las de nuestras unidades."""
    d = open(os.path.join(AQUI, "..", "d2", "data", "global", "AnimData.D2"), "rb").read()
    o, cubos = 0, [[] for _ in range(256)]
    for b in range(256):
        n = struct.unpack_from("<I", d, o)[0]; o += 4
        for _ in range(n):
            cubos[b].append(d[o:o + 160]); o += 160
    for nombre, (fpd, vel, ev) in ANIMDATA.items():
        clave = nombre.upper().encode()
        b = sum(clave) & 255
        cubos[b] = [r for r in cubos[b] if r[:8].split(b"\0")[0].upper() != clave]
        cubos[b].append(clave.ljust(8, b"\0") + struct.pack("<II", fpd, vel) + bytes(ev).ljust(144, b"\0"))
    out = b"".join(struct.pack("<I", len(c)) + b"".join(c) for c in cubos)
    open(os.path.join(AQUI, "..", "mod", "data", "global", "AnimData.D2"), "wb").write(out)
    print("AnimData.D2:", len(ANIMDATA), "animaciones")


if __name__ == "__main__":
    nombres = list(UNIDADES) if sys.argv[1] == "todas" else [sys.argv[1]]
    for n in nombres:
        armar(n, sys.argv[2] if len(sys.argv) > 2 else None)
    if sys.argv[1] == "todas":
        escribir_animdata()
