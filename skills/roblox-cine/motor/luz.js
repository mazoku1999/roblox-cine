/* LUZ — cámara de cine por acumulación. Cada cuadro es la suma de N tomas; en cada toma cambian un poco: el instante
   (desenfoque de movimiento), la posición en la lente (desenfoque de fondo), el punto del sol (sombras suaves) y la zona
   del cielo que ilumina (luz ambiental real con oclusión). Encima: niebla con rayos de luz, halo, y revelado de película. */
(function () {
  const E = EST, T = E.T, { halton, cl, sm } = E;
  E.GLSL_RUIDO = `
  float h13(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
  float h12(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
  float rv(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z); }
  float fb(vec3 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*rv(p); p=p*2.03+7.1; a*=.5; } return s; }`;
  E.GLSL_CIELO = `
  uniform vec3 uCenit,uHoriz,uSuelo,uSolDir,uSolCol,uNubeCol; uniform vec4 uCielo; // x halo, y nubes, z estrellas, w disco
  vec3 cielo(vec3 d,bool full){ float h=max(d.y,0.); vec3 c=mix(uHoriz,uCenit,pow(h,.55)); if(d.y<0.) c=mix(uHoriz,uSuelo,min(1.,-d.y*6.));
    float s=max(dot(d,uSolDir),0.); c+=uSolCol*uCielo.x*(pow(s,6.)*.10+pow(s,40.)*.22+pow(s,400.)*.6);
    if(full&&d.y>.0){ vec2 q=d.xz/(d.y+.18); float n=fb(vec3(q*1.1,1.7))*.65+fb(vec3(q*3.1+4.,5.))*.35; float k=smoothstep(.62-uCielo.y*.35,.86-uCielo.y*.2,n)*smoothstep(0.,.22,d.y)*step(.001,uCielo.y);
      float n2=fb(vec3(q*1.1+uSolDir.xz*.25,1.7))*.65+fb(vec3(q*3.1+4.+uSolDir.xz*.25,5.))*.35; float luz=clamp((n-n2)*3.+.55,0.,1.); c=mix(c,uNubeCol*(.45+.75*luz)+uSolCol*uCielo.x*.12*pow(s,8.),k*.9);
      vec3 g=floor(d*190.); float e=h13(g); float r=length(d-normalize(g+.5))*190.; c+=uCielo.z*step(.9965,e)*mix(vec3(.7,.85,1.),vec3(1.,.9,.75),fract(e*7777.))*(.4+(e-.9965)*1100.)*exp(-r*r*22.)*2.2*(1.-k)*smoothstep(.05,.4,d.y); }
    return c; }`;
  const VS = `varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }`;
  const paso = (fs, u, extra) => new T.ShaderMaterial(Object.assign({ uniforms: u, vertexShader: VS, fragmentShader: fs, depthTest: false, depthWrite: false, toneMapped: false }, extra || {}));
  const V = (v) => ({ value: v });

  E.crearCamara = function (W, H) {
    const cv = document.getElementById("c"); const R = new T.WebGLRenderer({ canvas: cv, antialias: false, powerPreference: "high-performance", preserveDrawingBuffer: false }); R.setPixelRatio(1); R.setSize(W, H, false);
    R.outputColorSpace = T.LinearSRGBColorSpace; R.toneMapping = T.NoToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = T.BasicShadowMap; R.shadowMap.autoUpdate = true; R.info.autoReset = false; R.localClippingEnabled = false;
    const rt = (w, h, tipo, prof, filtro) => { const r = new T.WebGLRenderTarget(w, h, { type: tipo, format: T.RGBAFormat, minFilter: filtro || T.LinearFilter, magFilter: filtro || T.LinearFilter, depthBuffer: !!prof, generateMipmaps: false }); if (prof) { r.depthTexture = new T.DepthTexture(w, h); r.depthTexture.type = T.UnsignedIntType; r.depthTexture.minFilter = r.depthTexture.magFilter = T.NearestFilter; } return r; };
    const toma = rt(W, H, T.HalfFloatType, true), acum = rt(W, H, T.FloatType, false, T.NearestFilter), limpio = rt(W, H, T.HalfFloatType), sal = rt(W, H, T.UnsignedByteType, false, T.NearestFilter); const espejo = rt(W >> 1, H >> 1, T.HalfFloatType, true);
    const niv = []; for (let i = 0, w = W >> 1, h = H >> 1; i < 7; i++, w = Math.max(2, w >> 1), h = Math.max(2, h >> 1)) niv.push([rt(w, h, T.HalfFloatType), rt(w, h, T.HalfFloatType)]);
    const cam = new T.PerspectiveCamera(35, W / H, 0.05, 400); const qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new T.Mesh(new T.PlaneGeometry(2, 2)), qs = new T.Scene(); quad.frustumCulled = false; qs.add(quad);
    const pasar = (m, dst, limpiar) => { quad.material = m; R.setRenderTarget(dst); R.autoClear = !!limpiar; R.render(qs, qc); R.autoClear = true; };
    // luces fijas para que los shaders no se recompilen: sol, cielo, rebote (con sombra) y relleno; 4 lámparas sorteadas por toma
    const luces = new T.Group(); const dir = (sz) => { const l = new T.DirectionalLight(0xffffff, 1); l.castShadow = !!sz; if (sz) { l.shadow.mapSize.set(sz, sz); l.shadow.bias = -0.0002; l.shadow.normalBias = 0.012; } luces.add(l, l.target); return l; };
    const sol = dir(4096), cie = dir(2048), reb = dir(1024), rel = dir(0); const pts = [0, 1, 2, 3].map(() => { const p = new T.PointLight(0xffffff, 0, 0, 2); luces.add(p); return p; });
    const uC = { uCenit: V(new T.Color()), uHoriz: V(new T.Color()), uSuelo: V(new T.Color()), uSolDir: V(new T.Vector3()), uSolCol: V(new T.Color()), uNubeCol: V(new T.Color()), uCielo: V(new T.Vector4()) };
    const domo = new T.Mesh(new T.SphereGeometry(300, 48, 32), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, uniforms: uC, vertexShader: `varying vec3 vd; void main(){ vd=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; gl_Position.z=p.w*.99999; }`, fragmentShader: E.GLSL_RUIDO + E.GLSL_CIELO + `varying vec3 vd; void main(){ gl_FragColor=vec4(cielo(normalize(vd),true),1.); }` })); domo.frustumCulled = false; domo.renderOrder = -10;
    const NL = 8; const uA = Object.assign({ tC: V(toma.texture), tD: V(toma.depthTexture), tS: V(null), mS: V(new T.Matrix4()), iVP: V(new T.Matrix4()), uCam: V(new T.Vector3()), uPeso: V(1), uSem: V(0), uNie: V(new T.Vector4()), uNieCol: V(new T.Color()), uSolL: V(new T.Color()), uFoco: V(new T.Vector4()), uLP: V(Array.from({ length: NL }, () => new T.Vector3())), uLC: V(Array.from({ length: NL }, () => new T.Vector3())), uRes: V(new T.Vector2(W, H)), uRay: V(1) }, uC);
    const mA = paso(`precision highp float; varying vec2 v; uniform sampler2D tC,tD,tS; uniform mat4 mS,iVP; uniform vec3 uCam,uNieCol,uSolL; uniform float uPeso,uSem,uRay; uniform vec4 uNie,uFoco; uniform vec3 uLP[${NL}],uLC[${NL}]; uniform vec2 uRes;` + E.GLSL_RUIDO + E.GLSL_CIELO + `
      float desem(vec4 c){ return dot(c,vec4(255./256./(256.*256.*256.),255./256./(256.*256.),255./256./256.,255./256.)); }
      float vis(vec3 p){ vec3 s=(mS*vec4(p,1.)).xyz; if(any(lessThan(s.xy,vec2(0.)))||any(greaterThan(s.xy,vec2(1.)))||s.z>1.) return 1.; return step(s.z-.0008,desem(texture2D(tS,s.xy))); }
      void main(){ vec3 c=min(texture2D(tC,v).rgb,vec3(90.)); float z=texture2D(tD,v).x; vec4 q=iVP*vec4(v*2.-1.,z*2.-1.,1.); vec3 p=q.xyz/q.w; vec3 d=p-uCam; float L=length(d); d/=L; bool esCielo=z>=.99998; float D=esCielo?220.:L;
        float a=uFoco.x*abs(D-uFoco.y)/D; vec3 ins=vec3(0.); float tr=1.;
        if(uNie.x>0.){ float M=min(D,uNie.w); float st=M/12.; float j=fract(h12(gl_FragCoord.xy)+uSem*.61803); float g=.72; float mu=dot(d,uSolDir); float ph=.35+(1.-g*g)/pow(1.+g*g-2.*g*mu,1.5)*.28; vec3 amb=uNieCol;
          for(int i=0;i<12;i++){ float t=(float(i)+j)*st; vec3 w=uCam+d*t; float den=uNie.x*exp(-max(w.y-uNie.z,0.)*uNie.y); den*=.55+.9*rv(w*.35+vec3(uSem*0.,0.,0.)); float e=exp(-den*st); vec3 S=amb+uSolL*ph*vis(w)*uRay; ins+=tr*(1.-e)*S; tr*=e; }
          for(int i=0;i<${NL};i++){ vec3 l=uLC[i]; if(l.x+l.y+l.z<=0.) continue; vec3 o=uCam-uLP[i]; float b=dot(o,d); float h=sqrt(max(dot(o,o)-b*b,.0025)); ins+=l*uNie.x*(atan((M+b)/h)-atan(b/h))/h; } }
        gl_FragColor=vec4((c*tr+ins)*uPeso,min(a,64.)*uPeso); }`, uA, { blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor });
    // rellena los huecos entre las tomas del desenfoque (si no, los brillos lejanos se ven como puntitos)
    const mR = paso(`precision highp float; varying vec2 v; uniform sampler2D t; uniform vec2 px; uniform float k; void main(){ vec4 c=texture2D(t,v); float r=min(c.a*k,14.); if(r<.6){ gl_FragColor=c; return; } vec4 s=c; float w=1.; for(int i=0;i<36;i++){ float f=float(i)+.5; float a=f*2.39996; vec2 o=vec2(cos(a),sin(a))*sqrt(f/36.)*r; vec4 q=texture2D(t,v+o*px); float g=smoothstep(length(o)-1.5,length(o)+.5,q.a*k); s+=q*g; w+=g; } gl_FragColor=s/w; }`, { t: V(acum.texture), px: V(new T.Vector2(1 / W, 1 / H)), k: V(0.2) });
    const mB = paso(`varying vec2 v; uniform sampler2D t; uniform vec2 px; uniform float u; vec3 s(vec2 o){ vec3 c=texture2D(t,v+o*px).rgb; return u>0.?c/(1.+max(c.r,max(c.g,c.b))*.12):c; } void main(){ vec3 c=s(vec2(0))*.125; c+=(s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)))*.125; c+=(s(vec2(-2,0))+s(vec2(2,0))+s(vec2(0,-2))+s(vec2(0,2)))*.0625; c+=(s(vec2(-2,-2))+s(vec2(2,-2))+s(vec2(-2,2))+s(vec2(2,2)))*.03125; gl_FragColor=vec4(u>0.?max(c-vec3(.0),0.):c,1.); }`, { t: V(null), px: V(new T.Vector2()), u: V(0) });
    const mS2 = paso(`varying vec2 v; uniform sampler2D t,b; uniform vec2 px; uniform float r; vec3 s(vec2 o){ return texture2D(t,v+o*px).rgb; } void main(){ vec3 c=s(vec2(0))*4.+(s(vec2(-1,0))+s(vec2(1,0))+s(vec2(0,-1))+s(vec2(0,1)))*2.+s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)); gl_FragColor=vec4(texture2D(b,v).rgb+c/16.*r,1.); }`, { t: V(null), b: V(null), px: V(new T.Vector2()), r: V(1) });
    const uF = { t: V(limpio.texture), b: V(niv[0][1].texture), uExp: V(1), uHalo: V(0.06), uCon: V(1.2), uSat: V(1.2), uSom: V(new T.Color(1, 1, 1)), uLuz: V(new T.Color(1, 1, 1)), uGra: V(0.018), uVin: V(0.35), uSem: V(0), px: V(new T.Vector2(1 / W, 1 / H)), uNit: V(0.22), uFun: V(1), asp: V(W / H) };
    const mF = paso(`precision highp float; varying vec2 v; uniform sampler2D t,b; uniform float uExp,uHalo,uCon,uSat,uGra,uVin,uSem,uNit,uFun,asp; uniform vec3 uSom,uLuz; uniform vec2 px;` + E.GLSL_RUIDO + `
      vec3 agx(vec3 c){ const mat3 A=mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956); const mat3 B=mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187);
        const mat3 I=mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859);
        const mat3 O=mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405);
        c=I*(A*c); c=clamp((log2(max(c,1e-10))+12.47393)/16.5,0.,1.); vec3 x2=c*c,x4=x2*x2; c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;
        float l=dot(c,vec3(.2126,.7152,.0722)); c=pow(max(c,0.),vec3(uCon)); l=dot(c,vec3(.2126,.7152,.0722)); c=l+uSat*(c-l); c=O*c; c=pow(max(c,0.),vec3(2.2)); return clamp(B*c,0.,1.); }
      vec3 leer(vec2 u){ vec2 c=(u-.5); float k=dot(c,c)*.0035; return vec3(texture2D(t,u+c*k).r,texture2D(t,u).g,texture2D(t,u-c*k).b); }
      void main(){ vec2 u=vec2(v.x,1.-v.y); vec3 c=leer(u); vec3 n=(texture2D(t,u+vec2(px.x,0)).rgb+texture2D(t,u-vec2(px.x,0)).rgb+texture2D(t,u+vec2(0,px.y)).rgb+texture2D(t,u-vec2(0,px.y)).rgb)*.25; c=max(c+(c-n)*uNit*min(1.,1.5/(1.+max(n.r,max(n.g,n.b))*3.)),0.);
        vec3 h=texture2D(b,u).rgb/5.; c=mix(c,h*vec3(1.05,1.,.97),uHalo); vec2 q=(u-.5)*vec2(asp,1.)*1.25; c*=mix(1.,smoothstep(1.05,.15,length(q)),uVin); c=agx(c*uExp);
        float l=dot(c,vec3(.2126,.7152,.0722)); c*=mix(uSom,vec3(1.),smoothstep(0.,.35,l)); c*=mix(vec3(1.),uLuz,smoothstep(.25,.9,l));
        vec3 s=mix(c*12.92,1.055*pow(max(c,vec3(1e-6)),vec3(1./2.4))-.055,step(.0031308,c)); float g=h12(gl_FragCoord.xy+uSem*71.3)+h12(gl_FragCoord.yx*1.3+uSem*37.1)-1.; s+=g*uGra*(1.-.6*l); gl_FragColor=vec4(clamp(s,0.,1.)*uFun,1.); }`, uF);
    const est = { R, cam, luces, sol, cie, reb, rel, pts, domo, W, H, toma, espejo, uC, uF, uA, espejos: [] };
    const tmp = new T.Vector3(), dq = new T.Vector3(), bx = new T.Vector3(), by = new T.Vector3(), P0 = new T.Matrix4(), VP = new T.Matrix4();
    est.radiancia = (d, L) => { const h = Math.max(d.y, 0), k = Math.pow(h, 0.55), s = Math.max(d.dot(uC.uSolDir.value), 0), g = L.halo * (0.1 * s ** 6 + 0.22 * s ** 40) , f = (i) => L.horizonte[i] * (1 - k) + L.cenit[i] * k + L.solCol[i] * g; return [f(0), f(1), f(2)]; };
    est.aplicarLuz = (L) => {
      const set = (u, a) => u.value.setRGB(a[0], a[1], a[2]); set(uC.uCenit, L.cenit); set(uC.uHoriz, L.horizonte); set(uC.uSuelo, L.suelo); set(uC.uSolCol, L.solCol); set(uC.uNubeCol, L.nubeCol); uC.uCielo.value.set(L.halo, L.nubes, L.estrellas, 0); uC.uSolDir.value.set(...L.solDir).normalize();
      set(uA.uNieCol, L.nieblaCol); uA.uNie.value.set(L.niebla, L.nieblaCaida, L.nieblaBase, L.nieblaMax); uA.uRay.value = L.rayos;
      uF.uExp.value = L.exposicion; uF.uCon.value = L.contraste * 1.1; uF.uSat.value = L.saturacion * 1.1; uF.uHalo.value = L.resplandor; uF.uVin.value = L.vineta; set(uF.uSom, L.tinteSombra); set(uF.uLuz, L.tinteLuz); uF.uGra.value = L.grano; est.L = L;
    };
    // coloca una luz direccional con su mapa de sombras centrado en el foco
    const poner = (l, d, c, r, alto) => { l.target.position.copy(c); l.position.copy(c).addScaledVector(d, alto); l.updateMatrixWorld(); l.target.updateMatrixWorld(); const s = l.shadow && l.castShadow ? l.shadow.camera : null; if (s && (s.right !== r || s.far !== alto * 2)) { s.left = s.bottom = -r; s.right = s.top = r; s.near = 0.5; s.far = alto * 2; s.updateProjectionMatrix(); } };
    est.cuadro = function (t, N, escena, animar, camara, fps) {
      const L = est.L; R.setRenderTarget(acum); R.setClearColor(0, 0); R.clear(true, false, false); uA.uPeso.value = 1 / N; let foco = null, cocK = 0;
      for (let s = 0; s < N; s++) {
        const i = s + 1, u1 = halton(i, 2), u2 = halton(i, 3), u3 = halton(i, 5), u4 = halton(i, 7), u5 = halton(i, 11), u6 = halton(i, 13), u7 = halton(i, 17), u8 = halton(i, 19); const ts = t + ((((s * 0.754877) % 1) - 0.5) * 0.5) / fps;
        animar(ts, s); const C = camara(ts); cam.fov = C.fov; cam.near = C.cerca || 0.05; cam.far = 400; cam.position.set(...C.pos); cam.up.set(Math.sin(C.giro || 0), Math.cos(C.giro || 0), 0); cam.lookAt(...C.mira); cam.updateMatrixWorld(true); cam.updateProjectionMatrix(); foco = C.foco ? tmp.set(...C.foco).clone() : new T.Vector3(...C.mira);
        const F = Math.max(0.15, dq.copy(foco).sub(cam.position).dot(cam.getWorldDirection(bx))), th = Math.tan((C.fov * Math.PI) / 360), ap = C.lente || 0; // radio de la lente en metros
        bx.setFromMatrixColumn(cam.matrixWorld, 0); by.setFromMatrixColumn(cam.matrixWorld, 1); const ra = Math.sqrt(u1), an = u2 * Math.PI * 2, dx = ra * Math.cos(an) * ap, dy = ra * Math.sin(an) * ap; cam.position.addScaledVector(bx, dx).addScaledVector(by, dy); cam.updateMatrixWorld(true);
        const e = cam.projectionMatrix.elements; e[8] += -e[0] * dx / F * 1 + ((u3 - 0.5) * 2) / W; e[9] += -e[5] * dy / F * 1 + ((u4 - 0.5) * 2) / H; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cocK = (ap * e[5] * H) / 2 / F; uA.uFoco.value.set(cocK, F, 0, 0);
        const cen = C.sombra ? new T.Vector3(...C.sombra.c) : foco, rs = C.sombra ? C.sombra.r : 12;
        dq.copy(uC.uSolDir.value); by.set(0, 1, 0).cross(dq).normalize(); if (by.lengthSq() < 0.5) by.set(1, 0, 0); bx.crossVectors(dq, by); const rr = Math.sqrt(u5) * L.solDisco, aa = u6 * Math.PI * 2; dq.addScaledVector(by, Math.cos(aa) * rr).addScaledVector(bx, Math.sin(aa) * rr).normalize(); poner(sol, dq, cen, rs, 60); sol.color.setRGB(...L.solCol); sol.intensity = L.solFuerza * Math.PI;
        const cz = 1 - ((s + 0.5) / N) * 0.97, sz = Math.sqrt(1 - cz * cz), ph = s * 2.399963 + 0.4; dq.set(Math.cos(ph) * sz, cz, Math.sin(ph) * sz); const rd = est.radiancia(dq, L); poner(cie, dq, cen, rs * 0.85, 60); cie.color.setRGB(...rd); cie.intensity = 2 * Math.PI * L.cieloFuerza;
        const c2 = 0.12 + 0.88 * u7, s2 = Math.sqrt(1 - c2 * c2), p2 = u8 * Math.PI * 2; dq.set(Math.cos(p2) * s2, -c2, Math.sin(p2) * s2); poner(reb, dq, cen, rs * 0.7, 40); reb.color.setRGB(...L.rebote); reb.intensity = 2 * Math.PI * L.reboteFuerza;
        const r3 = C.relleno || L.relleno; dq.set(...r3.dir).applyQuaternion(cam.quaternion).normalize(); poner(rel, dq, cen, 1, 20); rel.color.setRGB(...r3.color); rel.intensity = r3.fuerza * 1.3 * Math.PI;
        const LL = L.lamparas || []; for (let k = 0; k < 4; k++) { const p = pts[k]; if (!LL.length) { p.intensity = 0; continue; } const q = LL.length <= 4 ? LL[k] : LL[(s * 4 + k) % LL.length]; if (!q) { p.intensity = 0; continue; } const f = LL.length <= 4 ? 1 : LL.length / 4, g = typeof q.pos === "function" ? q.pos(ts) : q.pos, rj = q.radio || 0.08; p.position.set(g[0] + (halton(i, 2 + 0) - 0.5) * 2 * rj, g[1] + (halton(i, 3) - 0.5) * 2 * rj, g[2] + (halton(i, 5) - 0.5) * 2 * rj); p.color.setRGB(...q.color); p.intensity = (typeof q.fuerza === "function" ? q.fuerza(ts) : q.fuerza) * f; p.distance = q.alcance || 0; }
        for (let k = 0; k < NL; k++) { const q = LL.filter((x) => x.bruma)[k]; if (q) { const g = typeof q.pos === "function" ? q.pos(ts) : q.pos, f = (typeof q.fuerza === "function" ? q.fuerza(ts) : q.fuerza) * q.bruma * 0.08; uA.uLP.value[k].set(...g); uA.uLC.value[k].set(q.color[0] * f, q.color[1] * f, q.color[2] * f); } else uA.uLC.value[k].set(0, 0, 0); }
        R.shadowMap.autoUpdate = true; for (const m of est.espejos) if (m.malla.parent && m.malla.visible) reflejar(m, escena, s);
        R.setRenderTarget(toma); R.setClearColor(0, 1); R.clear(true, true, false); R.render(escena, cam);
        VP.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).invert(); uA.iVP.value.copy(VP); uA.uCam.value.copy(cam.position); uA.tS.value = sol.shadow.map.texture; uA.mS.value.copy(sol.shadow.matrix); uA.uSolL.value.setRGB(...L.solCol).multiplyScalar(L.solFuerza); uA.uSem.value = s; pasar(mA, acum);
        if (!escena.userData.lista) escena.userData.lista = true;
      }
      mR.uniforms.k.value = N > 1 ? (N < 80 ? 2.9 : 1.9) / Math.sqrt(N) : 0; pasar(mR, limpio);
      let src = limpio, w = W, h = H; for (let i = 0; i < niv.length; i++) { mB.uniforms.t.value = src.texture; mB.uniforms.px.value.set(1 / w, 1 / h); mB.uniforms.u.value = i === 0 ? 1 : 0; pasar(mB, niv[i][0]); src = niv[i][0]; w = src.width; h = src.height; }
      let ant = niv[niv.length - 1][0]; for (let i = niv.length - 2; i >= 0; i--) { mS2.uniforms.t.value = ant.texture; mS2.uniforms.b.value = niv[i][0].texture; mS2.uniforms.px.value.set(1 / ant.width, 1 / ant.height); mS2.uniforms.r.value = 0.92; pasar(mS2, niv[i][1]); ant = niv[i][1]; }
      uF.uSem.value = Math.round(t * fps) % 97; pasar(mF, sal); R.setRenderTarget(null); R.info.reset();
    };
    // reflejo plano (agua, calle mojada): la escena vista desde abajo del suelo
    const cR = new T.PerspectiveCamera(), pl = new T.Plane(), q4 = new T.Vector4(), cp = new T.Vector4(), nW = new T.Vector3(0, 1, 0), pos = new T.Vector3(), mir = new T.Vector3(), up2 = new T.Vector3();
    function reflejar(m) {
      const y = m.y; pos.copy(cam.position); pos.y = 2 * y - pos.y; mir.set(0, 0, -1).applyQuaternion(cam.quaternion).add(cam.position); mir.y = 2 * y - mir.y; cR.position.copy(pos); cR.up.set(0, 1, 0).applyQuaternion(cam.quaternion).reflect(nW); cR.lookAt(mir); cR.near = cam.near; cR.far = cam.far; cR.updateMatrixWorld(); cR.matrixWorldInverse.copy(cR.matrixWorld).invert(); cR.projectionMatrix.copy(cam.projectionMatrix); cR.projectionMatrix.elements[8] *= -1;
      m.mat.uniforms_.uMR.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(cR.projectionMatrix).multiply(cR.matrixWorldInverse);
      pl.setFromNormalAndCoplanarPoint(nW, tmp.set(0, y + 0.004, 0)); pl.applyMatrix4(cR.matrixWorldInverse); cp.set(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant); const p = cR.projectionMatrix, e = p.elements; q4.x = (Math.sign(cp.x) + e[8]) / e[0]; q4.y = (Math.sign(cp.y) + e[9]) / e[5]; q4.z = -1; q4.w = (1 + e[10]) / e[14]; cp.multiplyScalar(2 / cp.dot(q4)); e[2] = cp.x; e[6] = cp.y; e[10] = cp.z + 1; e[14] = cp.w; cR.projectionMatrixInverse.copy(p).invert();
      m.malla.visible = false; if (m.fuera) m.fuera.forEach((o) => (o.visible = false)); R.setRenderTarget(espejo); R.setClearColor(0, 1); R.clear(true, true, false); R.render(m.escena, cR); R.shadowMap.autoUpdate = false; m.malla.visible = true; if (m.fuera) m.fuera.forEach((o) => (o.visible = true)); m.mat.uniforms_.tMR.value = espejo.texture;
    }
    const buf = new Uint8Array(W * H * 4); est.leer = () => { R.readRenderTargetPixels(sal, 0, 0, W, H, buf); return buf; };
    // reflejos del entorno (ojos, vidrio, metal): se fotografía el lugar en 360° una vez
    const pm = new T.PMREMGenerator(R); est.entorno = (escena, p, ocultar) => { const crt = new T.WebGLCubeRenderTarget(256, { type: T.HalfFloatType, generateMipmaps: false }), cc = new T.CubeCamera(0.1, 400, crt); cc.position.set(...p); ocultar.forEach((o) => (o.visible = false)); const c = new T.Vector3(...p); poner(sol, uC.uSolDir.value, c, 25, 60); sol.color.setRGB(...est.L.solCol); sol.intensity = est.L.solFuerza * Math.PI; poner(cie, dq.set(0.2, 1, 0.3).normalize(), c, 25, 60); const rd = est.radiancia(dq, est.L); cie.color.setRGB(...rd); cie.intensity = 5 * est.L.cieloFuerza; poner(reb, dq.set(0, -1, 0.1).normalize(), c, 20, 40); reb.color.setRGB(...est.L.rebote); reb.intensity = 4 * est.L.reboteFuerza; rel.intensity = 1.2 * est.L.cieloFuerza * rd[1]; pts.forEach((x) => (x.intensity = 0)); cc.update(R, escena); ocultar.forEach((o) => (o.visible = true)); const env = pm.fromCubemap(crt.texture).texture; crt.dispose(); return env; };
    return est;
  };
})();
