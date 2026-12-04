"""Decodifica SHP de Tiberian Sun / Red Alert 2 a cuadros con índices de paleta (0 = transparente)."""
import struct
import numpy as np


def leer(datos):
    _, W, H, n = struct.unpack_from("<HHHH", datos, 0)
    cuadros = []
    for i in range(n):
        x, y, w, h, flags, _, _, off = struct.unpack_from("<HHHHIIII", datos, 8 + 24 * i)
        img = np.zeros((H, W), np.uint8)
        if w and h and off:
            tipo = flags & 0xFF
            p = off
            sub = np.zeros((h, w), np.uint8)
            if tipo in (1, 0):
                sub[:] = np.frombuffer(datos, np.uint8, w * h, p).reshape(h, w)
            elif tipo == 2:
                for fy in range(h):
                    ln = struct.unpack_from("<H", datos, p)[0]
                    sub[fy, :ln - 2] = np.frombuffer(datos, np.uint8, ln - 2, p + 2)[:w]
                    p += ln
            elif tipo == 3:
                for fy in range(h):
                    ln = struct.unpack_from("<H", datos, p)[0]
                    q, fin, fx = p + 2, p + ln, 0
                    while q < fin and fx < w:
                        v = datos[q]; q += 1
                        if v == 0:
                            fx += datos[q]; q += 1
                        else:
                            sub[fy, fx] = v; fx += 1
                    p = fin
            img[y:y + h, x:x + w] = sub
        cuadros.append(img)
    return W, H, cuadros


def paleta(datos):
    return (np.frombuffer(datos[:768], np.uint8).reshape(256, 3).astype(int) * 255 // 63).astype(np.uint8)
