"""The scenery of the six scenes, and the pictures of their planes and skies."""
from kit import *
ROCK = [(172, 108, 100), (182, 116, 102), (162, 100, 102), (190, 124, 106)]; GRASS = [(96, 130, 84), (120, 146, 80)]
def tube(path, size, sides, seed, flat=.8, paints=ROCK):
    """A rough tube of rock along a path (places, thickness for each)."""
    R = np.random.default_rng(seed); s = Solid(); P = np.array(path, float); A = []; M = [paint(c, mirror=1+k % 2) for k, c in enumerate(paints)]
    for i, p in enumerate(P):
        d = P[min(i+1, len(P)-1)]-P[max(i-1, 0)]; d /= np.linalg.norm(d); u = np.cross(d, [0, 0, 1.]); u /= np.linalg.norm(u); v = np.cross(d, u); A.append([s.point(p+(u*np.cos(a)+v*np.sin(a)*flat)*size[i]*R.uniform(.78, 1.2)) for a in np.arange(sides)*2*np.pi/sides])
    for i in range(len(P)-1):
        o = (P[i]+P[i+1])/2
        for k in range(sides): q = (k+1) % sides; s.four(A[i][k], A[i][q], A[i+1][q], A[i+1][k], M[int(R.integers(len(M)))], o)
    return s, A, M
def arch(wide, high, thick, seed, n=11, sides=7):
    a = np.linspace(0, np.pi, n); path = [(-wide*np.cos(t), 26-high*np.sin(t)**.8, 14*np.sin(t*3+seed)) for t in a]; s, _, _ = tube(path, [thick*(1.35-.55*np.sin(t)) for t in a], sides, seed); return s.shine()
def stack(high, thick, seed, sides=7, n=5):
    path = [(12*np.sin(k*2+seed), 26-(high+26)*k/n, 10*np.cos(k+seed)) for k in range(n+1)]; s, A, _ = tube(path, [thick*(1.25-.5*(k/n)+.12*np.sin(k*2.1+seed)) for k in range(n+1)], sides, seed, 1); G = [paint(c, mirror=3) for c in GRASS]; top = s.point(np.mean([s.v[i] for i in A[-1]], axis=0)+[0, -thick*.35, 0])
    for k in range(sides): s.face(A[-1][k], A[-1][(k+1) % sides], top, G[k % 2], path[-2])
    return s.shine()
def prism(s, at, r0, r1, high, m, sides=6, lean=0):
    x, y, z = at; A = [[s.point((x+k*lean+(r0, r1)[k]*np.cos(a), y-high*k, z+(r0, r1)[k]*np.sin(a))) for a in (np.arange(sides)+.5)*2*np.pi/sides] for k in (0, 1)]
    for k in range(sides): q = (k+1) % sides; s.four(A[0][k], A[0][q], A[1][q], A[1][k], m, (x+lean/2, y-high/2, z))
    return A
def box(s, a, b, m, sides='xXzZyY'):
    P = [s.point((a[0] if not k & 1 else b[0], a[1] if not k & 2 else b[1], a[2] if not k & 4 else b[2])) for k in range(8)]; o = tuple((np.array(a)+b)/2)
    for n, q in dict(x=(0, 2, 6, 4), X=(1, 3, 7, 5), y=(0, 1, 5, 4), Y=(2, 3, 7, 6), z=(0, 1, 3, 2), Z=(4, 5, 7, 6)).items():
        if n in sides: s.four(*q, m, o)
STONE, WARM, GOLD = (196, 206, 220), (226, 200, 170), (250, 206, 96)
def column(high, broken=False):
    s = Solid(); m = paint(STONE, mirror=1); g = paint(GOLD, mirror=2); prism(s, (0, 0, 0), 50, 40, high, m, 8); prism(s, (0, 2, 0), 70, 62, 26, paint(WARM, mirror=2), 8)
    if not broken: box(s, (-62, -high-36, -62), (62, -high, 62), g)
    return s.shine()
def lintel(wide): s = Solid(); box(s, (-wide, -590, -50), (wide, -530, 50), paint(WARM, mirror=2)); return s.shine()
def temple():
    s = Solid(); [box(s, (-620+90*k, -44*(k+1), 90*k), (620-90*k, -44*k, 700), paint((STONE, WARM)[k % 2], mirror=1+k % 2), 'xXyz') for k in range(3)]
    for x in (-340, -130, 130, 340): prism(s, (x, -132, 330), 46, 38, 330, paint(STONE, mirror=1), 7)
    box(s, (-430, -530, 270), (430, -462, 600), paint(WARM, mirror=2), 'xXYz'); a = [s.point((-460, -530, 268)), s.point((460, -530, 268)), s.point((0, -740, 268))]; s.face(*a, paint(GOLD, mirror=2), (0, -600, 900)); return s.shine()
def weed(high, seed, c=(90, 200, 120)):
    R = np.random.default_rng(seed); s = Solid(); m = paint(c, mirror=3)
    for k in range(3):
        x, z = R.uniform(-40, 40, 2); w = 11; P = [[s.point((x+d*w*(1-j/4)+24*np.sin(j*1.3+k), -high*j/3.4*R.uniform(.8, 1), z+d*4)) for d in (-1, 1)] for j in range(4)]
        for j in range(3): a, b = P[j]; c0, d = P[j+1]; s.face(a, b, d, m); s.face(a, d, c0, m); s.face(b, a, c0, m); s.face(b, c0, d, m)
    s.n = [(0, -.5, -.86)]*len(s.v); return s
def coral(seed, c):
    R = np.random.default_rng(seed); s = Solid()
    for k in range(3): prism(s, (R.uniform(-50, 50), 10, R.uniform(-30, 30)), R.uniform(18, 30), R.uniform(8, 16), R.uniform(80, 190), paint(c[k % len(c)]), 5, R.uniform(-50, 50))
    return s.shine()
def shoal(c1, c2, seed, wag=0, n=7):
    """n small fish swimming towards -z."""
    q = np.random.default_rng(seed); s = Solid(); a, b = paint(c1), paint(c2)
    for i in range(n):
        p = q.normal(size=3)*[95, 55, 120]; k = q.uniform(.8, 1.3)*17; A = lambda x, y, z: s.point(p+np.array([x+(wag*(1 if i % 2 else -1)*max(0, z)*.35), y, z])*k); nose, top, low, l, r, t = A(0, 0, -2), A(0, -1, -.2), A(0, 1, -.2), A(-.5, 0, -.3), A(.5, 0, -.3), A(0, 0, 1.6); u, v = A(0, -1, 2.7), A(0, 1, 2.7)
        for x, y in ((top, l), (top, r), (low, l), (low, r)): s.face(nose, x, y, a, p); s.face(t, x, y, b if x == low else a, p)
        s.face(t, u, v, b); s.face(t, v, u, b)
    return s.shine()
def crystal(k, hue=((255, 80, 170), (255, 170, 70), (100, 220, 255), (160, 120, 255), (100, 255, 170))):
    """One net of 30 by 6 corners, closed both ways, in one of its four shapes."""
    n = 6; t = np.arange(30)/30*2*np.pi
    if k == 0: c = np.stack([np.sin(t)+2*np.sin(2*t), np.cos(t)-2*np.cos(2*t), -np.sin(3*t)*1.15], 1)*62; r = np.full(30, 34.)
    elif k == 1: c = np.stack([np.cos(t), np.sin(t), 0*t], 1)*150; r = np.where(np.arange(30) % 3 == 0, 76, 34.)
    elif k == 2: q = 2+np.cos(5*t); c = np.stack([q*np.cos(2*t), q*np.sin(2*t), -np.sin(5*t)*1.3], 1)*62; r = np.full(30, 25.)
    else: q = 122+64*np.cos(5*t); c = np.stack([q*np.sin(t), -q*np.cos(t), 18*np.sin(10*t)], 1); r = np.full(30, 40.)+10*np.cos(5*t)
    T = np.roll(c, -1, 0)-np.roll(c, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(T, [.11, .17, .98]); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(T, A); s = Solid()
    P = np.array([[c[i]+(A[i]*np.cos(a)+B[i]*np.sin(a))*r[i] for a in np.arange(n)*2*np.pi/n] for i in range(30)]).reshape(-1, 3); s.v = [tuple(v) for v in P]
    for i in range(30):
        for j in range(n): p, q, u, w = i*n+j, i*n+(j+1) % n, (i+1) % 30*n+(j+1) % n, (i+1) % 30*n+j; m = paint(hue[i//3 % 5], .12); s.f += [(p, u, q, m), (p, w, u, m)]
    f = s.f[0]; m = -np.cross(P[f[1]]-P[f[0]], P[f[2]]-P[f[0]])
    if m@(P[f[0]]-c[0]) < 0: s.f = [(x, z, y, m) for x, y, z, m in s.f]
    return s.shine()
def gem(c, r=26):
    s = Solid(); m = paint(c, .2, mirror=2); [s.point(np.array(v)*r) for v in [(0, -1.5, 0), (1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (0, 1.5, 0)]]
    for k in range(4): a, b = 1+k, 1+(k+1) % 4; s.face(0, a, b, m, (0, 0, 0)); s.face(5, a, b, m, (0, 0, 0))
    return s.shine()
def beach():
    """An island of sand, low in the middle of the sea."""
    R = np.random.default_rng(2); s = Solid(); m = [paint((236, 200, 150), mirror=2), paint((230, 192, 146), mirror=2)]; c = s.point((0, -46, 0)); P = [[s.point((r*np.sin(k*.4488)*R.uniform(.95, 1.05), h, r*.8*np.cos(k*.4488)*R.uniform(.95, 1.05))) for k in range(14)] for r, h in ((300, -44), (640, -30), (880, 16))]
    for k in range(14):
        j = (k+1) % 14; s.face(c, P[0][k], P[0][j], m[k % 2], (0, 900, 0))
        for g in (0, 1): s.four(P[g][k], P[g][j], P[g+1][j], P[g+1][k], m[(k+g) % 2], (0, 900, 0))
    return s.shine()
def palm(seed):
    R = np.random.default_rng(seed); s = Solid(); w = paint((150, 104, 84)); g = [paint((70, 150, 96)), paint((96, 176, 100))]; x = 0; path = [(26*(k/4)**2*3, 10-300*k/4, 0) for k in range(5)]; A = [[s.point((p[0]+q*np.cos(a), p[1], q*np.sin(a))) for a in np.arange(5)*1.2566] for p, q in zip(path, (20, 15, 13, 12, 11))]
    for i in range(4):
        for k in range(5): s.four(A[i][k], A[i][(k+1) % 5], A[i+1][(k+1) % 5], A[i+1][k], w, (path[i][0], (path[i][1]+path[i+1][1])/2, 0))
    top = np.array(path[-1], float)
    for k in range(7):
        a = k*.8976+R.uniform(-.2, .2); d = np.array([np.cos(a), 0, np.sin(a)]); n = np.array([-d[2], 0, d[0]]); L = R.uniform(120, 160); Q = [top+[0, -4, 0], top+d*L*.5+n*26+[0, -34, 0], top+d*L+[0, 26, 0], top+d*L*.5-n*26+[0, -34, 0]]; q = [s.point(v) for v in Q]; m = g[k % 2]; s.f += [(q[0], q[1], q[2], m), (q[0], q[2], q[3], m), (q[0], q[2], q[1], m), (q[0], q[3], q[2], m)]
    s.shine(); s.n = [n if np.linalg.norm(n) > .5 else (0, -1, 0) for n in s.n]; return s
def fire():
    s = Solid(); m = paint((120, 80, 70))
    for k in range(5): a = k*1.2566; prism(s, (70*np.cos(a), -34, 70*np.sin(a)), 13, 9, 60, m, 4, -60*np.cos(a))
    return s.shine()
# ---- the pictures: 512 by 256, repeated
def noise(w, h, seed, slope, squash=1., lo=1.5, hi=400):
    R = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(h, 1/h)[:, None], np.fft.fftfreq(w, 1/w)[None]; r = np.hypot(fx, fy*squash); r[0, 0] = 1; n = np.real(np.fft.ifft2(np.fft.fft2(R.normal(size=(h, w)))*np.where((r > lo) & (r < hi), r**-slope, 0))); return n/n.std()
def ripples(w, h, seed, slope=1.35):
    a = noise(w, h, seed, slope, w/h if h < w else 1, 2, 70); return a/np.abs(a).max()
def sea():
    """How far along its ripple each dot is; the colours run through it."""
    a = ripples(512, 256, 5, 1.7); b = ripples(512, 256, 8, 1.2); return np.maximum(1, ((a*1.7+b*.22)*256).astype(int) & 255)       # nothing would show at 0
def ramp(trough=(16, 34, 82), slope=(44, 92, 142), crest=(84, 62, 52), thin=.075):
    """The ripple's colours: trough, slope, crest with the sky on it."""
    k = np.arange(256)/256; w = np.clip(np.sin(k*2*np.pi)*.5+.5, 0, 1)[:, None]; c = np.clip(1-np.abs(k-.25)/thin, 0, 1)[:, None]**1.5; return np.clip(np.array(trough)*(1-w)+np.array(slope)*w+c*np.array(crest), 0, 255)
def palettes(im, seed=0):
    """A picture in 255 colours."""
    im = Image.fromarray(np.clip(im+np.random.default_rng(seed).uniform(-1.2, 1.2, im.shape), 0, 255).astype('u1')); q = im.quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG); p = np.zeros((256, 3)); v = np.array(q.getpalette()[:765]).reshape(-1, 3); p[1:1+len(v)] = v; p[0] = v[0]; return np.asarray(q)+1, p
def fade(stops, line): y = np.arange(256)/line; return np.repeat(np.array([np.interp(y, [a for a, _ in stops], [c[i] for _, c in stops]) for i in range(3)]).T[:, None], 512, 1)
def clouds(im, line, dark, lit, much=.25, where=.55, seed=3, deep=.86):
    y = np.arange(256)[:, None]/line; n = noise(512, 256, seed, 1.75, .34); d = np.clip((n-much-.5*np.abs(y-where))*.75, 0, 1); d = d*d*(3-2*d)*np.clip((1-y)*6, 0, 1); l = np.clip(d-np.roll(d, -5, 0)+.35, 0, 1)[..., None]*1.1; c = (np.array(dark)*(1-l)+np.array(lit)*l)*.8+im*.2; d = d[..., None]*deep; return im*(1-d)+c*d
def stars(im, n, deep, seed=3):
    R = np.random.default_rng(seed)
    for _ in range(n): x, y = R.integers(512), int(R.integers(deep)*R.random()**.6); im[y, x] = im[y, x]*.3+np.array([255, 244, 236])*R.uniform(.35, .8)
    return im
def rays(im, line, much, seed=5):
    """Light from above, in slanted bands."""
    y, x = np.mgrid[:256, :512]; n = noise(512, 1, seed, .9, 1, 1.5, 40)[0]; b = n[(x+(y*.5).astype(int)) % 512]; return im+np.clip(b, 0, 2.2)[..., None]*np.array(much)*np.exp(-y/line)[..., None]
def skies(n):
    """(the picture, its colours), the line of its horizon."""
    if n == 0: L = 190; im = clouds(fade([(0, (26, 30, 92)), (.3, (74, 52, 134)), (.55, (170, 78, 140)), (.75, (240, 124, 112)), (.92, (255, 186, 118)), (1.0, (255, 214, 150)), (1.004, (250, 176, 116)), (1.06, (196, 128, 116)), (1.35, (120, 90, 130))], L), L, (120, 66, 126), (255, 190, 150)); im = stars(im, 90, 70)
    elif n == 1: L = 60; im = rays(fade([(0, (110, 220, 240)), (.95, (84, 186, 224)), (1.06, (78, 178, 220)), (1.9, (58, 156, 210)), (2.8, (26, 92, 168)), (4.2, (8, 28, 84))], L), 150, (26, 40, 36))
    elif n == 2: L = 170; im = rays(fade([(0, (150, 236, 240)), (.45, (84, 190, 222)), (.85, (60, 150, 206)), (1, (96, 186, 214)), (1.5, (60, 130, 180))], L), 130, (30, 34, 28), 9)
    elif n == 3: L = 190; im = clouds(fade([(0, (8, 10, 26)), (.6, (22, 26, 54)), (.95, (48, 54, 90)), (1, (66, 74, 112)), (1.35, (20, 24, 46))], L), L, (14, 16, 34), (92, 98, 134), -.5, .4, 21, .9)
    elif n == 4: L = 190; im = stars(clouds(fade([(0, (24, 14, 74)), (.35, (70, 34, 140)), (.7, (200, 84, 180)), (.93, (255, 170, 190)), (1, (255, 220, 210)), (1.35, (190, 150, 220))], L), L, (130, 70, 170), (255, 210, 220), .5, .7, 31), 160, 110)
    else: L = 190; im = stars(clouds(fade([(0, (6, 8, 34)), (.5, (16, 24, 76)), (.85, (42, 54, 124)), (1, (92, 96, 160)), (1.35, (14, 20, 56))], L), L, (24, 28, 70), (96, 100, 160), .7, .75, 41, .6), 260, 150)
    return palettes(im), L
def planes(n):
    """(the picture, its colours, whether they run)."""
    if n == 0: return sea(), ramp(), 1
    if n == 1: return sea(), ramp((40, 132, 196), (96, 200, 228), (110, 70, 40), .11), 1
    if n == 2:
        y, x = np.mgrid[:256, :512]; i, j = x//64, y//64; k = (i+j) % 2; c = np.where(k[..., None], np.array([58, 128, 158]), np.array([128, 176, 184])).astype(float); c += noise(512, 256, 4, 1.4, 2)[..., None]*9; e = np.minimum(np.minimum(x % 64, 63-x % 64), np.minimum(y % 64, 63-y % 64)); c *= np.where(e < 1, .72, 1)[..., None]; r = np.hypot((x % 128)-64, (y % 128)-64); c = np.where((np.abs(r-26) < 2.5)[..., None], np.array([196, 170, 96]), c); a, p = palettes(c, 2); return a, p, 0
    if n == 3: return sea(), ramp((6, 14, 34), (26, 52, 84), (90, 100, 112), .06), 1
    if n == 4:
        a = noise(512, 256, 6, 1.6, 2, 2.5, 10); a = np.maximum(a, -.35)+.12*np.maximum(0, noise(512, 256, 7, 1.3, 2, 6, 30)); l = np.clip((a-np.roll(a, (-4, -6), (0, 1)))*1.1+.62, 0, 1)[..., None]; h = np.clip(a*.55+.6, 0, 1)[..., None]; c = np.array([176, 126, 200])*(1-l)+np.array([255, 208, 220])*l; c = c*h+np.array([128, 86, 176])*(1-h); q, p = palettes(c, 3); return q, p, 0
    return sea(), ramp((8, 16, 52), (28, 54, 112), (60, 66, 74), .07), 1
