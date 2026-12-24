#!/usr/bin/env python3
"""ESTUDIO — un solo comando para todo el video.
  nuevo <proyecto> [--ejemplo tormenta]    crea la carpeta del video con una historia.json de partida
  validar <proyecto>                      revisa nombres, planos y archivos antes de renderizar
  voces <proyecto> [--borrador] [--autorizado] [--solo ella,el] [--todo]
  tiempos <proyecto>                      duración de cada plano y bocas
  sonido <proyecto>                       mezcla: voces, ambiente, efectos y música
  cuadros <proyecto> [--planos a,b] [--por 3]    hoja con cuadros de cada plano
  imagenes <proyecto> [--planos a,b]      una imagen de 1080x1920 en calidad final por plano, en imagenes/
  ficha <proyecto> [personajes] [--caras] [--grande]   cada personaje de frente, lado, espalda, cara y pies
  referencia <imagen> [hoja.jpg]          colores por zona y detalles ampliados de una imagen que pasó el usuario
  compara <proyecto> <personaje> <imagen> el personaje junto a su referencia
  guarda <proyecto> personaje <id> [nombre] | lugar <escena> <nombre>   a la biblioteca, para otros videos
  requisitos [--instala]                  revisa si la computadora tiene lo necesario; con --instala pone HyperFrames y su skill si faltan
  biblioteca                              lo que ya está guardado
  borrador <proyecto>                     video chico y rápido con sonido
  final <proyecto> [--muestras 60]        video de 1080x1920 (solo rehace los planos que cambiaron)
        con --en modal [--cuenta X] [--gpus 10]   lo dibuja en gráficas de Modal (opcional, cuesta crédito; sin eso, en esta computadora)
        con --en beam [--gpus 3]   lo dibuja en RTX 4090 de Beam (opcional, cuesta crédito; más barato que Modal)
        con --en daytona   lo mismo en una RTX 4090 de Daytona
  modal [cuenta] [--en modal|aqui]        cuentas de Modal conectadas; deja fija una, y dónde dibujar siempre
  graficos <proyecto>                     anima los títulos, transiciones y cierres (HyperFrames) y muestra cómo quedan
  revisar <proyecto> [--borrador]         comprueba el video terminado
  retrato <proyecto> <escenario> <a,b> <salida.jpg>   foto de los personajes para usarla dentro de la historia
  catalogo [escenarios|personajes|accesorios|animales|poses|emociones|sonidos|...]"""
import argparse, concurrent.futures as cf, difflib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
if os.name == "nt" and not sys.flags.utf8_mode and __name__ == "__main__": sys.exit(subprocess.call([sys.executable, "-X", "utf8", *sys.argv]))      # acentos en Windows
if "requisitos" in sys.argv[1:2] and __name__ == "__main__": sys.path.insert(0, str(Path(__file__).resolve().parent)); import requisitos; sys.exit(requisitos.revisa())
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import *
import biblioteca
import tiempos as TM
REN = str(SKILL / "scripts" / "render.mjs"); CAT = SKILL / "recursos" / "catalogo.json"

def catalogo():
    fu = [*(SKILL / "motor").glob("*.js"), *(SKILL / "scripts").glob("sonido.py"), Path(__file__)]
    if CAT.exists() and CAT.stat().st_mtime > max(f.stat().st_mtime for f in fu): return json.loads(CAT.read_text())
    g = SKILL / "recursos" / "_cat"; g.mkdir(exist_ok=True); (g / "c.js").write_text('''const E=EST,k=(o)=>Object.keys(o||{});console.log("CATALOGO"+JSON.stringify({escenarios:k(ESCENARIOS),"de-escenario":Object.fromEntries(k(ESCENARIOS).map(n=>[n,ESCENARIOS[n].lugar])),lugares:k(E.LUGARES).filter(x=>x!=="_"&&x!=="vacio"),personajes:k(REPARTO),accesorios:k(E.ACC),ops:Object.fromEntries(k(E.LUGARES).filter(n=>n!=="_").map(n=>[n,[...new Set([...String(E.LUGARES[n]).matchAll(/\\bo\\.([a-zA-Z_]+)/g)].map(x=>x[1]))]])),"opciones-accesorios":Object.fromEntries(k(E.ACC).filter(n=>!E.PRENDA[n]).map(n=>[n,[...new Set([...String(E.ACC0?.[n]||E.ACC[n]).matchAll(/\\bo\\.([a-zA-Z_]+)/g)].map(x=>x[1]))]])),animales:k(E.ANIMALES),"accesorios-animales":k(E.ACC_ANIMAL),"dibujos-ropa":k(E.DIBUJO),prendas:k(E.PRENDA),opciones:Object.fromEntries(k(E.PRENDA).map(n=>[n,Object.assign({_:E.PRENDA[n].que},E.PRENDA[n].op)])),estampados:k(E.PATRON),simbolos:k(E.SIMBOLO),acabados:k(E.ACABADO),"ojos-mascara":k(E.OJOS_MASCARA),"partes-del-cuerpo":k(E.ANCLA),peinados:["bacon","long","short","bun","cap",...k(RBX.PELOS)],"ojos-cara":E.OJOS,"bocas-cara":E.BOCAS,"extras-cara":E.EXTRAS,muebles:E.OP_MUEBLE,suelos:k(E.SUELO),horas:k(E.HORA),ambientes:E.AMBIENTES,emociones:k(E.DIRECTOR.EMO),poses:k(E.DIRECTOR.POSE),encuadres:k(E.DIRECTOR.ENC).concat("general","detalle"),detalles:k(E.DIRECTOR.DETALLE).filter(x=>x!=="_")}));window.GUION={nombre:"c",planos:[E.escena({n:"c",lugar:"vacio"})]};''')
    r = corre(["node", REN, "foto", str(g / "c.js"), "--t", "0", "--muestras", "1", "--escala", "0.1", "--salida", str(g / "x")]); m = re.search(r"CATALOGO(\{.*\})", r.stdout)
    if not m: sys.exit("No pude leer el catálogo del motor:\n" + r.stdout[-800:] + r.stderr[-400:])
    C = json.loads(m[1]); import sonido; C["sonidos"] = sorted([*sonido.ARCH, *sonido.FAB]); C["musica"] = [*sonido.ANIMO, "ninguna"]; CAT.write_text(json.dumps(C, ensure_ascii=False, indent=1)); shutil.rmtree(g, ignore_errors=True); return C

CAMARA = ["fija", "acerca", "aleja", "sube", "baja", "izquierda", "derecha", "orbita", "sigue", "temblor", "golpe"]
CLAVES = {"plano": "id encuadre de quien dice dur antes despues camara altura angulo cerca foco lente giro corre con separacion entra sale entraEn saleEn sonidos golpeEn pov objeto luz letrero ambiente".split(), "con": "contacto emocion cara pose mira vista a en camina llora ojos gesto seco cambia mano silla asiento alto modo tarda parpadea".split(), "personaje": "base tipo pelo pelo2 broche semilla marcas ojos cejas labios piel peinado ropa acc mas sin escala voz animal nombre color o".split(), "escena": "cosas escenario lugar op clima luz marca con planos ambiente nota".split(), "historia": "graficos formato titulo idioma personajes voces voz musica subtitulos escenas nota fecha".split()}
TELA = "color patron lineas color3 escala gira acabado simbolo texto imagen hasta medio brilla".split(); ALIAS_P = "telarana cuadros cuadricula puntos jean denim militar punto lana puffer madera piel".split(); ROPA = "torso manga corta sinManga pantalon short medias zapatos descalzo guantes falda metal lado leggings cola aleta".split()
FORMA = "caja esfera domo cilindro cono aro torno tubo trazo simbolo texto imagen grupo".split(); FORMA_OP = "en gira color tela material brilla redondo escala espejo repite grosor alto ancho tam caras arco recto cerrado rug fondo borde fuente letra doble nota".split()
LUZ = "base solDir solCol solFuerza solDisco cenit horizonte suelo halo nubes nubeCol cieloFuerza rebote reboteFuerza niebla nieblaCol nieblaCaida nieblaBase nieblaMax rayos estrellas contraste saturacion exposicion resplandor vineta tinteSombra tinteLuz grano relleno lamparas luces emision reflejos causticas viento brilloOjos nota".split()
POSE_AN = ["pie", "sentado", "acostado", "vuela", "salta"]
def validar(proy, callado=False):
    avisos = []; H, C, M = historia(proy), catalogo(), []; per = H.get("personajes", {}); propios = (Path(proy) / "extra.js").exists()
    def mira(v, lista, que, donde):
        if v is None or v in lista or propios and que in ("accesorio", "personaje base", "lugar", "escenario", "animal", "dibujo de ropa", "objeto", "pose"): return
        c = difflib.get_close_matches(str(v), lista, 2, 0.45); M.append(f'{donde}: no existe {que} "{v}"' + (f' (¿{" o ".join(c)}?)' if c else ""))
    nom = lambda a: a[0] if isinstance(a, list) else a
    def claves(d, que, donde):
        for k in d or {}: k in CLAVES[que] or M.append(f'{donde}: no conozco "{k}"' + (f' (¿{" o ".join(difflib.get_close_matches(k, CLAVES[que], 2, 0.5))}?)' if difflib.get_close_matches(k, CLAVES[que], 2, 0.5) else ""))
    def emocion(e, donde): # nombre, "enojo/llanto" u objeto con las partes de la cara
        if isinstance(e, str): [mira(x.strip(), C["emociones"], "emoción", donde) for x in e.split("/")]
        elif isinstance(e, dict):
            [M.append(f'{donde}: la emoción no lleva "{k}"') for k in e if k not in "base ojos ojoI ojoD cejas boca extras mira cuerpo fina gruesa luz".split()]; mira(e.get("base"), C["emociones"], "emoción", donde); [mira(e.get(k), C["ojos-cara"], "tipo de ojos", donde) for k in ("ojos", "ojoI", "ojoD")]; mira(e.get("boca"), C["bocas-cara"], "tipo de boca", donde); [mira(nom(x), C["extras-cara"], "extra de cara", donde) for x in e.get("extras") or []]
    def tela(v, donde): # color o { color, patron, lineas, acabado... }
        if isinstance(v, str): v == "" or v.startswith(("#", "rgb", "hsl")) or v.isalpha() or M.append(f'{donde}: "{v}" no es un color')
        elif isinstance(v, dict) and not v.get("simbolo"):
            [M.append(f'{donde}: una tela no lleva "{k}"') for k in v if k not in TELA]; v.get("patron") and mira(v["patron"], [*C["estampados"], *ALIAS_P, *C["simbolos"], "degradado", "simbolos", "texto", "imagen"], "estampado", donde); mira(v.get("acabado"), C["acabados"], "acabado", donde)
    def formas(L, donde):
        for f in L if isinstance(L, list) else [L] if L else []:
            t = [k for k in f if k in FORMA]; t or M.append(f'{donde}: a una forma le falta su tipo ({", ".join(FORMA)}); trae {", ".join(f)}')
            for k in f: k in FORMA or k in FORMA_OP or M.append(f'{donde}: una forma no lleva "{k}"' + (f' (¿{" o ".join(x)}?)' if (x := difflib.get_close_matches(k, [*FORMA, *FORMA_OP], 2, 0.5)) else ""))
            formas(f.get("grupo"), donde); f.get("tela") and tela(f["tela"], donde); mira(f.get("simbolo"), C["simbolos"], "símbolo", donde)
    def ropa(q, d):
        mira(d.get("peinado"), C["peinados"], "peinado", q); [mira(nom(x), C["extras-cara"], "marca de cara", q) for x in d.get("marcas") or []]
        r = d.get("ropa") or {}
        for k, v in r.items():
            base = re.sub(r"(Izq|Der)$", "", k); base in ROPA or M.append(f'{q}: "ropa" no lleva "{k}"' + (f' (¿{" o ".join(difflib.get_close_matches(k, ROPA, 2, 0.5))}?)' if difflib.get_close_matches(k, ROPA, 2, 0.5) else "")); base in ("manga", "pantalon", "medias", "zapatos", "guantes", "lado") and tela(v, f"{q}/{k}")
        t = r.get("torso"); t = t if isinstance(t, list) else [t] if t else []; t and tela(t[0], f"{q}/torso")
        for c in t[1:]:
            if isinstance(c, dict): mira(c.get("simbolo"), C["simbolos"], "símbolo", f"{q}/torso"); mira(c.get("dibujo"), C["dibujos-ropa"], "dibujo de ropa", q); c.get("tela") and tela(c["tela"], f"{q}/torso"); any(k in c for k in ("simbolo", "trazo", "texto", "imagen", "zona", "dibujo")) or M.append(f'{q}/torso: a esta capa le falta simbolo, trazo, texto, imagen, zona o dibujo')
            else: mira(nom(c), C["dibujos-ropa"], "dibujo de ropa", q)
        for a in [*(d.get("acc") or []), *(d.get("mas") or [])]:
            n = nom(a); mira(n, C["accesorios"], "accesorio", q); op = C["opciones"].get(n); o = a[1] if isinstance(a, list) and len(a) > 1 else {}
            if not op:
                ac = C["opciones-accesorios"].get(n)
                if ac and "garra" not in ac: [avisos.append(f'{q}/{n}: no parece tener la opción "{k}" (tiene: {", ".join(ac)})') for k in o if k not in ac]
                continue
            for k, v in o.items():
                if k not in op: x = difflib.get_close_matches(k, op, 2, 0.4); M.append(f'{q}/{n}: no tiene la opción "{k}"' + (f' (¿{" o ".join(x)}?)' if x else f' (tiene: {", ".join(z for z in op if z != "_")})'))
                elif k in ("color", "forro"): tela(v, f"{q}/{n}")
            if n == "pieza": mira(o.get("en", "pecho"), C["partes-del-cuerpo"], "parte del cuerpo", q); o.get("formas") or M.append(f"{q}/pieza: faltan las formas"); n == "pieza" and formas(o.get("formas"), f"{q}/pieza")
            oj = o.get("ojos"); n == "mascara" and oj and oj != "no" and mira(oj if isinstance(oj, str) else oj.get("forma"), C["ojos-mascara"], "forma de ojos", q)
    claves(H, "historia", "historia"); [claves(d, "personaje", q) for q, d in per.items()]; [claves(e, "escena", f"escena {n + 1}") for n, e in enumerate(H.get("escenas", []))]
    if H.get("graficos"): import graficos; M += graficos.revisa(H, {i for i, *_ in planos(H)})
    H.get("formato") in (None, *FORMATOS) or M.append(f'formato "{H["formato"]}" no existe: usa {", ".join(FORMATOS)}')
    if not per: M.append("faltan los personajes")
    for q, d in per.items():
        if d.get("animal"): mira(d["animal"], C["animales"], "animal", q); [mira(nom(a), C["accesorios-animales"], "accesorio", q) for a in d.get("acc", [])]
        else: d.get("base") in per or mira(d.get("base"), C["personajes"], "personaje base", q); ropa(q, d)
        if not any(d.get(k) for k in ("base", "animal", "ropa", "mas")): M.append(f"{q}: ponle una base del catálogo, su ropa o prendas en \"mas\"")
    for i, e, p, L in planos(H):
        if e.get("escenario"): mira(e["escenario"], [*C["escenarios"], *biblioteca.lee("lugares")], "escenario", i)
        elif e.get("lugar"): mira(e["lugar"], C["lugares"], "lugar", i)
        else: M.append(f"{i}: la escena no dice escenario ni lugar")
        op = e.get("op") or {}; lg = e.get("lugar") or C["de-escenario"].get(e.get("escenario"), ""); de = C["ops"].get(lg); de is not None and [(M.append if lg in ("interior", "exterior") else avisos.append)(f'{i}: "op" {k} no cambia nada en {lg} (tiene: {", ".join(sorted(de)) or "ninguna"})') for k in op if k not in de and k not in ("cosas", "nota")]; [M.append(f'{i}: "luz" no lleva "{k}"' + (f' (¿{" o ".join(x)}?)' if (x := difflib.get_close_matches(k, LUZ, 2, 0.5)) else "")) for k in e.get("luz") or {} if k not in LUZ]; e.get("clima") in (None, "", "lluvia", "nieve", "tormenta") or M.append(f'{i}: clima "{e["clima"]}" no existe (lluvia, nieve, tormenta)'); mira(op.get("suelo"), C["suelos"], "suelo", i) if e.get("lugar") == "exterior" else None; mira(op.get("hora"), C["horas"], "hora", i) if e.get("lugar") == "exterior" else None; mira(op.get("ambiente"), C["ambientes"], "ambiente", i) if e.get("lugar") == "interior" else None
        for q in [*(op.get("cosas") or []), *(e.get("cosas") or [])]:
            if q.get("formas"): formas(q["formas"], f"{i}/cosas"); continue
            m = q.get("mueble"); m or M.append(f'{i}: a una de las "cosas" le falta "mueble" o "formas"'); mira(m, C["muebles"], "mueble", i); [M.append(f'{i}/{m}: no tiene la opción "{k}" (tiene: {", ".join(C["muebles"][m])})') for k in q if m in C["muebles"] and k not in C["muebles"][m] and k not in "mueble en gira escala sube anima ritmo recorre repite sombra nota".split()]
        mira(p.get("encuadre"), [*C["encuadres"], "primer-plano", "primerisimo-plano", "plano-medio", "plano-general", "dos-personas", "plano-detalle", "completo"], "encuadre", i)
        for v in p.get("camara") if isinstance(p.get("camara"), list) else [p.get("camara")]: v and mira(re.sub(r"-(fuerte|suave)$", "", v), CAMARA, "movimiento de cámara", i)
        claves(p, "plano", i)
        en = [*([p["de"]] if isinstance(p.get("de"), str) else p.get("de") or []), *([p["quien"]] if isinstance(p.get("quien"), str) else p.get("quien") or [])]
        for q in en: q in per or M.append(f'{i}: "{q}" no está en personajes')
        for l in L: l["quien"] in per or l["quien"] in (H.get("voces") or {}) or M.append(f'{i}: habla "{l["quien"]}", que no está en personajes (si es narrador, ponlo en "voces")')
        for c in (e.get("con") or {}, p.get("con") or {}):
            for q, a in c.items():
                q in per or M.append(f'{i}: "con" menciona a "{q}", que no está en personajes'); hay_an = (per.get(q) or {}).get("animal")
                for o in [a, *[z[1] for z in a.get("cambia", [])]]:
                    claves(o, "con", f"{i}/{q}"); hay_an and mira(nom(o.get("pose")), POSE_AN, "pose de animal", f"{i}/{q}")
                    emocion(o.get("emocion"), f"{i}/{q}"); mira(o.get("vista"), ["frente", "abajo", "arriba", "suelo"], "vista", f"{i}/{q}"); hay_an or mira(nom(o.get("pose")), C["poses"], "pose", f"{i}/{q}"); m = o.get("mano"); mira(m if isinstance(m, str) else (m or {}).get("obj"), C["accesorios"], "objeto", f"{i}/{q}")
    def imgs(o):
        if isinstance(o, dict): [M.append(f"falta la imagen {v}") for k, v in o.items() if k == "imagen" and isinstance(v, str) and not v.startswith("bib/") and not (Path(proy) / v).exists()]; [imgs(v) for v in o.values()]
        elif isinstance(o, list): [imgs(v) for v in o]
    imgs(H)
    if M: print("Hay que corregir en historia.json:\n  · " + "\n  · ".join(dict.fromkeys(M)))
    if avisos and not callado: print("Ojo:\n  · " + "\n  · ".join(dict.fromkeys(avisos)))
    if not M and not callado: print(f"historia.json está bien: {len(planos(H))} planos, {len(per)} personajes.")
    return not M

def limpia_salida(s): return "\n".join(l for l in s.splitlines() if re.search(r"ERROR|FALL|AVISO|falta ", l))
def nodo(a): r = corre(["node", REN, *a]); m = limpia_salida(r.stdout + "\n" + r.stderr); return r.returncode, m
def hoja(F, sal, col, an, rot=None):
    from PIL import Image, ImageDraw, ImageFont
    al = 0; I = [Image.open(f).convert("RGB") for f in F]; al = round(an * I[0].height / I[0].width); fi = -(-len(I) // col); b = 26 if rot else 0; H = Image.new("RGB", (col * an, fi * (al + b)), "#14161b"); d = ImageDraw.Draw(H); fu = letra(17)
    for k, im in enumerate(I):
        x, y = (k % col) * an, (k // col) * (al + b); H.paste(im.resize((an, al), Image.LANCZOS), (x, y + b))
        if rot: d.text((x + 6, y + 3), rot[k][: an // 9], font=fu, fill="#ffffff")
    H.save(sal, quality=90)
def asegura(proy):
    if not validar(proy, True): sys.exit(2)
    return TM.hacer(proy, True)

def cuadros(proy, solo=None, por=3, esc=0.42, mu=16):
    T = asegura(proy); d = Path(proy) / "pruebas" / "cuadros"; d.mkdir(parents=True, exist_ok=True); U = [0.5] if por == 1 else [0.12 + 0.76 * k / (por - 1) for k in range(por)]; L = []
    for p in T["planos"]:
        if solo and p["id"] not in solo: continue
        for u in U: L.append((p["id"], round((p["t0"] + p["dur"] * u) * FPS) / FPS))
    if not L: sys.exit("No hay planos con esos nombres.")
    n = a_la_vez(3, len(L)); G = [L[k::n] for k in range(n)]
    if not solo: [f.unlink() for f in d.glob("c-*.jpg")]                                    # cuadros de la tanda anterior
    with cf.ThreadPoolExecutor(n) as ex: R = list(ex.map(lambda g: nodo(["foto", proy, "--t", ",".join(f"{t:.5f}" for _, t in g), "--muestras", str(mu), "--escala", str(esc), "--salida", str(d / "c")]), G))
    m = "\n".join(dict.fromkeys(l.strip() for _, x in R for l in x.splitlines())); m and print(m)
    F = [d / f"c-{t:.3f}.jpg" for _, t in L]
    if any(not f.exists() for f in F) or any(c for c, _ in R): sys.exit("Algún cuadro no se pudo renderizar (mira los mensajes de arriba).")
    s = Path(proy) / "pruebas" / ("hoja-parcial.jpg" if solo else "hoja.jpg"); hoja(F, s, min(8, len(L)) if por == 1 else min(9, 3 * por, len(L)), 300, [f"{i} · {t:.1f}s" for i, t in L]); print(f"Hoja: {s} ({len(L)} cuadros)")

def imagenes(proy, solo=None, mu=128):
    T = asegura(proy); d = Path(proy) / "imagenes"; d.mkdir(exist_ok=True); L = [(p["id"], round((p["t0"] + p["dur"] * 0.5) * FPS) / FPS) for p in T["planos"] if not solo or p["id"] in solo]; L or sys.exit("No hay planos con esos nombres."); n = a_la_vez(2, len(L)); G = [L[k::n] for k in range(n)]
    with cf.ThreadPoolExecutor(n) as ex: R = list(ex.map(lambda g: nodo(["foto", proy, "--t", ",".join(f"{t:.5f}" for _, t in g), "--muestras", str(mu), "--salida", str(d / "_")]), G))
    for i, t in L:
        f = d / f"_-{t:.3f}.jpg"; f.exists() or sys.exit(f"No salió {i}: " + " ".join(m for _, m in R)); f.replace(d / f"{i}.jpg"); print(f"Imagen: {d / (i + '.jpg')}")

def enlaza(a, b):
    try: b.symlink_to(a, target_is_directory=a.is_dir())
    except OSError: shutil.copytree(a, b) if a.is_dir() else shutil.copy(a, b)      # Windows sin permiso para enlaces
CARAS = ["neutro", "feliz", "risa", "triste", "enojo", "sorpresa", "miedo", "picaro"]
def ficha(proy, quien=None, caras=False, grande=False, mu=None):
    """Hoja de un personaje sin tener que escribir planos: vistas del cuerpo o sus emociones."""
    H = historia(proy); per = H.get("personajes", {}); ids = quien or [q for q, d in per.items() if not d.get("animal")]; mal = [q for q in ids if q not in per]; mal and sys.exit(f"No están en personajes: {', '.join(mal)}")
    d = Path(proy) / "pruebas" / "_ficha"; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    for f in Path(proy).iterdir():
        if f.name not in ("historia.json", "tiempos.json", "pruebas", "imagenes", "final", "voces", "sonido"): enlaza(f.resolve(), d / f.name)
    lis = caras if isinstance(caras, list) else CARAS if caras else []; E = []
    for n, q in enumerate(ids):
        v = lambda s, enc, **k: dict({"id": f"{q}-{s}", "encuadre": enc, "de": q, "camara": "fija", "dur": 1, "entra": "corte", "sale": "corte"}, **k); m = lambda g, **k: {q: dict({"mira": g, "pose": "pie"}, **k)}
        P = [v(c if isinstance(c, str) else f"cara{i + 1}", "primer", cerca=1.12, con=m(8, emocion=c)) for i, c in enumerate(lis)] if lis else [v("frente", "entero", con=m(14)), v("lado", "entero", con=m(66)), v("espalda", "entero", con=m(180)), v("cara", "primer", con=m(16)), v("pies", "entero", cerca=2.3, corre=[0, -0.6], con=m(24))]
        E.append({"lugar": "estudio", "op": {"color": "#aab4c4"}, "marca": [0, 0], "planos": P})
    (d / "historia.json").write_text(json.dumps({"titulo": "ficha", "personajes": per, "musica": "ninguna", "escenas": E}, ensure_ascii=False)); T = asegura(d); L = [(p["id"], round((p["t0"] + p["dur"] * 0.5) * FPS) / FPS) for p in T["planos"]]; n = a_la_vez(3, len(L)); G = [L[k::n] for k in range(n)]
    with cf.ThreadPoolExecutor(n) as ex: R = list(ex.map(lambda g: nodo(["foto", str(d), "--t", ",".join(f"{t:.5f}" for _, t in g), "--muestras", str(mu or (64 if grande else 12)), "--escala", "0.7" if grande else "0.36", "--salida", str(d / "c")]), G))
    m = "\n".join(dict.fromkeys(l.strip() for _, x in R for l in x.splitlines() if "sale del cuadro" not in l)); m and print(m); F = [d / f"c-{t:.3f}.jpg" for _, t in L]; falta = [f for f in F if not f.exists()]; falta and sys.exit("Algún cuadro no salió (mira los mensajes de arriba).")
    s = Path(proy) / "pruebas" / ("caras.jpg" if lis else "ficha.jpg"); col = min(8, len(lis)) if lis else (5 if len(ids) < 3 else 10); hoja(F, s, col, 520 if grande and col < 8 else 380 if len(L) <= 5 else 230, [i for i, _ in L]); print(f"Ficha: {s}"); return {i: f for (i, _), f in zip(L, F)}

def propio(t, i):
    """qué parte de extra.js afecta a este plano: todo si lo nombra o si define piezas nuevas; nada si no"""
    return t if re.search(rf"[\"']?{re.escape(i)}[\"']?\s*:", t) or re.search(r"(EST|E)\.(ACC|LUGARES|POSES|ANIMALES)|REPARTO|ESCENARIOS", t) else ""
PREF = Path.home() / ".roblox-cine.json"      # preferencias de esta computadora: cuenta de Modal fija, etc.
def prefs(): return json.loads(PREF.read_text(encoding="utf-8")) if PREF.exists() else {}
def cuentas():
    """cuentas de Modal conectadas en esta computadora"""
    f = Path(os.environ.get("MODAL_CONFIG_PATH") or Path.home() / ".modal.toml"); return re.findall(r"^\[([^\]]+)\]", f.read_text(encoding="utf-8"), re.M) if f.exists() else []
def modal_listo(cuenta, gpus, tarjeta):
    """prepara Modal y devuelve el módulo que dibuja allá"""
    import importlib.util; P = prefs(); cuenta = cuenta or P.get("cuenta") or os.environ.get("MODAL_PROFILE"); C = cuentas()
    importlib.util.find_spec("modal") or sys.exit(f'Falta Modal: "{sys.executable}" -m pip install modal')
    if not C and not os.environ.get("MODAL_TOKEN_ID"): sys.exit(f'No hay ninguna cuenta de Modal conectada. Corre esto y acepta en el navegador: "{sys.executable}" -m modal token new --profile NOMBRE')
    if cuenta and C and cuenta not in C: sys.exit(f"No tengo la cuenta de Modal «{cuenta}». Conectadas: {', '.join(C)}")
    if not cuenta and len(C) > 1: sys.exit(f"¿Con qué cuenta de Modal? Agrega --cuenta NOMBRE, o déjala fija con: modal NOMBRE. Conectadas: {', '.join(C)}")
    if cuenta: os.environ["MODAL_PROFILE"] = cuenta
    os.environ["RC_GPUS"] = str(gpus or P.get("gpus") or 10); os.environ["RC_TARJETA"] = tarjeta or P.get("tarjeta") or "L40S"; import en_modal; return en_modal
def beam_listo(cuenta, gpus):
    """prepara Beam y devuelve el módulo que dibuja allá"""
    import en_beam; en_beam.listo(); cuenta and os.environ.update(RC_BEAM=cuenta); os.environ["RC_GPUS"] = str(gpus or 3); return en_beam
def daytona_listo(gpus):
    """prepara Daytona y devuelve el módulo que dibuja allá"""
    import en_daytona; en_daytona.listo(); os.environ["RC_GPUS"] = str(gpus or 1); return en_daytona
def video(proy, mu, esc, crf, sub, sal, obreros, rapido=False, nube=None):
    H = historia(proy); T = asegura(proy); import sonido; sonido.hacer(proy, True); d = Path(proy) / "pruebas" / sub; d.mkdir(parents=True, exist_ok=True); PZ = planos(H); mot = max(p.stat().st_mtime for p in (SKILL / "motor").glob("*.js")); ex = Path(proy) / "extra.js"; extra = ex.read_text() if ex.exists() else ""; cola = []
    for k, (p, (i, e, q, L)) in enumerate(zip(T["planos"], PZ)):
        a, b = round(p["t0"] * FPS), round((p["t0"] + p["dur"]) * FPS); gente = json.dumps([e.get("con"), q, [f["quien"] for f in p["frases"]]]); per = {n: {x: y for x, y in v.items() if x != "voz"} for n, v in H["personajes"].items()}
        h = huella({x: y for x, y in e.items() if x != "planos"}, q, per, b - a, propio(extra, i), {n: v[a:b] for n, v in T["bocas"].items()}, k == 0, k == len(PZ) - 1, mu, esc, crf, mot); f = d / f"{k + 1:03d}_{limpia(i)}_{h}.mp4"; cola.append((k, i, a, b, f))
    falta = [c for c in cola if not c[4].exists()]; tot = sum(c[3] - c[2] for c in falta); print(f"{len(cola)} planos; {len(falta)} por renderizar ({tot} cuadros).", flush=True); t0 = time.time(); hecho = 0
    import threading; cerrojo = threading.Lock(); avance = [0]
    def tanda(G):
        """varias tomas en un solo navegador: el arranque (unos 30 s) se paga una vez y no en cada toma"""
        li = d / f"_tanda{G[0][0]}.json"; li.write_text(json.dumps([{"desde": a / FPS, "hasta": b / FPS, "salida": str(f.with_suffix(".tmp.mp4").resolve())} for k, i, a, b, f in G]), encoding="utf-8"); otras, pend = [], dict(enumerate(G))
        q = subprocess.Popen([shutil.which("node"), REN, "video", str(proy), "--muestras", str(mu), "--escala", str(esc), "--crf", str(crf), "--lista", str(li)] + (["--rapido"] if rapido else []), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        for l in q.stdout:
            z = re.match(r"TRAMO bien (\d+)", l); c = pend.get(int(z[1])) if z else None; tmp = c and c[4].with_suffix(".tmp.mp4")
            if not z: re.search(r"\d+/\d+ cuadros|^listo:", l) or otras.append(l.rstrip()); continue
            if not tmp.exists() or tmp.stat().st_size < 1000: continue
            tmp.replace(c[4]); pend.pop(int(z[1]))
            with cerrojo: avance[0] += c[3] - c[2]; s = time.time() - t0; print(f"  {c[1]} listo · {avance[0]}/{tot} cuadros · faltan {s / avance[0] * (tot - avance[0]) / 60:.1f} min", flush=True)
        q.wait(); m = limpia_salida("\n".join(otras))
        if pend or "ERROR" in m: print(f"    {', '.join(c[1] for c in pend.values()) or 'aviso'}: {m or 'no salió el video'}", flush=True)
    if nube and falta: m = limpia_salida("\n".join(nube.dibuja(proy, falta, T, FPS, mu, esc, crf, rapido))); m and print(f"    {m}", flush=True); falta = []      # en la nube: lo que falte se dice abajo
    grupos = [[] for _ in range(max(1, min(obreros, len(falta))))]
    for c in sorted(falta, key=lambda c: c[2] - c[3]): min(grupos, key=lambda g: sum(x[3] - x[2] for x in g)).append(c)
    TOPE = 12      # tomas por navegador: después se reinicia, para no llenar la memoria en videos largos
    def obrero(g): g = sorted(g); [tanda(g[n:n + TOPE]) for n in range(0, len(g), TOPE)]
    with cf.ThreadPoolExecutor(len(grupos)) as ex2: list(ex2.map(obrero, grupos))
    if any(not c[4].exists() for c in cola): sys.exit("Faltan planos: corrige lo que dice arriba y vuelve a correr el mismo comando; lo ya hecho no se repite.")
    l = d / "lista.txt"; l.write_text("".join("file '" + c[4].resolve().as_posix().replace("'", "'\\''") + "'\n" for c in cola)); sal.parent.mkdir(parents=True, exist_ok=True); a = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(l.resolve()), "-i", str((Path(proy) / "mezcla.wav").resolve()), "-map", "0:v", "-map", "1:a"]
    import subtitulos; donde = None
    if H.get("subtitulos") or subtitulos.letreros(H): s = subtitulos.hacer(proy).resolve(); donde = s.parent; a += ["-vf", f"ass={s.name}", "-c:v", "libx264", "-preset", "veryfast" if rapido else "slow", "-crf", str(crf), "-pix_fmt", "yuv420p"]
    else: a += ["-c:v", "copy"]
    if H.get("graficos"):      # encima del 3D y debajo de los subtítulos
        import graficos; w0, h0 = medidas(H); G = graficos.hacer(proy, H, T, FPS, w0, h0); k = a.index("-map"); ass = a[a.index("-vf") + 1] if "-vf" in a else None; f = []; u = "0:v"
        for n, (m, en, du) in enumerate(G): f += [f"[{n + 2}:v]" + (f"scale=iw*{esc}:-2," if esc != 1 else "") + f"setpts=PTS+{en:.4f}/TB[g{n}]", f"[{u}][g{n}]overlay=eof_action=pass:enable='between(t,{en:.4f},{en + du:.4f})'[v{n}]"]; u = f"v{n}"
        if ass: f.append(f"[{u}]{ass}[fin]"); u = "fin"
        a = a[:k] + [x for m, _, _ in G for x in ("-i", str(m.resolve()))] + ["-filter_complex", ";".join(f), "-map", f"[{u}]", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast" if rapido else "slow", "-crf", str(crf), "-pix_fmt", "yuv420p"]
    r = corre(a + ["-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(sal.resolve())], cwd=donde); donde and r.returncode and "No such filter" in r.stderr and sys.exit("Tu ffmpeg no puede poner subtítulos ni letreros. Corre «requisitos» para ver cómo arreglarlo, o quita \"subtitulos\" y \"letrero\". Los planos ya están hechos y no se repiten."); r.returncode and sys.exit(r.stderr[-800:]); print(f"Video: {sal} · {T['dur']:.1f} s · {sal.stat().st_size / 1e6:.0f} MB · {(time.time() - t0) / 60:.1f} min")
def hoja_graficos(proy, H, T, G):
    """cada gráfico en su momento, sobre un cuadro del plano que tiene debajo"""
    from PIL import Image; d = Path(proy) / "pruebas"; I = []; ts = [e + u * k for _, e, u in G for k in (0.25, 0.6)]
    if not G: sys.exit('La historia no tiene "graficos". Mira references/graficos.md')
    nodo(["foto", str(proy), "--t", ",".join(f"{t:.4f}" for t in ts), "--muestras", "10", "--escala", "0.36", "--salida", str(d / "_g")])
    for j, t in enumerate(ts):
        m, e, u = G[j // 2]; x = d / "_g.png"; b = d / f"_g-{float(f'{t:.4f}'):.3f}.jpg"; corre(["ffmpeg", "-v", "error", "-y", "-ss", f"{t - e:.4f}", "-i", str(m), "-frames:v", "1", "-pix_fmt", "rgba", str(x)]); im = Image.open(b).convert("RGBA"); im.alpha_composite(Image.open(x).convert("RGBA").resize(im.size)); I.append(im.convert("RGB")); b.unlink(); x.unlink()
    w, h = I[0].size; n = min(8, len(I)); W = Image.new("RGB", (n * w, -(-len(I) // n) * h)); [W.paste(x, (i % n * w, i // n * h)) for i, x in enumerate(I)]; W.save(d / "graficos.jpg", quality=88); print("Mira", d / "graficos.jpg")
def nombre(H): return re.sub(r'[/:\\*?"<>|]', "-", H.get("titulo", "video")).strip(" .-") or "video"

def revisar(proy, bor=False):
    H = historia(proy); T = json.loads((Path(proy) / "tiempos.json").read_text()); f = Path(proy) / "pruebas" / "borrador.mp4" if bor else Path(proy) / "final" / f"{nombre(H)}.mp4"; f.exists() or sys.exit(f"Todavía no existe {f}: corre primero «{'borrador' if bor else 'final'}»."); idi = H.get("idioma", "es"); w = Path(proy) / "pruebas" / "oido.wav"; w.parent.mkdir(exist_ok=True)
    fr0 = min(2, 30 / T["dur"]); n0 = max(1, int(T["dur"] * fr0)); co0 = 10 if n0 > 20 else max(1, -(-n0 // 2)) if n0 <= 16 else -(-n0 // 2)
    J = [["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,nb_frames", "-of", "json", str(f)], ["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"], ["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-vf", "blackdetect=d=0.25:pix_th=0.05,freezedetect=n=0.0004:d=0.6", "-an", "-f", "null", "-"], ["ffmpeg", "-v", "error", "-y", "-i", str(f), "-ar", "16000", "-ac", "1", str(w)], ["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", f"fps={fr0:.4f},scale={2400 // co0}:-2,tile={co0}x{-(-n0 // co0)}", "-frames:v", "1", str(Path(proy) / "pruebas" / "revision.jpg")]]
    with cf.ThreadPoolExecutor(5) as ex: R = list(ex.map(corre, J))
    ok = True; di = lambda b, t: print(("✓ " if b else "✗ ") + t); I = json.loads(R[0].stdout); v = next(s for s in I["streams"] if s["codec_type"] == "video"); d = float(I["format"]["duration"]); au = any(s["codec_type"] == "audio" for s in I["streams"])
    for b, t in [(bor or (v["width"], v["height"]) == medidas(H), f"tamaño {v['width']}x{v['height']}"), (abs(d - T["dur"]) < 0.1, f"dura {d:.2f} s (la historia pide {T['dur']:.2f})"), (au, "tiene audio")]: di(b, t); ok &= b
    s = R[1].stderr; s = s[s.rindex("Summary"):]; lu = float(re.search(r"I:\s+(-?[\d.]+)", s)[1]); pk = float(re.search(r"Peak:\s+(-?[\d.]+)", s)[1]); b = abs(lu + 14) < 1 and pk < -0.8; di(b, f"volumen {lu:.1f} LUFS, pico {pk:.1f} dB (TikTok pide −14)"); ok &= b
    ne = [x for x in re.findall(r"black_start:([\d.]+)", R[2].stderr) if 0.3 < float(x) < d - 0.8]; di(not ne, "sin cuadros negros en medio" if not ne else f"cuadros negros en {ne}"); co = re.findall(r"freeze_start: ([\d.]+)", R[2].stderr); di(not co, "nada congelado" if not co else f"imagen quieta en {co} (¿a propósito?)"); ok &= not ne
    fr = [q for p in T["planos"] for q in p["frases"]]
    if fr:
        reales = [q for q in fr if q["real"]]; di(len(reales) == len(fr), f"{len(reales)} de {len(fr)} líneas con voz"); ok &= len(reales) == len(fr); m = modelo_whisper()
        if m:
            r = corre(["whisper-cli", "-m", m, "-l", idi, "-nt", "-f", str(w)]); A = [limpia(q) for f2 in fr for q in f2["texto"].split() if limpia(q)]; B = [limpia(q) for q in r.stdout.split() if limpia(q)]; ac = sum(b.size for b in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks()) / max(1, len(A)); di(ac > 0.8, f"se entiende el {ac * 100:.0f}% de las palabras con todo el sonido encima"); ac <= 0.8 and print("    oí: " + " ".join(r.stdout.split())[:400]); ok &= ac > 0.8
        mal = []
        for q in {f2["quien"] for f2 in reales}:
            P = T["bocas"].get(q); n = len(P); E = np.zeros(n)
            for f2 in reales:
                if f2["quien"] == q: e = energia(leer(Path(proy) / "voces" / f"{f2['clave']}.wav"), 22); e = e / e.max(); a = int(round(f2["ini"] * FPS)); [E.__setitem__(a + k, max(E[a + k], e[min(len(e) - 1, int((k + 0.5) / FPS * SR))])) for k in range(int(len(e) / SR * FPS)) if 0 <= a + k < n]
            sin = sum(1 for k in range(n) if E[k] > 0.3 and P[k] == 0); con = sum(1 for k in range(n) if E[k] < 0.01 and P[k] % 10 > 1 and P[k] > 5); (sin > 3 or con > 3) and mal.append(f"{q}: {sin} cuadros con voz y boca quieta, {con} con boca abierta en silencio")
        di(not mal, "bocas sincronizadas con la voz" if not mal else "; ".join(mal)); ok &= not mal
    print(f"Mira la hoja {Path(proy) / 'pruebas' / 'revision.jpg'} antes de entregar."); return ok

def retrato(proy, esc, ids, sal):
    d = Path(proy) / "pruebas" / "retrato"; d.mkdir(parents=True, exist_ok=True); H = historia(proy); q = ids.split(","); H2 = {"titulo": "r", "personajes": {k: H["personajes"][k] for k in q}, "escenas": [{"escenario": esc, "con": {k: {"emocion": "feliz", "mira": 8 * (-1) ** i} for i, k in enumerate(q)}, "planos": [{"id": "r", "encuadre": "dos" if len(q) > 1 else "medio", "quien": q, "cerca": 0.8, "camara": "fija", "dur": 1, "entra": "corte", "sale": "corte"}]}]}
    (d / "historia.json").write_text(json.dumps(H2, ensure_ascii=False)); TM.hacer(d, True); c, m = nodo(["foto", str(d), "--t", "0.5", "--muestras", "48", "--ancho", "900", "--alto", "1000", "--salida", str(d / "r")]); c and sys.exit(m); s = Path(proy) / sal; s.parent.mkdir(parents=True, exist_ok=True); shutil.copy(d / "r-0.500.jpg", s); print(f"Retrato: {s}  (en historia.json: \"imagen\": \"{sal}\")")

def nuevo(proy, ej):
    p = Path(proy); (p / "historia.json").exists() and sys.exit(f"{p} ya tiene una historia; no la piso."); o = SKILL / "ejemplos" / ej; o.exists() or sys.exit(f"Ejemplos: {', '.join(sorted(x.name for x in (SKILL / 'ejemplos').iterdir() if x.is_dir()))}"); p.mkdir(parents=True, exist_ok=True); shutil.copy(o / "historia.json", p / "historia.json"); (o / "img").exists() and shutil.copytree(o / "img", p / "img", dirs_exist_ok=True); (o / "extra.js").exists() and shutil.copy(o / "extra.js", p / "extra.js"); print(f"Listo: {p / 'historia.json'} (copiada del ejemplo «{ej}»). Cámbiala por tu historia.")

def main():
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument("orden"); A.add_argument("proyecto", nargs="?"); A.add_argument("resto", nargs="*")
    for n in ("borrador", "autorizado", "todo", "caras", "grande"): A.add_argument("--" + n, action="store_true")
    A.add_argument("--solo"); A.add_argument("--emociones"); A.add_argument("--planos"); A.add_argument("--por", type=int, default=3); A.add_argument("--muestras", type=int); A.add_argument("--obreros", type=int); A.add_argument("--ejemplo", default="base"); A.add_argument("--en", choices=["aqui", "modal", "beam", "daytona"]); A.add_argument("--cuenta"); A.add_argument("--gpus", type=int); A.add_argument("--tarjeta", choices=["T4", "L4", "A10", "L40S"]); a = A.parse_args(); p = a.proyecto; o = a.orden
    en = a.en or prefs().get("en"); nube = lambda: modal_listo(a.cuenta, a.gpus, a.tarjeta) if en == "modal" else beam_listo(a.cuenta, a.gpus) if en == "beam" else daytona_listo(a.gpus) if en == "daytona" else None
    if o == "modal":
        C = cuentas()
        if p: p in C or sys.exit(f"No tengo la cuenta «{p}». Conectadas: {', '.join(C) or 'ninguna'}"); PREF.write_text(json.dumps({**prefs(), "cuenta": p, **({"gpus": a.gpus} if a.gpus else {}), **({"en": a.en} if a.en else {})}), encoding="utf-8")
        print(f"Cuentas de Modal conectadas: {', '.join(C) or 'ninguna'}\nPreferencias: {prefs() or 'ninguna; se dibuja en esta computadora'}"); return
    if o == "catalogo": C = catalogo(); print("\n".join(f"{k}: {', '.join(v)}" for k, v in C.items() if not p or p in k)); return
    if o == "biblioteca": biblioteca.indice(); return biblioteca.lista()
    if not p: sys.exit(__doc__)
    if o == "referencia": import referencia; return referencia.leer(p, a.resto[0] if a.resto else str(Path(p).with_name(Path(p).stem + "-referencia.jpg")))
    if o == "compara":
        import referencia; F = ficha(p, [a.resto[0]], grande=True, mu=a.muestras or 32); return referencia.compara(a.resto[1], [(k, F[f"{a.resto[0]}-{k}"]) for k in ("frente", "lado", "cara")], str(Path(p) / "pruebas" / "comparacion.jpg"))
    if o == "guarda":
        t, q, c = [*a.resto, None, None, None][:3]; t and q or sys.exit("Uso: guarda <proyecto> personaje <id> [nombre]   |   guarda <proyecto> lugar <escena> <nombre>"); validar(p, True) or sys.exit(2); n = biblioteca.guarda(p, t, q, c, historia(p), catalogo()["accesorios"])
        if t == "personaje" and not (historia(p)["personajes"][q]).get("animal"): from PIL import Image; F = ficha(p, [q], grande=True, mu=32); d = biblioteca.BIB / "fotos"; d.mkdir(exist_ok=True); Image.open(F[f"{q}-frente"]).convert("RGB").save(d / f"{n}.jpg", quality=90)
        return
    if o == "nuevo": return nuevo(p, a.ejemplo)
    if o == "validar": sys.exit(0 if validar(p) else 2)
    if o == "voces": import voces; validar(p, True) or sys.exit(2); voces.hacer(p, a.autorizado, a.borrador, a.solo.split(",") if a.solo else None, a.todo); return TM.hacer(p)
    if o == "tiempos": validar(p, True) or sys.exit(2); return TM.hacer(p)
    if o == "sonido": asegura(p); import sonido; return sonido.hacer(p)
    if o == "cuadros": return cuadros(p, a.planos.split(",") if a.planos else None, a.por, mu=a.muestras or 16)
    if o == "ficha": return ficha(p, a.resto[0].split(",") if a.resto else None, [json.loads(x) if x[:1] == "{" else x for x in a.emociones.split("|" if "{" in a.emociones else ",")] if a.emociones else a.caras, a.grande, a.muestras)
    if o == "imagenes": return imagenes(p, a.planos.split(",") if a.planos else None, a.muestras or 128)
    if o == "borrador": return video(p, a.muestras or 10, 0.36, 20, "borrador", Path(p) / "pruebas" / "borrador.mp4", a.obreros or a_la_vez(3), True, nube())
    if o == "final": return video(p, a.muestras or 40, 1, 14, "final", Path(p) / "final" / f"{nombre(historia(p))}.mp4", a.obreros or a_la_vez(2), nube=nube())
    if o == "revisar": sys.exit(0 if revisar(p, a.borrador) else 4)
    if o == "retrato": return retrato(p, *a.resto)
    if o == "graficos": import graficos; validar(p, True) or sys.exit(2); H = historia(p); T = asegura(p); return hoja_graficos(p, H, T, graficos.hacer(p, H, T, FPS, *medidas(H)))
    sys.exit(f"No conozco «{o}».\n{__doc__}")
if __name__ == "__main__": main()
