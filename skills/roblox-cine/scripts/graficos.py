"""Gráficos animados encima del video 3D: títulos, nombres, golpes de cómic, transiciones de bloques, cierres y partículas.
   Los anima HyperFrames (HTML a video con fondo transparente). Si falta, se instala solo la primera vez."""
import hashlib, html, json, os, re, shutil, subprocess, sys
from pathlib import Path
VERSION = "0.10.68"; ENT = {"HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1", "HYPERFRAMES_NO_UPDATE_CHECK": "1", "HYPERFRAMES_SKIP_SKILLS": "1", "CI": "1"}
TIPOS = {"titulo": 2.2, "fecha": 2.4, "nombre": 2.6, "golpe": 1.0, "capitulo": 1.8, "bloques": 1.1, "cierre": 2.6, "barras": 0, "corazones": 2.4, "confeti": 2.6, "estrellas": 2.2, "contador": 2.0, "propio": 2.0}      # tipo: segundos si no dice "dura"
CAMPOS = "tipo texto sub en dura plano color fondo lugar tam de a html semilla nota".split()
def corre(a, **k): return subprocess.run([shutil.which(a[0]) or a[0], *a[1:]], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, **ENT}, **k)
def hay(): return corre(["npx", "--no-install", f"hyperframes@{VERSION}", "--version"]).returncode == 0
def skill():
    """dónde está la skill de HyperFrames, que le enseña al agente a escribir gráficos a medida"""
    B = [Path.home() / ".claude/skills", Path.home() / ".agents/skills", Path(__file__).resolve().parents[2], Path.cwd() / ".claude/skills", Path.cwd() / ".agents/skills"]; return next((b / "hyperframes" for b in B if (b / "hyperframes/SKILL.md").exists()), None)
def instala(todo=False):
    """instala HyperFrames si falta; con todo, también su skill"""
    if not hay():
        print("Instalando HyperFrames (solo la primera vez)...", flush=True); r = corre(["npx", "--yes", f"hyperframes@{VERSION}", "--version"]); r.returncode and sys.exit("No pude instalar HyperFrames: " + (r.stderr or r.stdout)[-500:] + "\nRevisa internet y que esté Node 22. Mientras, quita \"graficos\" de la historia.")
    if todo and not skill(): print("Instalando la skill de HyperFrames...", flush=True); r = corre(["npx", "--yes", "skills", "add", "heygen-com/hyperframes", "--skill", "hyperframes", "--skill", "hyperframes-cli", "--skill", "hyperframes-registry", "-g", "-y"]); r.returncode and print("AVISO no se instaló la skill de HyperFrames (los gráficos igual funcionan): " + (r.stderr or r.stdout)[-300:])
def cuando(g, T):
    p = next((q for q in T["planos"] if q["id"] == g.get("plano")), None); b = p["t0"] if p else 0; v = g.get("en", 0)
    if isinstance(v, str):
        L = lambda s: re.sub(r"[^a-z0-9ñ]", "", __import__("unicodedata").normalize("NFD", s.lower()).encode("ascii", "ignore").decode()); w = v.split(":", 1)[-1]
        if v == "fin": return max(0, (p["t0"] + p["dur"] if p else T["dur"]) - (g.get("dura") or TIPOS[g["tipo"]]))
        if v == "corte": return max(0, (p["t0"] if p else 0) - (g.get("dura") or TIPOS[g["tipo"]]) / 2)      # centrado en el corte donde empieza el plano
        for q in [p] if p else T["planos"]:
            for f in q["frases"]:
                for c in f.get("palabras") or []:
                    if L(c[0]) == L(w): return c[1]
        print(f"    AVISO gráfico: no encuentro la palabra «{w}»"); return b
    return b + v
def revisa(H, P):
    """errores en "graficos", para validar"""
    M = []
    for n, g in enumerate(H.get("graficos") or []):
        if not isinstance(g, dict) or g.get("tipo") not in TIPOS: M.append(f'graficos[{n}]: "tipo" debe ser uno de {", ".join(TIPOS)}'); continue
        M += [f"graficos[{n}]: no conozco «{k}»" for k in g if k not in CAMPOS]
        if g.get("plano") and g["plano"] not in P: M.append(f'graficos[{n}]: no existe el plano «{g["plano"]}»')
        if g["tipo"] in ("titulo", "fecha", "nombre", "golpe", "capitulo", "cierre") and not g.get("texto"): M.append(f'graficos[{n}]: falta "texto"')
        if g["tipo"] == "propio" and not g.get("html"): M.append(f'graficos[{n}]: falta "html" (archivo dentro del proyecto)')
    return M
def tono(c, k):
    c = c.lstrip("#"); c = "".join(x * 2 for x in c) if len(c) == 3 else c; v = [int(c[i:i + 2], 16) for i in (0, 2, 4)]; return "#%02x%02x%02x" % tuple(int(max(0, min(255, x * k if k < 1 else x + (255 - x) * (k - 1)))) for x in v)
def azar(s):
    def r():
        nonlocal s; s = (s * 1103515245 + 12345) & 0x7FFFFFFF; return s / 0x7FFFFFFF
    return r
def pieza(g, i, d, W, H, proy):
    """(html, css, guion) de un gráfico. t0 del guion es 0; todo cabe en d segundos"""
    e = html.escape; c = g.get("color", "#ffd23c"); osc = tono(c, 0.45); T = g.get("tipo"); X = str(g.get("texto", "")); u = min(W, H) / 1080; q = f"#g{i}"; top = {"arriba": 10, "centro": 45, "abajo": 66}.get(g.get("lugar", {"nombre": "abajo", "fecha": "arriba", "titulo": "arriba"}.get(T, "centro")), 45); sal = max(0.2, d - 0.3); k = g.get("tam", 1); r = azar(int(g.get("semilla", 7)) * 97 + i * 13 + 5)
    grueso = lambda n, col: ",".join(f"0 {j * u:.1f}px 0 {col}" for j in range(1, n + 1))      # letras con cuerpo, como hechas de bloques
    if T == "titulo":
        P = X.split(); lar = max(max(len(p) for p in P), 6); fs = min(176, 1360 / lar) * u * k; m = "".join(f'<span class="p"><b>{e(p)}</b></span> ' for p in P); s = f'<div class="s">{e(g["sub"])}</div>' if g.get("sub") else ""
        return f'<div class="t">{m}</div>{s}', f'{q}{{top:{top}%;left:10%;right:10%;text-align:center}} {q} .t{{font:900 {fs:.0f}px/1.04 "Archivo Black";color:{c};letter-spacing:-.02em}} {q} .p{{display:inline-block;margin:0 .1em}} {q} .p b{{display:inline-block;font-weight:900;-webkit-text-stroke:{7 * u:.1f}px #15131c;paint-order:stroke fill;text-shadow:{grueso(int(12 * k), osc)},0 {24 * u:.0f}px {30 * u:.0f}px rgba(0,0,0,.45)}} {q} .s{{margin-top:{34 * u:.0f}px;font:700 {46 * u * k:.0f}px/1.2 Montserrat;color:#fff;text-shadow:0 {3 * u:.0f}px {14 * u:.0f}px rgba(0,0,0,.75)}}', f'tl.fromTo("{q} .p b",{{y:{150 * u:.0f},scale:.3,rotation:(n)=>n%2?9:-9,opacity:0}},{{y:0,scale:1,rotation:0,opacity:1,duration:.42,ease:"back.out(2.2)",stagger:.09}},0.02);' + (f'tl.fromTo("{q} .s",{{opacity:0,y:{26 * u:.0f}}},{{opacity:1,y:0,duration:.3,ease:"power3.out"}},{0.2 + 0.09 * len(P):.2f});' if s else "") + f'tl.to("{q} .p b",{{y:{-60 * u:.0f},scale:.6,opacity:0,duration:.24,ease:"power3.in",stagger:.03}},{sal - 0.03 * len(P):.2f});' + (f'tl.to("{q} .s",{{opacity:0,duration:.2}},{sal:.2f});' if s else "")
    if T == "fecha":
        m = "".join(f"<i>{e(x) if x != ' ' else '&nbsp;'}</i>" for x in X); pas = min(0.055, (d - 1) / max(1, len(X)))
        return f'<div class="f">{m}<u></u></div>', f'{q}{{top:{top}%;left:8%;right:8%;text-align:center}} {q} .f{{display:inline-block;font:700 {min(64, 1250 / max(8, len(X))) * u * k:.0f}px/1.3 "Space Mono";color:#fff;padding:.28em .6em;background:rgba(12,11,18,.72);border-left:{8 * u:.0f}px solid {c}}} {q} i{{font-style:normal;opacity:0}} {q} u{{display:inline-block;width:.55em;height:.95em;background:{c};vertical-align:-.12em;margin-left:.1em}}', f'tl.fromTo("{q} .f",{{scaleX:0,opacity:0}},{{scaleX:1,opacity:1,duration:.22,ease:"power3.out"}},0);tl.to("{q} i",{{opacity:1,duration:.01,stagger:{pas:.3f}}},.2);tl.to("{q} u",{{opacity:0,duration:.01,repeat:{max(1, int((sal - 0.4) / 0.32))},yoyo:true,repeatDelay:.3}},.4);tl.to("{q} .f",{{scaleX:0,opacity:0,duration:.22,ease:"power3.in"}},{sal:.2f});'
    if T == "nombre":
        s = f'<div class="s">{e(g["sub"])}</div>' if g.get("sub") else ""
        return f'<div class="n"><div class="b"></div><div class="x"><div class="t">{e(X)}</div>{s}</div></div>', f'{q}{{top:{top}%;left:6%;right:14%}} {q} .n{{display:inline-flex;overflow:hidden;border-radius:{14 * u:.0f}px;background:rgba(16,14,22,.86)}} {q} .b{{width:{22 * u:.0f}px;background:{c}}} {q} .x{{padding:{22 * u:.0f}px {38 * u:.0f}px {24 * u:.0f}px {30 * u:.0f}px}} {q} .t{{font:900 {74 * u * k:.0f}px/1.05 "Archivo Black";color:#fff}} {q} .s{{margin-top:{8 * u:.0f}px;font:700 {36 * u * k:.0f}px/1.2 Montserrat;color:{tono(c, 1.35)}}}', f'tl.fromTo("{q} .n",{{x:{-1000 * u:.0f}}},{{x:0,duration:.42,ease:"power4.out"}},0);tl.fromTo("{q} .x > div",{{y:{70 * u:.0f},opacity:0}},{{y:0,opacity:1,duration:.32,ease:"power3.out",stagger:.07}},.2);tl.to("{q} .n",{{x:{-1100 * u:.0f},duration:.28,ease:"power3.in"}},{sal:.2f});'
    if T == "golpe":
        n = 15; pt = " ".join(f"{250 + (240 if j % 2 == 0 else 168 + 26 * r()) * __import__('math').sin(j * 3.14159 / n):.1f},{250 - (240 if j % 2 == 0 else 168 + 26 * r()) * __import__('math').cos(j * 3.14159 / n):.1f}" for j in range(2 * n)); L = 860 * u * k
        return f'<div class="g"><svg viewBox="0 0 500 500"><polygon points="{pt}" fill="#15131c" transform="translate(0 14)"/><polygon points="{pt}" fill="{c}" stroke="#15131c" stroke-width="10" stroke-linejoin="round"/></svg><div class="t">{e(X)}</div></div>', f'{q}{{top:{top}%;left:0;right:0}} {q} .g{{position:absolute;left:50%;width:{L:.0f}px;height:{L:.0f}px;margin:{-L / 2:.0f}px 0 0 {-L / 2:.0f}px;display:grid;place-items:center}} {q} svg{{position:absolute;inset:0}} {q} .t{{position:relative;font:900 {min(170, 900 / max(4, len(X))) * u * k:.0f}px/1 "Archivo Black";color:#fff;-webkit-text-stroke:{9 * u:.0f}px #15131c;paint-order:stroke fill;text-shadow:{grueso(9, "#15131c")}}}', f'tl.fromTo("{q} .g",{{scale:.1,rotation:-26}},{{scale:1.12,rotation:5,duration:.14,ease:"power4.out"}},0);tl.to("{q} .g",{{scale:1,rotation:-3,duration:.12,ease:"power2.inOut"}},.14);tl.to("{q} .g",{{scale:1.05,rotation:1,duration:{max(0.1, d - 0.46):.2f},ease:"none"}},.26);tl.to("{q} .g",{{scale:0,rotation:18,duration:.16,ease:"power3.in"}},{d - 0.18:.2f});'
    if T in ("bloques", "capitulo"):
        cx = 6 if W < H else 12; cy = max(1, round(cx * H / W)); m = "".join(f'<i style="background:{tono(c, 0.72 + 0.5 * r())}"></i>' for _ in range(cx * cy)); t = f'<div class="t">{e(X)}</div>' if T == "capitulo" else ""; ent = 0.36 if t else d * 0.36
        return f'<div class="r">{m}</div>{t}', f'{q}{{inset:0}} {q} .r{{position:absolute;inset:0;display:grid;grid-template-columns:repeat({cx},1fr);grid-template-rows:repeat({cy},1fr)}} {q} i{{display:block;margin:-1px;border-radius:{10 * u:.0f}px;box-shadow:inset 0 {-14 * u:.0f}px 0 rgba(0,0,0,.18),inset 0 {8 * u:.0f}px 0 rgba(255,255,255,.2)}} {q} .t{{position:absolute;left:7%;right:7%;top:44%;text-align:center;font:900 {min(170, 1300 / max(6, len(X))) * u * k:.0f}px/1.05 "Archivo Black";color:#fff;-webkit-text-stroke:{8 * u:.0f}px #15131c;paint-order:stroke fill;text-shadow:{grueso(12, "#15131c")}}}', f'tl.fromTo("{q} i",{{scale:0,rotation:-35}},{{scale:1.03,rotation:0,duration:{ent * 0.62:.2f},ease:"power3.out",stagger:{{amount:{ent * 0.38:.2f},from:"start",grid:[{cy},{cx}]}}}},0);' + (f'tl.fromTo("{q} .t",{{scale:.4,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:"back.out(2)"}},.32);tl.to("{q} .t",{{scale:.7,opacity:0,duration:.18}},{d - 0.5:.2f});' if t else "") + f'tl.to("{q} i",{{scale:0,rotation:35,duration:{ent * 0.6:.2f},ease:"power3.in",stagger:{{amount:{ent * 0.38:.2f},from:"end",grid:[{cy},{cx}]}}}},{d - ent:.2f});'
    if T == "cierre":
        s = f'<div class="s">{e(g["sub"])}</div>' if g.get("sub") else ""
        return f'<div class="v"></div><div class="c"><div class="t">{e(X)}</div>{s}</div>', f'{q}{{inset:0}} {q} .v{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,9,16,.35),rgba(10,9,16,.82))}} {q} .c{{position:absolute;left:8%;right:8%;top:{top - 7}%;text-align:center}} {q} .t{{font:900 {min(122, 2300 / max(12, len(X))) * u * k:.0f}px/1.08 "Archivo Black";color:#fff;text-shadow:0 {6 * u:.0f}px {26 * u:.0f}px rgba(0,0,0,.6)}} {q} .s{{display:inline-block;margin-top:{48 * u:.0f}px;padding:{24 * u:.0f}px {52 * u:.0f}px {30 * u:.0f}px;font:900 {50 * u * k:.0f}px/1.1 "Archivo Black";color:#15131c;background:{c};border-radius:{20 * u:.0f}px;box-shadow:0 {12 * u:.0f}px 0 {osc}}}', f'tl.fromTo("{q} .v",{{opacity:0}},{{opacity:1,duration:.5,ease:"power2.out"}},0);tl.fromTo("{q} .t",{{y:{90 * u:.0f},opacity:0}},{{y:0,opacity:1,duration:.5,ease:"power4.out"}},.15);' + (f'tl.fromTo("{q} .s",{{scale:0}},{{scale:1,duration:.45,ease:"back.out(2.4)"}},.6);tl.to("{q} .s",{{scale:1.06,duration:.36,ease:"sine.inOut",yoyo:true,repeat:{max(1, int((d - 1.2) / 0.36))}}},1.1);' if s else "")
    if T == "barras":
        a = max(2, (H - W / 2.0) / 2 / H * 100) if W > H else 9; return '<i class="a"></i><i class="z"></i>', f'{q}{{inset:0}} {q} i{{position:absolute;left:0;right:0;height:{a:.1f}%;background:#000}} {q} .a{{top:0}} {q} .z{{bottom:0}}', f'tl.fromTo("{q} .a",{{yPercent:-101}},{{yPercent:0,duration:.5,ease:"power3.out"}},0);tl.fromTo("{q} .z",{{yPercent:101}},{{yPercent:0,duration:.5,ease:"power3.out"}},0);tl.to("{q} .a",{{yPercent:-101,duration:.4,ease:"power3.in"}},{d - 0.42:.2f});tl.to("{q} .z",{{yPercent:101,duration:.4,ease:"power3.in"}},{d - 0.42:.2f});'
    if T == "contador":
        a, b = float(g.get("de", 0)), float(g.get("a", 100)); return f'<div class="t"><span>{a:.0f}</span></div>' + (f'<div class="s">{e(X)}</div>' if X else ""), f'{q}{{top:{top}%;left:6%;right:6%;text-align:center}} {q} .t{{font:900 {230 * u * k:.0f}px/1 "Archivo Black";color:{c};-webkit-text-stroke:{8 * u:.0f}px #15131c;paint-order:stroke fill;text-shadow:{grueso(12, osc)};font-variant-numeric:tabular-nums}} {q} .s{{margin-top:{26 * u:.0f}px;font:700 {50 * u * k:.0f}px/1.2 Montserrat;color:#fff;text-shadow:0 {3 * u:.0f}px {14 * u:.0f}px rgba(0,0,0,.75)}}', f'{{const o={{v:{a}}},n=document.querySelector("{q} span");tl.fromTo("{q} .t",{{scale:.4,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:"back.out(2)"}},0);tl.to(o,{{v:{b},duration:{max(0.3, d - 0.9):.2f},ease:"power2.out",onUpdate:()=>{{n.textContent=Math.round(o.v).toLocaleString("es")}}}},.15);tl.to("{q}",{{opacity:0,duration:.2}},{sal:.2f});}}'
    if T in ("corazones", "confeti", "estrellas"):
        n = {"corazones": 26, "confeti": 90, "estrellas": 34}[T]; D = {"corazones": '<path d="M50 88C12 58 6 40 6 28 6 12 18 4 29 4c9 0 17 6 21 14C54 10 62 4 71 4c11 0 23 8 23 24 0 12-6 30-44 60z"/>', "estrellas": '<path d="M50 3l13 33 35 2-27 22 9 35-30-19-30 19 9-35L2 38l35-2z"/>'}.get(T); m = s = ""
        COL = [c, tono(c, 1.4), tono(c, 0.75)] if T != "confeti" else [c, "#ff4f6d", "#3fb6ff", "#5be07a", "#ffffff", "#a06bff"]
        for j in range(n):
            z = (34 + 70 * r()) * u * k * (0.45 if T == "confeti" else 1); x = 100 * r(); t = r() * max(0.05, d - 1.5); v = 0.9 + 0.6 * r(); col = COL[int(r() * len(COL)) % len(COL)]; gi = -40 + 80 * r()
            m += (f'<svg class="k{j}" viewBox="0 0 100 100" style="left:{x:.1f}%;width:{z:.0f}px;height:{z:.0f}px;fill:{col}">{D}</svg>' if D else f'<b class="k{j}" style="left:{x:.1f}%;width:{z:.0f}px;height:{z * 0.6:.0f}px;background:{col}"></b>')
            if T == "corazones": s += f'tl.fromTo("{q} .k{j}",{{y:{H * 1.03:.0f},x:0,scale:.2,rotation:{gi:.0f},opacity:0}},{{y:{H * (0.15 + 0.4 * r()):.0f},x:{(r() - 0.5) * 260 * u:.0f},scale:1,rotation:{-gi:.0f},opacity:1,duration:{v * 0.75:.2f},ease:"power2.out"}},{t:.2f});tl.to("{q} .k{j}",{{opacity:0,scale:.4,duration:{v * 0.25:.2f}}},{t + v * 0.75:.2f});'
            elif T == "confeti": s += f'tl.fromTo("{q} .k{j}",{{y:{-80 * u:.0f},x:0,rotation:0,rotationX:0}},{{y:{H * 1.05:.0f},x:{(r() - 0.5) * 420 * u:.0f},rotation:{gi * 12:.0f},rotationX:{720 * r():.0f},duration:{v + 0.45:.2f},ease:"power1.in"}},{t * 0.7:.2f});'
            else: s += f'tl.fromTo("{q} .k{j}",{{y:{H * (0.06 + 0.8 * r()):.0f},scale:0,rotation:{gi:.0f}}},{{scale:1,rotation:{gi + 60:.0f},duration:{v * 0.3:.2f},ease:"back.out(3)"}},{t:.2f});tl.to("{q} .k{j}",{{scale:0,rotation:{gi + 120:.0f},duration:{v * 0.35:.2f},ease:"power2.in"}},{t + v * 0.35:.2f});'
        return m, f'{q}{{inset:0;overflow:hidden}} {q} svg,{q} b{{position:absolute;top:0;display:block}} {q} svg{{filter:drop-shadow(0 {5 * u:.0f}px {8 * u:.0f}px rgba(0,0,0,.35))}}', s
    f = Path(proy) / g["html"]; t = f.read_text(encoding="utf-8"); css = "\n".join(re.findall(r"<style>(.*?)</style>", t, re.S)); js = "\n".join(re.findall(r"<script>(.*?)</script>", t, re.S)); return re.sub(r"<(style|script)>.*?</\1>", "", t, flags=re.S).replace("ID", f"g{i}"), css.replace("ID", f"g{i}"), "{" + js.replace("ID", f"g{i}") + "}"
def pagina(L, W, H, D, proy):
    P = [pieza(g, i, d, W, H, proy) for i, (g, d) in enumerate(L)]; q = "".join(f'<div id="c{i}" class="clip" data-start="0" data-duration="{D:.3f}" data-track-index="{i}" data-layout-allow-overflow data-layout-allow-overlap><div id="g{i}" class="g">{p[0]}</div></div>\n' for i, p in enumerate(P))
    return f'<!doctype html>\n<html lang="es"><head><meta charset="UTF-8"/><script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{W}px;height:{H}px;overflow:hidden;background:transparent}}#root,.clip{{position:absolute;inset:0}}.g{{position:absolute}}\n' + "\n".join(p[1] for p in P) + f'</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{D:.3f}" data-width="{W}" data-height="{H}">\n{q}</div><script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});\n' + "\n".join(p[2] for p in P) + '\nwindow.__timelines["main"]=tl;</script></body></html>\n'
def hacer(proy, H, T, fps, W, A):
    """anima cada gráfico una vez y devuelve [(archivo, segundo en que entra, duración)]"""
    L = H.get("graficos") or []; S = []
    if not L: return S
    instala(); d0 = Path(proy) / "pruebas" / "graficos"; d0.mkdir(parents=True, exist_ok=True)
    for n, g in enumerate(L):
        t = min(cuando(g, T), max(0, T["dur"] - 0.3)); d = min(g.get("dura") or TIPOS[g["tipo"]] or max(0.6, T["dur"] - t), T["dur"] - t); d = max(0.4, round(d * fps) / fps); pg = pagina([(g, d)], W, A, d, proy); f = d0 / f"{n + 1:02d}_{g['tipo']}_{hashlib.sha1((pg + VERSION + str(fps)).encode()).hexdigest()[:10]}.mov"; S.append((f, round(t * fps) / fps, d))
        if f.exists(): continue
        c = d0 / f"_{f.stem}"; c.mkdir(exist_ok=True); (c / "index.html").write_text(pg, encoding="utf-8"); (c / "meta.json").write_text(json.dumps({"id": "main", "name": g["tipo"]})); r = corre(["npx", "--yes", f"hyperframes@{VERSION}", "render", str(c), "--format", "mov", "--fps", str(fps), "--quality", "draft", "--quiet", "--output", str(f.resolve())])
        if r.returncode or not f.exists(): sys.exit(f"No salió el gráfico {n + 1} ({g['tipo']}): " + (r.stdout + r.stderr)[-900:])
        shutil.rmtree(c, ignore_errors=True); print(f"  gráfico {g['tipo']} listo", flush=True)
    return S
