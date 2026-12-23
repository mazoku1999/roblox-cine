"""Biblioteca propia: personajes y lugares guardados para usarlos en cualquier video, por su nombre.
Un personaje guardado se usa con {"base": "nombre"}; un lugar, con {"escenario": "nombre"}."""
import json, re, shutil, sys
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent; BIB = SKILL / "biblioteca"; nom = lambda a: a[0] if isinstance(a, list) else a
def lee(tipo): return {f.stem: json.loads(f.read_text()) for f in sorted((BIB / tipo).glob("*.json"))} if (BIB / tipo).exists() else {}
def junta(b, d):
    """Ficha guardada + los cambios que pida este video."""
    m = {**b, **{k: v for k, v in d.items() if k not in ("base", "ropa", "mas", "sin")}}
    if b.get("ropa") or d.get("ropa"): m["ropa"] = {**(b.get("ropa") or {}), **(d.get("ropa") or {})}
    q = {*(d.get("sin") or []), *(nom(a) for a in d.get("mas") or [] if nom(a) != "pieza")}; mas = [a for a in b.get("mas") or [] if nom(a) not in q] + (d.get("mas") or []); mas and m.__setitem__("mas", mas); s = [*(b.get("sin") or []), *(d.get("sin") or [])]; s and m.__setitem__("sin", s); return m
def expande(H):
    per = H.get("personajes") or {}; P = lee("personajes")
    for q, d in per.items():
        b = d.get("base"); n = 0
        while b in P and (b not in per or b == q) and n < 6: d = junta(P[b], d); b = d.get("base") if d.get("base") != b else None; n += 1
        per[q] = d
    return H
def indice():
    """Archivo que carga el motor. Se rehace en cada cambio."""
    BIB.mkdir(exist_ok=True); L = lee("lugares"); (BIB / "indice.js").write_text("window.BIBLIO = " + json.dumps({"personajes": lee("personajes"), "lugares": L, "js": sorted(f.name for f in (BIB / "js").glob("*.js")) if (BIB / "js").exists() else []}, ensure_ascii=False) + ";\nObject.assign(window.ESCENARIOS, window.BIBLIO.lugares);\n")
def guarda(proy, tipo, que, como, H, accesorios):
    como = re.sub(r"[^a-z0-9ñ-]+", "-", (como or que).lower()).strip("-"); proy = Path(proy); im = BIB / "img"
    def imgs(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "imagen" and isinstance(v, str) and not v.startswith("bib/"): im.mkdir(parents=True, exist_ok=True); n = f"{como}-{Path(v).name}"; shutil.copy(proy / v, im / n); o[k] = "bib/" + n
                else: imgs(v)
        elif isinstance(o, list): [imgs(v) for v in o]
    if tipo == "personaje":
        d = (H.get("personajes") or {}).get(que) or sys.exit(f'"{que}" no está en personajes ({", ".join(H.get("personajes") or {})})'); d = dict(d); per = H["personajes"]; n = 0
        while d.get("base") in per and d["base"] != que and n < 6: d = junta(per[d["base"]], d) | ({"base": per[d["base"]]["base"]} if per[d["base"]].get("base") else {}); n += 1
        if d.get("base") in per: d.pop("base")
        propias = [nom(a) for a in [*(d.get("mas") or []), *(d.get("acc") or [])] if nom(a) not in accesorios]
        if propias and (proy / "extra.js").exists(): (BIB / "js").mkdir(parents=True, exist_ok=True); shutil.copy(proy / "extra.js", BIB / "js" / f"{como}.js"); print(f"También guardé el código de: {', '.join(propias)}")
        t = "personajes"
    elif tipo == "lugar":
        E = H.get("escenas") or []; e = next((e for i, e in enumerate(E) if str(i + 1) == str(que) or any(p.get("id") == que for p in e.get("planos", []))), None) or sys.exit("Di el número de la escena o el id de uno de sus planos."); que == como and sys.exit("Ponle nombre al lugar: guarda <proyecto> lugar <escena> <nombre>"); d = {k: e[k] for k in ("lugar", "op", "clima", "luz", "marca") if e.get(k) is not None}
        if e.get("cosas"): d["op"] = {**(d.get("op") or {}), "cosas": [*((d.get("op") or {}).get("cosas") or []), *e["cosas"]]}
        if e.get("escenario"): b = lee("lugares").get(e["escenario"]); d = {**(b or {"sobre": e["escenario"]}), **d}
        d.setdefault("lugar", None); d["lugar"] or d.pop("lugar"); d.setdefault("marca", [0, 0.3]) if "sobre" not in d else None; t = "lugares"
    else: sys.exit("Puedo guardar «personaje» o «lugar».")
    imgs(d); (BIB / t).mkdir(parents=True, exist_ok=True); f = BIB / t / f"{como}.json"; nuevo = not f.exists(); f.write_text(json.dumps(d, ensure_ascii=False, indent=1)); indice(); print(f"{'Guardado' if nuevo else 'Actualizado'}: {como}. Úsalo en cualquier video con " + (f'"base": "{como}"' if t == "personajes" else f'"escenario": "{como}"')); return como
def lista():
    P, L = lee("personajes"), lee("lugares"); print("Personajes: " + (", ".join(P) or "ninguno todavía") + "\nLugares: " + (", ".join(L) or "ninguno todavía")); fo = sorted((BIB / "fotos").glob("*.jpg")) if (BIB / "fotos").exists() else []; fo and print(f"Fotos: {BIB / 'fotos'}")
