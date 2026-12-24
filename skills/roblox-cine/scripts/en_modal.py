"""Dibuja las escenas en gráficas de Modal (opcional). Modal no entrega OpenGL ni Vulkan, así que Chrome solo graba las órdenes
   de dibujo y scripts/nube/ las ejecuta con cálculo puro (CUDA). Lo usa estudio.py con --en modal; aquí no hay nada que correr a mano."""
import io, os, sys, tarfile, threading, time
from pathlib import Path
import modal
TARJETA = os.environ.get("RC_TARJETA", "L40S"); GPUS = int(os.environ.get("RC_GPUS", "10")); AQ = Path(__file__).resolve().parent; SP = "/usr/local/lib/python3.12/site-packages/nvidia"
ARQ = {"T4": "sm_75", "A10": "sm_86", "L4": "sm_89", "L40S": "sm_89"}; PRECIO = {"T4": 0.000150, "L4": 0.000206, "A10": 0.000275, "L40S": 0.000553}; POR_TOMA = {"T4": 0.045, "L4": 0.028, "A10": 0.026, "L40S": 0.0155}   # US$ por segundo (dic 2026) y segundos por muestra a 1080x1920
CPU, MEM = 6, 16; tarifa = lambda: PRECIO[TARJETA] + CPU * 0.0000131 + MEM * 0.00000222
app = modal.App("roblox-cine"); vol = modal.Volume.from_name("roblox-cine-cubin", create_if_missing=True)
LETRAS = {"-apple-system": "Inter", "SF Pro Text": "Inter", "SF Pro Display": "Inter", "Avenir Next": "Inter", "Helvetica Neue": "Inter", "Segoe UI": "Inter", "Georgia": "Gelasio", "Chalkboard SE": "Comic Neue", "Comic Sans MS": "Comic Neue"}
ALIAS = "".join(f'<match target="pattern"><test name="family"><string>{a}</string></test><edit name="family" mode="assign" binding="strong"><string>{b}</string></edit></match>' for a, b in LETRAS.items())
image = (modal.Image.debian_slim(python_version="3.12").apt_install("cpp", "ffmpeg", "curl", "xz-utils", "fontconfig", "fonts-liberation", "fonts-inter", "fonts-comic-neue", "fonts-noto-color-emoji")
    .pip_install("cupy-cuda12x==13.*", "nvidia-cuda-nvrtc-cu12==12.8.*", "nvidia-cuda-runtime-cu12==12.8.*", "numpy<2.3", "pillow", "playwright")
    .env({"LD_LIBRARY_PATH": f"{SP}/cuda_nvrtc/lib:{SP}/cuda_runtime/lib", "PLAYWRIGHT_BROWSERS_PATH": "/ms-playwright", "ESTUDIO_NUBE": "/skill/scripts/nube/salida.py"})
    .run_commands("playwright install --with-deps chromium", "curl -fsSL https://nodejs.org/dist/v22.12.0/node-v22.12.0-linux-x64.tar.xz | tar -xJ -C /usr/local --strip-components=1", f"echo '<?xml version=\"1.0\"?><!DOCTYPE fontconfig SYSTEM \"fonts.dtd\"><fontconfig>{ALIAS}</fontconfig>' > /etc/fonts/local.conf && fc-cache -f"))
if modal.is_local(): image = image.add_local_dir(AQ.parent, "/skill", ignore=["recursos/sonidos", "recursos/voces", "recursos/_cat", "ejemplos", "biblioteca/fotos", "**/__pycache__", "**/.DS_Store"]).add_local_python_source("en_modal")
def corre(b, a, tope):
    """un navegador en la máquina de Modal; si se cuelga, se corta solo"""
    import glob, signal, subprocess, tempfile
    if not os.path.exists("/proyecto/historia.json"): tarfile.open(fileobj=io.BytesIO(b)).extractall("/proyecto", filter="data")
    with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as f:
        p = subprocess.Popen(["node", "/skill/scripts/render.mjs", *a], stdout=f, stderr=subprocess.STDOUT, start_new_session=True, env={**os.environ, "CHROME": glob.glob("/ms-playwright/chromium-*/chrome-linux*/chrome")[0]})
        try: c = p.wait(tope)
        except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); p.wait(); c = 99; f.write(f"\nERROR se colgó y se apagó a los {tope:.0f} s")
        f.seek(0); return c, f.read()
@app.function(image=image, cpu=16, memory=24576, timeout=600, volumes={"/cubin": vol}, retries=0, scaledown_window=2)
def preparar(b, ts, esc, arq):
    """averigua qué shaders usa el video y compila los nuevos una sola vez para todas las gráficas"""
    import glob, json, struct; t = time.time(); os.makedirs("/tmp/o", exist_ok=True); c, s = corre(b, ["foto", "/proyecto", "--t", ",".join(f"{x:.4f}" for x in ts), "--muestras", "1", "--escala", str(esc), "--salida", "/tmp/o/"], 240)
    if c: return False, s[-1500:]
    t1 = time.time(); sys.path.insert(0, "/skill/scripts/nube"); import rt; P = {}
    for f in glob.glob("/tmp/o/orden*.bin"):
        with open(f, "rb") as h: k = struct.unpack("8I", h.read(32)); j = json.loads(h.read(k[1])); P.update({p["vs"] + p["fs"] + str(p["un"]) + str(p["at"]): p for p in j["progs"]})
    o = rt.Obrero(); o.pide(("uno", (open("/skill/scripts/nube/comun.cu").read(), "comun.cu", arq, "/cubin"))); rs = o.pide(("todos", [(p, arq, "/cubin") for p in P.values()])); mal = [x[2] for x in rs if isinstance(x[2], str)]; vol.commit()
    return not mal and bool(P), (mal[0][-1500:] if mal else f"{len(P)} programas, {sum(x[3] > 0.05 for x in rs)} nuevos · ver {t1 - t:.0f} s · compilar {time.time() - t1:.0f} s")
@app.function(image=image, gpu=TARJETA, cpu=CPU, memory=MEM * 1024, timeout=900, max_containers=GPUS, scaledown_window=2, retries=0, volumes={"/cubin": vol})
def trozo(b, k, a, z, mu, esc, crf, rapido, tope):
    t = time.time(); o = f"/tmp/{k}.mp4"; c, s = corre(b, ["video", "/proyecto", "--muestras", str(mu), "--escala", str(esc), "--crf", str(crf), "--desde", f"{a:.5f}", "--hasta", f"{z:.5f}", "--salida", o] + (["--rapido"] if rapido else []), tope); d = open(o, "rb").read() if os.path.exists(o) else b""; return k, c, s, d, time.time() - t
def paquete(P):
    m = io.BytesIO()
    with tarfile.open(fileobj=m, mode="w:gz") as f: [f.add(x, x.name) for x in Path(P).iterdir() if x.name in ("historia.json", "tiempos.json", "extra.js") or (x.is_dir() and x.name in ("img", "imgs", "fotos")) or x.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    return m.getvalue()
def dibuja(proy, falta, T, fps, mu, esc, crf, rapido, corto=2.5):
    """falta: [(k, id, cuadro0, cuadro1, archivo)]. Dibuja, guarda cada plano en su archivo y devuelve los avisos"""
    import subprocess, tempfile, shutil
    por = 0.12 + POR_TOMA[TARJETA] * mu * esc ** 1.4; TR = []      # reparte los planos largos en trozos parejos
    for k, i, a, b, f in falta: n = max(1, -(-(b - a) // int(corto * fps))); c = [a + (b - a) * j // n for j in range(n + 1)]; TR += [(k, j, x, y) for j, (x, y) in enumerate(zip(c, c[1:]))]
    TR.sort(key=lambda r: r[2] - r[3]); cu = sum(r[3] - r[2] for r in TR); g = min(GPUS, len(TR)); seg = cu * por + len(TR) * 7 + g * 30; print(f"Modal ({os.environ.get('MODAL_PROFILE', 'cuenta activa')}): {len(TR)} trozos en {g} gráficas {TARJETA} · costo aproximado US${seg * tarifa() + 0.03:.2f}", flush=True)
    b = paquete(proy); t0 = time.time(); R, av, usado = {}, [], [0.0]; pend = {k: sum(r[0] == k for r in TR) for k in {r[0] for r in TR}}; por_k = {c[0]: c for c in falta}; hecho = [0]
    def une(k):
        _, i, x, y, f = por_k[k]; V = [R.pop((k, j)) for j in range(pend[k])]; tmp = f.with_suffix(".tmp.mp4")
        if len(V) == 1: tmp.write_bytes(V[0])
        else:
            with tempfile.TemporaryDirectory() as d:
                for j, v in enumerate(V): Path(d, f"{j}.mp4").write_bytes(v)
                Path(d, "l.txt").write_text("".join(f"file '{j}.mp4'\n" for j in range(len(V)))); subprocess.run([shutil.which("ffmpeg"), "-v", "error", "-y", "-f", "concat", "-i", "l.txt", "-c", "copy", str(tmp.resolve())], check=True, cwd=d)
        tmp.replace(f); hecho[0] += y - x; print(f"  {i} listo · {hecho[0]}/{cu} cuadros · {time.time() - t0:.0f} s", flush=True)
    def recoge():
        try:
            ok, m = preparar.remote(b, [(x + y) / 2 / fps for _, _, x, y, _ in falta], esc, ARQ[TARJETA]); print("  preparado:" if ok else "  ERROR al preparar:", m, f"· {time.time() - t0:.0f} s", flush=True)
            if not ok: av.append(m); return
            for k, c, s, d, dt in trozo.starmap([(b, f"{k}-{j}", x / fps, y / fps, mu, esc, crf, rapido, 90 + (y - x) * por * 4) for k, j, x, y in TR], order_outputs=False):
                usado[0] += dt; p, j = map(int, k.split("-")); l = [q for q in s.splitlines() if q.startswith("CUDA")]; os.environ.get("RC_DETALLE") and print("    ", por_k[p][1], *l, flush=True)
                if c or len(d) < 1000: av.append(f"{por_k[p][1]}: {s[-700:]}"); continue
                R[p, j] = d
                if sum((p, q) in R for q in range(pend[p])) == pend[p]: une(p)
        except BaseException as e: av.append(f"{type(e).__name__}: {str(e)[:500]}")
    limite = 420 + 4 * seg / g      # si algo se cuelga, salir de aquí apaga todas las gráficas
    with app.run():
        h = threading.Thread(target=recoge, daemon=True); h.start(); h.join(limite)
        if h.is_alive(): av.append(f"ERROR tardó más de {limite / 60:.0f} min; apagué las gráficas. Vuelve a correr el mismo comando: lo hecho no se repite.")
    if any("payment method" in x for x in av): av.append("Esa cuenta de Modal necesita un método de pago para usar gráficas (modal.com, Settings). El crédito gratis se usa primero.")
    print(f"Modal: {time.time() - t0:.0f} s en total · {usado[0]:.0f} s de gráfica · unos US${(usado[0] + g * 12) * tarifa() + 0.03:.2f}", flush=True); return av
