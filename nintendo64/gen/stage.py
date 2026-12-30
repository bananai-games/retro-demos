"""What a scene is directed with: thirty times a second the eye, the light and a list of solids, packed as src/main.c
reads them (Row, Item)."""
from kit import *
BAR = 56            # pictures in a bar
sin = lambda a: np.sin(a*np.pi/512)
def ease(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def keys(k, soft=9):
    """A value through given (bar, value), without corners: a function of the bar."""
    t, v = np.array([a for a, _ in k], float), np.array([b for _, b in k], float); T = np.arange(t[0]-2, t[-1]+2, 1/37); a = np.array([np.interp(T, t, c) for c in (v.T if v.ndim > 1 else [v])])
    q = np.exp(-.5*(np.arange(-3*soft, 3*soft+1)/soft)**2); q /= q.sum(); a = np.array([np.convolve(np.pad(c, 3*soft, mode='edge'), q, 'valid') for c in a]); return lambda x: np.array([np.interp(x, T, c) for c in a]) if v.ndim > 1 else float(np.interp(x, T, a[0]))
rgba = lambda c, a=255: struct.unpack('>I', bytes(int(np.clip(v, 0, 255)) for v in (*c[:3], a)))[0]
FOCAL = 250
class Scene:
    def __init__(s, names, words): s.names, s.words, s.rows, s.under = names, words, [], None
    def row(s, eye, see, sun, warm, cold, fogged, fog, roll=0, veil=0, over=(0, 0, 0)):
        """sun: where it is, from anywhere; warm, cold: its light, and what is everywhere; fog: from here, all there."""
        eye, see = V(*eye), V(*see); f = norm(see-eye); r = norm(np.cross(f, (0, 1, 0))); u = np.cross(r, f); c, d = np.cos(roll), np.sin(roll); r, u = r*c+u*d, u*c-r*d; s.eye, s.R, s.solids, s.blends = eye, np.stack([r, u, -f]), [], []
        s.rows.append((struct.pack('>17f4I', *eye, *s.R.ravel(), *fog, *norm(sun), rgba(fogged), rgba(warm), rgba(cold), rgba(over, veil)), s.solids, s.blends)); s.word = 0; s.rows[-1] = [*s.rows[-1], 0]
    def seen(s, at, r): p = s.R@(at-s.eye); return p[2] < r and abs(p[0]) < -p[2]*160/FOCAL+r*1.2 and abs(p[1]) < -p[2]*120/FOCAL+r*1.2
    def pack(s, name, at, m, size, arg, c, a): return struct.pack('>H2BI3f10h', s.names[name][0], int(np.clip(round(arg), 0, 255)), int(np.linalg.det(m) < 0), rgba(c, a), *at, *np.clip(np.round(np.asarray(m)*8192), -32768, 32767).astype(int).ravel(), int(np.clip(round(size*256), 1, 32767)))
    def put(s, name, at, m=np.eye(3), size=1., to=0., c=(255, 255, 255), a=255):
        """to: 0 to 1, half way to the second pose."""
        at = V(*at)
        if s.under is not None:       # a floor like a mirror: everything once more, upside down
            u = V(at[0], 2*s.under-at[1], at[2])
            if s.seen(u, s.names[name][1]*size): s.solids.append((s.names[name][2]+20, s.pack(name+'.' if name+'.' in s.names else name, u, np.diag([1, -1, 1])@m, size, to*255, c, a)))
        if s.seen(at, s.names[name][1]*size): s.solids.append((s.names[name][2], s.pack(name, at, m, size, to*255, c, a)))
    def blend(s, name, at, m=np.eye(3), size=1., arg=0, c=(255, 255, 255), a=255, near=0):
        """What shows through: after all the solids, the far ones first."""
        at = V(*at)
        if a >= 1 and s.seen(at, s.names[name][1]*size): s.blends.append((np.linalg.norm(at-s.eye)-near, s.pack(name, at, m, size, arg, c, a)))
    def spot(s, name, at, wide, tall=None, c=(255, 255, 255), a=255, turn=0, near=0):
        """A picture that faces us; its solid is a square from -1 to 1."""
        t = (tall or wide)/wide; q = np.array([[np.cos(turn), -np.sin(turn), 0], [np.sin(turn), np.cos(turn), 0], [0, 0, 1]])@np.diag([1, t, 1]); k = max(1, t); s.blend(name, at, s.R.T@q/k, wide*k/64, 0, c, a, near)
    def sky(s, name, m=np.eye(3), size=1., c=(255, 255, 255)): s.solids.append((-1, s.pack(name, s.eye, m, size, 0, c, 255)))
    def say(s, w): s.rows[-1][3] = s.words.index(w)+1
    def packed(s):
        o = []
        for h, a, b, w in s.rows: I = [q for _, q in sorted(a, key=lambda q: q[0])]+[q for _, q in sorted(b, key=lambda q: -q[0])]; assert len(I) <= 160, len(I); o.append(h+struct.pack('>2H', len(I), w)+b''.join(I))
        return o
