#!/usr/bin/env node
/* Renderiza un proyecto sin abrir ventanas (los cuadros van directo a ffmpeg). Lo normal es usar estudio.py; esto es el motor por debajo.
   Fotos:  node render.mjs foto  <proyecto> --t 1,4.5,8 --muestras 16 --escala 0.5 --salida carpeta/a
   Video:  node render.mjs video <proyecto> --muestras 60 --salida p.mp4 [--desde 0 --hasta 2.5]
   <proyecto> es la carpeta con historia.json, o un guion .js programado a mano (window.GUION). */
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import os from "node:os";
import { spawn, execSync } from "node:child_process"; import { fileURLToPath } from "node:url";
const RAIZ = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const [modo, guion, ...resto] = process.argv.slice(2);
const PROY = path.resolve(guion.endsWith(".js") ? path.dirname(guion) : guion), ES_JS = guion.endsWith(".js") ? path.basename(guion) : "";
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
function buscarChrome() {
  if (process.env.CHROME) return process.env.CHROME;
  const base = path.join(os.homedir(), ".cache/hyperframes/chrome/chrome-headless-shell");
  if (fs.existsSync(base)) { const c = fs.readdirSync(base).sort().reverse().map((d) => path.join(base, d, "chrome-headless-shell-mac-arm64/chrome-headless-shell")).find((p) => fs.existsSync(p)); if (c) return c; }
  return ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/snap/bin/chromium"].find((p) => fs.existsSync(p)) || "chromium";
}
const perfil = fs.mkdtempSync(path.join(os.tmpdir(), "estudio-"));
const ch = spawn(buscarChrome(), ["--headless", ...(process.platform !== "darwin" || process.env.ESTUDIO_CPU ? ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--no-sandbox"] : ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"]), "--remote-debugging-port=0", "--user-data-dir=" + perfil, "--no-first-run", "--disable-component-update", "--disable-background-networking", "--disk-cache-size=1", "--disable-gpu-shader-disk-cache", "--disable-gpu-watchdog", "--window-size=400,700", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const cerrar = (c) => { try { ch.kill("SIGKILL"); } catch {} srv.close(); setTimeout(() => { try { fs.rmSync(perfil, { recursive: true, force: true }); } catch {} process.exit(c); }, 250); };
process.on("SIGINT", () => cerrar(1));
const wsNav = await new Promise((ok, no) => { let s = ""; ch.stderr.on("data", (d) => { s += d; const m = s.match(/ws:\/\/[^\s]+/); if (m) ok(m[0]); }); setTimeout(() => no(new Error("Chrome no arrancó: " + s.slice(0, 400))), 20000); });
const hp = new URL(wsNav).host; const lista = await (await fetch(`http://${hp}/json`)).json();
const ws = new WebSocket(lista.find((x) => x.type === "page").webSocketDebuggerUrl); await new Promise((ok) => (ws.onopen = ok));
let id = 0; const esp = new Map(); let fallo = null;
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && esp.has(m.id)) { esp.get(m.id)(m); esp.delete(m.id); } else if (m.method === "Runtime.consoleAPICalled") { const t = m.params.args.map((a) => a.value ?? a.description ?? "").join(" "); if (!/deprecated with r150/.test(t)) console.log("  ·", t.slice(0, t.startsWith("CATALOGO") ? 1e6 : 1800)); } else if (m.method === "Runtime.exceptionThrown") { fallo = m.params.exceptionDetails; console.log("  ERROR", (fallo.exception?.description || fallo.text).slice(0, 900)); } };
const cdp = (method, params = {}) => new Promise((ok) => { const i = ++id; esp.set(i, ok); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async (expression) => { const m = await cdp("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }); if (m.result?.exceptionDetails) throw new Error(m.result.exceptionDetails.exception?.description || m.result.exceptionDetails.text); return m.result?.result?.value; };
await cdp("Runtime.enable"); await cdp("Network.enable"); await cdp("Network.setCacheDisabled", { cacheDisabled: true }); await cdp("Page.enable");
const FORMATO = { vertical: [1080, 1920], horizontal: [1920, 1080], cuadrado: [1080, 1080], "4:5": [1080, 1350] }; let F0 = FORMATO.vertical; try { F0 = FORMATO[JSON.parse(fs.readFileSync(path.join(PROY, "historia.json"), "utf8")).formato] || F0; } catch {}
const esc = num("escala", 1), W = Math.round(num("ancho", F0[0]) * esc / 2) * 2, H = Math.round(num("alto", F0[1]) * esc / 2) * 2;
try {
  await cdp("Page.navigate", { url: `http://127.0.0.1:${puerto}/pagina.html?guion=${encodeURIComponent(ES_JS)}&w=${W}&h=${H}` });
  for (let i = 0; i < 600; i++) { await new Promise((r) => setTimeout(r, 100)); if (await ev("!!window.LISTO")) break; if (fallo) throw new Error("falló la página"); }
  const info = await ev("JSON.stringify(EST.info())"); const I = JSON.parse(info); console.log("guion:", info);
  const N = num("muestras", modo === "foto" ? 16 : 48);
  if (modo === "foto") {
    const dir = path.resolve(op.salida || "pruebas/foto") + (String(op.salida || "").endsWith("/") ? "/" : ""); fs.mkdirSync(dir.endsWith("/") ? dir : path.dirname(dir), { recursive: true });
    const lista = op.escenas ? (op.escenas === true || op.escenas === "todas" ? I.planos.map((_, i) => i) : String(op.escenas).split(",").flatMap((x) => { const [a, b] = x.split("-").map(Number); return b === undefined ? [a] : Array.from({ length: b - a + 1 }, (_, i) => a + i); })).filter((i) => i < I.planos.length).map((i) => i + 0.5) : String(op.t ?? "0").split(",").map(Number);
    for (const t of lista) {
      const t0 = Date.now(); let n = "";
      alRecibir = async (u, b) => { n = op.escenas ? `${dir}${String(Math.floor(t) + 1).padStart(2, "0")} ${I.planos[Math.floor(t)]}.jpg` : `${dir}-${t.toFixed(3)}.jpg`; await new Promise((ok) => { const f = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-i", "-", "-q:v", "2", n]); f.on("close", ok); f.stdin.end(b); }); };
      await ev(`EST.cuadro(${t}, ${N}, true)`); console.log(n, ((Date.now() - t0) / 1000).toFixed(1) + "s");
    }
  } else {
    const fps = I.fps, d0 = num("desde", 0), d1 = num("hasta", I.dur), n0 = Math.round(d0 * fps), n1 = Math.round(d1 * fps), out = path.resolve(op.salida || "salida.mp4");
    const a = ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", String(fps), "-i", "-"]; if (op.audio) a.push("-i", path.resolve(op.audio), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k", "-shortest");
    a.push("-c:v", "libx264", "-preset", op.rapido ? "veryfast" : "slow", "-crf", String(num("crf", 15)), "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-movflags", "+faststart", out);
    const ff = spawn("ffmpeg", a, { stdio: ["pipe", "inherit", "inherit"] }); const fin = new Promise((ok) => ff.on("close", ok));
    alRecibir = async (u, b) => { if (!ff.stdin.write(b)) await new Promise((ok) => ff.stdin.once("drain", ok)); };
    const t0 = Date.now();
    for (let i = n0; i < n1; i++) { await ev(`EST.cuadro(${i / fps}, ${N}, true)`); if ((i - n0) % 24 === 23) { const s = (Date.now() - t0) / 1000, k = i - n0 + 1; console.log(`${k}/${n1 - n0} cuadros · ${(s / k).toFixed(2)} s/cuadro · faltan ${((s / k) * (n1 - n0 - k) / 60).toFixed(1)} min`); } }
    ff.stdin.end(); await fin; console.log("listo:", out, ((Date.now() - t0) / 60000).toFixed(1) + " min");
  }
  cerrar(0);
} catch (e) { console.error("FALLÓ:", String(e.message || e).slice(0, 1500)); cerrar(1); }
