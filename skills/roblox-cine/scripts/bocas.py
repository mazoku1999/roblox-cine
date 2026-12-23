"""Lipsync: del texto y el audio saca la boca de cada cuadro. No depende de quién hizo la voz.
   Bocas: 0 la de la expresión · 5 cerrada (m, b, p) · 11..14 "a" · 21..24 "e, i" · 31..34 "o, u" (de menos a más abierta)."""
import re, unicodedata
import numpy as np
from comun import SR, FPS, energia

def sonidos(pal, idioma="es"):
    p = re.sub(r"[^a-záéíóúüñ]", "", unicodedata.normalize("NFC", pal.lower())); out = []
    if idioma == "en":                                                   # aproximación por letras: suficiente para una boca de dibujo
        for a, b in (("tion", "shon"), ("ough", "o"), ("igh", "ai"), ("ee", "i"), ("ea", "i"), ("oo", "u"), ("ou", "au"), ("ow", "au"), ("ay", "ei"), ("th", "t"), ("sh", "s"), ("ch", "x"), ("ph", "f"), ("wh", "w"), ("ck", "k"), ("qu", "ku"), ("y", "i")): p = p.replace(a, b)
        if len(p) > 3 and p.endswith("e"): p = p[:-1]
    else: p = p.replace("qu", "k").replace("gue", "ge").replace("gui", "gi").replace("ch", "x").replace("ll", "y").replace("rr", "r").replace("h", "")
    if p == "y": p = "i"
    ton = next((i for i, c in enumerate(p) if c in "áéíóú"), None)
    if ton is None: V = [i for i, c in enumerate(p) if c in "aeiou"]; ton = (V[-1] if len(V) == 1 or p[-1:] not in "aeiouns" else V[-2]) if V else -1
    for i, c in enumerate(p):
        s = {"a": 1, "á": 1, "e": 2, "é": 2, "i": 2, "í": 2, "o": 3, "ó": 3, "u": 3, "ú": 3, "ü": 3, "w": 3}.get(c)
        if s: out.append((s, 1.5 if i == ton else 1.0, "v"))
        elif c in "mbpv": out.append((5, 0.75, "m"))
        else: out.append((0, 0.55 if c in "sfxjz" else 0.42, "c"))
    for i, q in enumerate(out):                                            # las consonantes toman la forma de la vocal vecina, casi cerradas
        if q[2] == "c": out[i] = (next((r[0] for r in out[i + 1:] + out[:i][::-1] if r[2] == "v"), 2), q[1], "c")
    return out

def bocas(x, palabras, idioma="es", fps=FPS, adelanto=0.045):
    """la boca va 45 ms antes que el sonido: así se percibe sincronizada"""
    n = int(np.ceil(len(x) / SR * fps)) + 2; B = [0] * n; e = energia(x, 22); ref = np.percentile(e[e > e.max() * 0.12], 80) if e.max() > 1e-5 else 1; f = lambda t: e[int(np.clip(t, 0, len(x) / SR - 1e-3) * SR)] / ref
    for k, (pal, a, b) in enumerate(palabras):
        b = max(b, a + 0.1); s = sonidos(pal, idioma); W = sum(q[1] for q in s) or 1; t = a
        for boca, w, tipo in s:
            d = (b - a) * w / W; i0 = int(round((t - adelanto) * fps)); i1 = max(int(round((t + d - adelanto) * fps)), i0 + 1)
            for i in range(max(0, i0), min(n, i1)):
                g = f(i / fps + adelanto)
                if tipo == "m": B[i] = 5
                elif g >= 0.10: B[i] = boca * 10 + (int(np.clip(np.ceil(g * 4.2), 1, 4)) if tipo == "v" else int(np.clip(np.ceil(g * 1.8), 1, 2)))
            t += d
        if k + 1 < len(palabras) and palabras[k + 1][1] - b < 0.16:
            for i in range(int(round((b - adelanto) * fps)), int(round((palabras[k + 1][1] - adelanto) * fps))):
                if 0 <= i < n and B[i] == 0: B[i] = 21
    return B, [float(np.clip(f(i / fps), 0, 1.4)) for i in range(n)]
