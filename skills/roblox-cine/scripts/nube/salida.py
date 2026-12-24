"""Recibe las órdenes de cada cuadro por la entrada, las dibuja con CUDA y manda la imagen a ffmpeg. Todo en paralelo."""
import sys, struct, threading, queue, subprocess, time, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); t0 = time.time(); ff = subprocess.Popen(["ffmpeg", *json.loads(sys.argv[1])], stdin=subprocess.PIPE); import rt
e, s = queue.Queue(2), queue.Queue(3); tl = [0.0]
def lee():
    f = sys.stdin.buffer
    while True:
        h = f.read(8)
        if len(h) < 8: e.put(None); return
        t = time.time(); b = f.read(struct.unpack("<Q", h)[0]); tl[0] += time.time() - t; e.put(b)
def escribe():
    while (a := s.get()) is not None: ff.stdin.write(a.tobytes())
    ff.stdin.close()
threading.Thread(target=lee, daemon=True).start(); h = threading.Thread(target=escribe); h.start(); d = rt.Dibujante("/cubin"); n = 0; ti = t1 = time.time(); esp = 0
try:
    while True:
        t = time.time(); b = e.get(); esp += time.time() - t if n else 0
        if b is None: break
        s.put(d.cuadro(b)); n += 1
        if n == 1: t1 = time.time()
except BaseException as x:
    import traceback; print('ERROR CUDA', traceback.format_exc()[-1800:], flush=True); os._exit(2)
s.put(None); h.join(); r = ff.wait(); print(f"CUDA {n} cuadros · arranque {ti - t0:.1f} s · primero {t1 - ti:.1f} s · {(time.time() - t1) / max(1, n - 1):.2f} s/cuadro · dibujar {d.t['total'] / n:.2f} · esperando a Chrome {esp / max(1, n - 1):.2f} · {d.aviso or ''}", flush=True); d.ob.p.stdin.close(); os._exit(r)
