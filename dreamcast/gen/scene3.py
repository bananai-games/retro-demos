"""Noon, under water: down to the wreck, and the great manta that shows the way."""
from places import *; from cast import *
SUN = norm(V(-.30, .90, -.32)); WARM, COLD, HAZE = (220, 246, 236), (70, 128, 168), (22, 104, 146); BARS = 14; SHADE = (92, 146, 180); GROUND = (90, 170, 170)
WORDS = [(1.8, 3.6, 'UNDER THE HARBOUR'), (7.7, 9.4, 'THE GREAT MANTA')]
SKY = [(-90, (10, 60, 96)), (-8, (20, 96, 138)), (0, (22, 104, 146)), (16, (34, 132, 172)), (40, (76, 184, 208)), (64, (150, 226, 232)), (90, (226, 250, 244))]
def bed(x, z): return 90*np.sin(x/700+.5)*np.sin(z/900)+60*np.sin(x/310+z/420)+260*ease((abs(x)-1500)/1900)*(1+.4*np.sin(z/500))+520*ease((-9000-z)/1500)*np.clip(abs(x)/900, .0, 1)
SHIP = V(260, 60, -4700); LEAN = rot(18, 90, 62)
TRACK = keys([(0, (0, 1500, 900)), (1, (-60, 1050, 300)), (2, (40, 620, -500)), (3, (-160, 330, -1500)), (4, (-420, 330, -2500)), (5, (-520, 420, -3500)), (5.8, (-470, 640, -4200)), (6.6, (-330, 760, -4800)), (7.4, (-80, 620, -5400)), (8.2, (120, 330, -5900)), (9, (0, 360, -6600)), (10, (0, 420, -7500)), (11, (0, 420, -8500)), (12, (0, 330, -9500)), (13, (0, 260, -10600)), (14.5, (0, 250, -12000))], 14)
RAY = keys([(5.6, (-4200, 1000, -8600)), (6.8, (-2000, 800, -7700)), (7.6, (-700, 660, -7000)), (8.3, (260, 640, -7500)), (9, (420, 690, -8250)), (9.8, (200, 700, -9000)), (11, (0, 580, -10000)), (12, (0, 440, -11100)), (13, (0, 380, -12600)), (14.5, (0, 380, -14600))], 14)
def coral(r, k):
    """Of four kinds: fingers, a fan, a brain, pipes."""
    m = Mesh(); how = Way(SHADED); c = [(255, 110, 120), (255, 170, 70), (230, 120, 220), (120, 220, 170), (255, 220, 110)][r.integers(5)]; pale = tuple(min(255, q+50) for q in c)
    if k == 0:
        for i in range(7): a, l = r.uniform(0, 6.28), r.uniform(60, 150); m.add(lathe([(13, 0), (10, l*.6), (7, l), (.5, l+6)], 5, how, [c, c, pale, pale]), V(np.cos(a)*26, 0, np.sin(a)*26), rot(r.uniform(-90, 90), 0, r.uniform(-90, 90)))
    elif k == 1:
        A = np.linspace(-1.1, 1.1, 9); w = Way(SHADED | TWOSIDED); m.grid([[V(np.sin(a)*q*(1+.08*np.sin(a*9)), np.cos(a)*q, 14*np.sin(a*4+q/40)) for a in A] for q in (12, 80, 150)], [[c]*9, [c]*9, [pale]*9], [[(0, 0)]*9]*3, w)
    elif k == 2: m.add(heap(84, 66, c, Way(SHADED, 'fruit', 'fruit^')))
    else:
        for i in range(5): a, l = i*1.256, r.uniform(50, 130); m.add(lathe([(12, 0), (15, l), (20, l+10), (12, l+8), (8, l-12)], 7, how, [c, pale, pale, (90, 50, 90), (60, 30, 60)]), V(np.cos(a)*24, 0, np.sin(a)*24))
    return m
def weed(h): 
    m = Mesh(); n = 7; how = Way(SHADED | TWOSIDED)
    for f in (0, 256): R = rot(0, f); m.grid([[R@V((x*11+14*np.sin(i*1.2+f))*(1-i/n*.7), h*i/n, 0) for x in (-1, 1)] for i in range(n+1)], [[(40+70*i/n, 120+90*i/n, 60)]*2 for i in range(n+1)], [[(0, 0)]*2]*(n+1), how)
    return m
def galleon():
    m = Mesh(); W = Way(SHADED, 'planks'); S = np.linspace(0, 1, 15); w = lambda s: 330*np.sin(np.pi*min(1, .2+s*.8))**.6*(s > .01)+6; y = lambda s: 330+150*(1-s)**3+190*max(0, s-.62)**1.2*2; Z = lambda s: -900+1800*s; c = (244, 230, 200)
    for f in (-1, 1):
        P = [[V(f*w(s)*k, -160+(y(s)+160)*h, Z(s)) for s in S] for k, h in ((.12, 0), (.66, .22), (.96, .55), (1, .82), (.94, 1), (.88, 1), (.88, .8))]; m.grid(P if f > 0 else [r[::-1] for r in P], [[tuple(np.array(c)*q)]*15 for q in (.6, .75, .9, 1, 1.1, 1, .7)], [[(j*.7, i*.8) for i in range(15)] for j in range(7)], W)
    D = S[1:]; m.grid([[V(-w(s)*.9, 215, Z(s)) for s in D[::-1]], [V(0, 226, Z(s)) for s in D[::-1]], [V(w(s)*.9, 215, Z(s)) for s in D[::-1]]], [[(170, 160, 140)]*14]*3, [[(k, s*9) for s in D] for k in (0, 2, 4)], W)
    box(m, (-250, 215, 560), (250, 440, 860), W, (200, 186, 160)); box(m, (-262, 440, 548), (262, 456, 872), W, (220, 200, 170)); [box(m, (x-32, 290, 872), (x+32, 370, 880), Way(SHADED), (24, 34, 40)) for x in (-150, 0, 150)]
    for z, h, b in ((-430, 640, 1), (150, 860, 1), (640, 420, 0)):
        m.add(lathe([(24, 0), (19, h), (6, h+14)], 7, W, (190, 172, 140), (1, 1/90)), V(0, 210, z), rot(0, 0, 12 if z < 0 else -14))
        if b: m.add(lathe([(9, -300), (12, 0), (8, 270)], 6, W, (190, 172, 140), (1, 1/90)), V(10 if z < 0 else -20, 210+h*.72, z), rot(0, 0, 256+22)); Q = [[V((x-.5)*460, 210+h*.70-q*250*(1-.5*abs(np.sin(x*8))*q), z+26+44*np.sin(q*3)) for x in np.linspace(0, 1, 9)] for q in (1, .55, 0)]; m.grid(Q, [[(206, 200, 176)]*9]*3, [[(x, q) for x in np.linspace(0, 2, 9)] for q in (1, .5, 0)], Way(SHADED | TWOSIDED, 'cloth'))
    m.add(lathe([(16, 0), (6, 420)], 6, W, (190, 172, 140), (1, 1/90)), V(0, 430, -840), rot(-190)); return m
def fish():
    """Two poses, the tail to one side and the other; along -z."""
    o = []
    for f in (1, -1):
        m = Mesh(); how = Way(LIT); P = []; n = 5
        for z, r in ((-22, .5), (-12, 8), (2, 10), (14, 5), (21, 2)): P.append([V(np.cos(a)*r*.45+f*max(0, z)*.22, np.sin(a)*r, z) for a in np.arange(n+1)*2*np.pi/n])
        m.grid(P[::-1], [[(255, 255, 255)]*(n+1)]*2+[[(255, 236, 190)]*(n+1)]*3, [[(0, 0)]*(n+1)]*5, how); x = f*21*.22; i = [m.point(p, (255, 200, 120)) for p in ((x, 0, 19), (x+f*7, 11, 34), (x+f*7, -11, 34))]; m.face(*i, Way(LIT | TWOSIDED)); m.face(*[m.point(p, (255, 200, 120)) for p in ((0, 8, -6), (0, 17, 9), (0, 6, 9))], Way(LIT | TWOSIDED)); o.append(m)
    return o
def manta():
    o = []
    for f in (1, -1):
        m = Mesh(); how = Way(LIT); U = np.linspace(-1, 1, 21); T = np.linspace(0, 1, 8)
        def p(u, t, s): c = 330*(1-abs(u))**.62*(1-.25*abs(u))+10; x = u*820; z = -190+300*abs(u)**1.5+(t-.12)*c*1.5; q = np.sin(np.pi*t)**.7*(74*np.exp(-(u/.20)**2)+20*(1-abs(u))); return V(x, s*q*(1 if s > 0 else .6)+f*230*abs(u)**1.8+(-20*f), z)
        dark, pale = (44, 62, 92), (236, 242, 246); spot = lambda u, t: pale if .16 < abs(u)+.6*abs(t-.3) < .30 and t < .5 else dark
        m.grid([[p(u, t, 1) for u in U] for t in T[::-1]], [[spot(u, t) for u in U] for t in T[::-1]], [[(0, 0)]*21]*8, how); m.grid([[p(u, t, -1) for u in U] for t in T], [[pale if abs(u) < .78 else (120, 140, 160) for u in U] for t in T], [[(0, 0)]*21]*8, how)
        for s in (-1, 1): m.add(lathe([(20, 0), (17, 60), (4, 120)], 6, how, [dark, dark, pale]), V(s*92, -10-20*f, -200), rot(-256, 0, 0)); m.add(bubble(6, 4, how, (16, 20, 28)), V(s*116, 6-20*f, -170), k=13)
        m.add(lathe([(12, 0), (7, 400), (1, 820)], 5, how, dark), V(0, -20*f+6, 260), rot(256+14*f)); o.append(m)
    return o
def stand(add):
    r = np.random.default_rng(8)
    for z0 in range(2400, -13200, -1300):
        for x0 in range(-3900, 3900, 1950):
            X, Z = np.linspace(x0, x0+1950, 6), np.linspace(z0, z0-1300, 5); P = [[V(x, bed(x, z), z) for x in X] for z in Z]; m = Mesh(); m.grid(P, [[(255, 250, 236)]*6]*5, [[(x/420, z/420) for x in X] for z in Z], Way(SHADED, 'sand', 'sand^')); add(m)
            if abs(x0+975) < 2000: m = Mesh(); m.grid([[p+V(0, 7, 0) for p in q] for q in P], [[(210, 255, 236, 105)]*6]*5, [[(x/520, z/520) for x in X] for z in Z], Way(BLEND | ADD | ALPHA | MOVES | NOFOG, 'caustic')); add(m, lit=True)
    for i in range(120):
        z = r.uniform(-9500, 700); x = r.choice([-1, 1])*r.uniform(230, 1500); 
        if abs(x-SHIP[0]) < 700 and abs(z-SHIP[2]) < 1000: continue
        k = r.integers(4); m = Mesh(); m.add(coral(r, k), V(x, bed(x, z)-6, z), rot(0, r.uniform(0, 1024)), r.uniform(.8, 1.9)); add(m, reach=3300)
    for i in range(70): z = r.uniform(-9500, 900); x = r.choice([-1, 1])*r.uniform(300, 1700); m = Mesh(); [m.add(weed(r.uniform(150, 420)), V(x+r.uniform(-60, 60), bed(x, z)-10, z+r.uniform(-60, 60)), rot(0, r.uniform(0, 512))) for _ in range(3)]; add(m, reach=3300)
    for i in range(16): z, x = r.uniform(-9000, 0), r.choice([-1, 1])*r.uniform(900, 2300); w, h = r.uniform(130, 330), r.uniform(120, 460); m = lathe([(w, -60), (w*.95, h*.3), (w*.7, h*.8), (w*.3, h), (1, h*1.03)], 9, Way(SHADED, 'rock', 'rock^'), (190, 206, 206), (3, 1/230)); n = r.uniform(.75, 1.2, len(m.v)); m.v = [p*V(q, 1, q)+V(x, bed(x, z), z) for p, q in zip(m.v, n)]; m.n = [None]*len(m.v); add(m, (ball_hull(V(x, bed(x, z)+h*.4, z), V(w*.8, h*.55, w*.8), 7, 4)), 500)
    m = Mesh(); m.add(galleon(), SHIP, LEAN); H = [(-300, -100, -500), (300, -100, -500), (300, -100, 700), (-300, -100, 700), (-300, 330, -800), (300, 330, -800), (270, 440, 860), (-270, 440, 860)]; add(m, ([SHIP+LEAN@V(*p) for p in H], FLAT), 700)
    for z in (-10400,):       # the gate of the temple, in the rock
        m = Mesh(); R = Way(SHADED, 'rock', 'rock^'); X = np.linspace(-4200, 4200, 29); Y = np.linspace(0, 1, 8); n = r.uniform(-90, 90, (8, 29)); f = lambda x, q: 300+1700*q+240*np.sin(x/800)*q
        for a in range(28):
            for c in range(7):
                if abs((X[a]+X[a+1])/2) < 460 and c < 3: continue
                q = [(a, c), (a+1, c), (a+1, c+1), (a, c+1)]; m.quad([(X[i], f(X[i], Y[j]) if j else -200, z-420*Y[j]**2+n[j, i]*(abs(X[i]) > 700)) for i, j in q], R, (170, 186, 186), [(X[i]/300, -Y[j]*6) for i, j in q])
        add(m); m = Mesh(); G = Way(SHADED, 'glyphs', 'glyphs^')
        for x in (-520, 400): box(m, (x, -200, z-60), (x+120, 1000, z+170), G, (220, 230, 220), 1/240)
        box(m, (-600, 1000, z-60), (600, 1190, z+190), G, (220, 230, 220), 1/240); [box(m, (-430-i*50, -200, z+170+i*110), (430+i*50, 120-i*40, z+280+i*110), Way(SHADED, 'rock', 'rock^'), (200, 210, 206), 1/240) for i in range(3)]; m.quad([(-420, -200, z-900), (420, -200, z-900), (420, 1100, z-900), (-420, 1100, z-900)], Way(0), (3, 12, 20)); [m.quad(q, R, c_) for q, c_ in (([(-420, -200, z), (-420, -200, z-900), (-420, 1100, z-900), (-420, 1100, z)][::-1], (60, 80, 90)), ([(420, -200, z), (420, -200, z-900), (420, 1100, z-900), (420, 1100, z)], (60, 80, 90)), ([(-420, 60, z), (420, 60, z), (420, 60, z-900), (-420, 60, z-900)], (60, 80, 90)))]; add(m)
def solids(S, G):
    for w in ('pink', 'blue', 'gold', 'plum'): fg.friend(S, w)
    fg.hulls(G); cast(S, G, 'boss', 'moray', 'jelly', 'star', 'cuttle', 'crab', 'urchin', 'puffer', 'octopus', 'hermit', 'hunter', large=('boss', 'moray'), near=('boss', 'moray')); eel(S, 250); S['SKY'] = dome(SKY, SUN, (240, 255, 250), .8, 10, (-60, -8, 0, 8, 18, 30, 44, 60, 76, 90)); S['FISH'], S['FISH~'] = fish(); S['MANTA'], S['MANTA~'] = manta(); sprites(S); S['*shaft'] = square('shaft', ADD | NOFOG)
    G['MANTA'] = ([(-800, 0, 130), (-300, 0, -220), (300, 0, -220), (800, 0, 130), (260, 0, 260), (-260, 0, 260), (0, 60, 0), (0, -50, 0)], [(i, (i+1) % 6, q) for i in range(6) for q in (6, 7)])
HOLE = SHIP+LEAN@V(0, 330, 880); DEEP_ONE = keys([(9.4, (2300, 900, -9500)), (10.5, (820, 640, -9400)), (11.3, (420, 620, -9750)), (12.2, (300, 560, -10350)), (13, (220, 500, -11250)), (14.5, (140, 470, -12100))], 14)
def sealife():
    r = np.random.default_rng(77); o = []
    for i in range(44):
        z = -300-i*205; f = 1 if i % 2 else -1; x = f*r.uniform(230, 620)
        if abs(x-SHIP[0]) < 620 and abs(z-SHIP[2]) < 1000: x = -r.uniform(700, 1000)
        o.append((('jelly', 'star', 'cuttle', 'crab', 'jelly', 'urchin', 'puffer', 'octopus', 'jelly', 'hermit', 'hunter')[i % 11], x, z, r.uniform(1., 1.5), r.uniform(0, 6.28)))
    return o
def natives(s, b, t, P, life):
    """Jellyfish, cuttlefish and the rest; the moray that lives in the wreck; the anglerfish that waits at the gate."""
    w = t/60
    for n, x, z, k, f in life:
        if abs(z-P[2]+300) > 2300: continue
        ground = bed(x, z)
        if n in ('star', 'crab', 'urchin', 'octopus', 'hermit'): at = V(x+(60*np.sin(w*.8+f) if n in ('crab', 'hermit') else 0), ground+58*k+(8*abs(np.sin(w*5+f)) if n != 'star' else 0), z); R = fg.facing(norm((P-at)*V(1, 0, 1)))@(rot(-150) if n == 'star' else np.eye(3)); q = swing(w*5+f)
        elif n == 'jelly': at = V(x*.8+50*np.sin(w*.5+f), ground+360+130*np.sin(f)+70*np.sin(w*1.4+f), z); R = rot(0, 60*np.sin(w*.4+f), 40*np.sin(w*.9+f)); q = swing(w*2.8+f)
        else: v = V(np.cos(w*.6+f), 0, -np.sin(w*.6+f)); at = V(x+150*np.sin(w*.6+f), ground+330+60*np.sin(w+f), z+150*np.cos(w*.6+f)); R = fg.facing(v+V(0, .2*np.sin(w+f), 0) if n != 'hunter' else norm(P-at)); q = swing(w*6+f)
        who(s, n, at, R, k, q, 500*k, shadow=0 if n == 'jelly' else 500)
    if 3.6 < b < 7:
        e = ease((b-3.9)/.6)*(1-ease((b-6)/.6)); d = norm(P+V(0, 150, -100)-HOLE); side = V(d[2], 0, -d[0]); at = HOLE+d*(760*e-160)+side*70*np.sin(w*2.1)*e+V(0, 50*np.sin(w*1.7)*e, 0); R = fg.facing(norm(d+side*.35*np.cos(w*2.1)*e)); who(s, 'moray', at, R, 4, swing(w*4.2), 3000, 700); s.put('EEL', at-R@V(0, 6, 34)*4, R, 4, swing(w*3.4))
    if b > 9.4:
        at = DEEP_ONE(b)+V(0, 26*np.sin(w*1.5), 0); R = fg.facing(norm((P+V(0, 60, 400)-at)), roll=.12*np.sin(w*1.2)); who(s, 'boss', at, R, 3.3, swing(w*4), 4000, 900); q = at+R@LURE*3.3; f = 1+.12*np.sin(w*9); s.spot('*glow', q, 330*f, None, (255, 236, 150), 190); s.spot('*glow', q, 100*f, None, (255, 255, 230), 255)
LURE = V(0, 84, 86)
def play(s, boxes):
    cam = Eye([(0, 196), (1.5, 160), (3, 206), (4.2, 250), (5, 232), (5.8, 205), (6.6, 190), (7.3, 176), (8.2, 168), (9.2, 158), (10, 168), (11, 182), (14, 180)], [(0, 560), (1.5, 460), (3, 480), (4.4, 620), (5.4, 800), (6.4, 640), (7.4, 640), (8.3, 640), (9.4, 520), (11, 560), (14, 620)], [(0, 210), (1.5, 160), (3, 110), (4.4, 60), (5.4, 330), (6.4, 260), (7.2, 70), (8.4, 20), (9.4, 40), (11, 120), (14, 90)], 13)
    life = sealife(); r = np.random.default_rng(5); shoal = [(j, *r.normal(0, 1, 3), r.uniform(.8, 1.3), r.uniform(0, 6.28)) for j in range(4) for _ in range(20)]; G = lambda p: bed(p[0], p[2])
    def school(j, w): return [V(300*np.sin(w*.35), 520+90*np.sin(w*.5), -1500+520*np.cos(w*.35)), V(-200+760*np.sin(w*.3+1), 640+120*np.sin(w*.4), -4300+820*np.cos(w*.3+1)), V(300+620*np.sin(-w*.33), 420+80*np.sin(w*.6), -6300+520*np.cos(-w*.33)), V(500*np.sin(w*.28+4), 640+100*np.sin(w*.4), -8600+600*np.cos(w*.28+4))][j]
    for t in range(BARS*BAR):
        b = t/BAR; w = t/60; P = TRACK(b); D = norm(TRACK(b+.05)-TRACK(b-.05)); ray = RAY(max(b, 5.6)); dr = norm(RAY(b+.05)-RAY(b-.05)) if b > 5.7 else V(1, 0, 0); look = ease((b-6.7)/.8)*(1-ease((b-9.4)/1.2))*.5; C = P*(1-look)+ray*look; eye = cam(b, C); eye[1] = max(eye[1], G(eye)+70)
        for lo, hi in ((SHIP-V(760, 200, 760), SHIP+V(560, 520, 760)),):
            if (eye > lo).all() and (eye < hi).all(): eye[1] = hi[1]
        s.row(eye, C, SUN, WARM, (126, 176, 204), HAZE, (500, 5600), .62, roll=.05*np.sin(b*1.1), veil=stage_of(b, BARS, .5, .6), drift=t/1500, wind=1.2); s.sky('SKY')
        for i in range(9): x, z = -1700+i*430+120*np.sin(i*5), eye[2]-900-((i*917) % 2600); s.put('*shaft', V(x, 1100, z), np.array([[1, .28, 0], [0, 1, 0], [0, 0, 1.]])@np.diag([1, 6.2, 1.])/3., 3*(190+60*np.sin(i*3))/64, 0, (150, 230, 230), 46+26*np.sin(w*.7+i*2))
        for i, (who, off, k) in enumerate((('pink', V(0, 0, 0), 1), ('blue', V(210, 40, -150), .9), ('gold', V(-200, -40, -90), .9), ('plum', V(20, -110, -260), .9))):
            q = b-i*.05; p = TRACK(q); d = norm(TRACK(q+.05)-TRACK(q-.05)); right = norm(np.cross(d, (0, 1, 0))); at = p+right*off[0]*(1+.25*np.sin(w*.8+i))+V(0, off[1]+14*np.sin(w*1.6+i*2), 0)-d*off[2]*(b < 12.5 or 1); at[1] = max(at[1], G(at)+95); R = fg.facing(d, roll=.25*np.sin(w*.9+i))@rot(150); kick = 130*np.sin(w*8+i*2)
            fg.axolotl(s, at, R, who, k, t+i*11, legs=(170+kick*.6, 170-kick*.6), arms=(120+kick, 120-kick), out=(120, 120), flutter=1.6, sun=.9, shadow=(h := at[1]-G(at)+160) < 760 and h or 0)
            for j in range(4): a = (w*.55+j*.25+i*.4) % 1; c = TRACK(q-a*.35); s.spot('*drop', c+right*off[0]+V(12*np.sin(j*9+w*4), 60+off[1]+260*a, 40*j)-d*off[2], 5+7*a, None, (214, 250, 255), 190*(1-a))
        natives(s, b, t, P, life)
        for j, x, y, z, k, ph in shoal:
            c = school(j, w+ph*.05); at = c+V(x*150, y*70, z*150)+V(20*np.sin(w*2+ph), 14*np.sin(w*1.7+ph*2), 0)
            if np.linalg.norm(at-eye) > 2700: continue
            v = norm(school(j, w+.1)-school(j, w-.1)); f = at-P; n = np.linalg.norm(f); at = at+f/n*max(0, 240-n); s.put('FISH', at, fg.facing(-v, roll=.2*np.sin(w+ph)), k*1.25, .5+.5*np.sin(w*13+ph), [(255, 226, 120), (255, 150, 110), (170, 220, 255), (255, 200, 236)][j])
        if b > 5.6: R = fg.facing(-dr, roll=.30*np.sin(b*1.7)); s.put('MANTA', ray, R, 1.25, .5+.5*np.sin(w*1.9)); s.shadow('MANTA', ray, R, 1.25, 1000)
        for i in range(26): p = V(((i*733) % 1700)-850, ((i*421+t*(.3+i % 3*.2)) % 900)-450, ((i*577) % 1500)-750)+C; s.spot('*glow', p, 7+i % 4*2, None, (200, 250, 240), 90)
        for x, y, q in WORDS:
            if x <= b < y: s.say(q)
