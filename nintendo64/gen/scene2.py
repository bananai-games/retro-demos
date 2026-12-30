"""The second: the giant wood. The axolotl, no bigger than a berry, goes down a brook on a leaf; somebody follows."""
from lands import *; from stage import *; import figures as fg
from scene1 import mist, spray, WHITE
BARS, WORDS = 12, [(.7, 2.4, 'SMALL AS A BERRY'), (5.0, 6.6, 'WHO IS BEHIND?')]
SUN = V(.45, .85, .25); STEP = 700; Xs = lambda z: 150*np.sin(z/620)
SKY = [(-90, (70, 110, 60)), (-6, (120, 168, 96)), (4, (168, 206, 120)), (18, (150, 204, 112)), (40, (110, 178, 96)), (90, (214, 240, 170))]; HAZE = (150, 196, 128)
def ground(k, first=False):
    z0 = k*STEP; X = [-1500, -800, -360, -170, -110, 0, 110, 170, 360, 800, 1500]; H = [330, 150, 60, 14, -34, -46, -34, 14, 60, 150, 330]
    def at(x, z): i = X.index(x); q = np.sin(z*.013+i*2.1)*np.sin(z*.0071+i)*(.0 if 3 <= i <= 7 else 26); return Xs(z)+x, H[i]+q, -z
    def colour(x, z): a = abs(x); g = np.array((112, 168, 74) if a > 200 else (84, 142, 132) if a < 150 else (128, 146, 76)); return np.clip(g*(1+.10*np.sin(z*.03+x)), 0, 255)
    m = strip(X, np.linspace(z0, z0+STEP, 6), at, colour, GRASS, .09); m.shine(); return centred(m, z0)
def centred(m, z0): m.v = [v+V(0, 0, z0+STEP/2) for v in m.v]; return m
def brook(k):
    z0 = k*STEP; m = strip([-150, -105, 0, 105, 150], np.linspace(z0, z0+STEP, 7), lambda x, z: (Xs(z)+x, 0, -z), lambda x, z: (60, 170, 200, 40 if abs(x) > 140 else 190), RIPPLE, .22); return centred(m.shine(), z0)
def tuft(seed, n=6):
    R = np.random.default_rng(seed); m = Mesh()
    for _ in range(n): c = R.uniform(.85, 1.15); m.add(blade(R.uniform(330, 760), R.uniform(15, 25), R.uniform(60, 330), (44*c, 104*c, 40), (150*c, 214*c, 84), 4), V(R.uniform(-60, 60), -8, R.uniform(-60, 60)), rot(0, R.uniform(0, 1024)))
    return m
CAP = spots_skin((226, 48, 44), (255, 246, 232), 13, 5.2, 5)
def mushroom(im, name, high=300):
    m = lathe([(46, -10), (34, high*.25), (28, high*.6), (30, high*.86)], 9, BARK, [(214, 196, 160), (240, 228, 200), (250, 240, 216), (220, 200, 170)], (1, .2)); r = 165
    m.add(lathe([(30, high*.84), (r*.96, high*.80)], 12, (PLAIN, None), [(170, 130, 110), (236, 210, 186)])); c = lathe([(r*.96, high*.80), (r, high*.86), (r*.88, high*1.02), (r*.58, high*1.17), (r*.25, high*1.24), (1, high*1.25)], 12, skin(name, im), (255, 255, 255)); L = c.t; c.t = [(u, 63*(1-(v[1]-high*.8)/(high*.45))) for (u, _), v in zip(L, c.v)]; m.add(c); return m
def daisy():
    m = tube([(0, -10, 0), (12, 230, 0), (-6, 470, 0), (20, 620, 0)], [13, 11, 9, 9], 5, (PLAIN, None), (92, 160, 70)); p = blade(150, 30, 30, (255, 240, 250), (255, 214, 236), 3)
    for j in range(11): m.add(p, V(20, 622, 0), rot(0, j*93)@rot(0, 0, -200))
    m.add(egg(44, lambda h: (255, 206+20*h, 60), (PLAIN, None), 9, 5, (1, .5, 1)), V(20, 634, 0)); return m
def trunk(): return lathe([(560, -60), (380, 60), (310, 260), (280, 800), (270, 2400)], 14, BARK, [(84, 70, 48), (112, 90, 62), (126, 100, 70), (130, 104, 76), (120, 130, 80)], (6, .12))
def leafboat():
    m = Mesh(); N = 7; P, C, T = [], [], []
    for i in range(N+1): z = i/N*2-1; w = 58*(1-abs(z)**2.4)**.7+1; y = 9+30*max(0, abs(z)-.45)**1.4*2; P.append([V(-w, y+17, -z*120), V(-w*.55, y+3, -z*120), V(0, y, -z*120), V(w*.55, y+3, -z*120), V(w, y+17, -z*120)]); C.append([(150, 214, 84), (122, 194, 70), (196, 232, 130), (122, 194, 70), (150, 214, 84)]); T.append([(0, 0)]*5)
    m.grid(P, C, T, (PLAIN, None)); m.shine(); both(m); m.add(tube([(0, 24, 116), (0, 44, 150), (8, 74, 172)], [5, 4, 3], 5, (PLAIN, None), (120, 170, 70))); return m
def ladybug(S):
    def shell(c, x, y): k = (np.abs(x-32) < 1.6)[..., None]; c = np.where(k, np.array([30, 20, 26]), c); return np.where((y > 58)[..., None], np.array([26, 20, 26]), c)
    y, x = np.mgrid[:64, :64].astype(float); c = np.zeros((64, 64, 3))+np.array((232, 40, 36))
    for a, b, r in ((14, 16, 6.5), (50, 16, 6.5), (20, 34, 7), (44, 34, 7), (9, 47, 5), (55, 47, 5), (32, 8, 6)): c[np.hypot(x-a, y-b) < r] = (28, 18, 24)
    im = shell(c, x, y).astype('u1')
    def half(side):         # one wing case; seen from above its picture is the skin's half
        m = Mesh(); P, T = [], []
        for i in range(8):
            e = i/7; z = np.cos(e*np.pi)*-150; r = np.sin(e*np.pi)**.6*130+1; row = [V(side*np.sin(a)*r, np.cos(a)*r*.86, -z) for a in np.linspace(0, np.pi/2, 6)][::-side]; P.append(row); T.append([(32+p[0]/136*31, 2+(1-e)*60) for p in row])
        m.grid(P, [[WHITE]*6]*8, T, skin('ladybug', im)); return m.shine()
    S['BUG_L'], S['BUG_R'] = half(-1), half(1)
    m = egg(1, (38, 28, 34), (PLAIN, None), 10, 6, (116, 60, 140)); m.add(egg(1, (40, 30, 38), (PLAIN, None), 10, 7, (74, 62, 56)), V(0, 14, 158))
    for q in (-1, 1): m.add(egg(24, (255, 255, 255), (PLAIN, None), 9, 7), V(q*38, 42, 194)); m.add(egg(15, (20, 16, 30), (PLAIN, None), 8, 6), V(q*35, 45, 209)); m.add(egg(5, (255, 255, 255), (PLAIN, None), 5, 4), V(q*31, 53, 221)); m.add(tube([(q*22, 66, 176), (q*40, 118, 190), (q*66, 136, 214)], [5, 4, 4], 4, (PLAIN, None), (40, 30, 38))); m.add(egg(10, (255, 120, 140), (PLAIN, None), 6, 5), V(q*68, 140, 217)); m.add(egg(1, (255, 236, 230), (PLAIN, None), 7, 5, (17, 12, 8)), V(q*52, 14, 202))
    m.add(tube([(-20, 4, 212), (-9, -3, 216), (9, -3, 216), (20, 4, 212)], 3.4, 4, (PLAIN, None), (255, 150, 160))); S['BUG'] = m
    S['BUG_LEG'] = tube([(0, 0, 0), (50, 12, 0), (84, -52, 0), (104, -58, 0)], [10, 9, 7, 5], 5, (PLAIN, None), (44, 32, 40))
    w = Mesh(); P = [[V(x, 0, z) for x, z in zip((20, 60, 120, 190, 250), zz)] for zz in ((50, 70, 80, 74, 30), (-10, -30, -44, -50, -20))][::-1]; w.grid(P, [[(210, 236, 255, a) for a in (60, 110, 120, 100, 60)]]*2, [[(0, 0)]*5]*2, (VEIL, None)); w.shine(); S['BUG_WING'] = w; bug_far(S)
def bug_far(S):
    m = egg(1, (38, 28, 34), (PLAIN, None), 6, 4, (116, 60, 140)); m.add(egg(1, (40, 30, 38), (PLAIN, None), 6, 5, (74, 62, 56)), V(0, 14, 158))
    for q, n in ((1, 'BUG_R'), (-1, 'BUG_L')): m.add(S[n], V(0, 36, -8), rot(-60, q*110, q*120)); m.add(egg(27, WHITE, (PLAIN, None), 6, 5), V(q*38, 42, 194)); m.add(egg(15, (20, 16, 30), (PLAIN, None), 5, 4), V(q*35, 45, 211))
    S['BUG_F'] = m
def bug(s, at, R, t, fly=0., walk=0., size=1., far=False):
    """fly: wing cases open; walk: how fast the legs go; far: all in one piece."""
    if far:
        s.put('BUG_F', at, R, size)
        for q in (-1, 1): s.blend('BUG_WING', V(*at)+R@V(0, 74, 10)*size, R@np.diag([q, 1, 1])@rot(0, 0, 120*sin(t*160)+40), size*1.2)
        return
    s.put('BUG', at, R, size)
    for q, n in ((1, 'BUG_R'), (-1, 'BUG_L')): s.put(n, V(*at)+R@V(0, 6+30*fly, -8)*size, R@rot(-60*fly, q*110*fly, q*120*fly), size)
    for q in (-1, 1):
        for j in range(3): a = 26*sin(t*22*walk+j*340+(q > 0)*512); s.put('BUG_LEG', V(*at)+R@V(q*84, -22, (j-1)*78)*size, R@rot(0, (0 if q > 0 else 512)+q*(j-1)*-70+a, 30*fly*q), size)
        if fly > .05: s.blend('BUG_WING', V(*at)+R@V(0, 74, 10)*size, R@np.diag([q, 1, 1])@rot(0, 0, 120*sin(t*160)+40), size*1.2, 0, WHITE, 255*fly)
def solids(S):
    fg.friend(S); S['WOOD'] = dome(SUN, SKY, (250, 255, 200))
    for k in range(-1, 11): S[f'GROUND_{k}'], S[f'BROOK_{k}'] = ground(k), brook(k)
    for i in range(3): S[f'TUFT_{i}'] = tuft(40+i, 6-i)
    S['MUSH'], S['MUSH_B'] = mushroom(CAP, 'cap'), mushroom(spots_skin((246, 170, 60), (255, 236, 190), 10, 6, 8), 'cap2', 210); S['DAISY'], S['TRUNK'], S['LEAF'] = daisy(), trunk(), leafboat(); S['DEW'] = drop3(30); S['BEAM'] = beam(60, 190, 1700); ladybug(S)
    f = Mesh(); p = blade(300, 34, 190, (54, 124, 52), (120, 196, 80), 4); [f.add(p, V(0, -10, 0), rot(0, j*146)) for j in range(7)]; S['FERN'] = f
    for n in ('glow', 'drop', 'puff'): S['*'+n] = square(n)
R0 = np.random.default_rng(12); THINGS = []
for i in range(64):
    q = -1 if i % 2 else 1; z = i*118+R0.uniform(-40, 40)-250; d = R0.uniform(200, 300) if i % 3 else R0.uniform(320, 620); n = ['TUFT_0', 'MUSH', 'TUFT_1', 'DAISY', 'FERN', 'TUFT_2', 'MUSH_B', 'FERN'][int(R0.integers(8))]; THINGS.append((n, q*d, z, R0.uniform(0, 1024), R0.uniform(.75, 1.25)*(.8 if n in ('MUSH', 'MUSH_B', 'DAISY') else 1), 12+.13*max(0, d-170)+(d > 300)*24))
TREES = [(-900, 900), (980, 1900), (-1000, 3000), (900, 4100), (-950, 5000), (1000, 6100), (-900, 7200), (0, 8300)]
def play(s):
    Z = keys([(-1, -120), (0, 60), (4, 2050), (6.2, 3150), (7.4, 3950), (9.4, 5050), (12, 6500), (13, 7000)], 14)
    ang = keys([(0, 200), (1.4, 160), (2.8, 40), (4.3, -20), (5.2, 12), (6.6, 0), (7.6, -50), (8.8, -36), (10, 26), (11, 6), (12, 0)], 18); dist = keys([(0, 560), (1.4, 250), (2.8, 260), (4.4, 330), (5.4, 420), (6.6, 460), (7.8, 560), (9, 620), (10.4, 560), (12, 620)], 16); up = keys([(0, 330), (1.4, 70), (3, 46), (4.6, 80), (5.6, 60), (7, 110), (8.6, 60), (10, 40), (12, 70)], 16)
    gap = keys([(4.2, 1100), (5.2, 620), (6.4, 330), (7.2, 300), (8, 330), (9.4, 260), (10.6, 220), (11.4, -80), (12, -800)], 14); high = keys([(4, 60), (7.0, 70), (7.9, 250), (9, 300), (10.3, 215), (11.2, 300), (12, 420)], 16); side = keys([(4, 60), (6, -30), (7.4, 60), (8.4, -150), (9.6, 150), (10.6, -30), (12, 0)], 18)
    for r in range(BARS*BAR):
        b = r/BAR; t = r*2; z = Z(b); at = V(Xs(z), 3+3*sin(t*5), -z); d = V(Xs(z+40)-Xs(z), 0, -40); boat = fg.facing(d)@rot(9*sin(t*4), 0, 14*sin(t*5+90)); a = np.radians(ang(b)); scared = ease((b-5.9)/.3)*(1-ease((b-8.6)/.5)); C = at+V(0, 56+60*ease((b-7)/1.5)*(1-ease((b-10)/1)), 0); eye = C+V(np.sin(a)*dist(b), up(b)-30, -np.cos(a)*dist(b)); eye[1] = max(eye[1], 26+.2*max(0, abs(eye[0]-Xs(-eye[2]))-120)); dark = max(1-ease(b/.45), ease((b-(BARS-.4))/.35))
        s.row(eye, C, SUN+norm(eye-C)*.35, (255, 246, 196), (104, 128, 98), HAZE, (700, 3600), roll=.05*sin(t*2), veil=255*dark); s.sky('WOOD')
        for k in range(-1, 11):
            m = V(0, 0, -(k*STEP+STEP/2))
            if abs(m[2]-eye[2]) < 2500: s.put(f'GROUND_{k}', m); s.blend(f'BROOK_{k}', m, arg=-t*1.7 % 256, near=-3000)
        for x, tz in TREES:
            if abs(-tz-eye[2]) < 3900: s.put('TRUNK', (Xs(tz)+x, 100, -tz), rot(0, tz))
        for n, x, tz, w, k, y in THINGS:
            p = V(Xs(tz)+x, y, -tz); far = np.linalg.norm(p-eye)
            q = eye-C; u = np.clip((p-C)@q/(q@q), 0, 1); near = np.hypot(*(p-C-u*q)[[0, 2]])          # who stands between the eye and the boat bows down
            p = p-V(0, 700*k*ease((230-near)/110), 0)
            if 150*k < far < 1650: s.put(n, p, rot(6*sin(t*3+tz), w, 6*sin(t*2.3+tz)), k*min(1, (1650-far)/300+.2))
        for i in range(9):
            tz = i*820+300; p = V(Xs(tz)+(-1)**i*190, -20, -tz); f = np.linalg.norm(p-eye)
            if 300 < f < 2600: s.blend('BEAM', p, s.R.T@rot(0, 0, 70), 1, 0, WHITE, 200*min(1, (f-300)/400)*(.8+.2*sin(t*2+i*200)))
        for i in range(16): g = np.random.default_rng(i); p = V(*g.uniform(-1, 1, 3))*V(420, 170, 420)+V(0, 190, 0); p = p+V(30*sin(t*2+i*99), 24*sin(t*1.7+i*50), 0); q = (p-eye) % V(840, 340, 840)-V(420, 0, 420); s.spot('*glow', V(eye[0]+q[0], 20+(p[1]+t*.2) % 340, eye[2]+q[2]), 7, None, (255, 255, 190), 200)
        s.put('LEAF', at, boat); look = eye-at; face = fg.facing(V(np.sin(a), 0, -np.cos(a))*(.0 if b < 2.4 else .9)+norm(d)); shake = 10*sin(t*60)*scared
        fg.axolotl(s, at+boat@V(0, 74+3*sin(t*10), 10), boat@fg.facing(boat.T@(fg.facing(d)@V(0, 0, 1)+(norm(V(np.sin(a), 0, -np.cos(a))) if 2.2 < b < 5.4 or b > 8.6 else V(0, 0, 0))*1.4+(V(0, 0, 2.2) if 5.4 <= b < 5.9 else 0)))@rot(0, shake, 20*sin(t*8)), t*(1+scared), 0, .62, .2+.8*(b > 9.2), 1+scared)
        for i in range(3): q = (t/50+i/3) % 1; s.spot('*puff', at+V(0, 2, 90+q*160), 60+90*q, 16+18*q, (225, 246, 255), 130*(1-q))
        if b > 4.1:
            fly = ease((b-7.2)/.5); bz = z-gap(b); p = V(Xs(bz)+side(b), high(b)+(8*sin(t*22) if fly < .5 else 14*sin(t*7)), -bz); f = fg.facing(V(at[0], 0, at[2])-V(p[0], 0, p[2]) if fly < .5 else norm(eye-p)*V(1, .5, 1)+V(0, 0, -.6)); bug(s, p, f, t, fly, 1-fly, .85)
            if fly < .5:
                for i in range(6): q = (t/30+i/6) % 1; s.spot('*drop', p+V((-1)**i*(70+90*q), -40+150*q*(1-q)*2-30*q, 60), 11*(1-q*.6), None, (230, 246, 255), 230*(1-q))
        for i in range(10):        # dew on the blades, near
            tz = i*640+150; p = V(Xs(tz)+(-1)**i*185, 120+40*sin(i*300), -tz)
            if 120 < np.linalg.norm(p-eye) < 1500: s.blend('DEW', p, np.eye(3), .8, 0, WHITE, 255); s.spot('*glow', p, 50, None, (255, 255, 230), 110+60*sin(t*9+i*200))
        for x, y, w in WORDS:
            if x <= b < y: s.say(w)
