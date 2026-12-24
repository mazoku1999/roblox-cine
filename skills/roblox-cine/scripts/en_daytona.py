"""Dibuja las escenas en Daytona con RTX 4090 (opcional). Sus máquinas con gráfica traen el controlador NVIDIA completo y Chromium, así que
   se dibuja con OpenGL normal, igual que en la computadora. Lo usa estudio.py con --en daytona. Maneja todo con el CLI oficial (daytona-v0)."""
import base64, concurrent.futures as cf, json, os, re, shutil, signal, subprocess, sys, threading, time, urllib.request, uuid
from pathlib import Path
from en_beam import POR_TOMA, reparte
PLANTILLA, IMAGEN, NAV = "roblox-cine-4090", "daytonaio/sandbox:0.11.0", 4
PRECIO = {"RTX 4090": 0.99, "RTX 5090": 1.29, "L40S": 1.99, "RTX PRO 6000": 3.39, "H100": 4.29, "H200": 4.99, "B200": 7.49, "B300": 8.99}      # US$ por hora, dic 2026
tarifa = lambda g="RTX 4090": (PRECIO[g] + 8 * 0.0504 + 24 * 0.0162) / 3600; LENTO = 1.35      # US$ por segundo, contando procesador y memoria aparte
CABEZA = {"X-Daytona-Skip-Preview-Warning": "true"}; TROZO = 3 << 20
# dentro de la máquina: recibe y entrega archivos por trozos (el puente de Daytona se traba con descargas grandes de una sola vez)
PUENTE = '''import http.server, os, socketserver
D = "/tmp/io"; os.makedirs(D, exist_ok=True)
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def sale(s, c, b=b"", t=0): s.send_response(c); s.send_header("Content-Length", str(len(b))); s.send_header("X-Total", str(t)); s.end_headers(); s.wfile.write(b)
    def parte(s): r = s.path.split("?")[0].strip("/").split("/"); return os.path.join(D, os.path.basename(r[0])), int(r[1]), int(r[2])
    def do_GET(s):
        f, a, n = s.parte()
        if not os.path.isfile(f): return s.sale(404)
        with open(f, "rb") as h: h.seek(a); b = h.read(n)
        s.sale(200, b, os.path.getsize(f))
    def do_PUT(s):
        f, a, n = s.parte(); b = s.rfile.read(n); h = os.open(f, os.O_CREAT | os.O_WRONLY); os.pwrite(h, b, a); os.close(h); s.sale(200)
    def log_message(s, *a): pass
class S(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
S(("0.0.0.0", 8000), H).serve_forever()
'''
# Chromium con la gráfica. Algunas máquinas traen las librerías de NVIDIA sin su nombre corto (libEGL_nvidia.so.0) y sin él dibujaría con el procesador
CHROMIUM = r'''#!/bin/bash
L=/tmp/gl; mkdir -p $L; for p in libEGL_nvidia.so.0 libGLX_nvidia.so.0 libGLESv2_nvidia.so.2 libGLESv1_CM_nvidia.so.1; do b=/usr/lib/x86_64-linux-gnu/${p%.*}; [ -e "$b.${p##*.}" ] || { f=$(ls $b.*.* 2>/dev/null | head -1); [ -n "$f" ] && ln -sf "$f" $L/$p; }; done
export LD_LIBRARY_PATH=$L${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
exec /usr/bin/chromium "$@" --disable-gpu-sandbox
'''
b64 = lambda t: base64.b64encode(t.encode()).decode()
def cli():
    c = [shutil.which("daytona-v0"), Path.home() / ".local/bin/daytona-v0", Path(os.environ.get("LOCALAPPDATA", "x")) / "Daytona/bin/daytona-v0.exe"]; return next((str(x) for x in c if x and Path(x).exists()), None)
def pide(*a, t=60):
    r = subprocess.run([cli(), *a], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=t); s = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", r.stdout + r.stderr); return r.returncode, s.strip()
def listo():
    if not cli(): sys.exit("Falta el CLI de Daytona. Instálalo con el comando oficial y vuelve a intentar:\n  Mac o Linux: curl -fsSL https://raw.githubusercontent.com/daytona/clients/release/v0/cli/install-v0.sh | sh\n  Windows: powershell -Command \"irm https://get.daytona.io/windows-v0 | iex\"")
    c, s = pide("snapshot", "list")
    if c: sys.exit(f'No hay sesión de Daytona. Corre esto en una terminal, elige «Login with Browser» y acepta: "{cli()}" login\n({s[-200:]})')
    if PLANTILLA not in s: sys.exit(f"Falta la plantilla «{PLANTILLA}» en tu cuenta (se crea una sola vez). En https://app.daytona.io/dashboard/snapshots pulsa Create Snapshot y pon:\n  Snapshot Name: {PLANTILLA}\n  Image: daytonaio/sandbox:0.11.0\n  Compute 8, Memory 24, Storage 20, GPUs 1, GPU type: NVIDIA RTX 4090")
class Maquina:
    """zona 0: la plantilla con RTX 4090 (EE. UU.). zona 1: Europa, donde el nivel 1 permite una gráfica más; ahí el modelo lo pone Daytona"""
    def __init__(s, limite, zona=0): s.n = f"rc-{uuid.uuid4().hex[:8]}"; s.t = time.time(); s.minutos = int(limite / 60) + 12; s.zona = zona; s.gpu = ""
    def crea(s, d):
        if s.zona: f = d / f"{s.n}.Dockerfile"; f.write_text(f"FROM {IMAGEN}\n"); de = ["--dockerfile", str(f), "--gpu", "1", "--cpu", "8", "--memory", "24", "--disk", "20", "--target", "eu"]
        else: de = ["--snapshot", PLANTILLA]
        c, r = pide("create", "--name", s.n, *de, "--auto-delete", "0", "--auto-stop", "15", "--ttl", str(s.minutos), "--label", "uso=roblox-cine", t=200)
        if c and "being created" in r:      # el CLI a veces se adelanta: la máquina viene en camino
            for _ in range(90):
                time.sleep(2); c, r = pide("info", s.n)
                if "STARTED" in r or re.search(r"ERROR|FAILED|DESTROY", r): break
            c = 0 if "STARTED" in r else 1
        if c: raise RuntimeError(r[-300:])
        s.t = time.time(); r = s.orden(f"echo {b64(PUENTE)} | base64 -d > /tmp/puente.py; echo {b64(CHROMIUM)} | base64 -d > /tmp/chr; chmod +x /tmp/chr; (nohup python3 /tmp/puente.py > /tmp/puente.log 2>&1 &); sleep 1; nvidia-smi --query-gpu=name --format=csv,noheader"); s.gpu = next((g for g in PRECIO if g in r), "RTX 4090")
        c, r = pide("preview-url", s.n, "-p", "8000"); u = re.search(r"https://\S+", r)
        if not u: raise RuntimeError("no dio la dirección de la máquina")
        s.u = u[0].rstrip("/")
        for f in ("skill.tgz", "proyecto.tgz"): s.sube(d / f)
        s.orden("cd /tmp && mkdir -p skill proyecto && tar -xzf io/skill.tgz -C skill && tar -xzf io/proyecto.tgz -C proyecto", 90); return s
    def orden(s, x, t=60):
        c, r = pide("exec", s.n, "--timeout", str(t), "--", x, t=t + 30)
        if c: raise RuntimeError(r[-400:])
        return r
    def red(s, f, a, n, b=None):
        for i in range(7):
            try:
                with urllib.request.urlopen(urllib.request.Request(f"{s.u}/{f}/{a}/{n}", data=b, headers=CABEZA, method="PUT" if b is not None else "GET"), timeout=25) as r: return r.read(), int(r.headers["X-Total"])
            except Exception as e:
                if getattr(e, "code", 0) == 404: return b"", 0
                err = e; time.sleep(0.6 * (i + 1))
        raise RuntimeError(f"la red falló con {f}: {type(err).__name__}")
    def sube(s, f):
        b = f.read_bytes()
        with cf.ThreadPoolExecutor(4) as E: list(E.map(lambda a: s.red(f.name, a, len(b[a:a + TROZO]), b[a:a + TROZO]), range(0, max(1, len(b)), TROZO)))
    def baja(s, f, sal):
        b, T = s.red(f, 0, TROZO); tmp = sal.with_suffix(".parte")
        with cf.ThreadPoolExecutor(4) as E, open(tmp, "wb") as h:
            h.write(b); [h.write(x) for x, _ in E.map(lambda a: s.red(f, a, TROZO), range(TROZO, T, TROZO))]
        if tmp.stat().st_size != T: raise RuntimeError(f"{f} llegó incompleto")
        tmp.replace(sal)
    def quita(s):
        for _ in range(4):
            try: c, r = pide("delete", s.n, t=60)
            except Exception as e: c, r = 1, str(e)
            if not c or "not found" in r.lower(): return True
            time.sleep(2)
        return False
def dibuja(proy, falta, T, fps, mu, esc, crf, rapido):
    """falta: [(k, id, cuadro0, cuadro1, archivo)]. Guarda cada plano en su archivo y devuelve los avisos"""
    cu = sum(b - a for _, _, a, b, _ in falta); seg = cu * (0.03 + POR_TOMA * mu * esc ** 1.4) * LENTO; g = max(1, min(int(os.environ.get("RC_GPUS") or 1), 8, -(-cu // 60))); limite = 180 + 4 * seg / g
    print(f"Daytona: {cu} cuadros en {g} gráfica{'s' * (g > 1)} · costo aproximado US${(seg + g * 50) * tarifa():.2f}" + (" o algo más: la de Europa suele ser un modelo más caro" if g > 1 else ""), flush=True); t0 = time.time(); usado, gasto = [0.0], [0.0]; av = []; hecho = [0]; cer = threading.Lock()
    def corre(d, J):
        M = []; fuera, malas = set(), set(); cpu = []; tarde = [False]
        def nueva(z):
            m = Maquina(limite, z % 2)
            with cer: M.append(m)
            try:
                m.crea(d)
                if tarde[0]: usado[0] += time.time() - m.t; m.quita(); return      # llegó cuando ya se estaba trabajando sin ella
                return m
            except Exception as e: x = str(e); print("  una máquina no arrancó" + (" en Europa" if m.zona else "") + ": " + ("ya hay otra encendida en esa zona" if "limit exceeded" in x else re.sub(r"\s+", " ", x)[-160:]), flush=True); av.append(f"una máquina no arrancó: {type(e).__name__}: {x[:300]}"); quita(m)
        def quita(m):
            with cer:
                if m in fuera: return
                fuera.add(m)
            q = time.time() - m.t; usado[0] += q; gasto[0] += q * tarifa(m.gpu or "RTX 4090"); m.quita() or av.append(f"AVISO no pude borrar la máquina {m.n} de Daytona. Se borra sola en {m.minutos} minutos, o hazlo en app.daytona.io")
        def corta(*_): print("  Cancelado: borro las máquinas de Daytona...", flush=True); [quita(m) for m in list(M)]; [print(x, flush=True) for x in av if x.startswith("AVISO")]; os._exit(130)
        for q in (signal.SIGINT, signal.SIGTERM): signal.signal(q, corta)
        def navega(m, v, G, falt):
            """un navegador con sus trozos: se lanza suelto y se va mirando su registro"""
            G = sorted(G); ya = set(); k0 = f"{v}"
            try:
                L = json.dumps([{"desde": a / fps, "hasta": b / fps, "salida": f"/tmp/io/{k}-{j}.mp4"} for k, j, a, b in G]).encode(); m.red(f"l{k0}.json", 0, len(L), L)
                m.orden(f"cd /tmp; (nohup sh -c 'EXIGE_GPU=1 CHROME=/tmp/chr node skill/scripts/render.mjs video proyecto --muestras {mu} --escala {esc} --crf {crf} --lista /tmp/io/l{k0}.json {'--rapido' if rapido else ''} > /tmp/io/r{k0}.txt 2>&1; echo FIN $? >> /tmp/io/r{k0}.txt' > /dev/null 2>&1 &)"); t = time.time()
                while True:
                    time.sleep(3); s = m.red(f"r{k0}.txt", 0, 1 << 20)[0].decode(errors="replace")
                    for i, g in enumerate(G):
                        if i in ya or f"TRAMO bien {i}\n" not in s: continue
                        m.baja(f"{g[0]}-{g[1]}.mp4", d / f"{g[0]}-{g[1]}.mp4"); ya.add(i)
                        with cer: hecho[0] += g[3] - g[2]
                        print(f"  {hecho[0]}/{cu} cuadros · {time.time() - t0:.0f} s", flush=True)
                    if "dibuja con:" in s and "NVIDIA" not in s: malas.add(m); cpu.append(m); break
                    if re.search(r"^FIN \d+", s, re.M): break
                    if time.time() - t > (limite if "guion:" in s else 75): av.append(f"ERROR un navegador se colgó y lo dejé. Decía: {s[-500:] or '(nada)'}"); break
                "ERROR" in s and av.append(s[-700:])
            except Exception as e: av.append(f"{type(e).__name__}: {str(e)[:300]}")
            falt += [g for i, g in enumerate(G) if i not in ya]
        try:
            E0 = cf.ThreadPoolExecutor(g); F = [E0.submit(nueva, z) for z in range(g)]; E0.shutdown(wait=False)
            while not any(f.done() and f.result() for f in F) and not all(f.done() for f in F): cf.wait([f for f in F if not f.done()], return_when=cf.FIRST_COMPLETED)
            cf.wait(F, timeout=25); tarde[0] = True; N = [f.result() for f in F if f.done() and f.result()]      # a una lenta no se la espera
            if not N: av.append("ERROR Daytona no entregó ninguna gráfica ahora. Intenta en un rato o dibuja con --en aqui."); return av
            print(f"  {len(N)} máquinas listas · {time.time() - t0:.0f} s", flush=True); TR = J["TR"]
            for vuelta in range(3):
                P = [(m, f"{vuelta}{v}", []) for v in range(NAV) for m in N if m not in fuera]; falt = []
                for x in sorted(TR, key=lambda x: x[2] - x[3]): min(P, key=lambda p: sum(y[3] - y[2] + 10 for y in p[2]))[2].append(x)
                def maq(m):
                    with cf.ThreadPoolExecutor(NAV) as E: list(E.map(lambda p: navega(*p, falt), [p for p in P if p[0] is m and p[2]]))
                    (m in malas or not falt) and quita(m)      # cada máquina se borra apenas acaba lo suyo
                with cf.ThreadPoolExecutor(len(N)) as E: list(E.map(maq, [m for m in N if any(p[0] is m and p[2] for p in P)]))
                if not falt: break
                if vuelta == 2: break
                TR = falt; print(f"  repito {len(TR)} trozos" + (" en otra máquina: la que tocó no usaba la gráfica" if malas & set(N) else ""), flush=True); N = [m for m in N if m not in fuera] or [m for m in [nueva(0)] if m]; malas.clear()
                if not N: break
        finally: [quita(m) for m in list(M)]; [signal.signal(q, signal.default_int_handler if q == signal.SIGINT else signal.SIG_DFL) for q in (signal.SIGINT, signal.SIGTERM)]
        return ["ERROR las máquinas que tocaron en Daytona no usaban la gráfica y paré para no gastar. Prueba más tarde, o con --en beam o --en aqui."] if cpu and falt else list(dict.fromkeys(av))
    r = reparte(proy, falta, fps, mu, esc, crf, rapido, g, NAV, corre); print(f"  Daytona: {time.time() - t0:.0f} s en total · {usado[0]:.0f} s de máquina · unos US${gasto[0]:.2f} · máquinas borradas", flush=True); return r
if __name__ == "__main__": compile(PUENTE, "puente", "exec"); print("Daytona:", cli() or "falta el CLI"); cli() and "--prueba" not in sys.argv and (listo(), print("cuenta y plantilla listas"))
