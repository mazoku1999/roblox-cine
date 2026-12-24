"""Piezas compartidas: leer la historia, audio y herramientas de la Mac."""
import glob, hashlib, json, os, re, shutil, subprocess, sys, unicodedata, wave
from pathlib import Path
import numpy as np
SKILL = Path(__file__).resolve().parent.parent; SR = 44100; FPS = 24
def letra(t):
    from PIL import ImageFont
    f = next((p for p in ("/System/Library/Fonts/Helvetica.ttc", "C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf") if os.path.exists(p)), None); return ImageFont.truetype(f, t) if f else ImageFont.load_default(t)
FORMATOS = {"vertical": (1080, 1920), "horizontal": (1920, 1080), "cuadrado": (1080, 1080), "4:5": (1080, 1350)}
def medidas(H): return FORMATOS.get(H.get("formato") or "vertical", FORMATOS["vertical"])

def corre(a, **k): return subprocess.run([shutil.which(a[0]) or a[0], *a[1:]], capture_output=True, text=True, **k)      # which: en Windows npx es npx.cmd
def sin_gpu():
    """True si toca dibujar con el procesador (servidores, máquinas virtuales). ESTUDIO_CPU=1 lo fuerza."""
    if "ESTUDIO_CPU" not in os.environ and sys.platform.startswith("linux") and not any(os.path.exists(p) for p in ("/dev/nvidia0", "/dev/dri/renderD128", "/dev/dxg")): os.environ["ESTUDIO_CPU"] = "1"
    return os.environ.get("ESTUDIO_CPU") == "1"
def a_la_vez(n, cuantos=99): return max(1, min(1 if sin_gpu() else n, cuantos))
def estira(ent, sal, tempo=1.0, tono=0.0, _f=[]):
    """cambia velocidad y tono de una voz; si ffmpeg no trae rubberband, lo hace con filtros básicos"""
    if not _f: _f.append("rubberband" in corre(["ffmpeg", "-hide_banner", "-filters"]).stdout)
    r = 2 ** (tono / 12); f = f"rubberband=tempo={tempo}:pitch={r}" if _f[0] else f"aresample={SR},asetrate={int(SR * r)},aresample={SR},atempo={tempo / r}"
    return corre(["ffmpeg", "-v", "error", "-y", "-i", str(ent), "-af", f, str(sal)])
def limpia(s): return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in unicodedata.normalize("NFD", s.lower().replace("ñ", "\0")) if not unicodedata.combining(c)).replace("\0", "ñ"))
def quita_marcas(s): return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]|<[^>]*>", " ", s)).strip()      # [susurra], <pausa>: instrucciones para el TTS, no se dicen
def historia(p):
    f = Path(p) / "historia.json"
    if not f.exists(): sys.exit(f"No encuentro {f}. Crea el proyecto con: estudio.py nuevo {p}")
    try: import biblioteca; return biblioteca.expande(json.loads(f.read_text()))
    except json.JSONDecodeError as e: sys.exit(f"historia.json tiene un error de escritura en la línea {e.lineno}, columna {e.colno}: {e.msg}")
def planos(H):
    """[(id, escena, plano, líneas)] en orden. Cada línea: dict quien, texto, y opciones"""
    out, n, vistos = [], 0, set()
    for e in H.get("escenas", []):
        for p in e.get("planos", []):
            n += 1; i = p.get("id") or f"p{n:02d}"
            if i in vistos: sys.exit(f'Hay dos planos con el id "{i}".')
            vistos.add(i); L = []
            for k, l in enumerate(p.get("dice") or []):
                d = {"quien": l[0], "texto": l[1], **(l[2] if len(l) > 2 else {})} if isinstance(l, list) else dict(l); d["clave"] = f"{i}_{k + 1}_{d['quien']}"; L.append(d)
            out.append((i, e, p, L))
    return out
def leer(p, canales=1):
    """cualquier formato → float mono 44.1 kHz (o estéreo)"""
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", str(canales), "-ar", str(SR), "-"], capture_output=True).stdout; x = np.frombuffer(b, np.float32).astype(float); return x if canales == 1 else x.reshape(-1, 2).T
def guardar(p, y):
    y = np.atleast_2d(y); Path(p).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(p), "wb") as w: w.setnchannels(y.shape[0]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1).T * 32767).astype("<i2").tobytes())
def energia(x, ms=12):
    from scipy.signal import butter, sosfiltfilt
    return np.sqrt(sosfiltfilt(butter(1, 1000 / ms / 6.28 * 1.6 / (SR / 2), output="sos"), np.r_[x, np.zeros(64)] ** 2)[: len(x)].clip(1e-12))
def suena(x):
    """inicio y fin de lo que de verdad se oye, en segundos"""
    e = energia(x); on = np.flatnonzero(e > max(e.max() * 0.045, 1e-4)); return (on[0] / SR, on[-1] / SR) if len(on) else (0.0, len(x) / SR)
def huella(*a): return hashlib.sha1(json.dumps(a, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
def modelo_whisper():
    c = [os.environ.get("WHISPER_MODELO", "")] + [str(p) for q in ("small", "medium", "large*", "base") for d in ("~/.cache/hyperframes/whisper/models", "~/.cache/whisper.cpp", "~/.cache/whisper", "/opt/homebrew/share/whisper-cpp") for p in glob.glob(os.path.expanduser(f"{d}/ggml-{q}.bin"))]
    m = next((p for p in c if p and os.path.exists(p)), None); return m if m and shutil.which("whisper-cli") else None

def por_pausas(e, P, v0, v1, minimo=0.2):
    """sin transcriptor: une cada pausa que se oye con un signo de puntuación del guion. [[ini, fin]] por palabra, o None si no hay pausas que usar"""
    q = np.flatnonzero(np.diff(np.r_[0, (e[int(v0 * SR):int(v1 * SR)] <= e.max() * 0.06).astype(int), 0])).reshape(-1, 2) / SR + v0; q = [tuple(r) for r in q if r[1] - r[0] >= minimo]
    C = [i + 1 for i in range(len(P) - 1) if re.search(r"[.,;:!?…—][\"'»”)]*$", P[i]) or P[i + 1][0] in "¿¡—"]
    q = sorted(sorted(q, key=lambda r: r[0] - r[1])[: len(C)])
    if not q: return None
    L = [len(limpia(p)) + 1 for p in P]; I = [v0] + [r[1] for r in q]; F = [r[0] for r in q] + [v1]; ritmo = sum(b - a for a, b in zip(I, F)) / sum(L); mejor = {0: (0.0, [])}
    for k, (a, b) in enumerate(zip(I, F)):                                 # reparte los signos para que cada tramo dure lo que piden sus letras
        nuevo = {}
        for i, (c, H) in mejor.items():
            for j in ([len(P)] if k == len(I) - 1 else [x for x in C if x > i]):
                v = c + (b - a - sum(L[i:j]) * ritmo) ** 2
                if j > i and (j not in nuevo or v < nuevo[j][0]): nuevo[j] = (v, H + [(i, j)])
        mejor = nuevo
    if len(P) not in mejor: return None
    T = []
    for (i, j), a, b in zip(mejor[len(P)][1], I, F):
        for k in range(i, j): d = (b - a) * L[k] / sum(L[i:j]); T.append([a, a + d]); a += d
    return T
def alinear(wav, texto, idioma="es"):
    """[[palabra, ini, fin]] con las palabras del guion y los tiempos del audio. Usa whisper-cli (local); si no está, reparte por energía."""
    import difflib, tempfile
    x = leer(wav); v0, v1 = suena(x); P = quita_marcas(texto).split(); P = [p for p in P if limpia(p)]; W = []; m = modelo_whisper()
    if m:
        with tempfile.TemporaryDirectory() as d:
            f = d + "/a.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", "apad=pad_dur=0.6", "-ar", "16000", "-ac", "1", f]); tam = re.search(r"ggml-(\w+)", m)[1]
            corre(["whisper-cli", "-m", m, "-l", idioma, "-ml", "1", "-sow", "-ojf", "-of", d + "/a", "-f", f, "--prompt", quita_marcas(texto)[:200]] + (["-dtw", tam] if tam in ("small", "base", "medium", "tiny") else []))
            if os.path.exists(d + "/a.json"):
                for s in json.loads(Path(d + "/a.json").read_bytes().decode("utf-8", "replace"))["transcription"]:
                    if limpia(s["text"]): W.append([s["text"].strip(), s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000])
    A, B = [limpia(p) for p in P], [limpia(w[0]) for w in W]; T = [None] * len(P); sm = difflib.SequenceMatcher(None, A, B, autojunk=False); acierto = sum(b.size for b in sm.get_matching_blocks()) / max(1, len(A))
    for b in sm.get_matching_blocks():
        for k in range(b.size): T[b.a + k] = [min(max(W[b.b + k][1], v0), v1), min(max(W[b.b + k][2], v0), v1)]
    if not W and P: T = por_pausas(energia(x), P, v0, v1) or T
    # huecos: se reparten por largo de palabra entre los vecinos conocidos
    i = 0
    while i < len(P):
        if T[i]: i += 1; continue
        j = i
        while j < len(P) and not T[j]: j += 1
        a = T[i - 1][1] if i else v0; b = T[j][0] if j < len(P) else v1; L = [len(limpia(p)) + 1 for p in P[i:j]]; s = sum(L); c = a
        for k in range(i, j): d = (b - a) * L[k - i] / s; T[k] = [c, c + d]; c += d
        i = j
    # ninguna palabra puede durar menos de lo que se tarda en decirla (whisper a veces amontona las últimas)
    fin = v1
    for k in range(len(P) - 1, -1, -1):
        m0 = 0.05 * len(limpia(P[k])) + 0.05; T[k][1] = min(max(T[k][1], T[k][0]), fin); T[k][0] = max(v0, min(T[k][0], T[k][1] - m0)); fin = T[k][0] if k and T[k - 1][1] > T[k][0] else fin if not k else max(T[k][0], T[k - 1][1])
    for k in range(1, len(P)): T[k][0] = max(T[k][0], T[k - 1][0] + 0.05); T[k][1] = max(T[k][1], T[k][0] + 0.05)
    # se ajusta a lo que suena: cada palabra empieza donde hay voz
    e = energia(x); th = e.max() * 0.06
    for k, t in enumerate(T):
        t[1] = max(t[1], t[0] + 0.06); a, b = int(t[0] * SR), int(t[1] * SR); s = e[a:b]
        if len(s) and (s > th).any(): on = np.flatnonzero(s > th); t[0], t[1] = (a + on[0]) / SR, (a + on[-1]) / SR
    if T: T[0][0] = min(T[0][0], v0 + 0.02); T[-1][1] = max(T[-1][1], v1 - 0.02)
    return [[p, round(t[0], 3), round(max(t[1], t[0] + 0.05), 3)] for p, t in zip(P, T)], acierto if m else None
