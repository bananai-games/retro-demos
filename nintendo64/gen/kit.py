"""Solids and pictures, as src/main.c reads them (Solid, Part, Batch, Corner). Here y goes up and lengths are the
world's; in the cartridge corners are eighths. A part is what is drawn in one way with one picture."""
import numpy as np, struct
from PIL import Image
SKIN, GRAIN, PLAIN, LIGHT, SHINE, WATER, GLOW, CHROME, LAMP, GLASS, VEIL = range(11); I4, IA8, CI4, RGBA16 = 16, 13, 8, 2
V = lambda *a: np.array(a, float)
def norm(v): v = np.asarray(v, float); return v/np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))
def rot(x=0, y=0, z=0):
    """About z, then x, then y, in turns of 1024."""
    x, y, z = (v*np.pi/512 for v in (x, y, z)); a, b, c, d, e, f = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[c*e+b*d*f, b*d*e-c*f, d*a], [a*f, a*e, -b], [b*c*f-d*e, d*f+b*c*e, c*a]])
class Data:
    """What stays in memory: everything the solids are made of, and where."""
    def __init__(s): s.b, s.pics = bytearray(), {}
    def put(s, b, k=8):
        while len(s.b) % k: s.b.append(0)
        s.b += b; return len(s.b)-len(b)
    def picture(s, key, make):
        if key not in s.pics: f, w, h, b, pal = make(); s.pics[key] = (f, w, h, s.put(b, 16), s.put(pal, 16) if pal else 0)
        return s.pics[key]
def i4(a): a = np.clip(np.round(np.asarray(a)*15), 0, 15).astype(int); return I4, a.shape[1], a.shape[0], (a[:, ::2] << 4 | a[:, 1::2]).astype('u1').tobytes(), b''
def ci4(im):
    """Sixteen colours chosen for this piece alone."""
    q = Image.fromarray(im).quantize(16, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE, kmeans=4); p = (q.getpalette() or [])[:48]; p = np.array(p+[0]*(48-len(p))).reshape(-1, 3); a = np.asarray(q); c = p*31//255
    return CI4, a.shape[1], a.shape[0], (a[:, ::2] << 4 | a[:, 1::2]).astype('u1').tobytes(), (c[:, 0] << 11 | c[:, 1] << 6 | c[:, 2] << 1 | 1).astype('>u2').tobytes()
def rgba16(im): c = np.asarray(im).astype(int)*31//255; return RGBA16, c.shape[1], c.shape[0], (c[..., 0] << 11 | c[..., 1] << 6 | c[..., 2] << 1 | 1).astype('>u2').tobytes(), b''
class Mesh:
    """Corners (place, look, colour, place on the picture) and faces, each with its way of being drawn."""
    def __init__(s): s.v, s.n, s.c, s.t, s.f, s.w = [], [], [], [], [], []
    def point(s, p, c=(255, 255, 255), t=(0, 0), n=None): s.v.append(V(*p)); s.c.append(tuple(c)+(255,)*(4-len(c))); s.t.append(tuple(t)); s.n.append(n); return len(s.v)-1
    def face(s, a, b, c, how): s.f.append((a, b, c, how))
    def four(s, a, b, c, d, how): s.face(a, b, c, how); s.face(a, c, d, how)
    def grid(s, P, C, T, how, loop=False):
        """P[i][j]: rows of points, joined; seen from where i goes up and j goes round to the right."""
        K = [[s.point(p, c, t) for p, c, t in zip(*r)] for r in zip(P, C, T)]
        for a, b in zip(K, K[1:]):
            for j in range(len(a)-(0 if loop else 1)): q = (j+1) % len(a); s.four(a[j], a[q], b[q], b[j], how)
        return K
    def add(s, m, at=(0, 0, 0), R=np.eye(3), k=1.):
        o = len(s.v); s.v += [np.asarray(R)@p*k+at for p in m.v]; s.n += [None if n is None else np.asarray(R)@n for n in m.n]; s.c += m.c; s.t += m.t; s.f += [(a+o, b+o, c+o, h) for a, b, c, h in m.f]
    def shine(s, flat=False):
        """How each corner looks: with its neighbours in the same place, whatever their picture."""
        A = {}; k = lambda p: tuple(np.round(p, 1)); P = np.array(s.v)
        for a, b, c, _ in s.f:
            n = np.cross(P[b]-P[a], P[c]-P[a])
            for i in (a, b, c): A[k(P[i])] = A.get(k(P[i]), 0)+n
        s.n = [n if n is not None else norm(A.get(k(p), V(0, 1, 0))) for n, p in zip(s.n, s.v)]; return s
def solid(D, m, m2=None):
    """The mesh, and a second pose of it, in handfuls of 48 corners; returns where it is."""
    out, out2, parts, seen = [], [], [], {}
    for f in m.f: seen.setdefault((f[3][0], f[3][1] and f[3][1][0]), (f[3], []))[1].append(f[:3])      # by its picture's name
    for how, F in sorted(seen.values(), key=lambda q: q[0][0]):
        kind, pic = how; org = (0, 0); f, w, h, tex, pal = (0, 0, 0, 0, 0)
        if pic: f, w, h, tex, pal = D.picture(*pic[:2]); org = pic[2] if len(pic) > 2 else org
        B, have, tri = [], {}, []; F = list(F)
        def flush():
            if tri: B.append((len(out)-len(have), len(have), len(tri), D.put(bytes(sum(tri, ())), 1))); have.clear(); tri.clear()
        while F:            # the face that brings the fewest new corners goes next
            best = min(range(min(len(F), 400)), key=lambda i: (sum(q not in have for q in F[i]), i)); g = F.pop(best)
            if len(have)+sum(q not in have for q in g) > 48 or len(tri) > 250: flush()
            for q in g:
                if q not in have:
                    have[q] = len(have)
                    for o, M in ((out, m),)+(((out2, m2),) if m2 else ()):
                        n = np.round(np.clip(M.n[q], -1, 1)*(15, 31, 15)).astype(int); st = np.clip(np.round((np.array(M.t[q], float)-org)*32), -32768, 32767).astype(int); c = M.c[q]; p = np.round(M.v[q]*8).astype(int); assert abs(p).max() < 32768, p; o.append(struct.pack('>3hH4B2h', *p, (n[0] & 31) << 11 | (n[1] & 63) << 5 | n[2] & 31, *(int(np.clip(v, 0, 255)) for v in c), *st))
            tri.append(tuple(have[q] for q in g))
        flush(); parts.append(struct.pack('>2B3H3I', kind, f, w, h, len(B), tex, pal, D.put(b''.join(struct.pack('>H2BI', *b) for b in B))))
    a = D.put(b''.join(out), 16); b = D.put(b''.join(out2), 16) if m2 else 0; p = D.put(b''.join(parts)); return D.put(struct.pack('>2H3I', len(out), len(parts), a, b, p))
# ---- models that wear a skin: 128 by 128 is too much for the RDP's four KB, so each face takes the window that holds it
def model(path, skin, how=None, colour=None, wide=64):
    m = Mesh(); T, N, F = [], [], []
    for l in open(path):
        w = l.split()
        if not w: continue
        if w[0] == 'v': m.point([float(q) for q in w[1:4]], colour or ((255, 255, 255) if skin is not None else [int(float(q)) for q in w[4:7]]))
        elif w[0] == 'vt': T.append((float(w[1])+.5, float(w[2])+.5))
        elif w[0] == 'vn': N.append([float(q) for q in w[1:4]])
        elif w[0] == 'f': q = [int(x)-1 for x in w[1:]]; F += [(q[0], b, c) for b, c in zip(q[1:], q[2:])]
    if N and len(N) == len(m.v): m.n = [norm(n) for n in N]
    if T: m.t = T
    m.f = [(*f, how) for f in F]
    if None in [n if n is None else 0 for n in m.n]: m.shine()
    if skin is None: return m
    m.f = []
    name, im = skin; U = np.array([[T[k] for k in f] for f in F]); lo, hi = np.floor(U.min(1)-1).clip(0, 128), np.ceil(U.max(1)+1).clip(0, 128); left = set(range(len(F)))
    while left:             # the window that holds the most, again and again
        L = sorted(left); best = (0,)
        for x in range(0, 129-wide, 8):
            for y in range(0, 129-wide, 8): inside = [k for k in L if (lo[k] >= (x, y)).all() and (hi[k] <= (x+wide, y+wide)).all()]; best = max(best, (len(inside), -x, -y, inside))
        if not best[0]: k = L[0]; x, y = np.clip(lo[k], 0, 128-wide).astype(int); inside = [k]
        else: _, x, y, inside = best; x, y = -x, -y
        for k in inside: m.f.append((*F[k], (SKIN, ((name, x, y), (lambda x=x, y=y: ci4(im[y:y+wide, x:x+wide])), (x, y))))); left.discard(k)
    return m
def ways(m, how):
    """The same solid, drawn another way over itself."""
    o = Mesh(); o.v, o.n, o.c, o.t = m.v, m.n, m.c, m.t; o.f = [(a, b, c, how) for a, b, c, _ in m.f]; return o
