"""Dibujante CUDA: recibe las órdenes grabadas por graba.js y las ejecuta solo con cálculo, sin OpenGL ni Vulkan."""
import os, sys, json, struct, time, ctypes as C, hashlib, numpy as np
import subprocess, pickle
import glsl
RAPIDO = True; AQUI = os.path.dirname(os.path.abspath(__file__)); u32 = C.c_uint32; i32 = C.c_int32; ptr = C.c_uint64
class Rg(C.Structure): _fields_ = [(k, i32) for k in 'x0 y0 x1 y1 vx vy vw vh W H'.split()]
class Sal(C.Structure): _fields_ = [('zb', ptr), ('W', i32), ('modo', i32), ('q', ptr), ('nq', ptr), ('maxq', u32)]
class V4(C.Structure): _fields_ = [(k, C.c_float) for k in 'xyzw']
DIB = np.dtype([('idx', 'u8'), ('ity', 'u4'), ('n', 'u4'), ('ini', 'u4'), ('inst', 'u4'), ('vmin', 'u4'), ('vcnt', 'u4'), ('clip', 'u4'), ('var', 'u4'), ('uni', 'u4'), ('prog', 'u4'), ('fl', 'u4'), ('pf', 'f4'), ('pu', 'f4'), ('ntri', 'u4'), ('a', [('p', 'u8'), ('paso', 'u4'), ('info', 'u4')], 10)])
TEX = np.dtype([('p', 'u8'), ('w', 'i4'), ('h', 'i4'), ('fmt', 'i4'), ('niv', 'i4'), ('minl', 'i4'), ('magl', 'i4'), ('mipl', 'i4'), ('ws', 'i4'), ('wt', 'i4'), ('aniso', 'i4'), ('cubo', 'i4'), ('pad', 'i4'), ('off', 'u4', 16)])
assert DIB.itemsize == 224 and TEX.itemsize == 120
def clave(a):
    cod, nom, arq, cache = a; return os.path.join(cache, hashlib.sha1((cod + arq + 'cubin' + str(RAPIDO)).encode() + b''.join(open(os.path.join(AQUI, f), 'rb').read() for f in ('gl.h', 'prog.h'))).hexdigest() + '.cubin')
def compila(a):
    cod, nom, arq, cache = a; f = clave(a)
    if os.path.exists(f): return open(f, 'rb').read(), 0.
    t = time.time(); N = C.CDLL('libnvrtc.so.12'); h = C.c_void_p(); ops = [b'-std=c++17', b'-arch=' + arq.encode(), b'-I' + AQUI.encode(), b'-w'] + ([b'-use_fast_math'] if RAPIDO else [])
    N.nvrtcCreateProgram(C.byref(h), cod.encode(), nom.encode(), 0, None, None); r = N.nvrtcCompileProgram(h, len(ops), (C.c_char_p * len(ops))(*ops)); z = C.c_size_t()
    if r: N.nvrtcGetProgramLogSize(h, C.byref(z)); g = C.create_string_buffer(z.value); N.nvrtcGetProgramLog(h, g); return 'ERROR ' + nom + chr(10) + g.value.decode()[:3000], time.time() - t
    N.nvrtcGetCUBINSize(h, C.byref(z)); g = C.create_string_buffer(z.value); N.nvrtcGetCUBIN(h, g); b = g.raw; N.nvrtcDestroyProgram(C.byref(h))
    b = b[0] if isinstance(b, tuple) else b; os.makedirs(cache, exist_ok=True); open(f + '.t', 'wb').write(b); os.replace(f + '.t', f); return b, time.time() - t
def traba(a):
    p, arq, cache = a; c, inf = glsl.traduce(p); b, t = compila((c, f'p{p["id"]}.cu', arq, cache)); return p['id'], inf, b, t
class Obrero:
    """proceso aparte que traduce y compila; arranca antes de abrir CUDA porque después crear procesos es muy lento"""
    def __init__(s): s.p = subprocess.Popen([sys.executable, os.path.join(AQUI, 'rt.py'), 'obrero'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    def pide(s, x): b = pickle.dumps(x); s.p.stdin.write(struct.pack('<Q', len(b)) + b); s.p.stdin.flush(); return pickle.loads(s.p.stdout.read(struct.unpack('<Q', s.p.stdout.read(8))[0]))
class Dibujante:
    def __init__(s, cache='/tmp/cubin'):
        s.ob = Obrero(); import cupy as cp; s.cp = cp; d = cp.cuda.Device(); s.arq = 'sm_' + d.compute_capability; s.cache = cache; s.cu = C.CDLL('libcuda.so.1'); 
        b, t = s.ob.pide(('uno', (open(os.path.join(AQUI, 'comun.cu')).read(), 'comun.cu', s.arq, cache))); assert not isinstance(b, str), b
        s.m = cp.cuda.function.Module(); s.m.load(b); s.f = {k: s.m.get_function(k).ptr for k in 'k_tri k_tes k_cla k_par k_mez k_nor k_lim k_mip'.split()}
        s.progs = {}; s.dens = {}; s.tex = {}; s.zb = {}; s.buf = {}; s.par = {}; s.t = {}; s.MAXG = 2500000; s.MAXQ = 3000000
        s.gr = cp.zeros(s.MAXG * 72, 'u1'); s.cnt = cp.zeros(4, 'u8'); s.hist = cp.zeros(1024, 'u4'); s.cur = cp.zeros(1024, 'u4'); s.qa = cp.zeros(s.MAXQ * 32, 'u1'); s.qb = cp.zeros(s.MAXQ * 32, 'u1'); s.fr = None; s.cab = {}; s.clip = cp.zeros(0, 'f4'); s.var = cp.zeros(0, 'f4'); s.aviso = set()
    def lanza(s, f, n, args, bs=128):
        if n <= 0: return
        g = (n + bs - 1) // bs; P = (C.c_void_p * len(args))(*[C.cast(C.pointer(a), C.c_void_p) for a in args]); r = s.cu.cuLaunchKernel(C.c_void_p(f), g, 1, 1, bs, 1, 1, 0, C.c_void_p(0), P, None); assert r == 0, ('cuLaunchKernel', r)
        if s.depura:
            r = s.cu.cuCtxSynchronize(); s.cuenta[f] = s.cuenta.get(f, 0) + 1
            if r: print('FALLA', r, {v: k for k, v in s.f.items()}.get(f) or [(i, k) for i, p in s.progs.items() for k in ('vs', 'fs', 'full') if p[k] == f], 'n', n, s.donde); print([(type(a).__name__, getattr(a, 'value', None) if not isinstance(a, C.Structure) else [getattr(a, k[0]) for k in a._fields_]) for a in args]); print({k: (v['w'], v['h'], v['fmt'], v['p'].nbytes, hex(v['p'].data.ptr)) for k, v in list(s.tex.items())[:12]}); raise SystemExit('fin')
    def crono(s, k, t0): s.t[k] = s.t.get(k, 0) + time.time() - t0
    def programas(s, L):
        L = [p for p in L if p['id'] not in s.progs]
        if not L: return
        rs = s.ob.pide(('todos', [(p, s.arq, s.cache) for p in L]))
        for p, (_, inf, b, t) in zip(L, rs):
            if isinstance(b, str): print(b); raise SystemExit('no compiló ' + str(p['id']))
            m = s.cp.cuda.function.Module(); m.load(b); s.progs[p['id']] = dict(inf, m=m, vs=m.get_function('k_vs').ptr, fs=m.get_function('k_fs').ptr, full=m.get_function('k_lleno').ptr if inf['lleno'] else 0, i=len(s.dens)); s.dens[p['id']] = len(s.dens)
        print(f'compilados {len(L)} programas; suma {sum(r[3] for r in rs):.0f} s')
    def guarda(s, x, t, niv, f, w, h):
        niv, w, h = max(1, int(niv)), int(w), int(h)
        cp = s.cp
        if f in (0x81A6, 0x81A5, 0x8CAC, 0x1902): s.zb[x] = cp.full((h * w,), 2**64 - 1, 'u8'); s.tex[x] = dict(p=s.zb[x], w=w, h=h, fmt=6, niv=1, off=[0] * 16, cubo=0); return
        fm = {0x881A: 2, 0x8C43: 2, 0x8814: 3, 0x8058: 0, 0x1908: 0}.get(f)
        if fm is None: print('AVISO formato', hex(f)); fm = 0
        off = []; n = 0; c = 6 if t == 0x8513 else 1
        for l in range(niv): off.append(n); n += max(1, w >> l) * max(1, h >> l) * c
        s.tex[x] = dict(p=cp.zeros(n * {0: 4, 2: 8, 3: 16}[fm], 'u1'), w=w, h=h, fmt=fm, niv=niv, off=(off + [0] * 16)[:16], cubo=int(c == 6), srgb=f == 0x8C43)
    LUT = None
    def sube(s, x, c, l, X, Y, w, h, fm, ty, d):
        T = s.tex[x]; cp = s.cp; W, H = max(1, T['w'] >> l), max(1, T['h'] >> l); base = T['off'][l] + c * W * H
        if fm != 0x1908: print('AVISO subida', hex(fm), hex(ty)); return
        if ty == 0x1401:
            a = np.frombuffer(d, 'u1', w * h * 4).reshape(h, w, 4)
            if T['fmt'] == 2:
                if Dibujante.LUT is None: v = np.arange(256) / 255.; Dibujante.LUT = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4).astype('f2'), v.astype('f2')
                b = np.empty((h, w, 4), 'f2'); b[..., :3] = Dibujante.LUT[0 if T.get('srgb') else 1][a[..., :3]]; b[..., 3] = Dibujante.LUT[1][a[..., 3]]; a = b
            elif T['fmt'] == 3: a = (a / 255.).astype('f4')
        elif ty == 0x1406: a = np.frombuffer(d, 'f4', w * h * 4).reshape(h, w, 4); a = a.astype('f2') if T['fmt'] == 2 else a
        else: a = np.frombuffer(d, 'f2', w * h * 4).reshape(h, w, 4)
        px = {0: 4, 2: 8, 3: 16}[T['fmt']]; v = T['p'].reshape(-1, px); g = cp.asarray(np.ascontiguousarray(a).view('u1').reshape(h, w, px))
        if X == 0 and Y == 0 and w == W and h == H: v[base:base + W * H] = g.reshape(-1, px)
        else: v[base:base + W * H].reshape(H, W, px)[Y:Y + h, X:X + w] = g
    def tabla(s):
        n = max(s.N, max(s.tex, default=0) + 1); T = np.zeros(n, TEX)
        for x, t in s.tex.items():
            q = s.par.get(x, {}); r = T[x]; mn = q.get(0x2801, 9986); mg = q.get(0x2800, 9729); r['p'] = t['p'].data.ptr; r['w'], r['h'], r['fmt'] = t['w'], t['h'], t['fmt']; r['niv'] = t['niv'] if mn >= 9984 else 1; r['minl'] = mn in (9729, 9985, 9987); r['magl'] = mg == 9729; r['ws'], r['wt'] = q.get(0x2802, 10497), q.get(0x2803, 10497); r['aniso'] = int(q.get(0x84FE, 1)); r['cubo'] = t['cubo']; r['off'] = t['off']
        s.Tn = s.cp.asarray(T.view('u1').reshape(-1)); s.Tp = s.Tn.data.ptr
    def cuadro(s, b):
        cp = s.cp; t0 = time.time(); h = struct.unpack('8I', b[:32]); mv = memoryview(b); j = json.loads(bytes(mv[32:32 + h[1]])); o = 32 + h[2]; AN = j['AN']; toca0 = s.__dict__.get('N', 0) != j['N']; s.N = max(s.__dict__.get('N', 0), j['N'])
        DD = np.frombuffer(mv, 'u4', h[3] // 4, o).reshape(-1, AN); o += h[4]; UU = np.frombuffer(mv, 'f4', h[5] // 4, o); o += h[6]; BL = mv[o:o + h[7]]
        s.programas(j['progs']); s.crono('programas', t0); t1 = time.time(); ops = j['ops']; fin = []
        if h[7]: blob = cp.asarray(np.frombuffer(BL, 'u1')); base = blob.data.ptr
        toca = toca0; H = []
        for q in ops:
            k = q[0]
            if k == 'buf': s.buf[q[1]] = (base + q[3], blob)
            elif k == 'sto': s.guarda(q[1], *q[2:]); toca = True
            elif k == 'sub': s.sube(q[1], *q[2:10], BL[q[10]:]); toca = True
            elif k == 'par': s.par.setdefault(q[1], {})[q[2]] = q[3]; toca = True
            elif k == 'mip': H.append(q)
            elif k in ('delB', 'delT'): fin.append(q)
        # une pasadas seguidas con el mismo destino
        L = []
        for q in ops:
            if q[0] == 'dib':
                if L and L[-1][0] == 'dib' and L[-1][3:] == q[3:]: L[-1] = [*L[-1][:2], L[-1][2] + q[2], *q[3:]]
                else: L.append(q)
            elif q[0] in ('clr', 'lee'): L.append(q)
        ids = np.array(sorted(s.progs), 'u4'); de = np.zeros(int(ids.max()) + 1 if len(ids) else 1, 'u4'); fpro = np.zeros(1024, 'u4'); nv = np.zeros(1024, 'u4'); inv = {}
        for i, p in s.progs.items(): de[i] = p['i']; nv[p['i']] = p['nv']; fpro[p['i']] = (1 if p['mata'] else 0) | (2 if p['prof'] else 0) | (4 if p['lleno'] else 0); inv[p['i']] = p
        n = len(DD); d = np.zeros(n, DIB); vm = max(s.buf, default=0) + 1; bp = np.zeros(vm, 'u8')
        for v, (p, _) in s.buf.items(): bp[v] = p
        ix = DD[:, 5] > 0; d['idx'] = np.where(ix, bp[DD[:, 5]] + DD[:, 4], 0); d['ity'] = DD[:, 6]; d['n'] = DD[:, 3]; d['ini'] = np.where(ix, 0, DD[:, 4]); d['inst'] = DD[:, 7]; d['vmin'] = DD[:, 8]; d['vcnt'] = DD[:, 9]; d['uni'] = DD[:, 1]; d['prog'] = de[DD[:, 0]]; d['fl'] = DD[:, 2]; d['pf'] = DD[:, 10].copy().view('f4'); d['pu'] = DD[:, 11].copy().view('f4'); d['ntri'] = d['n'] // 3 * d['inst']
        A = DD[:, 12:52].reshape(n, 10, 4); d['a']['p'] = np.where(A[..., 0] > 0, bp[A[..., 0]] + A[..., 1], 0); d['a']['paso'] = A[..., 2]; d['a']['info'] = A[..., 3]; pf = fpro[d['prog']]; nve = (d['vcnt'] * d['inst']).astype('i8')
        for q in L:
            if q[0] == 'dib' and pf[q[1]] & 2 and s.tex[q[3]]['fmt'] != 5: t = s.tex[q[3]]; t['fmt'] = 5; t['p'] = cp.full(t['w'] * t['h'], 0xFFFFFF, 'u4'); toca = True
        # plan: listas de vértices y triángulos
        LU = [np.zeros(4, 'u4')]; nl = 4; P = []; mc = mvv = 0
        def lista(dl, cu):
            nonlocal nl
            pre = np.zeros(len(dl) + 1, 'u4'); pre[1:] = np.cumsum(cu); a = nl; LU.append(pre); LU.append(dl.astype('u4')); nl += len(pre) + len(dl); return a, a + len(pre), len(dl), int(pre[-1])
        limpio = {}
        for q in L:
            if q[0] != 'dib': P.append(q); (limpio.__setitem__(q[3], True) if q[0] == 'clr' and q[3] and q[5] & 0x100 else None); continue
            _, a, m = q[:3]; R = slice(a, a + m); e = d[R]; fl = e['fl']; F = pf[R]; vb = np.cumsum(nve[R]) - nve[R]; e['clip'] = vb; vv = nve[R] * nv[e['prog']]; e['var'] = np.cumsum(vv) - vv; mc = max(mc, int(nve[R].sum())); mvv = max(mvv, int(vv.sum())); k = np.arange(m); ll = (F & 4) > 0; VS = []
            for g in np.unique(e['prog'][~ll]): x = k[(e['prog'] == g) & ~ll]; VS.append((int(g), *lista(x, nve[R][x])))
            S = []; pend = []; act = []; zi = q[5]
            def corta():
                nonlocal act
                if act: S.append(('A', *lista(np.array(act), e['ntri'][act]))); act = []
            for i in range(m):
                f, z = int(fl[i]), int(F[i]); mz = (f >> 8) & 15
                if z & 4: corta(); S.append(('F', i, mz)); continue
                if z & 2: (pend if z & 1 else act).append(i); continue
                if mz == 0 and f & 24 == 24 and not z & 1: act.append(i); continue
                if mz == 0 and f & 24 == 24: pend.append(i); continue
                if mz == 0 and f & 8 and not z & 1 and limpio.get(zi) and not act and not S: S.append(('C', *lista(np.array([i]), e['ntri'][[i]]))); continue
                corta(); pend.append(i)
                if i + 1 < m and int(fl[i + 1]) & 24 == 24 and (int(fl[i + 1]) >> 8) & 15 == 0: S.append(('B', *lista(np.array(pend), e['ntri'][pend]))); pend = []
            corta()
            if pend: S.append(('B', *lista(np.array(pend), e['ntri'][pend])))
            limpio[zi] = False; som = bool(F[0] & 2)
            if som: fl[pend] |= 1 << 31
            P.append(('pas', a, VS, S, som, *q[3:]))
        d['fl'][:] = d['fl']; s.crono('plan', t1); t2 = time.time()
        if s.clip.size < mc * 4: s.clip = cp.zeros(int(mc * 5), 'f4')
        if s.var.size < mvv: s.var = cp.zeros(int(mvv * 1.25), 'f4')
        gd = cp.asarray(d.view('u1').reshape(-1)); gu = cp.asarray(UU); gl = cp.asarray(np.concatenate(LU)); lp = gl.data.ptr; up = ptr(gu.data.ptr); cl = ptr(s.clip.data.ptr); va = ptr(s.var.data.ptr)
        if toca: s.tabla()
        Tp = ptr(s.Tp)
        for q in H:
            t = s.tex[q[1]]
            for l in range(1, t['niv']): s.lanza(s.f['k_mip'], max(1, t['w'] >> l) * max(1, t['h'] >> l), [ptr(s.Tp + q[1] * 120), i32(l)])
        cp.cuda.Device().synchronize() if s.cro else None; s.crono('subir', t2); res = None; f = s.f; ghi = ptr(s.hist.data.ptr); gcu = ptr(s.cur.data.ptr); nul = ptr(0); np_ = len(s.dens)
        def zb(i, w, h):
            if i not in s.zb or s.zb[i].size != w * h: s.zb[i] = cp.full(w * h, 2**64 - 1, 'u8')
            return s.zb[i]
        def dest(i, c): t = s.tex[i]; return t['p'].data.ptr + c * t['w'] * t['h'] * {0: 4, 2: 8, 3: 16, 5: 4, 6: 8}[t['fmt']], t['fmt'], t['w'], t['h']
        for q in P:
            tp = time.time(); s.donde = str([x if not isinstance(x, list) else len(x) for x in q])[:300]
            if q[0] == 'lee': t = s.tex[q[1]]; res = t['p'].reshape(t['h'], t['w'], 4).get(); s.crono('leer', tp); continue
            if q[0] == 'clr':
                _, c, ca, z, rb, mk, r_, g_, b_, a_, cd, sc, x, y, w, h = q; p, fm, W, HH = dest(c, ca); R = Rg(max(0, x) if sc else 0, max(0, y) if sc else 0, min(W, x + w) if sc else W, min(HH, y + h) if sc else HH, 0, 0, W, HH, W, HH); nn = (R.x1 - R.x0) * (R.y1 - R.y0)
                if fm == 5: s.lanza(f['k_lim'], nn, [R, ptr(p), i32(5), V4(cd, 0, 0, 0)], 256)
                else:
                    if mk & 0x4000: s.lanza(f['k_lim'], nn, [R, ptr(p), i32(fm), V4(r_, g_, b_, a_)], 256)
                    if mk & 0x100 and z: s.lanza(f['k_lim'], nn, [R, ptr(zb(z, W, HH).data.ptr), i32(6), V4(cd, 0, 0, 0)], 256)
                s.crono('limpiar', tp); continue
            _, a, VS, S, som, col, ca, z, rb, vx, vy, vw, vh, sc, x, y, w, h = q; p, fm, W, HH = dest(col, ca); x0, y0, x1, y1 = max(0, vx), max(0, vy), min(W, vx + vw), min(HH, vy + vh)
            if sc: x0, y0, x1, y1 = max(x0, x), max(y0, y), min(x1, x + w), min(y1, y + h)
            R = Rg(x0, y0, x1, y1, vx, vy, vw, vh, W, HH); npx = (x1 - x0) * (y1 - y0); dp = ptr(gd.data.ptr + a * 224); T_ = u32
            for g, pr, dl, nd, nn in VS: s.lanza(inv[g]['vs'], nn, [T_(nn), ptr(lp + pr * 4), ptr(lp + dl * 4), T_(nd), dp, up, Tp, cl, va])
            if s.cro: cp.cuda.Device().synchronize(); s.crono('vertices', tp); tp = time.time()
            Z = ptr(p) if som else ptr(zb(z, W, HH).data.ptr) if z else nul
            def tris(sg, modo, chico=256):
                _, pr, dl, nd, nn = sg; s.cnt.fill(0); sl = Sal(Z, W, modo, s.qa.data.ptr, s.cnt.data.ptr + 8, s.MAXQ); s.lanza(f['k_tri'], nn, [T_(nn), ptr(lp + pr * 4), ptr(lp + dl * 4), T_(nd), dp, cl, R, sl, ptr(s.gr.data.ptr), ptr(s.cnt.data.ptr), T_(s.MAXG), i32(chico)], 256); c = int(s.cnt[0].get()); ng, nt = c >> 40, c & (1 << 40) - 1
                if s.depura and s.vista < 60: s.vista += 1; print('  ', sg[0], 'destino', col, (W, HH), 'formato', fm, 'dibujos', nd, 'tris', nn, 'grandes', ng, 'bloques', nt, 'visibles', (int((s.zb[z] & 0xFFFFFFFFFF != 0xFFFFFFFFFF).sum()) if z and not som else int((s.tex[col]['p'] < 0xFFFFFF).sum()) if som else None), 'clip', s.clip[:8].get().round(2).tolist())
                if ng > s.MAXG: s.aviso.add(f'triángulos grandes {ng}'); ng = s.MAXG
                if ng: s.lanza(f['k_tes'], nt, [T_(nt), ptr(s.gr.data.ptr), T_(ng), dp, sl])
            def reparte(cuenta, escribe, modo, dst):
                s.hist.fill(0); cuenta(); hh = s.hist[:np_].get(); of = (np.cumsum(hh) - hh).astype('u4'); s.cur[:np_] = cp.asarray(of); escribe(); base = 0
                if int(hh.sum()) > s.MAXQ: s.aviso.add(f'cuadritos {int(hh.sum())}')
                if modo == 1:
                    if s.fr is None: s.fr = cp.zeros(s.MAXQ * 4 * 32, 'u1')
                    if (W, HH) not in s.cab: s.cab[W, HH] = cp.full(W * HH, 0xFFFFFFFF, 'u4')
                if s.depura and s.vista < 60: s.vista += 1; print('   reparte modo', modo, 'cuadritos', int(hh.sum()), 'programas', len(np.nonzero(hh)[0]))
                for g in np.nonzero(hh)[0]:
                    c = int(hh[g]); s.lanza(inv[int(g)]['fs'], c * 4, [T_(c), ptr(s.qb.data.ptr + int(of[g]) * 32), dp, cl, va, up, Tp, R, ptr(dst), i32(fm), i32(modo), ptr(s.cab[W, HH].data.ptr) if modo == 1 else nul, ptr(s.fr.data.ptr) if modo == 1 else nul, T_(int(of[g]) * 4)])
            pri = True
            for sg in S:
                k = sg[0]
                if k == 'F': e = d[a + sg[1]]; g = inv[int(e['prog'])]; s.lanza(g['full'], npx, [ptr(gd.data.ptr + (a + sg[1]) * 224), up, Tp, R, ptr(p), i32(fm), i32(sg[2])]); k = 'llenos'
                elif k in 'AC' and som: tris(sg, 0)
                elif k in 'AC':
                    if not pri: s.lanza(f['k_nor'], W * HH, [C.c_size_t(W * HH), Z], 256)
                    tris(sg, 1)
                    if s.cro: cp.cuda.Device().synchronize(); s.crono('triangulos', tp); tp = time.time()
                    nq = ((R.x1 - 1 >> 1) - (R.x0 >> 1) + 1) * ((R.y1 - 1 >> 1) - (R.y0 >> 1) + 1); reparte(lambda: s.lanza(f['k_cla'], nq, [Z, R, dp, ghi, gcu, nul]), lambda: s.lanza(f['k_cla'], nq, [Z, R, dp, ghi, gcu, ptr(s.qb.data.ptr)]), 0, p); pri = False; 
                    if k == 'C': s.lanza(f['k_lim'], npx, [R, Z, i32(6), V4(1, 0, 0, 0)], 256); pri = True
                    k = 'colorear'
                else:
                    if not som and z and not pri: s.lanza(f['k_nor'], W * HH, [C.c_size_t(W * HH), Z], 256); pri = True
                    tris(sg, 2); nq = int(s.cnt[1].get()) & 0xFFFFFFFF
                    if nq > s.MAXQ: s.aviso.add(f'fragmentos {nq}'); nq = s.MAXQ
                    if nq:
                        reparte(lambda: s.lanza(f['k_par'], nq, [T_(nq), ptr(s.qa.data.ptr), ghi, gcu, nul]), lambda: s.lanza(f['k_par'], nq, [T_(nq), ptr(s.qa.data.ptr), ghi, gcu, ptr(s.qb.data.ptr)]), 2 if som else 1, p)
                        if not som: s.lanza(f['k_mez'], npx, [R, ptr(s.cab[W, HH].data.ptr), ptr(s.fr.data.ptr), dp, Z, ptr(p), i32(fm)])
                    k = 'transparentes'
                if s.cro: cp.cuda.Device().synchronize(); s.crono('sombras' if som else k, tp); tp = time.time()
        for q in fin: (s.buf if q[0] == 'delB' else s.tex).pop(q[1], None)
        if any(q[0] == 'delT' for q in fin): s.Tn = None; s.tabla()
        s.crono('total', t0); return res
    cro = False
    vista = 0
    depura = bool(os.environ.get('DEPURA'))
    donde = None
    cuenta = {}

    def ver(s):
        r = {}
        for x, t in s.tex.items():
            if t['w'] * t['h'] < 250000 or t['fmt'] == 0: continue
            n = t['w'] * t['h']; c = 6 if t['cubo'] else 1
            if t['fmt'] == 5: a = (t['p'].reshape(t['h'], t['w'])[::8, ::8].get() >> 16).astype('u1')
            elif t['fmt'] == 6: a = np.clip((s.zb[x].reshape(t['h'], t['w'])[::2, ::2].get() >> np.uint64(56)), 0, 255).astype('u1')
            else: a = t['p'].view('f2' if t['fmt'] == 2 else 'f4')[:n * 4].reshape(t['h'], t['w'], 4)[::2, ::2, :3].get().astype('f4'); print('tex', x, t['w'], t['h'], 'min', np.nanmin(a), 'max', np.nanmax(a), 'nan', int(np.isnan(a).sum())); a = (np.clip(np.nan_to_num(a), 0, 1) ** .45 * 255).astype('u1')
            r[f'tex{x}'] = a[::-1]
        return r
if __name__ == '__main__':
    from multiprocessing import Pool
    ent, sal = sys.stdin.buffer, os.fdopen(os.dup(1), 'wb'); os.dup2(2, 1)
    with Pool(os.cpu_count()) as P:
        while True:
            h = ent.read(8)
            if len(h) < 8: break
            q, x = pickle.loads(ent.read(struct.unpack('<Q', h)[0])); r = pickle.dumps(P.apply(compila, (x,)) if q == 'uno' else P.map(traba, x, 1)); sal.write(struct.pack('<Q', len(r)) + r); sal.flush()
