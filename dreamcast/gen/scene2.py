"""The market in the morning: a cart without brakes, down the street, to the melons."""
from places import *; from cast import *
SUN = norm(V(.50, .62, -.42)); WARM, COLD, HAZE = (255, 236, 196), (150, 160, 190), (206, 226, 240); BARS = 13; SHADE = (196, 200, 220)
WORDS = [(1.6, 3.2, 'THE MARKET'), (4.4, 6.2, 'NO BRAKES')]
SKY = [(-90, (90, 150, 200)), (-3, (214, 232, 240)), (0, (226, 238, 242)), (6, (190, 220, 242)), (20, (120, 180, 236)), (50, (56, 124, 214)), (90, (36, 92, 190))]
mid = lambda z: 330*np.sin(z/2300)*np.clip(-z/1500, 0, 1)
low = lambda z: float(np.interp(z, [-24000, -18600, -18500, -12050, -11750, 400, 3000], [-60, -60, 110, 800, 1450, 3270, 3500]))
WALLS = [(255, 240, 214), (250, 212, 160), (238, 160, 130), (255, 224, 180), (196, 220, 226), (250, 196, 150), (255, 250, 240), (226, 206, 236)]
FRUIT = [(255, 160, 40), (236, 60, 50), (120, 190, 60), (255, 220, 70), (150, 70, 140), (255, 120, 90)]
STALLS = [(z, f) for i, z in enumerate(range(-900, -17200, -520)) for f in ((-1, 1) if i % 3 else (1 if i % 2 else -1,)) if not -12700 < z < -11300]
GOES = keys([(0, 60), (.7, 40), (1.2, -160), (2, -1150), (4, -4400), (6, -7900), (8, -11650), (9.9, -15300), (11.2, -17500), (11.55, -17900), (14, -17900)], 6)
def cart_at(b):
    z = GOES(b); x = mid(z)+70*np.sin(b*3.1)*np.clip((b-1.5), 0, 1)*np.clip((11-b)*2, 0, 1); y = low(z)
    if 7.98 < b < 9.9: u = (b-7.98)/1.92; a, c = low(GOES(7.98)), low(GOES(9.9)); y = max(y, a*(1-u)+c*u+4*430*u*(1-u))
    return V(x, y, z)
def stall(z, f, k, r):
    """An awning on four poles, a counter, heaps of fruit in crates."""
    m = Mesh(); x, y = mid(z)+f*262, low(z); d = 120; c = FRUIT[k % 6]; tint = [(255, 255, 255), (255, 236, 190), (214, 236, 255)][k % 3]
    for a in (-d, d):
        for b, h in ((-62, 176), (62, 214)): box(m, (x+f*b-4, y-30, z+a-4), (x+f*b+4, y+h, z+a+4), WOOD)
    P = lambda s, h, a: V(x+f*s, y+h, z+a*(d+16)); q = [P(-84, 168, -1), P(-84, 168, 1), P(74, 222, 1), P(74, 222, -1)]; n = 3; C = tint
    m.quad(q if f > 0 else [q[1], q[0], q[3], q[2]], STRIPE, C, ((0, 1), (2, 1), (2, 0), (0, 0))); q = [P(-84, 142, -1), P(-84, 142, 1), P(-84, 168, 1), P(-84, 168, -1)]; m.quad(q if f > 0 else [q[1], q[0], q[3], q[2]], STRIPE, C, ((0, .3), (2, .3), (2, 0), (0, 0)))
    box(m, (x-46, y-30, z-d+8), (x+46, y+58, z+d-8), WOOD, (236, 214, 190))
    for i, a in enumerate((-74, 0, 74)): m.add(heap(40, 46, FRUIT[(k+i*2) % 6]), V(x, y+58, z+a))
    return m, block((x-80, y+150, z-d-16), (x+80, y+206, z+d+16))
def flags(z, r):
    m = Mesh(); y = low(z)+400; n = 13; x0, x1 = mid(z)-330, mid(z)+330; p = lambda u: V(x0+(x1-x0)*u, y-90*4*u*(1-u), z+10*np.sin(u*9)); how = Way(SHADED | TWOSIDED, 'cloth')
    for i in range(n): a, b = p(i/n+.012), p((i+1)/n-.012); c = LETTERS[(i+int(z)) % 7]; j = [m.point(q, c, t, V(0, .3, .95)) for q, t in ((a, (0, 0)), ((a+b)/2+V(0, -52, 14), (.5, 1)), (b, (1, 0)))]; m.face(*j, how)
    return m
def stand(add):
    r = np.random.default_rng(4); Z = np.arange(1400, -18601, -400.)
    for i in range(0, len(Z)-1, 2):
        z = Z[i:i+3]; m = Mesh(); X = np.linspace(-1, 1, 5); m.grid([[V(mid(q)+x*360, low(q), q) for x in X] for q in z], [[(255, 248, 236)]*5]*len(z), [[(x*360/330, q/330) for x in X] for q in z], PAVE); add(m)
    for f in (-1, 1):
        z = 1200.; n = 0
        while z > -18000:
            d = r.uniform(430, 640); z0 = z-d; c = (z+z0)/2; gap = z0 < -11600 and z > -12100
            w = r.uniform(380, 470); x = mid(c)+f*(345+w/2+abs(mid(z)-mid(z0))/2); top = low(c)+r.uniform(330, 560); kind = r.choice(['along', 'across', 'flat'], p=[.4, .3, .3]); m, h = house(x, z0, z, w, low(z0)-60, top, kind, WALLS[r.integers(8)], 300+n+90*(f > 0), True, ('+z', '-z', '-x' if f > 0 else '+x')); add(m, h, 900)
            if n % 2 == 0: w2 = 520; m, h = house(x+f*(w/2+w2/2+150), z0-80, z+120, w2, low(z0)-200, top+r.uniform(-60, 160), 'along' if n % 4 else 'across', WALLS[r.integers(8)], 500+n, False, ('+z',)); add(m, h, 0)
            z = z0-r.uniform(20, 70); n += 1
    for i, (z, f) in enumerate(STALLS): m, h = stall(z, f, i, r); add(m, h, 420, reach=4600)
    for z in range(-1300, -17500, -980): -12600 < z < -11000 or add(flags(z, r), reach=5000)
    t, h = tower(-1150, -13600, low(-13600)-200, 1150); add(t, h, 1500); t, h = tower(1500, -7000, low(-7000)-200, 1100); add(t, h, 1500)
    m = Mesh(); P = [[V(x, -40-40*(abs(x) > 9000), z) for x in np.linspace(-17000, 17000, 15)] for z in (-18500, -19500, -21500, -25000, -31000, -38000)]; C = [[np.array((40, 140, 170))*(1-k)+np.array((170, 210, 230))*k]*15 for k in (0, .1, .3, .6, .9, 1)]; m.grid(P, C, [[(p[0]/520, p[2]/520) for p in q] for q in P], Way(MOVES | SHADED, 'waves')); add(m, lit=True)
    m = Mesh(); X = np.linspace(-14000, 14000, 24)
    for f in (-1, 1): Q = [[V(f*x, low(z)-120+max(0, x-1500)*.22*(.7+.3*np.sin(z/900+x/700)), z) for x in (1000, 1700, 2800, 4600, 8000)][::f] for z in np.linspace(3000, -18500, 14)]; m.grid(Q, [[tuple(np.array((150, 170, 90))*(1-k)+np.array((206, 190, 116))*k) for k in (.5+.5*np.sin(p[0]/600+p[2]/500) for p in q)] for q in Q], [[(p[0]/900, p[2]/900) for p in q] for q in Q], Way(0, 'waves'))
    add(m); m = Mesh()       # where the ride ends: a mound of melons
    m.add(heap(210, 190, (130, 200, 80)), V(mid(-18150), low(-18150)-4, -18150)); m.add(heap(120, 100, (255, 170, 50)), V(mid(-18150)+250, low(-18100)-4, -18060)); m.add(heap(110, 90, (240, 70, 60)), V(mid(-18150)-250, low(-18100)-4, -18100)); add(m)
def wagon():
    m = Mesh(); how = Way(LIT, 'planks'); c = (255, 220, 180)
    for a, b in (((-52, 26, -86), (52, 34, 86)), ((-58, 26, -90), (-50, 72, 90)), ((50, 26, -90), (58, 72, 90)), ((-58, 26, -92), (58, 66, -84)), ((-58, 26, 84), (58, 82, 92)), ((-46, 30, 88), (-38, 40, 190)), ((38, 30, 88), (46, 40, 190)), ((-46, 30, 182), (46, 40, 190))): box(m, a, b, how, c, 1/60)
    return m.shine()
def wheel():
    m = Mesh(); how = Way(LIT, 'planks'); m.add(lathe([(26, -4), (30, -4), (30, 4), (26, 4), (26, -4)], 14, how, (190, 90, 60), (4, 1/40)), R=rot(0, 0, 256))
    for i in range(3): m.add((lambda q: (box(q, (-3, -27, -4), (3, 27, 4), how, (255, 210, 150), 1/30), q)[1])(Mesh()), R=rot(i*341/2))
    return m.shine()
def solids(S, G):
    for w in ('pink', 'blue', 'gold', 'plum'): fg.friend(S, w)
    fg.hulls(G); cast(S, G, 'kingcrab', 'crab', 'hermit', 'urchin', 'octopus', large=('kingcrab',)); G['CART'] = block((-58, 24, -92), (58, 74, 92)); S['SKY'] = dome(SKY, SUN, (255, 250, 226), .7); S['CART'], S['WHEEL'] = wagon(), wheel(); S['BALL'] = bubble(9, 6, Way(LIT)); S['MELON'] = bubble(10, 6, Way(LIT, 'stripes')); sprites(S); gulls(S); G['BALL'] = ball_hull(V(0, 0, 0), V(1, 1, 1), 6, 4)
BEHIND = keys([(2.4, 1.3), (3.4, .52), (4.4, .33), (5.2, .30), (6.2, .4), (8, .33), (9.9, .5), (10.6, 1.2), (13.5, 2)], 5)
def chase(s, b, t):
    """The giant crab, that comes out of its alley and wants the melons too; and the small ones, who get out of the way."""
    P = cart_at(b); q = cart_at(b-BEHIND(b)); beat = t*.42; R = fg.facing(V(.25*np.sin(beat/2), 0, -1))@rot(0, 0, 40*np.sin(beat))
    if b > 11: beat = t*.2; u = np.clip((b-11.95)/.35, 0, 1); q = V(mid(-18150)-300, low(-18150)+80+1100*(1-u)**2, -18260); R = fg.facing(V(.25, .08, 1))@rot(0, 0, 40*np.sin(beat))
    if 2.45 < b < 10.4 or b > 11.95: who(s, 'kingcrab', q+V(0, 60*2.1+22*abs(np.sin(beat)), 0), R, 2.1, swing(beat), shadow=700)
    for i in range(26):
        z = -500-i*640; f = 1 if i % 2 else -1; near = P[2]-z
        if -900 < near < 1700 and not -12700 < z < -11300: go = ease((560-near)/520); x = mid(z)+f*(70+118*go); n = ('crab', 'hermit', 'urchin', 'crab', 'octopus')[i % 5]; who(s, n, V(x, low(z)+60*.8+(20 if 0 < go < 1 else 5)*abs(np.sin(t*.4+i)), z), fg.facing(V(-f*.5*(go < 1), 0, 1.)), .8, swing(t*.35+i), far_at=230, shadow=260 if abs(near) < 900 else 0)
def play(s, boxes):
    cam = Eye([(0, 150), (1, 168), (2, 186), (3, 164), (3.6, 60), (4.4, 24), (5.2, -30), (5.8, -120), (6.4, -176), (7.6, -190), (8.2, -238), (9, -290), (9.8, -200), (10.6, -178), (11.4, -172), (12, -190), (13, -204)], [(0, 620), (1, 520), (2, 420), (3.6, 520), (4.4, 640), (5.2, 620), (5.8, 480), (7.6, 430), (8.4, 700), (9.2, 900), (10, 480), (11.4, 600), (12, 640), (13, 560)], [(0, 300), (1, 210), (2, 170), (3.6, 130), (4.4, 190), (4.9, 270), (5.4, 380), (5.9, 330), (6.5, 170), (7.6, 130), (8.4, 60), (9.2, 240), (10, 200), (11.4, 200), (12, 110), (13, 70)], 9)
    r = np.random.default_rng(6); loose = [(1.3+i*.27, r.uniform(-1, 1), r.uniform(.6, 1), i, r.uniform(10, 17)) for i in range(38)]; light = 1; last = cart_at(0); spin = 0; look = keys([(q/20, tuple(cart_at(q/20)+V(0, 96, 0))) for q in range(0, 281)], 4); T0 = 11.55
    burst = [(r.uniform(0, 6.283), r.uniform(.25, 1), r.uniform(.5, 1), r.uniform(12, 24), i) for i in range(44)]
    for t in range(BARS*BAR):
        b = t/BAR; P = cart_at(b); D = cart_at(b+.03)-cart_at(b-.03); D = D if np.linalg.norm(D) > 2 else V(0, -.15, -1); spin += np.linalg.norm(P-last)/30/(2*np.pi)*1024; last = P; air = 7.98 < b < 9.9; C = look(b); e_ = ease((b-T0+.1)/.5); C = C*(1-e_)+V(mid(-18150), low(-18150)+250, -18150)*e_; C = C+V(0, 110, 0)*ease((b-3.4)/.6)*(1-ease((b-5.2)/.6)); eye = cam(b, C); g = low(eye[2])+70; eye[1] = max(eye[1], g); half = 150
        if not 8 < b < 9.8 and b < T0+.3: eye[0] = np.clip(eye[0], mid(eye[2])-half, mid(eye[2])+half)
        shake = 0 if air or b < 1.2 or b > T0 else 1; hit = np.exp(-max(0, b-T0)*7)*(b > T0)+np.exp(-max(0, b-9.9)*9)*(b > 9.9); eye = eye+V(0, 16*hit*np.sin(t*2.1), 0)
        s.row(eye, C+norm(D)*V(1, .4, 1)*60*(b < 11.3), SUN, WARM, SHADE, HAZE, (4200, 19000), .56, roll=.05*np.sin(b*3.1)*shake, veil=stage_of(b, BARS), drift=t/900, wind=1); s.sky('SKY'); s.spot('*glow', eye+SUN*15000, 5200, None, (255, 244, 214), 200)
        for i in range(10): h = i*.7+.2; e = (.16, .3, .22, .4)[i % 4]; w = V(np.sin(h)*np.cos(e), np.sin(e), np.cos(h)*np.cos(e)); s.spot('*cloud', eye+w*17000, 5000+900*(i % 3), 1900+300*(i % 2), (255, 255, 255), 225)
        light += (sunny(P+V(0, 90, 0), boxes, SUN)-light)*.2; f = norm(D); M = fg.facing(-f)@rot(0, 0, 10*np.sin(t*.9)*shake); M = fg.facing(-f, roll=.035*np.sin(t*.8)*shake); up = V(0, 5*abs(np.sin(t*.55))*shake, 0); base = P+up; d = fall(base+V(0, 60, 0), boxes, SUN, lambda p: low(p[2]))+170; d = d if d < 1000 else 0
        s.put('CART', base, M, 1, light); d and s.shadow('CART', base, M, 1, d)
        for x in (-66, 66):
            for z in (-58, 58): s.put('WHEEL', base+M@V(x, 30, z), M@rot(-spin), 1, light)
        q = b-T0; thrill = 40*np.sin(t*.5)
        if q < 0: A, R = base+M@V(0, 104+(26 if air else 0)*np.sin(np.pi*np.clip((b-7.98)/1.92, 0, 1)), -38), M@rot(0, 512, 0)@rot(-26 if b < 1.2 else 24*np.sin(t*.11)); kw = dict(legs=(190, 190), arms=(-60, -60), out=(330+thrill, 330-thrill) if b > 1.4 else (60, 60))
        else:       # out of the cart, into the melons, and up on top
            u = min(1, q/.55); top = V(mid(-18150), low(-18150)+250, -18150); A = (base+V(0, 104, 0))*(1-u)+top*u+V(0, 4*300*u*(1-u), 0); R = fg.facing(V(np.sin(np.radians(cam.a(b))), 0, -np.cos(np.radians(cam.a(b)))))@rot(1024*u*(u < 1)); kw = dict(legs=(120, 120) if u == 1 else (0, 0), out=(260+60*np.sin(t/6), 260-60*np.sin(t/6)) if u == 1 else (330, 330)); A = A-V(0, 6*(u == 1)*(1+np.sin(t/9)), 0)
            if u == 1: s.put('MELON', A+R@V(0, 74, 0), R@rot(0, 0, 30*np.sin(t/14)), 34, 1, (150, 214, 90))
        fg.axolotl(s, A, R, t=t, sun=light, shadow=d and d+40, **kw); chase(s, b, t)
        if q < 0: A = A+M@V(0, 6*np.sin(t*.4), 84); kw = dict(kw, out=(330-thrill, 330+thrill) if b > 1.4 else (60, 60))
        else: u = min(1, q/.62); A = (base+M@V(0, 104, 46))*(1-u)+V(mid(-18150)+250, low(-18100)+150, -18060)*u+V(0, 4*360*u*(1-u)-6*(u == 1)*(1+np.sin(t/8)), 0); R = fg.facing(V(np.sin(np.radians(cam.a(b))), 0, -np.cos(np.radians(cam.a(b)))))@rot(-1024*u*(u < 1))
        fg.axolotl(s, A, R, 'plum', .95, t+30, sun=light, **kw)
        for i, (z, f_) in enumerate(STALLS[::2]):       # who sells: they jump as it goes by
            if abs(z-P[2]) < 1900 and (z-eye[2])*0 == 0: near = np.exp(-((P[2]-z+80)/330)**2); at = V(mid(z)+f_*196, low(z)+62+130*near, z+165); fg.axolotl(s, at, fg.facing(V(-f_*1., 0, .5)), 'blue' if i % 2 else 'gold', .95, t+i*9, out=(60+260*near, 60+260*near), legs=(60*near, -60*near), sun=.7, far_at=300)
        for t0, x, k, i, size in loose:         # fruit that follows it down
            q = b-t0
            if q > 0 and b < T0+.8: z = GOES(t0)-60-(GOES(t0)-GOES(b))*(.62+.33*k)*min(1, q+.35); y = low(z)+size+abs(np.sin(q*7*k+i))*95*k; at = V(mid(z)+x*200, y, z); near = np.linalg.norm(at-eye) < 2600; near and s.put('BALL', at, rot(t*22, i*90), size, .8, FRUIT[i % 6]); near and i % 3 == 0 and s.shadow('BALL', at, np.eye(3), size, y-low(z)+90)
        if b > T0:
            q = (b-T0)*1.867
            for a, k, h, size, i in burst:
                y = 90+1150*h*q-1500*q*q; at = V(P[0]+np.cos(a)*620*k*q, low(-18000)+y, P[2]-150+np.sin(a)*520*k*q)
                if y > -10: s.put('BALL' if i % 4 else 'MELON', at, rot(q*1500*k, i*70), size, 1, FRUIT[i % 6] if i % 4 else (150, 214, 90))
            for i in range(9): q2 = (b-T0)*2; q2 < 1 and s.spot('*foam', P+V(np.cos(i*.7)*190*q2**.5, 40+90*q2, -90+np.sin(i*.7)*190*q2**.5), 70+120*q2, None, (255, 240, 210), 170*(1-q2))
        if shake or 9.9 < b < 10.4:
            for i in range(6): a = (t+i*5) % 30/30; at = cart_at(b-a*.25)+V((70 if i % 2 else -70), 14+40*a, 60); s.spot('*foam', at, 22+60*a, None, (250, 232, 200), 90*(1-a))
        for i in range(8): w = t/60; v = max(0, b-1.9); at = V(-260+i*75+60*np.sin(i*3), low(-2200)+330+max(0, v)*(520+40*i), -2300-i*60-v*500); 1.2 < b < 4.2 and fly(s, at, fg.facing((np.sin(i), .4, -1.)), 1, .5+.5*np.sin(t*.4+i*1.7))
        for i in range(6): w = t/80+i*2.1; at = V(np.sin(w)*(620+i*70), 1500+i*48, -14500+np.cos(w)*(820+i*60)); b > 7 and fly(s, at, fg.facing((np.cos(w), 0, -np.sin(w)), roll=.35), 1.1, .5+.5*np.sin(t*.25+i*1.7))
        for x, y, w in WORDS:
            if x <= b < y: s.say(w)
