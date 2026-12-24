/* RBX — personajes y utilidades 3D estilo Roblox, hechos con Three.js (global THREE).
   Todo es determinista: nada de Math.random sin semilla; las poses son funciones del tiempo. */
(function () {
  const T = THREE;

  // ---------- utilidades ----------
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const smooth = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const easeOutBack = (t) => { t = clamp(t, 0, 1); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
  const easeInOut = (t) => { t = clamp(t, 0, 1); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };

  // Caja con esquinas redondeadas (conserva los grupos de BoxGeometry para materiales por cara)
  function roundedBox(w, h, d, r, seg) {
    seg = seg || 4;
    const g = new T.BoxGeometry(w, h, d, seg * 2, seg * 2, seg * 2);
    const p = g.attributes.position;
    const hw = w / 2 - r, hh = h / 2 - r, hd = d / 2 - r;
    const v = new T.Vector3(), inner = new T.Vector3();
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i);
      inner.set(clamp(v.x, -hw, hw), clamp(v.y, -hh, hh), clamp(v.z, -hd, hd));
      v.sub(inner);
      if (v.lengthSq() > 1e-12) v.normalize().multiplyScalar(r);
      v.add(inner);
      p.setXYZ(i, v.x, v.y, v.z);
    }
    g.computeVertexNormals();
    return g;
  }

  const texCache = {};
  function canvasTex(key, w, h, draw) {
    if (texCache[key]) return texCache[key];
    const c = document.createElement("canvas");
    c.width = w; c.height = h;
    const ctx = c.getContext("2d");
    draw(ctx, w, h);
    const t = new T.CanvasTexture(c);
    t.colorSpace = T.SRGBColorSpace;
    t.anisotropy = 8;
    texCache[key] = t;
    return t;
  }

  function rrect(ctx, x, y, w, h, r) { ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  // plástico Roblox: un poco de barniz para que brille como juguete
  function plastic(color, opts) {
    return new T.MeshPhysicalMaterial(Object.assign({ color: color, roughness: 0.5, metalness: 0.0, clearcoat: 0.35, clearcoatRoughness: 0.32 }, opts || {}));
  }
  function mat(color, opts) {
    return new T.MeshStandardMaterial(Object.assign({ color: color, roughness: 0.55, metalness: 0.0 }, opts || {}));
  }

  // ---------- caras ----------
  // Cada expresión se dibuja en un canvas transparente que va pegado al frente de la cabeza.
  const FACES = ["smile", "grin", "surprised", "sad", "angry", "blink", "neutral", "love", "shock", "smirk", "cry", "tired", "teary"];

  function drawEye(ctx, x, y, s, kind, girl) {
    ctx.save();
    if (kind === "blink" || kind === "tired") {
      ctx.strokeStyle = "#1b1420"; ctx.lineWidth = s * 0.28; ctx.lineCap = "round";
      ctx.beginPath();
      if (kind === "blink") ctx.arc(x, y - s * 0.2, s * 0.7, 0.15 * Math.PI, 0.85 * Math.PI);
      else { ctx.moveTo(x - s * 0.7, y); ctx.lineTo(x + s * 0.7, y); }
      ctx.stroke();
      ctx.restore();
      return;
    }
    if (kind === "love") {
      ctx.fillStyle = "#ff3b6b";
      ctx.beginPath();
      const k = s * 0.95;
      ctx.moveTo(x, y + k * 0.8);
      ctx.bezierCurveTo(x - k * 1.4, y - k * 0.2, x - k * 0.6, y - k * 1.2, x, y - k * 0.45);
      ctx.bezierCurveTo(x + k * 0.6, y - k * 1.2, x + k * 1.4, y - k * 0.2, x, y + k * 0.8);
      ctx.fill();
      ctx.restore();
      return;
    }
    const big = kind === "surprised" || kind === "shock";
    const rx = s * (big ? 0.62 : 0.5), ry = s * (big ? 0.78 : 0.72);
    ctx.fillStyle = "#1b1420";
    ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
    if (kind === "shock") {
      ctx.fillStyle = "#ffffff";
      ctx.beginPath(); ctx.ellipse(x, y, rx * 0.72, ry * 0.75, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#1b1420";
      ctx.beginPath(); ctx.arc(x, y, rx * 0.22, 0, Math.PI * 2); ctx.fill();
    } else if (kind === "teary") {
      // ojos llorosos: agua acumulada abajo y brillos grandes
      ctx.save(); ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); ctx.clip();
      const g = ctx.createLinearGradient(0, y + ry * 0.1, 0, y + ry); g.addColorStop(0, "rgba(120,190,255,0)"); g.addColorStop(1, "rgba(150,210,255,0.75)");
      ctx.fillStyle = g; ctx.fillRect(x - rx, y - ry, rx * 2, ry * 2); ctx.restore();
      ctx.fillStyle = "#ffffff";
      ctx.beginPath(); ctx.arc(x - rx * 0.26, y - ry * 0.34, rx * 0.4, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(x + rx * 0.3, y + ry * 0.22, rx * 0.2, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(x - rx * 0.05, y + ry * 0.55, rx * 0.12, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = "rgba(170,225,255,0.95)"; ctx.lineWidth = s * 0.12; ctx.lineCap = "round";
      ctx.beginPath(); ctx.ellipse(x, y + ry * 0.1, rx * 1.12, ry * 1.02, 0, 0.2 * Math.PI, 0.8 * Math.PI); ctx.stroke();
    } else {
      ctx.fillStyle = "#ffffff";
      ctx.beginPath(); ctx.arc(x - rx * 0.28, y - ry * 0.35, rx * 0.34, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(x + rx * 0.25, y + ry * 0.3, rx * 0.14, 0, Math.PI * 2); ctx.fill();
    }
    if (girl) {
      ctx.strokeStyle = "#1b1420"; ctx.lineWidth = s * 0.16; ctx.lineCap = "round";
      const side = x < 128 ? -1 : 1;
      ctx.beginPath();
      ctx.moveTo(x + side * rx * 0.6, y - ry * 0.75);
      ctx.lineTo(x + side * rx * 1.15, y - ry * 1.15);
      ctx.stroke();
    }
    ctx.restore();
  }

  // mouth: 0 = boca de la expresión; 1 pequeña, 2 "e/i", 3 "a", 4 "o/u", 5 cerrada (m/b/p). blink: ojos cerrados.
  function drawFace(kind, girl, mouth, blink) {
    mouth = mouth || 0; blink = !!blink;
    return canvasTex("face-" + kind + (girl ? "-g" : "-b") + "-m" + mouth + (blink ? "-c" : ""), 1400, 1024, (ctx, w, h) => {
      ctx.clearRect(0, 0, w, h);
      ctx.scale(4, 4);
      ctx.translate(47, 0);
      const ex = 70, ey = 118, s = 40;
      let eyeKind = kind === "grin" || kind === "smirk" ? "smile" : kind;
      eyeKind = eyeKind === "angry" || eyeKind === "sad" || eyeKind === "cry" ? "smile" : eyeKind;
      if (blink && eyeKind !== "love") eyeKind = "tired";
      drawEye(ctx, 128 - ex / 1.15, ey, s, eyeKind, girl);
      drawEye(ctx, 128 + ex / 1.15, ey, s, eyeKind, girl);
      // cejas
      ctx.strokeStyle = "#1b1420"; ctx.lineCap = "round"; ctx.lineWidth = 9;
      const brow = (x, dir, tilt) => {
        ctx.beginPath();
        ctx.moveTo(x - 24, ey - 62 + tilt * dir);
        ctx.lineTo(x + 24, ey - 62 - tilt * dir);
        ctx.stroke();
      };
      if (kind === "angry") { brow(128 - 68, -1, 10); brow(128 + 68, 1, 10); }
      else if (kind === "sad" || kind === "cry" || kind === "tired" || kind === "teary") { brow(128 - 68, -1, -11); brow(128 + 68, 1, -11); }
      else if (kind === "surprised" || kind === "shock") { ctx.lineWidth = 8; brow(128 - 68, -1, 0); brow(128 + 68, 1, 0); }
      // rubor
      ctx.fillStyle = girl ? "rgba(255,110,140,0.45)" : "rgba(255,120,120,0.28)";
      ctx.beginPath(); ctx.ellipse(128 - 92, 170, 24, 13, 0, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(128 + 92, 170, 24, 13, 0, 0, Math.PI * 2); ctx.fill();
      // lágrimas
      if (kind === "cry") {
        ctx.fillStyle = "rgba(110,190,255,0.95)";
        [128 - 68, 128 + 68].forEach((x) => {
          ctx.beginPath(); ctx.moveTo(x, 140); ctx.quadraticCurveTo(x - 12, 175, x, 190); ctx.quadraticCurveTo(x + 12, 175, x, 140); ctx.fill();
        });
      }
      // boca
      ctx.strokeStyle = "#1b1420"; ctx.fillStyle = "#3a1622"; ctx.lineWidth = 9; ctx.lineCap = "round";
      const my = 192;
      ctx.beginPath();
      if (mouth > 0) {
        const sad = kind === "sad" || kind === "cry" || kind === "tired" || kind === "teary";
        const yy = my + (sad ? 6 : 0);
        if (mouth >= 10) { const f = (mouth % 10) / 4, G = mouth < 20 ? 1.18 : mouth < 30 ? 1.12 : 1.34, sx = (0.74 + 0.26 * f) * G, sy = (0.3 + 0.7 * f) * G * (mouth >= 20 && mouth < 30 ? 1.25 : 1); ctx.translate(128, yy); ctx.scale(sx, sy); ctx.translate(-128, -yy); mouth = [0, 3, 2, 4][(mouth / 10) | 0]; }
        if (mouth === 1) { ctx.ellipse(128, yy, 15, 9, 0, 0, Math.PI * 2); ctx.fill(); }
        else if (mouth === 2) { rrect(ctx, 104, yy - 9, 48, 18, 9); ctx.fill(); ctx.fillStyle = "#ffffff"; ctx.fillRect(110, yy - 9, 36, 6); }
        else if (mouth === 3) { ctx.ellipse(128, yy + 2, 21, 19, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = "#ff7d93"; ctx.beginPath(); ctx.ellipse(128, yy + 13, 12, 6, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = "#ffffff"; ctx.fillRect(113, yy - 16, 30, 6); }
        else if (mouth === 4) { ctx.ellipse(128, yy + 2, 11, 15, 0, 0, Math.PI * 2); ctx.fill(); }
        else { ctx.moveTo(110, yy); ctx.lineTo(146, yy); ctx.stroke(); }
      } else
      switch (kind) {
        case "smile": case "love": case "blink":
          ctx.lineWidth = 11; ctx.arc(128, my - 30, 38, 0.2 * Math.PI, 0.8 * Math.PI); ctx.stroke(); break;
        case "grin":
          ctx.moveTo(92, my - 8); ctx.quadraticCurveTo(128, my + 48, 164, my - 8); ctx.closePath(); ctx.fill();
          ctx.fillStyle = "#ffffff"; ctx.fillRect(100, my - 8, 56, 9);
          ctx.fillStyle = "#ff7d93"; ctx.beginPath(); ctx.ellipse(128, my + 18, 16, 8, 0, 0, Math.PI * 2); ctx.fill();
          break;
        case "surprised":
          ctx.ellipse(128, my + 2, 13, 17, 0, 0, Math.PI * 2); ctx.fill(); break;
        case "shock":
          ctx.ellipse(128, my + 6, 22, 28, 0, 0, Math.PI * 2); ctx.fill(); break;
        case "sad": case "cry": case "tired": case "teary":
          ctx.arc(128, my + 26, 26, 1.2 * Math.PI, 1.8 * Math.PI); ctx.stroke(); break;
        case "angry":
          ctx.moveTo(100, my + 4); ctx.lineTo(156, my - 2); ctx.stroke(); break;
        case "smirk":
          ctx.moveTo(104, my); ctx.quadraticCurveTo(140, my + 10, 160, my - 14); ctx.stroke(); break;
        default:
          ctx.moveTo(108, my); ctx.lineTo(148, my); ctx.stroke();
      }
      if (girl && kind !== "shock" && kind !== "surprised" && kind !== "grin") {
        // labios suaves
        ctx.globalCompositeOperation = "source-atop";
        ctx.strokeStyle = "rgba(230,60,100,0.6)";
      }
    });
  }

  // ---------- ropa ----------
  function hoodieFront() {
    return canvasTex("hoodie-front", 1024, 1024, (ctx, w, h) => { ctx.scale(4, 4); w = h = 256;
      ctx.fillStyle = "#8b8f9c"; ctx.fillRect(0, 0, w, h);
      // sombra del cuello
      ctx.fillStyle = "#6f7380"; ctx.beginPath(); ctx.ellipse(128, 0, 70, 38, 0, 0, Math.PI); ctx.fill();
      // cordones
      ctx.strokeStyle = "#f2f2f2"; ctx.lineWidth = 6; ctx.lineCap = "round";
      ctx.beginPath(); ctx.moveTo(108, 30); ctx.lineTo(104, 92); ctx.moveTo(148, 30); ctx.lineTo(152, 92); ctx.stroke();
      // bolsillo canguro
      ctx.fillStyle = "#7a7e8b";
      ctx.beginPath(); ctx.moveTo(52, 256); ctx.lineTo(70, 160); ctx.lineTo(186, 160); ctx.lineTo(204, 256); ctx.fill();
      ctx.strokeStyle = "#5f6370"; ctx.lineWidth = 4; ctx.stroke();
      // logo: rayo pequeño
      ctx.fillStyle = "#ffd23f";
      ctx.beginPath(); ctx.moveTo(132, 104); ctx.lineTo(116, 132); ctx.lineTo(130, 132); ctx.lineTo(122, 152); ctx.lineTo(142, 122); ctx.lineTo(128, 122); ctx.closePath(); ctx.fill();
    });
  }
  function jacketFront() {
    return canvasTex("jacket-front", 1024, 1024, (ctx, w, h) => { ctx.scale(4, 4); w = h = 256;
      ctx.fillStyle = "#f7f3ee"; ctx.fillRect(0, 0, w, h); // camiseta blanca
      // estrella en la camiseta
      ctx.fillStyle = "#ff5aa5";
      ctx.save(); ctx.translate(128, 120); ctx.beginPath();
      for (let i = 0; i < 10; i++) { const r = i % 2 ? 11 : 26; const a = -Math.PI / 2 + (i * Math.PI) / 5; ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r); }
      ctx.closePath(); ctx.fill(); ctx.restore();
      // chaqueta de mezclilla abierta
      ctx.fillStyle = "#4f78b8";
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(78, 0); ctx.lineTo(88, 256); ctx.lineTo(0, 256); ctx.fill();
      ctx.beginPath(); ctx.moveTo(256, 0); ctx.lineTo(178, 0); ctx.lineTo(168, 256); ctx.lineTo(256, 256); ctx.fill();
      ctx.strokeStyle = "#f2c14e"; ctx.lineWidth = 3; ctx.setLineDash([7, 6]);
      ctx.beginPath(); ctx.moveTo(74, 6); ctx.lineTo(84, 250); ctx.moveTo(182, 6); ctx.lineTo(172, 250); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = "#3f6299"; ctx.fillRect(18, 70, 46, 34); ctx.fillRect(192, 70, 46, 34);
      ctx.fillStyle = "#d8dee9"; ctx.beginPath(); ctx.arc(41, 87, 4, 0, 7); ctx.arc(215, 87, 4, 0, 7); ctx.fill();
    });
  }
  function teeFront(color, seed) {
    return canvasTex("tee-" + color + "-" + seed, 1024, 1024, (ctx, w, h) => { ctx.scale(4, 4); w = h = 256;
      ctx.fillStyle = color; ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = "rgba(0,0,0,0.12)"; ctx.beginPath(); ctx.ellipse(128, 0, 56, 26, 0, 0, Math.PI); ctx.fill();
      const r = mulberry32(seed + 3); const k = Math.floor(r() * 3);
      ctx.fillStyle = "rgba(255,255,255,0.85)";
      if (k === 0) { ctx.beginPath(); ctx.arc(128, 120, 34, 0, Math.PI * 2); ctx.fill(); }
      else if (k === 1) { ctx.fillRect(70, 100, 116, 18); ctx.fillRect(70, 130, 80, 14); }
      else { ctx.beginPath(); ctx.moveTo(128, 82); ctx.lineTo(166, 150); ctx.lineTo(90, 150); ctx.closePath(); ctx.fill(); }
    });
  }
  function plainTex(key, base, stripe) {
    return canvasTex(key, 64, 64, (ctx, w, h) => {
      ctx.fillStyle = base; ctx.fillRect(0, 0, w, h);
      if (stripe) { ctx.fillStyle = stripe; ctx.fillRect(0, h - 10, w, 10); }
    });
  }

  // ---------- personaje (proporciones R6: torso 2x2x1, brazos y piernas 1x2x1) ----------
  const SKINS = { boy: "#f7d2ae", girl: "#f5cba6" };

  // Cabeza clásica: cilindro con bordes redondeados (perfil torneado)
  function robloxHeadGeo(r, h, e) {
    const pts = [];
    const half = h / 2;
    pts.push(new T.Vector2(0, -half));
    for (let i = 0; i <= 18; i++) { const a = -Math.PI / 2 + (i / 18) * (Math.PI / 2); pts.push(new T.Vector2(r - e + Math.cos(a) * e, -half + e + Math.sin(a) * e)); }
    for (let i = 0; i <= 18; i++) { const a = (i / 18) * (Math.PI / 2); pts.push(new T.Vector2(r - e + Math.cos(a) * e, half - e + Math.sin(a) * e)); }
    pts.push(new T.Vector2(0, half));
    const g = new T.LatheGeometry(pts, 96);
    g.computeVertexNormals();
    return g;
  }

  // ---------- pelo ----------
  // Cabeza: radio 0.70, alto 1.32, borde redondeado 0.30. Coordenadas relativas al centro de la cabeza (cy).
  const HEAD = { r: 0.7, top: 0.66, e: 0.3, flat: 0.36 };
  // Recorre el perfil de la cabeza: d=0 en la coronilla, sube por la cúpula y baja por el lateral.
  function headPt(cy, d, phi, off) {
    const L1 = HEAD.r - HEAD.e, re = HEAD.e + off, L2 = (Math.PI / 2) * re;
    let rad, y, nr, ny;
    if (d <= L1) { rad = d; y = HEAD.top + off; nr = 0; ny = 1; }
    else if (d <= L1 + L2) { const a = (d - L1) / re; rad = L1 + re * Math.sin(a); y = HEAD.flat + re * Math.cos(a); nr = Math.sin(a); ny = Math.cos(a); }
    else { rad = HEAD.r + off; y = HEAD.flat - (d - L1 - L2); nr = 1; ny = 0; }
    const sx = Math.sin(phi), cz = Math.cos(phi);
    return { p: new T.Vector3(rad * sx, cy + y, rad * cz), n: new T.Vector3(nr * sx, ny, nr * cz).normalize() };
  }
  function dForY(y, off) { // distancia por el perfil hasta llegar a la altura y (y < flat)
    const L1 = HEAD.r - HEAD.e, L2 = (Math.PI / 2) * (HEAD.e + off);
    return L1 + L2 + (HEAD.flat - y);
  }

  // Cinta de pelo: sección superelíptica que se apoya plana sobre la cabeza, con ondas de "tocino".
  function ribbonGeo(P, N, o) {
    const R = 16, n = P.length;
    const pos = [], uv = [], idx = [];
    const T0 = new T.Vector3(), Nn = new T.Vector3(), B = new T.Vector3(), v = new T.Vector3();
    const ring = [];
    for (let j = 0; j < R; j++) {
      const a = (j / R) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a);
      ring.push([Math.sign(c) * Math.pow(Math.abs(c), 0.45), Math.sign(s) * Math.pow(Math.abs(s), 0.45)]);
    }
    for (let i = 0; i < n; i++) {
      const s = i / (n - 1);
      const a = P[Math.max(0, i - 1)], b = P[Math.min(n - 1, i + 1)];
      T0.subVectors(b, a).normalize();
      Nn.copy(N[i]).addScaledVector(T0, -N[i].dot(T0)).normalize();
      B.crossVectors(T0, Nn).normalize();
      const wave = 0.5 + 0.5 * Math.sin(s * o.freq * Math.PI * 2 + o.phase);
      const lift = o.ripple * wave;
      const taper = 1 - o.taper * Math.pow(s, 2.2);
      const startRound = Math.min(1, 0.55 + s * 6);
      const hw = (o.width / 2) * taper * startRound * (1 + 0.1 * Math.sin(s * o.freq * Math.PI * 2 + o.phase + 1.3));
      const ht = (o.thick / 2) * Math.max(0.4, taper);
      for (let j = 0; j < R; j++) {
        v.copy(P[i]).addScaledVector(Nn, lift + ring[j][1] * ht + ht * 0.6).addScaledVector(B, ring[j][0] * hw);
        pos.push(v.x, v.y, v.z); uv.push(j / R, s);
      }
    }
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < R; j++) {
      const a = i * R + j, b = i * R + ((j + 1) % R), c = (i + 1) * R + j, d = (i + 1) * R + ((j + 1) % R);
      idx.push(a, c, b, b, c, d);
    }
    // tapas
    const cap = (i, flip) => {
      const ci = pos.length / 3; const c = new T.Vector3();
      for (let j = 0; j < R; j++) c.add(new T.Vector3(pos[(i * R + j) * 3], pos[(i * R + j) * 3 + 1], pos[(i * R + j) * 3 + 2]));
      c.divideScalar(R); pos.push(c.x, c.y, c.z); uv.push(0.5, i ? 1 : 0);
      for (let j = 0; j < R; j++) { const a = i * R + j, b = i * R + ((j + 1) % R); if (flip) idx.push(ci, b, a); else idx.push(ci, a, b); }
    };
    cap(0, false); cap(n - 1, true);
    const g = new T.BufferGeometry();
    g.setAttribute("position", new T.Float32BufferAttribute(pos, 3));
    g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  }

  function hairMats(hex) {
    const base = new T.Color(hex);
    const tex = canvasTex("hairstripe", 256, 8, (ctx, w, h) => {
      // franjas a lo largo del mechón (varían con u, alrededor de la sección)
      for (let x = 0; x < w; x++) {
        const k = 0.86 + 0.14 * Math.sin((x / w) * Math.PI * 6) + 0.06 * Math.sin((x / w) * Math.PI * 22);
        const g = Math.round(255 * Math.min(1, k));
        ctx.fillStyle = "rgb(" + g + "," + g + "," + g + ")"; ctx.fillRect(x, 0, 1, h);
      }
    });
    const light = new T.MeshPhysicalMaterial({ color: base.clone(), map: tex, roughness: 0.4, clearcoat: 0.45, clearcoatRoughness: 0.3 });
    const dark = new T.MeshPhysicalMaterial({ color: base.clone().multiplyScalar(0.72), map: tex, roughness: 0.48, clearcoat: 0.3, clearcoatRoughness: 0.35 });
    const capM = new T.MeshStandardMaterial({ color: base.clone().multiplyScalar(0.62), roughness: 0.6 });
    return [light, dark, capM];
  }

  function capGeo(off, yLow) {
    const pts = [];
    const r = HEAD.r + off, e = HEAD.e + off;
    pts.push(new T.Vector2(r, yLow));
    pts.push(new T.Vector2(r, HEAD.flat));
    for (let i = 1; i <= 8; i++) { const a = (i / 8) * (Math.PI / 2); pts.push(new T.Vector2(HEAD.r - HEAD.e + Math.cos(a) * e, HEAD.flat + Math.sin(a) * e)); }
    pts.push(new T.Vector2(0, HEAD.top + off));
    return new T.LatheGeometry(pts, arguments[3] || 48, arguments[2] != null ? arguments[2] : 0, arguments[4] != null ? arguments[4] : Math.PI * 2);
  }

  function addStrand(group, cy, mat, s) {
    // s: {phi, dEnd, off, width, thick, sweep, swirl, ripple, freq, hang, hangLen, frame}
    const P = [], N = [];
    const steps = 44;
    for (let k = 0; k <= steps; k++) {
      const t = k / steps;
      const d = 0.02 + (s.dEnd - 0.02) * t;
      const phi = s.phi + (s.sweep || 0) * Math.pow(t, 1.4) + (s.swirl || 0) * Math.pow(1 - t, 2);
      const h = headPt(cy, d, phi, s.off);
      P.push(h.p); N.push(h.n);
    }
    if (s.hang) {
      const last = P[P.length - 1].clone();
      const out = new T.Vector3(last.x, 0, last.z).normalize();
      const backZ = Math.min(last.z, -0.64 - (s.backExtra || 0));
      const n = 26;
      for (let k = 1; k <= n; k++) {
        const t = k / n;
        const p = new T.Vector3(
          lerp(last.x, last.x * 0.86, t) + Math.sin(t * 5 + s.phi * 3) * 0.04,
          last.y - s.hangLen * t,
          lerp(last.z, backZ, Math.min(1, t * 2.5)),
        );
        P.push(p); N.push(new T.Vector3(p.x, 0, p.z).normalize().lerp(out, 0.3).normalize());
      }
    }
    const g = ribbonGeo(P, N, { width: s.width, thick: s.thick, ripple: s.ripple, freq: s.freq, phase: s.phase || 0, taper: s.taper != null ? s.taper : 0.35 });
    const m = new T.Mesh(g, mat); m.castShadow = true; m.receiveShadow = true;
    group.add(m);
    return m;
  }

  function buildHair(group, cy, opt, style) {
    const mats = hairMats(opt.hair);
    const [light, dark, capM] = mats;
    const mats2 = hairMats(opt.hair);
    const rnd = mulberry32((style.length * 31 + (opt.seed || 0)) | 0);
    const addCap = (yLow, backLow) => {
      const cap = new T.Mesh(capGeo(0.025, yLow), capM); cap.position.y = cy; group.add(cap);
      if (backLow != null) {
        const bk = new T.Mesh(new T.CylinderGeometry(HEAD.r + 0.025, HEAD.r + 0.025, HEAD.flat - backLow, 40, 1, true, Math.PI / 2 + 0.15, Math.PI - 0.3), capM);
        bk.position.y = cy + (HEAD.flat + backLow) / 2; bk.material.side = T.DoubleSide; group.add(bk);
      }
    };
    if (style === "bacon") {
      addCap(0.28, -0.4);
      const NS = 11;
      for (let layer = 0; layer < 2; layer++) for (let i = 0; i < NS; i++) {
        const phi = ((i + layer * 0.5) / NS) * Math.PI * 2 + (rnd() - 0.5) * 0.15;
        const f = Math.cos(phi);
        const yEnd = f > 0.62 ? 0.3 : f > -0.25 ? -0.02 - rnd() * 0.08 : -0.42 - rnd() * 0.08;
        addStrand(group, cy, layer ? light : dark, {
          phi, dEnd: dForY(yEnd, 0.05), off: layer ? 0.085 : 0.04, width: 0.52 + rnd() * 0.08, thick: 0.1,
          sweep: f > 0.5 ? 0.55 : 0.2, swirl: 0.4, ripple: 0.05 + rnd() * 0.03, freq: 2.2 + rnd() * 0.8, phase: rnd() * 6.28, taper: 0.45,
        });
      }
      // mechones esponjados arriba
      for (let i = 0; i < 4; i++) addStrand(group, cy, light, { phi: -0.6 + i * 0.55, dEnd: 0.75, off: 0.15, width: 0.46, thick: 0.12, sweep: 0.5, swirl: 0, ripple: 0.08, freq: 1.6, phase: i, taper: 0.5 });
    } else if (style === "long") {
      // dos mitades (para pelo de dos colores): lado x>0 usa mats, lado x<0 usa mats2
      { const c1 = new T.Mesh(capGeo(0.025, 0.28, 0, 24, Math.PI), capM); c1.position.y = cy; group.add(c1); const c2 = new T.Mesh(capGeo(0.025, 0.28, Math.PI, 24, Math.PI), mats2[2]); c2.position.y = cy; group.add(c2);
        const bk1 = new T.Mesh(new T.CylinderGeometry(HEAD.r + 0.025, HEAD.r + 0.025, HEAD.flat + 0.5, 40, 1, true, Math.PI / 2 + 0.15, Math.PI / 2 - 0.15), capM); bk1.position.y = cy + (HEAD.flat - 0.5) / 2; bk1.material.side = T.DoubleSide; group.add(bk1);
        const bk2 = new T.Mesh(new T.CylinderGeometry(HEAD.r + 0.025, HEAD.r + 0.025, HEAD.flat + 0.5, 40, 1, true, Math.PI, Math.PI / 2 - 0.15), mats2[2]); bk2.position.y = cy + (HEAD.flat - 0.5) / 2; mats2[2].side = T.DoubleSide; group.add(bk2); }
      // panel trasero para que no se vean huecos
      const sheet = new T.Mesh(new T.CylinderGeometry(0.76, 0.7, 1.45, 32, 1, true, Math.PI * 0.76, Math.PI * 0.24), dark);
      sheet.position.y = cy - 1.0; sheet.material.side = T.DoubleSide; group.add(sheet);
      const sheet2 = new T.Mesh(new T.CylinderGeometry(0.76, 0.7, 1.45, 32, 1, true, Math.PI, Math.PI * 0.24), mats2[1]);
      sheet2.position.y = cy - 1.0; mats2[1].side = T.DoubleSide; group.add(sheet2);
      const NS = 13;
      for (let layer = 0; layer < 2; layer++) for (let i = 0; i < NS; i++) {
        const phi = ((i + layer * 0.5) / NS) * Math.PI * 2 + (rnd() - 0.5) * 0.1;
        const f = Math.cos(phi);
        const st = { phi, off: layer ? 0.08 : 0.04, width: 0.5 + rnd() * 0.06, thick: 0.09, swirl: 0.25, ripple: 0.035, freq: 1.6 + rnd() * 0.5, phase: rnd() * 6.28, taper: 0.3 };
        if (f > 0.55) { st.dEnd = dForY(0.31, 0.05); st.sweep = -0.6; st.taper = 0.5; }
        else if (f > 0.02) { st.dEnd = dForY(-0.62 - rnd() * 0.1, 0.05); st.sweep = 0; }
        else { st.dEnd = dForY(-0.3, 0.05); st.hang = true; st.hangLen = 1.25 + rnd() * 0.25; st.backExtra = (1 - Math.abs(Math.sin(phi))) * 0.08; }
        const side2 = Math.sin(phi) < 0;
        addStrand(group, cy, side2 ? (layer ? mats2[0] : mats2[1]) : (layer ? light : dark), st);
      }
    } else if (style === "short") {
      addCap(0.3, -0.25);
      for (let i = 0; i < 9; i++) { const phi = (i / 9) * Math.PI * 2; const f = Math.cos(phi); addStrand(group, cy, i % 2 ? light : dark, { phi, dEnd: dForY(f > 0.6 ? 0.36 : 0.05, 0.05), off: 0.05, width: 0.5, thick: 0.08, swirl: 0.3, sweep: 0.2, ripple: 0.02, freq: 1.5, phase: i, taper: 0.4 }); }
    } else if (style === "bun") {
      addCap(0.3, -0.35);
      for (let i = 0; i < 10; i++) { const phi = (i / 10) * Math.PI * 2; addStrand(group, cy, i % 2 ? light : dark, { phi, dEnd: dForY(Math.cos(phi) > 0.6 ? 0.34 : -0.2, 0.04), off: 0.04, width: 0.5, thick: 0.08, swirl: 0, sweep: -0.3, ripple: 0.015, freq: 1, phase: i, taper: 0.3 }); }
      const bun = new T.Mesh(new T.SphereGeometry(0.36, 24, 16), light); bun.position.set(0, cy + 0.82, -0.3); bun.castShadow = true; group.add(bun);
    } else if (style === "cap") { // gorra
      const hat = new T.Mesh(capGeo(0.05, 0.22), mat(opt.hatColor || "#e63946", { roughness: 0.5 })); hat.position.y = cy; group.add(hat);
      const brim = new T.Mesh(roundedBox(1.0, 0.07, 0.75, 0.03, 2), mat(opt.hatColor || "#e63946", { roughness: 0.5 })); brim.position.set(0, cy + 0.36, 0.95); brim.rotation.x = 0.12; group.add(brim);
      const back = new T.Mesh(new T.CylinderGeometry(HEAD.r + 0.03, HEAD.r + 0.03, 0.45, 32, 1, true, Math.PI * 0.6, Math.PI * 0.8), capM); back.position.y = cy + 0.05; back.material.side = T.DoubleSide; group.add(back);
    }
    else if (RBX.PELOS?.[style]) RBX.PELOS[style]({ group, cy, opt, light, dark, capM, rnd, i: 0, cap: addCap, piel: opt.skin || SKINS[opt.type] || "#e8b48a", liga: typeof opt.clip === "string" ? opt.clip : "#ffd23f" }); else console.log("AVISO no existe el peinado " + style);
    RBX.pintaPelo?.(group, cy, opt.hair, opt.hair2);
    return { mats, mats2 };
  }

  function makeCharacter(opt) {
    opt = Object.assign({ type: "boy", hair: null, skin: null, skates: false, headphones: true, scale: 1, outfit: null, shirt: null, pants: null, shoes: null }, opt || {});
    const girl = opt.type === "girl";
    if (!opt.hair) opt.hair = girl ? "#ff6fb5" : "#8a5130";
    const skin = opt.skin || SKINS[opt.type];
    const root = new T.Group();
    const body = new T.Group(); // caderas (pelvis) a y=2
    root.add(body);

    const skinMat = plastic(skin, { roughness: 0.46, clearcoat: 0.25 });
    const outfit = opt.outfit || (girl ? "jacket" : "hoodie");
    const shirtSide = plastic(opt.shirt || (outfit === "jacket" ? "#4f78b8" : "#8b8f9c"), { roughness: 0.62, clearcoat: 0.15 });
    const pants = plastic(opt.pants || (girl ? "#2b2d42" : "#2f3e5c"), { roughness: 0.6, clearcoat: 0.15 });
    const shoe = plastic(opt.shoes || (girl ? "#ffffff" : "#1f1f24"), { roughness: 0.4, clearcoat: 0.5 });

    // pelvis visible (cinturón) + pecho articulado en la cintura
    const pelvis = new T.Mesh(roundedBox(2, 0.42, 1, 0.07, 5), pants); pelvis.position.y = 0.06; body.add(pelvis);
    const chest = new T.Group(); chest.position.y = 0.15; body.add(chest);
    const frontMat = new T.MeshPhysicalMaterial({ map: outfit === "jacket" ? jacketFront() : outfit === "hoodie" ? hoodieFront() : teeFront(opt.shirt || "#e76f51", opt.seed || 0), roughness: 0.62, clearcoat: 0.15, clearcoatRoughness: 0.35 });
    const torso = new T.Mesh(roundedBox(2, 1.86, 1, 0.08, 5), [shirtSide, shirtSide, shirtSide, shirtSide, frontMat, shirtSide]);
    torso.position.y = 0.92; chest.add(torso);

    // cuello + cabeza
    const neck = new T.Group(); neck.position.y = 1.85; chest.add(neck);
    const HR = 0.7, CY = 0.68;
    const head = new T.Mesh(robloxHeadGeo(HR, 1.32, 0.3), skinMat);
    head.position.y = CY; neck.add(head);
    const faceMat = new T.MeshStandardMaterial({ map: drawFace("smile", girl), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, roughness: 1, envMapIntensity: 0.25, emissive: "#ffffff", emissiveMap: drawFace("smile", girl), emissiveIntensity: 0.12 });
    const FL = 1.95;
    const face = new T.Mesh(new T.CylinderGeometry(HR + 0.004, HR + 0.004, 1.0, 32, 1, true, -FL / 2, FL), faceMat);
    face.position.y = CY - 0.02; neck.add(face);
    const hair = new T.Group(); neck.add(hair);
    const hairInfo = buildHair(hair, CY, opt, opt.hairStyle || (girl ? "long" : "bacon"));
    if (girl && opt.clip !== false && !(RBX.PELOS?.[opt.hairStyle] && !opt.clip)) {
      const clip = new T.Mesh(roundedBox(0.36, 0.12, 0.1, 0.04, 2), mat(typeof opt.clip === "string" ? opt.clip : "#ffd23f", { roughness: 0.3 })); clip.userData.broche = 1;
      clip.position.set(0.42, CY + 0.62, 0.62); clip.rotation.set(-0.5, 0.5, 0.35); hair.add(clip);
    }

    // brazos R15: hombro -> brazo -> codo -> antebrazo + mano
    function arm(side) {
      const sh = new T.Group(); sh.position.set(side * 1.475, 1.33, 0); chest.add(sh);
      const upper = new T.Mesh(roundedBox(0.98, 1.08, 0.98, 0.12, 5), shirtSide); upper.position.y = 0; sh.add(upper);
      const elbow = new T.Group(); elbow.position.y = -0.5; sh.add(elbow);
      const fore = new T.Mesh(roundedBox(0.96, 0.6, 0.96, 0.12, 5), shirtSide); fore.position.y = -0.27; elbow.add(fore);
      const handM = new T.Mesh(roundedBox(0.94, 0.46, 0.94, 0.14, 5), skinMat); handM.position.y = -0.78; elbow.add(handM);
      const hand = new T.Group(); hand.position.y = -0.86; elbow.add(hand); const cd = new T.Mesh(new T.CylinderGeometry(0.472, 0.472, 0.93, 40).rotateZ(Math.PI / 2), shirtSide); cd.userData.codo = 1; elbow.add(cd);
      return { sh, elbow, hand };
    }
    const AL = arm(-1), AR = arm(1);
    // piernas R15: cadera -> muslo -> rodilla -> pierna + zapato
    function leg(side) {
      const hip = new T.Group(); hip.position.set(side * 0.5, 0, 0); body.add(hip);
      const thigh = new T.Mesh(roundedBox(0.98, 1.08, 0.98, 0.1, 5), pants); thigh.position.y = -0.5; hip.add(thigh);
      const knee = new T.Group(); knee.position.y = -1.0; hip.add(knee); const rd = new T.Mesh(new T.CylinderGeometry(0.472, 0.472, 0.93, 40).rotateZ(Math.PI / 2), pants); rd.userData.codo = 1; hip.add(rd); rd.position.y = -1.0;
      const shin = new T.Mesh(roundedBox(0.96, 0.9, 0.96, 0.1, 5), pants); shin.position.y = -0.4; knee.add(shin);
      const sh = new T.Mesh(roundedBox(1.0, 0.34, 1.16, 0.12, 5), shoe); sh.position.set(0, -0.84, 0.08); knee.add(sh);
      if (opt.skates) {
        const wm = mat("#ff5aa5", { roughness: 0.35 });
        for (const z of [-0.36, 0.48]) { const wheel = new T.Mesh(new T.CylinderGeometry(0.17, 0.17, 0.72, 16), wm); wheel.rotation.z = Math.PI / 2; wheel.position.set(0, -1.12, z); knee.add(wheel); }
      }
      return { hip, knee };
    }
    const LL = leg(-1), LR = leg(1);

    if (!girl && opt.headphones && outfit === "hoodie") {
      const hp = new T.Group();
      const band = new T.Mesh(new T.TorusGeometry(0.66, 0.08, 10, 32, Math.PI), mat("#1f1f24", { roughness: 0.4 }));
      band.rotation.x = Math.PI / 2 + 0.3; band.rotation.z = Math.PI; hp.add(band);
      const cupL = new T.Mesh(new T.CylinderGeometry(0.25, 0.25, 0.17, 20), mat("#ff4d6d", { roughness: 0.35 }));
      cupL.rotation.z = Math.PI / 2; cupL.position.set(-0.66, 0, 0.05); hp.add(cupL);
      const cupR = cupL.clone(); cupR.position.x = 0.66; hp.add(cupR);
      hp.position.set(0, 1.91, 0.1); chest.add(hp);
    }

    // lágrimas 3D: gotas que bajan por la mejilla y caen de la barbilla
    const tearM = new T.MeshPhysicalMaterial({ color: "#dff3ff", roughness: 0.03, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.02, transparent: true, opacity: 0.85, emissive: "#7cc4ff", emissiveIntensity: 0.35, envMapIntensity: 2.5 });
    const trailM = new T.MeshPhysicalMaterial({ color: "#cfeaff", roughness: 0.05, clearcoat: 1, transparent: true, opacity: 0.38, emissive: "#7cc4ff", emissiveIntensity: 0.15, depthWrite: false });
    const tears = [];
    const tearGeo = new T.SphereGeometry(0.045, 14, 10);
    for (let e = 0; e < 2; e++) for (let i = 0; i < 2; i++) {
      const d = new T.Mesh(tearGeo, tearM); d.scale.set(0.85, 1.35, 0.65); d.visible = false; neck.add(d);
      const tr = new T.Mesh(new T.PlaneGeometry(0.022, 1), trailM); tr.visible = false; neck.add(tr);
      tears.push({ d, tr, e, i });
    }
    root.traverse((o) => { if (o.isMesh && o !== face && !tears.some((x) => x.d === o || x.tr === o)) { o.castShadow = true; o.receiveShadow = true; } });
    root.scale.setScalar(opt.scale);
    const lift = opt.skates ? 0.3 : 0;

    const ch = {
      root, body, chest, torso, neck, head, face, hair, girl,
      armL: AL.sh, armR: AR.sh, elbowL: AL.elbow, elbowR: AR.elbow, handL: AL.hand, handR: AR.hand,
      legL: LL.hip, legR: LR.hip, kneeL: LL.knee, kneeR: LR.knee,
      expression: "smile",
      mouth: 0, blink: false,
      refreshFace() { const key = ch.expression + "|" + ch.mouth + "|" + ch.blink; if (key === ch._faceKey) return; ch._faceKey = key; const tx = drawFace(ch.expression, girl, ch.mouth, ch.blink); faceMat.map = tx; faceMat.emissiveMap = tx; faceMat.needsUpdate = true; },
      setExpression(k) { ch.expression = k; ch.refreshFace(); },
      // k: intensidad 0..1 (0 = sin lágrimas); t: tiempo
      setTears(k, t) {
        const HRr = HR + 0.012, y0 = CY - 0.02 - 0.08, y1 = CY - 0.02 - 0.44;
        tears.forEach((x) => {
          const on = k > 0.02 && (x.i === 0 || k > 0.5);
          x.d.visible = on; x.tr.visible = on && k > 0.25; if (!on) return;
          const P = 2.6 - 0.6 * k, ph = (((t || 0) + x.e * 0.93 + x.i * 1.31) % P) / P;
          const side = x.e ? 1 : -1; let th = side * 0.34, y = y0, r = HRr, sc = 1, op = 1;
          if (ph < 0.14) { sc = ph / 0.14; }
          else if (ph < 0.86) { const u = (ph - 0.14) / 0.72; y = y0 + (y1 - y0) * u * u; th += side * 0.07 * u; }
          else { const u = (ph - 0.86) / 0.14; y = y1 - 0.25 * u * u; r = HRr + 0.12 * u; th += side * 0.07; sc = 1 - 0.6 * u; }
          x.d.position.set(Math.sin(th) * r, y, Math.cos(th) * r); x.d.rotation.set(0, th, 0); x.d.scale.set(0.85 * sc, 1.35 * sc, 0.65 * sc);
          const top = y0 + 0.01, len = Math.max(0.01, top - Math.min(y, y1));
          x.tr.position.set(Math.sin(th - side * 0.01) * (HRr - 0.004), top - len / 2, Math.cos(th - side * 0.01) * (HRr - 0.004)); x.tr.rotation.set(0, th, 0); x.tr.scale.set(1, len, 1);
          x.tr.visible = on && ph > 0.15;
        });
      },
      // mojado por la lluvia: más brillo y menos rugosidad
      setWet(k) {
        root.traverse((o) => { if (!o.isMesh || o === face) return; const m = o.material; (Array.isArray(m) ? m : [m]).forEach((mm) => { if (!mm || mm === tearM || mm === trailM || mm.roughness === undefined) return; if (mm.userData.r0 === undefined) { mm.userData.r0 = mm.roughness; mm.userData.c0 = mm.clearcoat || 0; } mm.roughness = mm.userData.r0 * (1 - 0.55 * k); if (mm.clearcoat !== undefined) mm.clearcoat = Math.max(mm.userData.c0, 0.9 * k); }); });
      },
      setMouth(m) { ch.mouth = m | 0; ch.refreshFace(); },
      setBlink(b) { ch.blink = !!b; ch.refreshFace(); },
      setHair(c, c2) { const paint = (M, hex) => { const b = new T.Color(hex); M[0].color.copy(b); M[1].color.copy(b.clone().multiplyScalar(0.72)); M[2].color.copy(b.clone().multiplyScalar(0.62)); }; paint(hairInfo.mats, c); if (hairInfo.mats2) paint(hairInfo.mats2, c2 || c); },
      // Convención: brazos [adelante(-)/atrás(+), giro, abrir(+), codo]; piernas [adelante(-)/atrás(+), giro, abrir(+), rodilla]
      pose(p) {
        p = p || {};
        const al = p.armL || [0, 0, 0.05, 0.1], ar = p.armR || [0, 0, 0.05, 0.1];
        const ll = p.legL || [0, 0, 0.02, 0.03], lr = p.legR || [0, 0, 0.02, 0.03];
        AL.sh.rotation.set(al[0], al[1] || 0, -(al[2] || 0)); AL.elbow.rotation.set(-(al[3] || 0), 0, 0);
        AR.sh.rotation.set(ar[0], -(ar[1] || 0), ar[2] || 0); AR.elbow.rotation.set(-(ar[3] || 0), 0, 0);
        const apo = p.noGround || p.desliza ? 0 : -Math.asin(Math.max(-0.5, Math.min(0.5, (p.sway || 0) / 2)));      // la cadera se mece y los pies no se mueven del sitio
        LL.hip.rotation.set(ll[0], ll[1] || 0, -(ll[2] || 0) + apo); LL.knee.rotation.set(ll[3] || 0, 0, 0);
        LR.hip.rotation.set(lr[0], -(lr[1] || 0), (lr[2] || 0) + apo); LR.knee.rotation.set(lr[3] || 0, 0, 0);
        const c = p.chest || [0, 0, 0]; chest.rotation.set(c[0], c[1], c[2]);
        const h = p.head || [0, 0, 0]; neck.rotation.set(h[0], h[1], h[2]);
        body.rotation.set(p.lean || 0, p.twist || 0, p.tilt || 0);
        // las piernas tocan el suelo: el pie más estirado define la altura de la cadera
        const ext = (l) => Math.cos(l[0]) * 1.0 + Math.cos(l[0] + (l[3] || 0)) * 1.0;
        const ground = p.noGround ? 2 : Math.max(ext(ll), ext(lr));
        body.position.set(p.sway || 0, lift + ground + (p.bob || 0), p.shiftZ || 0);
        const sq = p.squash || 0; body.scale.set(1 + sq * 0.5, 1 - sq, 1 + sq * 0.5);
      },
    };
    ch.pose({});
    return ch;
  }

  // ---------- poses R15 (todas funciones del tiempo) ----------
  const S = Math.sin, C = Math.cos, mx = Math.max;
  const P = {
    idle(t, s) {
      s = s || 0; const br = S(t * 2.1 + s), pe = Math.tanh(2.2 * S(t * 0.62 + s * 1.9)); // pe: cambia el peso de una pierna a la otra y se queda un rato
      return { chest: [0.02 + br * 0.012, S(t * 0.5 + s) * 0.03, 0], head: [0.03 * S(t * 0.9 + s), 0.08 * S(t * 0.6 + s), 0],
        armL: [0.05 * S(t * 1.3 + s), 0, 0.07, 0.16], armR: [0.05 * S(t * 1.3 + s + 1.2), 0, 0.07, 0.16],
        legL: [0, 0, 0.04, 0.05 + 0.05 * mx(0, -pe)], legR: [0, 0, 0.04, 0.05 + 0.05 * mx(0, pe)], sway: 0.075 * pe };
    },
    sad(t, s) {
      s = s || 0;
      return { chest: [0.3 + 0.015 * S(t * 1.4 + s), 0, 0], head: [0.42 + 0.03 * S(t * 0.8 + s), 0.05 * S(t * 0.5 + s), 0.04],
        armL: [0.3, 0, 0.02, 0.06], armR: [0.3, 0, 0.02, 0.06], legL: [0, 0, 0.02, 0.06], legR: [0, 0, 0.02, 0.06] };
    },
    // PASO: dónde va cada pie. u = fase 0..1 de esa pierna. Mientras pisa, el pie retrocede justo lo que avanza el cuerpo (no resbala);
    // luego se levanta y pasa adelante. Con cinemática inversa sale el ángulo de cadera y rodilla. Sirve para cualquier criatura de dos piernas.
    // o: { L medio paso, D parte del ciclo que pisa, H cuánto levanta el pie, m muslo, p pierna, h alto de cadera, punta, talon (planta rígida) }
    paso(u, o) {
      u = ((u % 1) + 1) % 1; const { L, D, H, m = 1, p = 1.01, h, punta = 0.28, talon = 0.23 } = o; let x, y = 0;
      if (u < D) x = L * (1 - (2 * u) / D); else { const s = (u - D) / (1 - D), v = (-2 * L * (1 - D)) / D, s2 = s * s, s3 = s2 * s; x = -L * (2 * s3 - 3 * s2 + 1) + v * (s3 - 2 * s2 + s) + L * (3 * s2 - 2 * s3) + v * (s3 - s2); y = H * Math.pow(S(Math.PI * Math.pow(s, 0.85)), 1.2); }
      // el pie rueda: apoya el talón, luego la planta y despega de la punta. La esquina que toca es la que se queda fija en el piso
      const sol = (c) => { const q = Math.hypot(p, c), X = x + c, Y = h - y, d = Math.min(m + q - 0.0005, Math.hypot(X, Y)), ac = (n) => Math.acos(Math.max(-1, Math.min(1, n))), e = Math.atan2(c, p), th = Math.atan2(X, Y) + ac((m * m + d * d - q * q) / (2 * m * d)), b = Math.max(0.02, Math.PI - ac((m * m + q * q - d * d) / (2 * m * q)) + e); return { a: -th, b, f: b - th }; };
      const A = sol(punta), B = sol(-talon), w = A.f > 0 ? (B.f < 0 && x > 0 && u < D ? 0 : 1) : B.f < 0 ? 0 : Math.abs(A.f) / (Math.abs(A.f) + Math.abs(B.f) + 1e-6) < 0.5 ? 1 : 0, a = w ? A.a : B.a, b = w ? A.b : B.b;
      const f = a + b, bajo = h - m * C(a) - p * C(f) - Math.max(0.5 * S(f), -0.4 * S(f));      // qué tan abajo queda la orilla del zapato
      return { cadera: a, rodilla: b, x, y, f, bajo, pisa: u < D };
    },
    // caminar: v = velocidad (u/s), a = amplitud de la zancada
    walk(t, v, a, mood) {
      v = v || 2.2; const sad = mood === "sad", D = 0.62, L = Math.min(0.6, (0.25 + 0.108 * v) * ((a || 0.42) / 0.42)) * (sad ? 0.8 : 1), T = (2 * L) / (v * D), u = t / T, w = (2 * Math.PI) / T, ph = u * 2 * Math.PI;
      const h = (sad ? 1.94 : 1.988) + 0.018 * C(2 * (ph - Math.PI * D)), o = { L, D, H: sad ? 0.06 : 0.12, h }, l = P.paso(u, o), r = P.paso(u + 0.5, o), g = S(ph + 0.9), k = Math.min(1.25, L / 0.58), br = sad ? 0.14 : 0.46 * k;
      return { noGround: true, bob: h - 2 - 0.55 * Math.min(0, l.bajo, r.bajo), legL: [l.cadera, 0, 0.02, l.rodilla], legR: [r.cadera, 0, 0.02, r.rodilla], armL: [g * br + (sad ? 0.28 : 0), 0, 0.07, 0.16 + mx(0, -g) * 0.3 * k], armR: [-g * br + (sad ? 0.28 : 0), 0, 0.07, 0.16 + mx(0, g) * 0.3 * k],
        chest: [sad ? 0.3 : 0.05 + 0.012 * C(2 * ph), g * (sad ? 0.03 : 0.085 * k), 0], head: [(sad ? 0.38 : 0.0) - 0.014 * C(2 * ph), -g * (sad ? 0.03 : 0.07 * k), 0], tilt: 0.018 * S(ph + 0.5), sway: -0.055 * S(ph + 0.5), w };
    },
    run(t, v) {
      v = v || 6; const D = 0.36, L = Math.min(0.95, 0.42 + 0.07 * v), T = (2 * L) / (v * D), u = t / T, ph = u * 2 * Math.PI, h = 1.76 - 0.075 * C(2 * (ph - Math.PI * D)), o = { L, D, H: 0.62, h }, l = P.paso(u, o), r = P.paso(u + 0.5, o), g = S(ph + 0.7);
      return { noGround: true, bob: h - 2 - 0.55 * Math.min(0, l.bajo, r.bajo), legL: [l.cadera, 0, 0.03, l.rodilla], legR: [r.cadera, 0, 0.03, r.rodilla], armL: [g * 0.95 - 0.1, 0, 0.1, 1.45], armR: [-g * 0.95 - 0.1, 0, 0.1, 1.45], chest: [0.2, g * 0.13, 0], head: [-0.12, -g * 0.1, 0], tilt: 0.02 * S(ph), sway: -0.03 * S(ph) };
    },
    skate(t) {
      const ph = t * 3.1;
      return { legL: [-0.12, 0, 0.12 + mx(0, S(ph)) * 0.32, 0.4], legR: [-0.12, 0, 0.12 + mx(0, -S(ph)) * 0.32, 0.4],
        armL: [-S(ph) * 0.45, 0, 0.32, 0.35], armR: [S(ph) * 0.45, 0, 0.32, 0.35], chest: [0.16, S(ph) * 0.14, 0], head: [-0.12, -S(ph) * 0.1, 0], sway: S(ph) * 0.12 };
    },
    sit(t) { return { noGround: true, legL: [-1.57, 0, 0.06, 1.57], legR: [-1.57, 0, 0.06, 1.57], armL: [-0.35, 0, 0.05, 0.95], armR: [-0.35, 0, 0.05, 0.95], chest: [0.04, 0, 0], head: [0.02 * S((t || 0) * 0.8), 0.05 * S((t || 0) * 0.5), 0] }; },
    sitSad(t) { return { noGround: true, legL: [-1.45, 0, 0.1, 1.6], legR: [-1.45, 0, 0.1, 1.6], armL: [-0.5, 0.2, -0.02, 1.15], armR: [-0.5, 0.2, -0.02, 1.15], chest: [0.48 + 0.02 * S((t || 0) * 1.3), 0, 0], head: [0.4, 0, 0.05] }; },
    headInHands(t) { return { noGround: true, legL: [-1.45, 0, 0.1, 1.6], legR: [-1.45, 0, 0.1, 1.6], armL: [-2.8, 1.3, -0.3, 1.8], armR: [-2.8, 1.3, -0.3, 1.8], chest: [0.55 + 0.03 * S((t || 0) * 2.4), 0, 0], head: [0.5, 0, 0] }; },
    lie() { return { noGround: true, armL: [0, 0, 0.1, 0.05], armR: [0, 0, 0.1, 0.05], legL: [0, 0, 0.03, 0], legR: [0, 0, 0.03, 0] }; },
    phoneLook(t) { return { armR: [-1.1, 1.0, -0.3, 1.2], armL: [-1.05, 1.0, -0.3, 1.15], head: [0.36, 0, 0], chest: [0.06, 0, 0] }; },
    phoneCall(t) { return { armR: [-1.7, 1.4, 1.0, 2.1], armL: [0.05, 0, 0.08, 0.2], head: [0.05, -0.1, -0.08], chest: [0.04, 0, 0] }; },
    giveFlower(k) { return { armR: [-1.3 * k, 0.15, 0, 0.25], armL: [0, 0, 0.06, 0.15], chest: [0.1 * k, 0, 0], head: [0.08, 0, 0], legL: [-0.15 * k, 0, 0.03, 0.1], legR: [0.18 * k, 0, 0.03, 0.05] }; },
    cheer(t) { const b = Math.abs(S(t * 6)); return { armL: [-0.35, 0, 2.35, 0.45], armR: [-0.35, 0, 2.35, 0.45], legL: [0, 0, 0.05, 0.2 * b], legR: [0, 0, 0.05, 0.2 * b], bob: b * 0.22, head: [-0.12, 0, 0] }; },
    coverMouth(t) { return { armL: [-1.9, 1.2, -0.3, 1.6], armR: [-1.9, 1.2, -0.3, 1.6], head: [0.05, 0, 0.06], chest: [0.05, 0, 0] }; },
    jump(t) { const c = (t % 0.88) / 0.88, h = S(c * Math.PI); return { armL: [-0.4, 0, 2.5, 0.35], armR: [-0.4, 0, 2.5, 0.35], legL: [-0.5 * h, 0, 0.05, 0.9 * h], legR: [-0.3 * h, 0, 0.05, 0.7 * h], bob: h * 1.2, squash: c < 0.1 ? (0.1 - c) * 1.2 : 0, noGround: false }; },
    dance(t) {
      const ph = t * 7.15; const s1 = S(ph), b = Math.abs(S(ph));
      return { sway: s1 * 0.22, twist: s1 * 0.12, chest: [0.06, s1 * 0.25, -s1 * 0.06], head: [0.06 - b * 0.08, s1 * 0.22, C(ph) * 0.1],
        legL: [-0.1, 0, 0.14, 0.25 + 0.25 * b], legR: [-0.1, 0, 0.14, 0.25 + 0.25 * (1 - b)],
        armL: [-0.45 - 0.55 * mx(0, s1), 0.1, 1.15 + 0.25 * mx(0, s1), 1.35], armR: [-0.45 - 0.55 * mx(0, -s1), 0.1, 1.15 + 0.25 * mx(0, -s1), 1.35] };
    },
    guard(t) { const b = S(t * 7) * 0.04; return { legL: [-0.3, 0, 0.14, 0.45], legR: [0.3, 0, 0.14, 0.45], armL: [-1.8, 1.1, -0.3, 1.5], armR: [-1.8, 1.1, -0.3, 1.5], chest: [0.15, 0, 0], head: [0.05, 0, 0], bob: b }; },
    punch(tau, side) {
      const ext = tau < 0 ? 0 : tau < 0.09 ? tau / 0.09 : tau < 0.2 ? 1 : tau < 0.38 ? 1 - (tau - 0.2) / 0.18 : 0;
      const g = P.guard(tau); const s = side === "L" ? -1 : 1;
      const hit = [-1.8 + 0.25 * ext, 1.1 * (1 - ext), -0.3 * (1 - ext), 1.5 * (1 - ext)];
      if (s > 0) g.armR = hit; else g.armL = hit;
      g.chest = [0.18, -s * 0.5 * ext, 0]; g.lean = 0.08 * ext; g.legL = [-0.45, 0, 0.14, 0.5]; g.legR = [0.4, 0, 0.14, 0.4];
      return g;
    },
    knock(k) { return { chest: [-0.45 * k, 0, 0], head: [-0.4 * k, 0, 0], armL: [0.4 * k, 0, 1.0 * k, 0.4], armR: [0.4 * k, 0, 1.0 * k, 0.4], lean: -0.15 * k, legL: [-0.4 * k, 0, 0.1, 0.3], legR: [0.2 * k, 0, 0.1, 0.2] }; },
    victory(t) { const b = Math.abs(S(t * 5)); return { armL: [-2.9, 0, 0.3, 0.15], armR: [-0.3, 0, 0.15, 0.2], head: [-0.15, 0, 0], bob: b * 0.15 }; },
    write(t) { return { noGround: true, legL: [-1.5, 0, 0.08, 1.55], legR: [-1.5, 0, 0.08, 1.55], armR: [-0.55, 0.35, -0.08, 1.0 + S(t * 14) * 0.06], armL: [-0.55, 0.35, -0.08, 0.95], chest: [0.32, 0, 0], head: [0.48, 0, 0] }; },
    wave(t) { return { armR: [-0.15, 0, 2.3, 0.4 + 0.35 * S(t * 9)], armL: [0, 0, 0.07, 0.15], head: [0, 0, -0.06] }; },
    no(t) { return { head: [0, S(t * 16) * 0.45, 0], armL: [0, 0, 0.3, 0.2], armR: [0, 0, 0.3, 0.2] }; },
  };
  function mixPose(a, b, k) {
    const out = {};
    const keys = new Set([...Object.keys(a || {}), ...Object.keys(b || {})]);
    keys.forEach((key) => {
      const va = a[key], vb = b[key];
      if (key === "noGround") { out[key] = k < 0.5 ? va : vb; return; }
      if (Array.isArray(va) || Array.isArray(vb)) {
        const x = va || [0, 0, 0, 0], y = vb || [0, 0, 0, 0];
        out[key] = [0, 1, 2, 3].map((i) => lerp(x[i] || 0, y[i] || 0, k));
      } else out[key] = lerp(va || 0, vb || 0, k);
    });
    return out;
  }
  function attach(ch, side, obj, pos, rot) { const h = side === "L" ? ch.handL : ch.handR; h.add(obj); obj.position.set(pos[0], pos[1], pos[2]); obj.rotation.set(rot[0], rot[1], rot[2]); return obj; }

  // ---------- escena base ----------
  function makeStage(canvas, opt) {
    opt = Object.assign({ w: 1080, h: 1920, bg: "#1d1435", fov: 35, shadows: true, exposure: 1.15 }, opt || {});
    const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, alpha: false });
    renderer.setPixelRatio(1);
    renderer.setSize(opt.w, opt.h, false);
    renderer.outputColorSpace = T.SRGBColorSpace;
    renderer.toneMapping = T.ACESFilmicToneMapping;
    renderer.toneMappingExposure = opt.exposure;
    renderer.shadowMap.enabled = opt.shadows;
    renderer.shadowMap.type = T.PCFSoftShadowMap;
    const scene = new T.Scene();
    scene.background = new T.Color(opt.bg);
    const camera = new T.PerspectiveCamera(opt.fov, opt.w / opt.h, 0.1, 500);
    const hemi = new T.HemisphereLight(opt.sky || "#c9b8ff", opt.ground || "#3a2a4a", opt.hemi != null ? opt.hemi : 1.05);
    scene.add(hemi);
    const key = new T.DirectionalLight(opt.keyColor || "#fff1df", opt.key != null ? opt.key : 1.8);
    key.position.set(6, 14, 10);
    key.castShadow = opt.shadows;
    key.shadow.mapSize.set(2048, 2048);
    key.shadow.camera.left = -14; key.shadow.camera.right = 14; key.shadow.camera.top = 14; key.shadow.camera.bottom = -14;
    key.shadow.camera.near = 1; key.shadow.camera.far = 60;
    key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02; key.shadow.radius = 4;
    scene.add(key);
    const rim = new T.DirectionalLight(opt.rimColor || "#7fb7ff", opt.rim != null ? opt.rim : 1.1);
    rim.position.set(-8, 8, -10);
    scene.add(rim);
    return { renderer, scene, camera, hemi, key, rim, render() { renderer.render(scene, camera); } };
  }

  function lookCam(cam, pos, target) { cam.position.set(pos[0], pos[1], pos[2]); cam.lookAt(target[0], target[1], target[2]); }

  window.RBX = { THREE: T, mulberry32, clamp, lerp, smooth, easeOutBack, easeInOut, roundedBox, canvasTex, mat, plastic, makeCharacter, makeStage, P, mixPose, attach, lookCam, FACES, drawFace, HK: { addStrand, ribbonGeo, headPt, dForY, capGeo, HEAD, hairMats } };
})();
