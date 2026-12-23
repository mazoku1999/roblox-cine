"""Subtítulos de TikTok: pocas palabras a la vez y la que se dice en color. Genera un .ass que ffmpeg quema en el video."""
import json
from pathlib import Path
from comun import historia, limpia
EST = {"clasico": ("Arial Black", 84, "FFFFFF", "FFE14A"), "limpio": ("Helvetica Neue", 76, "FFFFFF", "FFFFFF"), "rosa": ("Arial Rounded MT Bold", 86, "FFFFFF", "FF8AC4"), "comic": ("Chalkboard SE", 88, "FFFFFF", "7CF0FF")}
hx = lambda c: f"&H00{c[4:6]}{c[2:4]}{c[0:2]}&"; tm = lambda s: f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
def letreros(H): return any(p.get("letrero") for e in H.get("escenas", []) for p in e.get("planos", []))
def hacer(proy):
    H = historia(proy); o = H.get("subtitulos"); con = bool(o); o = {"estilo": o} if isinstance(o, str) else (o if isinstance(o, dict) else {}); fu, ta, c, r = EST.get(o.get("estilo", "clasico"), EST["clasico"]); T = json.loads((Path(proy) / "tiempos.json").read_text()); n = o.get("palabras", 3); import comun; AN, AL = comun.medidas(H); y = int(o.get("altura", 0.74 if AL > AN else 0.86) * AL)
    L = [f"[Script Info]\nScriptType: v4.00+\nPlayResX: {AN}\nPlayResY: {AL}\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: S,{o.get('fuente', fu)},{o.get('tamano', ta)},{hx(o.get('color', c))},{hx(c)},&H00101010&,&H64000000&,-1,0,0,0,100,100,0,0,1,7,3,5,70,70,0,1\nStyle: L,Georgia,104,&H00FFFFFF&,&H00FFFFFF&,&H50000000&,&H78000000&,-1,0,0,0,100,100,2,0,1,2,4,5,90,90,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    from comun import planos
    for (i, e, q, _), p in zip(planos(H), T["planos"]):                                       # letreros: "10 años después"
        z = q.get("letrero")
        if z: z = {"texto": z} if isinstance(z, str) else z; a = p["t0"] + z.get("en", 0.15); b = min(p["t0"] + p["dur"] - 0.05, a + z.get("dura", p["dur"])); L.append(f"Dialogue: 1,{tm(a)},{tm(b)},L,,0,0,0,,{{\\an5\\pos({AN // 2},{int(z.get('altura', 0.3 if AL > AN else 0.15) * AL)})\\fad(350,350)\\fs{z.get('tamano', 104)}\\c{hx(z.get('color', 'FFFFFF'))}}}" + z["texto"].replace("|", "\\N"))
    for p in T["planos"] if con else []:
        for f in p["frases"]:
            W = f["palabras"]; G, g = [], []
            for w in W:
                g.append(w)
                if len(g) >= n or w[0][-1:] in ".?!…,;:": G.append(g); g = []
            if g: G.append(g)
            for k, g in enumerate(G):
                fin = min(G[k + 1][0][1] if k + 1 < len(G) else g[-1][2] + 0.25, g[-1][2] + 0.6)
                for i, w in enumerate(g):
                    a = w[1]; b = g[i + 1][1] if i + 1 < len(g) else fin; tx = " ".join((f"{{\\c{hx(o.get('resalta', r))}}}{q[0]}{{\\c{hx(o.get('color', c))}}}" if j == i else q[0]) for j, q in enumerate(g)); po = "{\\an5\\pos(%d,%d)%s}" % (AN // 2, y, "\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)" if i == 0 else "")
                    L.append(f"Dialogue: 0,{tm(a)},{tm(b)},S,,0,0,0,,{po}{tx}")
    s = Path(proy) / "subtitulos.ass"; s.write_text("\n".join(L) + "\n"); return s
