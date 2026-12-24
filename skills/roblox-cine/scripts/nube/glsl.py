"""Traduce GLSL (el que genera three.js) a una estructura de C++ para CUDA."""
import re, subprocess
TOK = re.compile(r'(\s+)|((?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?[uUfF]?|0[xX][0-9a-fA-F]+)|([A-Za-z_]\w*)|(<<=|>>=|\+=|-=|\*=|/=|%=|==|!=|<=|>=|&&|\|\||\+\+|--|<<|>>|.)', re.S)
MAL = {k: k + '_' for k in 'half double char short long signed unsigned register asm new delete this template typename operator class private public protected virtual friend near far small auto static extern goto union enum try catch throw namespace using export and or not xor D g'.split()}
ASIG = {'=', '+=', '-=', '*=', '/='}
TIPOS = {0x1406: 'float', 0x8B50: 'vec2', 0x8B51: 'vec3', 0x8B52: 'vec4', 0x8B5A: 'mat2', 0x8B5B: 'mat3', 0x8B5C: 'mat4', 0x1404: 'int', 0x8B56: 'bool', 0x1405: 'uint', 0x8B5E: 'sampler2D', 0x8B60: 'samplerCube'}
COMP = {'float': 1, 'vec2': 2, 'vec3': 3, 'vec4': 4, 'mat2': 4, 'mat3': 9, 'mat4': 16, 'int': 1, 'bool': 1}
def prep(s):
    s = re.sub(r'^\s*#(version|extension|pragma).*$', '', s, flags=re.M)
    return subprocess.run(CPP, input=s, capture_output=True, text=True).stdout
CPP = ['cpp', '-P', '-undef', '-w', '-x', 'c', '-'] if __import__('shutil').which('cpp') and __import__('sys').platform != 'darwin' else [next((x for x in ('clang', 'cpp', 'gcc') if __import__('shutil').which(x)), 'cpp'), '-E', '-P', '-undef', '-w', '-x', 'c', '-']
def tokens(s): return [(('e' if m[1] else 'n' if m[2] else 'i' if m[3] else 'o'), m[0]) for m in TOK.finditer(s)]
def sig(t, i):
    i += 1
    while i < len(t) and t[i][0] == 'e': i += 1
    return i
def ant(t, i):
    i -= 1
    while i >= 0 and t[i][0] == 'e': i -= 1
    return i
def cierre(t, i):
    n = 0
    for k in range(i, len(t)):
        if t[k][1] in '([{': n += 1
        elif t[k][1] in ')]}':
            n -= 1
            if n == 0: return k
    raise ValueError('sin cierre')
IDX = {**dict(zip('xyzw', range(4))), **dict(zip('rgba', range(4))), **dict(zip('stpq', range(4)))}
def cuerpo(t, structs):
    """pasa una lista de tokens a texto C++"""
    t = list(t); o = []
    i = 0
    while i < len(t):
        k, v = t[i]
        if k == 'n':
            if v[-1] not in 'uUfFxX' and not v.lower().startswith('0x') and ('.' in v or 'e' in v.lower()): v += 'f'
            o.append(v)
        elif k == 'i':
            p = ant(t, i)
            if p >= 0 and t[p][1] == '.' and re.fullmatch(r'[xyzw]{1,4}|[rgba]{1,4}|[stpq]{1,4}', v):
                ix = [IDX[c] for c in v]
                if len(ix) == 1: o.append('xyzw'[ix[0]])
                else:
                    n = sig(t, i); w = n < len(t) and t[n][1] in ASIG
                    if all(b == a + 1 for a, b in zip(ix, ix[1:])): o.append(f'r{len(ix)}<{ix[0]}>()')
                    else: o.append(('p' if w else 's') + f'w<{",".join(map(str, ix))}>()')
            elif v in ('highp', 'mediump', 'lowp', 'flat', 'invariant', 'smooth'): pass
            elif v == 'discard': o.append('_mata=true')
            elif v in structs and t[sig(t, i)][1] == '(' :
                a = sig(t, i); b = cierre(t, a); t[a] = ('o', '{'); t[b] = ('o', '}'); o.append(v)
            else: o.append(MAL.get(v, v))
        else: o.append(v)
        i += 1
    return ''.join(o)
def params(t):
    """in/out de los parámetros"""
    r = []; i = 0
    while i < len(t):
        k, v = t[i]
        if k == 'i' and v == 'in': pass
        elif k == 'i' and v in ('out', 'inout'):
            a = sig(t, i)
            while t[a][1] in ('highp', 'mediump', 'lowp'): a = sig(t, a)
            r += [t[a], ('o', '&')]; i = a
        else: r.append(t[i])
        i += 1
    # arreglos como parámetro de solo lectura
    s = []; ini = 0; q = [k for k, x in enumerate(r) if x[1] in ',()'] + [len(r)]
    for k in q:
        z = r[ini:k]
        if any(x[1] == '[' for x in z) and not any(x[1] in ('&', 'const') for x in z): z = [('i', 'const'), ('e', ' ')] + z
        s += z + r[k:k + 1]; ini = k + 1
    return s
def analiza(src, frag=False):
    t = tokens(prep(src)); R = dict(uni=[], attr=[], var=[], structs={}, miembros=[], fns=[], sal='gl_FragColor')
    i = 0; ini = 0
    def decl(tt):
        x = [a for a in tt if a[0] != 'e' and a[1] not in ('highp', 'mediump', 'lowp', 'flat')]; tipo = x[0][1]; s = ''.join(a[1] for a in x[1:])
        return [(tipo, m[1], int(m[2]) if m[2] else 0) for m in re.finditer(r'(\w+)(?:\[(\w+)\])?(?:,|$)', s)]
    while i < len(t):
        if t[i][0] == 'e': i += 1; continue
        ini = i; k = i; par = None
        while t[k][1] not in (';', '{'):
            if t[k][1] == '(' and par is None: par = k
            if t[k][1] == '(' : k = cierre(t, k)
            k += 1
            if k >= len(t): return R
        w = t[ini][1]
        if t[k][1] == '{':
            c = cierre(t, k)
            if w == 'struct':
                nom = t[sig(t, ini)][1]; R['structs'][nom] = [d for linea in ''.join(a[1] for a in t[k + 1:c]).split(';') if linea.strip() for d in decl(tokens(linea))]
                R.setdefault('sd', []).append('struct ' + nom + cuerpo(t[k:c + 1], {}) + ';'); f = sig(t, c); i = f + 1; continue
            cab = params(t[ini:k]); R['fns'].append('D ' + cuerpo(cab, {}).strip().replace('main()', 'main_()') + cuerpo(t[k:c + 1], R['structs'])); i = c + 1; continue
        tt = t[ini:k]
        if w == 'precision': pass
        elif w == 'uniform': R['uni'] += decl(tt[1:])
        elif w == 'layout': R['sal'] = [a[1] for a in tt if a[0] == 'i'][-1]
        elif w in ('attribute', 'in', 'out', 'varying', 'flat', 'smooth'):
            if w in ('flat', 'smooth'): w = t[sig(t, ini)][1]; tt = t[sig(t, ini):k]
            R['var' if w in ('varying', 'out') or frag else 'attr'] += decl(tt[1:])
        elif par is not None and '=' not in [a[1] for a in t[ini:par]]: pass  # prototipo
        else: R['miembros'].append(cuerpo(tt, R['structs']) + ';')
        i = k + 1
    return R
def carga(R, un):
    """declara los uniformes y los lee de la memoria"""
    off = {}; tip = {}
    for n, ty, size, o in un: off[n] = o; tip[n] = TIPOS.get(ty, 'int')
    d, c = [], []
    def lee(tipo, o):
        if o is None: return None
        if tipo.startswith('sampler'): return f'{tipo}{{T+((const int*)U)[{o}]}}'
        if tipo == 'bool': return f'(((const int*)U)[{o}]!=0)'
        if tipo in ('int', 'uint'): return f'((const int*)U)[{o}]'
        if tipo == 'float': return f'U[{o}]'
        return f'*(const {tipo}*)(U+{o})'
    vist = set()
    for tipo, n, arr in R['uni']:
        if n in vist: continue
        vist.add(n); nn = MAL.get(n, n)
        if tipo in R['structs']:
            d.append(f'{tipo} {nn}[{arr}];' if arr else f'{tipo} {nn};')
            for a in range(arr or 1):
                for ft, fn, fa in R['structs'][tipo]:
                    q = f'{n}[{a}].{fn}' if arr else f'{n}.{fn}'; v = lee(ft, off.get(q)); c.append(f'{nn}{f"[{a}]" if arr else ""}.{fn}={v or ft + "(0)"};')
        elif arr:
            o = off.get(n + '[0]', off.get(n))
            if tipo.startswith('sampler'):
                d.append(f'{tipo} {nn}[{arr}];')
                for a in range(arr): c.append(f'{nn}[{a}]={lee(tipo, None if o is None else o + a) or tipo + "{T}"};')
            else: d.append(f'const {tipo}* {nn};'); c.append(f'{nn}=(const {tipo}*)(U+{o or 0});')
        else: d.append(f'{tipo} {nn};'); v = lee(tipo, off.get(n)); c.append(f'{nn}={v or (tipo + ("{T}" if tipo.startswith("sampler") else "(0)"))};')
    return d, c
def traduce(p):
    """programa -> (codigo, info)"""
    V, F = analiza(p['vs']), analiza(p['fs'], True); at = {a[0]: k for k, a in enumerate(p['at'])}
    vs = []; o = 0; pos = {}
    for t, n, a in V['var']:
        if n in pos: continue
        k = COMP[t] * (a or 1); pos[n] = o; vs.append((t, n, a, o)); o += k
    nv = max(o, 1)
    def est(nom, R, extra, un):
        d, c = carga(R, un); v = []; ya = set()
        for t, n, a in R['var']:
            if n in ya: continue
            ya.add(n); v.append(f'{t} {MAL.get(n, n)}{f"[{a}]" if a else ""};')
        return f'struct {nom} {{\n' + '\n'.join(R.get('sd', []) + d + v + extra + R['miembros'] + R['fns']) + '\nD void carga(const float* U,const Tex* T){' + ''.join(c) + '}\n};\n'
    xa = []; la = []
    for t, n, a in V['attr']:
        xa.append(f'{t} {MAL.get(n, n)};'); k = at.get(n)
        la.append(f's.{MAL.get(n, n)}=' + (f'atr<{t}>(d.a[{k}],vid,ins);' if k is not None and k < 10 else f'atr0<{t}>();'))
    gv = ''.join(f'put(o+{of},s.{MAL.get(n, n)});' if not a else ''.join(f'put(o+{of + i * COMP[t]},s.{MAL.get(n, n)}[{i}]);' for i in range(a)) for t, n, a, of in vs)
    lf = []; ya = set()
    for t, n, a in F['var']:
        if n in ya: continue
        ya.add(n); of = pos.get(n)
        for i in range(a or 1):
            nm = f's.{MAL.get(n, n)}' + (f'[{i}]' if a else ''); lf.append(f'{nm}=' + (f'itp<{t}>(v0+{of + i * COMP[t]},v1+{of + i * COMP[t]},v2+{of + i * COMP[t]},b);' if of is not None else f'{t}(0);'))
    lleno = bool(re.search(r'void main\(\)\{ v=uv; gl_Position=vec4\(position\.xy,0\.,1\.\); \}', p['vs']))
    prof = bool(re.search(r'\w+\s*=\s*packDepthToRGBA\(\s*fragCoordZ\s*\)', prep(p['fs'])))
    mata = any('_mata' in f for f in F['fns'])
    cod = '#include "gl.h"\n#define NVAR %d\nnamespace g{\n#define EN_VS 1\n' % nv + est('VS', V, xa + ['vec4 gl_Position;int gl_VertexID;bool _mata;'], p['un']) + est('FS', F, ['vec4 ' + F['sal'] + ',gl_FragCoord;D vec4& _sal(){return ' + F['sal'] + ';}bool gl_FrontFacing,_mata;'], p['un']) + '}\nusing namespace g;\n'
    cod += 'template<class S> D void lee_atr(S& s,const Dib& d,u32 vid,u32 ins){' + ''.join(la) + '}\ntemplate<class S> D void pon_var(const S& s,float* o){' + gv + '}\ntemplate<class S> D void lee_var(S& s,const float* v0,const float* v1,const float* v2,vec3 b){' + ''.join(lf) + '}\n'
    cod += ('#define LLENO 1\n' if lleno else '') + '#include "prog.h"\n'
    return cod, dict(nv=nv, lleno=lleno, prof=prof, mata=mata)
if __name__ == '__main__':      # --prueba: traduce un shader chico, para saber si el traductor funciona en esta computadora
    c, i = traduce({'id': 1, 'vs': 'uniform mat4 m; in vec3 position; out vec2 v; void main(){ v=position.xy*.5; gl_Position=m*vec4(position,1.); }', 'fs': 'uniform vec3 c; in vec2 v; layout(location=0) out vec4 s; void main(){ s=vec4(c*v.x,1.); s.rgb*=2.; }', 'at': [['position', 0x8B51, 0]], 'un': [['m[0]', 0x8B5C, 1, 0], ['c', 0x8B51, 1, 16]]})
    assert 'struct VS' in c and 's.r3<0>()*=2.f' in c and i['nv'] == 2, c; print('traductor de shaders: bien')
