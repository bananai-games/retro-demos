"""Solids and pictures, as src/main.c reads them. y goes up, lengths are the world's (the axolotl is 120 high); a place on a
picture goes from 0 to 1, and on. A part is what is drawn in one way (Way) with one picture."""
import numpy as np, struct
from PIL import Image
from collections import namedtuple
LIT, BLEND, ADD, SHADED, TWOSIDED, NOFOG, WAVE, MOVES, CLAMP, ALPHA, NOMIP, CARVED = (1 << k for k in range(12))
RGB565, ARGB4444, BUMP, VQ = 1 << 27, 2 << 27, 4 << 27, 1 << 30
V = lambda *a: np.array(a, float)
def norm(v): v = np.asarray(v, float); return v/np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))
def rot(x=0, y=0, z=0):
    """About z, then x, then y, in turns of 1024."""
    x, y, z = (v*np.pi/512 for v in (x, y, z)); a, b, c, d, e, f = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[c*e+b*d*f, b*d*e-c*f, d*a], [a*f, a*e, -b], [b*c*f-d*e, d*f+b*c*e, c*a]])
Way = namedtuple('Way', 'kind pic bump', defaults=(None, None))
class Data:
    """Everything the demo holds, and where."""
    def __init__(s): s.b, s.shelf, s.pics, s.names, s.paints = bytearray(64), bytearray(), [], {}, {}
    def put(s, b, k=32): s.b.extend(bytes(-len(s.b) % k)); s.b += b; return len(s.b)-len(b)
    def picture(s, name, a, fmt=None):
        """a: h by w by 3 (colours), by 4 (with how much it hides), or by 2 (a relief: how it leans to u and to v)."""
        if name in s.names: return s.names[name]
        h, w, n = a.shape; fmt = fmt or {3: RGB565, 4: ARGB4444, 2: BUMP}[n]; levels = [a.astype(float)]
        if h == w:
            while levels[-1].shape[0] > 1: q = levels[-1]; levels.append((q[::2, ::2]+q[1::2, ::2]+q[::2, 1::2]+q[1::2, 1::2])/4)
        if fmt == RGB565 and h == w >= 128: fmt |= VQ
        b = squeezed(levels) if fmt & VQ else b''.join([bytes(6)]*(h == w)+[twiddled(coded(q, fmt)) for q in levels[::-1]]); s.names[name] = len(s.pics); s.shelf.extend(bytes(-len(s.shelf) % 32)); s.pics.append(struct.pack('<2H3I', w, h, fmt, len(b), len(s.shelf))); s.shelf += b; return s.names[name]
    def painted(s):
        """The colours of what is lit by the demo and has no picture: small squares of one picture, known only at the end."""
        a = np.zeros((32, 64, 3))
        for c, i in s.paints.items(): a[i//16*4:i//16*4+4, i % 16*4:i % 16*4+4] = c
        b = twiddled(coded(a, RGB565)); i = s.names.get('paints')
        if i is not None: at = struct.unpack('<2H3I', s.pics[i])[4]+struct.unpack('<2H3I', s.pics[i])[3]-len(b); s.shelf[at:at+len(b)] = b
    def paint(s, m, pose):
        """Its faces, each of one colour, onto that picture."""
        s.picture('paints', np.zeros((32, 64, 3))); F = []; have = {}; new = [[], [], [], [], [], [], []]
        for a, b, c, h in m.f:
            if h.kind & LIT and not h.pic:
                q = tuple(int(round(np.mean([m.c[i][k] for i in (a, b, c)])/16))*16 for k in range(3)); i = s.paints.setdefault(q, len(s.paints)); assert i < 128; t = ((i % 16+.5)/16, (i//16+.5)/8); I = []
                for j in (a, b, c):
                    if (j, i) not in have:
                        have[j, i] = len(m.v); m.v.append(m.v[j]); m.n.append(m.n[j]); m.c.append((255, 255, 255, 255)); m.t.append(t)
                        if pose: pose.v.append(pose.v[j]); pose.n.append(pose.n[j]); pose.c.append(pose.c[j]); pose.t.append(t)
                    I.append(have[j, i])
                F.append((*I, h._replace(kind=h.kind | NOMIP, pic='paints')))
            else: F.append((a, b, c, h))
        m.f = F
TURN = np.pi/4           # the angles begin half way between u and v, where few things lean: between the last and the first the chip's filter errs
DITHER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16-.47
def coded(a, fmt):
    h, w, _ = a.shape
    if fmt == BUMP:
        n = norm(np.dstack([a[..., 0], a[..., 1], np.ones((h, w))])); e = np.arcsin(n[..., 2]); r = (np.arctan2(n[..., 1], n[..., 0])+TURN) % (2*np.pi); return (np.round(e/(np.pi/2)*255).astype(int) << 8 | np.round(r/(2*np.pi)*255).astype(int) & 255).astype('<u2')
    d = np.tile(DITHER, (h//4+1, w//4+1))[:h, :w]; f = lambda c, m: np.clip(np.round(c*m/255+d*.9), 0, m).astype(int)
    if fmt == RGB565: return (f(a[..., 0], 31) << 11 | f(a[..., 1], 63) << 5 | f(a[..., 2], 31)).astype('<u2')
    return (f(a[..., 3], 15) << 12 | f(a[..., 0], 15) << 8 | f(a[..., 1], 15) << 4 | f(a[..., 2], 15)).astype('<u2')
def squeezed(levels):
    """As the PowerVR unpacks it while it paints: 256 little squares of two points by two, and a byte for each place says which."""
    tiles = lambda q: q.reshape(len(q)//2, 2, -1, 2, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 12); L = [np.repeat(np.repeat(q, 2, 0), 2, 1) if len(q) == 1 else q for q in levels[::-1]]; A = tiles(levels[0]).astype('f4'); r = np.random.default_rng(1); U = A[r.permutation(len(A))[:16384]]; C = U[np.argsort(U.sum(1))[np.linspace(0, len(U)-1, 256).astype(int)]]
    near = lambda X: np.concatenate([((X[i:i+8192]**2).sum(1)[:, None]-2*X[i:i+8192]@C.T+(C**2).sum(1)).argmin(1) for i in range(0, len(X), 8192)])
    for _ in range(14):
        k = near(U); n = np.bincount(k, minlength=256); e = ((U-C[k])**2).sum(1); C = np.stack([np.bincount(k, U[:, j], 256) for j in range(12)], 1)/np.maximum(n, 1)[:, None]; C = C.astype('f4'); lost = np.flatnonzero(n == 0); C[lost] = U[np.argsort(-e)[:len(lost)]]
    book = b''.join(coded(q.reshape(2, 2, 3), RGB565).T.tobytes() for q in C); o = [book]         # in the chip's order: down first
    for q in L: k = near(tiles(q.astype('f4'))).reshape(len(q)//2, -1); o.append(bytes(np.frombuffer(twiddled(k.astype('<u2')), '<u2').astype('u1')))
    return b''.join(o)
def twiddled(a):
    """In the order the chip likes best: near points near in memory."""
    h, w = a.shape; m = min(h, w); y, x = np.mgrid[:m, :m]; k = np.zeros((m, m), int); b = 0
    while 1 << b < m: k |= (y >> b & 1) << 2*b | (x >> b & 1) << 2*b+1; b += 1
    o = []
    for q in range(max(h, w)//m): p = np.empty(m*m, '<u2'); p[k.ravel()] = (a[:, q*m:q*m+m] if w > h else a[q*m:q*m+m]).ravel(); o.append(p.tobytes())
    return b''.join(o)
class Mesh:
    """Corners (place, look, colour, place on the picture) and faces, each with its way of being drawn."""
    def __init__(s): s.v, s.n, s.c, s.t, s.f = [], [], [], [], []
    def point(s, p, c=(255, 255, 255), t=(0, 0), n=None): s.v.append(V(*p)); s.c.append(tuple(c)+(255,)*(4-len(c))); s.t.append(tuple(t)); s.n.append(n); return len(s.v)-1
    def face(s, a, b, c, how): s.f.append((a, b, c, how))
    def four(s, a, b, c, d, how): s.face(a, b, c, how); s.face(a, c, d, how)
    def quad(s, P, how, c=(255, 255, 255), T=((0, 1), (1, 1), (1, 0), (0, 0))):
        """Flat, seen from where its corners go round against the clock: low left, low right, high right, high left."""
        P = [V(*p) for p in P]; n = norm(np.cross(P[1]-P[0], P[2]-P[0])); C = c if isinstance(c, list) else [c]*4; s.four(*(s.point(p, q, t, n) for p, q, t in zip(P, C, T)), how)
    def grid(s, P, C, T, how):
        K = [[s.point(p, c, t) for p, c, t in zip(*r)] for r in zip(P, C, T)]
        for a, b in zip(K, K[1:]):
            for j in range(len(a)-1): s.four(a[j], a[j+1], b[j+1], b[j], how)
        return K
    def add(s, m, at=(0, 0, 0), R=np.eye(3), k=1., c=None):
        o = len(s.v); R = np.asarray(R); s.v += [R@p*k+at for p in m.v]; s.n += [None if n is None else R@n for n in m.n]; s.c += m.c if c is None else [tuple(a*b/255 for a, b in zip(q, (*c, 255))) for q in m.c]; s.t += m.t; s.f += [(a+o, b+o, c_+o, h) for a, b, c_, h in m.f]; return s
    def shine(s):
        """How each corner looks, where nobody said it: with its neighbours in the same place."""
        A = {}; k = lambda p: tuple(np.round(p, 1)); P = np.array(s.v)
        for a, b, c, _ in s.f:
            n = np.cross(P[b]-P[a], P[c]-P[a])
            for i in (a, b, c): A[k(P[i])] = A.get(k(P[i]), 0)+n
        s.n = [n if n is not None else norm(A.get(k(p), V(0, 1, 0))) for n, p in zip(s.n, s.v)]; return s
EVEN = {}            # how flat each relief is, all in all: 1 is a mirror
def baked(m, sun, warm, cold, ground=(250, 200, 164)):
    """The scenery's light, once and for all: the sun, the sky from above, the ground from below. And for what has a relief,
    where its light comes from as the relief sees it (K1, K2, K3, Q of the PowerVR)."""
    m.shine(); N = np.array(m.n); C = np.array(m.c, float); up = N[:, 1:2]*.5+.5; d = np.clip(N@sun, 0, 1)[:, None]; amb = np.array(cold)*up+np.array(ground)*(1-up)*.5; T = np.zeros((len(m.v), 3)); P = np.array(m.v); U = np.array(m.t); has = np.zeros(len(m.v), bool); even = np.ones(len(m.v)); soft = np.ones(len(m.v))
    for a, b, c, h in m.f:
        if h.bump:
            e, f = P[b]-P[a], P[c]-P[a]; (u1, v1), (u2, v2) = U[b]-U[a], U[c]-U[a]; D = u1*v2-u2*v1; t = (e*v2-f*v1)*np.sign(D) if D else V(1, 0, 0)
            for i in (a, b, c): T[i] += t; has[i] = True; even[i] = EVEN[h.bump]; soft[i] = .62 if h.bump == 'waves^' else 1
    T = norm(T-N*(T*N).sum(1)[:, None]); lit = d[:, 0] > .04; L = np.where(lit[:, None], sun, norm(V(-.3, 1, -.2))); B = np.zeros((len(P), 3))
    for a, b, c, h in m.f:      # which way v grows
        if h.bump:
            e, f = P[b]-P[a], P[c]-P[a]; (u1, v1), (u2, v2) = U[b]-U[a], U[c]-U[a]; D = u1*v2-u2*v1; t = (f*u1-e*u2)*np.sign(D)
            for i in (a, b, c): B[i] += t
    lu, lv, ln = (L*T).sum(1), (L*norm(B)).sum(1), np.clip((L*N).sum(1), .05, 1); s = np.sqrt(np.maximum(1e-6, 1-ln**2)); h = np.where(lit, .55, .32)*soft; k1, k2, k3 = 1-h, h*ln, h*s; q = (np.arctan2(lv, lu)+TURN) % (2*np.pi)/(2*np.pi); flat = np.where(has, k1+k2*even, 1)
    o = C[:, :3]/255*(amb+np.array(warm)*d); m.plain = np.clip(o, 0, 255); o = o/np.maximum(.6, flat)[:, None]; m.c = [(*np.clip(p, 0, 255), a) for p, a in zip(o, C[:, 3])]; f = lambda v: np.clip(np.round(v*255), 0, 255).astype(int); m.relief = f(k1) << 24 | f(k2) << 16 | f(k3) << 8 | f(q); return m
def carving(m):
    """For stone whose light is worked out by the demo: how each corner looks, and which way u grows, in bytes."""
    m.shine(); P, U, N = np.array(m.v), np.array(m.t), np.array(m.n); T, B = np.zeros((len(P), 3)), np.zeros((len(P), 3))
    for a, b, c, h in m.f:
        e, f = P[b]-P[a], P[c]-P[a]; (u1, v1), (u2, v2) = U[b]-U[a], U[c]-U[a]; D = np.sign(u1*v2-u2*v1) or 1
        for i in (a, b, c): T[i] += (e*v2-f*v1)*D; B[i] += (f*u1-e*u2)*D
    T = norm(T-N*(T*N).sum(1)[:, None]); g = np.where((np.cross(N, T)*B).sum(1) < 0, -1, 1); k = lambda V_: [sum((int(round(x*127)) & 255) << s for x, s in zip(v, (16, 8, 0))) for v in V_]; m.looks = [(n, t | (0x81 if q < 0 else 1) << 24) for n, t, q in zip(k(N), k(T), g)]; return m
def strips(F):
    """Triangles (three corners each) into long strips that turn each time."""
    E = {}; left = set(range(len(F))); o = []
    for i, f in enumerate(F):
        for k in range(3): E.setdefault(frozenset((f[k], f[(k+1) % 3])), []).append(i)
    def go(i, k):
        a, b, c = (F[i][(k+j) % 3] for j in range(3)); s = [a, b, c]; used = [i]; seen = {i}
        while True:
            n = [j for j in E[frozenset(s[-2:])] if j in left and j not in seen]
            if not n: return s, used
            j = n[0]; r = [q for q in F[j] if q not in s[-2:]]
            if len(r) != 1: return s, used
            s.append(r[0]); used.append(j); seen.add(j)
    order = sorted(left, key=lambda i: sum(len(E[frozenset((F[i][k], F[i][(k+1) % 3]))]) for k in range(3)))
    for i in order:
        if i not in left: continue
        s, u = max((go(i, k) for k in range(3)), key=lambda q: len(q[1])); left -= set(u); o += s[:-1]+[s[-1] | 0x8000]
    return o
argb = lambda c, a=255: int(np.clip(a, 0, 255)) << 24 | int(np.clip(c[0], 0, 255)) << 16 | int(np.clip(c[1], 0, 255)) << 8 | int(np.clip(c[2], 0, 255))
def solid(D, m, pictures, pose=None):
    """The mesh, part by part; pose: the same mesh, bent."""
    m.shine(); pose and pose.shine(); W, o = {}, []; any(f[3].kind & LIT and not f[3].pic and any(min(m.c[i][:3]) < 240 for i in f[:3]) for f in m.f) and D.paint(m, pose); any(f[3].kind & CARVED for f in m.f) and carving(m)
    for f in m.f: W.setdefault(f[3], []).append(f[:3])
    P = np.array(m.v); mid = (P.min(0)+P.max(0))/2 if not any(w.kind & (LIT | CARVED) for w in W) else V(0, 0, 0); r = np.linalg.norm(P-mid, axis=1).max()
    for w, F in W.items():
        for at in range(0, len(F), 3000):
            G = F[at:at+3000]; have, tri = {}, []
            for f in G: tri.append(tuple(have.setdefault(tuple(np.round((*m.v[i], *m.t[i], *m.n[i], *m.c[i]), 3)), (len(have), i))[0] for i in f))
            tri = [t for t in tri if len(set(t)) == 3]; ids = [i for _, i in have.values()]; assert len(ids) <= 4096, len(ids); rel = getattr(m, 'relief', None)
            def corners(m): return b''.join(struct.pack('<5f', *m.v[i], *m.t[i])+(struct.pack('<3f', *m.n[i]) if w.kind & LIT else struct.pack('<3I', argb(m.c[i], m.c[i][3]), *m.looks[i]) if w.kind & CARVED else struct.pack('<3I', argb(m.c[i], m.c[i][3]), argb(m.plain[i], m.c[i][3]) if hasattr(m, 'plain') else argb(m.c[i], m.c[i][3]), int(rel[i]) if rel is not None else 0)) for i in ids)
            s = strips(tri); o.append(struct.pack('<I2i5I', w.kind, *((D.names[p] if p == 'paints' else D.picture(p, pictures[p])) if p else -1 for p in (w.pic, w.bump)), len(ids), D.put(corners(m)), len(s), D.put(np.array(s, '<u2').tobytes()), D.put(corners(pose)) if pose else 0))
    return struct.pack('<f2I3f', r, len(o), D.put(b''.join(o)), *mid)
def hull(D, v, F):
    """A closed solid of few faces, that throws a shadow; F: its triangles, all seen from outside."""
    v = np.array(v, float); mid = (v.min(0)+v.max(0))/2; E = {}; o = []
    for i, f in enumerate(F):
        n = norm(np.cross(v[f[1]]-v[f[0]], v[f[2]]-v[f[0]])); 
        if n@(v[list(f)].mean(0)-mid) < 0: n = -n
        o.append(struct.pack('<8h', *f, 0, *np.round(n*30000).astype(int), 0))
        for k in range(3): E.setdefault(frozenset((f[k], f[(k+1) % 3])), []).append(i)
    assert all(len(q) == 2 for q in E.values()) and len(v) <= 64 and len(F) <= 128, (len(v), len(F)); e = b''.join(struct.pack('<4h', *k, *q) for k, q in E.items())
    return struct.pack('<f6I3f', np.linalg.norm(v-mid, axis=1).max(), len(v), D.put(v.astype('<f4').tobytes()), len(F), D.put(b''.join(o)), len(E), D.put(e), *mid)
def ball_hull(c, r, N=8, H=5):
    v = [c+V(0, -r[1], 0)]; F = []
    for i in range(1, H): e = -np.pi/2+np.pi*i/H; v += [c+V(np.cos(e)*np.cos(a)*r[0], np.sin(e)*r[1], np.cos(e)*np.sin(a)*r[2]) for a in np.arange(N)*2*np.pi/N]
    v.append(c+V(0, r[1], 0)); n = len(v)-1
    for j in range(N):
        k = (j+1) % N; F += [(0, 1+j, 1+k), (n, n-N+j, n-N+k)]
        for i in range(H-2): a = 1+i*N; F += [(a+j, a+k, a+N+k), (a+j, a+N+k, a+N+j)]
    return v, F
def model(path, how, colour=(255, 255, 255)):
    m = Mesh(); T, N, F = [], [], []
    for l in open(path):
        w = l.split()
        if not w: continue
        if w[0] == 'v': m.point([float(q) for q in w[1:4]], colour or [int(float(q)) for q in w[4:7]])
        elif w[0] == 'vt': T.append((float(w[1])/128, float(w[2])/128))
        elif w[0] == 'vn': N.append(norm([float(q) for q in w[1:4]]))
        elif w[0] == 'f': q = [int(x)-1 for x in w[1:]]; F += [(q[0], b, c, how) for b, c in zip(q[1:], q[2:])]
    if len(N) == len(m.v): m.n = N
    if T: m.t = T
    m.f = F; return m.shine()
