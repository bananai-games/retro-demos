"""The chase: two motorbikes on the high road behind the airship, and after them everybody else, on wheels."""
from director import *; import director, props, act1; from props import *; from town import lathe, box; import figures as fg
from act1 import NEON, SIZE, PINK, CYAN, AMBER, VIOLET
BARS = 14; WORDS = [(.5, 1.8, 'AFTER THAT LIGHT!'), (2.3, 3.7, 'THE WHOLE CITY SLIDES IN THE PAINT')]; OWN = ('road',)
WAX = Way(LIT | CHROME); RUBBER = Way(LIT); world.STILL |= {'TUNNEL', 'WALLS', 'CLOCK'}; LONG, SPEED = 3000, 2700
def pictures():
    n = 512; f = director.world.old.noise; y, x = np.mgrid[:n, :n]/n; l = 58+9*f(n, 51, .7)+6*f(n, 52, 1.6); a = np.dstack([l*.94, l*.96, l*1.12]); u = (x+.5) % 1-.5          # the middle of the road is at x = 0
    for at, w, dash in ((0, .009, 1), (.17, .006, 1), (-.17, .006, 1), (.40, .008, 0), (-.40, .008, 0)): k = np.clip((w-abs(u-at))*n*.7, 0, 1)*(np.clip((.28-abs((y*4) % 1-.5))*40, 0, 1) if dash else 1)*np.clip(.9+.16*f(n, 53, .8), .4, 1); a = a*(1-k[..., None])+np.array([(236, 230, 214), (255, 190, 70)][at == 0])*k[..., None]
    return dict(road=a.clip(0, 255))
def wheel(r, w, rim=(210, 216, 235)):
    """Round x, its middle at 0."""
    m = Mesh(); m.add(lathe([(r*.62, -w), (r*.93, -w), (r, -w*.6), (r, w*.6), (r*.93, w), (r*.62, w)], 22, RUBBER, (40, 40, 52))); [m.add(lathe([(r*.63, -w*.5*f), (.5, -w*.75*f)][::f] if f > 0 else [(r*.63, w*.5), (.5, w*.75)], 14, METAL, rim)) for f in (1, -1)]
    for i in range(5): b = Mesh(); [box(b, (-r*.05, y-1.5, r*.12), (r*.05, y+1.5, r*.6), METAL, rim) for y in (-w*.72, w*.72)]; m.add(b, R=rot(0, i*1024//5))
    return Mesh().add(m, R=rot(0, 0, 256))
def solids(S):
    act1.solids(S); [S.pop(n) for n in list(S) if n[:4] in ('UMBR', 'HOLE', 'LID') or n in ('HOUSE2', 'HOUSE4')]; W = (255, 255, 255); dark = (36, 34, 50)
    m = Mesh(); m.add(hull([(-112, 8, 66, 74), (-92, 20, 56, 84), (-40, 22, 44, 78), (0, 24, 34, 74), (34, 25, 36, 96), (62, 20, 48, 112), (80, 8, 66, 104)], WAX, W, 16)); m.add(hull([(-100, 15, 76, 88), (-40, 17, 74, 84), (6, 12, 72, 80)], SHINY, dark, 10)); m.add(pipe([(0, 40, 0), (14, 26, -30), (18, 28, -120)], [6, 7, 9], METAL)); m.add(pipe([(0, 40, 0), (-14, 26, -30), (-18, 28, -120)], [6, 7, 9], METAL))
    for f in (1, -1): m.add(pipe([(13*f, 112, 54), (13*f, 46, 96)], 4, METAL)); m.add(pipe([(0, 118, 50), (30*f, 124, 40), (44*f, 118, 26)], 4, METAL)); m.add(pipe([(12*f, 50, -40), (13*f, 44, -92)], 4, METAL))
    m.add(lathe([(.5, 8), (12, 6), (15, -4), (8, -12)], 14, Way(NOFOG), [(255, 250, 225)]*2+[(255, 220, 150), (90, 90, 120)]), V(0, 92, 82), rot(256)); m.add(lathe([(.5, 4), (8, 0)], 10, Way(NOFOG), (255, 40, 60)), V(0, 74, -112), rot(-256)); S['BIKE'] = m; S['WHEEL'] = wheel(44, 13)
    m = Mesh(); m.add(hull([(-168, 50, 46, 66), (-160, 72, 34, 84), (-110, 82, 26, 96), (-70, 84, 24, 92), (-20, 84, 24, 84), (40, 84, 24, 84), (100, 78, 26, 76), (150, 62, 30, 64), (164, 44, 40, 54)], WAX, W, 22, .55)); m.add(hull([(-104, 58, 60, 102), (-66, 62, 60, 97), (20, 60, 60, 90), (34, 50, 60, 86)], SHINY, (44, 34, 52), 14, .5))
    for f in (1, -1):
        m.add(lathe([(.5, 8), (13, 5), (16, -6)], 12, Way(NOFOG), (255, 246, 214)), V(48*f, 56, 152), rot(256)); m.add(lathe([(.5, 5), (12, 0)], 10, Way(NOFOG), (255, 36, 54)), V(52*f, 66, -164), rot(-256)); m.add(hull([(-150, 9, 84, 120), (-190, 5, 104, 136)][::-1], WAX, W, 10), V(66*f, 0, 0))
    box(m, (-62, 26, 156), (62, 40, 172), METAL); S['CAR'] = m; S['TYRE'] = wheel(38, 17); m = Mesh(); m.add(hull([(-120, 40, 90, 120), (-90, 60, 74, 136), (30, 60, 74, 126), (120, 50, 80, 110), (150, 30, 84, 100)], WAX, W, 18, .5)); box(m, (-24, 60, -130), (24, 76, 130), METAL, (150, 150, 170))
    for z in (-86, 92): m.add(pipe([(-120, 62, z), (120, 62, z)], 9, METAL)); [m.add(pipe([(100*f, 66, z), (44*f, 100, z*.8)], 7, SHINY, (255, 200, 60))) for f in (1, -1)]
    for f in (1, -1): m.add(pipe([(52*f, 126, 40), (52*f, 226, 6), (52*f, 226, -70), (52*f, 126, -110)], 6, METAL)); [m.add(lathe([(.5, 9), (14, 6), (17, -6)], 12, Way(NOFOG), (255, 246, 214)), V(x*f, 236, 10), rot(256)) for x in (18, 48)]
    m.add(pipe([(-52, 226, 6), (52, 226, 6)], 6, METAL)); S['BUGGY'] = m; S['BIG'] = wheel(66, 27, (255, 200, 60))
    m = Mesh()          # the road's edge, a piece 500 long, on both sides
    for f in (1, -1): x = 560*f; a, b = sorted((x, x+30*f)); box(m, (a, -60, -250), (b, 74, 250), Way(LIT, 'wall'), (150, 156, 190)); box(m, (a-4, 74, -250), (b+4, 84, 250), METAL, (120, 126, 160)); m.quad([(x-3*f, 40, 250*f), (x-3*f, 40, -250*f), (x-3*f, 56, -250*f), (x-3*f, 56, 250*f)], Way(NOFOG), (255, 70, 150) if f > 0 else (60, 190, 255))
    S['WALLS'] = m; m = Mesh(); A = np.linspace(-.06, np.pi+.06, 19); C = Way(LIT, 'cobble')
    m.grid([[V(np.cos(a)*580, np.sin(a)*450, z) for a in A] for z in (250, 90, -90, -250)], [[(190, 196, 230)]*19]*4, [[(j/18*5, z/300) for j in range(19)] for z in (250, 90, -90, -250)], C)
    m.grid([[V(np.cos(a)*560, np.sin(a)*434, z) for a in A] for z in (250, 222)], [[(255, 255, 255)]*19]*2, [[(0, 0)]*19]*2, Way(NOFOG)); m.f = [(a, c, b, h) for a, b, c, h in m.f] if np.cross(m.v[m.f[0][1]]-m.v[m.f[0][0]], m.v[m.f[0][2]]-m.v[m.f[0][0]])@(V(0, 100, 0)-m.v[m.f[0][0]]) < 0 else m.f; S['TUNNEL'] = m
    m = Mesh(); R = [(620, 0, 0), (620, 470, 0)]; [box(m, (a, 0, -40), (b, 640, 40), Way(LIT, 'brick'), (190, 196, 230)) for a, b in ((-1500, -570), (570, 1500))]; box(m, (-1500, 440, -40), (1500, 760, 40), Way(LIT, 'brick'), (190, 196, 230)); box(m, (-540, 470, 40), (540, 530, 50), Way(NOFOG), (255, 170, 50)); S['MOUTH'] = m
    m = Mesh(); [box(m, (a, 0, -14), (a+28, 560, 14), METAL, (140, 146, 180)) for a in (-590, 562)]; box(m, (-590, 520, -16), (590, 560, 16), METAL, (140, 146, 180)); S['GANTRY'] = m
    m = Mesh(); m.quad([(-260, 0, 0), (260, 0, 0), (260, 170, -520), (-260, 170, -520)], Way(LIT, 'sail'), (255, 255, 255), ((0, 2), (2, 2), (2, 0), (0, 0))); [m.quad([(x, 0, 0), (x, 170, -520), (x, 0, -520), (x, 0, -520)][::f], METAL, (150, 156, 190)) for x, f in ((260, -1), (-260, 1))]; S['RAMP'] = m
    m = S.pop('TOWER'); g = Way(NOFOG); [m.add(b, V(0, 1280, 230), rot(0, 0, a)) for b, a in ((lathe([(9, -10), (6, 92)], 5, g, (40, 20, 60)), 60), (lathe([(9, -10), (7, 62)], 5, g, (40, 20, 60)), -220))]; S['CLOCK'] = m
IN, OUT_ = 6.2, 10.2
def play(s, first=0, last=1 << 30):
    r = np.random.default_rng(23); HOUSE = [(int(r.choice((0, 1, 3))), r.uniform(0, 260), int(r.integers(10)), r.uniform(130, 420)) for _ in range(400)]
    for t in range(first, last):
        b, w = t/BAR, t/60; u = lambda a, c: ease((b-a)/(c-a)); lin = lambda a, c: (b-a)/(c-a); D = SPEED*w; base = np.floor(D/LONG)*LONG; z = base-D; jump = np.clip((b-12.45)/1.75, 0, 1); inside = IN < b < OUT_; shot = sum(b >= q for q in (2.0, 4.0, 6.4, 8.4, 10.2, 12.1)); K = lambda q: -SPEED*(q-b)*BAR/60+z      # K: where the road's point is that is reached at bar q
        fly = 170*np.clip((b-12.29)/.16, 0, 1)+900*jump*(1-jump*.72) if b > 12.29 else 0; wa, wb = 46*np.sin(w*1.7), 52*np.sin(w*1.4+2); A, B = V(-120+wa, fly, z), V(120+wb, fly*.94, z+90*np.sin(w*.8)+30); sun, key = norm(V(.42, .60, .66)), np.array((.86, .90, 1.2)); wide = 520; at = V(0, 60, z); roll = 0
        if shot == 0: k = u(0, 1.9); eye, see = V(-40+260*k, 40+36*k, z-1300*(1-k)-300), V(0, 96, z); wide = 480
        elif shot == 1: k = lin(2, 4); eye, see = V(-430+40*k, 92+20*np.sin(k*3), z-190+300*k), V(-60, 92, z+30-40*k); wide = 360; roll = -.05
        elif shot == 2: eye, see = V(70*np.sin(w*.7), 210-20*lin(4, 6.4), z-470), V(0, 96, z+330); wide = 700; at = V(0, 60, z+300); sun = norm(V(.42, .62, -.66))
        elif shot == 3: eye, see = V(60*np.sin(w*.9), 150+30*np.sin(w*.6), z+560-60*lin(6.4, 8.4)), V(0, 190, z-900); roll = .06*np.sin(w*1.1); at = V(0, 60, z+60)
        elif shot == 4: eye, see = V(390-60*lin(8.4, 10.2), 120, z-330+120*lin(8.4, 10.2)), V(-30, 92, z+110); wide = 460
        elif shot == 5: eye, see = V(-420+180*lin(10.2, 12.1), 330-150*u(10.4, 12.1), z+760-120*lin(10.2, 12.1)), V(30, 150, z-520); wide = 760
        else: q = u(12.1, 13.2); eye, see = V(300-190*q, 70+fly*.93, z+400+190*q), V(0, 150+fly*1.0+30*q, z-160-500*q); at = V(0, fly, z); wide = 420; roll = .07*q
        car = V(-250+60*np.sin(w*1.3), 0, z+900-560*u(4.1, 5.4)+1300*u(10.8, 11.8)); car2 = V(250+50*np.sin(w*1.1+1), 0, z+1500-820*u(4.4, 5.9)+900*u(6.6, 7.6)); bump = max(0, np.sin((b-8.4)*np.pi*2.2))*(8.4 < b < 10.2); bug = V(330-70*bump, 0, z+1500-1220*u(7.0, 8.2)-120*u(8.4, 9)+900*u(9.7, 10.2)) if b < 10.4 else V(-60, 0, z+1000-300*u(10.4, 11.5)); B = B-V(50*bump, 0, 0); air = V(90*np.sin(w*.8), 330+24*np.sin(w*1.5)+(110+500*u(11.8, 13.6))*(b > OUT_), z-1500-300*np.sin(w*.4)-2600*u(12.3, 14))
        flat_ = np.array((.25, .22, .38)); lamps = [(car+V(0, 90, -300), 460, np.array((1, .9, .6))*.7)] if shot == 2 else [(A+V(-420, 260, -120), 760, np.array((.75, .62, .95)))] if shot == 1 else []
        n0 = int(D//1000)
        for i in range(n0-2, n0+6):
            q = -i*1000.+base; j = i % 6
            if K(IN) > q > K(OUT_): lamps += [(V(0, 380, q), 900, np.array([PINK, CYAN, VIOLET][i % 3])*1.5)]
            else: lamps += [(V((-1)**i*440, 300, q), 700, np.array((1, .82, .5))*.9)]
        white = max(0, 1-b*2.2, ease((b-13.55)/.42)); s.row(eye, see, sun, key*(.55 if inside else 1), flat_, flat_*.7, (40, 26, 72) if not inside else (30, 18, 56), (1100, 6800), at, wide, lamps, w, .5*(not inside), .75, .45, .62, (0, 0, 0, white) if b < 5 else (.95, .9, 1, white), roll, ground='road', tile=1/1000, bump=9, skyv=(.34, .15, 1/1500, 0))
        inside or (s.put('NIGHT', s.eye), s.put('FAR', V(s.eye[0], -300, s.eye[2]), plain=1)); T = V(0, -500, z-5600+2600*u(12, 14)); b > OUT_-.3 and (s.put('CLOCK', T, rot(0), 1.9, plain=1), s.glow(T+V(0, 1280*1.9, 460), 8, (140, 220, 255), 120))
        for i in range(int(D//500)-3, int(D//500)+13):
            q = -i*500.+base; tun = K(IN) > q > K(OUT_)
            if tun: s.put('TUNNEL', V(0, 0, q), c=tuple(255*np.minimum(1, np.array([PINK, CYAN, VIOLET][i//2 % 3])*.55+.45)))
            else: s.put('WALLS', V(0, 0, q))
        for q in (K(IN), K(OUT_)): abs(q-z) < 7000 and s.put('MOUTH', V(0, 0, q), rot(0, 0) if q == K(IN) else rot(0, 512))
        for i in range(int(D//440)-2, int(D//440)+15):
            q = -i*440.+base
            if K(IN)+300 > q > K(OUT_)-300: continue
            for f in (0, 1): k, far, g, h = HOUSE[(i*2+f) % 400]; X = 660+far*(q > K(IN) or q < K(OUT_)-900)+(1-f)*30; s.put(f'HOUSE{k}', V(X*(1 if f else -1), -520, q), rot(0, 512*f), 1, 0, (140, 140, 166), plain=1); g_ = (g+i) % 10; p = V((600 if f else -600), 210+h*.5, q); (i+f) % 2 and (s.put(f'SIGN{g_}', p, np.eye(3), 1.25, last=1), s.glow(p, 3.6, tuple(255*x for x in NEON[g_]), 60))
        for i in range(n0-1, n0+7):
            q = -i*1000.+base; f = (-1)**i
            if K(IN) > q > K(OUT_): continue
            s.put('LAMP', V(530*f, 0, q), rot(0, 512*(f > 0))); s.glow(V(446*f, 322, q), 2, (255, 214, 150), 170); i % 3 == 0 and b < 11.6 and (s.put('GANTRY', V(0, 0, q-500)), s.put(f'SIGN{(i//3) % 10}', V(-250, 460, q-480), np.eye(3), 1.3, last=1), s.put('SIGN9', V(260, 460, q-480), rot(0, 0, 256), 1.2, last=1))
        b > 12 and s.put('RAMP', V(0, 0, K(12.29)+0))
        # the bikes, with two friends on each
        for n, (p, c, who_, ph) in enumerate(((A, (255, 96, 170), ('pink', 'gold'), 0), (B, (70, 190, 255), ('blue', 'plum'), 2))):
            v = (np.cos(w*1.7)*46*1.7 if n == 0 else np.cos(w*1.4+2)*52*1.4); tilt = np.clip(-v*.0035, -.5, .5); nose = .30*(jump > 0)*(1-2.1*jump)+.16*(12.29 < b < 12.45); R = look(norm(V(v*.0012, nose, -1)), roll=tilt); R = R@rot(0, 0, 0); o = p+V(0, 2*np.sin(w*31+n), 0); s.put('BIKE', o, R, 1.05, 0, c)
            for zz, y in ((94, 44), (-94, 44)): s.put('WHEEL', o+R@V(0, y-1, zz)*1.05, R@rot(w*7600 % 1024), 1.05)
            for i, f in enumerate(who_): h = 128+13*i; g = 90*np.sin(w*5+i); cheer = i == 1 and (b < 6 or b > 12.3); fg.axolotl(s, o+R@V(0, h, -8-66*i)*1.05, R@rot(18-14*i+6*np.sin(w*4+i), 26*np.sin(w*1.7+i)*i), f, .92, w*60+i*13, legs=(170, 170), arms=((180, 180) if i == 0 else (300+g, 190) if cheer else (170, 170)), out=(20, 20) if i == 0 else (90 if cheer else 30, 30), flutter=2.2, tail=70*np.sin(w*9+i))
            l = o+R@V(0, 92, 96)*1.05; s.glow(l, 1.7, (255, 246, 220), 220); s.shaft(l, R@V(0, -.13, 1), 150, 620, 70, (255, 240, 205)); s.shaft(o+R@V(0, 76, -116), (0, 0, 1), 26, 520, 170, (255, 40, 84)); s.put('*glow', V(l[0], 4, l[2]-520), rot(-256), 4.2, 1, (255, 240, 200), 90*(fly < 5))
        if b < 13.7: X = look(norm(V(-.10*np.cos(w*.8), -.06, 1 if shot in (3, 5) else -1)), roll=.10*np.sin(w*1.2)); l = props.airship(s, air, X, 2.0, w); s.glow(l, 4, (255, 232, 170), 200); s.glow(l, 11, (255, 190, 120), 50)
        for i in range(22 if shot in (3, 5, 6) else 0): q = (w*.9+i/22) % 1; s.glow(l+V(np.sin(i*2.4+w)*200*q, np.cos(i*1.7+w)*160*q-60*q, 1500*q), 1.5*(1-q)+.4, tuple(255*x for x in NEON[i % 10]), 210*(1-q))
        # and who comes after them
        def drive(p, c, crew, v, k=1.15, name='CAR', tyre='TYRE', axles=((74, 38, 104), (74, 38, -108)), spin=0):
            R = look(V(v*.0014, 0, -1))@rot(0, 1024*spin, 0); o = p+V(0, 2.5*np.sin(w*27+p[0]), 0); s.put(name, o, R, k, 0, c); [s.put(tyre, o+R@V(x*f, y, z_)*k, R@rot(w*8800 % 1024), k) for x, y, z_ in axles for f in (1, -1)]
            for n, x, y, zz, kk in crew: who(s, n, o+R@V(x, y+4*abs(np.sin(w*6+x)), zz)*k, R@rot(0, 40*np.sin(w*3+x), 30*np.sin(w*5+x)), kk*k, swing(w*8+x), 1500)
            for f in (1, -1): l = o+R@V(*((48*f, 56, 160) if name == 'CAR' else (34*f, 236, 24)))*k; s.glow(l, 1.4, (255, 240, 200), 200); s.shaft(l, R@V(0, -.12, 1), 120, 460, 46, (255, 240, 205))
        if 4 < b < 12:
            sp = 3*u(10.6, 12)
            drive(car, (255, 74, 74), (('crab', -6, 142, -30, .95),), 50*np.cos(w*1.3), spin=sp); drive(car2, (150, 100, 255), (('octopus', -4, 140, -20, .85), ('star', 0, 98, -178, .55)), 40*np.cos(w*1.1+1)); b < 7.6 and [who(s, n, q+V(x, 330+16*np.sin(w*2+x), 110), look(V(0, 0, -1), roll=.2*np.sin(w*2+x)), .8, swing(w*5+x), 1500) for n, q, x in (('puffer', car, -20), ('jelly', car2, 20))]
            for i in range(3 if b < 10.2 else 0): q = V((-420, 40, 440)[i]+40*np.sin(w*2+i), 62+34*abs(np.sin(w*7+i)), z+(620, 760, 900)[i]-(60 if shot == 2 else 330)*u(5, 8.8)); s.put('urchin', q, look(V(0, 0, -1))@rot(w*2600 % 1024), .95, swing(w*8+i))
        if 6.9 < b < 12: drive(bug, (255, 214, 60), (('hunter', 0, 176, -30, .95), ('cuttle', 0, 150, -112, .5)), 0, 1.1, 'BUGGY', 'BIG', ((118, 66, 92), (118, 66, -86)))
        if bump > .5: [s.glow(bug+V(-150, 70+40*np.sin(i*2.3+w*30), 60*np.cos(i*1.9+w*21)), .5, (255, 220, 120), 255) for i in range(12)]
        [s.say(x, min(1, (b-q0)*7, (q1-b)*7)) for q0, q1, x in WORDS if q0 <= b < q1]
