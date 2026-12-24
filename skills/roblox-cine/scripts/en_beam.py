"""Dibuja las escenas en máquinas virtuales de Beam con RTX 4090 (opcional). Traen el controlador NVIDIA completo, así que Chrome
   dibuja con OpenGL normal, igual que en la computadora. Lo usa estudio.py con --en beam; aquí no hay nada que correr a mano.
   El programa de Beam vive en su propio entorno (~/.cache/roblox-cine/beam) para no tocar el Python del usuario."""
import glob, io, json, os, queue, shutil, subprocess, sys, tarfile, tempfile, threading, time
from pathlib import Path
AQ = Path(__file__).resolve().parent; CASA = Path.home() / ".cache" / "roblox-cine" / "beam"; BIN = CASA / ("Scripts" if os.name == "nt" else "bin"); PY = BIN / ("python.exe" if os.name == "nt" else "python")
GPU, CPU, MEM, NAV, TOPE = "RTX4090", 6, 16, 3, 5      # por máquina: núcleos, GB y navegadores a la vez. El plan Developer da 5 gráficas y 30 núcleos
TARIFA = (0.69 + CPU * 0.18972 + MEM * 0.0198) / 3600; POR_TOMA = 0.0042      # US$ por segundo (dic 2026) y segundos por muestra a 1080x1920
SIN = {"sonidos", "voces", "_cat", "hojas", "ejemplos", "fotos", "__pycache__", ".DS_Store"}
LETRAS = {"-apple-system": "Inter", "SF Pro Text": "Inter", "SF Pro Display": "Inter", "Avenir Next": "Inter", "Helvetica Neue": "Inter", "Segoe UI": "Inter", "Georgia": "Gelasio", "Chalkboard SE": "Comic Neue", "Comic Sans MS": "Comic Neue"}
def conectado(): f = Path.home() / ".beam" / "config.ini"; return f.exists() and "token" in f.read_text(encoding="utf-8")
def instala():
    """el programa de Beam, la primera vez"""
    if not PY.exists() or not glob.glob(str(CASA / "**" / "beta9"), recursive=True): print("Instalando el programa de Beam (solo la primera vez)...", flush=True); CASA.parent.mkdir(parents=True, exist_ok=True); subprocess.run([sys.executable, "-m", "venv", str(CASA)], check=True); subprocess.run([str(PY), "-m", "pip", "install", "-q", "--disable-pip-version-check", "beam-client>=0.2.245"], check=True)
def listo():
    instala()
    if not conectado(): sys.exit(f'No hay cuenta de Beam conectada. Corre esto y acepta en el navegador: "{BIN / "beam"}" login')
def paquete(raiz, quita=frozenset(), solo=None):
    m = io.BytesIO()
    with tarfile.open(fileobj=m, mode="w:gz", format=tarfile.USTAR_FORMAT) as f:
        for x in sorted(Path(raiz).iterdir()):
            if solo is None or solo(x): f.add(x, x.name, filter=lambda t: None if quita & set(t.name.split("/")) else t)
    return m.getvalue()
def reparte(proy, falta, fps, mu, esc, crf, rapido, pide, nav, corre, **mas):
    """corta los planos largos, llama a corre(carpeta, trabajo) -> avisos, que deja cada trozo en la carpeta, y une. Lo usan Beam y Daytona"""
    cu = sum(b - a for _, _, a, b, _ in falta)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "skill.tgz").write_bytes(paquete(AQ.parent, SIN)); (d / "proyecto.tgz").write_bytes(paquete(proy, solo=lambda x: x.name in ("historia.json", "tiempos.json", "extra.js") or (x.is_dir() and x.name in ("img", "imgs", "fotos")) or x.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")))
        n = max(24, -(-cu // (pide * nav))); TR = []
        for k, i, a, b, _ in falta: m = max(1, round((b - a) / n)); c = [a + (b - a) * j // m for j in range(m + 1)]; TR += [[k, j, x, y] for j, (x, y) in enumerate(zip(c, c[1:]))]
        av = corre(d, dict(TR=TR, fps=fps, mu=mu, esc=esc, crf=crf, rapido=rapido, pide=pide, **mas)); R = {}
        for k, j, *_ in TR: R.setdefault(k, []).append(d / f"{k}-{j}.mp4")
        for k, i, a, b, f in falta:
            V = R[k]; tmp = f.with_suffix(".tmp.mp4")
            if not all(v.exists() and v.stat().st_size > 1000 for v in V): continue
            if len(V) == 1: shutil.copy(V[0], tmp)
            else: (d / "l.txt").write_text("".join(f"file '{v.name}'\n" for v in V)); subprocess.run([shutil.which("ffmpeg"), "-v", "error", "-y", "-f", "concat", "-i", "l.txt", "-c", "copy", str(tmp.resolve())], check=True, cwd=d)
            tmp.replace(f)
    av = list(dict.fromkeys(av)); return av[-25:] if any(not c[4].exists() for c in falta) else [x for x in av if x.startswith("AVISO")]
def dibuja(proy, falta, T, fps, mu, esc, crf, rapido):
    """falta: [(k, id, cuadro0, cuadro1, archivo)]. Guarda cada plano en su archivo y devuelve los avisos"""
    cu = sum(b - a for _, _, a, b, _ in falta); seg = cu * (0.03 + POR_TOMA * mu * esc ** 1.4); pide = max(1, min(int(os.environ.get("RC_GPUS") or 3), TOPE, -(-cu // 60)))
    print(f"Beam: {cu} cuadros en {pide} gráficas {GPU} · costo aproximado US${(seg + pide * 70) * TARIFA:.2f}", flush=True)
    def corre(d, J):
        (d / "trabajo.json").write_text(json.dumps(J)); av = []
        q = subprocess.Popen([str(PY), str(Path(__file__).resolve()), str(d)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUTF8": "1", "BEAM_CAPACITY_WAIT": "90"})
        try:
            for l in q.stdout: l = l.rstrip(); print("  " + l[2:], flush=True) if l.startswith("» ") else l and av.append(l)
        except KeyboardInterrupt: q.wait(60); raise      # el otro proceso borra las máquinas antes de salir
        q.wait(); return av
    return reparte(proy, falta, fps, mu, esc, crf, rapido, pide, NAV, corre, limite=180 + 4 * seg / pide, contexto=os.environ.get("RC_BEAM"))
# ---- de aquí en adelante corre con el Python del entorno de Beam ----
MIA = {"uso": "roblox-cine"}
def imagen():
    from beam import Image; from beta9.abstractions.vm import default_base_image
    al = "".join(f'<match target="pattern"><test name="family"><string>{a}</string></test><edit name="family" mode="assign" binding="strong"><string>{b}</string></edit></match>' for a, b in LETRAS.items())
    I = Image(base_image=default_base_image(GPU)); I.ignore_python = True
    return I.add_commands(["apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y -q curl xz-utils ffmpeg fontconfig fonts-liberation fonts-inter fonts-comic-neue fonts-noto-color-emoji", "curl -fsSL https://nodejs.org/dist/v22.12.0/node-v22.12.0-linux-x64.tar.xz | tar -xJ -C /usr/local --strip-components=1", "PLAYWRIGHT_BROWSERS_PATH=/ms-playwright npx -y playwright@1 install --with-deps --no-shell chromium", f"echo '<?xml version=\"1.0\"?><!DOCTYPE fontconfig SYSTEM \"fonts.dtd\"><fontconfig>{al}</fontconfig>' > /etc/fonts/local.conf && fc-cache -f"])
def trabaja(d):
    import uuid; from beam import VM
    d = Path(d); J = json.loads((d / "trabajo.json").read_text()); t0 = time.time(); V, cer, usado, C = {}, threading.Lock(), [0.0], {"context": J["contexto"]} if J["contexto"] else {}; fin = threading.Event(); hecho = [0]; tot = sum(r[3] - r[2] for r in J["TR"])
    def quita(n):
        with cer: x = V.pop(n, None)
        if not x: return
        for _ in range(3):
            try: x[0].remove(); usado[0] += time.time() - x[1] if x[1] else 0; return
            except Exception as e: err = e; time.sleep(2)
        print(f"AVISO no pude borrar la máquina {n} de Beam ({str(err)[:120]}). Se apaga sola en 5 minutos; bórrala en platform.beam.cloud", flush=True)
    def orden(v, x, t):
        p = v.process.exec("bash", "-c", x)
        try: r = p.wait(timeout=t)
        except BaseException: p.kill(); raise
        return r, p.stdout.read() + p.stderr.read()
    def crea(n):
        try:
            v = VM(n, image=I, gpu=GPU, cpu=CPU, memory=MEM * 1024, disk_size="20Gi", ttl=300, idle_action="stop", metadata=MIA, **C); t = time.time()
            with cer: V[n] = (v, None)
            v.create(); t = time.time()
            with cer: V[n] = (v, t)
            [v.fs.upload_file(str(d / f), f"/root/{f}") for f in ("skill.tgz", "proyecto.tgz")]
            r, s = orden(v, "mkdir -p /skill /proyecto /sal && tar -xzf /root/skill.tgz -C /skill && tar -xzf /root/proyecto.tgz -C /proyecto && nvidia-smi -L", 90)
            if r: raise RuntimeError(s[-300:])
            return n
        except Exception as e: print(f"una máquina no arrancó: {type(e).__name__}: {str(e)[:300]}", flush=True); quita(n)
    def navega(n, m, G, falt):
        """un navegador con sus trozos; lo que no salga vuelve a la lista"""
        try:
            v = V[n][0]; L = [{"desde": a / J["fps"], "hasta": b / J["fps"], "salida": f"/sal/{k}-{j}.mp4"} for k, j, a, b in sorted(G)]; v.fs.write_text(f"/sal/l{m}.json", json.dumps(L))
            r, s = orden(v, f"EXIGE_GPU=1 CHROME=$(ls /ms-playwright/chromium-*/chrome-linux*/chrome | head -1) node /skill/scripts/render.mjs video /proyecto --muestras {J['mu']} --escala {J['esc']} --crf {J['crf']} --lista /sal/l{m}.json {'--rapido' if J['rapido'] else ''} 2>&1", J["limite"])
            for i, g in enumerate(sorted(G)):
                if f"TRAMO bien {i}" not in s: falt.append(g); continue
                f = d / f"{g[0]}-{g[1]}.mp4"; v.fs.download_file(f"/sal/{f.name}", str(f))
                with cer: hecho[0] += g[3] - g[2]
            if r or "ERROR" in s: print(s[-700:], flush=True)
            print(f"» {hecho[0]}/{tot} cuadros · {time.time() - t0:.0f} s", flush=True)
        except Exception as e: print(f"{type(e).__name__}: {str(e)[:300]}", flush=True); falt += [g for g in G if g not in falt and not (d / f"{g[0]}-{g[1]}.mp4").exists()]
    def vigila():
        if not fin.wait(J["limite"] + 700): print("ERROR tardó demasiado; borré las máquinas. Vuelve a correr el mismo comando: lo hecho no se repite.", flush=True); [quita(n) for n in list(V)]; os._exit(3)
    import signal; signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt())); threading.Thread(target=vigila, daemon=True).start()
    try:
        r = VM.list(metadata=MIA, all=True, **C)      # restos apagados de una vez anterior que se cortó
        for x in (r if isinstance(r, list) else r.get("vms") or r.get("data") or []):
            if x.get("status") == "stopped" and x["name"].startswith("rc-"): VM.get(x["name"], **C).remove()
    except Exception: pass
    import concurrent.futures as cf
    try:
        b = imagen(); I = b; VM("x", image=I, gpu=GPU, **C).prepare(); print(f"» imagen lista · {time.time() - t0:.0f} s", flush=True)
        with cf.ThreadPoolExecutor(TOPE) as E: N = [n for n in E.map(crea, [f"rc-{uuid.uuid4().hex[:8]}" for _ in range(J["pide"])]) if n]
        if not N: print("ERROR Beam no entregó ninguna gráfica ahora. Intenta en un rato o dibuja con --en aqui.", flush=True); return 1
        print(f"» {len(N)} máquinas listas · {time.time() - t0:.0f} s", flush=True); TR = J["TR"]
        for vuelta in range(2):
            P = [(n, m, []) for m in range(NAV) for n in N if n in V]; falt = []
            for g in sorted(TR, key=lambda g: g[2] - g[3]): min(P, key=lambda p: sum(x[3] - x[2] + 10 for x in p[2]))[2].append(g)
            def maq(n):
                with V[n][0].keep_alive(), cf.ThreadPoolExecutor(NAV) as E2: list(E2.map(lambda p: navega(p[0], p[1], p[2], falt), [p for p in P if p[0] == n and p[2]]))
                if not falt: quita(n)      # cada máquina se borra apenas acaba lo suyo
            with cf.ThreadPoolExecutor(TOPE) as E: list(E.map(maq, sorted({p[0] for p in P if p[2]})))
            if not falt or not V: break
            TR = falt; print(f"» repito {len(TR)} trozos", flush=True)
    finally:
        [quita(n) for n in list(V)]; fin.set(); print(f"» Beam: {time.time() - t0:.0f} s en total · {usado[0]:.0f} s de máquina · unos US${usado[0] * TARIFA:.2f} · máquinas borradas", flush=True)
if __name__ == "__main__":
    if sys.argv[1:] == ["--prueba"]: instala(); print("proyecto y skill:", len(paquete(AQ.parent, SIN)) // 1024, "KB"); sys.exit(subprocess.run([str(PY), "-c", f"import sys; sys.path.insert(0, {str(AQ)!r}); import en_beam; from beam import VM; en_beam.imagen(); print('Beam listo; falta solo la cuenta')"]).returncode)      # sin cuenta y sin gastar
    sys.exit(trabaja(sys.argv[1]))
