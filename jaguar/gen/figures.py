"""The axolotl, the monster and the letters: the same models as the other demos', in assets/models."""
import numpy as np
from kit import *
WHOLE = 160                              # the light a skin's own colours are kept at
def skins():
    """The two skins, one above the other, their edges spread so that nothing black shows."""
    o = []
    for n in ('pink', 'boss'):
        a = np.asarray(Image.open(f'assets/skin-{n}.png').convert('RGB')).astype(int); a = np.array(a); full = a.sum(2) > 24
        for _ in range(12):
            for d in ((0, 1), (0, -1), (1, 0), (-1, 0)): b, f = np.roll(a, d, (0, 1)), np.roll(full, d, (0, 1)); w = f & ~full; a[w] = b[w]; full |= w
        o.append(a)
    return np.vstack(o)
SKIN = skins()
def flat(uv):
    """The one colour of a piece of skin, or none."""
    A, B, C = uv; q = [((1-u-v)*A+u*B+v*C) for u in np.linspace(0, 1, 9) for v in np.linspace(0, 1-u, 9)]; c = np.array([SKIN[min(255, int(p[1])), min(127, int(p[0]))] for p in q], float)
    return np.median(c, axis=0) if (np.abs(c-np.median(c, axis=0)).max(1) > 34).mean() < .06 else None
def load(name, second=0, plain=False):
    s = Solid(); V, N, T, F, K = [], [], [], [], []
    for l in open(f'assets/models/{name}.obj'):
        w = l.split()
        if not w: continue
        if w[0] == 'v': V.append([float(x) for x in w[1:4]]); K.append([int(x) for x in w[4:7]])
        elif w[0] == 'vn': N.append([float(x) for x in w[1:4]])
        elif w[0] == 'vt': T.append([float(x) for x in w[1:3]])
        elif w[0] == 'f': F.append([int(x)-1 for x in w[1:]])
    s.v = [(x, -y, -z) for x, y, z in V]; s.i = [0]*len(V); s.n = [(x, -y, -z) for x, y, z in N]
    if T: s.uv = [(u, v+128*second) for u, v in T]
    for f in F:
        for a, b, c in zip([f[0]]*(len(f)-2), f[1:], f[2:]):
            q = np.array([s.uv[k] for k in (a, b, c)]) if T else None; m = (SKIN[tuple(np.clip(q.mean(0).astype(int)[::-1], 0, (255, 127)))] if plain else flat(q)) if T else np.array(K[a])
            s.face(a, c, b, 0 if m is None else paint((m/6).round()*6, True), skin=m is None)
    if not T: s.uv = [(0, 0)]*len(V)
    return s if s.n else s.shine()
def turned(s):
    s = [s][0]; o = Solid(); o.v = [(-x, y, z) for x, y, z in s.v]; o.i = s.i; o.n = [(-x, y, z) for x, y, z in s.n]; o.uv = s.uv; o.f = [(a, c, b, m) for a, b, c, m in s.f]; return o
def letter(c, r=6.5, deep=9):
    """A letter of our logo in few faces: strokes with a ridge, that shine as tubes do."""
    G = dict(A=[((-27, 38), (0, -38)), ((27, 38), (0, -38)), ((-17, 14), (17, 14))], X=[((-26, -38), (26, 38)), ((26, -38), (-26, 38))], N=[((-24, 38), (-24, -38)), ((-24, -38), (24, 38)), ((24, 38), (24, -38))], E=[((-23, -38), (-23, 38)), ((-23, -38), (24, -38)), ((-23, 0), (18, 0)), ((-23, 38), (24, 38))])
    a = [(26*np.sin(k*np.pi/5), -38*np.cos(k*np.pi/5)) for k in range(10)]; G['O'] = list(zip(a, a[1:]+a[:1])); s = Solid()
    for p, q in G[c]:
        p, q = np.array(p, float), np.array(q, float); d = (q-p)/np.linalg.norm(q-p); n = np.array([-d[1], d[0]]); e = 2 if c == 'O' else r*.8; p, q = p-d*e, q+d*e; o = (*(p+q)/2, 0); A = []
        for m in (p, q): A.append([s.point((*(m+n*r), 0)), s.point((*m, -deep)), s.point((*(m-n*r), 0))])
        o = (*(p+q)/2, 1)
        for k in range(2): s.face(A[0][k], A[0][k+1], A[1][k+1], 0, o); s.face(A[0][k], A[1][k+1], A[1][k], 0, o)      # nobody will see its back
    return s.shine()
