#!/usr/bin/env node
/* Renderiza un proyecto sin abrir ventanas (los cuadros van directo a ffmpeg). Lo normal es usar estudio.py; esto es el motor por debajo.
   Fotos:  node render.mjs foto  <proyecto> --t 1,4.5,8 --muestras 16 --escala 0.5 --salida carpeta/a
   Video:  node render.mjs video <proyecto> --muestras 60 --salida p.mp4 [--desde 0 --hasta 2.5]
   <proyecto> es la carpeta con historia.json, o un guion .js programado a mano (window.GUION). */
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import os from "node:os";
import { spawn, execSync } from "node:child_process"; import { fileURLToPath } from "node:url";
const RAIZ = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const [modo, guion, ...resto] = process.argv.slice(2);
const WIN = process.platform === "win32", MAC = process.platform === "darwin";
const PROY = path.resolve(!guion ? "." : guion.endsWith(".js") ? path.dirname(guion) : guion), ES_JS = guion?.endsWith(".js") ? path.basename(guion) : "";
const op = {}; for (let i = 0; i < resto.length; i++) if (resto[i].startsWith("--")) { const k = resto[i].slice(2); op[k] = resto[i + 1] && !resto[i + 1].startsWith("--") ? resto[++i] : true; }
const num = (k, d) => (op[k] === undefined ? d : +op[k]);
const TIPOS = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp" };
let alRecibir = null;
const srv = http.createServer((q, r) => {
  if (q.method === "POST") { const b = []; q.on("data", (c) => b.push(c)); q.on("end", async () => { await alRecibir(new URL(q.url, "http://x"), Buffer.concat(b)); r.end("ok"); }); return; }
  const u = decodeURIComponent(new URL(q.url, "http://x").pathname), base = u.startsWith("/p/") ? PROY : RAIZ, f = path.join(base, u.startsWith("/p/") ? u.slice(3) : u); if (!f.startsWith(base) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; return r.end(); }
  r.setHeader("content-type", TIPOS[path.extname(f)] || "application/octet-stream"); r.setHeader("cache-control", "no-store"); fs.createReadStream(f).pipe(r);
});
await new Promise((ok) => srv.listen(0, "127.0.0.1", ok)); const puerto = srv.address().port;
// navegador: variable CHROME, los que bajan otras herramientas, o el instalado (Chrome, Edge, Chromium)
function buscarChrome() {
  if (process.env.CHROME) return process.env.CHROME; const h = os.homedir(), E = process.env, exe = WIN ? ".exe" : "", hay = (p) => fs.existsSync(p);
  const NOM = new Set(["chrome-headless-shell" + exe, "headless_shell" + exe, "chrome" + exe, "Google Chrome for Testing", "Chromium"]), busca = (d, n) => { if (n < 0 || !hay(d)) return null; const L = fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? 1 : -1)); for (const f of L) if (f.isFile() && NOM.has(f.name)) return path.join(d, f.name); for (const f of L) if (f.isDirectory()) { const r = busca(path.join(d, f.name), n - 1); if (r) return r; } return null; };
  for (const d of [path.join(h, ".cache/hyperframes/chrome/chrome-headless-shell"), path.join(h, ".cache/puppeteer/chrome-headless-shell")]) { const r = busca(d, 3); if (r) return r; }
  const I = WIN ? [E.ProgramFiles, E["ProgramFiles(x86)"], E.LOCALAPPDATA].filter(Boolean).flatMap((d) => [path.join(d, "Google/Chrome/Application/chrome.exe"), path.join(d, "Microsoft/Edge/Application/msedge.exe"), path.join(d, "Chromium/Application/chrome.exe")]) : MAC ? ["Google Chrome", "Microsoft Edge", "Chromium", "Brave Browser"].map((n) => `/Applications/${n}.app/Contents/MacOS/${n}`) : (E.PATH || "").split(":").concat("/usr/bin", "/snap/bin").flatMap((d) => ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"].map((n) => path.join(d, n)));
  return I.find(hay) || [path.join(h, ".cache/puppeteer/chrome"), E.PLAYWRIGHT_BROWSERS_PATH, path.join(h, ".cache/ms-playwright"), path.join(h, "Library/Caches/ms-playwright"), E.LOCALAPPDATA && path.join(E.LOCALAPPDATA, "ms-playwright")].filter(Boolean).map((d) => busca(d, 5)).find(Boolean) || null;
}
const nav = buscarChrome(); if (modo === "navegador") { if (nav) console.log(nav); srv.close(); process.exit(nav ? 0 : 1); } if (!nav) { console.log("ERROR No encontré Chrome, Edge ni Chromium. Instala uno o indica su ruta en la variable CHROME."); process.exit(1); }
// tarjeta gráfica primero; si no hay o falla, dibuja con el procesador
const SOFT = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"], NUBE = process.env.ESTUDIO_NUBE, MODOS = process.env.ESTUDIO_CPU === "1" || NUBE ? [SOFT] : MAC ? [["--use-angle=metal"], SOFT] : WIN ? [["--use-angle=d3d11"], SOFT] : [["--use-angle=gl-egl"], ["--use-angle=vulkan", "--enable-features=Vulkan"], SOFT];
let ch, perfil, ws, id = 0, fallo = null, CPU = false; const esp = new Map(), borra = (d) => { try { fs.rmSync(d, { recursive: true, force: true, maxRetries: 3 }); } catch {} };
const cerrar = (c) => { try { ch.kill("SIGKILL"); } catch {} srv.close(); setTimeout(() => { borra(perfil); process.exit(c); }, 250); }; process.on("SIGINT", () => cerrar(1));
const cdp = (method, params = {}) => new Promise((ok) => { const i = ++id; esp.set(i, ok); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async (expression) => { const m = await cdp("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }); if (m.result?.exceptionDetails) throw new Error(m.result.exceptionDetails.exception?.description || m.result.exceptionDetails.text); return m.result?.result?.value; };
const abrir = async (extra) => {
  perfil = fs.mkdtempSync(path.join(os.tmpdir(), "estudio-")); const p = (ch = spawn(nav, ["--headless", ...extra, "--enable-gpu", "--ignore-gpu-blocklist", ...(MAC || WIN ? [] : ["--no-sandbox", "--disable-dev-shm-usage"]), "--remote-debugging-port=0", "--user-data-dir=" + perfil, "--no-first-run", "--disable-component-update", "--disable-background-networking", "--disk-cache-size=1", "--disable-gpu-shader-disk-cache", "--disable-gpu-watchdog", "--window-size=400,700", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] }));
  const wsNav = await new Promise((ok, no) => { let s = ""; p.on("error", no); p.on("exit", () => no(new Error("el navegador se cerró: " + s.slice(-300)))); p.stderr.on("data", (d) => { s += d; const m = s.match(/ws:\/\/[^\s]+/); if (m) ok(m[0]); }); setTimeout(() => no(new Error("el navegador no arrancó: " + s.slice(-300))), 60000); });
  const hp = new URL(wsNav).host; let pg; for (let i = 0; i < 50 && !pg; i++) { pg = (await (await fetch(`http://${hp}/json`)).json()).find((x) => x.type === "page"); pg || (await new Promise((r) => setTimeout(r, 100))); } ws = new WebSocket(pg.webSocketDebuggerUrl); await new Promise((ok) => (ws.onopen = ok));
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && esp.has(m.id)) { esp.get(m.id)(m); esp.delete(m.id); } else if (m.method === "Runtime.consoleAPICalled") { const t = m.params.args.map((a) => a.value ?? a.description ?? "").join(" "); if (!/deprecated with r150/.test(t)) console.log("  ·", t.slice(0, t.startsWith("CATALOGO") ? 1e6 : 1800)); } else if (m.method === "Runtime.exceptionThrown") { fallo = m.params.exceptionDetails; console.log("  ERROR", (fallo.exception?.description || fallo.text).slice(0, 900)); } };
  const g = await ev(`(() => { const c = document.createElement("canvas").getContext("webgl2"); if (!c) return ""; const d = c.getExtension("WEBGL_debug_renderer_info"); return String(d ? c.getParameter(d.UNMASKED_RENDERER_WEBGL) : "webgl2") + (c.getExtension("EXT_color_buffer_float") ? "" : " SINFLOAT"); })()`); if (!g || g.includes("SINFLOAT")) throw new Error("sin WebGL 2 (" + (g || "nada") + ")"); return g; };
let tarjeta = ""; for (const m of MODOS) { try { tarjeta = await abrir(m); break; } catch (e) { try { ch.kill("SIGKILL"); } catch {} borra(perfil); if (m === MODOS[MODOS.length - 1]) { console.log("ERROR No pude dibujar en 3D: " + e.message); process.exit(1); } } } CPU = /swiftshader|llvmpipe|software|basic render/i.test(tarjeta); console.log("dibuja con:", tarjeta); if (CPU && process.env.EXIGE_GPU) { console.log("ERROR SIN GRÁFICA: esta máquina dibujaría con el procesador"); cerrar(5); await new Promise(() => {}); }      // en la nube: mejor parar que pagar horas
await cdp("Runtime.enable"); await cdp("Page.enable");
const FORMATO = { vertical: [1080, 1920], horizontal: [1920, 1080], cuadrado: [1080, 1080], "4:5": [1080, 1350] }; let F0 = FORMATO.vertical; try { F0 = FORMATO[JSON.parse(fs.readFileSync(path.join(PROY, "historia.json"), "utf8")).formato] || F0; } catch {}
const esc = num("escala", 1), W = Math.round(num("ancho", F0[0]) * esc / 2) * 2, H = Math.round(num("alto", F0[1]) * esc / 2) * 2;
try {
  await cdp("Page.navigate", { url: `http://127.0.0.1:${puerto}/pagina.html?guion=${encodeURIComponent(ES_JS)}&w=${W}&h=${H}${NUBE ? "&graba=1" : ""}` });
  for (let i = 0; i < (CPU ? 9000 : 1200); i++) { await new Promise((r) => setTimeout(r, 100)); if (await ev("!!window.LISTO")) break; if (fallo) throw new Error("falló la página"); }
  const info = await ev("JSON.stringify(EST.info())"); const I = JSON.parse(info); console.log("guion:", info);
  const N0 = num("muestras", modo === "foto" ? 16 : 48), N = CPU && !NUBE && process.env.ESTUDIO_CALIDAD !== "alta" ? Math.max(2, Math.round(N0 * 0.3)) : N0; // con el procesador, menos muestras por cuadro
  if (modo === "foto") {
    const dir = path.resolve(op.salida || "pruebas/foto") + (String(op.salida || "").endsWith("/") ? "/" : ""); fs.mkdirSync(dir.endsWith("/") ? dir : path.dirname(dir), { recursive: true });
    const lista = op.escenas ? (op.escenas === true || op.escenas === "todas" ? I.planos.map((_, i) => i) : String(op.escenas).split(",").flatMap((x) => { const [a, b] = x.split("-").map(Number); return b === undefined ? [a] : Array.from({ length: b - a + 1 }, (_, i) => a + i); })).filter((i) => i < I.planos.length).map((i) => i + 0.5) : String(op.t ?? "0").split(",").map(Number);
    for (const t of lista) {
      const t0 = Date.now(); let n = "";
      alRecibir = async (u, b) => { if (NUBE) { fs.writeFileSync(path.join(dir, `orden${lista.indexOf(t)}.bin`), b); return; } n = op.escenas ? `${dir}${String(Math.floor(t) + 1).padStart(2, "0")} ${I.planos[Math.floor(t)]}.jpg` : `${dir}-${t.toFixed(3)}.jpg`; await new Promise((ok) => { const f = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-i", "-", "-q:v", "2", n]); f.on("close", ok); f.stdin.end(b); }); };
      await ev(`EST.cuadro(${t}, ${N}, true)`); console.log(n, ((Date.now() - t0) / 1000).toFixed(1) + "s");
    }
  } else {
    const fps = I.fps, tramos = op.lista ? JSON.parse(fs.readFileSync(path.resolve(op.lista), "utf8")) : [{ desde: num("desde", 0), hasta: num("hasta", I.dur), salida: op.salida || "salida.mp4" }];      // --lista: varias tomas sin cerrar el navegador
    for (const [nt, tr] of tramos.entries()) {
    const n0 = Math.round(tr.desde * fps), n1 = Math.round(tr.hasta * fps), out = path.resolve(tr.salida);
    const a = ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", String(fps), "-i", "-"]; if (op.audio) a.push("-i", path.resolve(op.audio), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k", "-shortest");
    a.push("-c:v", "libx264", "-preset", op.rapido ? "veryfast" : "slow", "-crf", String(num("crf", 15)), "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-movflags", "+faststart", out);
    const ff = spawn(...(NUBE ? ["python3", [NUBE, JSON.stringify(a)]] : ["ffmpeg", a]), { stdio: ["pipe", "inherit", "inherit"] }); const fin = new Promise((ok) => ff.on("close", ok)); let acabo = false; ff.on("exit", (c) => { if (!acabo) { console.log("ERROR se cerró quien guarda el video (" + c + ")"); cerrar(1); } }); ff.stdin.on("error", () => {});      // NUBE: las órdenes de dibujo van al dibujante CUDA
    alRecibir = async (u, b) => { if (NUBE) { const h = Buffer.alloc(8); h.writeBigUInt64LE(BigInt(b.length)); ff.stdin.write(h); } if (!ff.stdin.write(b)) await new Promise((ok) => ff.stdin.once("drain", ok)); };
    const t0 = Date.now();
    for (let i = n0; i < n1; i++) { await ev(`EST.cuadro(${i / fps}, ${N}, true)`); if ((i - n0) % 24 === 23) { const s = (Date.now() - t0) / 1000, k = i - n0 + 1; console.log(`${k}/${n1 - n0} cuadros · ${(s / k).toFixed(2)} s/cuadro · faltan ${((s / k) * (n1 - n0 - k) / 60).toFixed(1)} min`); } }
    acabo = true; ff.stdin.end(); const cod = await fin; console.log("listo:", out, ((Date.now() - t0) / 60000).toFixed(1) + " min"); if (op.lista) console.log("TRAMO", cod ? "mal" : "bien", nt);
    }
  }
  cerrar(0);
} catch (e) { console.error("FALLÓ:", String(e.message || e).slice(0, 1500)); cerrar(1); }
