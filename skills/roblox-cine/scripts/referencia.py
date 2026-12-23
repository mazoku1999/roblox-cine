"""Lee una imagen de referencia: saca los colores de cada zona, recorta y amplía los detalles, y la pone junto al personaje para comparar."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.cluster.vq import kmeans2
ZONAS = [("cabeza", 0.0, 0.36), ("torso", 0.30, 0.58), ("cintura y piernas", 0.52, 0.82), ("pies", 0.78, 1.0)]
from comun import letra as fuente
def lab(rgb):
    c = np.asarray(rgb, float) / 255; c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92); x = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]]) / np.array([0.9505, 1, 1.089]); f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def abre(f):
    im = Image.open(f); im.thumbnail((1400, 1400)); a = np.asarray(im.convert("RGBA")); return a[..., :3], a[..., 3]
def figura(rgb, al):
    """Separa a la figura del fondo: transparencia, o lo que no se parece a los bordes."""
    h, w = al.shape
    if (al < 40).mean() > 0.08: m = al > 128
    else:
        L = lab(rgb); b = max(2, min(h, w) // 40); B = np.concatenate([L[:b].reshape(-1, 3), L[-b:].reshape(-1, 3), L[:, :b].reshape(-1, 3), L[:, -b:].reshape(-1, 3)]); c, q = kmeans2(B, 4, minit="++", seed=1); c = c[np.bincount(q, minlength=4) > len(B) * 0.06]; m = np.min(np.linalg.norm(L[:, :, None] - c[None, None], axis=-1), -1) > 15
    from scipy.ndimage import binary_opening, binary_fill_holes, label
    m = binary_fill_holes(binary_opening(m, iterations=2)); q, n = label(m)
    if n > 1: t = np.bincount(q.ravel()); t[0] = 0; m = np.isin(q, np.where(t > t.max() * 0.08)[0])
    if m.mean() < 0.03: m[:] = True
    y, x = np.where(m); return m, (x.min(), y.min(), x.max() + 1, y.max() + 1)
def paleta(rgb, m, n=6):
    p = rgb[m]; p = p[np.linspace(0, len(p) - 1, min(len(p), 24000)).astype(int)]
    if len(p) < 40: return []
    L = lab(p); c, q = kmeans2(L, n + 3, minit="++", seed=3, iter=25); S = []
    for i in range(len(c)):
        s = q == i
        if s.sum() < len(p) * 0.012: continue
        col = np.median(p[s], 0); k = s.mean(); v = next((z for z in S if np.linalg.norm(lab(z[0]) - lab(col)) < 11), None)
        if v: v[0] = (v[0] * v[1] + col * k) / (v[1] + k); v[1] += k
        else: S.append([col, k])
    S.sort(key=lambda z: -z[1]); return [("#%02x%02x%02x" % tuple(int(round(v)) for v in c), float(k)) for c, k in S[:n]]
def analiza(f):
    rgb, al = abre(f); m, (x0, y0, x1, y1) = figura(rgb, al); H = y1 - y0; Z = {}
    for n, a, b in ZONAS: ya, yb = y0 + int(H * a), y0 + int(H * b); mm = np.zeros_like(m); mm[ya:yb] = m[ya:yb]; Z[n] = paleta(rgb, mm)
    return rgb, m, (x0, y0, x1, y1), paleta(rgb, m, 10), Z
def muestras(d, x, y, P, w=66, h=40):
    for i, (c, k) in enumerate(P): d.rectangle([x + i * (w + 4), y, x + i * (w + 4) + w, y + h], fill=c); d.text((x + i * (w + 4), y + h + 3), c, font=fuente(14), fill="#fff"); d.text((x + i * (w + 4), y + h + 18), f"{k * 100:.0f}%", font=fuente(12), fill="#9aa4b2")
def leer(f, sal):
    rgb, m, (x0, y0, x1, y1), P, Z = analiza(f); im = Image.fromarray(rgb); H = y1 - y0; cw = 520; F = Image.new("RGB", (560 + 2 * (cw + 20), 900), "#14161b"); d = ImageDraw.Draw(F); q = im.copy(); q.thumbnail((530, 740)); F.paste(q, (15, 40)); d.text((15, 10), "referencia completa", font=fuente(18), fill="#fff"); muestras(d, 15, 800, P[:7])
    print("Colores generales: " + "  ".join(f"{c} {k * 100:.0f}%" for c, k in P))
    for i, (n, a, b) in enumerate(ZONAS):
        X = 560 + (i % 2) * (cw + 20); Y = 10 + (i // 2) * 445; c = im.crop((max(0, x0 - 8), y0 + int(H * a), min(im.width, x1 + 8), y0 + int(H * b))); e = min(cw / c.width, 330 / c.height); c = c.resize((max(1, int(c.width * e)), max(1, int(c.height * e))), Image.LANCZOS); d.text((X, Y), n, font=fuente(18), fill="#fff"); F.paste(c, (X, Y + 28)); muestras(d, X, Y + 366, Z[n][:7]); print(f"  {n}: " + "  ".join(f"{q} {k * 100:.0f}%" for q, k in Z[n]))
    Path(sal).parent.mkdir(parents=True, exist_ok=True); F.save(sal, quality=92); print(f"Hoja de referencia: {sal}")
def compara(ref, fotos, sal):
    A = abre(ref)[0]; a = Image.fromarray(A); h = 900; L = [("referencia", a), *[(n, Image.open(f).convert("RGB")) for n, f in fotos]]; T = []
    for n, i in L: e = h / i.height; j = i.resize((int(i.width * e), h), Image.LANCZOS); T.append((n, j.crop((max(0, (j.width - 760) // 2), 0, min(j.width, (j.width + 760) // 2), h)) if j.width > 760 else j))
    F = Image.new("RGB", (sum(j.width for _, j in T) + 8 * len(T), h + 30), "#14161b"); d = ImageDraw.Draw(F); x = 0
    for n, j in T: d.text((x + 8, 5), n, font=fuente(18), fill="#fff"); F.paste(j, (x, 30)); x += j.width + 8
    F.save(sal, quality=92); print(f"Comparación: {sal}")
