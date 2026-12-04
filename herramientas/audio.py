"""Saca sonidos de audio.idx/audio.bag de RA2 (IMA ADPCM o PCM) como WAV."""
import struct, mix


def bag(m_lang):
    for fid, (o, s) in m_lang.indice.items():
        d = m_lang.d[m_lang.cuerpo + o:m_lang.cuerpo + o + s]
        try:
            sub = mix.Mix(d)
        except Exception:
            continue
        if sub.leer("audio.idx"):
            return sub.leer("audio.idx"), sub.leer("audio.bag")
    return None, None


def entradas(idx):
    assert idx[:4] == b"GABA"
    ver, n = struct.unpack_from("<II", idx, 4)
    tam = 36 if ver == 2 else 32
    out = {}
    for i in range(n):
        e = idx[12 + i * tam: 12 + (i + 1) * tam]
        nombre = e[:16].split(b"\0")[0].decode().lower()
        off, sz, rate, flags = struct.unpack_from("<IIII", e, 16)
        chunk = struct.unpack_from("<I", e, 32)[0] if tam == 36 else 512
        out[nombre] = (off, sz, rate, flags, chunk)
    return out


def wav(idx, bagd, nombre):
    off, sz, rate, flags, chunk = entradas(idx)[nombre]
    datos = bagd[off:off + sz]
    canales = 2 if flags & 1 else 1
    if flags & 8:   # IMA ADPCM
        muestras = (chunk - 4 * canales) * 8 // (4 * canales) + 1
        fmt = struct.pack("<HHIIHHHH", 0x11, canales, rate, rate * chunk // muestras, chunk, 4, 2, muestras)
    else:
        bits = 16 if flags & 4 else 8
        fmt = struct.pack("<HHIIHH", 1, canales, rate, rate * canales * bits // 8, canales * bits // 8, bits)
    cuerpo = b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(datos)) + datos
    return b"RIFF" + struct.pack("<I", len(cuerpo)) + cuerpo
