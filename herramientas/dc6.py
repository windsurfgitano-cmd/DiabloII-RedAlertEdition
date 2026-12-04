"""Escribe DC6 (formato de imagen de Diablo II): filas de abajo hacia arriba con RLE de transparencia."""
import struct
import numpy as np


def _codificar(img):
    h, w = img.shape
    out = bytearray()
    for y in range(h - 1, -1, -1):
        fila = img[y]
        x = 0
        # recortar transparencia al final de la fila
        fin = w
        while fin > 0 and fila[fin - 1] == 0:
            fin -= 1
        while x < fin:
            if fila[x] == 0:
                n = 0
                while x < fin and fila[x] == 0 and n < 127:
                    n += 1; x += 1
                out.append(0x80 | n)
            else:
                n = 0
                ini = x
                while x < fin and fila[x] != 0 and n < 127:
                    n += 1; x += 1
                out.append(n)
                out += bytes(fila[ini:ini + n])
        out.append(0x80)
    return bytes(out)


def escribir(cuadros, ancla, direcciones=1):
    """cuadros: arrays 2D de índices (0 = transparente). ancla: (ax, ay) dentro del cuadro = punto del suelo."""
    ax, ay = ancla
    bloques = []
    for img in cuadros:
        ys, xs = np.nonzero(img)
        if len(xs) == 0:
            sub, x0, y0 = np.zeros((1, 1), np.uint8), 0, 0
        else:
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            sub = img[y0:y1, x0:x1]
        h, w = sub.shape
        datos = _codificar(sub)
        cab = struct.pack("<iiiiiiii", 0, w, h, int(x0 - ax), int(y0 + h - 1 - ay), 0, 0, len(datos))
        bloques.append(cab + datos + b"\xee\xee\xee")
    fpd = len(cuadros) // direcciones
    cab = struct.pack("<iii", 6, 1, 0) + b"\xee\xee\xee\xee" + struct.pack("<ii", direcciones, fpd)
    base = len(cab) + 4 * len(bloques)
    ptrs, pos = [], base
    for b in bloques:
        ptrs.append(pos); pos += len(b)
    return cab + struct.pack(f"<{len(ptrs)}I", *ptrs) + b"".join(bloques)


def a_paleta(rgb, alfa, pal_d2):
    """rgb HxWx3 -> índices de la paleta de Diablo (sin usar 0, que es transparente)."""
    p = pal_d2[1:].astype(np.int32)
    plano = rgb.reshape(-1, 3).astype(np.int32)
    out = np.zeros(len(plano), np.uint8)
    m = alfa.reshape(-1)
    idx = np.nonzero(m)[0]
    for i in range(0, len(idx), 20000):
        trozo = idx[i:i + 20000]
        d = ((plano[trozo, None, :] - p[None, :, :]) ** 2 * np.array([3, 4, 2])).sum(-1)
        out[trozo] = d.argmin(1) + 1
    return out.reshape(alfa.shape)


def leer(datos):
    """DC6 -> (cabecera_24_bytes, [dict(img, flip, x, y)]) por cuadro (todas las direcciones seguidas)."""
    ver, flags, enc, term, nd, fpd = struct.unpack_from("<iii4sii", datos, 0)
    ptrs = struct.unpack_from(f"<{nd * fpd}I", datos, 24)
    out = []
    for p in ptrs:
        flip, w, h, x, y, _, _, n = struct.unpack_from("<iiiiiiii", datos, p)
        d = datos[p + 32:p + 32 + n]
        img = np.zeros((max(h, 1), max(w, 1)), np.uint8)
        fila, col, i = h - 1, 0, 0
        while i < len(d) and fila >= 0:
            b = d[i]; i += 1
            if b == 0x80:
                fila -= 1; col = 0
            elif b & 0x80:
                col += b & 0x7F
            else:
                img[fila, col:col + b] = np.frombuffer(d[i:i + b], np.uint8); col += b; i += b
        out.append(dict(img=img, flip=flip, x=x, y=y))
    return datos[:24], out


def escribir_tal_cual(cab24, cuadros):
    """Reescribe un DC6 respetando tamaño y desplazamientos de cada cuadro (para íconos de interfaz)."""
    datos = [_codificar(c["img"]) for c in cuadros]
    base = 24 + 4 * len(cuadros)
    ptrs, pos = [], base
    for d in datos:
        ptrs.append(pos); pos += 32 + len(d) + 3
    bloques = []
    for k, (c, d) in enumerate(zip(cuadros, datos)):
        h, w = c["img"].shape
        sig = ptrs[k + 1] if k + 1 < len(ptrs) else pos
        bloques.append(struct.pack("<iiiiiiii", c["flip"], w, h, c["x"], c["y"], 0, sig, len(d)) + d + b"\xee\xee\xee")
    return cab24 + struct.pack(f"<{len(ptrs)}I", *ptrs) + b"".join(bloques)
