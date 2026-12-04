"""DCC de Diablo II: decodificador (para verificar) y codificador (celdas 4x4, hasta 4 colores por celda)."""
import struct
import numpy as np
import dc6

TABLA_BITS = [0, 1, 2, 4, 6, 8, 10, 12, 14, 16, 20, 24, 26, 28, 30, 32]


class Lector:
    def __init__(self, datos, pos=0, fin=None):
        self.d, self.p = datos, pos
        self.fin = fin

    def bits(self, n, signo=False):
        v = 0
        for i in range(n):
            b = (self.d[self.p >> 3] >> (self.p & 7)) & 1
            v |= b << i
            self.p += 1
        if signo and n and v & (1 << (n - 1)):
            v -= 1 << n
        return v


class Escritor:
    def __init__(self):
        self.b = []

    def bits(self, v, n):
        for i in range(n):
            self.b.append((v >> i) & 1)

    def bytes_(self):
        out = bytearray((len(self.b) + 7) // 8)
        for i, x in enumerate(self.b):
            if x:
                out[i >> 3] |= 1 << (i & 7)
        return bytes(out)


def _celdas_cuadro(fx, fy, w, h, dx, dy):
    """Partición en celdas de un cuadro (idéntica a la del juego). Devuelve (anchos, altos, origen_celda_x, origen_celda_y)."""
    def part(tam, desp):
        primero = 4 - (desp % 4)
        if tam - primero <= 1:
            return [tam]
        t = tam - primero - 1
        n = 2 + t // 4 - (1 if t % 4 == 0 else 0)
        return [primero] + [4] * (n - 2) + [tam - primero - 4 * (n - 2)]
    return part(w, fx - dx), part(h, fy - dy), (fx - dx) // 4, (fy - dy) // 4


def decodificar(datos):
    firma, ver, ndir, fpd = struct.unpack_from("<BBBI", datos, 0)
    assert firma == 0x74
    offs = struct.unpack_from(f"<{ndir}I", datos, 15)
    dirs = []
    for d in range(ndir):
        L = Lector(datos, offs[d] * 8)
        L.bits(32)
        flags = L.bits(2)
        anchos = [TABLA_BITS[L.bits(4)] for _ in range(7)]
        cuadros = []
        for _ in range(fpd):
            v0 = L.bits(anchos[0]); w = L.bits(anchos[1]); h = L.bits(anchos[2])
            x = L.bits(anchos[3], True); y = L.bits(anchos[4], True)
            opt = L.bits(anchos[5]); cod = L.bits(anchos[6]); abajo = L.bits(1)
            cuadros.append(dict(w=w, h=h, x=x, y=y, opt=opt, abajo=abajo))
        if any(c["opt"] for c in cuadros):
            L.p = (L.p + 7) & ~7
            L.p += 8 * sum(c["opt"] for c in cuadros)
        eq = L.bits(20) if flags & 2 else 0
        pm = L.bits(20)
        et = rp = 0
        if flags & 1:
            et = L.bits(20); rp = L.bits(20)
        pal = [i for i in range(256) if L.bits(1)]
        sEq = Lector(datos, L.p); L.p += eq
        sPm = Lector(datos, L.p); L.p += pm
        sEt = Lector(datos, L.p); L.p += et
        sRp = Lector(datos, L.p); L.p += rp
        sPc = Lector(datos, L.p)
        for c in cuadros:
            c["l"] = c["x"]; c["t"] = c["y"] - c["h"] + 1 if not c["abajo"] else c["y"]
        dl = min(c["l"] for c in cuadros); dt = min(c["t"] for c in cuadros)
        dr = max(c["l"] + c["w"] for c in cuadros); db = max(c["t"] + c["h"] for c in cuadros)
        DW, DH = dr - dl, db - dt
        ncx, ncy = 1 + (DW - 1) // 4, 1 + (DH - 1) // 4
        buf_celdas = [None] * (ncx * ncy)
        entradas = []
        for fi, c in enumerate(cuadros):
            cw, ch, ox, oy = _celdas_cuadro(c["l"], c["t"], c["w"], c["h"], dl, dt)
            c["cw"], c["ch"], c["ox"], c["oy"] = cw, ch, ox, oy
            for cy in range(len(ch)):
                for cx in range(len(cw)):
                    k = ox + cx + (oy + cy) * ncx
                    if buf_celdas[k] is not None:
                        if eq and sEq.bits(1):
                            continue
                        mask = sPm.bits(4)
                    else:
                        mask = 0xF
                    pila = [0, 0, 0, 0]; ult = 0; n = 0
                    nb = bin(mask).count("1")
                    tipo = sEt.bits(1) if (nb and et) else 0
                    for i in range(nb):
                        if tipo:
                            pila[i] = sRp.bits(8)
                        else:
                            pila[i] = ult
                            dsp = sPc.bits(4); pila[i] += dsp
                            while dsp == 15:
                                dsp = sPc.bits(4); pila[i] += dsp
                        if pila[i] == ult:
                            pila[i] = 0
                            break
                        ult = pila[i]; n += 1
                    viejo = buf_celdas[k]
                    nuevo = [0, 0, 0, 0]; j = n - 1
                    for i in range(4):
                        if mask & (1 << i):
                            nuevo[i] = pila[j] if j >= 0 else 0
                            j -= 1
                        else:
                            nuevo[i] = viejo[i]
                    buf_celdas[k] = nuevo
                    entradas.append((fi, cx + cy * len(cw), nuevo))
        lienzo = np.zeros((DH, DW), np.uint8)
        ultimo = {}
        ei = 0
        imagenes = []
        for fi, c in enumerate(cuadros):
            cw, ch, ox, oy = c["cw"], c["ch"], c["ox"], c["oy"]
            py = c["t"] - dt
            for cy, hh in enumerate(ch):
                px = c["l"] - dl
                for cx, ww in enumerate(cw):
                    k = ox + cx + (oy + cy) * ncx
                    if ei >= len(entradas) or entradas[ei][0] != fi or entradas[ei][1] != cx + cy * len(cw):
                        lw, lh, lx, ly = ultimo.get(k, (-1, -1, 0, 0))
                        if (ww, hh) != (lw, lh):
                            lienzo[py:py + hh, px:px + ww] = 0
                        else:
                            lienzo[py:py + hh, px:px + ww] = lienzo[ly:ly + hh, lx:lx + ww].copy()
                    else:
                        v = [pal[x] if x < len(pal) else 0 for x in entradas[ei][2]]
                        if v[0] == v[1]:
                            lienzo[py:py + hh, px:px + ww] = v[0]
                        else:
                            nb = 1 if v[1] == v[2] else 2
                            for yy in range(hh):
                                for xx in range(ww):
                                    lienzo[py + yy, px + xx] = v[sPc.bits(nb)]
                        ei += 1
                    ultimo[k] = (ww, hh, px, py)
                    px += ww
                py += hh
            img = lienzo[c["t"] - dt:c["t"] - dt + c["h"], c["l"] - dl:c["l"] - dl + c["w"]].copy()
            imagenes.append((img, c["x"], c["y"]))
        dirs.append(imagenes)
    return dirs


def _indice_bits(n):
    for i, b in enumerate(TABLA_BITS):
        if n <= b:
            return i
    raise ValueError(n)


def _bits_para(v, signo=False):
    n = 1 if signo else 0
    if signo:
        while not (-(1 << (n - 1)) <= v < (1 << (n - 1))):
            n += 1
        return n
    while v >> n:
        n += 1
    return n


def codificar(cuadros, ancla, pal_rgb, partes=False, sin_iguales=False):
    """cuadros: arrays HxW de índices de paleta (0 = transparente). 1 dirección.
    Cada cuadro se recorta a su contenido (como los DCC de Blizzard) y se simula el decodificador del juego
    para usar 'celda igual' y calcular el tamaño exacto que el juego reserva por cuadro."""
    ax, ay = ancla
    rgb = pal_rgb.astype(int)
    fr = []
    for img in cuadros:
        ys, xs = np.nonzero(img)
        if len(xs) == 0:
            fr.append(dict(l=0, t=0, img=np.zeros((1, 1), np.uint8)))
        else:
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            fr.append(dict(l=int(x0 - ax), t=int(y0 - ay), img=img[y0:y1, x0:x1]))
    for f in fr:
        f["h"], f["w"] = f["img"].shape
        f["X"], f["Y"] = f["l"], f["t"] + f["h"] - 1
    dl = min(f["l"] for f in fr); dt = min(f["t"] for f in fr)
    DW = max(f["l"] + f["w"] for f in fr) - dl; DH = max(f["t"] + f["h"] for f in fr) - dt
    ncx, ncy = 1 + (DW - 1) // 4, 1 + (DH - 1) // 4
    usados = sorted(set(int(x) for f in fr for x in np.unique(f["img"])) | {0})
    codigo = {p: i for i, p in enumerate(usados)}
    eq, pm, pc1, pc2 = Escritor(), Escritor(), Escritor(), Escritor()
    buf = [None] * (ncx * ncy)
    lienzo = np.zeros((DH, DW), np.uint8)
    ultimo = {}
    codificados = []
    for f in fr:
        cw, ch, ox, oy = _celdas_cuadro(f["l"], f["t"], f["w"], f["h"], dl, dt)
        py = f["t"] - dt
        ry = 0
        for cy, hh in enumerate(ch):
            px = f["l"] - dl
            rx = 0
            for cx, ww in enumerate(cw):
                k = ox + cx + (oy + cy) * ncx
                celda = f["img"][ry:ry + hh, rx:rx + ww].copy()
                colores, cuenta = np.unique(celda[celda != 0], return_counts=True)
                maxc = 3 if (celda == 0).any() else 4
                if len(colores) > maxc:
                    elegidos = colores[np.argsort(-cuenta)[:maxc]]
                    for c in colores:
                        if c not in elegidos:
                            d = ((rgb[elegidos] - rgb[c]) ** 2).sum(1)
                            celda[celda == c] = elegidos[d.argmin()]
                    colores = np.array(sorted(elegidos))
                hecho = False
                if buf[k] is not None and sin_iguales:
                    pm.bits(0xF, 4)            # sin "celda igual": cada celda se vuelve a describir entera
                elif buf[k] is not None:
                    lw, lh, lx, ly = ultimo.get(k, (-1, -1, 0, 0))
                    cand = np.zeros((hh, ww), np.uint8) if (ww, hh) != (lw, lh) else lienzo[ly:ly + hh, lx:lx + ww].copy()
                    if np.array_equal(cand, celda):
                        eq.bits(1, 1)
                        lienzo[py:py + hh, px:px + ww] = cand
                        hecho = True
                    else:
                        eq.bits(0, 1)
                        pm.bits(0xF, 4)
                if not hecho:
                    cods = sorted(codigo[int(c)] for c in colores)
                    ult = 0
                    for c in cods:
                        d = c - ult
                        while d >= 15:
                            pc1.bits(15, 4); d -= 15
                        pc1.bits(d, 4)
                        ult = c
                    if len(cods) < 4:
                        pc1.bits(0, 4)
                    v = list(reversed(cods)) + [0] * (4 - len(cods))
                    buf[k] = v
                    if v[0] != v[1]:
                        nb = 1 if v[1] == v[2] else 2
                        pos = {x: i for i, x in reversed(list(enumerate(v)))}
                        for yy in range(hh):
                            for xx in range(ww):
                                pc2.bits(pos[codigo[int(celda[yy, xx])]], nb)
                    lienzo[py:py + hh, px:px + ww] = celda
                ultimo[k] = (ww, hh, px, py)
                px += ww; rx += ww
            py += hh; ry += hh
        final = lienzo[f["t"] - dt:f["t"] - dt + f["h"], f["l"] - dl:f["l"] - dl + f["w"]]
        codificados.append(len(dc6._codificar(final)))
    for n, st in (("igual", eq), ("mascara", pm)):
        assert len(st.b) < 1 << 20, f"flujo {n} demasiado grande"
    tam_salida = sum(codificados) + 35 * len(fr)
    E = Escritor()
    E.bits(tam_salida, 32)
    hay_eq = len(eq.b) > 0
    E.bits(2 if hay_eq else 0, 2)
    idx = [0, _indice_bits(_bits_para(max(f["w"] for f in fr))), _indice_bits(_bits_para(max(f["h"] for f in fr))),
           _indice_bits(max(_bits_para(min(f["X"] for f in fr), True), _bits_para(max(f["X"] for f in fr), True))),
           _indice_bits(max(_bits_para(min(f["Y"] for f in fr), True), _bits_para(max(f["Y"] for f in fr), True))),
           0, _indice_bits(_bits_para(max(codificados)))]
    for i in idx:
        E.bits(i, 4)
    for f, cb in zip(fr, codificados):
        for v, i in zip([0, f["w"], f["h"], f["X"], f["Y"], 0, cb], idx):
            E.bits(v & ((1 << TABLA_BITS[i]) - 1) if TABLA_BITS[i] else 0, TABLA_BITS[i])
        E.bits(0, 1)
    if hay_eq:
        E.bits(len(eq.b), 20)
    E.bits(len(pm.b), 20)
    for i in range(256):
        E.bits(1 if i in codigo else 0, 1)
    E.b += eq.b + pm.b + pc1.b + pc2.b
    cuerpo = E.bytes_()
    if partes:
        return cuerpo, tam_salida
    cab = struct.pack("<BBBIII", 0x74, 6, 1, len(fr), 1, tam_salida + 24 + 4 * len(fr)) + struct.pack("<I", 19)
    return cab + cuerpo


def codificar_dirs(direcciones, anclas, pal_rgb, sin_iguales=False):
    """Varias direcciones (en el orden del archivo), todas con la misma cantidad de cuadros."""
    nd, fpd = len(direcciones), len(direcciones[0])
    cuerpos = [codificar(c, a, pal_rgb, partes=True, sin_iguales=sin_iguales) for c, a in zip(direcciones, anclas)]
    off, offs = 15 + 4 * nd, []
    for cu, _ in cuerpos:
        offs.append(off); off += len(cu)
    final = sum(t for _, t in cuerpos) + 24 + 4 * nd * fpd
    cab = struct.pack("<BBBIII", 0x74, 6, nd, fpd, 1, final) + struct.pack(f"<{nd}I", *offs)
    return cab + b"".join(cu for cu, _ in cuerpos)
