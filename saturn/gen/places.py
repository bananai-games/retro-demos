"""The bay: arches of rock, stacks, an island; the sea's and the sky's pictures."""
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
def ripples(w, h, seed, slope=1.35, n=9):
    """Smooth noise that repeats on both sides, from -1 to 1."""
    R = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(h, 1/h)[:, None], np.fft.fftfreq(w, 1/w)[None]; r = np.hypot(fx, fy*1.0*w/h if h < w else fy); r[0, 0] = 1; k = np.where((r > 2) & (r < 70), r**-slope, 0); a = np.real(np.fft.ifft2(np.fft.fft2(R.normal(size=(h, w)))*k)); return a/np.abs(a).max()
def sea():
    """512 by 256: how far along its ripple each dot is; the colours run through it."""
    a = ripples(512, 256, 5, 1.7); b = ripples(512, 256, 8, 1.2); return np.maximum(1, ((a*1.7+b*.22)*256).astype(int) & 255)       # nothing would show at 0
def ramp():
    """The ripple's colours: trough, slope, crest with the evening on it."""
    k = np.arange(256)/256; w = np.clip(np.sin(k*2*np.pi)*.5+.5, 0, 1)[:, None]; crest = np.clip(1-np.abs(k-.25)/.075, 0, 1)[:, None]**1.5; c = np.array([16, 34, 82])*(1-w)+np.array([44, 92, 142])*w+crest*np.array([84, 62, 52]); return np.clip(c, 0, 255)
def sky():
    """512 by 256, the horizon at line 190: the evening's gradient and lit clouds, in 256 colours."""
    y = np.arange(256)/190; stops = [(0, (26, 30, 92)), (.3, (74, 52, 134)), (.55, (170, 78, 140)), (.75, (240, 124, 112)), (.92, (255, 186, 118)), (1.0, (255, 214, 150)), (1.004, (250, 176, 116)), (1.06, (196, 128, 116)), (1.35, (120, 90, 130))]; g = np.array([np.interp(y, [a for a, _ in stops], [c[i] for _, c in stops]) for i in range(3)]).T; im = np.repeat(g[:, None], 512, 1)
    R = np.random.default_rng(3); fy, fx = np.fft.fftfreq(256, 1/256)[:, None], np.fft.fftfreq(512, 1/512)[None]; r = np.hypot(fx*1.0, fy*.34); r[0, 0] = 1; n = np.real(np.fft.ifft2(np.fft.fft2(R.normal(size=(256, 512)))*np.where(r > 1.5, r**-1.75, 0))); n /= n.std()
    d = np.clip((n-.25-.5*np.abs(y[:, None]-.55))*.75, 0, 1); d = d*d*(3-2*d); d *= np.clip((1.0-y[:, None])*6, 0, 1); below = np.roll(d, -5, 0); lit = np.clip(d-below+.35, 0, 1)[..., None]*1.1
    cloud = np.array([120, 66, 126])*(1-lit)+np.array([255, 190, 150])*lit; cloud = cloud*.8+im*.2; im = im*(1-d[..., None]*.86)+cloud*d[..., None]*.86
    for _ in range(90):       # the first stars
        sx, sy = R.integers(512), int(R.integers(70)*R.random()); im[sy, sx] = im[sy, sx]*.4+np.array([255, 240, 230])*.6
    im = Image.fromarray(np.clip(im+R.uniform(-1.2, 1.2, im.shape), 0, 255).astype('u1')); q = im.quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG); return np.asarray(q)+1, np.array(q.getpalette()[:765]).reshape(-1, 3)
