"""Dawn: a meadow above the sea, wind in the grass, petals, and everybody dances."""
from world import *
BARS = 15; WORDS = [(1.0, 2.8, 'MORNING'), (4.4, 6.2, 'EVERY BLADE IS REAL'), (12.4, 13.6, 'MADE WITH CLAUDE')]
WAVES = [wave(16, 1500, 0, 0, .7), wave(9, 720, 30, 1.3, .7), wave(5, 360, -24, 4, .7)]
SUN = norm(V(-.42, .55, .62)); SEEN = norm(V(-.20, .13, -1)); WARM, COLD, HAZE = (236, 190, 140), (116, 110, 146), (255, 206, 168); SKY = [(-90, (190, 140, 130)), (0, (255, 214, 168)), (5, (255, 194, 156)), (14, (240, 160, 164)), (30, (160, 136, 200)), (60, (86, 106, 190)), (90, (56, 78, 164))]
bumps = old.noise(64, 601, 1.9); LEVEL = -420
def high(x, z): u, v = (x/3800*64) % 64, (z/3800*64) % 64; i, j = int(u), int(v); f, g = u-i, v-j; q = lambda a, b: bumps[b % 64, a % 64]; n = (q(i, j)*(1-f)+q(i+1, j)*f)*(1-g)+(q(i, j+1)*(1-f)+q(i+1, j+1)*f)*g; edge = np.clip((-z-900+120*np.sin(x*.004))/420, 0, 1); near = np.clip((np.hypot(x, z)-420)/600, 0, 1); return 46*n*near-560*edge**2-30*np.clip((-z-300)/600, 0, 1)
def blades(n, wide, tall, r, size):
    m, o = Mesh(), Mesh(); W = Way(LIT, 'blade')
    for _ in range(n):
        x, z = r.uniform(-size/2, size/2, 2); a = r.uniform(0, 3.14); d = V(np.cos(a), 0, np.sin(a))*wide*r.uniform(.7, 1.2); h = tall*r.uniform(.6, 1.25); b = V(r.normal()*.25, 0, r.normal()*.25)*h; N = norm(V(r.normal()*.3, 1, .5+r.normal()*.3)); c = mix((255, 255, 255), (235, 255, 190), r.random())
        for q, lean in ((m, V(-.16, 0, .05)), (o, V(.62, -.14, .12))): p = V(x, -4, z); I = [q.point(p-d, c, (.1, .97), N), q.point(p+d, c, (.9, .97), N), q.point(p+b+V(0, h, 0)+lean*h, c, (.5, .03), N)]; q.face(*I, W)
    return m, o
def solids(S):
    r = np.random.default_rng(61); S['DAWN'] = dome(bright(SKY), SEEN, (510, 492, 412), .9, 14)
    for k in range(3): S[f'GRASS{k}'], S[f'GRASS{k}~'] = blades(230, 4.6, 46, r, 270)
    for k in range(2): S[f'GRASS{k}.'], S[f'GRASS{k}.~'] = blades(84, 9.5, 54, r, 270)
    i = 0
    for x in range(-3200, 3200, 800):
        for z in range(-1600, 2400, 800): c, m = ground(high, x, x+800, z, z+800, 12 if abs(x+400) < 1300 else 8, Way(LIT, 'grass'), lambda x, z: mix((255, 250, 230), (150, 120, 100), np.clip((-z-960)/200, 0, 1)), 1/300); S[f'LAWN{i}'] = m; i += 1
    for k, c in enumerate(((255, 120, 170), (255, 214, 90), (250, 250, 255), (170, 130, 255))):
        m = Mesh(); q = np.random.default_rng(70+k)
        for _ in range(9):
            p = V(q.uniform(-120, 120), q.uniform(34, 54), q.uniform(-120, 120))
            for j in range(5): a = j*1.2566+q.uniform(0, 1)*.2; u = V(np.cos(a), .35, np.sin(a)); v = V(-np.sin(a), 0, np.cos(a)); m.quad([p-v*2, p+u*7-v*5, p+u*13, p+u*7+v*5], Way(LIT), c); m.n[-4:] = [norm(V(u[0]*.3, 1, u[2]*.3+.4))]*4
            m.quad([p+V(-3.6, 5, 3.6), p+V(3.6, 5, 3.6), p+V(3.6, 5, -3.6), p+V(-3.6, 5, -3.6)], Way(LIT), (255, 190, 50)); m.n[-4:] = [V(0, 1, 0)]*4
        S[f'FLOWERS{k}'] = m
def play(s, first=0, last=1 << 30):
    r = np.random.default_rng(62); land = [(f'LAWN{i}', V(x+400, 0, z+400)) for i, (x, z) in enumerate((x, z) for x in range(-3200, 3200, 800) for z in range(-1600, 2400, 800))]; tufts = [(V(x+r.uniform(-20, 20), 0, z+r.uniform(-20, 20)), r.integers(6), r.integers(4), r.uniform(0, 6.28), r.random()) for x in range(-2200, 2201, 235) for z in range(-1180, 1900, 235)]; tufts = [(V(p[0], high(p[0], p[2]), p[2]), *q) for p, *q in tufts if p[2] > -1050]
    ang = keys([(0, 158), (1.6, 166), (3, 176), (4.4, 196), (5.8, 214), (7.2, 190), (8.6, 160), (10, 140), (11.4, 172), (12.4, 180), (15, 180)], 14); dist = keys([(0, 1500), (1.6, 900), (3, 560), (4.4, 620), (5.8, 840), (7.2, 1000), (8.6, 900), (10, 860), (11.4, 1150), (12.4, 1240), (15, 1420)], 14); up = keys([(0, 46), (1.6, 60), (3, 90), (4.4, 70), (5.8, 150), (7.2, 250), (8.6, 120), (10, 110), (11.4, 190), (12.4, 200), (15, 290)], 14); aim = keys([(0, 210), (2, 110), (4, 80), (7, 100), (9, 130), (11, 200), (12.4, 250), (15, 300)], 14)
    ring = [(n, V(np.sin(a)*(430+40*(i % 2)), 0, -120-np.cos(a)*250+60*(i % 2)), i) for i, n in enumerate(ENEMIES) for a in [np.radians(-96+i*24)]]
    for t in range(BARS*BAR):
        if not first <= t < last: continue
        b, w = t/BAR, t/60; beat = b*4*np.pi/2; dance = ease((b-3.2)/.5); C = V(0, high(0, 0), 0); a = np.radians(ang(b)); eye = C+V(np.sin(a)*dist(b), up(b), -np.cos(a)*dist(b)); eye[1] = max(eye[1], high(eye[0], eye[2])+44); see = C+V(0, aim(b), 0)
        s.row(eye, see, SUN, mix((230, 150, 130), WARM, ease(b/4)), COLD, HAZE, (2600, 15000), .6, roll=.02*np.sin(w*.6), veil=max(255*(1-ease(b/.9)), 255*ease((b-14.2)/.7)), over=(255, 236, 214) if b < 7 else (0, 0, 0), drift=w*.01)
        s.sky('DAWN'); sun = norm(SEEN+V(0, .05*ease(b/9)-.09*(1-ease(b/5)), 0)); at = eye+sun*15000; s.put('SUN.', at, s.R.T, 80, 1, (255, 190, 120), 170); s.put('SUN', at, s.R.T, 20, 1, (255, 250, 226), 255)
        for i in range(7): x = -9000+i*3000+w*30; s.spot('*puff', eye*V(1, 0, 1)+V(x, 2100+(i*577 % 900), -12500), 2100, 900, (255, 216, 206), 190, 0)
        for n, c in land: s.put(n, c)
        for p, k, f, ph, q in tufts:          # the wind goes over the meadow in waves
            z = np.linalg.norm((p-eye)*V(1, 0, 1))
            if z > 1900 or z < 40: continue
            blow = .42+.36*np.sin(w*2.1-p[0]*.0042+p[2]*.002)+.16*np.sin(w*5.3+ph); flat_ = 0 if np.hypot(p[0], p[2]+60) > 260 else .45; m = rot(0, 256*(k % 4))*V(1, 1-flat_, 1); s.put(f'GRASS{k % 3}' if z < 600 else f'GRASS{k % 2}.', p, rot(0, 0, 0)*V(1, 1, 1) if not flat_ else np.diag([1, .55, 1]), 1, np.clip(blow, 0, 1)); q < .4 and not flat_ and s.put(f'FLOWERS{f}', p+V(6*blow, 0, 0), rot(0, ph*160))
        for i, n in enumerate(FRIENDS):
            x = (-150, -50, 50, 150)[i]; p = V(x, 0, 60-40*(i in (1, 2))); p[1] = high(p[0], p[2]); face_ = flat(eye-p); turn = 1024*ease((b*1.0 % 4)-3)*(b > 5)
            if b < 3.0-i*.12:                # they land softly, and look at the sea
                h = 520*max(0, 1-(b-.2)/(1.7+i*.2))**1.5; P = p+V(0, h, 0); q = b-.2-(1.7+i*.2)
                if q < 0: floats(s, n, P+V(0, 66, 0), flat(V(np.sin(w*.4+i), 0, 1)), w, i); s.bubble(P+V(0, 66, 0), 116, w+i, 'GREAT')
                else: cheers(s, n, p, flat(V(.3*np.sin(w+i), 0, -1)), w, i, joy=.12, blob=100); q < .2 and s.spot('*ring', p+V(0, 66, 0), 116+700*q, None, (255, 240, 230), 255*(1-q*5))
            else: cheers(s, n, p, face_, w, i, joy=dance, beat=beat+(i % 2)*np.pi/2, blob=100)
        for n, p, i in ring:
            on = ease((b-2.6-i*.13)/.6); q = p+V(0, high(p[0], p[2]), 0); q = q*V(1, 1, 1)+V(np.sign(p[0]+.1)*900*(1-on), 0, 0); h = 52*abs(np.sin(beat+i*np.pi/2))*(.4+.6*dance)
            if on > .01: who(s, n, q+V(0, 62+h, 0), look(flat(eye-q), roll=.22*np.sin(beat+i))@rot(0, 60*np.sin(beat/2+i)), 1.05, swing(beat*2+i), 560); s.blob(q, 1-h/200, 100, q[1])
        for j, (n, x, y, z, k, when) in enumerate((('kingcrab', -640, 150, -420, 2.2, 5.2), ('boss', 640, 210, -400, 2.0, 5.6), ('moray', 370, 400, -560, 2.5, 6.0))):
            on = ease((b-when)/.9); P = V(x+np.sign(x)*1300*(1-on), high(x, z)+y+40*abs(np.sin(beat+j))+(60*np.sin(w*1.4) if n == 'moray' else 0), z)
            if on > .01:
                R = look(flat(eye-P), roll=.16*np.sin(beat+j))@rot(0, 90*np.sin(beat/2+j)+(60 if n == 'moray' else 0)); who(s, n, P, R, k, swing(beat*2), 800)
                if n == 'moray': s.put('EEL', P-R@V(0, 6, 34)*k, R@np.diag([1, 1, .7]), k, swing(w*4))
        if b > 6.2:
            rise = ease((b-6.4)/1.2); K = V(-60, -1150+1290*rise+50*abs(np.sin(beat))*rise, -1900)
            for p in kraken(s, K, look(norm(eye*V(1, 0, 1)+V(0, K[1]-60, 0)-K), roll=.10*np.sin(beat)), 6.2, w*1.3, LEVEL-40, 480, .35, .5, 3.1, rise=rise): q = (w*.9+p[0]*.01) % 1; s.spot('*foam', V(p[0], LEVEL+30, p[2]), 180+200*q, 80, (255, 236, 226), 180*(1-q)*rise)
        if b > 9.6:
            for i in range(7): u = ease((b-9.7-i*.09)/.6); at = V((i-3)*152+(-30 if i < 3 else 30), 640-(1-u)*700+22*np.sin(w*2.4+i*.8)+24*abs(np.sin(beat+i*.4)), -330); s.put(f'LETTER_{i}', C+at, look(norm(eye-C-at)*V(1, .4, 1)+V(0, 0, .001), roll=.08*np.sin(w*2+i)), 1.75*u+.01)
        for i in range(26): q = (w*.09+i*.0385) % 1; g = i*2.4; s.spot('*petal', V(-900+1900*q+60*np.sin(w*1.3+g), 60+(i*137 % 420)+50*np.sin(w*1.7+g), -300+(i*211 % 900)), 9+5*abs(np.sin(w*3+g)), 9, (255, 214, 226), 255, turn=w*2+g)
        for x, y, q in WORDS:
            if x <= b < y: s.say(q)
        s.mood(t=w, sea=1, foam=.5, waves=3, level=LEVEL, deep=(70, 110, 170), sky=(255, 206, 186), glint=.8, sun=norm(SEEN+V(0, .05, 0)), bloom=.36, b=dict(many=620, v=(190, -46, 60), box=1500, high=800, w=6.5, h=5, look=LOOK['petal'], c=(128, 112, 120, 128), sway=110))
