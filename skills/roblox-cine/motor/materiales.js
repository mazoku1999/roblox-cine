/* MATERIALES — un material "universal" con micro-texturas procedurales (tela, punto, mezclilla, corteza, ladrillo, madera…)
   elegidas por vértice, piel con luz que penetra, pelo con brillo en franja, ojos con córnea, vidrio y suelo mojado. */
(function () {
  const E = EST, T = E.T, C = T.ShaderChunk, V = (v) => ({ value: v });
  E.TIPO = { liso: 0, tela: 1, punto: 2, mezclilla: 3, corteza: 4, concreto: 5, ladrillo: 6, madera: 7, asfalto: 8, piel: 9, hoja: 10, metal: 11, charol: 12, teja: 13, piedra: 14, cuero: 15, tierra: 16, cuadros: 17, rayas: 18, lunares: 19, flores: 20 };
  const U = (E.U = { uT: V(0), uViento: V(new T.Vector4(0.8, 0.6, 0.04, 0)), uEmi: V(1), uEnv: V(1), uCaus: V(0) });
  const VIENTO = `uniform float uT; uniform vec4 uViento; vec3 viento(vec3 p,float f){ float r=sin(dot(p.xz,uViento.xy)*.45-uT*1.5)*.5+.5; float g=sin(uT*2.3+p.x*1.9+p.z*1.3)*.5+sin(uT*4.1+p.z*3.1+p.y*2.3)*.35; return (vec3(uViento.x,0.,uViento.y)*(r*1.3+g*.5)+vec3(g*.35,-.25*r,-g*.3))*f*uViento.z; }\n`;
  C.project_vertex = `
  #ifdef EST_V
    vec4 mundoP=vec4(transformed,1.);
    #ifdef USE_INSTANCING
      mundoP=instanceMatrix*mundoP;
    #endif
    mundoP=modelMatrix*mundoP; mundoP.xyz+=viento(mundoP.xyz,aDat.y); vec4 mvPosition=viewMatrix*mundoP;
  #else
    vec4 mvPosition=vec4(transformed,1.);
    #ifdef USE_INSTANCING
      mvPosition=instanceMatrix*mvPosition;
    #endif
    mvPosition=modelViewMatrix*mvPosition;
  #endif
  gl_Position=projectionMatrix*mvPosition;`;
  C.worldpos_vertex = `
  #ifdef EST_V
    vec4 worldPosition=mundoP;
  #elif defined(USE_ENVMAP)||defined(DISTANCE)||defined(USE_SHADOWMAP)||defined(USE_TRANSMISSION)||NUM_SPOT_LIGHT_COORDS>0
    vec4 worldPosition=vec4(transformed,1.);
    #ifdef USE_INSTANCING
      worldPosition=instanceMatrix*worldPosition;
    #endif
    worldPosition=modelMatrix*worldPosition;
  #endif`;
  // el ambiente difuso lo da el cielo muestreado; el mapa de entorno solo aporta reflejos nítidos
  C.lights_fragment_maps = `
  #if defined(USE_ENVMAP)&&defined(RE_IndirectSpecular)
    float gNit=smoothstep(.5,.12,material.roughness);
    if(gNit>0.) radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*gNit;
    #ifdef USE_CLEARCOAT
      clearcoatRadiance+=getIBLRadiance(geometryViewDir,geometryClearcoatNormal,material.clearcoatRoughness);
    #endif
  #endif`;
  const a = C.lights_physical_pars_fragment, i0 = a.indexOf("void RE_Direct_Physical"), i1 = a.indexOf("void RE_IndirectDiffuse_Physical");
  C.lights_physical_pars_fragment = a.slice(0, i0) + `
  float gPiel=0.,gHoja=0.,gPelusa=0.,gPelo=0.; vec3 gHojaCol=vec3(1.),gFibra=vec3(0.,1.,0.),gBrillo=vec3(.1); int gLuz=0;
  void RE_Direct_Physical(const in IncidentLight directLight,const in vec3 geometryPosition,const in vec3 geometryNormal,const in vec3 geometryViewDir,const in vec3 geometryClearcoatNormal,const in PhysicalMaterial material,inout ReflectedLight reflectedLight){
    int k=gLuz-NUM_POINT_LIGHTS; gLuz++; bool amb=k==1||k==2; float nl=dot(geometryNormal,directLight.direction); float dotNL=saturate(nl); vec3 irr=dotNL*directLight.color; vec3 dif=irr;
    if(gPiel>0.){ vec3 w=pow(vec3(dotNL+1e-4),vec3(.72,1.02,1.12)); dif=mix(irr,directLight.color*w*vec3(1.04,.99,.97),gPiel); }
    if(gPelusa>0.){ float f=pow(1.-saturate(dot(geometryNormal,geometryViewDir)),2.5); dif*=1.+gPelusa*f*1.6; }
    if(gHoja>0.) reflectedLight.directDiffuse+=saturate(-nl)*directLight.color*gHoja*BRDF_Lambert(material.diffuseColor*gHojaCol);
    if(gPelo>0.){ vec3 H=normalize(directLight.direction+geometryViewDir); float th=dot(gFibra,H); float s=sqrt(max(0.,1.-th*th)); float th2=th+.12; float s2=sqrt(max(0.,1.-th2*th2)); float m=smoothstep(-.35,.35,nl); if(!amb) reflectedLight.directSpecular+=directLight.color*m*(pow(s,120.)*mix(gBrillo,material.diffuseColor*3.,.6)*.3+pow(s2,20.)*material.diffuseColor*.6)*.24; dif*=mix(1.,smoothstep(-.1,1.,sqrt(max(0.,1.-pow(dot(gFibra,directLight.direction),2.)))),.35); }
    #ifdef USE_CLEARCOAT
      float ncc=saturate(dot(geometryClearcoatNormal,directLight.direction)); if(!amb) clearcoatSpecularDirect+=ncc*directLight.color*BRDF_GGX_Clearcoat(directLight.direction,geometryViewDir,geometryClearcoatNormal,material);
    #endif
    float sp=amb?smoothstep(.12,.5,material.roughness):1.; if(gPelo<=0.) reflectedLight.directSpecular+=irr*sp*min(BRDF_GGX(directLight.direction,geometryViewDir,geometryNormal,material),vec3(12.));
    reflectedLight.directDiffuse+=dif*BRDF_Lambert(material.diffuseColor);
  }
  ` + a.slice(i1);
  const CAB_V = VIENTO + `attribute vec4 aDat; flat varying vec4 vDat; varying float vRug,vEmi; varying vec3 vOb,vNo,vMu;\n`;
  const CUER_V = `vDat=aDat; vRug=aDat.x; vEmi=aDat.z; vOb=position; vNo=normal;\n`;
  const CAB_F = E.GLSL_RUIDO + `flat varying vec4 vDat; varying float vRug,vEmi; varying vec3 vOb,vNo,vMu; uniform float uT; uniform float uCaus; uniform float uEmi; uniform vec3 uCol2; uniform float uEsc;
  vec2 plano(vec3 p,vec3 n){ n=abs(n); return n.z>=n.x&&n.z>=n.y?p.xy:(n.x>=n.y?p.zy:p.xz); }
  vec3 relieve(vec3 pos,vec3 N,float h,float fd){ vec3 sx=dFdx(pos),sy=dFdy(pos); vec3 r1=cross(sy,N),r2=cross(N,sx); float det=dot(sx,r1)*fd; vec3 g=sign(det)*(dFdx(h)*r1+dFdy(h)*r2); return normalize(abs(det)*N-g); }
  float gH=0.; float gR=0.; float gMet=0.;
  void textura(inout vec3 c,float tipo){ int t=int(tipo+.5); if(t==0) return; vec3 p=vOb*uEsc; vec3 n=normalize(vNo); vec2 q=plano(p,n); float fw=length(fwidth(p))+1e-6;
    #define VIS(per) smoothstep((per)*.6,(per)*.12,fw)
    if(t==1||t==17||t==18||t==19||t==20){ float per=.0032; vec2 a=q/per*3.14159; gH+=.00035*(sin(a.x)*cos(a.y*.5)+sin(a.y)*cos(a.x*.5))*VIS(per); c*=.94+.12*rv(p*38.); gH+=.0011*rv(p*26.);
      if(t==17){ vec2 g=abs(fract(q/.085)-.5); float x=smoothstep(.27,.25,g.x),y=smoothstep(.27,.25,g.y); vec3 o=uCol2; c=mix(c,o,x*.55); c=mix(c,o*.6,y*.5); c=mix(c,vec3(.85,.8,.7),step(.485,max(g.x,g.y))*.5); }
      if(t==18){ c=mix(c,uCol2,smoothstep(.22,.24,abs(fract(p.y/.062)-.5))); }
      if(t==19){ vec2 g=q/.05; g.x+=.5*mod(floor(g.y),2.); g=fract(g)-.5; c=mix(uCol2,c,smoothstep(.2,.23,length(g))); }
      if(t==20){ vec2 g=q/.075; vec2 id=floor(g); float r=h12(id); g=fract(g)-.5; g+=(vec2(h12(id+3.),h12(id+7.))-.5)*.35; float an=atan(g.y,g.x)+r*6.; float l=length(g); float pe=.17+.07*cos(an*5.); vec3 fc=r<.5?uCol2:mix(uCol2,vec3(1.,.85,.3),.7); c=mix(fc,c,smoothstep(pe-.015,pe+.015,l)); c=mix(vec3(1.,.75,.2),c,smoothstep(.05,.065,l)); } }
    else if(t==2){ float s=.0125; vec2 a=q/s; float f=fract(a.x)-.5; float y=a.y+abs(f)*1.1; float v=abs(fract(y)-.5); float h=(1.-smoothstep(.1,.5,v))*(1.-smoothstep(.25,.52,abs(abs(f)-.25)*2.)); gH+=.0032*h*VIS(s*1.3); c*=mix(.93,.55+.6*h,VIS(s*1.3)); c*=.92+.16*rv(p*60.); gH+=.0022*rv(p*20.); }
    else if(t==3){ float s=.0035; float d=fract((q.x+q.y)/s); gH+=.00045*smoothstep(.2,.5,abs(d-.5))*VIS(s); float g=rv(p*vec3(140.,30.,140.)); c*=.78+.36*g; c=mix(c,c*1.7+.02,.3*smoothstep(.45,.8,fb(p*6.))); gH+=.0016*fb(p*15.); }
    else if(t==4){ vec3 k=p*vec3(9.,1.5,9.); float w=fb(k*1.3+fb(p*2.)*2.); float r=1.-abs(w*2.-1.); r=pow(r,2.2); gH+=.035*(1.-r)+.012*fb(p*22.); c*=.42+.95*(1.-r); c=mix(c,vec3(.10,.16,.035),smoothstep(.52,.68,fb(p*1.1+9.))*smoothstep(3.4,.2,p.y)*.8); }
    else if(t==5){ float f=fb(p*3.); gH+=.0035*fb(p*28.)+.0015*rv(p*120.); c*=.82+.36*f; c*=1.-.16*smoothstep(.5,.8,fb(p*vec3(2.5,.35,2.5)+3.)); }
    else if(t==6){ vec2 b=q/vec2(.23,.076); b.x+=.5*mod(floor(b.y),2.); vec2 id=floor(b),f=fract(b); vec2 e=min(f,1.-f)*vec2(.23,.076); float m=smoothstep(.004,.009,min(e.x,e.y)); float r=h12(id+17.); vec3 bc=c*(.62+.62*r); bc=mix(bc,bc*vec3(.7,.62,.6),step(.86,h12(id+5.))); bc*=.8+.4*fb(p*14.); c=mix(vec3(.40,.37,.33)*(.7+.4*fb(p*9.)),bc,m); gH+=.009*m*(.8+.3*r)+.003*fb(p*40.)*m; gR=mix(.05,-.05,m); }
    else if(t==7){ float g=fb(vec3(q.x*2.,q.y*26.,1.)+fb(p*1.6)*1.5); gH+=.0022*g; c*=.68+.62*g; c*=.9+.2*rv(vec3(q.x*9.,q.y*160.,2.)); }
    else if(t==8){ float g=rv(p*170.),b=fb(p*1.1); gH+=.0035*g*VIS(.012)+.004*fb(p*20.); c*=.72+.4*b+.22*(g-.5); c+=step(.93,g)*.035*VIS(.012); }
    else if(t==9){ float g=rv(p*260.); gH+=.00022*g*VIS(.008)+.0009*rv(p*30.); c*=.97+.06*rv(p*16.); }
    else if(t==10){ c*=.8+.4*rv(p*30.); }
    else if(t==11){ gMet=1.; gH+=.0004*rv(p*90.); }
    else if(t==13){ vec2 b=q/vec2(.17,.13); b.x+=.5*mod(floor(b.y),2.); vec2 id=floor(b),f=fract(b); gH+=.02*(1.-f.y)*smoothstep(0.,.1,min(f.x,1.-f.x)); c*=.6+.6*h12(id); c*=.6+.4*smoothstep(0.,.25,f.y); }
    else if(t==14){ vec2 b=q/vec2(.46,.26); b.x+=.37*h12(vec2(floor(b.y),3.))+.5*mod(floor(b.y),2.); vec2 id=floor(b),f=fract(b); vec2 e=min(f,1.-f)*vec2(.46,.26); float m=smoothstep(.006,.02,min(e.x,e.y)+.006*(rv(p*24.)-.5)); c*=mix(.42,.72+.5*h12(id+9.),m); c*=.8+.4*fb(p*8.); gH+=.016*m+.008*fb(p*16.); }
    else if(t==15){ gH+=.0014*fb(p*70.); c*=.85+.3*fb(p*12.); }
    else if(t==16){ float f=fb(p*2.3); gH+=.03*fb(p*7.)+.008*rv(p*60.); c*=.55+.9*f; c*=.85+.3*rv(p*45.); }
  }\n`;
  const armar = (m, def, extraV, extraF, uni) => { m.defines = Object.assign(m.defines || {}, { EST_V: 1 }, def || {}); const u = Object.assign({ uCol2: V(new T.Color(1, 1, 1)), uEsc: V(1) }, uni || {}); m.uniforms_ = u; m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, U, u); s.vertexShader = CAB_V + (extraV?.cab || "") + s.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\n" + CUER_V + (extraV?.cuerpo || "")).replace("#include <worldpos_vertex>", "#include <worldpos_vertex>\n vMu=mundoP.xyz;" + (extraV?.fin || ""));
      s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + CAB_F + (extraF?.cab || "")).replace("#include <color_fragment>", "#include <color_fragment>\n" + (extraF?.color || "textura(diffuseColor.rgb,vDat.w);")).replace("#include <roughnessmap_fragment>", "float roughnessFactor=clamp(roughness*vRug+gR,.04,1.);" + (extraF?.rug || "")).replace("#include <metalnessmap_fragment>", "float metalnessFactor=max(metalness,gMet);")
        .replace("#include <normal_fragment_maps>", "#include <normal_fragment_maps>\n normal=relieve(-vViewPosition,normal,gH,1.);" + (extraF?.normal || "")).replace("#include <emissivemap_fragment>", "totalEmissiveRadiance+=diffuseColor.rgb*vEmi*uEmi; diffuseColor.rgb*=1.-.9*min(1.,vEmi*uEmi); if(uCaus>0.){ vec3 wp=(inverse(viewMatrix)*vec4(-vViewPosition,1.)).xyz; vec2 q=wp.xz*1.7+wp.y*.5; float a=1.-abs(2.*rv(vec3(q,uT*.45))-1.),b=1.-abs(2.*rv(vec3(q*1.35+7.,uT*.4+3.))-1.); float ca=pow(a,7.)+pow(b,7.)*.8; diffuseColor.rgb*=1.+uCaus*(ca*2.4-.45); }" + (extraF?.emi || "")).replace("#include <lights_physical_fragment>", "#include <lights_physical_fragment>\n" + (extraF?.luz || `int tp=int(vDat.w+.5); if(tp==9) gPiel=1.; if(tp==10){ gHoja=.75; gHojaCol=vec3(1.15,1.2,.5); } if((tp>=1&&tp<=3)||tp>=17){ gPelusa=1.; material.specularColor*=.35; } if(tp==4||tp==16) material.specularColor*=.4;`)); };
    m.customProgramCacheKey = () => JSON.stringify(m.defines) + (extraF?.id || "u") + (extraV?.id || ""); return m; };
  E.armar = armar;
  E.uber = (o = {}, uni, def) => armar(new T.MeshPhysicalMaterial(Object.assign({ vertexColors: true, roughness: 1, metalness: 0 }, o)), def, null, null, uni);
  // sombra con el mismo viento que la malla
  const sm1 = (skin) => { const m = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking, side: T.DoubleSide }); m.defines = { EST_V: 1 }; m.onBeforeCompile = (s) => { Object.assign(s.uniforms, U); s.vertexShader = VIENTO + "attribute vec4 aDat;\n" + s.vertexShader; }; m.customProgramCacheKey = () => "sombraV"; return m; }; E.matSombra = sm1();
  E.malla = (g, m, op = {}) => { const o = op.n ? new T.InstancedMesh(g, m, op.n) : op.piel ? new T.SkinnedMesh(g, m) : new T.Mesh(g, m); o.castShadow = op.sombra !== false; o.receiveShadow = true; o.customDepthMaterial = E.matSombra; if (op.n || op.piel) o.frustumCulled = false; return o; };
  // Pelo: brillo en franja a lo largo del mechón (uv.y va de raíz a punta) con estrías finas
  E.matPelo = (c, c2, brillo) => armar(new T.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.55, side: T.DoubleSide, specularIntensity: 0.4 }), { USE_UV: 1 }, { id: "pelo", cab: "attribute vec3 aFib; varying vec3 vFib;\n", cuerpo: "vFib=normalize(normalMatrix*aFib);\n" }, { id: "pelo", cab: "varying vec3 vFib; uniform vec3 uPelo,uPunta,uBrillo;\n", color: `float u0=vUv.x*3.2+vDat.x*37.; float ve=rv(vec3(u0,vUv.y*1.1,vDat.x*91.)); float es=rv(vec3(vUv.x*17.+vDat.x*9.,vUv.y*1.6,vDat.x*51.)); float es2=rv(vec3(vUv.x*64.,vUv.y*2.4,vDat.x*31.)); float k=smoothstep(.42,.72,ve*.6+es*.4); diffuseColor.rgb=mix(uPelo*(.62+.5*es),uPunta*(.75+.4*es),k)*vColor*(.8+.34*es2); diffuseColor.rgb*=mix(.62,1.,smoothstep(0.,.16,vUv.y)); gH+=.0007*es;`, rug: "roughnessFactor=.6;", luz: "gPelo=1.; gFibra=normalize(vFib); gFibra=normalize(gFibra+normal*(rv(vec3(vUv.x*40.,vUv.y*2.,3.))-.5)*.35); gBrillo=uBrillo;" }, { uPelo: V(new T.Color(...c)), uPunta: V(new T.Color(...(c2 || c))), uBrillo: V(new T.Color(...(brillo || [1, 0.93, 0.84]))) });
  E.matSimple = (o) => new T.MeshPhysicalMaterial(o);
  // Suelo mojado / agua: mezcla su color con el reflejo del lugar
  E.matReflejo = (o = {}) => { const u = { tMR: V(null), uMR: V(new T.Matrix4()), uCh: V(o.charcos ?? 0.5), uOn: V(o.ondas ?? 0.012), uFu: V(o.fuerza ?? 1), uAgua: V(o.agua ? 1 : 0), uCA: V(new T.Color(...(o.color || [0.02, 0.05, 0.05]))), uPaso: V(new T.Vector4(0, 0, 0, 0)), uLluvia: V(0) };
    return armar(new T.MeshPhysicalMaterial({ vertexColors: true, roughness: 1 }), { }, { id: "ref", cab: "varying vec4 vRf; uniform mat4 uMR;\n", fin: "vRf=uMR*mundoP;" }, { id: "ref", cab: "varying vec4 vRf; uniform sampler2D tMR; uniform float uCh,uOn,uFu,uAgua; uniform vec3 uCA; uniform vec4 uPaso; uniform float uLluvia; float gCh=0.; vec3 gRef=vec3(0.);\n vec2 anillos(vec2 p){ vec2 s=vec2(0.); for(int k=0;k<3;k++){ float e=6.+float(k)*3.7; vec2 g=p*e+float(k)*13.7; vec2 id=floor(g); float r=h12(id+float(k)*5.); float t=fract(uT*(1.1+r*.5)+r*7.); vec2 c=.5+(vec2(h12(id+floor(uT*(1.1+r*.5)+r*7.)),h12(id+9.+floor(uT*(1.1+r*.5)+r*7.)))-.5)*.4; vec2 d=fract(g)-c; float l=length(d); float w=sin((l-t*.5)*46.)*smoothstep(.09,.0,abs(l-t*.5))*(1.-t); s+=d/max(l,.02)*w; } return s; }\n", color: `textura(diffuseColor.rgb,vDat.w); { float m=fb(vMu*.55+2.)*.7+fb(vMu*2.1)*.3; gCh=uAgua>.5?1.:smoothstep(.62-uCh*.35,.68-uCh*.3,m); if(uAgua<.5) diffuseColor.rgb*=mix(.62,.42,gCh); else diffuseColor.rgb=uCA; if(uPaso.w>0.&&abs(vMu.x)<3.2&&vMu.y<.05){ float zz=abs(vMu.z-uPaso.x); float ba=smoothstep(uPaso.y*.5,uPaso.y*.5-.03,zz)*smoothstep(.27,.25,abs(fract(vMu.x/.95)-.5)); float de=smoothstep(.2,.62,fb(vMu*6.)*.6+rv(vMu*46.)*.4); float li=smoothstep(.06,.045,abs(vMu.x))*step(uPaso.z,abs(zz))*step(.45,fract(vMu.z/2.6)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.6,.55),max(ba,li)*(.35+.65*de)); } gH*=1.-gCh*.94; gR-=.25+gCh*.35; if(uAgua>.5) gR=-.9; }`,
      normal: ``, emi: `{ vec3 vd=normalize(cameraPosition-vMu); vec2 q=vMu.xz; vec3 r3=vec3(h12(gl_FragCoord.xy+fract(vRf.x*7.13)*91.),h12(gl_FragCoord.yx+fract(vRf.y*9.71)*77.),0.); float seco=1.-gCh; vec2 o=vec2(rv(vec3(q*(uAgua>.5?3.:9.),uT*(uAgua>.5?.7:.2)))-.5,rv(vec3(q*(uAgua>.5?3.:9.)+31.,uT*(uAgua>.5?.7:.2)))-.5)*uOn*2.; o+=(vec2(rv(vec3(q*1.1,uT*.4)),rv(vec3(q*1.1+9.,uT*.4)))-.5)*uOn*2.; o+=(r3.xy-.5)*vec2(.05,.2)*seco; if(uLluvia>0.) o+=anillos(q)*.02*uLluvia*(.25+gCh*.75); vec2 u=vRf.xy/vRf.w+o; vec3 rf=min(texture2D(tMR,clamp(u,.002,.998)).rgb,vec3(30.)); float fr=.03+.97*pow(1.-max(vd.y,0.),5.); fr=mix(fr*.55+.02,fr+.05,gCh); totalEmissiveRadiance+=rf*clamp(fr*uFu,0.,1.); }` }, u); };
})();
