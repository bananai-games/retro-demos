"""Sunset: a little train over the sea, and a giant that runs after it, because it wants to play."""
from places import *; from cast import *
SUN = norm(V(-.80, .24, -.55)); WARM, COLD, HAZE = (255, 190, 120), (150, 122, 160), (250, 176, 140); BARS = 13; SHADE = (196, 150, 176); GROUND = (240, 150, 110)
WORDS = [(1.4, 3.0, 'CATCH THE TRAIN'), (9.6, 11.4, 'IT ONLY WANTS TO PLAY')]
SKY = [(-90, (120, 90, 120)), (-3, (240, 150, 120)), (0, (255, 178, 124)), (5, (255, 160, 110)), (13, (240, 128, 124)), (26, (170, 108, 160)), (48, (84, 76, 150)), (90, (40, 44, 110))]
HIGH = 620; BEND = lambda z: 520*np.sin(z/3600)+160*np.sin(z/1500); HILL = lambda z: ease((np.sin(z/2100)+.15)*1.4+.4)      # 0: the line crosses a bay on arches; 1: it runs on the slope
AT = keys([(0, 900), (13.5, 900-2750*13.5)], 4)
def line(z): return V(BEND(z), HIGH+16*np.sin(z/1900), z)
def land(x, z): d = x-BEND(z); h = HILL(z); near = 210+1500*(1-h); return -90+(HIGH+76)*ease((d+near+650)/650)*(1 if d < 0 else 1)*(d > -near-650) if d < -near else HIGH-14 if abs(d) < near and h > .97 else (HIGH-14)*h+(-90)*(1-h) if abs(d) < 230 else HIGH-14+(900+500*np.sin(z/1300))*ease((d-230-1200*(1-h))/3000)-(HIGH+60)*(1-ease((d-230)/(1+1300*(1-h))))*(1-h)
def arch(z):
    """A piece of the bridge, 600 long: two pillars' halves and the arch between them."""
    m = Mesh(); L = 600; a = line(z); W = 92; how = Way(SHADED, 'bricks', 'bricks^'); c = (255, 236, 214); n = 8; O = lambda k: V(0, 0, -k*L); at = lambda k, y, s: V(BEND(z-k*L)+s*W, y, z-k*L); top = lambda k: line(z-k*L)[1]-12
    A = np.linspace(0, 1, n+1); under = lambda k: 90 if k in (0, 1) else 0; r = lambda k: HIGH-330+230*np.sqrt(max(0, 1-((k-.5)/.36)**2)) if abs(k-.5) < .3601 else -100
    K = sorted({0, .07, .14, .2, .28, .38, .5, .62, .72, .8, .86, .93, 1})
    for s in (-1, 1):
        for p, q in zip(K, K[1:]):
            P = [at(p, r(p) if abs((p+q)/2-.5) < .36 else -100, s), at(q, r(q) if abs((p+q)/2-.5) < .36 else -100, s), at(q, top(q), s), at(p, top(p), s)]; T = [(k*3, -v[1]/200) for k, v in zip((p, q, q, p), P)]; j = [0, 1, 2, 3] if s > 0 else [1, 0, 3, 2]; m.quad([P[i] for i in j], how, c, [T[i] for i in j])
    I = [k for k in K if .14 <= k <= .86]
    for p, q in zip(I, I[1:]): m.quad([at(p, r(p), -1), at(q, r(q), -1), at(q, r(q), 1), at(p, r(p), 1)], how, (190, 170, 170), [(0, p*3), (0, q*3), (1, q*3), (1, p*3)])
    for k, f in ((.14, 1), (.86, -1)): q = [at(k, -100, 1), at(k, -100, -1), at(k, HIGH-330, -1), at(k, HIGH-330, 1)]; m.quad(q if f < 0 else [q[1], q[0], q[3], q[2]], how, (214, 196, 190), ((0, 2), (1, 2), (1, 0), (0, 0)))
    P = lambda k, s: at(k, 0, s); lo, hi = -100, HIGH-20; H = [V(BEND(z-k*L)+s*W, y, z-k*L) for y, k, s in ((lo, .02, -1), (lo, .02, 1), (lo, .13, 1), (lo, .13, -1), (hi, .02, -1), (hi, .02, 1), (hi, .13, 1), (hi, .13, -1))]; return m, (H, FLAT)
def rails(z, L=600):
    m = Mesh(); K = np.linspace(0, 1, 4); at = lambda k, s, y=0: line(z-k*L)+V(s, y, 0)
    m.grid([[at(k, s, -8) for s in (-98, 98)] for k in K], [[(236, 214, 190)]*2]*4, [[(s*.6, k*3) for s in (0, 1)] for k in K], Way(SHADED, 'stones', 'stones^'))
    for s in (-98, 98): m.grid([[at(k, s-6, -10), at(k, s-6, 22), at(k, s+6, 22), at(k, s+6, -10)][::1] for k in K], [[(250, 230, 210)]*4]*4, [[(u*.2, k*3) for u in range(4)] for k in K], Way(SHADED, 'plaster'))
    o = m; m = Mesh()
    for s in (-34, 34): m.grid([[at(k, s-4, -8), at(k, s-3, 6), at(k, s+3, 6), at(k, s+4, -8)] for k in K], [[(120, 96, 100), (230, 200, 200), (230, 200, 200), (120, 96, 100)]]*4, [[(0, 0)]*4]*4, Way(SHADED))
    for i in range(9): p = line(z-(i+.5)*L/9); m.quad([p+V(-56, -4, 12), p+V(56, -4, 12), p+V(56, -4, -12), p+V(-56, -4, -12)], WOOD, (170, 140, 130), ((0, 0), (0, 2), (.4, 2), (.4, 0)))
    return o, m
def stand(add):
    r = np.random.default_rng(14); far = range(1800, -39600, -600)
    for z in far:
        a, b = rails(z); add(a, reach=13000); add(b, reach=2300); mid_ = z-300
        if HILL(mid_) < .96: m, h = arch(z); add(m, h, 900, reach=13000)
    for z0 in range(2400, -40000, -1500):
        Z = np.linspace(z0, z0-1500, 5); D = [-3000, -1900, -1250, -860, -600, -400, -220, 220, 420, 800, 1400, 2300, 3600, 5600]
        for a, b in ((0, 7), (7, 14)):
            P = [[V(BEND(z)+d, land(BEND(z)+d, z), z) for d in D[a:b]] for z in Z]
            if max(p[1] for q in P for p in q) < -20: continue
            C = [[tuple(np.array((214, 170, 96))*(1-k)+np.array((120, 140, 76))*k) if p[1] > 60 else (246, 214, 170) for p in q for k in (np.clip(.5+.5*np.sin(p[0]/370+p[2]/290)+.0, 0, 1),)] for q in P]; m = Mesh(); m.grid(P, C, [[(p[0]/500, p[2]/500) for p in q] for q in P], Way(SHADED, 'waves')); add(m)
        for i in range(5):
            z, d = z0-r.uniform(0, 1500), r.uniform(330, 1900); x = BEND(z)+d; y = land(x, z)
            if y > 60: m = Mesh(); k = r.uniform(.8, 1.7); m.add(cypress() if i % 3 else lathe([(9, 0), (8, 90), (100, 110), (120, 150), (80, 200), (2, 216)], 8, LEAF, [(120, 84, 70)]*2+[(255, 255, 255)]*4, (4, 1/90)), V(x, y-8, z), k=k); add(m, reach=4000)
        if z0 % 4500 == 900 or z0 % 6000 == 0:
            z = z0-600; x = BEND(z)+640; y = land(x, z)
            if y > 200: m, h = house(x, z-190, z+190, 380, y-120, y+230, 'along', (255, 236, 214), int(-z0) % 97, True, ('-x', '+z')); add(m, h, 800, reach=8000)
    for x0 in (-17000, -8500, 0): m = Mesh(); X, Z = np.linspace(x0, x0+8500, 7), np.linspace(3500, -52000, 25); m.grid([[V(x, 0, z) for x in X] for z in Z], [[(196, 120, 130)]*7]*25, [[(x/620, z/620) for x in X] for z in Z], Way(MOVES | SHADED, 'waves')); add(m, lit=True)
def paint(c): return Way(LIT)
def engine():
    m = Mesh(); L = Way(LIT); red, dark, gold = (226, 60, 56), (60, 50, 60), (255, 196, 80); box(m, (-46, 26, -130), (46, 44, 110), L, dark); m.add(lathe([(1, 0), (40, 0), (42, 6), (42, 150), (1, 152)], 14, L, [gold, gold, red, red, red]), V(0, 84, 16), rot(-256)); [m.add(lathe([(43.5, 0), (43.5, 8)], 14, L, gold), V(0, 84, z), rot(-256)) for z in (-30, -90)]
    box(m, (-50, 44, 14), (50, 104, 112), L, red); [box(m, (x, 104, z), (x+8, 150, z+8), L, red) for x in (-50, 42) for z in (14, 104)]; box(m, (-60, 150, 2), (60, 160, 124), L, gold); m.add(lathe([(13, 0), (12, 40), (22, 62), (19, 64), (9, 60)], 10, L, [dark, dark, gold, dark, dark]), V(0, 122, -100)); m.add(lathe([(16, 0), (15, 14), (2, 26)], 10, L, gold), V(0, 124, -44)); m.add(lathe([(14, 0), (14, 12), (10, 14), (1, 14)], 10, L, [gold, gold, (255, 250, 210), (255, 250, 210)]), V(0, 92, -134), rot(-256)); m.quad([(-46, 6, -140), (46, 6, -140), (46, 40, -130), (-46, 40, -130)][::-1], Way(LIT | TWOSIDED), gold); return m.shine()
def car(c):
    m = Mesh(); L = Way(LIT); box(m, (-48, 26, -92), (48, 36, 92), L, (70, 56, 66)); w = (255, 240, 214)
    for a, b in (((-52, 36, -94), (-44, 84, 94)), ((44, 36, -94), (52, 84, 94)), ((-44, 36, -94), (44, 84, -86)), ((-44, 36, 86), (44, 84, 94))): box(m, a, b, L, c)
    for a, b in (((-54, 84, -96), (-42, 90, 96)), ((42, 84, -96), (54, 90, 96))): box(m, a, b, L, w)
    box(m, (-6, 26, 92), (6, 34, 116), L, (60, 50, 60)); return m.shine()
def solids(S, G):
    for w in ('pink', 'blue', 'gold', 'plum'): fg.friend(S, w)
    fg.hulls(G); cast(S, G, 'kraken', near=('kraken',), large=('kraken',)); arms(S, 330); L = {}; arms(L, 330, kind='lite'); S['ARM_UP'], S['ARM_UP~'] = L['ARM_UP'], L['ARM_UP~']; giant(S); sprites(S); gulls(S); S['SKY'] = dome(SKY, SUN, (255, 226, 150), .9, 9); S['ENGINE'], S['CAR_0'], S['CAR_1'], S['CAR_2'], S['CAR_3'] = engine(), car((60, 150, 200)), car((250, 180, 60)), car((90, 180, 110)), car((150, 100, 200)); S['WHEEL'] = lathe([(1, -4), (15, -4), (17, -4), (17, 4), (15, 4), (1, 4)], 10, Way(LIT), [(200, 80, 60), (200, 80, 60), (90, 76, 84), (90, 76, 84), (200, 80, 60), (200, 80, 60)]); G['ENGINE'], G['CAR'] = block((-50, 24, -130), (50, 150, 112)), block((-52, 24, -94), (52, 88, 94)); S['BALL'] = bubble(14, 9, Way(LIT, 'stripes'))
    m = Mesh(); x = np.linspace(-17000, 17000, 46); q = np.random.default_rng(3); y = 1300*np.clip(np.interp(x, np.linspace(-17000, 17000, 16), q.uniform(.05, 1, 16)), 0, 1)*np.clip((abs(x+9500)-1500)/3500, 0, 1); m.grid([[V(a, -60, -17500) for a in x], [V(a, b, -17500) for a, b in zip(x, y)]], [[(250, 172, 136)]*46, [(196, 116, 136)]*46], [[(0, 0)]*46]*2, Way(NOFOG)); S['ISLES'] = m; m = Mesh(); m.add(boat((236, 110, 90))); m.add(sail(), V(0, 90, 137)); S['SAILS'] = m
def kraken_at(s, at, face, up, w, size=8., tall=6.4, glad=0.):
    """up: how far out of the sea; at: on the water."""
    if up < .02: return
    low = -1000*(1-up); R = fg.facing(face)@rot(20*np.sin(w*1.3), 0, 30*np.sin(w*1.7)); side = R[:, 0]; who(s, 'kraken', at+V(0, 600+low+30*np.sin(w*2.2), 0), R, size, swing(w*3), 5200, 900)
    for i in range(4):
        f = 1 if i & 1 else -1; o = 560+(i >> 1)*330; p = at+side*f*o+V(0, 40+low*(1+.25*(i >> 1)), 0)+R[:, 2]*(-60 if i > 1 else 120); T = np.stack([-side*f if i < 2 or glad else side*f, V(0, 1, 0), np.cross(-side*f if i < 2 or glad else side*f, V(0, 1, 0))], 1); s.put('ARM_UP' if i > 1 or glad else 'ARM_OVER', p, T@rot(0, 60*np.sin(w+i), 0), tall/2.2*(1-.12*(i >> 1)), swing(w*2.6+i*1.5)); q = (w*.9+i*.25) % 1; s.spot('*foam', V(p[0], 20, p[2]), 170+260*q, 80+60*q, (255, 226, 210), 200*(1-q)*min(1, up*3))
def play(s, boxes):
    cam = Eye([(0, -40), (1.2, -30), (2.4, -78), (3.6, -140), (4.6, -196), (5.6, -170), (6.6, -118), (7.6, -58), (8.4, -20), (9.4, -34), (10.4, -14), (11.6, -36), (13, -70)], [(0, 760), (1.2, 560), (2.4, 700), (3.6, 820), (4.6, 660), (5.6, 760), (6.6, 1500), (7.6, 1500), (8.4, 1000), (9.4, 1500), (10.4, 1700), (11.6, 1500), (13, 2200)], [(0, 260), (1.2, 110), (2.4, 190), (3.6, 330), (4.6, 260), (5.6, 200), (6.6, 330), (7.6, 160), (8.4, 150), (9.4, 190), (10.4, 320), (11.6, 260), (13, 620)], 12)
    r = np.random.default_rng(2)
    for t in range(BARS*BAR):
        b = t/BAR; w = t/60; z = AT(b); P = line(z); see = ease((b-5.2)/1.2); GX = keys_g(b); Zg = AT(b)+np.interp(b, [0, 3.2, 5, 6.5, 8, 9.2, 13], [2600, 2300, 1500, 900, 420, 60, 0]); lane = GX-420*HILL(Zg-200); gp = b*4*np.pi/2; hop = abs(np.sin(gp)); A = V(BEND(Zg)+lane, 330+110*hop, Zg); K = (.30*see+.22*ease((b-8.8)/1.)); C = (P+V(0, 90, 160))*(1-K)+(A+V(0, 250, 0))*K; eye = cam(b, C); g = max(60, land(eye[0], eye[2])+110 if HILL(eye[2]) > .02 or eye[0] > BEND(eye[2]) else 60); eye[1] = max(eye[1], g)
        hit = abs(np.cos(gp))**10*np.clip((b-4.5), 0, 1)*(b < 12)*9; eye = eye+V(0, hit*np.sin(t*2.1), 0)
        s.row(eye, C, SUN, WARM, SHADE, HAZE, (4600, 21000), .58, roll=.03*np.sin(b*1.3), veil=stage_of(b, BARS), drift=t/900, wind=1); s.sky('SKY'); s.put('ISLES', eye*V(1, 0, 1))
        sun = eye+SUN*15000; s.spot('*glow', sun, 9000, None, (255, 170, 90), 180); s.spot('*glow', sun, 2800, None, (255, 220, 160), 255); s.spot('*ball', sun, 900, None, (255, 236, 190), 255)
        for i in range(12): h = i*.61+.3; e = (.10, .19, .30, .15)[i % 4]; d = V(np.sin(h)*np.cos(e), np.sin(e), np.cos(h)*np.cos(e)); s.spot('*cloud', eye+d*17000, 5600+900*(i % 3), 1500+300*(i % 2), tuple(np.array((255, 170, 150))*(1-(k := max(0, d@SUN)))+np.array((255, 220, 150))*k), 215)
        for i in range(9): q = 700+i*1500; s.spot('*glow', V(eye[0]+SUN[0]/abs(SUN[2])*q, 4, eye[2]-q), 90+q*.10, 30+q*.012, (255, 190, 110), 120+60*np.sin(w*3+i*2))
        spin = z*1024/(2*np.pi*17); place = lambda k: (line(z+k), fg.facing(-norm(line(z+k-60)-line(z+k+60)))); rock = lambda i: V(0, 2.5*abs(np.sin(w*9+i)), 0); toot = b % 1
        p, M = place(0); s.put('ENGINE', p+rock(0), M); s.shadow('ENGINE', p, M, 1, 900); W = lambda p, M, zs, k: [s.put('WHEEL', p+M@V(x, 17, q), M@rot(0, 0, 256)@rot(0, spin, 0), k) for x in (-37, 37) if x < 0 or np.linalg.norm(p-eye) < 420 for q in zs]; W(p, M, (-96, -40, 40), 1.)
        for i, (who, c) in enumerate((('pink', 0), ('blue', 1), ('gold', 2), ('plum', 3))):
            p, M = place(232+i*212); s.put(f'CAR_{c}', p+rock(i+1), M); s.shadow('CAR', p, M, 1, 700); W(p, M, (-58, 58), .9); to = A+V(0, 260, 0)-p; back = b > 3.8; f = norm(to*V(1, .25, 1)) if back else V(0, 0, -1); wave = 60*np.sin(w*8+i); glad = b > 8.6; fear = 3*np.sin(w*31+i) if back and not glad else 0
            fg.axolotl(s, p+M@V(0, 98+(22*abs(np.sin(w*7+i)) if glad else 0), 0)+V(fear, 0, 0)+rock(i+1), fg.facing(f), who, 1 if i == 0 else .92, t+i*9, legs=(40, 40), out=(330+wave, 330-wave) if back else (60, 60), arms=(0, 0), sun=1, shadow=600 if i == 0 else 0, far_at=430)
        for i in range(12):
            a = (w*1.3+i/12) % 1; k = a/1.3; zz = AT(b-k*60/112)-100; q = line(zz)+V(30*np.sin(i*7)*a, 196+330*a**.8, 0); s.spot('*foam', q, 26+190*a, None, (255, 226, 214), 190*(1-a)**1.2, i)
        if .75 < b < 3: up = ease((b-.85)/.55)*(1-ease((b-2.45)/.4)); zk = z+np.interp(b, [.8, 1.6, 2.6], [1300, 950, 800]); kraken_at(s, V(BEND(zk)+650, 0, zk), norm(V(-.8, 0, -.7)), up, w, 6, 6.4)
        if 10.2 < b < 12.7: up = ease((b-10.35)/.5)*(1-ease((b-12.2)/.45)); zk = z+900; kraken_at(s, V(BEND(zk)+720, 0, zk), norm(V(-.5, 0, -.9)), up, w, 5.4, 6, 1)
        if b > 2.6:
            D = norm(line(Zg-200)-line(Zg+200)); smile = ease((b-9.0)/.6); beat = np.sin(gp); play_ = ease((b-9.2)/.5); turn = -110*play_; R = fg.facing(D)@rot(40*(1-play_), turn, 22*beat); arms = (-210*beat*(1-play_), 210*beat*(1-play_)); up = 110+play_*(280+60*np.sin(gp*2))
            giant_at(s, A, R, 6.6, t*.35, awake=1, smile=smile, glow=(120, 255, 220) if smile < .5 else (255, 230, 120), legs=(210*beat, -210*beat), arms=arms, out=(up, up), flutter=.5, sun=1, shadow=700 if b > 5 else 0)
            for i in range(16):       # the sea leaps where it steps
                q = ((gp/np.pi+i*.0) % 1); k = i*.785; s.spot('*foam' if i % 2 else '*drop', V(A[0]+(150 if int(gp/np.pi) % 2 else -150)+np.cos(k)*300*q, 620*q*(1-q)*(1+i % 3*.5), Zg+np.sin(k)*300*q), 110 if i % 2 else 26, None, (255, 226, 210), 220*(1-q))
            if play_ > 0:       # it throws them a ball, and they throw it back
                q = (b-9.2)*1.; u = q % 1; f0, f1 = A+V(150, 560, -120), P+V(0, 230, 330); a, c = (f0, f1) if int(q) % 2 == 0 else (f1, f0); s.put('BALL', a*(1-u)+c*u+V(0, 4*230*u*(1-u), 0), rot(t*14, t*5), 62, 1, (255, 255, 255))
        for i in range(9): v = w*420; q = V(BEND(z)-500-130*i*(i % 2)-60*i, 760+60*np.sin(w+i)+34*i, z-500+170*i*(1 if i % 2 else -1)); fly(s, q, fg.facing((.1, 0, 1.)), 1.1, .5+.5*np.sin(t*.25+i*1.7))
        for i in range(4): q = V(-3000-i*1700, 5*np.sin(w+i)-6, -4000-i*8200); s.put('SAILS', q, rot(0, 200+i*90), 3)
        for x, y, q in WORDS:
            if x <= b < y: s.say(q)
keys_g = keys([(0, -1500), (4, -1400), (6, -900), (8, -760), (9.2, -640), (11, -620), (13.5, -700)], 10)
