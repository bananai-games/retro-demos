"""The city of neon in the rain: a wet street at night that shows all its signs again, upside down; four friends run along it under
their umbrellas, and everybody who lives there comes out."""
from director import *; import director, props
from town import lathe, box
BARS = 14; WORDS = [(.5, 1.6, 'A NIGHT IN AXO CITY'), (2.2, 3.7, 'EVERY POINT HAS ITS OWN LIGHT'), (11.5, 12.6, 'SOMEBODY IS STEALING THE LIGHT!')]
PINK, CYAN, AMBER, LIME, VIOLET, RED = (1, .20, .58), (.12, .80, 1), (1, .62, .14), (.42, 1, .36), (.66, .32, 1), (1, .2, .2); NEON = [AMBER, CYAN, PINK, LIME, RED, VIOLET, CYAN, PINK, LIME, AMBER]; SIZE = [(256, 128), (64, 256), (64, 256), (256, 64), (128, 64), (256, 128), (128, 128), (256, 128), (128, 128), (128, 128)]
PLAIN_, METAL, GLOWS = Way(LIT), Way(LIT | WET, 'metal'), Way(0, 'panes'); world.STILL |= {'NIGHT', 'FAR', 'HOLE', *(f'HOUSE{k}' for k in range(5))}; FRONT, EACH, END, TOWER = 470, 420, -5300, V(0, 0, -6900)
def pane(m, a, u, v, i, how=GLOWS, c=(255, 255, 255)): x, y = i % 4/4, i//4/4; m.quad([a, a+u, a+u+v, a+v], how, c, ((x+.012, y+.238), (x+.238, y+.238), (x+.238, y+.012), (x+.012, y+.012)))
def building(k, r):
    """Its front looks along x, at 0; it is as wide as EACH, along z."""
    m = Mesh(); h = (760, 1080, 620, 1320, 900)[k]; W = Way(LIT, ('brick', 'wall', 'brick', 'metal', 'wall')[k]); c = ((255, 214, 220), (190, 200, 236), (214, 226, 255), (170, 186, 220), (238, 206, 240))[k]; e = EACH/2-4; box(m, (-300, 196, -e), (0, h, e), W, c, 1/240); box(m, (-300, 0, -e), (-26, 196, e), W, tuple(q*.6 for q in c), 1/240)
    box(m, (-26, 176, -e), (12, 200, e), METAL, (150, 156, 180), 1/200); box(m, (-300, h, -e-6), (10, h+22, e+6), METAL, (120, 124, 150), 1/200); box(m, (-300, -20, -EACH/2), (150, 12, EACH/2), Way(LIT | WET, 'cobble'), (255, 255, 255), 1/260)
    for z0, z1, i in ((-e+22, -e+150, 0), (-e+160, -e+270, 1), (-e+290, e-16, 7)): pane(m, V(-24, 22, z1), V(0, 0, z0-z1), V(0, 146, 0), i); box(m, (-26, 12, z1), (-14, 176, z1+8), METAL, (110, 114, 140))
    n, story = 4, 118
    for q in range(int((h-250)//story)):
        for j in range(n):
            z = (j+.5)/n*EACH-EACH/2; y = 236+q*story; i = int(r.integers(16)); pane(m, V(2, y, z+33), V(0, 0, -66), V(0, 76, 0), i); box(m, (0, y-8, z-39), (13, y, z+39), PLAIN_, tuple(v*.7 for v in c)); r.random() < .22 and box(m, (0, y-34, z-24), (34, y-8, z+20), METAL, (190, 196, 210), 1/90)
    if k % 2: box(m, (-26, 168, -e+10), (66, 180, e-10), Way(LIT, 'sail'), (255, 230, 240), 1/70)
    else: m.add(lathe([(60, h+22), (60, h+150), (66, h+152), (.5, h+190)], 12, METAL, (150, 130, 130), (6, 1/90)), V(-130, 0, 60*(1-k)))
    for z in (-e+8, e-12): m.add(lathe([(6, 0), (6, h)], 6, METAL, (120, 124, 146)), V(8, 0, z))
    return m
def shared(S):
    """What more than one scene uses."""
    for i in range(7): m = S[f'LETTER_{i}']; m.f = [(a, b, c, Way(NOFOG)) for a, b, c, _ in m.f]
    m = lathe([(24, -4), (26, 20), (26, 44)], 14, Way(LIT | WET, 'moray'), k=(1, 1/120)); m.v = [V(p[0], p[2], -p[1]) for p in m.v]; m.n = [V(n[0], n[2], -n[1]) for n in m.n]; S['NECK'] = m; S['*ray'] = m = Mesh(); m.quad([(-64, -64, 0), (64, -64, 0), (64, 64, 0), (-64, 64, 0)], Way(ADD | NOFOG | CLAMP, 'ray')); props.shared(S)
    for n in ('BUBBLE', 'GREAT'): S[n].f = [(a, b, c, Way(GLASS, 'glassy')) for a, b, c, _ in S[n].f]; S[n].t = [(norm(p)[0]*.5+.5, .5-norm(p)[1]*.5) for p in S[n].v]
def solids(S):
    r = np.random.default_rng(31)
    for k in range(5): S[f'HOUSE{k}'] = building(k, r)
    for i, (w, h) in enumerate(SIZE):
        m = Mesh(); w, h = w*.9, h*.9; how = Way(ADD | NOFOG | CLAMP, f's{i}'); box(m, (-w/2+4, -h/2+4, -5), (w/2-4, h/2-4, 5), METAL, (44, 44, 62), 1/200)
        if i in (3, 7, 8, 9): m = Mesh()
        for f in (1, -1): P = [(-w/2*f, -h/2, 7*f), (w/2*f, -h/2, 7*f), (w/2*f, h/2, 7*f), (-w/2*f, h/2, 7*f)]; m.quad(P, how)
        S[f'SIGN{i}'] = m
    for n, a, b in (('pink', (255, 120, 180), (255, 240, 246)), ('blue', (70, 170, 255), (232, 246, 255)), ('gold', (255, 190, 50), (255, 250, 226)), ('plum', (170, 100, 240), (246, 234, 255))):
        m = Mesh(); N = 24
        for f in (1, -1): K = [[m.point((np.cos(q)*R, 44*(1-(R/92)**2)-(4 if j == 4 and (i % 3) else 0)-(2 if f < 0 else 0), np.sin(q)*R), tuple((.55 if f < 0 else 1)*x for x in (a if (i//3) % 2 else b))) for i, q in enumerate(np.linspace(0, 2*np.pi, N+1))] for j, R in enumerate((.5, 30, 56, 78, 92))]; [m.four(*((K[j][i], K[j][i+1], K[j+1][i+1], K[j+1][i])[::f]), Way(LIT | WET)) for j in range(4) for i in range(N)]
        m.add(lathe([(2.4, -76), (2.4, 50), (.5, 60)], 6, METAL, (230, 230, 240))); S['UMBRELLA_'+n] = m
    m = Mesh(); m.add(lathe([(16, 0), (12, 20), (7, 34), (6, 330), (9, 340)], 9, METAL, (120, 126, 150))); box(m, (-6, 334, -7), (96, 344, 7), METAL, (120, 126, 150)); m.add(lathe([(26, 330), (20, 338), (.5, 340)], 12, METAL, (120, 126, 150)), V(84, 0, 0)); m.add(lathe([(.5, 324), (24, 330)], 12, Way(NOFOG), (255, 240, 210)), V(84, 0, 0)); S['LAMP'] = m
    m = Mesh(); m.add(lathe([(96, 0), (96, 6), (84, 8), (80, 3), (.5, 3)], 24, METAL, [(150, 156, 176)]*3+[(8, 8, 14)]*2, (6, 1/90))); S['HOLE'] = m; S['LID'] = lathe([(80, 0), (80, 9), (60, 12), (58, 9), (.5, 9)], 24, METAL, (170, 176, 196), (6, 1/60))
    m = Mesh(); q = 210; box(m, (-q, 0, -q), (q, 1500, q), Way(LIT, 'brick'), (190, 200, 240), 1/260); box(m, (-q-30, 0, -q-30), (q+30, 90, q+30), METAL, (150, 156, 190), 1/200); box(m, (-q-26, 1500, -q-26), (q+26, 1540, q+26), METAL, (150, 156, 190), 1/200); m.add(lathe([(150, 1540), (120, 1700), (40, 1840), (6, 1960), (.5, 2140)], 12, METAL, (190, 150, 230), (6, 1/200)))
    for y in range(150, 1400, 130):
        for x in (-130, -44, 42, 128): pane(m, V(x-32, y, q+3), V(64, 0, 0), V(0, 86, 0), int(r.integers(16)))
    m.add(lathe([(.5, 0), (118, 0), (126, -8)], 32, Way(NOFOG), [(150, 236, 255), (90, 200, 255), (255, 80, 170)]), V(0, 1280, q+14), rot(256)); S['TOWER'] = m
    S['NIGHT'] = dome([(-90, (30, 20, 54)), (0, (98, 52, 120)), (6, (70, 40, 110)), (20, (34, 26, 80)), (50, (15, 14, 46)), (90, (8, 8, 30))], norm(V(0, .1, -1)), (150, 60, 140), .5, 16); S['NIGHT'].f = [(a, c, b, h) for a, b, c, h in S['NIGHT'].f]
    m = Mesh()          # the rest of the city, far away
    for i in range(90):
        a = i*2*np.pi/90+r.uniform(-.03, .03); R = r.uniform(9000, 13000); w, h = r.uniform(240, 520), r.uniform(900, 3300); d = V(np.sin(a), 0, np.cos(a)); s = V(np.cos(a), 0, -np.sin(a)); p = d*R; k = r.uniform(.5, 1); c = tuple(k*q for q in (66, 46, 104)); m.quad([p+s*w-V(0, 200, 0), p-s*w-V(0, 200, 0), p-s*w+V(0, h, 0), p+s*w+V(0, h, 0)], Way(NOFOG), c)
        for _ in range(9): x, y = r.uniform(-.8, .8)*w, r.uniform(.12, .94)*h; q = p*.996+s*x+V(0, y, 0); g = [(255, 200, 120), (120, 210, 255), (255, 110, 190)][r.integers(3)]; m.quad([q+s*30-V(0, 34, 0), q-s*30-V(0, 34, 0), q-s*30+V(0, 34, 0), q+s*30+V(0, 34, 0)], Way(NOFOG), tuple(.75*v for v in g))
    S['FAR'] = m
Y_ = V(0, 1, 0); BACK, AHEAD = np.eye(3), rot(0, 512)
def plan():
    """Which house stands where, and its signs: (which, where, how turned, how big, from which bar it is lit)."""
    r = np.random.default_rng(17); H, Q = [], []; N = int((900-END)//EACH)
    for side in (-1, 1):
        last = -1
        for i in range(N):
            k = int(r.choice([q for q in range(5) if q != last])); last = k; z = 900-EACH*(i+.5); R = BACK if side < 0 else AHEAD; H.append((k, V(side*FRONT, 0, z), R)); on = .12+.05*i+.06*(side > 0)
            a = int(r.choice([1, 2, 6, 8, 9])); w, h = SIZE[a]; Q.append((a, V(side*(FRONT-w*.45-16), 340+r.uniform(0, 90), z+r.uniform(-60, 60)), np.eye(3), 1, on))         # across the street, seen by who comes along
            b = int(r.choice([0, 3, 5, 7, 4])); Q.append((b, V(side*(FRONT-14), 262+r.uniform(0, 20), z+r.uniform(-40, 40)), rot(0, 256*-side), 1, on+.04))
    return H, Q
HOUSES, SIGNS = plan(); Zf = lambda b: 1000-800*min(b, 6.0)-800*np.clip(b-6.9, 0, .6); LANE = [('pink', -95, 0), ('blue', 95, 60), ('gold', -190, 190), ('plum', 190, 230)]; Zm = Zf(6.0)-430; Zk = Zf(9)-520
GONE = lambda z, b: b > (11.3+(900-z)/2480 if z > -2300 else 12.62+(-2300-z)/3400)          # the lights go off behind them, one after the other
def play(s, first=0, last=1 << 30):
    for t in range(first, last):
        b, w = t/BAR, t/60; z = Zf(b); near = lambda a, c: a <= b < c; beat = b*4*np.pi; flash = sum(max(0, 1-(b-q)*9)*(b >= q) for q in (8.62, 8.78, 9.32)); shot = sum(b >= q for q in (1.55, 4.0, 5.85, 7.1, 8.5, 9.55, 11, 12.62)); K = [(0, 0)]; sun, key, wide, muffle = norm(V(.52, .56, .64)), np.array((.88, .92, 1.20)), 700, 0; u = lambda a, c: ease((b-a)/(c-a)); lin = lambda a, c: (b-a)/(c-a)
        if shot == 0: eye, see = V(-14+14*lin(0, 1.55), 24+50*u(.3, 1.55), 760-420*lin(0, 1.55)), V(30, 150-30*u(0, 1.5), -1500); at = V(0, 0, 200)
        elif shot == 1: g = -.55+1.1*u(1.6, 3.95); eye, see = V(np.sin(g)*520, 74+70*u(1.6, 3.0), z-np.cos(g)*470), V(0, 92, z+70); sun = norm(V(-.46, .46, -.76)); at = V(0, 0, z+80); wide = 460
        elif shot == 2: eye, see = V(-210+330*u(4, 5.85), 300-120*lin(4, 5.85), z-560), V(0, 70, z+300); sun = norm(V(.50, .50, -.70)); at = V(0, 0, z+330); wide = 820
        elif shot == 3: eye, see = V(-300+70*u(5.9, 7.1), 150-20*u(5.9, 7), Zm+560-60*lin(5.9, 7.1)), V(36, 128, Zm+60); at = V(0, 0, Zm+150); wide = 520; sun = norm(V(-.60, .52, .60))
        elif shot == 4: eye, see = V(330-240*u(7.1, 8.5), 360-60*lin(7.1, 8.5), Zk+1010-130*lin(7.1, 8.5)), V(-40, 330+20*u(7.2, 8.4), Zk); at = V(0, 0, Zk+200); wide = 760
        elif shot == 5: eye, see = V(-620+320*lin(8.5, 9.55), 60, TOWER[2]+1560), V(0, 690+30*lin(8.5, 9.55), TOWER[2]); at = TOWER+V(0, 200, 300); wide = 1000
        elif shot == 6: q = u(9.55, 11); eye, see = V(-200*(1-q), 76+50*q, TOWER[2]+1560+300*q), V(0, 262, TOWER[2]+500); at = TOWER+V(0, 0, 720); wide = 820
        elif shot == 7: Zt = -1000-760*(b-11); eye, see = V(150-120*u(11, 12.6), 96-20*u(11, 12.6), Zt-470), V(0, 190+50*u(11, 11.8), Zt+300); at = V(0, 0, Zt+120); wide = 600; sun = norm(V(.50, .60, -.62))
        else: Zt = -2500; eye, see = V(-90+90*u(12.6, 14), 74, Zt+430-50*lin(12.6, 14)), V(0, 250+30*u(12.6, 13.4), Zt-300); at = V(0, 0, Zt); wide = 560; sun = norm(V(.40, .50, .74))
        lit = [q for q in SIGNS if not GONE(q[1][2], b) and b >= q[4] and not (q[4] < b < q[4]+.12 and t % 5 < 2)]; lamps = [(p, 520, np.array(NEON[i])*1.25) for i, p, *_ in lit if abs(p[2]-at[2]) < 900]
        dark = u(11.3, 13.4)
        if shot in (5, 6): lamps += [(TOWER+V(-560, 330, 700), 1100, np.array(PINK)*.9), (TOWER+V(560, 330, 700), 1100, np.array(CYAN)*.9), (TOWER+V(0, 480, 900), 900, np.array(VIOLET)*.8)]
        CR = V(0, 160, Zk) if shot < 5 else TOWER+V(-430, 104, 620); kc = 2.6 if shot < 5 else 1.75; air = V(-250+40*np.sin(w*.9), 610+22*np.sin(w*1.6), Zk+20) if shot < 5 else TOWER+V(720+30*np.sin(w*.8), 610+20*np.sin(w*1.3), 420); beam_to = CR+V(0, 60*kc, 10)
        if shot > 6:
            steal = norm(V(.12*np.sin(w), -.42 if shot == 7 else -.16, -1 if shot == 7 else 1)); ka = 1.15+.25*u(11.2, 13.4); air = V(60*np.sin(w*1.1), 470+20*np.sin(w*1.7), Zt+520-160*lin(11, 12.6)) if shot == 7 else V(70*np.sin(w*.9), 330+420*u(13.2, 14)+16*np.sin(w*1.6), Zt-560-900*u(13.2, 14)); SX = look(steal, roll=.08*np.sin(w*1.3)); lure = air+SX@LURE*ka; lamps = [(lure-V(0, 60, 0), 900+500*dark, np.array((1.5, 1.35, .95))*(.6+.6*dark))]+lamps
        if shot == 4: lamps = [(beam_to+V(0, 190, 150), 620, np.array((1.5, 1.45, 1.2)))]+lamps
        low, high = np.array((.13, .09, .20)), np.array((.17, .16, .33)); s.row(eye, see, sun, key*(1+2*flash)*(1-.5*dark), high*(1+flash)*(1-.4*dark), low*(1-.4*dark), mix(mix((58, 34, 88), (170, 170, 220), flash*.4), (18, 14, 40), dark), (900, 7600), at, wide, lamps, w, 1, 1, .5 if shot < 7 else .28, .55+.3*flash, (0, 0, 0, max(0, 1-b*2.4, (b-13.72)/.28)), muffle=muffle)
        s.put('NIGHT', s.eye, plain=0); s.put('FAR', V(s.eye[0], 0, s.eye[2]))
        for k, p, R in HOUSES: s.put(f'HOUSE{k}', p, R, 1, 0, (62, 62, 92) if GONE(p[2], b) else (150, 150, 168))
        for i, p, R, k, on in SIGNS:
            if np.linalg.norm(p-s.eye) > 4200: continue
            y = any(q[1] is p for q in lit); y and s.put(f'SIGN{i}', p, R, k, 0, plain=0, last=1); y and s.glow(p, 3.4, tuple(255*q for q in NEON[i]), 62)
            if shot > 6 and GONE(p[2], b+.10) and not GONE(p[2], b-.28): props.stream(s, p, lure, w, tuple(255*q for q in NEON[i]), 9, 1.3, late=i*.13+on)
        for i in range(12):
            q = V(-330 if i % 2 else 330, 12, 700-i*520); s.put('LAMP', q, BACK if i % 2 else AHEAD, plain=0); GONE(q[2], b) or s.glow(q+V(84 if i % 2 else -84, 322, 0), 1.7, (255, 224, 180), 150)
        s.put('TOWER', TOWER)
        def umbrella(n, p, d, i, turn=0): s.put('UMBRELLA_'+n, p, look(d)@rot(24+10*np.sin(w*5+i), w*70*turn, 12*np.sin(w*3+i)), 1.05)
        def splash(p, k): q = (w*3.5+k) % 1; [s.put('*drop', p+V(np.cos(a+k)*46*q, 6+46*q*(1-q)*2, np.sin(a+k)*46*q), s.R.T, .045*(1-q)+.02, 1, (190, 214, 255), 190*(1-q)) for a in np.arange(5)*1.257]
        if shot < 6:
            for i, (n, x, dz) in enumerate(LANE):
                p = V(x*.8, 0, z+dz*.75)
                if 6.0 < b < 6.9: scared(s, n, p, V(0, 0, -1), w, i)
                elif 7.5 < b: scared(s, n, p, V(0, 0, -1), w, i)
                else: runs(s, n, p, V(0, 0, -1), w, i); splash(p+V(0, 0, 30), i*.3); splash(p+V(20, 0, 50), i*.3+.5)
                umbrella(n, p+V(36, 178+10*abs(np.cos(w*11+i*1.7))*(b < 6), 6), V(0, 0, -1), i)
            if 3.6 < b < 6.2:
                for i, n in enumerate(ENEMIES):
                    k = u(3.7+i*.05, 4.3+i*.05); x = (-250, 0, 250)[i % 3]+30*np.sin(w*1.3+i); q = V(x, 0, z+520+(i//3)*230+(1-k)*700); hop = abs(np.sin(w*5.6+i*.9))*46; up = 70 if n in ('jelly', 'puffer') else 0; who(s, n, q+V(0, 66+hop+up, 0), look(V(-x*.0008, 0, -1), roll=.14*np.sin(w*5.6+i)), 1.12, swing(w*8+i), 1500); hop < 14 and not up and splash(q, i*.21)
            if 5.7 < b < 8.5:
                q = V(0, 0, Zm); j = u(6.12, 6.36)*(1-u(7.0, 7.3)); s.put('HOLE', q); a = u(6.10, 6.6); s.put('LID', q+V(190*a, 6+330*4*a*(1-a)*.5, -40*a), rot(1024*a*1.5, 0, 200*a))
                if j > .01:
                    d = norm(V(.42, -.10+.07*np.sin(w*3), 1)); X = look(d, roll=.16*np.sin(w*2.3)); k = 2.1; h = q+V(26*np.sin(w*2), -170+345*j+9*np.sin(w*4), 60*j); who(s, 'moray', h, X, k, swing(w*7), 3000)
                    n_ = 13; A, B, C = h-X@V(0, 8, 30)*k, h-X@V(0, -10, 100)*k, q+V(0, 60, -26); D = q-V(0, 260, 0); body = [A*(1-v)**3+B*3*v*(1-v)**2+C*3*v*v*(1-v)+D*v**3 for v in np.linspace(0, 1, n_)]; director.neck(s, body, k)
        if 7.0 < b < 11 and shot != 5:
            r_ = look(V(.10*np.sin(w*1.1), 0, 1), roll=.05*np.sin(w*4)); who(s, 'kingcrab', CR+V(0, 9*abs(np.sin(w*4)), 0), r_, kc, swing(w*(6+5*(shot == 4))), 6000)
            f = norm(V(.30, -.20, 1) if shot < 5 else V(-.42, -.12, 1)); X = look(f, roll=.10*np.sin(w*1.2)); k = 1.75 if shot < 5 else 1.6; l = props.airship(s, air, X, k, w); s.glow(l, 5.2, (255, 232, 170), 235)
            if shot == 4: g = beam_to-l; L = np.linalg.norm(g); s.shaft(l, g, 250, L, 170, (255, 238, 190)); s.put('*glow', beam_to+V(0, 26, 40), s.R.T, 4.4, 1, (255, 236, 190), 90)
            else: g = V(-300*np.sin(w*.9), -l[1], 260); L = np.linalg.norm(g); s.shaft(l, g, 230, L, 120, (255, 238, 190)); s.put('*glow', V(l[0]+g[0], 3, l[2]+g[2]), rot(-256), 4, 1, (255, 236, 190), 120)
        if shot in (5, 6):
            T = TOWER+V(0, 700+190*(shot == 6), 190); R = look(V(.12*np.sin(w), -.26, 1), roll=.08*np.sin(w*1.4))
            for _ in kraken(s, T, R, 3.6, w, 610+190*(shot == 6), wide=170, curl=.55, wild=.55, reach=2.6, rise=1.): pass
        if flash > .05: s.put('*bolt', V(-1100 if b < 8.7 else 1050, 2150, TOWER[2]-2600), s.R.T, 30, 1, (214, 224, 255), 255*min(1, flash*1.6))
        if shot == 6:
            c = TOWER+V(0, 0, 760)
            for i, (n, x) in enumerate((('gold', -210), ('pink', -72), ('blue', 72), ('plum', 210))): cheers(s, n, c+V(x, 0, 120-abs(x)*.2), V(-x*.0012, 0, 1), w, i, 1.05); umbrella(n, c+V(x+44, 196+40*abs(np.sin(w*6+i)), 118-abs(x)*.2), V(0, 0, 1), i, 1)
            for i, n in enumerate(ENEMIES): x = (i-4)*118; hop = abs(np.sin(beat/2+i*.7))*40; up = 60 if n in ('jelly', 'puffer') else 0; who(s, n, c+V(x, 66+hop+up, -150-30*(i % 2)), look(V(-x*.0009, 0, 1), roll=.12*np.sin(beat/2+i)), 1.05, swing(w*7+i), 3000)
            q = c+V(500, 0, -60); s.put('HOLE', q); X = look(norm(V(-1.1, -.10+.06*np.sin(w*3), 1)), roll=.14*np.sin(w*2.1)); k = 1.6; h = q+V(-10+14*np.sin(w*2), 150+8*np.sin(w*4), 30); who(s, 'moray', h, X, k, swing(w*7), 3000); A, B, C, D = h-X@V(0, 8, 30)*k, h-X@V(0, -10, 100)*k, q+V(0, 60, -26), q-V(0, 200, 0); director.neck(s, [A*(1-v)**3+B*3*v*(1-v)**2+C*3*v*v*(1-v)+D*v**3 for v in np.linspace(0, 1, 11)], k)
            for i in range(7):
                g = u(9.62+i*.07, 9.95+i*.07); at = c+V((i-3)*112+(-24 if i < 3 else 24), 420+10*np.sin(w*2.4+i*.8), 40); H = (PINK, CYAN)[i > 2]; g > .01 and (s.put(f'LETTER_{i}', at, rot(0, 1024*(1-g)+14*np.sin(w*2+i)), 1.65*g+.01), s.glow(at-V(0, 0, 20), 2.6, tuple(255*q for q in H), 58*g))
        if shot > 6:
            props.airship(s, air, SX, ka, w, 1); s.glow(lure, 3+3*dark, (255, 232, 170), 220); s.glow(lure, 7+6*dark, (255, 200, 130), 60); g = V(0, 0, Zt+40)-lure; s.shaft(lure, g, 300, np.linalg.norm(g), 120, (255, 238, 190))
            for i, (n, x, dz) in enumerate(LANE):
                p = V(x*.95, 0, Zt+dz*.6-60)
                if shot == 7: runs(s, n, p, V(-x*.0006, 0, -1), w, i, fast=1.15); splash(p+V(0, 0, 30), i*.3)
                else: scared(s, n, p, V(.5*np.sin(i*2+1), 0, .8), w, i)
        [s.say(x, min(1, (b-q0)*7, (q1-b)*7)) for q0, q1, x in WORDS if q0 <= b < q1]
