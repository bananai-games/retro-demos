"""The river in the jungle: four friends on a log, the rapids, a moray under the water, and a waterfall."""
from director import *; from looks import heaven
BARS = 14; WORDS = [(1.0, 2.6, 'THE RIVER'), (4.0, 5.4, 'UNDER THE WATER'), (7.1, 8.0, 'HOLD ON!'), (10.0, 11.6, 'EVERY LEAF THROWS A SHADOW')]
SUN = norm(V(.42, .82, .38)); OWN = ['green sky']; SKY = [(-60, (120, 150, 96)), (0, (196, 218, 160)), (12, (176, 216, 176)), (35, (120, 190, 204)), (90, (60, 140, 200))]
EDGE, DROP = -6600, 640
import pictures as old; bumps = old.noise(64, 201, 1.8); fine = old.noise(64, 202, 1.4)
def pictures(): return {'green sky': heaven(SUN, (196, 214, 150), (92, 160, 120), cloud=.4)}
mid = lambda z: 190*np.sin(z/820)+90*np.sin(z/370+1) if z > EDGE+700 else (190*np.sin(z/820)+90*np.sin(z/370+1))*max(0, (z-EDGE)/700) if z > EDGE else 0
wide = lambda z: 330+60*np.sin(z/510+2) if z > EDGE else 330+520*min(1, (EDGE-z)/500)*np.clip((z-EDGE+3000)/800, .35, 1)
def grain(q, x, z, k): u, v = (x/k*64) % 64, (z/k*64) % 64; i, j = int(u), int(v); f, g = u-i, v-j; n = lambda a, b: q[b % 64, a % 64]; return (n(i, j)*(1-f)+n(i+1, j)*f)*(1-g)+(n(i, j+1)*(1-f)+n(i+1, j+1)*f)*g
def high(x, z):
    d = abs(x-mid(z))/wide(z); base = -DROP*ease((EDGE+20-z)/110); bank = ease((d-.72)/.55); return base-120*(1-min(1, d)**3)*(1-bank)+bank*(70+46*grain(bumps, x, z, 2600)+18*grain(fine, x, z, 900)+170*ease((d-1.6)/2.2))-26*(d < .5)*(z < EDGE)
def tube(m, P, R, n, how, c, along=1/200):
    """A stem through the given places."""
    P = [V(*p) for p in P]; K = []
    for i, (p, r) in enumerate(zip(P, R)):
        d = norm(P[min(i+1, len(P)-1)]-P[max(0, i-1)]); u = norm(np.cross(d, (.1, .2, 1))); v = np.cross(d, u); L = i*np.linalg.norm(P[1]-P[0]); K.append([m.point(p+(u*np.cos(a)+v*np.sin(a))*r, c, (j/n*2, L*along)) for j, a in enumerate(np.linspace(0, 2*np.pi, n+1))])
    for a, b in zip(K, K[1:]):
        for j in range(n): m.four(a[j], b[j], b[j+1], a[j+1], how)
def frond(m, at, d, long, droop, w, c, n=6):
    """A leaf that hangs, seen from both sides."""
    d = norm(V(*d)); side = norm(np.cross(d, (0, 1, 0))); K = []
    for i in range(n+1): t = i/n; p = at+d*long*t+V(0, -droop*t*t, 0); q = w*np.sin(np.pi*min(1, .12+t*.88))**.7; k = .62+.42*t; K.append([m.point(p+side*x*q-V(0, abs(x)*q*.35, 0), tuple(min(255, v*(k if x else k*.8)) for v in c), n=norm(V(d[0]*t, 1.1, d[2]*t)+side*x*.5)) for x in (-1, 0, 1)])
    for a, b in zip(K, K[1:]):
        for j in range(2): q = (a[j], a[j+1], b[j+1], b[j]); m.four(*q, Way(LIT)); m.four(*q[::-1], Way(LIT))
def solids(S):
    r = np.random.default_rng(21); bark = Way(LIT, 'bark'); green = [(120, 210, 80), (90, 190, 90), (160, 214, 74), (70, 170, 100)]
    S['SKY'] = dome(SKY, SUN, (255, 250, 214), .7, 12); S['SKY'].f = [(a, c, b, h) for a, b, c, h in S['SKY'].f]
    for i, x in enumerate(range(-1650, 1650, 1100)):
        for j, z in enumerate(range(-10890, 990, 990)): c, m = ground(high, x, x+1100, z, z+990, 18, Way(LIT, 'jungle'), lambda x, z: mix(mix((150, 130, 96), (236, 240, 210), ease((abs(x-mid(z))/wide(z)-.8)/.3)), (130, 116, 104), ease((EDGE+40-z)/60)*ease((z-EDGE+190)/60)), 1/330); S[f'LAND{i}_{j}'] = m
    for k in range(3):          # tall trees whose roots spread, with creepers; palms
        m = Mesh(); L = r.uniform(-60, 60); P = [(0, -60, 0), (L*.1, 120, 0), (L*.5, 420, 10), (L, 760, 0), (L*1.4, 1050, 0)]; tube(m, P, (62, 40, 32, 28, 16), 9, bark, (236, 214, 190))
        for i in range(5): a = i*1.257+r.uniform(-.3, .3); d = V(np.cos(a), 0, np.sin(a)); tube(m, [d*20+V(0, 130, 0), d*70+V(0, 40, 0), d*150+V(0, -30, 0)], (24, 22, 8), 5, bark, (214, 190, 166))
        for i in range(7):
            a = r.uniform(0, 6.28); q = r.uniform(60, 300); p = V(L+np.cos(a)*q, r.uniform(700, 1090), np.sin(a)*q); R = r.uniform(130, 220); b = rocky(lathe([(R*np.sin(t)+.5, -np.cos(t)*R*.62) for t in np.linspace(0, np.pi, 6)], 7, Way(LIT, 'jungle'), (214, 255, 170), (3, 1/140)), 300+k*9+i, .22); m.add(b, p); tube(m, [V(L, 640, 0), (V(L, 640, 0)+p)/2+V(0, 20, 0), p], (12, 9, 6), 4, bark, (190, 166, 140))
        for i in range(6):
            a = r.uniform(0, 6.28); q = r.uniform(120, 300); x, z = L+np.cos(a)*q, np.sin(a)*q; h = r.uniform(260, 520); tube(m, [(x, 760, z), (x+14, 760-h/2, z), (x, 760-h, z+10)], (4, 4, 3), 3, Way(LIT), (70, 130, 60))
            for j in range(5): frond(m, V(x, 740-h*j/5, z), (np.cos(j*2), -.4, np.sin(j*2)), 34, 14, 9, green[j % 4], 2)
        S[f'TREE{k}'] = m
        m = Mesh(); l = r.uniform(120, 240); P = [(l*t*t, 560*t-20, 0) for t in np.linspace(0, 1, 7)]; tube(m, P, np.linspace(26, 15, 7), 8, bark, (244, 214, 176), 1/60); top = V(*P[-1])
        for i in range(10): a = i*.628+r.uniform(-.2, .2); frond(m, top, (np.cos(a), .55+.3*(i % 2), np.sin(a)), r.uniform(230, 300), 230+60*(i % 2), 34, green[i % 4], 7)
        for i in range(4): m.add(lathe([(.5, -15), (13, -6), (13, 6), (.5, 15)], 7, Way(LIT | WET), (150, 90, 50)), top+V(np.cos(i*1.57)*20, -20, np.sin(i*1.57)*20))
        S[f'PALM{k}'] = m; m = Mesh()
        for i in range(13): a = i*.483*2; frond(m, V(np.cos(a)*8, 0, np.sin(a)*8), (np.cos(a), .9+.5*(i % 3), np.sin(a)), r.uniform(90, 170), r.uniform(50, 120), r.uniform(12, 24), green[(i+k) % 4], 4)
        if k:
            for i in range(5):
                a = i*1.3; p = V(np.cos(a)*50, r.uniform(80, 130), np.sin(a)*50); tube(m, [(p[0]*.3, 0, p[2]*.3), p], (3, 2), 3, Way(LIT), (90, 150, 70)); c = [(255, 90, 110), (255, 170, 60)][k-1]
                for j in range(6): frond(m, p, (np.cos(j*1.05), .5, np.sin(j*1.05)), 26, 6, 9, c, 2)
        S[f'FERN{k}'] = m; S[f'STONE{k}'] = rocky(lathe([(120, -60), (112, 10), (76, 66), (.5, 84)], 9, Way(LIT | WET, 'rock'), (136, 150, 124), (3, 1/120)), 400+k, .2)
    m = lathe([(.5, -262), (44, -262), (56, -250), (60, -100), (56, 60), (60, 230), (50, 262), (.5, 262)], 14, bark, [(240, 206, 160)]*2+[(255, 232, 206)]*4+[(240, 206, 160)]*2, (3, 1/200)); o = Mesh(); o.add(m, R=rot(256)); tube(o, [(40, 20, 90), (110, 60, 110), (130, 96, 104)], (15, 12, 9), 6, bark, (236, 206, 170)); [frond(o, V(128, 92, 104), (np.cos(a), .8, np.sin(a)), 36, 12, 10, green[0], 2) for a in (0, 2, 4)]; S['LOG'] = o
    m = Mesh(); X, T = np.linspace(-1, 1, 17), np.linspace(0, 1, 13); how = Way(BLEND | FLOWS, 'fall'); B = lambda x, t, k: V(x*(330+26*t), -DROP*max(0, t-.1)/.9*1.04+6, -20-130*min(1, t*2.2)**.6*(1+.13*np.cos(x*7+k))-k*26*t)
    for k in range(2): m.grid([[B(x, t, k) for x in X] for t in T[::-1]], [[(255, 255, 255, (255 if k else 210)*min(1, (1-abs(x))*7)*min(1, t*9+.15)) for x in X] for t in T[::-1]], [[(x*1.6+k*.37, t*1.5+k*.2) for x in X] for t in T[::-1]], how)
    m.f = [(a, c, b, h) for a, b, c, h in m.f]; S['FALL'] = m
    m = Mesh(); H = [(255, 80, 80), (255, 170, 60), (250, 250, 90), (90, 240, 110), (80, 170, 255), (170, 100, 255)]; A = np.linspace(.12, np.pi-.12, 33)          # a rainbow
    K = [[m.point((np.cos(a)*(700+i*17), np.sin(a)*(700+i*17), 0), (*tuple(v*.32 for v in H[::-1][min(5, max(0, i-1))]), 0 if i in (0, 7) else 255)) for i in range(8)] for a in A]
    for a, b in zip(K, K[1:]):
        for i in range(7): m.four(a[i], a[i+1], b[i+1], b[i], Way(ADD | BLEND | NOFOG)); m.four(b[i], b[i+1], a[i+1], a[i], Way(ADD | BLEND | NOFOG))
    S['BOW'] = m
    m = Mesh(); W = Way(LIT, 'blocks'); c = (232, 224, 190)          # the temple, at the end of the river
    for i in range(6): e = 620-i*84; box(m, (-e, i*96-70, -e*.6), (e, i*96+26, e*.6), W, c, 1/190)
    box(m, (-210, 496, -150), (210, 700, 150), W, c, 1/190); box(m, (-250, 700, -180), (250, 744, 180), W, (250, 214, 130), 1/190); box(m, (-120, -70, 250), (120, 300, 420), W, c, 1/190); box(m, (-150, 300, 230), (150, 340, 440), Way(LIT), (240, 190, 80)); box(m, (-70, -60, 415), (70, 220, 424), Way(LIT), (20, 16, 14))
    for x in (-170, 170): box(m, (x-34, -70, 440), (x+34, 230, 508), W, c, 1/150); m.add(lathe([(26, 0), (34, 14), (30, 40), (.5, 70)], 8, Way(LIT | WET), (255, 204, 80)), V(x, 230, 474))
    S['TEMPLE'] = m
THROUGH.update({'FALL', 'BOW'})
END = V(0, -DROP, EDGE-2350); GO = keys([(-1, 340), (0, 60), (4, -2500), (7, -5300), (8.0, EDGE+40), (8.35, EDGE-170), (8.7, EDGE-400), (10, EDGE-800), (12, EDGE-1250), (14, EDGE-1560)], 7)
def drift(b):
    z = GO(b); fall = np.clip((b-8.05)/.5, 0, 1); return V(mid(z), -DROP*fall**1.8, z)
LEAPS = [(1.9, 0, -1), (2.7, 6, 1), (3.4, 7, -1), (5.1, 3, 1), (5.6, 2, -1), (6.1, 8, 1), (6.5, 1, -1)]
def play(s, first=0, last=1 << 30):
    r = np.random.default_rng(22); wood = []
    for z in np.arange(700, -10400, -150):
        for f in (-1, 1):
            for row in range(3):
                if r.random() < .30+.12*row and z < EDGE: continue
                x = mid(z)+f*(wide(z)*1.12+80+row*300+r.uniform(-50, 130)); zz = z+r.uniform(-70, 70)
                if abs(zz-EDGE) < 260 and row == 0 or zz < END[2]+700 and abs(x) < 800: continue
                kind = r.choice(['TREE', 'PALM', 'FERN', 'FERN'], p=[.30, .20, .25, .25]) if row else r.choice(['PALM', 'FERN', 'STONE', 'FERN'], p=[.18, .4, .12, .3]); wood.append((f'{kind}{r.integers(3)}', V(x, high(x, zz)-12, zz), rot(0, r.uniform(0, 1024)), r.uniform(.8, 1.35)))
    shoals = [(V(mid(z)+r.uniform(-120, 120), 0, z), r.uniform(60, 130), r.uniform(0, 6)) for z in range(600, EDGE, -300)]; stones = [(f'STONE{i % 3}', V(mid(z)+f*wide(z)*.62, -40, z), rot(0, i*150), .8+.4*(i % 2)) for i, (z, f) in enumerate(((-900, 1), (-1900, -1), (-2900, 1), (-4300, -1), (-5200, 1), (EDGE+90, -1.2), (EDGE+80, 1.2), (EDGE-420, -.8), (EDGE-560, .7)))]
    E1 = keys([(-1, (60, 210, -900)), (0, (40, 190, -860)), (1.2, (-60, 150, -620)), (2.4, (210, 170, -470)), (3.4, (300, 210, 60)), (4.2, (180, 330, 420)), (5.0, (-60, 400, 560)), (5.8, (-230, 240, 260)), (6.6, (-200, 130, -380)), (7.4, (120, 150, -520)), (8.1, (300, 320, -160)), (8.3, (300, 320, -160))], 11); A1 = keys([(-1, (0, 90, 0)), (3.2, (0, 90, -40)), (4.2, (0, -20, 130)), (5.0, (0, -30, 160)), (5.8, (0, 60, 0)), (8, (0, 80, 60))], 11)
    E2 = keys([(8, (-520, -DROP+90, EDGE-1050)), (8.6, (-500, -DROP+80, EDGE-1130)), (9.6, (-330, -DROP+130, EDGE-1500)), (11, (330, -DROP+210, EDGE-1650)), (12.2, (420, -DROP+150, EDGE-900)), (13, (250, -DROP+170, EDGE-820)), (14, (60, -DROP+230, EDGE-900))], 11); A2 = keys([(8, (0, -230, EDGE-60)), (8.7, (0, -400, EDGE-200)), (9.6, (0, -DROP+190, EDGE-560)), (11, (0, -DROP+130, EDGE-1000)), (12.2, (0, -DROP+190, EDGE-2100)), (14, (0, -DROP+240, END[2]))], 11)
    for t in range(first, last):
        b, w = t/BAR, t/60; L = drift(b); lower = b >= 8.12; sway = V(9*np.sin(w*1.9), 7*np.sin(w*2.7), 0)
        if lower: eye, see = V(*E2(b)), V(*A2(b))
        else: eye, see = L+V(*E1(b))*V(1.35, 1.2, 1.35), L+V(*A1(b)); eye[1] = max(eye[1], high(eye[0], eye[2])+60, 60)
        eye = eye+V(4*np.sin(w*1.1), 5*np.sin(w*1.7), 0); lv = -DROP if lower else 0; calm = lower and b > 9.0; splash = np.exp(-max(0, b-8.55)*2.2)*(b > 8.5)
        s.row(eye, see, SUN, (1.20, 1.14, .85), (.36, .44, .34), (.34, .44, .36), (178, 206, 150), (900, 6200), L if not calm else (L+see)/2, 900 if not calm else 1150, t=w, level=0, sea=.55 if not lower else .20, level2=-DROP, edge=EDGE, net='leaves', netk=1.5, heaven='green sky', tint=(.64, .94, .76), mirror=-DROP if calm else None, sway=w*330 if not lower else w*30, flow=1.1, bloom=.45,
              over=(236, 255, 246, 255*max(1-ease(b/.45), ease((b-8.0)/.12)*(1-ease((b-8.14)/.3)))) if b < 9 else (255, 236, 170, 255*ease((b-13.55)/.42)), a=(900*(b > 7.6), 0, -DROP-10, EDGE-190, 420, 330, .55, 46, LOOK.get('foamy', 0), 255, 255, 255, 44) if lower or b > 7.6 else (), b=(260, 30, 8, 12, 1500, 0, 0, 3.2, LOOK.get('glow', 0), 240, 240, 150, 130), shoal=(180, mid(L[2]-300), -52, L[2]-300, 250, 34, -.5, 12, 0, 2.2) if not lower else (240, 0, -DROP-70, EDGE-1000, 420, 40, .3, 13, 0, 1), roll=.03*np.sin(w*1.2)+.05*np.sin(b*2.1)*(not lower))
        title(s, b, WORDS); s.put('SKY', eye)
        for i, x in enumerate(range(-1650, 1650, 1100)):
            for j, z in enumerate(range(-10890, 990, 990)): abs(z+495-eye[2]) < 5200 and s.put(f'LAND{i}_{j}', V(x+550, 0, z+495))
        for n, p, R, k in wood:
            d = abs(p[2]-eye[2])
            if d < 3700 and not (n[0] == 'F' and d > 1700) and np.linalg.norm((p-eye)*V(1, 0, 1)) > (190 if n[0] in 'TP' else 80): s.put(n, p, R@rot(0, 0, 5*np.sin(w*1.3+p[0])), k, plain=d > 2200)
        for n, p, R, k in stones: s.put(n, p+V(0, high(0, p[2])*0-DROP*(p[2] < EDGE), 0), R, k); foam(s, p*V(1, 0, 1)+V(0, 8-DROP*(p[2] < EDGE), 40), 70*k, w, 90)
        s.put('FALL', V(0, 4, EDGE)); b > 8 and s.put('BOW', V(0, -DROP-150, EDGE-330), a=230*ease((b-9.2)/.8)); s.put('TEMPLE', END, rot(0, 0))
        for i in range(9): z = L[2]-1500+i*420; z = round(z/420)*420+130; x = mid(z)+200*np.sin(z*.7); shaft(s, V(x, 330+high(mid(z), z)*(z < EDGE), z), SUN, 90+40*np.sin(z), 760, 44*np.clip((np.linalg.norm(V(x, 0, z)-eye*V(1, 0, 1))-220)/400, 0, 1), (230, 240, 160))
        # the four on their log
        dip = 40*np.sin(np.clip((b-7.85)/.5, 0, 1)*np.pi); fall = np.clip((b-8.0)/.5, 0, 1); duck = -170*np.sin(np.clip((b-8.55)/.45, 0, 1)*np.pi); pitch = -26*np.sin(w*2.3)+230*np.sin(np.pi*min(1, fall*1.02))-60*np.sin(np.clip((b-8.6)/.5, 0, 1)*np.pi); turn = 90*np.sin(w*.8)*(1-.6*lower); G = rot(0, 512)@rot(-pitch, turn, 24*np.sin(w*1.9)); at = L+V(0, 22+duck, 0)+sway; s.put('LOG', at, G)
        for i, n in enumerate(FRIENDS):
            p = at+G@V(0, 52, 160-108*i); scare = 7.2 < b < 8.7; q = w*7+i; hands = 470 if scare else 250+120*np.sin(q); d = G[:, 2]
            fg.axolotl(s, p+V(0, 46, 0), look(d+V(0, 0, 0), roll=.13*np.sin(w*2.6+i*.6))@rot(-(pitch if abs(pitch) > 60 else 0)*.3, 60*np.sin(w*1.1+i*1.4)), n, 1, w*60+i*13, legs=(210, 210), arms=(hands, hands if scare else 250-120*np.sin(q)), out=(70, 70), flutter=1.6 if not scare else 2.6)
        for i in range(5): q = (w*1.7+i*.2) % 1; foam(s, V(L[0]+(-70 if i & 1 else 70)*(1+q), lv+10, L[2]-230+430*q), 40+70*q, w+i, 150*(1-q)*(abs(L[1]-lv) < 90))
        if splash > .02: [foam(s, V(L[0]+np.cos(i*.9)*(80+380*(b-8.5)), -DROP+30+260*splash*(b-8.5)*3*(i % 3)/2, EDGE-400+np.sin(i*.9)*(60+300*(b-8.5))), 130, w+i, 230*splash) for i in range(12)]
        for i in range(10): q = (w*.5+i*.1) % 1; b > 7.6 and s.put('*puff', V(-300+66*i+20*np.sin(i*5), -DROP+20+110*q, EDGE-170-60*q), s.R.T, 1.6+1.7*q, 1, (244, 255, 250), 110*(1-q))
        # who jumps out of the banks, over their heads
        for when, k, f in LEAPS:
            q = (b-when)/.62; o = drift(when+.3); ground_ = lambda x: high(x, o[2])
            x0, x1 = o[0]-f*620, o[0]+f*560
            if -1.3 < q < 0: up = ease((q+1.3)/.5); who(s, ENEMIES[k], V(x0, ground_(x0)+20+44*up+14*abs(np.sin(w*8)), o[2]), look(flat(L-V(x0, 0, o[2]))), 1.1, swing(w*8), 900)
            elif 0 <= q < 1: p = V(x0+(x1-x0)*q, 90+330*4*q*(1-q), o[2]); who(s, ENEMIES[k], p, look(V(f, .9-1.8*q, .1), roll=0)@rot(0, 0, 0), 1.2, swing(w*14), 1200)
            elif 1 <= q < 5: who(s, ENEMIES[k], V(x1, ground_(x1)+62+36*abs(np.sin(w*6)), o[2]), look(flat(L-V(x1, 0, o[2]))), 1.1, swing(w*9), 900)
        # the moray, under the water and then over it
        if 3.2 < b < 8.1:
            near = 560-420*ease((b-3.6)/1.2)-60*np.sin(b*2); z = L[2]+near; jump = np.clip((b-6.75)/.8, 0, 1); y = -58+7*np.sin(w*2); p = V(mid(z)+120+60*np.sin(w*1.3), y, z); d = norm(V(mid(z-80)+70*np.sin(w*1.3+.25)-p[0], 0, -90))
            if jump > 0: p = V(L[0]+230*(1-2*jump), -90+430*4*jump*(1-jump), L[2]+300-620*jump); d = norm(V(-.55, 1.5-3*jump, -1))
            X = look(d, roll=.2*np.sin(w*3)); k = 1.5; who(s, 'moray', p, X, k, swing(w*(3+4*(jump > 0))), 3000); s.put('EEL', p-X@V(0, 6, 34)*k, X@np.diag([1, 1, 1.2]), k, swing(w*6)); foam(s, V(p[0], 10, p[2]+30), 80, w, 130*(jump == 0)); 0 < jump < .25 and [foam(s, V(p[0]+60*np.cos(i), 20+400*jump*(i % 3)/2, L[2]+290+60*np.sin(i)), 90, w+i, 220) for i in range(7)]
        # below, the others watch the friends go by from the banks
        if b > 8.8:
            for i, n in enumerate(ENEMIES): f = -1 if i & 1 else 1; z = EDGE-620-i*150; x = f*(wide(z)*1.02+20); y = max(high(x, z), -DROP+4); who(s, n, V(x, y+60+40*abs(np.sin(w*5+i)), z), look(flat(L-V(x, 0, z)), roll=.15*np.sin(w*5+i)), 1.15, swing(w*8+i), 1000)
            p = END+V(0, 330, 250); s.put('*glow', p, s.R.T, 6, 1, (255, 200, 90), 130+60*np.sin(w*3)); [s.put('*glow', END+V(x, 300, 474), s.R.T, 2.4, 1, (255, 170, 60), 190+40*np.sin(w*11+x)) for x in (-170, 170)]
def foam(s, at, size, w, a): a > 2 and s.put('*foam', at, s.R.T@rot(0, 0, 0), size/64, 1, (250, 255, 250), a, last=1)
