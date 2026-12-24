/* CONTACTO — que nadie atraviese a nadie. Mide cada parte del cuerpo con la ropa puesta (cajas orientadas) y:
   E.cajas(c)               partes del personaje en el mundo           E.choque(A, B)   cuánto se meten dos cajas y hacia dónde salir
   E.libera(c, ...)         corrige brazos que se meten en el torso, la cabeza, las piernas o el otro brazo, moviéndolos lo mínimo
   E.alcanza(c, lado, P)    lleva la mano a un punto del mundo (hombro, codo y muñeca se acomodan solos)
   E.CONTACTO               abrazo, mano, hombro y choca: gestos entre dos personas, con el cuerpo apoyado de verdad
   Unidades del cuerpo: 1 = 0.28 m. Todo depende solo del instante: cada cuadro sale igual aunque se dibuje suelto. */
(function () {
  const E = EST, T = E.T, { cl, lerp } = E, V = (x, y, z) => new T.Vector3(x, y, z), m4 = new T.Matrix4();
  const PARTES = [["torso", "chest", [0, 0.92, 0], [1, 0.93, 0.5]], ["cadera", "body", [0, 0.03, 0], [1, 0.24, 0.5]], ["cabeza", "neck", [0, 0.68, 0], [0.62, 0.62, 0.62]], ["brazoL", "armL", [0, 0, 0], [0.49, 0.5, 0.49]], ["anteL", "elbowL", [0, -0.5, 0], [0.48, 0.51, 0.48]], ["brazoR", "armR", [0, 0, 0], [0.49, 0.5, 0.49]], ["anteR", "elbowR", [0, -0.5, 0], [0.48, 0.51, 0.48]], ["musloL", "legL", [0, -0.5, 0], [0.49, 0.5, 0.49]], ["piernaL", "kneeL", [0, -0.5, 0.05], [0.48, 0.5, 0.54]], ["musloR", "legR", [0, -0.5, 0], [0.49, 0.5, 0.49]], ["piernaR", "kneeR", [0, -0.5, 0.05], [0.48, 0.5, 0.54]]];
  // hasta dónde puede crecer cada parte por la ropa: un abrigo cuenta; una capa suelta, un moño o un sombrero enorme no empujan a nadie
  const CRECE = { torso: [0.12, 0.05, 0.34], cadera: [0.3, 0.05, 0.3], cabeza: [0.3, 0.25, 0.3], brazo: [0.16, 0.05, 0.16], ante: [0.2, 0.03, 0.2], muslo: [0.1, 0, 0.1], pierna: [0.08, 0, 0.08] };
  const medir = (c) => { if (c._cajas) return c._cajas; const nodos = new Map(PARTES.map((p) => [c[p[1]], p])), B = new Map(), inv = new Map(); c.raiz ? c.raiz.updateMatrixWorld(true) : c.root.updateMatrixWorld(true); for (const n of nodos.keys()) inv.set(n, n.matrixWorld.clone().invert());
    (c.root || c.raiz).traverse((o) => { if (!o.isMesh || !o.geometry || !o.visible || o.userData.codo || o === c.face || o.userData.suelta) return; let n = o; while (n && !nodos.has(n)) { if (n === c.handL || n === c.handR || n === c.manoL || n === c.manoR) return; n = n.parent; } if (!n) return; const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox(); const b = g.boundingBox.clone().applyMatrix4(m4.multiplyMatrices(inv.get(n), o.matrixWorld)); if (!Number.isFinite(b.min.x)) return; const u = B.get(n); u ? u.union(b) : B.set(n, b); });
    c._cajas = PARTES.map(([nom, k, ce, me]) => { const b = B.get(c[k]), cr = CRECE[nom.replace(/[LR]$/, "")], C = ce.slice(), H = me.slice(); if (b) ["x", "y", "z"].forEach((e, i) => { const a = Math.max(ce[i] - me[i] - cr[i], Math.min(ce[i] - me[i], b.min[e])), z = Math.min(ce[i] + me[i] + cr[i], Math.max(ce[i] + me[i], b.max[e])); C[i] = (a + z) / 2; H[i] = (z - a) / 2; }); return { nom, k, C: V(...C), H }; }); return c._cajas; };
  E.cajas = (c, solo) => medir(c).filter((p) => !solo || solo.includes(p.nom)).map((p) => { const M = c[p.k].matrixWorld.elements, u = [V(M[0], M[1], M[2]), V(M[4], M[5], M[6]), V(M[8], M[9], M[10])], s = u.map((v) => v.length()); u.forEach((v, i) => v.divideScalar(s[i] || 1)); return { nom: p.nom, c: p.C.clone().applyMatrix4(c[p.k].matrixWorld), u, h: p.H.map((h, i) => h * s[i]) }; });
  const eje = V(0, 0, 0), dif = V(0, 0, 0); // teorema del eje separador entre dos cajas giradas
  E.choque = (A, B) => { dif.subVectors(B.c, A.c); let d = 1e9, n = null; const prueba = (x, y, z) => { const l = Math.hypot(x, y, z); if (l < 1e-5) return true; x /= l; y /= l; z /= l; let r = 0; for (let i = 0; i < 3; i++) { const a = A.u[i], b = B.u[i]; r += A.h[i] * Math.abs(a.x * x + a.y * y + a.z * z) + B.h[i] * Math.abs(b.x * x + b.y * y + b.z * z); } const t = dif.x * x + dif.y * y + dif.z * z, p = r - Math.abs(t); if (p <= 0) return false; if (p < d) { d = p; n = t < 0 ? [-x, -y, -z] : [x, y, z]; } return true; };
    for (const q of [A, B]) for (const v of q.u) if (!prueba(v.x, v.y, v.z)) return null; for (const a of A.u) for (const b of B.u) { eje.crossVectors(a, b); if (!prueba(eje.x, eje.y, eje.z)) return null; } return { d, n }; };
  // ---------- un brazo contra su propio cuerpo ----------
  const aplica = (c, l, q0, e0, v) => { const s = c["arm" + l], e = c["elbow" + l]; s.quaternion.copy(q0); s.rotation.x += v[0]; s.rotation.z += (l === "L" ? -1 : 1) * v[1]; e.rotation.x = Math.min(0, e0 - v[2]); s.updateMatrixWorld(true); };
  E.corrige = (c, l, v) => { if (!v || (Math.abs(v[0]) + Math.abs(v[1]) + Math.abs(v[2])) < 1e-4) return; const s = c["arm" + l], e = c["elbow" + l]; s.rotation.x += v[0]; s.rotation.z += (l === "L" ? -1 : 1) * v[1]; e.rotation.x = Math.min(0, e.rotation.x - v[2]); };
  // devuelve [adelante/atrás, abrir, codo] que hay que sumar para que el brazo salga; antes = lo del instante anterior, para que el movimiento sea continuo
  E.libera = (c, l, antes = [0, 0, 0], sentado) => { const s = c["arm" + l], e = c["elbow" + l], q0 = s.quaternion.clone(), e0 = e.rotation.x, k = (c.raiz || c.root).scale.x, otro = l === "L" ? "R" : "L", fijas = E.cajas(c, ["torso", "cadera", "cabeza", "musloL", "musloR", ...(l === "L" ? ["ante" + otro] : [])]), tol = { torso: 0.13, cadera: 0.13, cabeza: 0.07, musloL: sentado ? 0.16 : 0.2, musloR: sentado ? 0.16 : 0.2, ["ante" + otro]: 0.05 };
    const mano = c["hand" + l], m0 = V(), m1 = V(); aplica(c, l, q0, e0, [0, 0, 0]); mano.getWorldPosition(m0); const Qi = c.chest.getWorldQuaternion(new T.Quaternion()).invert();
    // la mano se queda lo más cerca posible de donde estaba; adelantarse cuesta poco, abrir los brazos cuesta más
    const costo = (v) => { aplica(c, l, q0, e0, v); mano.getWorldPosition(m1).sub(m0).applyQuaternion(Qi).divideScalar(k); let t = 0.16 * m1.x * m1.x + 0.1 * m1.y * m1.y + (m1.z > 0 ? 0.035 : 0.1) * m1.z * m1.z + 0.012 * (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) + 0.02 * ((v[0] - antes[0]) ** 2 + (v[1] - antes[1]) ** 2); for (const p of E.cajas(c, ["ante" + l])) for (const f of fijas) { const h = E.choque(p, f); if (h) { const m = h.d / k - tol[f.nom]; if (m > 0) t += 6 * m * m + 0.25 * m; } } return t; };
    let v = [0, 0, 0], m = costo(v); if (m > 1e-6) { const w = antes.slice(), mw = costo(w); if (mw < m) { v = w; m = mw; } for (const p of [0.22, 0.11, 0.055, 0.028]) for (let g = 0, sigue = true; g < 6 && sigue; g++) { sigue = false; for (let i = 0; i < 3; i++) for (const d of [p, -p]) { const x = v.slice(); x[i] = Math.max([-0.9, -0.12, -0.8][i], Math.min([0.6, 0.9, 0.9][i], x[i] + d)); const mx = costo(x); if (mx < m - 1e-7) { v = x; m = mx; sigue = true; } } } } s.quaternion.copy(q0); e.rotation.x = e0; s.updateMatrixWorld(true); return v; };
  // ---------- la mano a un punto del mundo ----------
  const L1 = 0.5, L2 = 0.8; // hombro a codo, codo a centro de la mano
  E.alcanza = (c, l, P, { polo = [l_(0), -0.6, -0.5], palma, k = 1 } = {}) => { const s = c["arm" + l], e = c["elbow" + l], q0 = s.quaternion.clone(), e0 = e.rotation.x; c.chest.updateWorldMatrix(true, false); const I = m4.copy(c.chest.matrixWorld).invert(), t = P.clone().applyMatrix4(I).sub(s.position), D = Math.min(L1 + L2 - 0.004, Math.max(Math.abs(L1 - L2) + 0.02, t.length())), n = t.clone().normalize(), sg = l === "L" ? -1 : 1, po = V(polo[0] * sg, polo[1], polo[2]); po.addScaledVector(n, -po.dot(n)).normalize(); const a = Math.acos(cl((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1)), U = n.clone().multiplyScalar(Math.cos(a)).addScaledVector(po, Math.sin(a)), F = n.clone().multiplyScalar(D).addScaledVector(U, -L1).normalize(); let N = palma ? V(...palma).transformDirection(I) : V(-sg, 0, 0);
    E.brazo(c, l, { U: U.toArray(), D: F.toArray(), N: N.toArray() }); if (k < 1) { const q1 = s.quaternion.clone(), e1 = e.rotation.x; s.quaternion.copy(q0).slerp(q1, k); e.rotation.x = lerp(e0, e1, k); } s.updateMatrixWorld(true); };
  function l_() { return 0.7; }
  const en = (c, nodo, x, y, z) => V(x, y, z).applyMatrix4(c[nodo].matrixWorld);
  /* gestos de una persona en que las manos se apoyan en su propio cuerpo: los puntos se miden sobre la ropa que lleva puesta.
     F = hasta dónde llega la ropa por delante del pecho, S = por el costado; en unidades del pecho */
  const M = 0.47; E.GESTO = {
    cruzados: ({ F }) => ({ R: [0.55, 1.12, F + M, [0.9, -0.5, 0]], L: [-0.55, 0.74, F + M, [0.9, -0.7, 0]] }),
    reza: ({ F }) => ({ R: [0.47, 1.2, F + M + 0.12, [0.7, -0.9, 0]], L: [-0.47, 1.2, F + M + 0.12, [0.7, -0.9, 0]] }),
    pensando: ({ F }) => ({ R: [0.42, 1.98, F + 0.62, [0.5, -1, 0]], L: [-0.5, 0.86, F + M, [0.9, -0.6, 0]] }),
    jarras: ({ S }) => ({ R: [S + M, 0.3, 0.22, [1, 0.1, -0.35]], L: [-S - M, 0.3, 0.22, [1, 0.1, -0.35]] }),
    abrazaBajo: ({ F }) => ({ R: [0.8, 1.15, F + M + 0.2, [1, 0.2, 0]], L: [-0.8, 1.0, F + M + 0.2, [1, 0.2, 0]] }),      // agachado: brazos cerrados alrededor del animal, a la altura del cuello
    abraza: ({ F }) => ({ R: [0.62, 1.05, F + M + 0.3, [1, -0.4, 0]], L: [-0.62, 0.9, F + M + 0.3, [1, -0.4, 0]] }),
  };
  E.gesto = (c, n, k) => { const G = E.GESTO[n]; if (!G || k <= 0.001) return; const b = medir(c)[0], g = G({ F: b.C.z + b.H[2], S: Math.max(1, b.H[0]) }); c.chest.updateWorldMatrix(true, false); for (const l of ["R", "L"]) if (g[l]) { const [x, y, z, polo] = g[l]; E.alcanza(c, l, en(c, "chest", x, y, z), { polo, k }); } };
  /* gestos entre dos. lugar(sA, sB) → dónde va cada uno y hacia dónde mira, en metros respecto al punto medio; pose(A, B, k, t) corre con los dos ya colocados.
     A es quien lo hace (queda de cara a la cámara); B lo recibe. k = 0..1 cuánto va del gesto */
  E.CONTACTO = {
    // pecho con pecho: los brazos de A por encima de los hombros de B, los de B por la cintura de A; las cabezas se ladean y quedan mejilla con mejilla
    abrazo: { lugar: (a, b) => { const d = 0.28 * 0.655 * (a + b), g = 56, f = g * Math.PI / 180, q = 0.28 * 0.13 * (a + b); /* q: corridos de lado, para que se vea la cara de quien abraza */ return { A: [-Math.sin(f) * d / 2 - Math.cos(f) * q, -Math.cos(f) * d / 2 + Math.sin(f) * q, g], B: [Math.sin(f) * d / 2 + Math.cos(f) * q, Math.cos(f) * d / 2 - Math.sin(f) * q, g - 180] }; },
      pose: (A, B, k, t) => { const r = 0.02 * Math.sin(t * 1.7), lado = Math.sin(A.raiz.rotation.y) >= 0 ? 1 : -1;      // las cabezas a lados opuestos: la de A hacia la cámara
        for (const c of [A, B]) { c.neck.rotation.set(lerp(c.neck.rotation.x, 0.1, k), lerp(c.neck.rotation.y, 0, k), lerp(c.neck.rotation.z, 0.46 * lado + r, k)); c.chest.rotation.set(lerp(c.chest.rotation.x, 0.03, k), lerp(c.chest.rotation.y, 0, k), lerp(c.chest.rotation.z, 0.06 * lado, k)); c.raiz.updateMatrixWorld(true); }
        // del lado de la cámara los brazos van abajo, para que se vea la cara; del otro, el de A pasa por encima del hombro
        const cA = lado > 0 ? "L" : "R", lA = lado > 0 ? "R" : "L"; A.neck.rotation.y = lerp(A.neck.rotation.y, -0.3 * lado, k); A.neck.updateMatrixWorld(true);
        E.alcanza(A, cA, en(B, "chest", 1.5 * lado, 1.0, -0.15 + r), { polo: [0.9, -0.5, -0.3], k }); E.alcanza(A, lA, en(B, "chest", -1.3 * lado, 2.34, -0.25 + r), { polo: [0.5, 0.9, 0.2], palma: [0, -1, 0], k });
        E.alcanza(B, lA, en(A, "chest", -1.5 * lado, -0.02, -0.1 + r), { polo: [0.7, -0.9, -0.2], k }); E.alcanza(B, cA, en(A, "chest", 1.5 * lado, 0.45, -0.1 + r), { polo: [0.6, -0.9, -0.2], k }); } },
    // caminan o se quedan de la mano: brazos de adentro juntos
    mano: { lugar: (a, b) => { const d = 0.28 * 1.99 * (a + b); return { A: [-d / 2, 0, 4], B: [d / 2, 0, -4] }; }, libre: 1,
      pose: (A, B, k) => { const der = E.derecha(A, B), la = der ? "R" : "L", lb = der ? "L" : "R", x = (A["arm" + la].rotation.x + B["arm" + lb].rotation.x) / 2; for (const [c, l] of [[A, la], [B, lb]]) { const s = c["arm" + l], e = c["elbow" + l]; s.rotation.set(lerp(s.rotation.x, x * 0.7 - 0.1, k), lerp(s.rotation.y, 0, k), (l === "L" ? -1 : 1) * lerp(Math.abs(s.rotation.z), 0.03, k)); e.rotation.x = lerp(e.rotation.x, -0.12, k); s.updateMatrixWorld(true); } } },
    // mano al hombro: consuelo, ánimo
    hombro: { lugar: (a, b) => { const d = 0.28 * 1.62 * (a + b); return { A: [-d / 2, -0.06, 34], B: [d / 2, 0.05, -20] }; },
      pose: (A, B, k, t) => { const der = E.derecha(A, B), l = der ? "R" : "L", s = der ? -1 : 1; E.alcanza(A, l, en(B, "chest", s * 1.3, 2.2 + 0.015 * Math.sin(t * 2.2), 0.12), { polo: [0.6, 0.5, -0.2], palma: [0, -1, 0], k }); } },
    // chocar palmas arriba
    choca: { lugar: (a, b) => { const d = 0.28 * 1.4 * (a + b); return { A: [-d / 2, 0, 58], B: [d / 2, 0, -58] }; },
      pose: (A, B, k, t) => { const der = E.derecha(A, B), la = der ? "R" : "L", lb = der ? "L" : "R", m = en(A, "chest", 0, 2.3, 0).add(en(B, "chest", 0, 2.3, 0)).multiplyScalar(0.5), d = V().subVectors(B.raiz.position, A.raiz.position).setY(0).normalize(), g = 0.48 * A.raiz.scale.x; m.z -= 0.04; E.alcanza(A, la, m.clone().addScaledVector(d, -g), { polo: [0.8, -0.3, 0], k }); E.alcanza(B, lb, m.clone().addScaledVector(d, g), { polo: [0.8, -0.3, 0], k }); } },
  };
  // ¿B queda del lado derecho de A? (R es +x del personaje)
  E.derecha = (A, B) => { const v = B.raiz.position.clone().applyMatrix4(m4.copy(A.raiz.matrixWorld).invert()); return v.x > 0; };
  /* cuánto separar a dos (metros, a lo largo de la línea que los une) para que ninguna parte se meta en la otra */
  E.separa = (CA, CB, u, tol = 0.012) => { let m = 0; for (const a of CA) for (const b of CB) { const h = E.choque(a, b); if (!h || h.d < tol) continue; const p = Math.abs(h.n[0] * u[0] + h.n[2] * u[1]); m = Math.max(m, (h.d - tol) / Math.max(0.45, p)); } return m; };
})();
