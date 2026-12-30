"""The run over the roofs, late in the afternoon, down to the harbour."""
from stage import *; import figures as fg, town; from town import *
SUN = norm(V(-.52, .44, -.76)); WARM, COLD, HAZE = (255, 214, 158), (154, 144, 166), (255, 214, 176); BARS = 11; SHADE = (212, 190, 202)
WORDS = [(.35, 1.35, 'BANANAI PRESENTS'), (1.75, 2.9, 'A DREAMCAST OF 1998'), (6.3, 7.3, 'REAL SHADOWS')]
SKY = [(-90, (120, 150, 180)), (-3, (240, 200, 176)), (0, (255, 216, 178)), (5, (255, 206, 166)), (13, (236, 190, 180)), (28, (150, 176, 216)), (55, (84, 134, 204)), (90, (52, 98, 182))]
low = lambda z: float(np.interp(z, [-7000, -6500, -400, 1400], [30, 30, 470, 520]))
RUN = [('flat', 0, -700, 1500, 460, 1000), ('along', 0, -2300, -1080, 420, 810), ('flat', 60, -3700, -2650, 600, 770), ('across', 60, -5000, -4050, 640, 640), ('flat', 0, -6900, -6100, 760, 250)]
WALLS = [(255, 234, 214), (250, 204, 170), (240, 172, 146), (255, 212, 172), (240, 196, 190), (250, 190, 150), (255, 246, 236)]
# bar, where its feet are, how it goes on: r on the ground, j through the air (how high), w under water
PATH = [(1.05, (0, 1000, 1250), 'r', 0), (2.02, (0, 1000, -650), 'j', 150), (2.32, (0, 945, -1200), 'r', 0), (2.92, (0, 945, -2250), 'j', 190), (3.32, (60, 772, -2780), 'r', 0), (3.86, (60, 772, -3650), 'j', 210), (4.25, (60, 722, -4185), 'r', 0), (4.60, (60, 936, -4525), 's', 0), (5.02, (60, 655, -4990), 'j', 500), (6.08, (0, 236, -5985), 'j', 330), (6.72, (0, 252, -6420), 'r', 0), (6.98, (0, 252, -6860), 'j', 330), (7.92, (-20, -30, -7760), 'w', 0), (8.72, (60, -60, -8160), 'j', 230), (9.12, (130, 14, -8420), 'e', 0), (12, (130, 14, -8420), 'e', 0)]
LETTERS = [(255, 70, 150), (255, 122, 60), (255, 206, 60), (50, 200, 226), (80, 220, 124), (255, 190, 60), (90, 150, 255)]
def feet(b):
    for (t0, p, k, h), (t1, q, *_) in zip(PATH, PATH[1:]):
        if b < t1:
            u = np.clip((b-t0)/(t1-t0), 0, 1); a = V(*p)*(1-u)+V(*q)*u; a[1] += 4*h*u*(1-u) if k == 'j' else -150*np.sin(np.pi*u) if k == 'w' else 0; return a, k, u
    return V(*PATH[-1][1]), 'e', 1
def dome():
    m = Mesh(); E = np.radians([-40, -8, -3, 0, 3, 7, 13, 21, 32, 46, 64, 90]); N = 32; P, C = [], []
    for e in E:
        p, c = [], []
        for j in range(N+1): a = j*2*np.pi/N; d = V(np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)); k = max(0, d@SUN)**7*.85; b = np.array([np.interp(np.degrees(e), [q for q, _ in SKY], [w[i] for _, w in SKY]) for i in range(3)]); p.append(d*20000); c.append(b*(1-k)+np.array((255, 238, 190))*k)
        P.append(p); C.append(c)
    m.grid(P, C, [[(0, 0)]*(N+1)]*len(E), Way(NOFOG)); return m
def sea():
    m = Mesh(); X = np.sign(q := np.linspace(-1, 1, 19))*np.abs(q)**1.8*17000; Z = -6960-17000*np.linspace(0, 1, 19)**1.9; P = [[V(x, 0, z) for x in X] for z in Z]; C = []
    for r in P:
        c = []
        for p in r: d = norm(p-V(0, 500, -5500)); g = max(0, norm(V(d[0], 0, d[2]))@norm(V(SUN[0], 0, SUN[2])))**60; far = np.clip((-6960-p[2])/12000, 0, 1); k = np.array((30, 128, 150))*(1-far)+np.array((116, 156, 184))*far; c.append(k*(1-.75*g)+np.array((255, 226, 170))*.75*g)
        C.append(c)
    m.grid(P, C, [[(p[0]/520, p[2]/520) for p in r] for r in P], Way(MOVES | WAVE | SHADED, 'waves', 'waves^')); m.n = [V(0, 1, 0)]*len(m.v); return m
def square(n, add): m = Mesh(); m.quad([(-64, -64, 0), (64, -64, 0), (64, 64, 0), (-64, 64, 0)], Way(BLEND | ALPHA | CLAMP | (ADD | NOFOG if add else 0), n)); return m
def hills():
    m = Mesh(); r = np.random.default_rng(9)
    for z, h, c in ((-17500, 1500, (206, 172, 190)), (-15500, 900, (186, 150, 170))):
        x = np.linspace(-16000, 16000, 60); y = h*np.clip(np.interp(x, np.linspace(-16000, 16000, 22), r.uniform(.1, 1, 22))*np.clip((abs(x+3500)-2600)/5000, 0, 1), 0, 1); m.grid([[V(a, -40, z) for a in x], [V(a, b, z) for a, b in zip(x, y)]], [[(244, 204, 176)]*60, [c]*60], [[(0, 0)]*60]*2, Way(NOFOG))
    return m
def coast():
    """The land on both sides of the town and behind it."""
    r = np.random.default_rng(12); w = r.uniform(0, 6.28, 6)
    def land(x, z): d = max(0, max(abs(x)-3300, z-1200)); n = .6+.25*np.sin(x/900+w[0])+.25*np.sin(z/1100+w[1])+.15*np.sin((x+z)/500+w[2]); shore = np.clip((z+7300+300*np.sin(x/700+w[3])+150*np.sin(x/310+w[4]))/2200, 0, 1); return low(z)-8+1500*ease(d/5200)*n*shore-60*(1-min(1, shore*9))
    def colour(x, z, y): k = .5+.5*np.sin(x/370+z/290+w[5]); return tuple(np.array((196, 176, 96))*(1-k)+np.array((122, 150, 82))*k) if y > 40 else (236, 214, 170)
    o = []
    for X, Z in ((np.linspace(3300, 15000, 14), np.linspace(5000, -8200, 16)), (np.linspace(-15000, -3300, 14), np.linspace(5000, -8200, 16)), (np.linspace(-3300, 3300, 8), np.linspace(6500, 1200, 6))): m = Mesh(); P = [[V(x, land(x, z), z) for x in X] for z in Z]; m.grid(P, [[colour(*p[[0, 2, 1]]) for p in q] for q in P], [[(p[0]/900, p[2]/900) for p in q] for q in P], Way(SHADED*0, 'waves')); o.append(m)
    return o
def stand(add):
    """All that stands still: add(mesh, its hull, how long its shadow is, whether it is lit already)."""
    r = np.random.default_rng(3); add(hills(), lit=True); add(sea(), lit=True); [add(m) for m in coast()]
    for z0 in range(1400, -7000, -1400):
        for x0 in range(-3600, 3600, 1800): m = Mesh(); z1 = max(z0-1400, -7050); Z = np.linspace(z0, z1, 6); m.grid([[V(x, low(z), z) for x in np.linspace(x0, x0+1800, 5)] for z in Z], [[(255, 246, 236)]*5]*6, [[(x/330, z/330) for x in np.linspace(x0, x0+1800, 5)] for z in Z], PAVE); add(m)
    m = Mesh(); [m.quad([(x, -60, -7050), (x+600, -60, -7050), (x+600, 30, -7050), (x, 30, -7050)][::-1], BRICK, (220, 206, 190), ((0, .4), (3, .4), (3, 0), (0, 0))) for x in range(-3600, 3600, 600)]; add(m)
    for i, (k, x, z0, z1, w, y) in enumerate(RUN): m, h = house(x, z0, z1, w, low(z0)-40, y, k, WALLS[(0, 1, 3, 6, 2)[i]], 100+i); add(m, h, 1500 if i < 4 else 700)
    taken = [(x-w/2-90, x+w/2+90, z0-60, z1+60) for _, x, z0, z1, w, _ in RUN]+[(-420, 520, -6100, -5000)]; n = 0
    for x in np.arange(-3300, 3301, 560):
        z = 1300+r.uniform(-200, 0)
        while z > -6500:
            d, w = r.uniform(420, 820), r.uniform(360, 480); xx = x+r.uniform(-50, 50); z0 = z-d
            if not any(xx+w/2 > a and xx-w/2 < b and z > c and z0 < e for a, b, c, e in taken):
                top = low((z+z0)/2)+r.uniform(170, 330)+(160 if abs(x) > 1500 else 0)-(110 if abs(x) < 700 else 0); k = r.choice(['along', 'across', 'flat'], p=[.45, .35, .2]); m, h = house(xx, z0, z, w, low(z0)-40, top, k, WALLS[r.integers(len(WALLS))], 200+n, abs(x) < 1800, ('+z', '-z', '-x' if x > 0 else '+x') if abs(x) < 2300 else ('+z', '-z')); add(m, h, 1000 if abs(x) < 1800 else 0); n += 1
            z = z0-r.uniform(110, 260)
    for x, z in ((-1000, -3150), (1650, -5600)): m, h = tower(x, z, low(z)-20, 760); add(m, h, 2000)
    c = cypress(); 
    for x, z, k in ((-330, -5250, 1.), (-330, -5520, .9), (-330, -5790, 1.05), (450, -5230, 1.1), (450, -5790, .95), (-1300, -6700, 1.1), (900, -6750, 1.2), (1150, -6720, 1.)): m = Mesh(); m.add(c, V(x, low(z), z), k=k); add(m, ([V(x, low(z)+300*k, z)]+[V(x+np.cos(a)*42*k, low(z)+70*k, z+np.sin(a)*42*k) for a in np.arange(6)*np.pi/3]+[V(x, low(z)+20*k, z)], [(0, 1+j, 1+(j+1) % 6) for j in range(6)]+[(7, 1+j, 1+(j+1) % 6) for j in range(6)]), 700)
    m = Mesh()          # the awning it bounces on, and the poles of the washing
    for i in range(6): x0, x1 = -300+i*100, -200+i*100; m.quad([(x0, 208, -5900), (x1, 208, -5900), (x1, 246, -6086), (x0, 246, -6086)], STRIPE, T=((i/2, 1), (i/2+.5, 1), (i/2+.5, 0), (i/2, 0))); m.quad([(x0, 184, -5898), (x1, 184, -5898), (x1, 208, -5900), (x0, 208, -5900)], STRIPE, T=((i/2, .3), (i/2+.5, .3), (i/2+.5, 0), (i/2, 0)))
    for x in (-298, 298): box(m, (x-5, 20, -5912), (x+5, 208, -5902), WOOD)
    add(m, ([(-300, 200, -5900), (300, 200, -5900), (300, 240, -6086), (-300, 240, -6086), (0, 210, -6000), (0, 230, -6000)], [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 0, 5), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]), 500)
    m = Mesh()
    for z in (-2980, -3230, -3480):
        for x in (182, 300, -180, -62)[:4 if z == -2980 else 2]: box(m, (x-4, 770, z-4), (x+4, 990, z+4), WOOD)
        for a, b in ((182, 300), (-180, -62))[:2 if z == -2980 else 1]: box(m, (a, 984, z-1), (b, 987, z+1), Way(SHADED), (90, 70, 66))
    add(m); p = Mesh(); p.add(palm := model('assets/models/palm.obj', Way(SHADED), None)); 
    for x, z, k in ((-700, -6900, 2.6), (620, -6960, 2.4), (1900, -6900, 2.8)): m = Mesh(); m.add(palm, V(x, 28, z), rot(0, x), k); add(m)
def solids(S, G):
    for w in ('pink', 'blue', 'gold', 'plum'): fg.friend(S, w)
    fg.hulls(G); S['SKY'] = dome(); S['BOAT'], S['BOAT_B'], S['SAIL'], S['SAIL_B'] = boat(), boat((60, 130, 200)), sail(), sail(c=(255, 190, 150)); S['GULL'], S['GULL~'] = gull(); S['GULL.'], S['GULL.~'] = gull(1); S['SHEET'] = cloth_of(104, 150, Way(LIT | WAVE | TWOSIDED, 'cloth')); G['SHEET'] = ([(-52, -146, 1.5), (52, -146, 1.5), (52, 0, 1.5), (-52, 0, 1.5), (-52, -146, -1.5), (52, -146, -1.5), (52, 0, -1.5), (-52, 0, -1.5)], [(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])
    for n in ('glow', 'ball', 'cloud', 'drop', 'foam', 'ring'): S['*'+n] = square(n, n in ('glow', 'ball'))
    ring = Mesh(); ring.quad([(-64, 0, 64), (64, 0, 64), (64, 0, -64), (-64, 0, -64)], Way(BLEND | ALPHA | CLAMP, 'ring')); S['RIPPLE'] = ring
    for i, (c, m) in enumerate(zip('AXONEON', LETTERS)): S[f'LETTER_{i}'] = model(f'assets/models/letter-{c}.obj', Way(LIT), m)
def sunny(p, boxes):
    """Does the sun get there: no house on the way."""
    for lo, hi in boxes:
        with np.errstate(divide='ignore'): a, b = (lo-p)/SUN, (hi-p)/SUN
        if max(np.minimum(a, b).max(), 1) < np.maximum(a, b).min(): return 0.
    return 1.
def fall_of_shadow(p, boxes):
    """How far from p, away from the sun, something is met."""
    t = (p[1]-(low(p[2]) if p[2] > -7050 else 0))/SUN[1]
    for lo, hi in boxes:
        with np.errstate(divide='ignore'): a, b = (lo-p)/-SUN, (hi-p)/-SUN
        n, f = np.minimum(a, b).max(), np.maximum(a, b).min()
        if 0 < n < f: t = min(t, n)
    return t
ASIDE = V(-70, 0, 30)        # where the fourth stands at the end
def play(s, boxes):
    ang = keys([(0, 196), (1.1, 188), (1.9, 214), (2.6, 258), (3.2, 296), (3.8, 338), (4.4, 352), (5.0, 318), (5.6, 246), (6.3, 206), (7.0, 232), (7.6, 268), (8.4, 224), (9.2, 326), (10, 344), (11, 350)], 11); dist = keys([(0, 900), (1.1, 600), (2, 470), (2.6, 430), (3.3, 400), (3.9, 360), (4.5, 380), (5.1, 560), (5.7, 780), (6.3, 600), (7, 520), (7.7, 700), (8.5, 620), (9.3, 560), (11, 540)], 11); up = keys([(0, 360), (1.1, 210), (2, 130), (2.6, 90), (3.1, 230), (3.8, 250), (4.5, 230), (5.1, 80), (5.7, 230), (6.3, 230), (7, 110), (7.7, 90), (8.5, 130), (9.3, 90), (11, 70)], 11)
    look = keys([(0, (0, 900, -2600)), (.7, (0, 930, -500)), (1.3, (0, 1000, 700))], 8); went = {n: [feet(0)[0], 0, 1.] for n in ('pink', 'plum')}; follow = keys([(b/20, tuple(feet(b/20)[0]+V(0, 62, 0))) for b in range(20, 241)], 3); rng = np.random.default_rng(8); gulls = [(rng.uniform(-260, 260), rng.uniform(-420, 380), rng.uniform(0, 100), rng.uniform(-1, 1)) for _ in range(9)]
    for r in range(BARS*BAR):
        b = r/BAR; t = r; f, how, u = feet(b); q = ease((b-.75)/.6); C = look(b)*(1-q)+follow(max(1, b))*q; C[1] = max(C[1], 50); a = np.radians(ang(b)); eye = C+V(np.sin(a)*dist(b), up(b), -np.cos(a)*dist(b)); eye[1] = max(eye[1], 38); dark = max(1-ease(b/.45), ease((b-(BARS-.5))/.42)); wind = 1.
        s.row(eye, C+V(0, 8, 0), SUN, WARM, SHADE, HAZE, (3200, 17000), .56, roll=.05*np.sin(t/120)*(b < 8), veil=255*dark, drift=t/900, wind=wind); s.sky('SKY')
        sun = eye+SUN*15000; s.spot('*glow', sun, 7600, None, (255, 214, 140), 170); s.spot('*glow', sun, 2600, None, (255, 236, 190), 255); s.spot('*ball', sun, 620, None, (255, 250, 226), 255)
        for i in range(12): g = i*.61+.3; e = (.13, .22, .32, .18)[i % 4]; w = V(np.sin(g)*np.cos(e), np.sin(e), np.cos(g)*np.cos(e)); s.spot('*cloud', eye+w*17000, 5200+900*(i % 3), 1900+300*(i % 2), tuple(np.array((255, 232, 214))*(1-(k := .5*max(0, w@SUN)))+np.array((255, 214, 170))*k), 215)
        for name, lag in (('pink', 0), ('plum', .2)):
            b = r/BAR-lag; f, how, u = feet(b); m = went[name]; m[1] += np.linalg.norm(f-m[0]); m[0] = f; vel = feet(b+.02)[0]-feet(b-.02)[0]; A = f+V(0, 61, 0)+ASIDE*(lag > 0)*ease((b-8.6)/.4); swim = how == 'w'; end = how == 'e'; run = how == 'r'; m[2] += (sunny(A, boxes)-m[2])*.12; go, light = m[1:]
            if b > 1.0 and not (swim and u > .06 and u < .97):
                p = go/250*1024; fwd = norm(V(vel[0], 0, vel[2])) if np.linalg.norm(vel[[0, 2]]) > .5 else V(0, 0, -1); high = 0; lean = 40; kw = dict(t=t, sun=light, shadow=d_ if (d_ := fall_of_shadow(A, boxes)+190) < 1000 else 0)
                if run: high = abs(fg.sn(p))*14; R = fg.facing(fwd)@rot(46, 0, 20*fg.sn(p)); fg.axolotl(s, A+V(0, high-4, 0), R, name, legs=(200*fg.sn(p), -200*fg.sn(p)), arms=(-210*fg.sn(p), 210*fg.sn(p)), out=(20, 20), **kw)
                elif how == 's': R = fg.facing(norm(vel)*V(1, .9, 1))@rot(-120, 0, 24*np.sin(t/7)); fg.axolotl(s, A+V(0, -20, 0), R, name, legs=(210, 190), arms=(-60, -60), out=(150+30*np.sin(t/6), 150-30*np.sin(t/6)), **kw)
                elif end or b > 8.95: R = fg.facing(V(np.sin(a), 0, -np.cos(a)))@rot(0, 0, 14*np.sin(t/13)); hop = 26*abs(np.sin(t/14)); fg.axolotl(s, A+V(0, hop+8*np.sin(t/40), 0), R, name, legs=(20, -20), out=(210+60*np.sin(t/7), 210-60*np.sin(t/7)), **kw)
                else:
                    flip = 0; dive = b > 6.98 and b < 7.93
                    if 5.02 < b < 6.08: flip = 1024*ease((u-.12)/.62)
                    if 6.08 <= b < 6.72: flip = -1024*ease((u-.1)/.7)
                    R = fg.facing(fwd)@rot((90+430*ease((u-.25)/.6)) if dive else 60-150*u+flip); fg.axolotl(s, A, R, name, legs=(150-240*u, -90+60*u), arms=(330 if dive else 60, 330 if dive else 60), out=(30 if dive else 150, 30 if dive else 150), **kw)
        b = r/BAR
        for t0, p, k, h in PATH:       # dust where it lands, foam where it dives
            q = (b-t0)*2.6
            if 0 < q < 1 and 1.2 < t0 < 7:
                for i in range(7): g = i*.9+t0; s.spot('*foam', V(*p)+V(np.cos(g)*70*q**.6, 14+26*q, np.sin(g)*70*q**.6), 30+46*q, None, (255, 238, 214), 120*(1-q), g)
        for t0, p, n in ((7.92, V(-20, 0, -7760), 46), (8.74, V(66, 0, -8175), 30)):
            q = (b-t0)*1.25
            if 0 < q < 1:
                g = np.random.default_rng(int(t0*9))
                for i in range(n): w, k, h = g.uniform(0, 6.283), g.uniform(.2, 1), g.uniform(.4, 1); s.spot('*drop' if i % 3 else '*foam', p+V(np.cos(w)*230*k*q, h*1250*q*(1-q*1.15), np.sin(w)*230*k*q), (9 if i % 3 else 44)*g.uniform(.7, 1.6)*(1-.4*q), None, (244, 252, 255), 255*min(1, (1-q)*2))
            for i in range(3):
                k = q-i*.18
                if 0 < k < 1.6: s.put('RIPPLE', p+V(0, 7, 0), size=(60+330*k)/64, c=(255, 255, 255), a=230*(1-k/1.6))
        for i, (z, k) in enumerate(((-2980, 0), (-2980, 1), (-3230, 1), (-3480, 1))): at = V(-121 if k == 0 else 241, 984, z); s.put('SHEET', at, k=1, c=((176, 172, 168), (190, 110, 92), (108, 146, 176), (190, 158, 80))[i]); s.shadow('SHEET', at, np.eye(3), 1, 620)
        for i, (x, z, ph, v) in enumerate(gulls):
            w = b-3.18-abs(v)*.10; sit = w < 0
            if sit: at = V(60+x*.9, 786, -3420+z*.4); k, R = 1, fg.facing(V(-np.sin(ph), 0, -np.cos(ph)))     # they rest on the terrace, then away
            else: at = V(60+x*.9+x*2.2*w, 786+460*w+60*np.sin(w*3+ph), -3420+z*.4-(900+300*v)*w); k, R = .5+.5*np.sin(t*.42+ph), fg.facing((-x*.002, .35, 1), roll=.3*v)@np.diag([1, 1, 1.]); R = fg.facing((x*2.2, 460, -900-300*v))@np.diag([-1, 1, -1.])
            if b < 6: s.put('GULL.'[:4+(np.linalg.norm(at-eye) > 700)], at, R, .85, 1-k if not sit else .45); 
            if b < 4 and np.linalg.norm(at-eye) < 1300: (d_ := fall_of_shadow(at, boxes)+60) < 700 and s.shadow('TORSO', at, R, .34, d_)
        for i in range(5): w = t/60; at = V(-500+w*330-i*90*(1 if i % 2 else -1), 1130+40*np.sin(w*2+i)+i*26, -300-i*150-w*120); b < 2 and s.put('GULL.'[:4+(np.linalg.norm(at-eye) > 700)], at, fg.facing((-330, 0, 120)), 1.1, .5+.5*np.sin(t*.22+i*1.7))
        for i in range(7): w = t/80+i*2.1; at = V(np.sin(w)*(420+i*70), 330+i*48+30*np.sin(w*1.7), -7900+np.cos(w)*(420+i*60)); b > 5 and s.put('GULL.'[:4+(np.linalg.norm(at-eye) > 700)], at, fg.facing((-np.cos(w), 0, np.sin(w)), roll=-.35), 1., .5+.5*np.sin(t*.25+i*1.7))
        if b > 4.5:
            bob = lambda k: 5*np.sin(t/22+k); at = V(130, bob(0)-4, -8400); M = rot(10*np.sin(t/31), 150+8*np.sin(t/70), 12*np.sin(t/26)); s.put('BOAT', at, M, 1.25); s.put('SAIL', at+M@V(0, 90, 137), M@rot(0, 0), 1.); wave = 60*np.sin(t/8)
            for who, x, z, k in (('blue', -58, -120, 0), ('gold', 62, 40, 2)): h = abs(np.sin(t/12+k))*20*ease((b-7)/1.); fg.axolotl(s, at+M@V(x, 72, z)+V(0, h, 0), fg.facing(V(np.sin(a), 0, -np.cos(a)) if b > 8.9 else V(-.1, 0, 1)), who, .86, t+k*30, out=(230+wave, 230-wave), sun=1)
        for i, (x, z, v) in enumerate(((-1900, -9400, 26), (1700, -10200, -20), (-3600, -12500, 16), (900, -13500, 18), (3900, -9800, -24))): at = V(x+t*v/60, 6*np.sin(t/25+i)-6, z); M = rot(0, 256 if v > 0 else -256, 14*np.sin(t/30+i)); i > 2 and b < 4.5 or s.put('BOAT_B' if i % 2 else 'BOAT', at, M, 2.2); i > 2 and b < 4.5 or s.put('SAIL_B' if i % 2 else 'SAIL', at+M@V(0, 150, 240), M, 2.2)
        if b > 9.25:
            for i in range(7):
                q = (b-9.25-i*.07)/.5
                if q > 0: e = 1-(1-min(1, q))**3+.12*np.sin(min(1, q)*np.pi); W = s.R.T; s.put('LETTER_%d' % i, C+W@V((i-3)*58+(13 if i > 2 else -13), 262*e-116+5*np.sin(t/16+i), 40), W@rot(0, (1-min(1, q))*500+30*np.sin(t/22+i*.5)), .8, 1, LETTERS[i])
        for x, y, w in WORDS:
            if x <= b < y: s.say(w)
