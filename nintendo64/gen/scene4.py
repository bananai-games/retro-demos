"""The fourth: a castle of glass at sunset. On a floor like a mirror a pool of metal wakes up, and learns shapes."""
from lands import *; from stage import *; import figures as fg
from scene1 import WHITE
BARS, WORDS = 12, [(.7, 2.2, 'A CASTLE OF GLASS'), (4.2, 5.8, 'METAL THAT DREAMS')]
SUN = V(-.8, .5, .2); BAY, N = 460, 9
SKY = [(-90, (26, 14, 52)), (-20, (44, 22, 78)), (0, (96, 44, 110)), (14, (84, 40, 116)), (40, (44, 24, 88)), (90, (18, 12, 46))]; HAZE = (64, 32, 92)
JEWEL = [(255, 186, 60), (255, 96, 70), (236, 48, 110), (110, 70, 230), (50, 130, 255), (40, 200, 190), (120, 220, 90), (255, 224, 130)]
WX, WY = 105, (150, 640)         # a window: half its width, where it begins and ends
def panes(seed=1, rows=7, n=3):
    """A window's pieces of glass: corners (x, y) from the lower left, and a colour."""
    R = np.random.default_rng(seed); o = []
    wide = lambda h: WX if h < .62 else WX*max(0, 1-((h-.62)/.38)**1.7)
    y = lambda h: WY[0]+(WY[1]-WY[0])*h
    for i in range(rows):
        h0, h1 = i/rows, (i+1)/rows
        for j in range(n):
            x = [(j+e)/n*2-1 for e in (.05, .95)]; k = R.uniform(-.10, .10)*(0 < i < rows-1); a, b = h0+.012, h1-.012; c = np.array(JEWEL[int(abs(j-(n-1)/2)*2+i*1.0+(i//3)*2) % 8], float)*R.uniform(.8, 1.05); o.append(([(x[0]*wide(a), y(a)), (x[1]*wide(a), y(a)), (x[1]*wide(b), y(b)), (x[0]*wide(b), y(b))], c))
    return o
def window(*a):
    m = Mesh()
    for q, c in panes(1, *a):
        K = [m.point((x, y, 0), np.clip(c*k, 0, 255)) for (x, y), k in zip(q, (.75, .85, 1.12, 1.25))]; m.four(*K, (LAMP, None))
    return m.shine()
def patch():
    """The window's colours, where the sun lays them on the floor."""
    m = Mesh()
    for q, c in panes(1, 4, 2): K = [m.point((x*1.15, 0, -y*.9), (*c, 120)) for x, y in q]; m.four(*K, (VEIL, None))
    return m.shine()
def ray():
    m = Mesh(); a, b = WY; m.grid([[V(0, y*(1-u), y*.9*u) for u in (0, .5, 1)] for y in (a, (a+b)/2, b)], [[(255, 200, 150, q) for q in (0, 0, 0)], [(255, 190, 150, q) for q in (120, 70, 30)], [(255, 180, 170, q) for q in (0, 0, 0)]], [[(0, 0)]*3]*3, (VEIL, None)); return m.shine()
def wall(near=True):
    """One bay of a side, seen from the middle of the hall: x along, z towards us."""
    m = Mesh(); H = BAY/2; X = [-H, -WX-16, 0, WX+16, H]; Y = [0, 60, WY[0]-12, WY[1]+16, 960]; C = [(74, 56, 116), (92, 70, 138), (84, 62, 130), (70, 50, 116), (34, 24, 70)]
    m.grid([[V(x, y, -18) for x in X] for y in Y], [[np.array(c)*(1.12 if abs(x) > 200 else .9) for x in X] for c in C], [[(x*.2, y*.2) for x in X] for y in Y], ROCK); m.f = [f for f in m.f if not all(abs(m.v[k][0]) < WX+17 and WY[0]-13 <= m.v[k][1] <= WY[1]+17 for k in f[:3])]
    K = [m.point((x, y, -170), (30, 18, 60)) for x, y in ((-190, 60), (190, 60), (190, 760), (-190, 760))]; m.four(*K, (PLAIN, None))
    if not near: return m.shine()
    f = [(-WX-10, WY[0]-8), (WX+10, WY[0]-8), (WX+10, WY[0]+.62*490), (WX*.8, WY[0]+.84*490), (0, WY[1]+24), (-WX*.8, WY[0]+.84*490), (-WX-10, WY[0]+.62*490), (-WX-10, WY[0]-8)]; m.add(tube([(x, y, 2) for x, y in f], 9, 5, (PLAIN, None), (240, 196, 96))); m.add(tube([(-H, 64, 6), (H, 64, 6)], 9, 5, (PLAIN, None), (226, 180, 90))); return m.shine()
def column():
    p = [(62, 0), (62, 26), (44, 44), (40, 60)]; g = (246, 202, 104); m = lathe(p, 8, (PLAIN, None), g); m.add(lathe([(40, 700), (54, 724), (70, 760)], 8, (PLAIN, None), g)); return m
def glass(m): o = Mesh(); o.add(m); o.add(ways(m, MIRROR)); return o
def rib(): A = np.linspace(0, np.pi, 8); return tube([(np.cos(a)*330, 750+np.sin(a)*330, 0) for a in A], 15, 4, (PLAIN, None), (236, 190, 100))
def nave(near):
    """A stretch of the hall, both its sides and the rib above; and all of it again below, for the floor to mirror."""
    w = wall(near); w.add(window() if near else window(4, 2)); w.add(column() if near else lathe([(56, 0), (56, 26), (40, 60)], 5, (PLAIN, None), (246, 202, 104)), V(-BAY/2, 0, 290)); o = Mesh()
    for q in (-1, 1): o.add(w, V(q*620, 0, 0), rot(0, q*-256))
    w = window(4, 2); w.add(lathe([(56, 0), (56, 26), (40, 60)], 5, (PLAIN, None), (246, 202, 104)), V(-BAY/2, 0, 290)); u = Mesh()
    for q in (-1, 1): u.add(w, V(q*620, 0, 0), rot(0, q*-256))
    o.add(rib(), V(0, 0, -BAY/2)); o.add(turnback(u), V(0, 0, 0), np.diag([1, -1, 1])); return o
def turnback(m): m.f = [(a, c, b, h) for a, b, c, h in m.f]; return m
def lights(): m = Mesh(); m.add(patch(), V(-560, 1.5, 0), rot(0, -256)); m.add(ray(), V(-616, 0, 0), rot(0, 256)); return m
def gem(r, h, c): m = lathe([(.5, -h), (r, -h*.15), (r*.9, h*.2), (.5, h)], 6, (GLASS, None), c); return glass(m)
def marble():
    y, x = np.mgrid[:64, :64]; q = ((x//32+y//32) % 2)*.34+.5+.05*noise(64, 64, 31, 1.2); e = np.minimum(np.minimum(x % 32, 31-x % 32), np.minimum(y % 32, 31-y % 32)); return i4(np.clip(np.where(e < 1, .95, q), 0, 1))
def floor(): m = Mesh(); X = np.linspace(-640, 640, 7); Z = np.linspace(0, BAY*2, 5); m.grid([[V(x, 0, -z) for x in X] for z in Z], [[(74, 46, 130, 196)]*7]*5, [[((x+640)*.2, z*64/BAY*2) for x in X] for z in Z], (WATER, ('marble', marble))); return m.shine()
def blob(f, NN=15, H=10):
    """A ball pulled into a shape: f(direction) gives the corner."""
    m = Mesh(); P = []
    for e in np.linspace(-np.pi/2, np.pi/2, H): P.append([V(*f(V(np.cos(-a)*np.cos(e), np.sin(e), np.sin(-a)*np.cos(e)))) for a in np.arange(NN+1)*2*np.pi/NN])
    m.grid(P, [[WHITE]*(NN+1)]*H, [[(0, 0)]*(NN+1)]*H, METAL); return m.shine()
def star(d): a = np.arctan2(d[0], d[1]); r = np.hypot(d[0], d[1]); k = .62+.44*np.cos(a*5); return V(d[0]*k*1.35, d[1]*k*1.35, d[2]*.42*(1.25-r*.55))*88
def heart(d): x, y, z = d; return V(x*1.02, y*.92+.48*abs(x)**.8*(1 if y > -.9 else .5)-.26, z*.55*(1-.25*abs(y)))*86
def cube(d): return d/max(abs(d))*.70*(1-.08*(np.linalg.norm(d/max(abs(d)))-1))*86
SHAPES = [lambda d: V(d[0]*118, d[1]*5-62 if d[1] > 0 else -64, d[2]*118), lambda d: d*72, cube, star, heart, lambda d: V(d[0]*118, d[1]*5-62 if d[1] > 0 else -64, d[2]*118)]
def solids(S):
    fg.friend(S); fg.friend(S, 'chrome', False); S['HALL'] = dome(SUN, SKY, (255, 130, 110)); S['FLOOR'] = floor(); S['NAVE'], S['NAVE_F'] = nave(True), nave(False)
    p = glass(lathe([(34, 60), (30, 380), (34, 700)], 6, (GLASS, None), [(150, 210, 255), (230, 190, 255), (150, 210, 255)])); m = Mesh(); [m.add(p, V(q*330, 0, -q*BAY/2)) for q in (-1, 1)]; S['PILLARS'], S['LIGHTS'] = m, lights(); [S.__setitem__(f'GEM_{i}', gem(26, 52, c)) for i, c in enumerate(((255, 120, 170), (120, 230, 255), (255, 220, 120), (170, 255, 170)))]
    for i in range(5): S[f'BLOB_{i}'], S[f'BLOB_{i}~'] = blob(SHAPES[i]), blob(SHAPES[i+1])
    for n in ('glow', 'drop'): S['*'+n] = square(n)
def play(s):
    M = V(0, 0, -5.5*BAY); ang = keys([(0, 0), (1.8, 0), (2.8, 20), (4, -14), (5.5, -44), (7, -70), (8.2, -6), (9.6, 34), (11, -30), (12, -4)], 20); dist = keys([(0, 2450), (1.6, 1180), (2.6, 420), (4, 330), (5.5, 300), (7, 330), (8.2, 380), (9.6, 300), (11, 380), (12, 620)], 18); up = keys([(0, 330), (1.6, 150), (2.6, 80), (4, 60), (5.5, 40), (7, 90), (8.3, 60), (10, 36), (11.2, 90), (12, 240)], 18)
    px = keys([(1.0, 250), (2.2, 130), (3, 104), (7.4, 120), (8.2, 82), (12, 82)], 10); pz = keys([(1.0, 700), (2.4, 60), (3, 0), (12, 0)], 10)
    for r in range(BARS*BAR):
        b = r/BAR; t = r*2; dark = max(1-ease(b/.5), ease((b-(BARS-.45))/.4)); a = np.radians(ang(b)); C = M+V(36*ease((b-1.8)/1), 84, 0); eye = C+V(np.sin(a)*dist(b), up(b)-20, np.cos(a)*dist(b)); eye[0] = np.clip(eye[0], -290, 290)
        s.row(eye, C, SUN+norm(eye-C)*.6, (255, 214, 190), (120, 96, 146), HAZE, (700, 2700), roll=.04*sin(t), veil=255*dark); s.sky('HALL')
        for k in range(-1, N):
            z = -(k+.5)*BAY
            f = abs(z-eye[2])
            if f < 2700 and (z-eye[2])*s.R[2][2] < 330: s.put('NAVE' if f < 900 else 'NAVE_F', (0, 0, z)); s.blend('PILLARS', (0, 0, z), a=120); s.blend('LIGHTS', (0, 0, z), a=220, near=60)
            if k % 2 == 1: s.blend('FLOOR', (0, 0, z+BAY*1.5), near=-2500, arg=0)
        for i in range(9): k = i*2.4; p = M+V(np.cos(k+t/300)*(170+30*(i % 3)), 230+60*sin(t*2+i*180)+30*(i % 4), np.sin(k+t/300)*(170+30*(i % 3))); s.blend(f'GEM_{i%4}', p, rot(60, t*5+i*100), .75, 0, WHITE, 150); s.spot('*glow', p, 60, None, [(255, 150, 190), (150, 230, 255), (255, 226, 150), (180, 255, 190)][i % 4], 120+60*sin(t*9+i*300))
        s.under = 0; hop = lambda k: abs(np.sin(b*np.pi*k))
        p = M+V(px(b), 66+(26*hop(4) if b < 3 else 0), pz(b)); toward = norm(M-p+V(0, 66, 0)); f = V(-.3, 0, -1) if b < 2.6 else toward*(1-ease((b-7.6)/.4))+norm(eye-p)*V(1, 0, 1)*(ease((b-7.6)/.4)+.35); dance = b > 8.2; yaw = 60*sin(b*512) if dance else 0; y = 24*hop(2) if dance else 0
        fg.axolotl(s, p+V(0, y, 0), fg.facing(f)@rot(0, yaw, 50*sin(b*1024) if dance else 14*sin(t*8)), t*1.1, 0, 1, .7*(b > 3 and b < 7.6)*abs(sin(b*512)), .8+.5*dance)
        # the metal: it sleeps, it is a ball, a die, a star, a heart, and then somebody else
        W = [(3.0, 3.5), (4.0, 4.35), (4.9, 5.25), (5.8, 6.15), (6.9, 7.35)]; i = sum(b >= x for x, _ in W[1:]); q = ease((b-W[i][0])/(W[i][1]-W[i][0])); q = q+.10*np.sin(q*np.pi*2)*(0 < q < 1); lift = [ease((b-3.0)/.5), 1, 1, 1, 1-ease((b-6.9)/.45)][i]; m = M+V(-60*ease((b-7.2)/.8), 66+30*lift+8*lift*sin(t*5), 0); tint = (255, 250, 255)
        rise = ease((b-7.5)/.5); beat = 1+.05*np.exp(-((b*4) % 1)*5)*(b > 3.2)
        if rise < 1: s.put(f'BLOB_{i}', m, rot(0, (b-3)*620*lift if i < 4 else 0)@np.diag([beat*(1-.75*rise), beat, beat*(1-.75*rise)]), 1, np.clip(q, 0, 1), tint)
        if rise > 0:
            g = M+V(-82, 0, 0); sq = np.diag([1.5-.5*rise, max(.04, rise*(1+.25*np.sin(rise*np.pi*3)*(1-rise))), 1.5-.5*rise]); s.under = 0; R = fg.facing(norm(eye-g)*V(1, 0, 1)+norm(V(1, 0, 0))*.35)@rot(0, -yaw, -50*sin(b*1024) if dance else 0)
            keep = s.put; s.put = lambda n, at, mm=np.eye(3), size=1., to=0., c=WHITE, a=255: keep(n, g+sq@(V(*at)-g), sq@mm, size, to, tint, a); fg.axolotl(s, g+V(0, 66+y, 0), R, t*1.1+512*0, 0, 1, 0, 1.3, 'chrome'); s.put = keep
        s.under = None
        if b > 3: s.spot('*glow', m if rise < 1 else M+V(-82, 80, 0), 230, None, (255, 190, 230), 70+30*sin(t*7), near=-300)
        for i, w in enumerate((3.05, 4.0, 4.9, 5.8, 7.4)):
            q = (b-w)/.8
            if 0 < q < 1: g = np.random.default_rng(i); [s.spot('*glow', M+V(0, 90, 0)+norm(g.normal(size=3))*(60+190*q), 24*(1-q), None, (255, 236, 200), 255*(1-q)) for _ in range(14)]
        for x, y, w in WORDS:
            if x <= b < y: s.say(w)
