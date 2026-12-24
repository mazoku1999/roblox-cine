"""Banda sonora completa desde historia.json: voces al frente, ambiente del lugar y del clima, efectos según lo que pasa en pantalla y música por ánimo (o la canción del usuario). −14 LUFS."""
import os, subprocess, sys
from pathlib import Path
import numpy as np
import comun as K
from comun import planos, historia, leer, limpia, SKILL
import instrumentos as I, efectos as X
from instrumentos import SR, filtro, reverb, convolucion, piano, cuerdas, chelo, pizz, campana, golpe, subida
SON = SKILL / "recursos" / "sonidos"
ARCH = {"notificacion": "notif", "vibra": "vibrate", "camara": "shutter", "latido": "heartbeat", "timbre": "ringback", "whoosh": "whoosh-a", "whoosh2": "whoosh-b", "punetazo": "punch-a"}
FAB = {"ladrido": lambda: X.ladrido(480, 0.15), "quejido": lambda: X.quejido(0.75, 620, 760, 520), "jadeo": X.jadeo, "maullido": X.maullido, "vaca": X.vaca, "gaviota": X.gaviota, "pajaro": X.pajaro, "cohete": X.cohete, "silbido": X.silbido, "papel": lambda: X.papel(0.42), "rasga": lambda: X.papel(0.5, True), "cascabel": X.cascabel, "cencerro": X.cencerro, "trueno": X.trueno, "puerta": X.puerta, "toca-puerta": X.toque, "brillo": X.brillo, "suspiro": X.suspiro, "golpe": lambda: golpe(0.8), "subida": lambda: subida(1.4, 1.0), "campana": lambda: campana("A5", 0.6), "paso": lambda: X.pisada("piso")}
SUENA = {"pasto": "parque", "rosa": "parque", "pasto-seco": "sabana", "tierra": "desierto", "arena": "desierto", "nieve": "nieve", "hielo": "polo", "piedra": "castillo", "baldosa": "castillo", "asfalto": "calle", "luna": "luna", "lava": "volcan", "nubes": "fantasia", "alien": "fantasia", "madera": "lago"}
def rayos(a, b):
    """Instantes de los relámpagos: la misma cuenta que motor/historia.js."""
    L = []
    for i in range(400):
        x = float(np.sin((i + 1) * 12.9898)) * 43758.5453; t = 1.1 + 4.3 * i + 1.6 * (x - np.floor(x))
        if t > b: break
        if t > a: L.append(t)
    return L
DBS = {"ladrido": -15, "trueno": -13, "golpe": -14, "papel": -23, "notificacion": -19, "vibra": -22, "whoosh": -20, "whoosh2": -20, "suspiro": -27, "subida": -22, "brillo": -20, "latido": -20}
SUELO = {"calle": "piso", "parque": "hoja", "bosque": "hoja", "jardin": "tierra", "playa": "tierra", "nieve": "nieve", "polo": "nieve", "desierto": "tierra", "granja": "tierra", "sabana": "hoja", "selva": "hoja", "andes": "tierra", "cementerio": "tierra", "luna": "nieve", "juegos": "tierra"}
GENTE = {"cafeteria", "pizzeria", "super", "mercado", "feria", "estadio", "concierto", "arcade", "pasillo", "metro", "salon", "oficina"}; VERDE = {"parque", "jardin", "bosque", "selva", "granja", "andes", "juegos", "lago", "sabana", "fantasia"}
ANIMO = {"triste": [("B2", "F#3", "C#4", "D4"), ("G2", "D3", "A3", "B3"), ("D3", "A3", "C#4", "F#4"), ("A2", "E3", "B3", "C#4")], "tierna": [("D2", "A2", "F#3", "A3", "D4"), ("G2", "D3", "B3", "F#4"), ("B2", "F#3", "A3", "D4"), ("A2", "E3", "A3", "C#4")],
         "alegre": [("C3", "G3", "E4", "G4"), ("A2", "E3", "C4", "E4"), ("F2", "C3", "A3", "C4"), ("G2", "D3", "B3", "D4")], "epica": [("D2", "A2", "D3", "F3", "A3"), ("Bb1", "F2", "Bb2", "D3", "F3"), ("F2", "C3", "F3", "A3", "C4"), ("C2", "G2", "C3", "E3", "G3")], "suspenso": [("E2", "B2", "G3"), ("F2", "C3", "Ab3"), ("E2", "B2", "F3"), ("Eb2", "Bb2", "Gb3")]}
ANIMO["romantica"] = ANIMO["tierna"]

def pon(P, a, y, g=1.0, pan=0.0):
    y = np.atleast_2d(np.asarray(y, float)); y = np.vstack([y, y]) if y.shape[0] == 1 else y; i = int(round(a * SR)); j = max(0, -i); i = max(0, i); m = min(y.shape[1] - j, P.shape[1] - i)
    if m > 0: P[0, i:i + m] += y[0, j:j + m] * g * (1 - max(0, pan)); P[1, i:i + m] += y[1, j:j + m] * g * (1 + min(0, pan))
rms = lambda x: float(np.sqrt((np.asarray(x) ** 2).mean()) + 1e-9)
def cama(P, x, a, b, db):
    x = np.atleast_2d(x); x = np.vstack([x, x]) if x.shape[0] == 1 else x; n = int((b - a) * SR); f = int(0.5 * SR); y = x
    while y.shape[1] < n: w = np.linspace(0, 1, f); y = np.concatenate([y[:, :-f], y[:, -f:] * (1 - w) + x[:, :f] * w, x[:, f:]], 1)
    y = y[:, :n].copy(); y *= 10 ** (db / 20) / rms(y); u = np.arange(n) / SR; y *= np.clip((u + 0.02) / 0.12, 0, 1) * np.clip(((b - a) - u) / 0.12, 0, 1); pon(P, a, y)
_c = {}
def son(n): _c.setdefault(n, leer(SON / f"{n}.mp3", 2)); return _c[n]
def efecto(n, proy):
    if "." in n: return leer(Path(proy) / n, 2)
    if n in ARCH: return son(ARCH[n])
    if n in FAB: return FAB[n]()
    print(f"AVISO no existe el sonido «{n}». Hay: {', '.join(sorted([*ARCH, *FAB]))}"); return None

def musica(animo, segs, N):
    """segs: [(ini, fin, índice de acorde, intensidad 0..1)]"""
    M = np.zeros((2, N)); AC = ANIMO[animo]; ult = len(segs) - 1
    for k, (a, b, c, z) in enumerate(segs):
        A = AC[c % 4]; d = b - a; fin = k == ult
        if animo in ("triste", "tierna", "romantica"):
            paso = 0.16 if animo == "triste" else 0.07
            for i, q in enumerate(A): pon(M, a + i * paso, piano(q, min(3.2, d + 0.6), (0.38 + 0.22 * z) * (1 - 0.05 * i)), 0.55)
            t = a + max(1.05, d * 0.45); q2 = A[-1]
            while t < b - 0.35 and not fin: pon(M, t, piano(q2, 1.3, 0.28 + 0.14 * z), 0.5); t += 0.92; q2 = A[-2] if q2 == A[-1] else A[-1]
            for q in ((A[0],) if z < 0.45 else A): pon(M, a - 0.05, cuerdas(q, d + 0.15, 0.3 + 0.22 * z, at=0.9 - 0.5 * z, brillo=900 + 1300 * z, crece=0.3), 0.85)
            if fin or z > 0.8: pon(M, a, campana("D6" if animo != "triste" else "F#5", 0.26), 0.35, 0.3); pon(M, a + 0.3, campana("A5", 0.22), 0.35, -0.3)
        elif animo == "alegre":
            pu = 60 / 116 / 2; i = 0; t = a
            while t < b - 0.04: pon(M, t, pizz(A[[0, 2, 1, 3, 2, 3, 1, 2][i % 8] % len(A)], 0.62 if i % 4 == 0 else 0.42), 0.95, 0.25 * (-1) ** i); (i % 4 == 2) and pon(M, t, filtro(X.r.standard_normal(2200), "high", 6500) * np.exp(-np.arange(2200) / 420), 0.05); t += pu; i += 1
            pon(M, a, piano(A[0], d, 0.4), 0.45); pon(M, a, campana(A[-1][:-1] + "6", 0.22), 0.3)
        elif animo == "epica":
            for q in A: pon(M, a, cuerdas(q, d + 0.1, 0.42 + 0.3 * z, at=0.12, brillo=1500 + 1400 * z, crece=0.5, tremolo=6.4 if z > 0.3 else 0), 0.9)
            pon(M, a, golpe(0.55 + 0.35 * z), 0.85); d > 1.6 and pon(M, a + d * 0.5, golpe(0.35 + 0.2 * z), 0.6); d > 1.2 and pon(M, b - min(1.2, d * 0.6), subida(min(1.2, d * 0.6), 0.5 * z + 0.2), 0.7)
        else:
            for q in A[:2]: pon(M, a - 0.1, cuerdas(q, d + 0.3, 0.42, at=1.0, brillo=520 + 500 * z, tremolo=9 if z > 0.6 else 0), 1.0)
            t = a + 0.4
            while t < b: pon(M, t, pizz(A[2], 0.3 + 0.2 * z), 0.6, float(X.r.uniform(-0.5, 0.5))); t += float(X.r.choice([0.6, 0.9, 1.35]))
            pon(M, a, golpe(0.4, 58, 33), 0.8)
    M = M + 0.34 * convolucion(M, reverb(2.6)); return filtro(M, "high", 38)

def hacer(proy, callado=False):
    import json
    H = historia(proy); TI = json.loads((Path(proy) / "tiempos.json").read_text()); D = TI["dur"]; N = int(round(D * SR)); t = np.arange(N) / SR; PZ = planos(H); T = TI["planos"]; Es = (SKILL / "motor" / "escenarios.js").read_text(); ESC = {}
    for l in Es.splitlines():
        if l.startswith('  "'): k, v = l.strip().rstrip(",").split(": ", 1); ESC[json.loads(k)] = json.loads(v)
    V = np.zeros((2, N)); A = np.zeros((2, N)); E = np.zeros((2, N)); quien = [q for q in H.get("personajes", {})]; hay_voz = False
    # --- voces: cada persona con su lugar en el estéreo, presencia y un toque de sala
    por = {}
    for p in T:
        for f in p["frases"]:
            w = Path(proy) / "voces" / f"{f['clave']}.wav"
            if f.get("real"): x = leer(w); e = K.energia(x); x = x * 0.16 / rms(x[e > e.max() * 0.25]); por.setdefault(f["quien"], np.zeros(N)); i = int(f["ini"] * SR); s0 = max(0, -i); i = max(0, i); m = min(len(x) - s0, N - i); por[f["quien"]][i:i + m] += x[s0:s0 + m]; hay_voz = True
    sala = reverb(0.55, 4200, 0.009, 5)
    for q, x in por.items():
        pan = 0 if q not in quien else (-0.1 if quien.index(q) % 2 == 0 else 0.1); x = filtro(x, "high", 85); x = x + 0.30 * filtro(x, "high", 2600, 1) - 0.18 * filtro(x, "band", [220, 420], 1); e = np.sqrt(filtro(x ** 2, "low", 4, 2).clip(1e-12)); x = x * filtro(np.minimum(1.25, (0.12 / np.maximum(e, 0.04)) ** 0.35), "low", 6, 2).clip(0.3, 1.25); ea = K.energia(x); x = np.tanh(x * 0.17 / rms(x[ea > ea.max() * 0.25])); pon(V, 0, x, 1, pan)      # todos hablan igual de fuerte, tengan una frase o cincuenta; y = convolucion(np.vstack([x, x]), sala); V += y / (np.abs(y).max() + 1e-9) * 0.055
    # --- ambiente y efectos por plano
    a0, act = 0.0, None
    for k, (i, e, p, L) in enumerate(PZ):
        a, b = T[k]["t0"], T[k]["t0"] + T[k]["dur"]; pre = ESC.get(e.get("escenario"), {}); lug = e.get("lugar") or pre.get("lugar", ""); op = {**(pre.get("op") or {}), **(e.get("op") or {})}; cli = e.get("clima", pre.get("clima")); noche = op.get("noche") or op.get("hora") in ("noche", "terror", "tormenta") or op.get("ambiente") in ("noche", "terror"); tormenta = cli == "tormenta"; cli = "lluvia" if tormenta else cli; dentro0 = lug == "interior"; lug = "cuarto" if dentro0 else ("playa" if op.get("mar") else SUENA.get(op.get("suelo", "pasto"), "parque")) if lug == "exterior" else lug; dentro = lug in {"cuarto", "sala", "cocina", "salon", "pasillo", "cafeteria", "hospital", "oficina", "super", "biblioteca", "gimnasio", "cine", "carcel", "laboratorio", "iglesia", "arcade", "pizzeria", "trono", "nave", "metro"}; amb = p.get("ambiente", e.get("ambiente", 1)); g = 20 * np.log10(max(amb, 1e-3)) if isinstance(amb, (int, float)) else 0
        if amb:
            d = b - a
            for r in rayos(a, b) if tormenta else []: q = son("trueno") if "trueno" in ARCH else FAB["trueno"](); q = filtro(q, "low", 900) if dentro else q; pon(E, r + 0.32, q, 10 ** ((-19 if dentro else -13) / 20) / max(1e-6, float(np.abs(q).max())))
            if cli == "lluvia": cama(A, filtro(son("rain"), "low", 1500) if dentro else son("rain"), a, b, (-41 if dentro else -31) + g)
            if cli == "nieve" or lug in ("nieve", "polo"): cama(A, X.viento(d + 1), a, b, -40 + g)
            if lug == "calle" or lug in ("azotea", "gasolinera"): cama(A, son("amb-city"), a, b, -42 + g)
            if lug in GENTE: cama(A, son("amb-campus"), a, b, -38 + g)
            if lug in VERDE and cli != "lluvia":
                if noche: cama(A, X.grillos(d + 0.5), a, b, -46 + g)
                else: cama(A, son("amb-park"), a, b, -38 + g); [pon(A, a + float(q), X.pajaro(), 10 ** (float(X.r.uniform(-38, -31)) / 20), float(X.r.uniform(-0.7, 0.7))) for q in X.r.uniform(0, d, int(d * 0.7))]
            if lug in ("playa", "barco"): cama(A, X.olas(d + 1), a, b, -33 + g)
            if lug == "mar": cama(A, filtro(X.r.standard_normal((2, int((d + 1) * SR))), "low", 260), a, b, -34 + g)
            if lug in ("desierto", "luna", "andes", "cementerio"): cama(A, X.viento(d + 1, 140, 620), a, b, -42 + g)
            if op.get("fogata") or lug in ("volcan", "sala"): cama(A, X.fuego(d + 0.5), a, b, (-34 if lug == "volcan" else -43) + g)
            if dentro or lug in ("nave", "luna"): cama(A, filtro(X.r.standard_normal((2, int((d + 1) * SR))), "low", 420), a, b, -54 + g)
        def cuando(v, F=T[k]["frases"], a=a, b=b):
            if isinstance(v, (int, float)): return a + float(v)
            if v == "fin": return b - 0.6
            if str(v).startswith("palabra:"): return next((q[1] for f in F for q in f["palabras"] if limpia(q[0]) == limpia(v[8:])), a)
            m = __import__("re").match(r"frase:(\d+)(\.fin)?$", str(v)); return F[int(m[1]) - 1]["t1" if m[2] else "t0"] if m and int(m[1]) <= len(F) else a
        con = {q: {**((e.get("con") or {}).get(q) or {}), **((p.get("con") or {}).get(q) or {})} for q in set((e.get("con") or {})) | set((p.get("con") or {}))}; en = p.get("quien") or p.get("de") or [f["quien"] for f in T[k]["frases"]]; en = [en] if isinstance(en, str) else en
        for q in en:
            c = con.get(q, {}); m = c.get("mano"); m = {"obj": m} if isinstance(m, str) else (m or {}); w = c.get("camina")
            if w:
                i0, i1 = a + w.get("desde", 0), min(b, a + w.get("hasta", T[k]["dur"])); v = float(np.hypot(*(np.array(w.get("a", [0, 0])) - np.array(w.get("de", [0, 0])))) / max(0.1, i1 - i0)); vu = max(0.6, v / 0.28); med = min(0.95, 0.42 + 0.07 * vu) / 0.36 if v > 1.35 else min(0.6, 0.25 + 0.108 * vu) / 0.62; an = (H["personajes"].get(q) or {}).get("animal"); hz = (2.4 + v * 2.2) if an else (1.5 + v * 0.75); hz = hz if an else vu / med; u = i0 + 0.02; su = "agua" if cli == "lluvia" and not dentro else SUELO.get(lug, "piso")
                while u < i1: pon(E, u, X.pisada(su), 10 ** ((-34 if an else -27) / 20), float(X.r.uniform(-0.15, 0.15))); u += 1 / hz
            if m.get("obj") == "paraguas" and cli == "lluvia":
                for u in X.r.uniform(a, b, int((b - a) * 34)): n = int(0.05 * SR); s = np.arange(n) / SR; pon(A, float(u), np.sin(2 * np.pi * float(X.r.uniform(190, 420)) * s) * np.exp(-s / 0.007) + 0.35 * X.r.standard_normal(n) * np.exp(-s / 0.003), 10 ** (float(X.r.uniform(-47, -33)) / 20), float(X.r.uniform(-0.7, 0.7)))
            if m.get("saca") is not None: pon(E, a + m["saca"] + 0.05, X.papel(0.42), 0.075, 0.2)
            pt = m.get("pantalla") or {}
            if pt.get("app") == "chat": [pon(E, a + z[2], son("notif"), 10 ** (-17 / 20) / (np.abs(son("notif")).max())) for z in pt.get("msgs", []) if len(z) > 2 and z[2] > 0.05 and z[0] not in ("yo", q)]
            if pt.get("app") == "llamada" and pt.get("entrante", 1): [pon(E, u, son("vibrate"), 10 ** (-19 / 20) / np.abs(son("vibrate")).max()) for u in np.arange(a + 0.1, b - 0.3, 1.5)]
            if pt.get("app", "") == "bloqueo": [pon(E, a + z[2], son("vibrate"), 10 ** (-19 / 20) / np.abs(son("vibrate")).max()) for z in pt.get("notifs", []) if len(z) > 2 and z[2] > 0.05]
        mv = p.get("camara") or []; mv = [mv] if isinstance(mv, str) else mv
        if any(q.startswith("golpe") for q in mv): u = cuando(p.get("golpeEn", 0.25)); pon(E, u - 0.05, golpe(0.8), 0.3); pon(E, u - 0.12, son("whoosh-a"), 10 ** (-20 / 20) / np.abs(son("whoosh-a")).max())
        if p.get("entra") in ("flash", "blanco"): pon(E, a - 0.15, son("whoosh-b"), 10 ** (-19 / 20) / np.abs(son("whoosh-b")).max())
        for z in p.get("sonidos") or []:
            z = [z] if isinstance(z, str) else z; y = efecto(z[0], proy)
            if y is not None: y = np.atleast_2d(y); pon(E, cuando(z[1]) if len(z) > 1 else a, y / (np.abs(y).max() + 1e-9), 10 ** ((z[2] if len(z) > 2 else DBS.get(z[0], -18)) / 20))
    # --- música: cambia de acorde en los cortes y crece donde la historia lo pide
    MU = H.get("musica", {"animo": "tierna"}); MU = {"animo": MU} if isinstance(MU, str) else (MU or {"animo": "ninguna"}); M = np.zeros((2, N)); clim = MU.get("sube", [T[-1]["id"]]); clim = [clim] if isinstance(clim, str) else clim; ids = [p["id"] for p in T]
    for q in [*clim, *([MU["giro"]] if MU.get("giro") else [])]: q in ids or print(f"AVISO la música menciona el plano «{q}», que no existe")
    if MU.get("archivo"):
        x = leer(Path(proy) / MU["archivo"], 2)[:, int(MU.get("desde", 0) * SR):]; pon(M, MU.get("entra", 0), x)
    elif MU.get("animo", "tierna") != "ninguna":
        if MU["animo"] not in ANIMO: sys.exit(f"Ánimo de música desconocido: {MU['animo']}. Hay: {', '.join(ANIMO)}, ninguna")
        S, c, tr = [[], []], 0, 0; gi = ids.index(MU["giro"]) if MU.get("giro") in ids else 10 ** 6
        for k, p in enumerate(T):
            if k == gi: tr, c = 1, 0
            n = max(1, int(round(p["dur"] / 3.0))); z = 1.0 if p["id"] in clim else 0.65 if tr else 0.25 + 0.35 * k / len(T)
            for j in range(n): S[tr].append((p["t0"] + p["dur"] * j / n, p["t0"] + p["dur"] * (j + 1) / n, c, z)); c += 1
        if S[1] and S[1][-1][2] % 4: S[1][-1] = (*S[1][-1][:2], 0, S[1][-1][3])
        for s, an in zip(S, (MU["animo"], MU.get("despues", "tierna"))):
            if s: M += musica(an, s, N)
    limpia_ = MU.get("nivela") is False      # pista ya mezclada (música con efectos): se respetan sus niveles y solo baja un poco, sin bombear, cuando hablan
    if limpia_: M = M * MU.get("volumen", 1.0)
    elif np.abs(M).max() > 1e-6:
        e = np.sqrt(filtro((M ** 2).mean(0), "low", 0.5, 1).clip(1e-10)); M = M * (rms(M) / np.maximum(e, rms(M) * 0.12)) ** 0.5; vol = MU.get("volumen", 1.0); P0 = []
        for k, p in enumerate(T): db = -18.5 if p["id"] in clim else (-30 if p["frases"] else -22.5) - (0 if p["frases"] or k else 1); P0 += [(p["t0"] + min(0.35, p["dur"] * 0.4), db), (p["t0"] + p["dur"] - min(0.35, p["dur"] * 0.4), db)]
        M = M / rms(M) * 10 ** (np.interp(t, *zip(*P0)) / 20) * vol
    hay = np.sqrt(filtro((V ** 2).mean(0), "low", 3.2, 1).clip(0)); baja = 1 / (1 + (hay / 0.04) ** 1.4 * 1.1)
    if limpia_: baja = 0.62 + 0.38 * filtro(baja, "low", 1.2, 1).clip(0, 1)
    x = V * 0.8 + M * (0.3 + 0.7 * baja) + A * (0.5 + 0.5 * baja) + E; x = filtro(x, "high", 28); x *= np.clip(t / 0.05, 0, 1) * np.clip((D - t) / 0.5, 0, 1) ** 0.9; out = Path(proy) / "mezcla.wav"
    def lufs(p): q = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; q = q[q.rindex("Summary"):]; import re; f = lambda k: float(re.search(k + r":\s+(-?[\d.]+|-inf)", q)[1]); return f("I"), f("Peak")
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    def limita(y, techo=0.78): p = maximum_filter1d(np.abs(y).max(0), int(0.006 * SR)); q = np.minimum(1, techo / np.maximum(p, 1e-9)); q = -maximum_filter1d(-q, int(0.03 * SR)); return np.clip(y * uniform_filter1d(uniform_filter1d(q, int(0.015 * SR)), int(0.013 * SR)), -techo, techo)
    g = 1.0
    for _ in range(5):
        K.guardar(out, limita(x * g)); lu, pk = lufs(out)
        if lu < -60: break
        g *= 10 ** ((-14 - lu) / 20)
    if not callado:
        print(f"Mezcla: {lu:.1f} LUFS, pico {pk:.1f} dB" + ("" if hay_voz else " (sin voces todavía)")); db = lambda z, a, b: 20 * np.log10(rms(z[:, int(a * SR):int(b * SR)])); fo = M * (0.3 + 0.7 * baja) + A * (0.5 + 0.5 * baja) + E; bajo = []
        for p in T:
            for f in p["frases"]:
                if not f.get("real"): continue
                a, b = int(f["t0"] * SR), int(f["t1"] * SR); v, w = V[:, a:b] * 0.8, fo[:, a:b]; en = K.energia(v.mean(0)); on = en > en.max() * 0.2; di = 20 * np.log10(rms(v[:, on]) / rms(w[:, on]))      # se compara solo donde suena la voz
                if di < 8: bajo.append(f"{f['clave']} (+{di:.0f} dB)")
        print("Todas las voces quedan claras sobre el fondo." if not bajo else "AVISO frases algo tapadas: " + ", ".join(bajo) + " → baja musica.volumen o ambiente")
    return out
