"""What a scene is directed with: sixty times a second the eye, the light and a list of who moves, packed as src/main.c reads
them (Row, Item)."""
from kit import *
BAR = 112           # pictures in a bar
def ease(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def keys(k, soft=9):
    """A value through given (bar, value), without corners: a function of the bar."""
    t, v = np.array([a for a, _ in k], float), np.array([b for _, b in k], float); T = np.arange(t[0]-2, t[-1]+2, 1/37); a = np.array([np.interp(T, t, c) for c in (v.T if v.ndim > 1 else [v])])
    q = np.exp(-.5*(np.arange(-3*soft, 3*soft+1)/soft)**2); q /= q.sum(); a = np.array([np.convolve(np.pad(c, 3*soft, mode='edge'), q, 'valid') for c in a]); return lambda x: np.array([np.interp(x, T, c) for c in a]) if v.ndim > 1 else float(np.interp(x, T, a[0]))
class Scene:
    def __init__(s, names, hulls, words): s.names, s.hulls, s.words, s.rows = names, hulls, words, []
    def row(s, eye, see, sun, warm, cold, fogged, fog, shade, roll=0, veil=0, over=(0, 0, 0), drift=0, wind=0, lamp=(0, 0, 0, 0)):
        eye, see = V(*eye), V(*see); f = norm(see-eye); r = norm(np.cross(f, (0, 1, 0))); u = np.cross(r, f); c, d = np.cos(roll), np.sin(roll); r, u = r*c+u*d, u*c-r*d; s.eye, s.R, s.items = eye, np.stack([r, u, -f]), []; s.head = [struct.pack('<22f4I', *eye, *s.R.ravel(), *norm(sun), *lamp, *fog, shade, argb(fogged), argb(warm), argb(cold), argb(over, veil)), 0, struct.pack('<2f', drift, wind), bytes(128), (eye, np.stack([r, u, -f]))]; s.rows.append((s.head, s.items))
    def seen(s, at, r): p = s.R@(at-s.eye); return p[2] < r and abs(p[0]) < -p[2]*.58+r*1.2 and abs(p[1]) < -p[2]*.44+r*1.2
    def pack(s, i, at, m, size, arg, flags, c, a): return struct.pack('<3fH2BI12h', *at, i, int(np.clip(round(arg), 0, 255)), flags, argb(c, a), *np.clip(np.round(np.asarray(m)*8192), -32768, 32767).astype(int).ravel(), int(np.clip(round(size*256), 1, 32767)), -1, 0)
    def put(s, name, at, m=np.eye(3), size=1., k=1., c=(255, 255, 255), a=255):
        """k: 0 to 1, how much sun gets there, or how far to the second pose."""
        i, r = s.names[name]; at = V(*at)
        if a >= 1 and s.seen(at, r*size): s.items.append(s.pack(i, at, m, size, k*255, 0, c, a))
    def shadow(s, name, at, m, size, long): s.items.append(s.pack(s.hulls[name], V(*at), m, size, long/4, 1, (0, 0, 0), 255))
    def spot(s, name, at, wide, tall=None, c=(255, 255, 255), a=255, turn=0):
        """A picture that faces us; its solid is a square from -1 to 1."""
        t = (tall or wide)/wide; k = max(1, t); s.put(name, at, s.R.T@np.array([[np.cos(turn), -np.sin(turn), 0], [np.sin(turn), np.cos(turn), 0], [0, 0, 1]])@np.diag([1, t, 1])/k, wide*k/64, 0, c, a)
    def sky(s, name): s.put(name, s.eye)
    def say(s, w): s.head[1] = s.words.index(w)+1
    def look(s, P, every=8, w=200, h=150):
        """Which of what stands still is not hidden behind the rest, from each eye: the points of all of it, the nearest one kept."""
        S = []; big = np.ones(int(P[:, 3].max())+1, bool)
        for (h_, _) in s.rows[::every]+[s.rows[-1]]:
            eye, R = h_[4]; q = (P[:, :3]-eye.astype('f4'))@R.astype('f4').T; z = -q[:, 2]; k = z > 4; q, z, i = q[k], z[k], P[k, 3]; x = (w/2+q[:, 0]*w*.875/z); y = (h/2-q[:, 1]*w*.875/z); k = (x >= 0) & (x < w) & (y >= 0) & (y < h); at = y[k].astype(int)*w+x[k].astype(int); z, i = z[k], i[k].astype(int); o = np.argsort(-z); near = np.full(w*h, 1e9); near[at[o]] = z[o]; near = near.reshape(h, w); p = np.pad(near, 1, mode='edge'); near = np.maximum.reduce([p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]).ravel(); S.append(np.bincount(i[z <= near[at]*1.02+12], minlength=len(big)) > 0)
        for n, (h_, _) in enumerate(s.rows): a = n//every; m = np.logical_or.reduce(S[max(0, a-1):a+3]); h_[3] = np.packbits(np.pad(m, (0, 1024-len(m))), bitorder='little').tobytes()
        print('of', len(big), 'solids', round(float(np.mean([m.sum() for m in S])), 1), 'seen')
    def packed(s):
        """Every other row: what was between them serves to know who is who, for the demo puts them half way."""
        assert max(len(i) for _, i in s.rows) <= 512; o = []; F = np.dtype([('p', '<3f4'), ('w', '<u4'), ('c', '<u4'), ('m', '<i2', 9), ('s', '<i2'), ('e', '<i2', 2)]); A = [np.frombuffer(b''.join(i), F) if i else np.zeros(0, F) for _, i in s.rows]
        for n in range(0, len(A), 2):
            h, i = s.rows[n]; a = A[n].copy()
            if n+2 < len(A):
                b, c = A[n+1], A[n+2]; kind = lambda q: q['w'] & 0x01ffffff if 0 else (q['w'] & 0xffff) | (q['w'] >> 24 & 1) << 16; ka, kb, kc = kind(a), kind(b), kind(c)
                for k in np.unique(ka):
                    x, y, z = np.flatnonzero(ka == k), np.flatnonzero(kb == k), np.flatnonzero(kc == k)
                    if not len(z) or not len(y): continue
                    f = lambda q: np.concatenate([q['p'], q['m']/8192.*60], 1).astype(float); X, Y, Z = f(a[x]), f(b[y]), f(c[z]); mid = (X[:, None]+Z[None])/2; e = np.linalg.norm(mid[:, :, None]-Y[None, None], axis=3).min(2)+.02*np.linalg.norm(X[:, None]-Z[None], axis=2); free = set(range(len(z)))
                    for u in np.argsort(e.min(1)):
                        w = min(free, key=lambda j: e[u, j], default=None)
                        if w is not None and e[u, w] < 40: a['e'][x[u], 0] = z[w]; free.discard(w)
            o.append(h[0]+struct.pack('<2H', len(i), h[1])+h[2]+h[3]+a.tobytes())
        return o
