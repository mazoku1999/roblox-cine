"""Voces con cualquier TTS. Cada personaje trae en historia.json su "voz": {"tts": "mac|elevenlabs|qwen|comando|archivo", ...}. Ver references/voces.md
   Deja <proyecto>/voces/<plano>_<n>_<quien>.wav y .json (texto y tiempos de cada palabra). Solo rehace lo que cambió."""
import json, os, shlex, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from comun import *

def fija():
    """cuenta de Modal para las voces: "voces" en ~/.roblox-cine.json, o la que se dejó fija con «modal NOMBRE»"""
    f = Path.home() / ".roblox-cine.json"; d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}; return d.get("voces") or d.get("cuenta")
SISTEMA = ("mac", "sistema")                      # la voz gratis que trae la computadora: Mac, Windows o Linux (espeak-ng)
MAC = {"es": {"boy": "Eddy (Español (México))", "girl": "Paulina"}, "en": {"boy": "Reed (Inglés (EE. UU.))", "girl": "Samantha"}}
DE_PAGO = {"elevenlabs": "gasta créditos de tu cuenta de ElevenLabs", "qwen": "enciende una GPU de Modal (unos US$0.02 a US$0.05 por tanda; la primera vez tarda unos minutos más)"}
BANCO = SKILL / "recursos" / "voces"

def _voz(H, q, n=0):
    d = H.get("personajes", {}).get(q) or {}; return d.get("voz") or (_voz(H, d["base"], n + 1) if d.get("base") in H.get("personajes", {}) and d["base"] != q and n < 6 else None)
def config(H, quien):
    v = dict(_voz(H, quien) or (H.get("voces") or {}).get(quien) or H.get("voz") or {}); v.setdefault("tts", "mac"); return v
def genero(H, q, n=0):
    d = H.get("personajes", {}).get(q) or {}
    if not d.get("tipo") and d.get("base") in H.get("personajes", {}) and d["base"] != q and n < 6: return genero(H, d["base"], n + 1)
    return "girl" if (d.get("tipo") or _base(d.get("base"))) == "girl" else "boy"
def _base(n):
    t = (SKILL / "motor" / "reparto.js").read_text(); m = re.search(rf"^\s*{re.escape(n or '-')}:\s*\{{(.*)$", t, re.M); return "girl" if m and 'tipo: "girl"' in m[1] else "boy"
def de_prueba(H, q):
    """voz gratis de la Mac para borradores: respeta la suya si ya es de la Mac; si no, una distinta por personaje, más aguda si es niño"""
    c = config(H, q)
    if c["tts"] in SISTEMA and (c.get("voz") or c.get("tono")): return c
    idi, g = H.get("idioma", "es"), genero(H, q); hay = corre(["say", "-v", "?"]).stdout if sys.platform == "darwin" else ""; O = ({"girl": ["Paulina", "Flo (Español (México))", "Shelley (Español (México))"], "boy": ["Eddy (Español (México))", "Reed (Español (México))", "Rocko (Español (México))"]} if idi == "es" else {"girl": ["Samantha", "Flo (Inglés (EE. UU.))"], "boy": ["Reed (Inglés (EE. UU.))", "Eddy (Inglés (EE. UU.))"]})[g]; O = [v for v in O if v in hay] or [MAC.get(idi, MAC["es"])[g]]
    ig = [p for p in H.get("personajes", {}) if genero(H, p) == g and not H["personajes"][p].get("animal")]; b = (H.get("personajes", {}).get(q) or {}).get("base", ""); v = {"tts": "mac", "voz": O[(ig.index(q) if q in ig else 0) % len(O)]}
    if (H.get("personajes", {}).get(q) or {}).get("escala", 1) < 0.9: v["tono"] = 4
    if b in ("abuela", "abuelo"): v["velocidad"] = 150; v["tono"] = -2
    return v
def pega(y, sal, vel=1.0):
    """recorta silencios de los bordes y guarda"""
    a, b = suena(y); y = y[max(0, int((a - 0.06) * SR)):int((b + 0.22) * SR)].copy(); f, g = min(len(y) // 4, int(0.02 * SR)), min(len(y) // 3, int(0.12 * SR)); y[:f] *= np.linspace(0, 1, f); y[len(y) - g:] *= np.linspace(1, 0, g) ** 1.5; guardar(sal, y / max(1e-6, np.abs(y).max()) * 0.85)
    if abs(vel - 1) > 0.01: t = str(sal) + ".t.wav"; estira(sal, t, vel); os.replace(t, sal)

def mac(L, v, sal, H, q, idi):
    with tempfile.TemporaryDirectory() as d:
        voz = v.get("voz") or MAC.get(idi, MAC["es"])[genero(H, q)]; r = corre(["say", "-v", voz, "-r", str(v.get("velocidad", 175)), "-o", d + "/a.aiff", quita_marcas(L["texto"])])
        if r.returncode: sys.exit(f"La voz de Mac «{voz}» no está disponible. Mira las que hay con: say -v '?'")
        y = leer(d + "/a.aiff")
        if v.get("tono"): estira(d + "/a.aiff", d + "/b.wav", 1, v["tono"]); y = leer(d + "/b.wav")
        pega(y, sal)
PS = """Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$v = @($s.GetInstalledVoices() | ? { $_.Enabled } | % { $_.VoiceInfo }); $m = @($v | ? { $_.Culture.TwoLetterISOLanguageName -eq $env:RC_IDI })
$c = @($v | ? { $_.Name -eq $env:RC_VOZ }) + @($m | ? { [string]$_.Gender -eq $env:RC_GEN }) + $m + @($v | ? { [string]$_.Gender -eq $env:RC_GEN }) + $v
if ($c.Count -gt 0) { $s.SelectVoice($c[0].Name) }; $s.Rate = [int]$env:RC_VEL; $s.SetOutputToWaveFile($env:RC_SAL); $s.Speak($env:RC_TXT); $s.Dispose(); Write-Output $m.Count"""
def sistema(L, v, sal, H, q, idi):
    """voz gratis de la computadora. En Windows y Linux, cada personaje se distingue por su tono"""
    if sys.platform == "darwin": return mac(L, v, sal, H, q, idi)
    g = genero(H, q); mis = [p for p in H.get("personajes", {}) if genero(H, p) == g]; k = mis.index(q) if q in mis else 0; tono = v.get("tono", 0) + [0, 2.5, -2, 4.5][k % 4]; vel = v.get("velocidad", 175); txt = quita_marcas(L["texto"])
    with tempfile.TemporaryDirectory() as d:
        a = os.path.join(d, "a.wav")
        if os.name == "nt":
            r = corre(["powershell", "-NoProfile", "-NonInteractive", "-Command", PS], env={**os.environ, "RC_IDI": idi, "RC_GEN": "Female" if g == "girl" else "Male", "RC_VOZ": v.get("voz", ""), "RC_VEL": str(round((vel - 175) / 20)), "RC_SAL": a, "RC_TXT": txt})
            if r.stdout.strip() == "0" and not getattr(sistema, "aviso", 0): sistema.aviso = 1; print(f"   Windows no tiene una voz instalada en «{idi}»: uso otra solo para medir tiempos. Agrega una en Configuración > Hora e idioma > Voz.")
        else:
            x = shutil.which("espeak-ng") or shutil.which("espeak") or sys.exit("Falta una voz de prueba. Instálala con: sudo apt install espeak-ng (o usa otro TTS: references/voces.md)"); r = corre([x, "-v", v.get("voz") if "+" in v.get("voz", "") else ("es-419" if idi == "es" else "en-us") + ("+f3" if g == "girl" else "+m3"), "-s", str(round(vel * 0.92)), "-w", a, txt])
        if not os.path.exists(a) or os.path.getsize(a) < 800: sys.exit("La voz de la computadora no dio audio: " + (r.stderr or r.stdout)[-500:])
        if abs(tono) > 0.01: estira(a, os.path.join(d, "b.wav"), 1, tono); a = os.path.join(d, "b.wav")
        pega(leer(a), sal)
def elevenlabs(L, v, sal, H, q, idi):
    if not v.get("id"): sys.exit(f'Falta "id" de la voz de ElevenLabs para {q}. Búscala con: npx -y @elevenlabs/cli@latest voices search')
    with tempfile.TemporaryDirectory() as d:
        a = ["npx", "-y", "@elevenlabs/cli@latest", "text-to-speech", "convert", "--voice-id", v["id"], "--text", L["texto"] if any(k in v.get("modelo", "") for k in ("v3", "v4")) else quita_marcas(L["texto"]), "--model-id", v.get("modelo", "eleven_multilingual_v2"), "--output-format", "mp3_44100_128", "-o", d + "/a.mp3"]
        if "v4" in v.get("modelo", ""): a += ["--language-code", idi]
        if v.get("ajustes"): a += ["--voice-settings", json.dumps(v["ajustes"])]
        if v.get("semilla") is not None: a += ["--seed", str(v["semilla"])]
        r = corre(a)
        if not os.path.exists(d + "/a.mp3") or os.path.getsize(d + "/a.mp3") < 800: sys.exit("ElevenLabs no devolvió audio: " + (r.stderr or r.stdout)[:500])
        pega(leer(d + "/a.mp3"), sal)
def comando(L, v, sal, H, q, idi):
    """cualquier otro TTS: {"tts":"comando","comando":"python3 mi_tts.py --texto {texto} --salida {salida}"} · también {voz} {idioma} {tono}"""
    with tempfile.TemporaryDirectory() as d:
        t = d + "/a." + v.get("formato", "wav"); c = [p.format(texto=quita_marcas(L["texto"]) if not v.get("marcas") else L["texto"], salida=t, voz=v.get("voz", ""), idioma=idi, tono=L.get("tono", "")) for p in shlex.split(v["comando"])]; r = corre(c, cwd=v.get("carpeta"))
        if not os.path.exists(t): sys.exit(f"El comando de voz de {q} no creó el audio: " + (r.stderr or r.stdout)[-600:])
        pega(leer(t), sal)
def archivo(L, v, sal, H, q, idi, proy, orden):
    f = L.get("archivo")
    if not f:
        c = sorted(p for p in (Path(proy) / v.get("carpeta", "grabaciones")).glob("*") if p.suffix.lower() in (".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus")); c = [p for p in c if limpia(q) in limpia(p.stem)] or c
        if orden >= len(c): sys.exit(f"Falta la grabación {orden + 1} de {q} en la carpeta {v.get('carpeta', 'grabaciones')}.")
        f = c[orden]
    y = leer(Path(proy) / f); r = L.get("tramo"); pega(y[int(r[0] * SR):int(r[1] * SR)] if r else y, sal)

def partir(y, wav, lineas, idi):
    """una toma con todas las líneas de un personaje → una pieza por línea, cortando en el silencio más hondo entre ellas"""
    W, ac = alinear(wav, " ".join(quita_marcas(l["texto"]) for l in lineas), idi); e = energia(y, 30); out, i, cor = [], 0, [0.0]
    for l in lineas[:-1]:
        i += len([p for p in quita_marcas(l["texto"]).split() if limpia(p)]); a, b = W[i - 1][2], W[i][1]; a, b = min(a, b), max(a, b) + 0.02; s = e[int(a * SR):int(b * SR)]; cor.append(a + (int(np.argmin(s)) / SR if len(s) else 0))
    cor.append(len(y) / SR); return [y[int(a * SR):int(b * SR)] for a, b in zip(cor, cor[1:])], ac
def qwen(H, q, v, LL, V, idi):
    """voz nueva desde una descripción (o desde una referencia del banco o tuya), en tu cuenta de Modal"""
    d = V / "_modal"; d.mkdir(exist_ok=True); ref = v.get("referencia"); P = {"id": q, "lineas": [quita_marcas(l["texto"]) for l in LL], "voz": v.get("descripcion", ""), "semilla": v.get("semilla", 11), "temp": v.get("temp", 0.8)}
    if ref:
        b = next((p for p in (Path(str(V.parent)) / ref, BANCO / f"{ref}.wav") if p.exists()), None)
        if not b: sys.exit(f"No encuentro la voz de referencia «{ref}» de {q} (busqué en el proyecto y en {BANCO}).")
        P["ref"] = str(b); P["ref_texto"] = v.get("texto_referencia") or json.loads(b.with_suffix(".json").read_text())["texto"]
    elif not P["voz"]: sys.exit(f'La voz de {q} necesita "descripcion" (cómo suena, en inglés funciona mejor) o "referencia".')
    (d / "pedido.json").write_text(json.dumps({"tomas": v.get("tomas", 3), "idioma": {"es": "Spanish", "en": "English"}.get(idi, "Spanish"), "personajes": [P]}, ensure_ascii=False))
    r = subprocess.run([shutil.which("modal") or "modal", "run", str(SKILL / "scripts" / "voz_modal.py"), "--guion", str(d / "pedido.json")], capture_output=True, text=True, env={**os.environ, **({"MODAL_PROFILE": cta} if (cta := v.get("perfil") or fija()) else {})})
    if r.returncode: sys.exit("Modal falló: " + (r.stderr or r.stdout)[-900:])
    print("   " + r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "")
    if ref:
        for k, l in enumerate(LL): pega(leer(d / f"{q}_{k + 1}.wav"), V / f"{l['clave']}.wav", l.get("velocidad", 1))
        return
    mejor = None
    for f in sorted(d.glob(f"{q}_toma*.wav")):
        y = leer(f); pz, ac = partir(y, f, LL, idi); dur = len(y) / SR; print(f"   {f.stem}: {dur:.1f} s, palabras reconocidas {('%d%%' % (ac * 100)) if ac is not None else 'sin medir'}")
        if mejor is None or (ac or 0) > mejor[0] + 0.02: mejor = (ac or 0, f, pz)
    for l, y in zip(LL, mejor[2]): pega(y, V / f"{l['clave']}.wav", l.get("velocidad", 1))
    print(f"   elegida {mejor[1].stem} (las demás quedan en voces/_modal por si prefieres otra: \"toma\": 2)")
    if v.get("guardar_como"): BANCO.mkdir(parents=True, exist_ok=True); shutil.copy(mejor[1], BANCO / f"{v['guardar_como']}.wav"); (BANCO / f"{v['guardar_como']}.json").write_text(json.dumps({"texto": " ".join(P["lineas"]), "descripcion": P["voz"], "idioma": idi}, ensure_ascii=False)); print(f"   guardada en el banco como «{v['guardar_como']}»")

def hacer(proy, autorizado=False, borrador=False, solo=None, todo=False):
    H = historia(proy); V = Path(proy) / "voces"; V.mkdir(exist_ok=True); idi = H.get("idioma", "es"); LL = [l for _, _, _, L in planos(H) for l in L]; pend, paga, orden = {}, {}, {}
    if not LL: print("Esta historia no tiene diálogos."); return
    for l in LL:
        q = l["quien"]; v = de_prueba(H, q) if borrador else {**config(H, q), **(l.get("voz") or {})}; o = orden[q] = orden.get(q, -1) + 1; h = huella(l["texto"], {k: x for k, x in v.items() if k not in ("guardar_como", "perfil")}, l.get("archivo"), l.get("tramo"), l.get("velocidad")); w, j = V / f"{l['clave']}.wav", V / f"{l['clave']}.json"; l.update(_v=v, _h=h, _o=o)
        if not todo and w.exists() and j.exists() and json.loads(j.read_text()).get("huella") == h: continue
        if borrador and w.exists() and j.exists() and json.loads(j.read_text()).get("tts") not in SISTEMA and json.loads(j.read_text()).get("texto") == l["texto"]: continue      # no pisa una voz buena con una de prueba
        if solo and q not in solo: continue
        pend.setdefault((q, v["tts"]), []).append(l)
        if v["tts"] in DE_PAGO: paga.setdefault(v["tts"], []).append(l)
    if paga and not autorizado:
        print("ANTES DE GASTAR, falta tu permiso:")
        for t, L in paga.items(): print(f"  · {t}: {len(L)} líneas, {sum(len(l['texto']) for l in L)} caracteres → {DE_PAGO[t]}")
        print("Dile el costo al usuario y, con su sí, repite con --autorizado. Para probar gratis: voces --borrador (voces de tu computadora)."); sys.exit(3)
    for (q, t), L in pend.items():
        print(f"{q} · {t} · {len(L)} líneas"); v = L[0]["_v"]
        if t == "qwen": qwen(H, q, v, L, V, idi)
        else:
            for l in L:
                s = V / f"{l['clave']}.wav"
                if t == "archivo": archivo(l, l["_v"], s, H, q, idi, proy, l["_o"])
                elif t in (*SISTEMA, "elevenlabs", "comando"): {"mac": sistema, "sistema": sistema, "elevenlabs": elevenlabs, "comando": comando}[t](l, l["_v"], s, H, q, idi)
                else: sys.exit(f"No conozco el TTS «{t}». Usa mac, elevenlabs, qwen, archivo, o comando para cualquier otro.")
        for l in L:
            s = V / f"{l['clave']}.wav"; pal, ac = alinear(s, l["texto"], idi); (V / f"{l['clave']}.json").write_text(json.dumps({"huella": l["_h"], "tts": t, "texto": l["texto"], "palabras": pal, "acierto": ac}, ensure_ascii=False))
            print(f"   {l['clave']}: {len(leer(s)) / SR:.2f} s · {'se entiende ' + str(round(ac * 100)) + '%' if ac is not None else 'sin transcriptor'}" + ("  ← REVISAR: el transcriptor no reconoce el texto" if ac is not None and ac < 0.6 else ""))
    print("Voces al día.")
