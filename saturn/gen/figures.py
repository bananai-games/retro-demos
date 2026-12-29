"""The axolotl, the giant, the letters: the models of our other demos, in assets/models."""
from kit import *
def skin(n):
    """A skin, its edges spread so that nothing black shows."""
    a = np.array(Image.open(f'assets/skin-{n}.png').convert('RGB')).astype(int); full = a.sum(2) > 24
    for _ in range(12):
        for d in ((0, 1), (0, -1), (1, 0), (-1, 0)): b, f = np.roll(a, d, (0, 1)), np.roll(full, d, (0, 1)); w = f & ~full; a[w] = b[w]; full |= w
    return a
SKINS = {n: skin(n) for n in ('pink', 'boss')}
def flat(uv, S):
    """The one colour of a piece of skin, or none."""
    A, B, C = uv; q = [((1-u-v)*A+u*B+v*C) for u in np.linspace(0, 1, 9) for v in np.linspace(0, 1-u, 9)]; c = np.array([S[min(127, int(p[1])), min(127, int(p[0]))] for p in q], float)
    return np.median(c, axis=0) if (np.abs(c-np.median(c, axis=0)).max(1) > 34).mean() < .04 else None
def load(name, of, pose=0, mirror=0):
    """of: whose skin; pose: from the first, 0, to the second, 1."""
    s = Solid(); s.skin = SKINS[of]; V, T, F, B = [], [], [], []
    for l in open(f'assets/models/{name}.obj'):
        w = l.split()
        if not w: continue
        if w[0] == 'v': V.append([float(x) for x in w[1:4]])
        elif w[0] == 'w': B.append([float(x) for x in w[1:4]])
        elif w[0] == 'vt': T.append([float(x) for x in w[1:3]])
        elif w[0] == 'f': F.append([int(x)-1 for x in w[1:]])
    if B and pose: V = [[a+(b-a)*pose for a, b in zip(p, q)] for p, q in zip(V, B)]
    at, to = {}, []                      # corners in one place shine alike and are turned once; each face keeps its own piece of skin
    for v, t in zip(V, T):
        k = (*(round(x, 1) for x in v), *t)
        if k not in at: at[k] = len(s.v); s.v.append((v[0], -v[1], -v[2])); s.uv.append(t)
        to.append(at[k])
    for f in F:
        for a, b, c in zip([f[0]]*(len(f)-2), f[1:], f[2:]):
            a, b, c = to[a], to[c], to[b]
            if len({s.v[k] for k in (a, b, c)}) < 3: continue
            m = flat(np.array([s.uv[k] for k in (a, b, c)]), s.skin); s.f.append((a, b, c, -1 if m is None else paint((m/10).round()*10, mirror=mirror)))
    s.shine(); N = {}
    for v, n in zip(s.v, s.n): k = tuple(round(x, 1) for x in v); N[k] = N.get(k, 0)+np.array(n)
    s.n = [tuple(N[k]/max(1e-6, np.linalg.norm(N[k]))) for k in (tuple(round(x, 1) for x in v) for v in s.v)]; return s
def turned(s):
    o = Solid(); o.skin = s.skin; o.v = [(-x, y, z) for x, y, z in s.v]; o.n = [(-x, y, z) for x, y, z in s.n]; o.uv = s.uv; o.f = [(a, c, b, m) for a, b, c, m in s.f]; return o
def letter(c, m, r=6.5, deep=9):
    """A letter of our logo: strokes with a ridge, that shine as tubes do."""
    G = dict(A=[((-27, 38), (0, -38)), ((27, 38), (0, -38)), ((-17, 14), (17, 14))], X=[((-26, -38), (26, 38)), ((26, -38), (-26, 38))], N=[((-24, 38), (-24, -38)), ((-24, -38), (24, 38)), ((24, 38), (24, -38))], E=[((-23, -38), (-23, 38)), ((-23, -38), (24, -38)), ((-23, 0), (18, 0)), ((-23, 38), (24, 38))])
    a = [(26*np.sin(k*np.pi/7), -38*np.cos(k*np.pi/7)) for k in range(14)]; G['O'] = list(zip(a, a[1:]+a[:1])); s = Solid()
    for p, q in G[c]:
        p, q = np.array(p, float), np.array(q, float); d = (q-p)/np.linalg.norm(q-p); n = np.array([-d[1], d[0]]); e = 2 if c == 'O' else r*.8; p, q = p-d*e, q+d*e; A = []
        for w in (p, q): A.append([s.point((*(w+n*r), 0)), s.point((*w, -deep)), s.point((*(w-n*r), 0))])
        for k in range(2): s.four(A[0][k], A[0][k+1], A[1][k+1], A[1][k], m, (*(p+q)/2, 2))
    return s.shine()
