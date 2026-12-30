"""What the other scenes are built from: solids of revolution, ribbons, stretches of ground, blades, drops."""
from places import *
def lathe(prof, N, how, c, k=(1, 1), smooth=True):
    """prof: (radius, height) going up; c: a colour, or one for each height; k: how much picture round and up."""
    A = np.arange(N+1)*2*np.pi/N; m = Mesh(); C = c if isinstance(c, list) else [c]*len(prof); L = np.cumsum([0]+[np.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(prof, prof[1:])])
    m.grid([[V(np.cos(-a)*r, y, np.sin(-a)*r) for a in A] for r, y in prof], [[q]*(N+1) for q in C], [[(j/N*64*k[0], l*k[1]) for j in range(N+1)] for l in L], how); return m.shine()
def tube(P, R, N, how, c, k=1.):
    """A pipe along points; R: how thick at each."""
    m = Mesh(); P = [V(*p) for p in P]; G = []; T = []; l = 0
    for i, p in enumerate(P):
        d = norm(P[min(i+1, len(P)-1)]-P[max(i-1, 0)]); u = norm(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))); v = np.cross(d, u); r = R[i] if hasattr(R, '__len__') else R; l += np.linalg.norm(p-P[i-1]) if i else 0
        G.append([p+(u*np.cos(a)+v*np.sin(a))*r for a in np.arange(N+1)*2*np.pi/N]); T.append([(j/N*32, l*k) for j in range(N+1)])
    C = c if isinstance(c, list) else [c]*len(P); m.grid(G, [[q]*(N+1) for q in C], T, how); return m.shine()
def egg(r, c, how, N=10, H=7, s=(1, 1, 1), k=1.):
    """A smooth ball, stretched; c: a colour, or a function of the height from -1 to 1."""
    f = c if callable(c) else (lambda h: c); m = lathe([(max(.02, np.cos(e))*r, np.sin(e)*r) for e in np.linspace(-np.pi/2, np.pi/2, H)], N, how, [f(np.sin(e)) for e in np.linspace(-np.pi/2, np.pi/2, H)], (2*k, 32*k/r)); m.v = [v*V(*s) for v in m.v]; m.n = [norm(n/V(*s)) for n in m.n]; return m
def both(m): m.f += [(a, c, b, h) for a, b, c, h in m.f]; return m
def blade(high, wide, lean, c0, c1, n=5, how=(PLAIN, None), fold=.18):
    """A blade of grass, folded along its middle, seen from both sides; it leans towards x."""
    m = Mesh(); P, C, T = [], [], []
    for i in range(n+1): h = i/n; w = wide*(1-h**1.6)*(.75+.5*h)+.5; x = lean*h**2; y = high*(h-.18*h**2*min(1.5, abs(lean)/high)); P.append([V(x, y, w), V(x+w*fold, y, 0), V(x, y, -w)]); C.append([np.array(c0)*(1-h)+np.array(c1)*h]*3); T.append([(0, h*64), (16, h*64), (32, h*64)])
    m.grid(P, C, T, how); m.n = [norm(V(.35, .75, .3 if i % 3 == 0 else -.3)) for i in range(len(m.v))]; return both(m)
def strip(X, Z, at, colour, how, k=.16, alpha=None):
    """Ground seen from above: X, from left to right; Z, going away; at(x, z): the corner; colour(x, z)."""
    m = Mesh(); o = Z[0]*k//64*64; P = [[V(*at(x, z)) for x in X] for z in Z]; m.grid(P, [[colour(x, z) for x in X] for z in Z], [[(p[0]*k, z*k-o) for p in r] for r, z in zip(P, Z)], how); return m
def scatter(m, what, at, R=None, k=1.): m.add(what, V(*at), np.eye(3) if R is None else R, k)
def spots_skin(base, dot, n, r, seed, w=64, extra=None):
    """A skin of dots, that begins again at its sides."""
    R = np.random.default_rng(seed); y, x = np.mgrid[:w, :w].astype(float); c = np.zeros((w, w, 3))+np.array(base); 
    for i in range(n): a, b, q = R.uniform(0, w), R.uniform(4, w-4), r*R.uniform(.7, 1.3); d = np.hypot((x-a+w/2) % w-w/2, y-b); k = np.clip(q-d+.5, 0, 1)[..., None]; c = c*(1-k)+np.array(dot)*k
    return c.clip(0, 255).astype('u1') if extra is None else extra(c, x, y).clip(0, 255).astype('u1')
def skin(name, im): return SKIN, (name, lambda: ci4(im))
def palm():
    """A palm of few faces, for the many far ones."""
    m = tube([(0, -8, 0), (6, 50, 0), (0, 104, 0)], [8, 6, 4], 5, (PLAIN, None), (170, 120, 80)); p = blade(30, 11, 62, (30, 130, 50), (90, 200, 90), 2)
    for j in range(6): m.add(p, V(0, 102, 0), rot(0, j*171)@rot(0, 0, -60))
    return m
def drop3(r): return egg(r, (225, 240, 255), MIRROR, 8, 6)
def beam(w0, w1, high, c=(255, 244, 190), a=120):
    """Light that comes down: a sheet that fades towards its sides and its foot."""
    m = Mesh(); m.grid([[V(x*w1, 0, 0) for x in (-1, 0, 1)], [V(x*w0, high, 0) for x in (-1, 0, 1)]], [[(*c, 0)]*3, [(*c, 0), (*c, a), (*c, 0)]], [[(0, 0)]*3]*2, (VEIL, None)); return m.shine()
bark = lambda: i4(np.clip(.72+.16*noise(64, 64, 15, 1.0, squash=.2), .3, 1))
sand = lambda: i4(np.clip(.82+.09*noise(64, 64, 17, .6)+.05*noise(64, 64, 18, 0), .4, 1))
layers = lambda: i4(np.clip(.78+.12*noise(64, 64, 19, 1.0)+.10*np.sin(np.mgrid[:64, :64][0]*np.pi/8+noise(64, 64, 20, 1.8)*.8), .3, 1))
caustic = lambda: i4(np.clip(.42+.5*np.clip(1-np.abs(noise(64, 64, 22, 1.5))*2.6, 0, 1), 0, 1))
BARK, SAND, LAYER, RIPPLE = (GRAIN, ('bark', bark)), (GRAIN, ('sand', sand)), (GRAIN, ('layers', layers)), (WATER, ('caustic', caustic))
