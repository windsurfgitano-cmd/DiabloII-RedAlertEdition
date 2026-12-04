"""Lector y renderizador de voxels de RA2 (VXL) a sprites 2D en la vista isométrica de Diablo (2:1)."""
import struct, math
import numpy as np


def leer(datos):
    """Devuelve lista de secciones: dict(nombre, vox=[(x,y,z,color,normal)], tam=(xs,ys,zs), min, max, esc)."""
    assert datos[:15] == b"Voxel Animation"
    _, nlimb, ntail, cuerpo = struct.unpack_from("<IIII", datos, 16)
    base_cab = 802
    base_cuerpo = base_cab + 28 * nlimb
    base_cola = base_cuerpo + cuerpo
    secciones = []
    for s in range(nlimb):
        nombre = datos[base_cab + 28 * s: base_cab + 28 * s + 16].split(b"\0")[0].decode("latin-1")
        t = base_cola + 92 * s
        ini, fin, dat = struct.unpack_from("<III", datos, t)
        esc = struct.unpack_from("<f", datos, t + 12)[0]
        mat = struct.unpack_from("<12f", datos, t + 16)
        mn = struct.unpack_from("<3f", datos, t + 64)
        mx = struct.unpack_from("<3f", datos, t + 76)
        xs, ys, zs, modo = struct.unpack_from("<BBBB", datos, t + 88)
        n = xs * ys
        starts = struct.unpack_from(f"<{n}i", datos, base_cuerpo + ini)
        vox = []
        for k in range(n):
            if starts[k] == -1:
                continue
            x, y = k % xs, k // xs
            p = base_cuerpo + dat + starts[k]
            z = 0
            while z < zs:
                salto, cuenta = datos[p], datos[p + 1]
                p += 2
                z += salto
                for _ in range(cuenta):
                    vox.append((x, y, z, datos[p], datos[p + 1]))
                    p += 2; z += 1
                p += 1          # cuenta repetida al final del tramo
        secciones.append(dict(nombre=nombre, vox=vox, tam=(xs, ys, zs), min=mn, max=mx, esc=esc, mat=mat, modo=modo))
    return secciones


def render(seccion, rgb_pal, rumbo_grados, px_por_vox=1.6, cabeceo=0.0, luz=(-0.5, -0.6, 0.8)):
    """rumbo: 0 = Este (derecha de la pantalla), 90 = Sur (abajo), en el plano del suelo.
    Devuelve (rgb HxWx3 uint8, máscara HxW bool, ancla (x, y) = centro del modelo a la altura del suelo)."""
    secciones = seccion if isinstance(seccion, list) else [seccion]
    ps, ns, cs = [], [], []
    kmax = 1.0
    for sec in secciones:                        # cuerpo, torreta, cañón...: mismas coordenadas de modelo
        v = np.array([(x, y, z) for x, y, z, _, _ in sec["vox"]], float)
        xs, ys, zs = sec["tam"]
        mn, mx = np.array(sec["min"]), np.array(sec["max"])
        k = (mx - mn) / np.array([xs, ys, zs])
        kmax = max(kmax, float(k.max()))
        p = mn + (v + 0.5) * k
        if sec is secciones[0] and len(secciones) > 1:
            p[:, 0] += 0
        ocup = np.zeros((xs + 2, ys + 2, zs + 2), bool)
        vi = v.astype(int) + 1
        ocup[vi[:, 0], vi[:, 1], vi[:, 2]] = True
        nor = np.zeros_like(p)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if dx or dy or dz:
                        vacio = ~ocup[vi[:, 0] + dx, vi[:, 1] + dy, vi[:, 2] + dz]
                        nor += vacio[:, None] * np.array([dx, dy, dz], float)
        nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-6)
        nor *= k / k.mean()
        ps.append(p); ns.append(nor); cs.append(np.array([c for _, _, _, c, _ in sec["vox"]]))
    mn0, mx0 = np.array(secciones[0]["min"]), np.array(secciones[0]["max"])
    p = np.vstack(ps); nor = np.vstack(ns); col = np.concatenate(cs)
    p[:, :2] -= (mn0[:2] + mx0[:2]) / 2            # centrado en el plano (según el cuerpo)
    # cabeceo (nariz arriba) y rumbo
    c, s = math.cos(math.radians(cabeceo)), math.sin(math.radians(cabeceo))
    def girar(q):
        q = np.stack([q[:, 0] * c - q[:, 2] * s, q[:, 1], q[:, 0] * s + q[:, 2] * c], 1)
        a = math.radians(rumbo_grados)
        ca, sa = math.cos(a), math.sin(a)
        # el modelo mira a +x; y del modelo es su izquierda -> en pantalla (y abajo) la izquierda es -y
        gx = q[:, 0] * ca + q[:, 1] * sa
        gy = q[:, 0] * sa - q[:, 1] * ca
        return np.stack([gx, gy, q[:, 2]], 1)
    g = girar(p)
    gn = girar(nor)
    L = np.array(luz, float); L /= np.linalg.norm(L)
    brillo = 0.42 + 0.78 * np.clip(gn @ L, 0, 1)
    color = np.clip(rgb_pal[col].astype(float) * brillo[:, None], 0, 255)
    # proyección 2:1 (cámara a 30°): x = gx, y = gy*0.5 - z*0.866
    sx = g[:, 0] * px_por_vox
    sy = (g[:, 1] * 0.5 - g[:, 2] * 0.866) * px_por_vox
    prof = g[:, 1] * 0.866 + g[:, 2] * 0.5     # más grande = más cerca de la cámara
    r = int(math.ceil(px_por_vox * kmax * 0.5)) + 1    # cada vóxel cubre su tamaño real en pantalla (sin rayas)
    x0, y0 = math.floor(sx.min()) - r - 1, math.floor(sy.min()) - r - 1
    W, H = int(math.ceil(sx.max())) - x0 + r + 2, int(math.ceil(sy.max())) - y0 + r + 2
    img = np.zeros((H, W, 3), np.uint8)
    zb = np.full((H, W), -1e9)
    orden = np.argsort(prof)
    for i in orden:
        cx, cy = int(round(sx[i])) - x0, int(round(sy[i])) - y0
        ya, yb, xa, xb = cy - r + 1, cy + r, cx - r + 1, cx + r
        zona = zb[ya:yb, xa:xb]
        m = prof[i] >= zona
        zona[m] = prof[i]
        img[ya:yb, xa:xb][m] = color[i]
    mask = zb > -1e9
    return img, mask, (-x0, -y0)
