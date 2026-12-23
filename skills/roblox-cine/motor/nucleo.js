/* NÚCLEO — matemáticas deterministas, ruido, escultor SDF (superficies orgánicas) y utilidades de geometría. 1 unidad = 1 metro. */
(function () {
  const T = THREE, E = (window.EST = { T });
  const cl = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), lerp = (a, b, t) => a + (b - a) * t;
  const sm = (a, b, x) => { const t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  const facil = (t) => { t = cl(t); return t * t * t * (t * (t * 6 - 15) + 10); };
  function azar(a) { a |= 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const h3 = (x, y, z) => { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(z, 1274126177); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; };
  function ruido(x, y = 0, z = 0) { // ruido de valor suave, -1..1
    const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z); let u = x - X, v = y - Y, w = z - Z; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w);
    const L = (a, b, t) => a + (b - a) * t;
    return 2 * L(L(L(h3(X, Y, Z), h3(X + 1, Y, Z), u), L(h3(X, Y + 1, Z), h3(X + 1, Y + 1, Z), u), v), L(L(h3(X, Y, Z + 1), h3(X + 1, Y, Z + 1), u), L(h3(X, Y + 1, Z + 1), h3(X + 1, Y + 1, Z + 1), u), v), w) - 1;
  }
  const fbm = (x, y = 0, z = 0, o = 4) => { let s = 0, a = 0.5; for (let i = 0; i < o; i++) { s += a * ruido(x, y, z); x = x * 2.03 + 11.3; y = y * 2.03 + 5.7; z = z * 2.03 + 3.1; a *= 0.5; } return s; };
  const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
  const col = (h) => { const c = new T.Color(h); return [c.r, c.g, c.b]; }; // lineal
  const mezcla = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
  // --- primitivas SDF ---
  const S = {
    esfera: (x, y, z, r) => Math.hypot(x, y, z) - r,
    elip: (x, y, z, a, b, c) => { const k0 = Math.hypot(x / a, y / b, z / c), k1 = Math.hypot(x / (a * a), y / (b * b), z / (c * c)); return k1 < 1e-9 ? -Math.min(a, b, c) : (k0 * (k0 - 1)) / k1; },
    caja: (x, y, z, a, b, c, r) => { const qx = Math.abs(x) - a + r, qy = Math.abs(y) - b + r, qz = Math.abs(z) - c + r; return Math.hypot(Math.max(qx, 0), Math.max(qy, 0), Math.max(qz, 0)) + Math.min(Math.max(qx, qy, qz), 0) - r; },
    caps: (x, y, z, ax, ay, az, bx, by, bz, ra, rb) => { const px = x - ax, py = y - ay, pz = z - az, dx = bx - ax, dy = by - ay, dz = bz - az, h = cl((px * dx + py * dy + pz * dz) / (dx * dx + dy * dy + dz * dz)); return Math.hypot(px - dx * h, py - dy * h, pz - dz * h) - lerp(ra, rb === undefined ? ra : rb, h); },
    toro: (x, y, z, R, r) => Math.hypot(Math.hypot(x, z) - R, y) - r,
    cil: (x, y, z, r, h, e) => { const a = Math.hypot(x, z) - r + e, b = Math.abs(y) - h + e; return Math.min(Math.max(a, b), 0) + Math.hypot(Math.max(a, 0), Math.max(b, 0)) - e; },
    u: (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; },
    r: (a, b, k) => { const h = Math.max(k - Math.abs(a + b), 0) / k; return Math.max(a, -b) + h * h * k * 0.25; },
  };
  /* Escultor: convierte una función de distancia en malla suave (surface nets + normales del gradiente).
     color(x,y,z,nx,ny,nz) -> [r,g,b, rugosidad, flexión, emisión, tipo] */
  function esculpir(f, mn, mx, h, color) {
    const nx = Math.ceil((mx[0] - mn[0]) / h) + 1, ny = Math.ceil((mx[1] - mn[1]) / h) + 1, nz = Math.ceil((mx[2] - mn[2]) / h) + 1, V = new Float32Array(nx * ny * nz), ix = (i, j, k) => i + nx * (j + ny * k), B = 4, lim = B * h * 0.5 * 1.7321 * 1.5 + h;
    for (let k = 0; k < nz; k += B) for (let j = 0; j < ny; j += B) for (let i = 0; i < nx; i += B) {
      const c = f(mn[0] + (i + (B - 1) / 2) * h, mn[1] + (j + (B - 1) / 2) * h, mn[2] + (k + (B - 1) / 2) * h), lejos = Math.abs(c) > lim;
      for (let c3 = k; c3 < Math.min(k + B, nz); c3++) for (let b = j; b < Math.min(j + B, ny); b++) for (let a = i; a < Math.min(i + B, nx); a++) V[ix(a, b, c3)] = lejos ? c : f(mn[0] + a * h, mn[1] + b * h, mn[2] + c3 * h);
    }
    const id = new Int32Array(nx * ny * nz).fill(-1), P = [], I = [], EJ = [[0, 1], [0, 2], [0, 4], [1, 3], [1, 5], [2, 3], [2, 6], [3, 7], [4, 5], [4, 6], [5, 7], [6, 7]], g = new Float32Array(8);
    for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
      let m = 0; for (let c = 0; c < 8; c++) { g[c] = V[ix(i + (c & 1), j + ((c >> 1) & 1), k + (c >> 2))]; if (g[c] < 0) m |= 1 << c; }
      if (m === 0 || m === 255) continue; let x = 0, y = 0, z = 0, n = 0;
      for (const [a, b] of EJ) { if (((m >> a) & 1) === ((m >> b) & 1)) continue; const t = g[a] / (g[a] - g[b]); x += lerp(a & 1, b & 1, t); y += lerp((a >> 1) & 1, (b >> 1) & 1, t); z += lerp(a >> 2, b >> 2, t); n++; }
      id[ix(i, j, k)] = P.length / 3; P.push(mn[0] + (i + x / n) * h, mn[1] + (j + y / n) * h, mn[2] + (k + z / n) * h);
    }
    const cara = (a, b, c, d, inv) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; if (inv) I.push(a, c, b, a, d, c); else I.push(a, b, c, a, c, d); };
    for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
      const s = V[ix(i, j, k)] < 0;
      if (s !== V[ix(i + 1, j, k)] < 0) cara(id[ix(i, j - 1, k - 1)], id[ix(i, j, k - 1)], id[ix(i, j, k)], id[ix(i, j - 1, k)], !s);
      if (s !== V[ix(i, j + 1, k)] < 0) cara(id[ix(i - 1, j, k - 1)], id[ix(i - 1, j, k)], id[ix(i, j, k)], id[ix(i, j, k - 1)], !s);
      if (s !== V[ix(i, j, k + 1)] < 0) cara(id[ix(i - 1, j - 1, k)], id[ix(i, j - 1, k)], id[ix(i, j, k)], id[ix(i - 1, j, k)], !s);
    }
    const n = P.length / 3, N = new Float32Array(n * 3), C = new Float32Array(n * 3), D = new Float32Array(n * 4), e = h * 0.45;
    for (let v = 0; v < n; v++) {
      let x = P[v * 3], y = P[v * 3 + 1], z = P[v * 3 + 2], gx, gy, gz, l;
      for (let q = 0; q < 2; q++) { gx = f(x + e, y, z) - f(x - e, y, z); gy = f(x, y + e, z) - f(x, y - e, z); gz = f(x, y, z + e) - f(x, y, z - e); l = Math.hypot(gx, gy, gz) || 1; gx /= l; gy /= l; gz /= l; if (q === 0) { const d = cl(f(x, y, z), -h, h) * 0.9; x -= gx * d; y -= gy * d; z -= gz * d; } }
      P[v * 3] = x; P[v * 3 + 1] = y; P[v * 3 + 2] = z; N[v * 3] = gx; N[v * 3 + 1] = gy; N[v * 3 + 2] = gz;
      const c = color(x, y, z, gx, gy, gz); C[v * 3] = c[0]; C[v * 3 + 1] = c[1]; C[v * 3 + 2] = c[2]; D[v * 4] = c[3] ?? 0.7; D[v * 4 + 1] = c[4] || 0; D[v * 4 + 2] = c[5] || 0; D[v * 4 + 3] = c[6] || 0;
    }
    return geo(new Float32Array(P), N, C, D, I);
  }
  function geo(P, N, C, D, I, UV) { const g = new T.BufferGeometry(), n = P.length / 3; g.setAttribute("position", new T.BufferAttribute(P, 3)); if (N) g.setAttribute("normal", new T.BufferAttribute(N, 3)); g.setAttribute("color", new T.BufferAttribute(C, 3)); g.setAttribute("aDat", new T.BufferAttribute(D, 4)); g.setAttribute("uv", new T.BufferAttribute(UV || new Float32Array(n * 2), 2)); if (I) g.setIndex(new T.BufferAttribute(n > 65535 ? new Uint32Array(I) : new Uint16Array(I), 1)); if (!N) g.computeVertexNormals(); return g; }
  // Pinta una geometría normal de Three: color y datos por vértice (rugosidad, flexión, emisión, tipo de micro-textura)
  function pinta(g, c, rug = 0.7, tipo = 0, emi = 0, flex = 0) {
    const n = g.attributes.position.count, C = new Float32Array(n * 3), D = new Float32Array(n * 4), p = g.attributes.position, fn = typeof c === "function", k = fn ? null : Array.isArray(c) ? c : col(c);
    for (let i = 0; i < n; i++) { const q = fn ? c(p.getX(i), p.getY(i), p.getZ(i), i) : k; C[i * 3] = q[0]; C[i * 3 + 1] = q[1]; C[i * 3 + 2] = q[2]; D[i * 4] = rug; D[i * 4 + 1] = typeof flex === "function" ? flex(p.getX(i), p.getY(i), p.getZ(i)) : flex; D[i * 4 + 2] = emi; D[i * 4 + 3] = tipo; }
    g.setAttribute("color", new T.BufferAttribute(C, 3)); g.setAttribute("aDat", new T.BufferAttribute(D, 4)); if (!g.attributes.uv) g.setAttribute("uv", new T.BufferAttribute(new Float32Array(n * 2), 2)); return g;
  }
  const M4 = (px = 0, py = 0, pz = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) => new T.Matrix4().compose(new T.Vector3(px, py, pz), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), new T.Vector3(sx, sy, sz));
  // Une muchas piezas en una sola malla. lista: [geo | [geo, Matrix4]]
  function unir(lista) {
    let nv = 0, ni = 0; const L = lista.map((q) => (Array.isArray(q) ? q : [q, null])); for (const [g] of L) { nv += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; }
    const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), C = new Float32Array(nv * 3), D = new Float32Array(nv * 4), U = new Float32Array(nv * 2), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let v = 0, i0 = 0; const a = new T.Vector3(), nm = new T.Matrix3();
    for (const [g, m] of L) {
      const p = g.attributes.position, n = g.attributes.normal, c = g.attributes.color, d = g.attributes.aDat, u = g.attributes.uv, k = p.count; if (m) nm.getNormalMatrix(m); const inv = m && m.determinant() < 0;
      for (let i = 0; i < k; i++) { a.fromBufferAttribute(p, i); if (m) a.applyMatrix4(m); P[(v + i) * 3] = a.x; P[(v + i) * 3 + 1] = a.y; P[(v + i) * 3 + 2] = a.z; a.fromBufferAttribute(n, i); if (m) a.applyMatrix3(nm).normalize(); N[(v + i) * 3] = a.x; N[(v + i) * 3 + 1] = a.y; N[(v + i) * 3 + 2] = a.z; }
      C.set(c.array, v * 3); D.set(d.array, v * 4); if (u) U.set(u.array, v * 2);
      const q = g.index ? g.index.count : k; for (let i = 0; i < q; i += 3) { const A = g.index ? g.index.getX(i) : i, B = g.index ? g.index.getX(i + 1) : i + 1, Z = g.index ? g.index.getX(i + 2) : i + 2; I[i0 + i] = v + A; I[i0 + i + 1] = v + (inv ? Z : B); I[i0 + i + 2] = v + (inv ? B : Z); } i0 += q; v += k;
    }
    const r = new T.BufferGeometry(); r.setAttribute("position", new T.BufferAttribute(P, 3)); r.setAttribute("normal", new T.BufferAttribute(N, 3)); r.setAttribute("color", new T.BufferAttribute(C, 3)); r.setAttribute("aDat", new T.BufferAttribute(D, 4)); r.setAttribute("uv", new T.BufferAttribute(U, 2)); r.setIndex(new T.BufferAttribute(I, 1)); return r;
  }
  // Caja con aristas biseladas (nada en el mundo real tiene filos perfectos: el bisel es lo que atrapa la luz)
  function caja(w, h, d, r = 0.02, seg = 2) {
    r = Math.min(r, w / 2, h / 2, d / 2); const g = new T.BoxGeometry(w, h, d, seg * 2 + 1, seg * 2 + 1, seg * 2 + 1), p = g.attributes.position, n = g.attributes.normal, R = [w / 2, h / 2, d / 2], v = [0, 0, 0], q = [0, 0, 0];
    for (let i = 0; i < p.count; i++) { let l = 0; const G = [p.getX(i), p.getY(i), p.getZ(i)]; for (let a = 0; a < 3; a++) { const k = Math.round((G[a] / R[a] + 1) / 2 * (seg * 2 + 1)); const t = k <= seg ? -1 + 0 : 1; const u = k <= seg ? (k / seg) * r - R[a] : R[a] - ((seg * 2 + 1 - k) / seg) * r; q[a] = u; const c = t * (R[a] - r); v[a] = u - c; } l = Math.hypot(...v) || 1; if (l > 1e-9) { const m = Math.max(Math.abs(v[0]), Math.abs(v[1]), Math.abs(v[2])); const s = r / l; p.setXYZ(i, Math.sign(q[0]) * (R[0] - r) + v[0] * s, Math.sign(q[1]) * (R[1] - r) + v[1] * s, Math.sign(q[2]) * (R[2] - r) + v[2] * s); n.setXYZ(i, v[0] / l, v[1] / l, v[2] / l); } }
    return g;
  }
  // Tubo con radio variable a lo largo de puntos
  function tubo(pts, rad, lados = 6, tapa = true) {
    const n = pts.length, P = [], N = [], U = [], I = [], t = new T.Vector3(), a = new T.Vector3(), b = new T.Vector3(), up = new T.Vector3(0.123, 0.97, 0.21).normalize(), pp = pts.map((p) => (p.isVector3 ? p : new T.Vector3(...p)));
    let prev = null; for (let i = 0; i < n; i++) { t.subVectors(pp[Math.min(n - 1, i + 1)], pp[Math.max(0, i - 1)]).normalize(); if (!prev) prev = Math.abs(t.dot(up)) > 0.95 ? new T.Vector3(1, 0, 0) : up.clone(); a.copy(prev).addScaledVector(t, -prev.dot(t)).normalize(); prev = a.clone(); b.crossVectors(t, a); const r = typeof rad === "function" ? rad(i / (n - 1)) : rad; for (let j = 0; j < lados; j++) { const q = (j / lados) * Math.PI * 2, c = Math.cos(q), s = Math.sin(q); N.push(a.x * c + b.x * s, a.y * c + b.y * s, a.z * c + b.z * s); P.push(pp[i].x + (a.x * c + b.x * s) * r, pp[i].y + (a.y * c + b.y * s) * r, pp[i].z + (a.z * c + b.z * s) * r); U.push(j / lados, i / (n - 1)); } }
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < lados; j++) { const q = i * lados + j, w = i * lados + ((j + 1) % lados); I.push(q, w, q + lados, w, w + lados, q + lados); }
    if (tapa) for (const [i, s] of [[0, -1], [n - 1, 1]]) { const c = P.length / 3; P.push(pp[i].x, pp[i].y, pp[i].z); t.subVectors(pp[Math.min(n - 1, i + 1)], pp[Math.max(0, i - 1)]).normalize().multiplyScalar(s); N.push(t.x, t.y, t.z); U.push(0.5, i ? 1 : 0); for (let j = 0; j < lados; j++) { const q = i * lados + j, w = i * lados + ((j + 1) % lados); s < 0 ? I.push(c, w, q) : I.push(c, q, w); } }
    const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new T.Float32BufferAttribute(N, 3)); g.setAttribute("uv", new T.Float32BufferAttribute(U, 2)); g.setIndex(I); return g;
  }
  const cache = {}; const una = (k, fn) => cache[k] || (cache[k] = fn());
  Object.assign(E, { cl, lerp, sm, facil, azar, ruido, fbm, halton, col, mezcla, S, esculpir, geo, pinta, unir, caja, tubo, M4, una });
})();
