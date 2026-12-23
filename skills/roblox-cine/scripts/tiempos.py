"""Pone cada línea en su lugar y calcula cuánto dura cada plano, las bocas y la fuerza de la voz → tiempos.json. Sin voces todavía, estima por el largo del texto."""
import json
from pathlib import Path
import numpy as np
from comun import *
from bocas import bocas
MIN = {"detalle": 1.6, "general": 1.8, "primerisimo": 1.1}
cuad = lambda t: round(t * FPS) / FPS

def hacer(proy, callado=False):
    H = historia(proy); V = Path(proy) / "voces"; idi = H.get("idioma", "es"); t = 0.0; P = []; est = 0; PZ = []
    for i, e, p, L in planos(H):
        c = p.get("antes", 0.45 if not P else 0.3); F = []
        for k, l in enumerate(L):
            c += l.get("pausa", 0 if k == 0 else 0.28); w, j = V / f"{l['clave']}.wav", V / f"{l['clave']}.json"; tx = quita_marcas(l["texto"]); J = json.loads(j.read_text()) if j.exists() else {}
            if w.exists() and J.get("texto") == l["texto"]: x = leer(w); v0, v1 = suena(x); pal = J["palabras"]; ini = c - v0
            else:
                est += 1; W = [q for q in tx.split() if limpia(q)]; d = max(0.5, len(tx) / 14.5 + 0.15 * sum(q[-1] in ".,;…?!" for q in W)); s = sum(len(limpia(q)) + 1.5 for q in W); v0, v1, ini, pal, a = 0.0, d, c, [], 0.0
                for q in W: b = a + d * (len(limpia(q)) + 1.5) / s; pal.append([q, round(a, 3), round(b - 0.03, 3)]); a = b
                n = int(d * SR); x = np.zeros(n); u = np.arange(n) / SR
                for q, a, b in pal: z = (u >= a) & (u < b); x[z] = 0.3 * np.sin(2 * np.pi * 180 * u[z]) * (0.35 + 0.65 * np.abs(np.sin(np.pi * (u[z] - a) / (b - a) * max(1, len(limpia(q)) / 2.4))))
            if l.get("en") is not None: c = float(l["en"]); ini = c - v0
            F.append({"quien": l["quien"], "clave": l["clave"], "texto": tx, "t0": t + ini + v0, "t1": t + ini + v1, "ini": t + ini, "palabras": [[q, round(t + ini + a, 3), round(t + ini + b, 3)] for q, a, b in pal], "real": bool(w.exists() and J.get("texto") == l["texto"])}); PZ.append((F[-1], x, pal, l)); c = ini + v1
        nat = c + p.get("despues", 0.35) if L else 1.8; d = cuad(p["dur"] if p.get("dur") else max(nat, MIN.get(p.get("encuadre"), 1.2))); P.append({"id": i, "t0": round(t, 4), "dur": d, "frases": F}); t = round((t + d) * FPS) / FPS
    N = int(round(t * FPS)) + 3; R = {"fps": FPS, "dur": t, "planos": P, "bocas": {}, "fuerza": {}}
    for f, x, pal, l in PZ:
        q = f["quien"]; B, E = bocas(x, pal, idi); b, g = R["bocas"].setdefault(q, [0] * N), R["fuerza"].setdefault(q, [0.0] * N); d = int(round(f["ini"] * FPS))
        for k, (m, h) in enumerate(zip(B, E)):
            if 0 <= d + k < N: b[d + k] = b[d + k] or m; g[d + k] = round(max(g[d + k], h), 3)
    (Path(proy) / "tiempos.json").write_text(json.dumps(R, ensure_ascii=False))
    if not callado:
        for p in P: print(f"{p['t0']:6.2f} s  {p['id']:<16} {p['dur']:4.2f} s  " + " · ".join(f"{f['quien']}: {f['texto']}" for f in p["frases"]))
        print(f"Dura {t:.2f} s, {len(P)} planos." + (f" {est} líneas todavía sin voz: tiempos estimados." if est else ""))
    return R
