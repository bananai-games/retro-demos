"""The sky, the islands, the waterfall, the clouds and the whale, with their pictures."""
from kit import *
def noise(w, h, seed, slope, lo=1.5, hi=400, squash=1.):
    R = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(h, 1/h)[:, None], np.fft.fftfreq(w, 1/w)[None]; r = np.hypot(fx, fy*squash); r[0, 0] = 1; n = np.real(np.fft.ifft2(np.fft.fft2(R.normal(size=(h, w)))*np.where((r > lo) & (r < hi), r**-slope, 0))); return n/n.std()
# ---- pictures: shades of grey, that colours of corners or of the director dye
grass = lambda: i4(np.clip(.84+.11*noise(64, 64, 3, .5), .5, 1))
rock = lambda: i4(np.clip(.80+.12*noise(64, 64, 5, 1.1)+.05*noise(64, 64, 6, .6, squash=.3), .35, 1))
stream = lambda: i4(np.clip(.66+.24*noise(64, 64, 8, .9, squash=.22), .25, 1))
fleece = lambda: i4(np.clip(.66+.24*noise(64, 64, 9, 1.7), .1, 1))
def disc(f): y, x = (np.mgrid[:64, :64]-31.5)/32; return i4(f(np.hypot(x, y), x, y))
glow = lambda: disc(lambda r, x, y: np.clip(1-r, 0, 1)**1.8)
ball = lambda: disc(lambda r, x, y: np.clip((.92-r)*9, 0, 1))
drop = lambda: disc(lambda r, x, y: np.clip((.8-r)*3, 0, 1)*(.7+.3*(r < .4)))
def puff():
    R = np.random.default_rng(4); y, x = (np.mgrid[:64, :64]-31.5)/32; a = 0
    for _ in range(16): q = R.uniform(0, 6.3); d = R.uniform(0, .5)**.8; k = R.uniform(.22, .4); a = a+.62*np.clip(1-np.hypot(x-d*np.cos(q)*1.2, (y-d*np.sin(q)*.6-.06))/k, 0, 1)**1.1
    return i4(np.clip(a, 0, 1)*np.clip((1-np.hypot(x, y))*4, 0, 1)*(.88+.12*noise(64, 64, 2, 1.2).clip(-1, 1)))
def streak(): y, x = (np.mgrid[:64, :64]-31.5)/32; return i4(np.clip(.35+.5*noise(64, 64, 14, 1.5, squash=.25), 0, 1)*np.clip(1-np.hypot(x, y)**2, 0, 1))
def mirror(): y, x = np.mgrid[:32, :32]/31.; return i4(np.clip(np.exp(-((x-.36)**2+(y-.70)**2)/.012)*1.+np.clip((np.hypot(x-.5, y-.5)-.33)*3.2, 0, .55)+.16*np.exp(-((y-.52)**2)/.004), 0, 1))
GRASS, ROCK = (GRAIN, ('grass', grass)), (GRAIN, ('rock', rock)); FALL, FLEECE = (WATER, ('stream', stream)), (WATER, ('fleece', fleece)); MIRROR = (SHINE, ('mirror', mirror))
def hall():
    """What the metal mirrors: a rosy light above, windows, a dark floor."""
    y, x = np.mgrid[:32, :32]/31.; h = 1-y; c = np.stack([np.interp(h, [0, .42, .5, .62, .8, 1], v) for v in ([30, 90, 255, 220, 150, 255], [20, 60, 220, 130, 110, 240], [60, 130, 210, 200, 230, 255])], -1); w = (np.abs((x*5) % 1-.5) < .26) & (y > .12) & (y < .44); c[w] = c[w]*.35+np.array([255, 236, 190])*.65; return rgba16(np.clip(c, 0, 255)[::-1])
METAL = (CHROME, ('hall', hall)); SPOTS = dict(glow=glow, ball=ball, drop=drop, puff=puff, streak=streak)
def square(n): m = Mesh(); K = [m.point((x*64, y*64, 0), t=(31.5+x*31.5, 31.5-y*31.5), n=V(0, 0, 1)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.four(*K, (GLOW, (n, SPOTS[n]))); return m
# ---- the sky: a ball around the eye, warmer where the sun is
def dome(sun, stops, warm):
    m = Mesh(); E = np.radians([-50, -12, -4, 0, 4, 10, 20, 36, 60, 90]); N = 16; S = norm(V(*sun)); P, C, T = [], [], []
    for e in E:
        p, c = [], []
        for j in range(N+1): a = j*2*np.pi/N; d = V(np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)); k = max(0, d@S)**5*np.clip(1.15-abs(np.degrees(e)-4)/42, 0, 1); b = np.array([np.interp(np.degrees(e), [q for q, _ in stops], [w[i] for _, w in stops]) for i in range(3)]); p.append(d*3000); c.append(b*(1-k)+np.array(warm)*k)
        P.append(p); C.append(c); T.append([(0, 0)]*(N+1))
    m.grid(P, C, T, (LIGHT, None)); return m.shine()
def sea(c, far=3500, n=10, a=235):
    """The clouds below: a plane that thins out far away; at half its size, for the corners to fit."""
    m = Mesh(); X = np.linspace(-1, 1, n+1); X = np.sign(X)*abs(X)**1.5*far; k = 64/260.; P = [[V(x, 0, -z) for x in X] for z in X]; F = lambda p: float(np.clip(1.25-np.hypot(p[0], p[2])/far*1.35, 0, 1)); m.grid(P, [[(*c, a*F(p)) for p in r] for r in P], [[(p[0]*k, p[2]*k) for p in r] for r in P], FLEECE); m.n = [V(0, 1, 0)]*len(m.v); return m
# ---- land
def ball_mesh(r, c, how, seed=0, squash=1., rough=.12, N=6, H=4):
    R = np.random.default_rng(seed); m = Mesh(); P = []
    for i in range(H+1): e = np.pi*(i/H-.5); P.append([V(np.sin(a)*np.cos(e), np.sin(e)*squash, np.cos(a)*np.cos(e))*r*(1+(R.uniform(-rough, rough) if 0 < i < H else 0)) for a in np.arange(N)*2*np.pi/N])
    m.grid(P, [[np.array(c)*(.62+.42*i/H)]*N for i in range(H+1)], [[(j*14, i*14) for j in range(N)] for i in range(H+1)], how, True); return m
def tree(seed, c=(120, 205, 110), high=70, far=False):
    R = np.random.default_rng(seed); m = Mesh(); A = np.arange(5)*2*np.pi/5; b = R.uniform(-9, 9); P = [[V(np.cos(-a)*w+b*h/high, h, np.sin(-a)*w) for a in A] for h, w in ((-6, 9), (high*.5, 6), (high, 5))]; m.grid(P, [[(150, 104, 96)]*5]*3, [[(j*9, i*20) for j in range(5)] for i in range(3)], ROCK, True)
    if far: m = Mesh(); m.add(ball_mesh(44, np.array(c), GRASS, seed*7, .8, N=5, H=3), V(b, high+8, 0)); return m
    for k in range(3): m.add(ball_mesh(R.uniform(26, 36), np.array(c)*R.uniform(.88, 1.12), GRASS, seed*7+k, .85), V(b+(k-1)*24, high+6+(16 if k == 1 else 0), R.uniform(-12, 12)))
    return m
def island(r, deep, seed, trees=2, c=(134, 214, 118), hill=20, flat=False, stone=(222, 170, 176), far=False):
    """Grass above, a root of rock below; y 0 is where the grass begins to go down."""
    R = np.random.default_rng(seed); N = 9 if far else 16; A = np.arange(N)*2*np.pi/N; w = 1+.10*np.sin(A*2+seed)+.07*np.sin(A*3+seed*2)+R.uniform(-.04, .04, N); m = Mesh()
    ring = lambda q, y, n=0: [V(np.cos(-a)*r*q*k*(1+R.uniform(-n, n)), y+R.uniform(-n, n)*deep*.35, np.sin(-a)*r*q*k*(1+R.uniform(-n, n))) for a, k in zip(A, w)]
    top = [ring(1.0, -10), ring(.93, 4), ring(.6, hill*.62, .05), ring(.25, hill)]; tc = lambda P: [[(p[0]*.32, p[2]*.32) for p in q] for q in P]; g = np.array(c)
    m.grid(top, [[g*.74*R.uniform(.92, 1.08) for _ in A], [g*R.uniform(.9, 1.1) for _ in A], [g*(1.05, 1.06, .9)]*N, [g*(1.14, 1.08, .9)]*N], tc(top), GRASS, True); o = m.point((0, hill+1, 0), g*1.1, (0, 0)); K = [m.point(p, g*(1.14, 1.08, .9), (p[0]*.32, p[2]*.32)) for p in top[-1]]; [m.face(K[j], K[(j+1) % N], o, GRASS) for j in range(N)]
    if not flat:
        q = [(.12, -deep), (.34, -deep*.74), (.52, -deep*.5), (.78, -deep*.27), (.94, -deep*.10), (1.0, -10)]; P = [ring(a, y, .12 if 0 < i < 5 else 0) for i, (a, y) in enumerate(q)]; P[-1] = top[0]; s = np.array(stone); C = [[s*(.74+.08*i)*R.uniform(.88, 1.1)*((.9, .9, 1.12) if i < 3 else (1, 1, 1)) for _ in A] for i in range(6)]; m.grid(P, C, [[(j*64/6, p[1]*.3) for j, p in enumerate(z)] for z in P], ROCK, True); o = m.point((0, -deep*1.1, 0), s*.5); K = [m.point(p, s*.55, (j*10, 0)) for j, p in enumerate(P[0])]; [m.face(o, K[(j+1) % N], K[j], ROCK) for j in range(N)]
    m.shine()
    for k in range(trees): a = k*2.4+seed; d = r*R.uniform(.32, .6); t = tree(seed*5+k, ((120, 205, 110), (255, 160, 190), (150, 214, 120))[(k+seed) % 3], R.uniform(48, 84), far).shine(); m.add(t, V(np.cos(a)*d, hill*.6-4, np.sin(a)*d), k=r/210)
    return m
def fall(wide, high, out=46):
    """Water over an edge: it leaves it, then falls; thinner at the sides."""
    m = Mesh(); n = 11; Y = [V(0, 2, -60), V(0, 3, -14), V(0, -8, 14)]+[V(0, -8-(high-8)*(k/(n-1))**1.35, 14+out*(k/(n-1))**.5) for k in range(1, n)]; X = np.array([-1, -.78, -.3, .3, .78, 1])*wide/2; P = [[y+V(x*(1+.0002*abs(y[1])), 0, 0) for x in X] for y in Y][::-1]; E = (30, 215, 235, 235, 215, 30); d = lambda y: 1. if y > -high*.72 else max(0, (y+high)/(high*.28)); m.grid(P, [[(96, 170, 236, a*d(p[1])) for a, p in zip(E, r)] for r in P], [[(p[0]*.2, -p[1]*.10) for p in r] for r in P], FALL); return m.shine()
# ---- the whale: it looks towards z, as the others do
def whale_skin():
    y, x = np.mgrid[:128, :128].astype(float); n = noise(128, 128, 21, 1.4); top = np.array([70, 92, 176])+n[..., None]*7+np.clip(1-y/70, 0, 1)[..., None]*np.array([-18, -22, -14]); belly = np.array([246, 226, 226])-np.clip((y-110)/18, 0, 1)[..., None]*18; line = 74+9*np.sin(x/128*3.2+.4)-np.clip(x-84, 0, 60)*-.55; k = np.clip((y-line)/2.4+.5, 0, 1)[..., None]; c = top*(1-k)+belly*k
    g = (np.abs((y-line-6) % 7-3.5) < 1.1) & (y > line+5) & (x > 6) & (x < 74); c = np.where(g[..., None], c*(.80, .72, .80), c); R = np.random.default_rng(3)
    for _ in range(34): a, b, r = R.uniform(16, 124), R.uniform(2, 52), R.uniform(.8, 2.3); c = np.where((np.hypot(x-a, y-b) < r)[..., None], np.array([146, 176, 232]), c)
    s = np.abs(y-(70+4*np.sin((x-4)/9))) < 1.2; c = np.where((s & (x < 25) & (x > 1))[..., None], np.array([52, 40, 92]), c); e = np.hypot(x-31, (y-60)); c = np.where((e < 5.6)[..., None], np.array([250, 250, 255]), c); c = np.where((np.hypot(x-30, y-60) < 3.9)[..., None], np.array([30, 24, 54]), c); c = np.where((np.hypot(x-28.6, y-58.4) < 1.5)[..., None], np.array([255, 255, 255]), c); c = np.where((np.hypot((x-36)/1.5, y-71) < 3.2)[..., None], np.array([240, 150, 170]), c); return np.clip(c, 0, 255).astype('u1')
WHALE = whale_skin(); LONG = 1500
def whale(bend):
    m = Mesh(); N, S = 12, 15; prof = lambda u: (np.interp(u, [0, .03, .1, .22, .38, .55, .7, .84, .95, 1], [0, .30, .62, .92, 1, .88, .60, .32, .15, .10])); P, T = [], []; droop = lambda u: bend*max(0, u-.36)**1.7*620
    def pic(px, py): X = 0 if px < 48 else 32 if px < 80 else 64; Y = 0 if py < 48 else 32 if py < 80 else 64; return SKIN, (('whale', X, Y), (lambda: ci4(WHALE[Y:Y+64, X:X+64])), (X, Y))
    U = np.concatenate([[0, .012, .04, .085, .14], np.linspace(.21, 1, S-5)])
    for u in U:
        w = prof(u); A = np.linspace(0, 2*np.pi, N+1); P.append([V(np.sin(-a)*w*215, (np.cos(a)*(190 if np.cos(a) > 0 else 225))*w-26*(1-u)+droop(u)+40*max(0, u-.5), LONG*(.45-u)) for a in A]); T.append([(1+u*122, 1+min(j, N-j)*125/(N/2)) for j in range(N+1)])
    K = [[m.point(p, t=t) for p, t in zip(*r)] for r in zip(P, T)]
    for i in range(S-1):
        for j in range(N): c = (np.array(T[i][j])+T[i+1][j+1])/2; m.four(K[i][j], K[i+1][j], K[i+1][j+1], K[i][j+1], pic(*c))
    def fin(at, X, Zf, Zb, lift, side, thick=13):
        """A blade: across X, from the front line to the back one."""
        n = len(X); G = [[V(at[0]+side*X[i], at[1]+lift[i]+t*thick*(1-i/(n-1))*(1 if 0 < q < 1 else 0), at[2]+Zf[i]*(1-q)+Zb[i]*q) for q in (0, .35, 1)] for i in range(n) for t in (1,)]; H = [[p*(1, 1, 1)-V(0, 2*thick*(1-i/(n-1))*(1 if k == 1 else 0), 0) for k, p in enumerate(r)] for i, r in enumerate(G)]
        for Q, up in ((G, 1), (H, 0)):
            k = [[m.point(p, t=(70+q*7, (14 if up else 104)+i*2)) for q, p in enumerate(r)] for i, r in enumerate(Q)]
            for i in range(n-1):
                for q in range(2):
                    a = (k[i][q], k[i+1][q], k[i+1][q+1], k[i][q+1]); m.four(*(a if (side > 0) != bool(up) else a[::-1]), pic(74, 18 if up else 108))
    e = P[-1][0]; tail = V(0, (P[-1][0][1]+P[-1][N//2][1])/2, e[2]+30); tilt = bend*150
    for side in (1, -1): fin(tail, [0, 90, 190, 285, 350], [40, 10, -40, -110, -190], [-60, -85, -110, -160, -205], [0, tilt*.10, tilt*.22, tilt*.36, tilt*.5], side); fin(V(side*150, -110, LONG*.17), [0, 90, 190, 300, 380], [70, 60, 20, -50, -130], [-70, -75, -95, -130, -160], [0, -30-bend*46, -48-bend*104, -56-bend*180, -50-bend*250], side, 18)
    return m.shine()
