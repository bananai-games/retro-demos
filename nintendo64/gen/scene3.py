"""The third: four friends race down a river, on boards, between the walls of a canyon."""
from lands import *; from stage import *; import figures as fg
from scene1 import mist, WHITE
BARS, WORDS = 14, [(.8, 2.4, 'FOUR FRIENDS, ONE RIVER'), (3.0, 4.5, 'HOLD ON!')]
SUN = V(-.35, .75, -.30); LONG, STEP = 4000, 800; FALLS = [6400, 14400]; DEEP = 270; FAST = 1480
SKY = [(-90, (150, 190, 220)), (-4, (196, 226, 240)), (3, (206, 234, 250)), (14, (140, 204, 252)), (36, (76, 152, 240)), (90, (30, 92, 214))]; HAZE = (206, 214, 222)
Xs = lambda z: 270*np.sin(z*2*np.pi/LONG)+60*np.sin(z*6*np.pi/LONG+.6)
def level(z): return -.05*z-DEEP*sum(z >= f for f in FALLS)
def jag(z, y): return 34*np.sin(z*10*np.pi/LONG+y*.02)+26*np.sin(z*26*np.pi/LONG+y*.05+1)
def canyon(k):
    z0 = k*STEP; Z = np.linspace(z0, z0+STEP, 6); m = Mesh(); low = lambda z: -.05*(z-z0)
    X = [-300, -245, -120, 0, 120, 245, 300]; H = [34, -26, -62, -70, -62, -26, 34]; m.add(strip(X, Z, lambda x, z: (Xs(z)+x, H[X.index(x)]+low(z), -z), lambda x, z: (226, 190, 140) if abs(x) > 280 else (120, 176, 160) if abs(x) > 200 else (74, 140, 146), SAND, .14))
    Y = [30, 130, 250, 270, 470, 690, 720]; W = [300, 332, 346, 450, 474, 500, 900]; C = [(214, 140, 96), (236, 170, 116), (220, 128, 84), (150, 190, 96), (206, 112, 80), (240, 178, 126), (150, 186, 100)]; o = z0*.13//64*64
    for q in (-1, 1):
        P = [[V(Xs(z)+q*(w+(jag(z+q*700, y) if i else 0)), y+low(z)-(20 if i > 1 else 0), -z) for z in Z] for i, (y, w) in enumerate(zip(Y, W))]; T = [[(z*.13-o, y*.16) for z in Z] for y in Y]; col = [[np.array(c)*(1+.07*np.sin(z*.017+i*2)) for z in Z] for i, c in enumerate(C)]
        if q < 0: P, T, col = P, T, col
        else: P, T, col = [r[::-1] for r in P], [r[::-1] for r in T], [r[::-1] for r in col]
        m.grid(P, col, T, LAYER)
    m.v = [v+V(0, 0, z0+STEP/2) for v in m.v]; return m.shine()
def river(k):
    z0 = k*STEP; m = strip([-285, -225, 0, 225, 285], np.linspace(z0, z0+STEP, 6), lambda x, z: (Xs(z)+x, -.05*(z-z0), -z), lambda x, z: (200, 240, 250, 210) if abs(x) > 250 else (40, 176, 214, 236) if x else (20, 150, 206, 236), RIPPLE, .16); m.v = [v+V(0, 0, z0+STEP/2) for v in m.v]; return m.shine()
def ledge():
    """Where the river falls: rock across, and the water over it."""
    m = Mesh(); X = np.linspace(-900, 900, 9); m.grid([[V(x, -DEEP-80, -6+22*np.sin(x*.02)) for x in X], [V(x, -DEEP*.5, 14*np.sin(x*.03)) for x in X], [V(x, -4 if abs(x) < 300 else 40, 0) for x in X]], [[(150, 92, 74)]*9, [(196, 124, 90)]*9, [(220, 150, 106)]*9], [[(x*.1, y) for x in X] for y in (0, 24, 48)], LAYER); return turnback(m).shine()
def turnback(m): m.f = [(a, c, b, h) for a, b, c, h in m.f]; return m
def sheet():
    m = Mesh(); X = np.array([-262, -200, 0, 200, 262]); Y = [(6, 30), (2, -20), (-60, -58), (-DEEP*.6, -84), (-DEEP-8, -96)][::-1]; m.grid([[V(x, y, z) for x in X[::-1]] for y, z in Y], [[(120, 206, 236, a) for a in (60, 240, 240, 240, 60)]]*5, [[(x*.2, -y*.14) for x in X] for y, _ in Y], FALL); return m.shine()
def board(c, d):
    m = Mesh(); P, C = [], []; N = 8
    for i in range(N+1): z = i/N*2-1; w = 21*(1-abs(z)**3)**.6+1; y = 14*max(0, z-.3)**1.6*2+4*max(0, -z-.7); P.append([V(-w, y, z*84), V(-w*.3, y+3.4, z*84), V(w*.3, y+3.4, z*84), V(w, y, z*84), V(w*.6, y-6, z*84), V(-w*.6, y-6, z*84), V(-w, y, z*84)][::-1]); C.append([c, d, c, c, WHITE, WHITE, c][::-1])
    m.grid(P, C, [[(0, 0)]*7]*(N+1), (PLAIN, None)); return m.shine()
def wake():
    m = Mesh(); P, C = [], []
    for i in range(6): h = i/5; w = 14+100*h; a = 210*(1-h)**1.2; P.append([V(-w-20*h, 3, -20-h*330), V(-w*.72, 3, -20-h*330), V(-w*.3, 3, -20-h*330), V(w*.3, 3, -20-h*330), V(w*.72, 3, -20-h*330), V(w+20*h, 3, -20-h*330)]); C.append([(245, 252, 255, q) for q in (0, a, a*.25*(1-h), a*.25*(1-h), a, 0)])
    m.grid(P, C, [[(0, 0)]*6]*6, (VEIL, None)); return m.shine()
def arch():
    A = np.linspace(-.08, np.pi+.08, 9); return tube([(np.cos(a)*470, np.sin(a)*560-40, 60*np.sin(a*3)) for a in A], [120, 90, 76, 66, 70, 64, 74, 96, 130], 7, LAYER, [(206, 118, 84), (226, 150, 104), (236, 172, 120), (214, 134, 92), (240, 184, 130), (214, 134, 92), (236, 172, 120), (226, 150, 104), (206, 118, 84)], .3)
def solids(S):
    for w in ('pink', 'blue', 'gold', 'plum'): fg.friend(S, w, w == 'pink')
    S['DAY'] = dome(SUN, SKY, (255, 250, 220))
    for k in range(5): S[f'CANYON_{k}'], S[f'RIVER_{k}'] = canyon(k), river(k)
    S['LEDGE'], S['SHEET'], S['WAKE'], S['ARCH'] = ledge(), sheet(), wake(), arch()
    for n, c, d in (('pink', (255, 214, 60), (255, 120, 60)), ('blue', (255, 90, 110), (255, 220, 220)), ('gold', (70, 210, 220), (240, 255, 255)), ('plum', (140, 230, 90), (250, 255, 170))): S['BOARD_'+n] = board(c, d)
    r = np.random.default_rng(5); S['ROCK'] = ball_mesh(60, (200, 140, 112), LAYER, 3, .8, .2, 7, 4).shine(); S['LOG'] = tube([(-230, 0, 0), (0, 6, 0), (230, 0, 0)], 30, 8, BARK, (170, 120, 84), .3); S['PALM_F'] = palm(); S['CRAB'] = model('assets/models/o-crab.obj', fg.SKINS['crab']); S['PUFF'] = model('assets/models/o-puffer.obj', fg.SKINS['puffer'])
    for n in ('glow', 'ball', 'puff', 'drop', 'streak'): S['*'+n] = square(n)
RACE = {'pink': [(0, 0), (3, 40), (5, -60), (7, 60), (9.5, 160), (12, 60), (14, 40)], 'blue': [(0, 90), (2, 170), (4, 120), (6, 150), (8, -40), (10, -90), (12, -30), (14, -120)], 'gold': [(0, -100), (3, -90), (5, 70), (7, -120), (9, 50), (11, 10), (14, -60)], 'plum': [(0, 200), (2, -10), (4, -190), (7, -20), (9, -130), (12, 150), (14, -190)]}
LANE = {'pink': [(0, 0), (2, -50), (4, 30), (6, 0), (8, -40), (10, 20), (14, 0)], 'blue': [(0, 110), (3, 130), (5, 110), (8, 130), (11, 90), (14, 130)], 'gold': [(0, -120), (3, -140), (6, -110), (9, -140), (14, -110)], 'plum': [(0, 60), (2, 60), (4, 70), (7, 60), (9, 50), (12, -50), (14, 60)]}
ROCKS = [(1900, 190), (2700, -200), (4300, 205), (5200, -195), (8800, 200), (9500, -205), (12100, 200), (12900, -190), (16700, 210), (18300, -200)]; LOGS = [10600, 11300, 17300]; ARCHES = [3300, 8200, 13400, 19000]
PALMS = [(z*760+200, (-1)**z) for z in range(28)]
def above(z, seed=0):
    """How high over the water: off the edge of a fall, or over a log."""
    y = 0
    for f in FALLS:
        d = z-f
        if 0 <= d < 1000: y = max(y, DEEP+.30*d-.00105*d*d+.05*d)
    for f in LOGS: d = (z-f)/210; y = max(y, 110*(1-d*d)) if abs(d) < 1 else y
    return y
def play(s):
    race, lane = {k: keys(v, 16) for k, v in RACE.items()}, {k: keys(v, 16) for k, v in LANE.items()}; ZZ = lambda b: 500+FAST*b
    cam = keys([(0, (-420, 0, 190)), (1.8, (-330, 40, 110)), (2.7, (60, 190, 60)), (3.6, (420, 60, 70)), (5.0, (380, -60, 90)), (5.55, (200, -190, 120)), (6.3, (-300, -60, 150)), (7.2, (-360, 60, 120)), (8.2, (-160, -200, 60)), (9.2, (330, -30, 60)), (10.3, (400, 40, 50)), (11, (40, 200, 60)), (12, (-380, 0, 110)), (13, (-440, 0, 170)), (14, (-520, 0, 260))], 11)
    for r in range(BARS*BAR):
        b = r/BAR; t = r*2; z = ZZ(b); dark = max(1-ease(b/.4), ease((b-(BARS-.45))/.4)); d, l, h = cam(b)*(1.5, .9, 1.25); C = V(Xs(z)+20, min(level(z)+above(z), level(z-200)+above(z)*.7)+66, -z); zc = z+d; eye = V(Xs(zc)+l, max(level(zc)+36, C[1]-66+h), -zc)
        s.row(eye, C, norm(SUN)+norm(eye-C)*.4, (255, 240, 206), (124, 116, 128), HAZE, (1500, 4600), roll=.07*sin(t*1.5)+.10*np.sin(z*2*np.pi/LONG+1), veil=255*dark); s.sky('DAY'); sun = eye+norm(SUN)*2900; s.spot('*glow', sun, 1200, None, (255, 250, 210), 170, near=-9000)
        for i in range(8): w = i*.8; s.spot('*puff', eye+V(np.sin(w)*2700, 640+260*(i % 3), np.cos(w)*2700), 620, 190, WHITE, 200, near=-7000)
        k0 = int(-eye[2]//STEP)
        for k in range(max(0, k0-6), k0+7):
            a = k*STEP; m = V(0, level(a), -(a+STEP/2)); f = abs(m[2]-eye[2])
            if f < 3900: s.put(f'CANYON_{k%5}', m); s.blend(f'RIVER_{k%5}', m, arg=t*4 % 256, near=-3000)
        for f in FALLS:
            p = V(Xs(f), level(f-1), -f)
            if abs(p[2]-eye[2]) < 4000:
                s.put('LEDGE', p); s.blend('SHEET', p, arg=-t*6 % 256)
                for i in range(6): q = (t/40+i/6) % 1; s.spot('*puff', p+V(-220+i*88, -DEEP+10+70*q, -130), 90+110*q, 60+70*q, WHITE, 200*(1-q))
        for i, (rz, x) in enumerate(ROCKS):
            if abs(rz+eye[2]) < 3000: s.put('ROCK', (Xs(rz)+x, level(rz)-6, -rz), rot(0, i*170)); i % 3 == 0 and s.put('CRAB', (Xs(rz)+x, level(rz)+52, -rz), fg.facing(eye-V(Xs(rz)+x, eye[1], -rz))@rot(0, 0, 40*sin(t*12)), 1.1)
        for lz in LOGS:
            if abs(lz+eye[2]) < 3000: s.put('LOG', (Xs(lz), level(lz)+14, -lz), rot(0, 0, 6*sin(t*3)))
        for a in ARCHES:
            if abs(a+eye[2]) < 4000: s.put('ARCH', (Xs(a), level(a), -a), rot(0, 40))
        for pz, q in PALMS:
            if 200 < abs(pz+eye[2]) < 2600: s.put('PALM_F', (Xs(pz)+q*(396+20*np.sin(pz)), level(pz//STEP*STEP)+246, -pz), rot(0, pz, 20*sin(t*2+pz)), 1.7)
        for i in range(4):          # fish that leap
            fz = 3700+i*4300; q = (z+300-fz)/900
            if 0 < q < 1: s.put('PUFF', (Xs(fz)-150+300*q, level(fz)-40+900*q*(1-q), -fz), rot(q*900, 256), 1.2); s.spot('*drop', (Xs(fz)-150+300*q, level(fz)-90+900*q*(1-q), -fz), 14)
        for n in RACE:
            wz = z+race[n](b)*(1.25 if n != 'pink' else 1); x = lane[n](b); away = np.linalg.norm(V(Xs(wz)+x, level(wz)+60, -wz)-eye); x += (1 if x > l else -1)*170*ease((420-away)/260); y = above(wz); near = lambda q: V(Xs(q)+x, level(q)+above(q), -q); p = near(wz); air = y > 4; v = near(wz+14)-near(wz-14); bank = np.clip((Xs(wz+120)-2*Xs(wz)+Xs(wz-120))*.02, -.5, .5); R = fg.facing(v if air else V(v[0], v[1]*.6, v[2]), roll=-bank+(.0 if not air else .3*np.sin(wz*.01))); p = p+V(0, 7+(3*sin(t*12+x*9) if not air else 0), 0)
            s.put('BOARD_'+n, p, R); side = R@rot(0, 190 if x < 80 else -190)
            fg.axolotl(s, p+R[:, 1]*66, side@rot(0, 0, 18*sin(t*8+x)), t*1.2+x, 0, 1, .55+.45*air, .8+.6*air, n)
            if not air:
                s.blend('WAKE', V(p[0], level(wz)+2, p[2]), fg.facing(V(v[0], v[1], v[2])), 1, 0, WHITE, 235)
                for i in range(3): q = (t/24+i/3) % 1; e = np.sin(i*37+int(t/24+i/3)*17.); s.spot('*drop', V(p[0], level(wz), p[2])+R@V(e*46+(-1)**i*26*q, 90*q*(1-q)*2, -60-90*q), 11*(1-q*.5), None, WHITE, 230*(1-q))
            for f in FALLS:           # where it lands
                q = (wz-f-740)/500
                if 0 < q < 1: g = np.random.default_rng(int(f)); [s.spot('*drop', V(Xs(f+740)+x, level(f+740), -(f+740)-q*200)+V(np.cos(a)*170*q*k, 520*k*q*(1-q), np.sin(a)*170*q*k), 16*(1-q*.5), None, WHITE, 240*(1-q)) for a, k in zip(g.uniform(0, 6.28, 9), g.uniform(.4, 1, 9))]
        for x, y, w in WORDS:
            if x <= b < y: s.say(w)
