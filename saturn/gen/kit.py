"""What the generators share: colours, solids made of quadrilaterals, and how they are packed for the machine."""
import numpy as np, struct
from PIL import Image
rgb = lambda c: 0x8000 | int(np.clip(round(c[2]/255*31), 0, 31)) << 10 | int(np.clip(round(c[1]/255*31), 0, 31)) << 5 | int(np.clip(round(c[0]/255*31), 0, 31))
MATTER = [None]                          # the paints; the first is for what wears a skin
LIGHT = {}
def begin(shade, sun, haze, thick=.92, skin=(15, 13, 9)):
    """A new scene: the colour of its shadows, of its sun, of its distance."""
    LIGHT.update(shade=np.array(shade), sun=np.array(sun), haze=np.array(haze, float), thick=thick, skin=np.array(skin)); MATTER[1:] = []; TILES.__init__()
def paint(c, glow=0, mirror=0):
    c = (*(int(v) for v in c), glow, mirror)
    if c not in MATTER: MATTER.append(c)
    return MATTER.index(c)
def paints():
    """For each paint, in sixteen steps of haze: 32 lights as VDP1 adds them, the colour they are added to, its row in the mirror."""
    o = bytearray(); step = np.arange(32)[:, None]/31
    for m in MATTER:
        for f in range(16):
            h = (f/15)**1.3*LIGHT['thick']; dark = (LIGHT['shade'].mean()-.56)*9
            if m is None: t = 16+(step-.55)*LIGHT['skin']+dark+h*(LIGHT['haze']/255*31-13)*.8; base, mirror = 0, 0
            else:
                c = np.array(m[:3], float); lit = c*(LIGHT['shade']+LIGHT['sun']*1.15*step+m[3])+np.array([255, 205, 150])*.30*np.maximum(0, step-.72)/.28; lit = np.minimum(255, lit)*(1-h)+LIGHT['haze']*h
                b = np.round(lit.mean(0)/255*31); t = 16+lit/255*31-b; base, mirror = 0x8000 | int(b[2]) << 10 | int(b[1]) << 5 | int(b[0]), m[4]
            t = np.clip(np.round(t), 0, 31).astype(int); o += struct.pack('>32H', *(0x8000 | t[:, 2] << 10 | t[:, 1] << 5 | t[:, 0]).tolist())+struct.pack('>HH', base, 8+mirror)
    return bytes(o)
def rot(x=0, y=0, z=0):
    """About z, then x, then y, in turns of 1024, as turn() in src/main.c."""
    x, y, z = (v*np.pi/512 for v in (x, y, z)); a, b, c, d, e, f = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[c*e+b*d*f, b*d*e-c*f, d*a], [a*f, a*e, -b], [b*c*f-d*e, d*f+b*c*e, c*a]])
def angles(m):
    x = np.arcsin(np.clip(-m[1, 2], -1, 1)); return [round(v*512/np.pi) & 1023 for v in (x, np.arctan2(m[0, 2], m[2, 2]), np.arctan2(m[1, 0], m[1, 1]))]
class Tiles:
    """The pieces of skin, one for each face that wears it, as VDP1 wants them: whole pictures, eight dots wide at least."""
    def __init__(s): s.data, s.list, s.seen = bytearray(), [], {}
    def add(s, a):
        """a: high by wide by 3."""
        d = np.array([[rgb(c) for c in l] for l in a], '>u2').tobytes(); q = (d, a.shape)
        if q not in s.seen:
            while len(s.data) % 8: s.data.append(0)
            s.seen[q] = len(s.list); s.list.append((len(s.data), a.shape[1], a.shape[0])); s.data += d
        return s.seen[q]
TILES = Tiles()
class Solid:
    """Corners (x, y down, z away) with a direction each; faces of three corners, joined in fours when packed."""
    def __init__(s): s.v, s.n, s.uv, s.f, s.skin, s.big = [], [], [], [], None, 32
    def point(s, p): s.v.append(tuple(p)); return len(s.v)-1
    def face(s, a, b, c, m, out=None):
        """out: a point inside; the face is turned to look away from it."""
        if out is not None:
            A, B, C = (np.array(s.v[k], float) for k in (a, b, c))
            if np.dot(np.cross(B-A, C-A), (A+B+C)/3-np.array(out)) > 0: b, c = c, b
        s.f.append((a, b, c, m))
    def four(s, a, b, c, d, m, out): s.face(a, b, c, m, out); s.face(a, c, d, m, out)
    def shine(s):
        """Directions from the faces around each corner."""
        N = np.zeros((len(s.v), 3)); A = np.array(s.v, float)
        for a, b, c, _ in s.f:
            n = -np.cross(A[b]-A[a], A[c]-A[a])
            for q in (a, b, c): N[q] += n
        s.n = [tuple(x/max(1e-6, np.linalg.norm(x))) for x in N]; return s
    def join(s, bent=.80):
        """Pairs of faces with a side in common, as flat and as square as can be."""
        A = np.array(s.v, float); T = [f[:3] for f in s.f]; M = [f[3] for f in s.f]; N = [-np.cross(A[b]-A[a], A[c]-A[a]) for a, b, c in T]; N = [n/max(1e-9, np.linalg.norm(n)) for n in N]; E = {}; P = []
        for i, t in enumerate(T):
            for k in range(3): E[t[k], t[(k+1) % 3]] = (i, k)
        for (a, b), (i, k) in E.items():
            j = E.get((b, a))
            if not j or j[0] <= i or M[i] != M[j[0]]: continue
            j, l = j; p, q, r = T[i][(k+2) % 3], a, b; d = T[j][(l+2) % 3]; Q = (p, q, d, r); flat = N[i]@N[j]
            if flat < bent: continue
            c = [np.cross(A[Q[(e+1) % 4]]-A[Q[e]], A[Q[(e+2) % 4]]-A[Q[(e+1) % 4]]) for e in range(4)]
            if any(-x@N[i] <= 0 for x in c): continue
            w = [abs(np.dot(*(lambda u, v: (u/np.linalg.norm(u), v/np.linalg.norm(v)))(A[Q[(e+1) % 4]]-A[Q[e]], A[Q[(e+2) % 4]]-A[Q[(e+1) % 4]]))) for e in range(4)]; P.append((max(w)+(1-flat)*2, i, j, Q))
        used, o = set(), []
        for _, i, j, Q in sorted(P):
            if i in used or j in used: continue
            used |= {i, j}; o.append((Q, M[i]))
        return o+[((*t, t[2]), M[i]) for i, t in enumerate(T) if i not in used]
    def pack(s, like=None):
        """like: the solid this one is another pose of."""
        o = bytearray(); c = lambda x: int(max(-32768, min(32767, round(x)))); s.faces = like.faces if like else [(*Q, m if m >= 0 else 0x8000 | s.tile(Q), 0) for Q, m in s.join()]
        for p, n in zip(s.v, s.n): o += struct.pack('>6h', *(c(x*4) for x in p), *(c(x*256) for x in n))     # places in quarters, directions in 256ths
        if not like: o += b''.join(struct.pack('>6H', *f) for f in s.faces)
        return struct.pack('>4H', len(s.v), 0 if like else len(s.faces), int(max(np.linalg.norm(p) for p in s.v))+1, 0)+bytes(o)
    def tile(s, Q):
        big = s.big
        U = np.array([s.uv[k] for k in Q], float); long = lambda a, b: np.linalg.norm(U[a]-U[b]); w = int(np.clip(np.ceil(max(long(0, 1), long(2, 3))/8), 1, big//8))*8; h = int(np.clip(np.ceil(max(long(1, 2), long(3, 0))), 4, big))
        x, y = np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/h); x, y = x[..., None], y[..., None]; p = (U[0]*(1-x)+U[1]*x)*(1-y)+(U[3]*(1-x)+U[2]*x)*y; q = np.clip(p.astype(int), 0, 127); return TILES.add(s.skin[q[..., 1], q[..., 0]])
