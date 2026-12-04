"""Tablas de textos de Diablo II (.tbl): leer y escribir.
Formato: cabecera 21 bytes, índices WORD, nodos hash de 17 bytes, y los textos (clave\\0 texto\\0) en utf-8."""
import struct


def leer(datos):
    crc, n, tam, ver, ini, intentos, fin = struct.unpack_from("<HHIBIII", datos, 0)
    o = 21
    idx = struct.unpack_from(f"<{n}H", datos, o); o += 2 * n
    nodos = [struct.unpack_from("<BHIIIH", datos, o + 17 * i) for i in range(tam)]
    def cad(p):
        return datos[p:datos.index(b"\0", p)].decode("utf-8")
    out = []
    for i in idx:
        usado, ind, h, pk, pv, ln = nodos[i]
        out.append((cad(pk), cad(pv)))
    return out


def _hash(clave, tam):
    h = 0
    for c in clave.encode("utf-8"):
        h = ((h << 4) + c) & 0xFFFFFFFF
        alto = h & 0xF0000000
        if alto:
            h ^= alto >> 24
            h &= 0x0FFFFFFF
    return h


def _crc(b):
    """CRC-16 (polinomio 0x1021, inicio 0xFFFF) sobre los textos: el juego lo verifica al cargar (si no, 'line #206')."""
    t = []
    for i in range(256):
        c = i << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021 if c & 0x8000 else c << 1) & 0xFFFF
        t.append(c)
    c = 0xFFFF
    for x in b:
        c = ((c << 8) & 0xFFFF) ^ t[(c >> 8) ^ x]
    return c


def escribir(pares):
    """pares: lista ordenada (clave, texto). Devuelve los bytes del .tbl."""
    n = len(pares)
    tam = max(n * 2, 16)
    nodos = [None] * tam
    idx = []
    texto = bytearray()
    ini = 21 + 2 * n + 17 * tam
    intentos = 0
    for i, (k, v) in enumerate(pares):
        h = _hash(k, tam) % tam          # el juego guarda el hash ya reducido al tamaño de la tabla
        pos, t = h, 0
        while nodos[pos] is not None:
            pos = (pos + 1) % tam; t += 1
        intentos = max(intentos, t + 1)
        pk = ini + len(texto); texto += k.encode("utf-8") + b"\0"
        pv = ini + len(texto); vb = v.encode("utf-8"); texto += vb + b"\0"
        nodos[pos] = (1, i, h, pk, pv, len(vb) + 1)
        idx.append(pos)
    cab = struct.pack("<HHIBIII", _crc(texto), n, tam, 1, ini, intentos, ini + len(texto))
    cuerpo = struct.pack(f"<{n}H", *idx) + b"".join(
        struct.pack("<BHIIIH", *(x or (0, 0, 0, 0, 0, 0))) for x in nodos)
    return cab + cuerpo + bytes(texto)
