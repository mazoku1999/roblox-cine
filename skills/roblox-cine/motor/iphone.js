/* IPHONE — teléfono 3D con pantalla iOS dibujada en canvas (SF Pro vía -apple-system). Determinista. */
(function () {
  const T = THREE, R = RBX;
  const SW = 886, SH = 1920; // píxeles de pantalla (proporción iPhone 15)
  const FONT = '-apple-system, "SF Pro Text", "Helvetica Neue", Arial, sans-serif';
  const FONTD = '-apple-system, "SF Pro Display", "Helvetica Neue", Arial, sans-serif';

  function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }

  // ---------- piezas de interfaz iOS ----------
  function statusBar(ctx, time, dark) {
    const c = dark ? "#ffffff" : "#000000";
    ctx.fillStyle = c; ctx.font = "600 44px " + FONT; ctx.textBaseline = "middle"; ctx.textAlign = "center";
    ctx.fillText(time, 150, 76);
    // señal
    for (let i = 0; i < 4; i++) { rr(ctx, 600 + i * 17, 88 - (i + 1) * 9, 11, (i + 1) * 9, 3); ctx.fill(); }
    // wifi
    ctx.lineWidth = 7; ctx.strokeStyle = c; ctx.lineCap = "round";
    for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.arc(696, 92, 10 + i * 12, -Math.PI * 0.75, -Math.PI * 0.25); ctx.stroke(); }
    // batería
    ctx.lineWidth = 3.5; ctx.globalAlpha = 0.45; rr(ctx, 742, 62, 64, 30, 9); ctx.stroke(); ctx.globalAlpha = 1;
    rr(ctx, 747, 67, 46, 20, 5); ctx.fill(); rr(ctx, 810, 71, 5, 12, 2); ctx.globalAlpha = 0.45; ctx.fill(); ctx.globalAlpha = 1;
  }
  function island(ctx) { ctx.fillStyle = "#000"; rr(ctx, SW / 2 - 150, 30, 300, 88, 44); ctx.fill(); }
  function homeBar(ctx, dark) { ctx.fillStyle = dark ? "rgba(255,255,255,0.85)" : "rgba(0,0,0,0.85)"; rr(ctx, SW / 2 - 170, SH - 30, 340, 12, 6); ctx.fill(); }

  function avatar(ctx, x, y, r, initials, grad) {
    const g = ctx.createLinearGradient(x, y - r, x, y + r); g.addColorStop(0, grad ? grad[0] : "#a5aab5"); g.addColorStop(1, grad ? grad[1] : "#848a96");
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#fff"; ctx.font = "600 " + Math.round(r * 0.95) + "px " + FONTD; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(initials, x, y + 2);
  }

  function wrap(ctx, text, maxW) {
    const words = text.split(" "); const lines = []; let cur = "";
    words.forEach((w) => { const test = cur ? cur + " " + w : w; if (ctx.measureText(test).width > maxW && cur) { lines.push(cur); cur = w; } else cur = test; });
    if (cur) lines.push(cur); return lines;
  }

  // Mensajes (iMessage). msgs: [{from:"me"|"them", text, t}] ; now: segundos para animar la aparición
  function drawMessages(ctx, o) {
    const dark = !!o.dark, kb = !!o.kb, now = o.now == null ? 9 : o.now;
    const KBH = 780, kt = SH - KBH;               // teclado abierto: ocupa la parte baja como en iOS
    const barTop = kb ? kt - 124 : SH - 190;       // barra de escritura
    ctx.fillStyle = dark ? "#000" : "#fff"; ctx.fillRect(0, 0, SW, SH);

    // burbujas desde abajo (se dibujan antes que la barra de navegación: el contenido pasa por debajo)
    ctx.font = "400 41px " + FONT;
    const maxW = 560, padX = 30, padY = 20, lineH = 52;
    const shown = o.msgs.filter((m) => now >= m.t);
    let y = barTop - 40;
    const ty = o.typing;
    const typingOn = ty != null && (Array.isArray(ty) ? now >= ty[0] && now < ty[1] : now >= ty);
    if (typingOn) {
      ctx.fillStyle = dark ? "#26252a" : "#e9e9eb"; rr(ctx, 36, y - 92, 150, 92, 46); ctx.fill();
      for (let i = 0; i < 3; i++) { const a = 0.35 + 0.65 * Math.max(0, Math.sin(now * 7 - i * 0.9)); ctx.fillStyle = "rgba(142,142,147," + a + ")"; ctx.beginPath(); ctx.arc(80 + i * 32, y - 46, 11, 0, Math.PI * 2); ctx.fill(); }
      y -= 116;
    }
    const lastMe = [...shown].reverse().find((m) => m.from === "me");
    for (let i = shown.length - 1; i >= 0; i--) {
      const m = shown[i];
      const lines = wrap(ctx, m.text, maxW);
      const w = Math.min(maxW, Math.max(...lines.map((l) => ctx.measureText(l).width))) + padX * 2;
      const h = lines.length * lineH + padY * 2 - 8;
      if (m === lastMe && o.receipt) { ctx.fillStyle = "#8e8e93"; ctx.font = "500 26px " + FONT; ctx.textAlign = "right"; ctx.fillText(o.receipt, SW - 44, y + 4); ctx.font = "400 41px " + FONT; y -= 38; }
      const age = now - m.t; const pop = Math.min(1, age / 0.18);
      const me = m.from === "me";
      const x = me ? SW - 32 - w : 32;
      ctx.save(); ctx.translate(me ? x + w : x, y); ctx.scale(0.85 + 0.15 * pop, 0.85 + 0.15 * pop); ctx.translate(-(me ? x + w : x), -y); ctx.globalAlpha = pop;
      ctx.fillStyle = me ? "#0a84ff" : dark ? "#26252a" : "#e9e9eb";
      rr(ctx, x, y - h, w, h, 40); ctx.fill();
      // colita
      ctx.beginPath();
      if (me) { ctx.moveTo(x + w - 18, y - 30); ctx.quadraticCurveTo(x + w + 2, y - 2, x + w + 14, y); ctx.quadraticCurveTo(x + w - 14, y + 2, x + w - 34, y - 10); }
      else { ctx.moveTo(x + 18, y - 30); ctx.quadraticCurveTo(x - 2, y - 2, x - 14, y); ctx.quadraticCurveTo(x + 14, y + 2, x + 34, y - 10); }
      ctx.fill();
      ctx.fillStyle = me ? "#fff" : dark ? "#fff" : "#000"; ctx.textAlign = "left"; ctx.textBaseline = "alphabetic";
      lines.forEach((l, k) => ctx.fillText(l, x + padX, y - h + padY + 38 + k * lineH));
      ctx.restore();
      y -= h + 14;
      if (m.stamp) { ctx.fillStyle = "#8e8e93"; ctx.font = "500 26px " + FONT; ctx.textAlign = "center"; ctx.fillText(m.stamp, SW / 2, y - 18); ctx.font = "400 41px " + FONT; y -= 60; }
      if (y < 300) break;
    }

    // barra de navegación translúcida (encima del contenido)
    ctx.fillStyle = dark ? "rgba(22,22,24,0.96)" : "rgba(246,246,246,0.96)"; ctx.fillRect(0, 0, SW, 330);
    ctx.fillStyle = dark ? "#38383a" : "#d1d1d6"; ctx.fillRect(0, 329, SW, 2);
    statusBar(ctx, o.time || "9:41", dark); island(ctx);
    ctx.strokeStyle = "#0a84ff"; ctx.lineWidth = 7; ctx.lineCap = "round"; ctx.lineJoin = "round";
    ctx.beginPath(); ctx.moveTo(62, 178); ctx.lineTo(40, 202); ctx.lineTo(62, 226); ctx.stroke();
    if (o.badge) { ctx.fillStyle = "#0a84ff"; rr(ctx, 78, 180, 62, 46, 23); ctx.fill(); ctx.fillStyle = "#fff"; ctx.font = "600 32px " + FONT; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(String(o.badge), 109, 204); }
    avatar(ctx, SW / 2, 200, 56, o.initials || "E", o.avatarGrad);
    ctx.fillStyle = dark ? "#fff" : "#000"; ctx.font = "400 30px " + FONT; ctx.textAlign = "center"; ctx.textBaseline = "alphabetic";
    ctx.fillText((o.name || "Ella") + "  ›", SW / 2, 298);
    if (o.status) { ctx.fillStyle = o.statusColor || "#8e8e93"; ctx.font = "400 24px " + FONT; ctx.fillText(o.status, SW / 2, 322); }
    ctx.strokeStyle = "#0a84ff"; ctx.lineWidth = 5; rr(ctx, SW - 112, 186, 50, 36, 8); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(SW - 62, 198); ctx.lineTo(SW - 44, 188); ctx.lineTo(SW - 44, 220); ctx.lineTo(SW - 62, 210); ctx.closePath(); ctx.stroke();

    // barra de escritura (con borrador que se va escribiendo)
    const by = barTop + 22;
    ctx.fillStyle = dark ? "#000" : "#fff"; ctx.fillRect(0, barTop, SW, (kb ? kt : SH) - barTop);
    const d = o.draft; let typed = "";
    if (d && now >= d.t0 && now < d.t1) { const ch = Array.from(d.text); typed = ch.slice(0, Math.max(1, Math.ceil(ch.length * Math.min(1, (now - d.t0) / Math.max(0.01, (d.t1 - d.t0) * 0.8))))).join(""); }
    ctx.strokeStyle = dark ? "#3a3a3c" : "#c7c7cc"; ctx.lineWidth = 3; rr(ctx, 120, by, SW - 156, 76, 38); ctx.stroke();
    ctx.font = "400 36px " + FONT; ctx.textAlign = "left"; ctx.textBaseline = "alphabetic";
    let cx = 150;
    if (typed) { ctx.fillStyle = dark ? "#fff" : "#000"; ctx.fillText(typed, 150, by + 50); cx = 150 + ctx.measureText(typed).width + 4; }
    else { ctx.fillStyle = dark ? "#636366" : "#c7c7cc"; ctx.fillText("iMessage", 156, by + 50); cx = 150; }
    if (kb && (typed || Math.floor(now * 2.5) % 2 === 0)) { ctx.fillStyle = "#0a84ff"; rr(ctx, cx, by + 16, 5, 46, 2); ctx.fill(); }
    if (typed) { ctx.fillStyle = "#0a84ff"; ctx.beginPath(); ctx.arc(SW - 76, by + 38, 28, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = "#fff"; ctx.lineWidth = 6; ctx.lineCap = "round"; ctx.beginPath(); ctx.moveTo(SW - 76, by + 52); ctx.lineTo(SW - 76, by + 24); ctx.moveTo(SW - 88, by + 36); ctx.lineTo(SW - 76, by + 24); ctx.lineTo(SW - 64, by + 36); ctx.stroke(); }
    ctx.fillStyle = dark ? "#3a3a3c" : "#e5e5ea"; ctx.beginPath(); ctx.arc(66, by + 38, 34, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = "#8e8e93"; ctx.lineWidth = 5; ctx.lineCap = "round"; ctx.beginPath(); ctx.moveTo(66, by + 22); ctx.lineTo(66, by + 54); ctx.moveTo(50, by + 38); ctx.lineTo(82, by + 38); ctx.stroke();
    if (kb) keyboard(ctx, kt, dark, o.sugg || ["yo", "te", "jaja"], typed);
    homeBar(ctx, dark);
  }

  // Teclado iOS (español) abierto
  function keyboard(ctx, kt, dark, sugg, typed) {
    const bg = dark ? "#1f1f21" : "#d1d3d9", key = dark ? "#58585c" : "#ffffff", spec = dark ? "#38383b" : "#abb0bc", txt = dark ? "#fff" : "#000", sh = dark ? "#0d0d0e" : "#8a8b8f";
    ctx.fillStyle = bg; ctx.fillRect(0, kt, SW, SH - kt);
    // barra de predicciones
    ctx.fillStyle = txt; ctx.font = "400 38px " + FONT; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    sugg.slice(0, 3).forEach((w, i) => ctx.fillText(w, SW / 6 + (i * SW) / 3, kt + 56));
    ctx.fillStyle = dark ? "#48484a" : "#b4b6bc"; ctx.fillRect(SW / 3, kt + 30, 2, 52); ctx.fillRect((2 * SW) / 3, kt + 30, 2, 52);
    const ky = kt + 112, kh = 96, pitch = 124, gap = 12, m = 6;
    const kw = (SW - 2 * m - 9 * gap) / 10;
    const pressed = typed ? Array.from(typed).slice(-1)[0].toLowerCase() : "";
    const k = (x, y, w, label, special, size) => {
      ctx.fillStyle = sh; rr(ctx, x, y + 3, w, kh, 12); ctx.fill();
      ctx.fillStyle = label === pressed && !special ? (dark ? "#8e8e93" : "#d8d9de") : special ? spec : key; rr(ctx, x, y, w, kh, 12); ctx.fill();
      if (label) { ctx.fillStyle = txt; ctx.font = (size || "400 50px ") + FONT; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(label, x + w / 2, y + kh / 2 + 2); }
    };
    ["qwertyuiop", "asdfghjklñ"].forEach((row, r) => Array.from(row).forEach((c, i) => k(m + i * (kw + gap), ky + r * pitch, kw, c)));
    const r3 = ky + 2 * pitch, sw = 104;
    k(m, r3, sw, "", true);
    // flecha de mayúsculas
    ctx.strokeStyle = txt; ctx.lineWidth = 4; ctx.lineJoin = "round"; ctx.beginPath();
    const sx = m + sw / 2, sy = r3 + kh / 2;
    ctx.moveTo(sx, sy - 22); ctx.lineTo(sx + 22, sy + 2); ctx.lineTo(sx + 10, sy + 2); ctx.lineTo(sx + 10, sy + 20); ctx.lineTo(sx - 10, sy + 20); ctx.lineTo(sx - 10, sy + 2); ctx.lineTo(sx - 22, sy + 2); ctx.closePath(); ctx.stroke();
    const lw = 7 * kw + 6 * gap, lx = (SW - lw) / 2;
    Array.from("zxcvbnm").forEach((c, i) => k(lx + i * (kw + gap), r3, kw, c));
    const dx = SW - m - sw; k(dx, r3, sw, "", true);
    // tecla borrar
    const cx = dx + sw / 2, cy = r3 + kh / 2;
    ctx.beginPath(); ctx.moveTo(cx - 28, cy); ctx.lineTo(cx - 12, cy - 18); ctx.lineTo(cx + 26, cy - 18); ctx.lineTo(cx + 26, cy + 18); ctx.lineTo(cx - 12, cy + 18); ctx.closePath(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx - 2, cy - 8); ctx.lineTo(cx + 14, cy + 8); ctx.moveTo(cx + 14, cy - 8); ctx.lineTo(cx - 2, cy + 8); ctx.stroke();
    const r4 = ky + 3 * pitch;
    k(m, r4, 92, "123", true, "400 38px ");
    k(m + 92 + gap, r4, 92, "😀", true, "400 44px ");
    const rw = 186, spx = m + 2 * (92 + gap);
    k(spx, r4, SW - m - rw - gap - spx, "espacio", false, "400 38px ");
    k(SW - m - rw, r4, rw, "intro", true, "400 38px ");
    // globo y micrófono bajo el teclado
    const gy = r4 + kh + 84;
    ctx.strokeStyle = dark ? "#c7c7cc" : "#55565b"; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.arc(78, gy, 26, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(78, gy, 11, 26, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(52, gy); ctx.lineTo(104, gy); ctx.stroke();
    const mx = SW - 78;
    rr(ctx, mx - 11, gy - 30, 22, 38, 11); ctx.stroke();
    ctx.beginPath(); ctx.arc(mx, gy - 6, 20, 0.15 * Math.PI, 0.85 * Math.PI); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(mx, gy + 14); ctx.lineTo(mx, gy + 26); ctx.stroke();
  }

  // Pantalla de bloqueo con notificaciones
  function drawLock(ctx, o) {
    const g = ctx.createLinearGradient(0, 0, 0, SH); g.addColorStop(0, o.wall ? o.wall[0] : "#1b1f4a"); g.addColorStop(1, o.wall ? o.wall[1] : "#7b2ff7"); ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    statusBar(ctx, "", true); island(ctx);
    ctx.fillStyle = "rgba(255,255,255,0.92)"; ctx.textAlign = "center"; ctx.textBaseline = "alphabetic";
    ctx.font = "600 40px " + FONT; ctx.fillText(o.date || "sábado, 6 de diciembre", SW / 2, 300);
    ctx.font = "700 250px " + FONTD; ctx.fillText(o.time || "10:03", SW / 2, 540);
    let y = 700;
    (o.notifs || []).forEach((n) => {
      const age = o.now == null ? 9 : o.now - n.t; if (age < 0) return; const pop = Math.min(1, age / 0.25);
      ctx.save(); ctx.globalAlpha = pop; ctx.translate(0, (1 - pop) * -40);
      ctx.fillStyle = "rgba(245,245,250,0.78)"; rr(ctx, 30, y, SW - 60, 170, 44); ctx.fill();
      // ícono de Mensajes
      const ig = ctx.createLinearGradient(0, y + 30, 0, y + 120); ig.addColorStop(0, "#5df27a"); ig.addColorStop(1, "#1ec23f"); ctx.fillStyle = ig; rr(ctx, 60, y + 34, 96, 96, 22); ctx.fill();
      ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.ellipse(108, y + 80, 32, 26, 0, 0, Math.PI * 2); ctx.fill(); ctx.beginPath(); ctx.moveTo(86, y + 96); ctx.lineTo(80, y + 112); ctx.lineTo(100, y + 100); ctx.fill();
      ctx.fillStyle = "#000"; ctx.textAlign = "left"; ctx.font = "600 36px " + FONT; ctx.fillText(n.title, 180, y + 72);
      ctx.fillStyle = "rgba(60,60,67,0.6)"; ctx.font = "400 30px " + FONT; ctx.textAlign = "right"; ctx.fillText(n.when || "ahora", SW - 60, y + 72);
      ctx.fillStyle = "#000"; ctx.textAlign = "left"; ctx.font = "400 34px " + FONT; ctx.fillText(n.text, 180, y + 120);
      ctx.restore(); y += 188;
    });
    // linterna y cámara
    ["#ffffff"].forEach(() => { ctx.fillStyle = "rgba(0,0,0,0.35)"; ctx.beginPath(); ctx.arc(130, SH - 190, 58, 0, Math.PI * 2); ctx.fill(); ctx.beginPath(); ctx.arc(SW - 130, SH - 190, 58, 0, Math.PI * 2); ctx.fill(); });
    homeBar(ctx, true);
  }

  // Llamada saliente
  function drawCall(ctx, o) {
    const g = ctx.createLinearGradient(0, 0, 0, SH); g.addColorStop(0, "#3a2f45"); g.addColorStop(1, "#16121c"); ctx.fillStyle = g; ctx.fillRect(0, 0, SW, SH);
    statusBar(ctx, o.time || "9:41", true); island(ctx);
    ctx.fillStyle = "rgba(235,235,245,0.6)"; ctx.font = "400 40px " + FONT; ctx.textAlign = "center"; ctx.textBaseline = "alphabetic";
    const dots = ".".repeat(1 + Math.floor(((o.now || 0) * 2) % 3));
    ctx.fillText(o.status || ("llamando" + dots), SW / 2, 330);
    ctx.fillStyle = "#fff"; ctx.font = "400 84px " + FONTD; ctx.fillText(o.name || "Ella", SW / 2, 430);
    avatar(ctx, SW / 2, 700, 150, o.initials || "E", o.avatarGrad);
    const btn = (x, y, col, label) => { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, 92, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = "#fff"; ctx.font = "400 30px " + FONT; ctx.fillText(label, x, y + 140); };
    // auricular: arco grueso con las dos puntas anchas. giro 0 = colgar (horizontal), -2.36 = contestar
    const auricular = (x, y, giro) => { ctx.save(); ctx.translate(x, y); ctx.rotate(giro); ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.moveTo(-56, 6); ctx.bezierCurveTo(-56, -30, 56, -30, 56, 6); ctx.lineTo(56, 20); ctx.quadraticCurveTo(56, 30, 46, 28); ctx.lineTo(26, 24); ctx.quadraticCurveTo(19, 22, 19, 14); ctx.lineTo(19, 2); ctx.bezierCurveTo(8, -3, -8, -3, -19, 2); ctx.lineTo(-19, 14); ctx.quadraticCurveTo(-19, 22, -26, 24); ctx.lineTo(-46, 28); ctx.quadraticCurveTo(-56, 30, -56, 20); ctx.closePath(); ctx.fill(); ctx.restore(); };
    const icono = (t, x, y) => { ctx.save(); ctx.translate(x, y); ctx.fillStyle = ctx.strokeStyle = "#fff"; ctx.lineWidth = 6; ctx.lineCap = ctx.lineJoin = "round";
      if (t === "alarma") { ctx.beginPath(); ctx.arc(0, 4, 24, 0, 7); ctx.stroke(); ctx.beginPath(); ctx.moveTo(0, -9); ctx.lineTo(0, 5); ctx.lineTo(9, 11); ctx.moveTo(-28, -17); ctx.lineTo(-17, -27); ctx.moveTo(28, -17); ctx.lineTo(17, -27); ctx.stroke(); }
      if (t === "mensaje") { ctx.beginPath(); ctx.ellipse(0, -3, 31, 25, 0, 0, 7); ctx.fill(); ctx.beginPath(); ctx.moveTo(-20, 12); ctx.lineTo(-24, 30); ctx.lineTo(-4, 20); ctx.fill(); }
      if (t === "altavoz") { ctx.beginPath(); ctx.moveTo(-34, -12); ctx.lineTo(-20, -12); ctx.lineTo(0, -29); ctx.lineTo(0, 29); ctx.lineTo(-20, 12); ctx.lineTo(-34, 12); ctx.closePath(); ctx.fill(); for (const r of [16, 29]) { ctx.beginPath(); ctx.arc(4, 0, r, -0.75, 0.75); ctx.stroke(); } }
      if (t === "video") { ctx.beginPath(); ctx.roundRect(-38, -21, 50, 42, 10); ctx.fill(); ctx.beginPath(); ctx.moveTo(18, -4); ctx.lineTo(38, -18); ctx.lineTo(38, 18); ctx.lineTo(18, 4); ctx.fill(); }
      if (t === "mudo") { ctx.beginPath(); ctx.roundRect(-11, -32, 22, 40, 11); ctx.fill(); ctx.beginPath(); ctx.arc(0, -4, 21, 0.1, Math.PI - 0.1); ctx.moveTo(0, 18); ctx.lineTo(0, 31); ctx.moveTo(-26, -30); ctx.lineTo(26, 26); ctx.stroke(); } ctx.restore(); };
    if (o.entrante) { const y = 1560, a = 215, b = SW - 215; for (const [x, t, l] of [[a, "alarma", "Recordarme"], [b, "mensaje", "Mensaje"]]) { icono(t, x, y - 235); ctx.fillStyle = "#fff"; ctx.font = "400 30px " + FONT; ctx.fillText(l, x, y - 165); } btn(a, y, "#ff3b30", "Rechazar"); auricular(a, y, 0); btn(b, y, "#34c759", "Aceptar"); auricular(b, y, -2.36); }
    else { const g = "rgba(255,255,255,0.18)"; [[180, "altavoz", "altavoz"], [SW / 2, "video", "FaceTime"], [SW - 180, "mudo", "silencio"]].forEach(([x, t, l]) => { btn(x, 1230, g, l); icono(t, x, 1230); }); btn(SW / 2, 1560, "#ff3b30", ""); auricular(SW / 2, 1560, 0); }
    homeBar(ctx, true);
  }

  // Fotos: cuadrícula y foto abierta. imgs: canvases
  function drawPhotos(ctx, o) {
    ctx.fillStyle = "#000"; ctx.fillRect(0, 0, SW, SH);
    statusBar(ctx, o.time || "3:47", true); island(ctx);
    if (o.open != null && o.imgs[o.open]) {
      const im = o.imgs[o.open]; const s = Math.min(SW / im.width, (SH - 500) / im.height) * (1 + (o.zoom || 0));
      const w = im.width * s, h = im.height * s;
      ctx.drawImage(im, SW / 2 - w / 2 + (o.pan || 0), SH / 2 - h / 2, w, h);
      ctx.fillStyle = "#fff"; ctx.font = "600 34px " + FONT; ctx.textAlign = "center"; ctx.fillText(o.caption || "", SW / 2, 230);
      ctx.font = "400 28px " + FONT; ctx.fillStyle = "rgba(255,255,255,0.7)"; ctx.fillText(o.sub || "", SW / 2, 272);
      ctx.fillStyle = "#0a84ff"; ctx.font = "400 40px " + FONT; ctx.textAlign = "left"; ctx.fillText("‹", 36, 240);
    } else {
      ctx.fillStyle = "#fff"; ctx.font = "700 76px " + FONTD; ctx.textAlign = "left"; ctx.fillText("Fotos", 40, 300);
      const cell = (SW - 8) / 3;
      o.imgs.forEach((im, i) => { const cx = (i % 3) * (cell + 4), cy = 360 + Math.floor(i / 3) * (cell + 4); const s = Math.max(cell / im.width, cell / im.height); ctx.save(); ctx.beginPath(); ctx.rect(cx, cy, cell, cell); ctx.clip(); ctx.drawImage(im, cx + cell / 2 - im.width * s / 2, cy + cell / 2 - im.height * s / 2, im.width * s, im.height * s); ctx.restore(); });
    }
    homeBar(ctx, true);
  }

  // ---------- teléfono 3D ----------
  function makePhone(opt) {
    opt = Object.assign({ color: "#3b3b40", w: 0.5, h: 1.03, d: 0.07 }, opt || {});
    const g = new T.Group();
    const s = new T.Shape(); const w = opt.w, h = opt.h, r = 0.075;
    s.moveTo(-w / 2 + r, -h / 2); s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r); s.lineTo(w / 2, h / 2 - r); s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2); s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r); s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
    const bodyGeo = new T.ExtrudeGeometry(s, { depth: opt.d - 0.02, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.008, bevelSegments: 3, curveSegments: 10 });
    bodyGeo.translate(0, 0, -(opt.d - 0.02) / 2);
    const frame = new T.MeshStandardMaterial({ color: opt.color, metalness: 0.85, roughness: 0.32 });
    const back = new T.Mesh(bodyGeo, frame); g.add(back);
    // vidrio trasero mate
    const bg = new T.Mesh(new T.ShapeGeometry(s, 10), new T.MeshStandardMaterial({ color: "#26272c", roughness: 0.55, metalness: 0.2 }));
    bg.position.z = -opt.d / 2 - 0.001; bg.rotation.y = Math.PI; g.add(bg);
    // módulo de cámara
    const cam = new T.Mesh(R.roundedBox(0.2, 0.2, 0.025, 0.04, 2), new T.MeshStandardMaterial({ color: "#2e2f34", roughness: 0.35, metalness: 0.5 }));
    cam.position.set(-w / 2 + 0.14, h / 2 - 0.14, -opt.d / 2 - 0.012); g.add(cam);
    [[-0.045, 0.045], [-0.045, -0.045], [0.05, 0]].forEach(([x, y]) => { const l = new T.Mesh(new T.CylinderGeometry(0.035, 0.035, 0.03, 20), new T.MeshStandardMaterial({ color: "#0c0d10", roughness: 0.1, metalness: 0.6 })); l.rotation.x = Math.PI / 2; l.position.set(cam.position.x + x, cam.position.y + y, -opt.d / 2 - 0.025); g.add(l); });
    // pantalla
    const canvas = document.createElement("canvas"); canvas.width = SW; canvas.height = SH;
    const ctx = canvas.getContext("2d");
    const tex = new T.CanvasTexture(canvas); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 8;
    const sw = w - 0.03, sh = h - 0.03;
    const ss = new T.Shape(); const r2 = 0.062;
    ss.moveTo(-sw / 2 + r2, -sh / 2); ss.lineTo(sw / 2 - r2, -sh / 2); ss.quadraticCurveTo(sw / 2, -sh / 2, sw / 2, -sh / 2 + r2); ss.lineTo(sw / 2, sh / 2 - r2); ss.quadraticCurveTo(sw / 2, sh / 2, sw / 2 - r2, sh / 2); ss.lineTo(-sw / 2 + r2, sh / 2); ss.quadraticCurveTo(-sw / 2, sh / 2, -sw / 2, sh / 2 - r2); ss.lineTo(-sw / 2, -sh / 2 + r2); ss.quadraticCurveTo(-sw / 2, -sh / 2, -sw / 2 + r2, -sh / 2);
    const sg = new T.ShapeGeometry(ss, 12);
    const uv = sg.attributes.uv, pos = sg.attributes.position;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, pos.getX(i) / sw + 0.5, pos.getY(i) / sh + 0.5);
    const screenMat = new T.MeshBasicMaterial({ map: tex, toneMapped: false });
    const screen = new T.Mesh(sg, screenMat); screen.position.z = opt.d / 2 + 0.0015; g.add(screen);
    // brillo del vidrio
    const gloss = new T.Mesh(sg, new T.MeshStandardMaterial({ color: "#000000", roughness: 0.05, metalness: 0.0, transparent: true, opacity: 0.08 })); gloss.position.z = opt.d / 2 + 0.003; g.add(gloss);
    // botones laterales
    const bm = frame;
    [[w / 2 + 0.008, 0.18, 0.16], [-w / 2 - 0.008, 0.26, 0.07], [-w / 2 - 0.008, 0.12, 0.11], [-w / 2 - 0.008, -0.02, 0.11]].forEach(([x, y, l]) => { const b = new T.Mesh(R.roundedBox(0.012, l, 0.03, 0.005, 2), bm); b.position.set(x, y, 0); g.add(b); });
    // luz de la pantalla en la cara
    const light = new T.PointLight("#bcd8ff", 0, 5, 2); light.position.set(0, 0, 0.9); g.add(light);
    g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
    let lastKey = null;
    return {
      group: g, canvas, ctx, tex, light, screen,
      draw(key, fn) { if (key !== null && key === lastKey) return; lastKey = key; fn(ctx, SW, SH); tex.needsUpdate = true; },
      glow(v) { light.intensity = v; },
    };
  }


  // Notificación tipo banner (encima de cualquier pantalla)
  function drawBanner(ctx, o) {
    const y = 70 + (o.drop == null ? 0 : (1 - o.drop) * -260);
    ctx.save(); ctx.globalAlpha = o.drop == null ? 1 : Math.min(1, o.drop * 1.4);
    ctx.fillStyle = "rgba(245,245,250,0.94)"; rr(ctx, 26, y, SW - 52, 168, 42); ctx.fill();
    const ig = ctx.createLinearGradient(0, y + 30, 0, y + 120); ig.addColorStop(0, "#5df27a"); ig.addColorStop(1, "#1ec23f"); ctx.fillStyle = ig; rr(ctx, 56, y + 36, 92, 92, 22); ctx.fill();
    ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.ellipse(102, y + 80, 30, 24, 0, 0, Math.PI * 2); ctx.fill(); ctx.beginPath(); ctx.moveTo(82, y + 96); ctx.lineTo(76, y + 110); ctx.lineTo(96, y + 99); ctx.fill();
    ctx.fillStyle = "#000"; ctx.textAlign = "left"; ctx.textBaseline = "alphabetic"; ctx.font = "600 34px " + FONT; ctx.fillText(o.title || "Ella", 172, y + 72);
    ctx.fillStyle = "rgba(60,60,67,0.6)"; ctx.font = "400 28px " + FONT; ctx.textAlign = "right"; ctx.fillText(o.when || "ahora", SW - 60, y + 72);
    ctx.fillStyle = "#000"; ctx.textAlign = "left"; ctx.font = "400 33px " + FONT; ctx.fillText(o.text || "", 172, y + 118);
    ctx.restore();
  }

  // Historia (estilo red social genérica): foto a pantalla completa, barras de progreso, usuario y barra de respuesta
  function drawStory(ctx, o) {
    ctx.fillStyle = "#000"; ctx.fillRect(0, 0, SW, SH);
    const im = o.img;
    if (im) { const s = Math.max(SW / im.width, SH / im.height) * (1 + (o.zoom || 0)); const w = im.width * s, h = im.height * s; ctx.drawImage(im, SW / 2 - w / 2, SH / 2 - h / 2, w, h); }
    const g = ctx.createLinearGradient(0, 0, 0, 360); g.addColorStop(0, "rgba(0,0,0,0.55)"); g.addColorStop(1, "rgba(0,0,0,0)"); ctx.fillStyle = g; ctx.fillRect(0, 0, SW, 360);
    const g2 = ctx.createLinearGradient(0, SH - 320, 0, SH); g2.addColorStop(0, "rgba(0,0,0,0)"); g2.addColorStop(1, "rgba(0,0,0,0.6)"); ctx.fillStyle = g2; ctx.fillRect(0, SH - 320, SW, 320);
    statusBar(ctx, o.time || "1:12", true); island(ctx);
    const segs = o.segs || 3, cur = o.cur || 0, prog = o.prog || 0; const sw = (SW - 40 - (segs - 1) * 8) / segs;
    for (let i = 0; i < segs; i++) { ctx.fillStyle = "rgba(255,255,255,0.35)"; rr(ctx, 20 + i * (sw + 8), 150, sw, 6, 3); ctx.fill(); const f = i < cur ? 1 : i === cur ? prog : 0; if (f > 0) { ctx.fillStyle = "#fff"; rr(ctx, 20 + i * (sw + 8), 150, sw * f, 6, 3); ctx.fill(); } }
    const rg = ctx.createLinearGradient(40, 180, 120, 260); rg.addColorStop(0, "#feda75"); rg.addColorStop(0.5, "#d62976"); rg.addColorStop(1, "#4f5bd5"); ctx.strokeStyle = rg; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(82, 222, 40, 0, Math.PI * 2); ctx.stroke();
    avatar(ctx, 82, 222, 33, o.initials || "E", o.avatarGrad);
    ctx.fillStyle = "#fff"; ctx.textAlign = "left"; ctx.textBaseline = "alphabetic"; ctx.font = "600 34px " + FONT; ctx.fillText(o.user || "ella", 140, 234);
    ctx.fillStyle = "rgba(255,255,255,0.75)"; ctx.font = "400 32px " + FONT; ctx.fillText(o.when || "2 h", 140 + ctx.measureText(o.user || "ella").width + 20, 234);
    ctx.fillStyle = "#fff"; [0, 1, 2].forEach((i) => { ctx.beginPath(); ctx.arc(SW - 120 + i * 18, 222, 5, 0, 7); ctx.fill(); });
    ctx.strokeStyle = "#fff"; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(SW - 58, 204); ctx.lineTo(SW - 24, 238); ctx.moveTo(SW - 24, 204); ctx.lineTo(SW - 58, 238); ctx.stroke();
    if (o.caption) { ctx.font = "600 44px " + FONT; ctx.textAlign = "center"; const tw = ctx.measureText(o.caption).width + 50; ctx.fillStyle = "rgba(0,0,0,0.55)"; rr(ctx, SW / 2 - tw / 2, o.capY || 1180, tw, 76, 16); ctx.fill(); ctx.fillStyle = "#fff"; ctx.fillText(o.caption, SW / 2, (o.capY || 1180) + 53); }
    ctx.strokeStyle = "rgba(255,255,255,0.85)"; ctx.lineWidth = 3; rr(ctx, 30, SH - 170, SW - 250, 92, 46); ctx.stroke();
    ctx.fillStyle = "rgba(255,255,255,0.9)"; ctx.font = "400 32px " + FONT; ctx.textAlign = "left"; ctx.fillText("Enviar mensaje", 70, SH - 112);
    ctx.strokeStyle = "#fff"; ctx.lineWidth = 5; const hx = SW - 160, hy = SH - 124; ctx.beginPath(); ctx.moveTo(hx, hy + 18); ctx.bezierCurveTo(hx - 40, hy - 6, hx - 22, hy - 34, hx, hy - 14); ctx.bezierCurveTo(hx + 22, hy - 34, hx + 40, hy - 6, hx, hy + 18); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(SW - 96, hy - 22); ctx.lineTo(SW - 44, hy - 30); ctx.lineTo(SW - 70, hy + 22); ctx.lineTo(SW - 76, hy - 4); ctx.closePath(); ctx.stroke();
    homeBar(ctx, true);
  }

  window.IPHONE = { makePhone, drawMessages, drawLock, drawCall, drawPhotos, drawBanner, drawStory, statusBar, SW, SH };
})();
