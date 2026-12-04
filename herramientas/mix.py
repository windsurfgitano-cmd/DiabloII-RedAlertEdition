"""Lector de archivos MIX de Red Alert 2 / Yuri (incluye el encabezado cifrado con RSA+Blowfish)."""
import base64, struct, zlib
from Crypto.Cipher import Blowfish

PUB = "AihRvNoIbTn85FZRYNZRcT+i6KpU+maCsEqr3Q5q+LDB5tH7Tz2qQ38V"


def id_ra2(nombre):
    n = nombre.upper().encode()
    L = len(n)
    a = L >> 2 << 2
    if L & 3:
        n += bytes([L - a])
        while len(n) & 3:
            n += n[a:a + 1]
    return zlib.crc32(n) & 0xFFFFFFFF


def _swap(b):
    return b"".join(b[i:i + 4][::-1] for i in range(0, len(b), 4))


def _bf_key(src, n_le):
    k = base64.b64decode(PUB)
    ln = k[1]
    n = int.from_bytes(k[2:2 + ln], "little" if n_le else "big")
    out = b""
    for i in range(0, 80, 40):
        c = int.from_bytes(src[i:i + 40], "little")
        out += pow(c, 0x10001, n).to_bytes(40, "little")[:39]
    return out[:56]


class Mix:
    def __init__(self, datos):
        self.d = datos
        flags = struct.unpack_from("<I", datos, 0)[0]
        self.indice = {}
        if flags & 0xFFFF:          # formato viejo sin flags (TD/RA1)
            cnt, _ = struct.unpack_from("<HI", datos, 0)
            off = 6
            idx = datos[off:off + 12 * cnt]
            self.cuerpo = off + 12 * cnt
        elif flags & 0x20000:
            idx = None
            for n_le in (False, True):
                key = _bf_key(datos[4:84], n_le)
                bf = Blowfish.new(key, Blowfish.MODE_ECB)
                cab = bf.decrypt(datos[84:92])
                cnt, size = struct.unpack_from("<HI", cab, 0)
                if 0 < cnt < 20000 and size < len(datos):
                    largo = (6 + 12 * cnt + 7) & ~7
                    todo = bf.decrypt(datos[84:84 + largo])
                    idx = todo[6:6 + 12 * cnt]
                    self.cuerpo = 84 + largo
                    break
            if idx is None:
                raise ValueError("no pude descifrar el MIX")
        else:
            cnt, _ = struct.unpack_from("<HI", datos, 4)
            idx = datos[10:10 + 12 * cnt]
            self.cuerpo = 10 + 12 * cnt
        for i in range(cnt):
            fid, off, sz = struct.unpack_from("<III", idx, 12 * i)
            self.indice[fid] = (off, sz)

    def leer(self, nombre):
        e = self.indice.get(id_ra2(nombre) if isinstance(nombre, str) else nombre)
        if not e:
            return None
        return self.d[self.cuerpo + e[0]: self.cuerpo + e[0] + e[1]]


def buscar(mixes, nombre, anidados=("localmd.mix", "conqmd.mix", "cachemd.mix", "genermd.mix", "isosnomd.mix",
                                    "local.mix", "conquer.mix", "cache.mix", "generic.mix", "isosnow.mix",
                                    "isotemp.mix", "isotemmd.mix", "audiomd.mix", "audio.mix")):
    """Busca un archivo en una lista de MIX (y en los MIX que traen adentro)."""
    for m in mixes:
        r = m.leer(nombre)
        if r is not None:
            return r
    for m in mixes:
        for a in anidados:
            sub = m.leer(a)
            if sub:
                r = Mix(sub).leer(nombre)
                if r is not None:
                    return r
    return None
