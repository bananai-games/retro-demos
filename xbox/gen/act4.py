"""The glass way under the sea: what swims outside is seen through glass that bends it, and the light comes down through the water;
the moray winds itself round it all, until the glass gives in."""
from director import *; import director, props; from props import *; from town import lathe, box; import figures as fg
BARS = 13; WORDS = [(.6, 1.9, 'THE GLASS WAY'), (3.0, 4.5, 'IT BENDS ALL THAT IS BEHIND IT'), (9.2, 10.6, 'CRACK!')]; OWN = ('web', 'deep'); STEP = 400; WIDE, HIGH = 290, 400; world.STILL |= {'ARCH', 'FLOOR', 'BED', 'WATER', 'CRACK'}
def pictures():
    f = director.world.old.noise; n = 256; y, x = np.mgrid[:n, :n]/n; r = np.random.default_rng(81); o = {}
    def cells(k, seed, bend): r = np.random.default_rng(seed); p = r.uniform(0, 1, (k, 2)); u, v = x+bend*f(n, seed+1, 1.8), y+bend*f(n, seed+2, 1.8); d = np.sort(np.stack([np.hypot((u-a+.5) % 1-.5, (v-b+.5) % 1-.5) for a, b in p]), 0)[:2]; return d[1]-d[0]
    l = np.clip(1-cells(26, 82, .035)*13, 0, 1)**1.6*200+np.clip(1-cells(40, 85, .03)*14, 0, 1)**2*90+66; o['web'] = np.dstack([l*.92, l, l*.98]).clip(0, 255)
    l = np.clip(.5+.34*f(n, 88, 1.9), 0, 1); o['deep'] = np.dstack([20+90*l**3, 60+150*l**3, 90+150*l**3])
    v = np.abs(((x*2) % 1)-.5)*2; g = np.clip(np.minimum(np.minimum((x*2) % 1, 1-(x*2) % 1), np.minimum((y*2) % 1, 1-(y*2) % 1))*30, 0, 1); t = np.where((np.floor(x*2)+np.floor(y*2)) % 2, 1., .72); l = (206+20*f(n, 89, 1.5))*t*(.45+.55*g); o['slab'] = np.dstack([l*.90, l*1.0, l*1.02]).clip(0, 255)
    from PIL import Image, ImageDraw, ImageFilter; k = 4; im = Image.new('L', (n*k, n*k)); d = ImageDraw.Draw(im); c = n*k/2; R = [[(c, c)] for _ in range(17)]
    for i, p in enumerate(R):
        a = i*2*np.pi/17+r.uniform(-.12, .12); q = 0
        while q < c*r.uniform(.72, .98): q += r.uniform(24, 70); a += r.uniform(-.11, .11); p.append((c+np.cos(a)*q, c+np.sin(a)*q))
        d.line(p, 255, 7)
    for ring in range(2, 8):
        for i in range(17): a, b = R[i], R[(i+1) % 17]; r.random() < .8 and ring < min(len(a), len(b)) and d.line((*a[ring], *b[ring]), 220, 5)
    a = np.asarray(im.resize((n, n), Image.BOX)).astype(float); o['crack'] = np.dstack([np.full((n, n), v) for v in (226., 250., 255.)]+[np.clip(a*1.6, 0, 255)]); return o
def solids(S):
    m = Mesh(); A = np.linspace(0, np.pi, 25); Z = (STEP/2, STEP/6, -STEP/6, -STEP/2); m.grid([[V(np.cos(a)*WIDE, np.sin(a)*HIGH, z) for a in A] for z in Z], [[(214, 240, 246, 255)]*25]*4, [[(j/24*2, z/STEP) for j in range(25)] for z in Z], Way(GLASS, 'glassy')); m.shine(); m.f += [(a, c, b, h) for a, b, c, h in m.f]; S['ARCH'] = m
    m = Mesh(); K = Way(LIT | WET, 'metal'); B = np.linspace(-.02, np.pi+.02, 21); c = (120, 190, 200)
    for r0, r1, z0, z1 in ((14, -10, 14, 14), (-10, -10, 14, -14), (-10, 14, -14, -14), (14, 14, -14, 14)): p = lambda a, q, z: V(np.cos(a)*(WIDE+q), np.sin(a)*(HIGH+q), z); m.grid([[p(a, q, z) for a in B] for q, z in ((r0, z0), (r1, z1))], [[c]*21]*2, [[(j/20*6, e) for j in range(21)] for e in (0, .12)], K)
    m.f += [(a, c_, b, h) for a, b, c_, h in m.f]; [box(m, (x-16, -10, -STEP/2), (x+16, 14, STEP/2), K, c) for x in (-WIDE, WIDE)]; S['RIB'] = m
    m = Mesh(); X = np.linspace(-WIDE, WIDE, 5); Z = np.linspace(STEP/2, -STEP/2, 4); m.grid([[V(x, 0, z) for x in X] for z in Z], [[(255, 255, 255)]*5]*4, [[(x/290, z/400*1.5) for x in X] for z in Z], Way(LIT | WET, 'slab')); [box(m, (a, -80, -STEP/2), (a+8, 0, STEP/2), K, c) for a in (-WIDE-8, WIDE)]; S['FLOOR'] = m
    hill = lambda x, z: -70+26*np.sin(x/310+1)*np.cos(z*2*np.pi/1600)+max(0, abs(x)-700)*.22+30*np.sin(z*4*np.pi/1600+x/500); _, S['BED'] = ground(hill, -3200, 3200, -800, 800, 26, Way(LIT, 'sandy'), lambda x, z: (180, 214, 200), 1/400)
    r = np.random.default_rng(90)
    for i, c in enumerate(((255, 120, 150), (255, 190, 90), (190, 130, 255))):
        m = Mesh()
        def branch(p, d, l, w, n):
            q = p+d*l*.5+V(*r.normal(0, l*.06, 3)); e = p+d*l; m.add(pipe([p, q, e], [w, w*.85, w*.72], SHINY, c, 7)); m.add(lathe([(w*.72, 0), (w*.8, w*.5), (.5, w*1.2)], 7, SHINY, mix(c, (255, 255, 255), .5)), e) if n == 0 else [branch(e, norm(d+V(*r.normal(0, .55, 3))+V(0, .25, 0)), l*.72, w*.72, n-1) for _ in range(3)]
        branch(V(0, -30, 0), V(0, 1, 0), 120, 26, 2); S[f'CORAL{i}'] = m
        m = lathe([(90, -20), (120, 40), (96, 110), (50, 150), (.5, 160)], 9, Way(LIT, 'rock'), (170, 200, 214), (2, 1/120)); S[f'ROCK{i}'] = rocky(m, 91+i, .22)
    m = Mesh(); P = [(np.sin(q*1.1)*30, q*110, np.cos(q*.8)*20) for q in range(9)]
    for f in (1, -1): K_ = [[m.point(V(*p)+V(e*(24-2.2*i), 0, 0), (70+14*i, 190+6*i, 110), (0, 0)) for e in (-1, 1)] for i, p in enumerate(P)]; [m.four(*((a[0], a[1], b_[1], b_[0])[::f]), Way(LIT)) for a, b_ in zip(K_, K_[1:])]
    S['KELP'] = m
    m = Mesh(); m.add(hull([(-34, 1.5, -11, 11), (-22, 4, -5, 5), (0, 8, -12, 12), (18, 7, -9, 9), (30, 2, -3, 3)], SHINY, (255, 200, 90), 8, .9)); S['FISH'] = m
    m = Mesh(); n = 8; Q = [[V(np.cos(a)*WIDE*k, np.sin(a)*HIGH*k, 0) for a in np.linspace(0, np.pi, 17)] for k in np.linspace(1, .02, n)]; m.grid(Q, [[(214, 240, 246)]*17]*n, [[(p[0]/300, p[1]/300) for p in q] for q in Q], Way(GLASS, 'glassy')); m.n = [norm(V(p[0]/600, p[1]/900, 1)) for p in m.v]; m.f += [(a, c, b, h) for a, b, c, h in m.f]; S['END'] = m
    S['CRACK'] = square('crack', NOFOG); S['WATER'] = dome([(-90, (4, 26, 60)), (-10, (8, 60, 96)), (10, (16, 104, 140)), (45, (50, 180, 200)), (90, (150, 240, 240))], norm(V(.1, 1, -.2)), (220, 255, 250), .7, 9)
    m = Mesh(); [m.quad(P, Way(GLASS, 'glassy'), (226, 246, 250), T) for P, T in (([(-30, -24, 0), (34, -18, 0), (6, 38, 0), (-10, 20, 0)], ((0, 1), (1, 1), (1, 0), (0, 0))), ([(-10, 20, -1), (6, 38, -1), (34, -18, -1), (-30, -24, -1)], ((0, 1), (1, 1), (1, 0), (0, 0))))]; S['SHARD'] = m
Zf = lambda b: -340*min(b, 8.8)*BAR/60
def coil(j, a0, z0):
    """The moray's way: round and round the glass; j: how far behind its head, z0: where that is."""
    a = a0-j*.27; return V(np.cos(a)*(WIDE+230), max(0, 70+np.sin(a)*(HIGH+90)), z0+j*34)
def body(s, P, k):
    """Its body along P, thinner and thinner."""
    n = len(P)
    for i, (a, b) in enumerate(zip(P, P[1:])): d = b-a; g = np.linalg.norm(d); q = k*(1-.75*(i/n)**1.5); R = look(-d/g, (0, 0, 1) if abs(d[1]) > .8*g else (0, 1, 0)); s.put('NECK', a, R@np.diag([1, 1, max(1, g/(38*q))]), q)
def play(s, first=0, last=1 << 30):
    r = np.random.default_rng(95); ST = [(r.uniform(430, 1500), r.uniform(-160, 160), int(r.integers(9)), r.uniform(0, 1024), r.uniform(.8, 1.7)) for _ in range(400)]
    for t in range(first, last):
        b, w = t/BAR, t/60; u = lambda a, c: ease((b-a)/(c-a)); lin = lambda a, c: (b-a)/(c-a); shot = sum(b >= q for q in (2.0, 4.5, 6.5, 8.8, 11.1)); z = Zf(b); burst = b >= 11.1; hits = [q for q in (9.1, 9.75, 10.4) if b >= q]; shake = sum(np.exp(-(b-q)*14)*(b >= q) for q in (9.1, 9.75, 10.4)); roll = .05*shake*np.sin(w*50); sun = norm(V(.22, 1, .34)); E = V(0, 0, z-560)
        if shot == 0: q = u(0, 2); eye, see = V(-1250+560*q, 420-130*q, z+560-420*q), V(0, 170, z-60); wide = 900
        elif shot == 1: q = lin(2, 4.5); eye, see = V(-120+230*q, 120+20*np.sin(q*4), z-430), V(0, 140, z+260); wide = 700
        elif shot == 2: q = lin(4.5, 6.5); eye, see = V(170-60*q, 130, z+330-60*q), V(-190, 170, z-140); wide = 640; sun = norm(V(-.4, 1, .3))
        elif shot == 3: q = lin(6.5, 8.8); eye, see = V(110-190*q, 62, z-390), V(-20+20*q, 280, z+230); wide = 800
        elif shot == 4: q = lin(8.8, 11.1); eye, see = V(-30+50*q, 150, z+420-60*q), V(0, 196, z-420); wide = 620; sun = norm(V(.3, 1, .5))
        else: q = u(11.1, 13); eye, see = V(-330+240*q, 220+330*q, z+780+120*q), V(0, 290+560*q, z-140); wide = 900; at_ = 1
        at = V(0, 60+(340*u(11.1, 13) if burst else 0), z-100)+V(*see)*0; veil = max(0, 1-b*2.4, ease((b-12.6)/.38)) if not (11.08 < b < 11.4) else max(0, 1-(b-11.1)*5)
        lamps = [(V(-420, 260, z-200), 900, np.array((.1, .4, .55))), (V(460, 200, z+200), 900, np.array((.75, .25, .55)))]; lamps += [(V(-200, 420, z-380), 900, np.array((1.7, 1.5, .9)))]*(shot == 4); s.row(eye, see, sun, (1.0, 1.06, .92), (.26, .36, .44), (.20, .22, .30), (8, 66, 100), (420, 3900), at, wide, lamps, w, 0, -1, .5, .5, (.86, .98, 1, veil), roll, muffle=.9*u(0, .4) if b < 12.6 else .9*(1-u(12.6, 13)), web='web', webv=(.35, 1/460, w*.045, w*.03), sky='deep', skyv=(.45, .22, 1/3000, w*.02), pane=16)
        s.put('WATER', s.eye); I = range(int(-eye[2]/STEP)-5, int(-eye[2]/STEP)+7)
        for i in I:
            q = -i*STEP; whole = not burst; s.put('FLOOR', V(0, 0, q)); s.put('RIB', V(0, 0, q+STEP/2)); whole and s.put('ARCH', V(0, 0, q), last=1)
            i % 4 == 0 and s.put('BED', V(0, 0, q))
            for f in (0, 1):
                x, dz, k, turn, size = ST[(i*2+f) % 400]; p = V((x if f else -x), -70+max(0, x-700)*.22, q+dz); n_ = ('CORAL0', 'CORAL1', 'CORAL2', 'ROCK0', 'ROCK1', 'ROCK2', 'KELP', 'KELP', 'KELP')[k]; s.put(n_, p, rot(28*np.sin(w*1.3+i) if k > 5 else 0, turn, 20*np.sin(w+i) if k > 5 else 0), size)
                p2 = p+V((-1 if f else 1)*min(150, x-410), 0, 190); s.put(f'CORAL{(i+f) % 3}', p2, rot(0, turn+300), .8)
        for i in range(5): q = -np.floor(-eye[2]/700)*700-700*(i-1); s.shaft(V(300*np.sin(i*2.2)-260, 1500, q), (.18+.05*np.sin(w*.4+i), -1, .1), 260, 1700, 34, (170, 240, 240))
        # who lives outside
        def swim(n, p, d, k, i): s.put(n, p, look(d, roll=.12*np.sin(w*1.7+i)), k, swing(w*3+i)) if n != 'hunter' else who(s, n, p, look(d), k, swing(w*6), 1500)
        c0 = -np.floor(-z/1500)*1500
        for i in range(16): q = V((-1)**i*(470+90*(i*7 % 5)), 170+60*(i*5 % 6)+36*np.sin(w*1.1+i), z+900-((i*163+w*40) % 1900)); n = ('jelly', 'jelly', 'puffer', 'cuttle')[i % 4]; d = flat(V(-q[0]*.9, 0, (180 if i % 3 else -150))) if n != 'cuttle' else V(-.35*np.sign(q[0]), 0, 1); np.linalg.norm(q-eye) > 640 and s.put(n, q, look(d, roll=.12*np.sin(w*1.7+i)), 1.05+.3*(i % 3), swing(w*3+i))
        for i in range(44): a = w*.7+i*.33+(i % 5)*.12; q = V(np.cos(a)*(720+16*(i % 7)), 330+70*np.sin(a*2+i % 5)+24*(i % 6), z-200+np.sin(a)*620+20*(i % 3)); s.put('FISH', q, look(V(-np.sin(a), .1*np.cos(a*2), np.cos(a)*.86)), 1.1, 0, ((255, 255, 255), (150, 220, 255), (255, 170, 190))[i % 3], plain=1)
        if shot == 2: near = u(4.7, 5.5)*(1-u(6.1, 6.5)); q = V(-WIDE-250+175*near, 190+10*np.sin(w*3), z-70); s.put('puffer', q, look(V(1, 0, .55)), 1.7+.2*near, near); s.put('cuttle', q+V(-60, 150, -330), look(V(1, -.2, .4)), 1.3, swing(w*4))
        for i in range(26): v = (w*.35+i/26) % 1; q = V(np.sin(i*4.1)*900+14*np.sin(w*4+i), -60+1100*v, z+np.cos(i*2.7)*800); abs(q[0]) > WIDE+20 and s.put('*soap', q, s.R.T, .10+.05*(i % 4), 1, (200, 250, 255), 200)
        # the moray
        if shot in (0, 3):
            a0, z0 = (3.0+.5*np.sin(w*.7), z-420+120*lin(0, 2)) if shot == 0 else (2.6-2.05*u(6.4, 7.9)+.05*np.sin(w*2), z+520-60*u(6.4, 8.2)); P = [coil(j, a0, z0) for j in range(34)]; h = P[0]+V(0, 0, -30); f = norm(norm(V(*eye)-h)+V(.3 if shot == 0 else -.34, -.20, 0)); X = look(f, roll=.08*np.sin(w*2)); who(s, 'moray', h, X, 2.8, swing(w*5), 9000); body(s, [h-X@V(0, 8, 30)*2.5, *P[1:]], 2.5)
        if shot >= 4:
            back = min([1]+[abs(b-q)*6 for q in (9.1, 9.75, 10.4, 11.1)]); k = 3.2; h = V(30*np.sin(w*2), 286+10*np.sin(w*3), z-740-240*back) if not burst else V(-330*u(11.1, 12.4), 300+260*u(11.2, 13), z-620-260*u(11.2, 12.6)); f = norm(V(.56+.12*np.sin(w*1.3), -.22, 1)); X = look(f, roll=.10*np.sin(w*2)); who(s, 'moray', h, X, k, swing(w*6), 9000); A, B, C, D_ = h-X@V(0, 8, 30)*k, h-X@V(0, -10, 130)*k, V(620, 330, z-1500), V(900, -60, z-900); body(s, [A*(1-v)**3+B*3*v*(1-v)**2+C*3*v*v*(1-v)+D_*v**3 for v in np.linspace(0, 1, 18)], k)
        if shot == 4:
            s.put('END', V(0, 0, z-600), last=1)
            for i, q in enumerate(hits): g = min(1, (b-q)*9); s.put('CRACK', V((-90, 110, 0)[i], (250, 150, 210)[i], z-592+i), rot(0, 0, i*300), (1.5, 1.8, 2.9)[i]*g+.01, 1, a=230, last=1); [s.put('*drop', V((-90, 110, 0)[i], (250, 150, 210)[i], z-590)+V(np.sin(j*2.4)*60*v, 30*v-260*v*v+20*np.cos(j), 520*v), s.R.T, .10+.10*v, 1, (210, 246, 255), 220*(1-v)) for j in range(16) for v in [(w*1.7+j/16) % 1]]
        if burst:
            q = (b-11.1)*BAR/60
            for i in range(46): d = norm(V(np.sin(i*2.4), np.cos(i*1.7)*.8+.3, .9*np.cos(i*3.1))); s.put('SHARD', V(0, 210, z-200)+d*(120+520*(1-np.exp(-q*2.2)))-V(0, 26*q*q, 0), rot(i*90+w*500 % 1024, i*57+w*300, i*33), 1.1, last=1)
        for i, n in enumerate(('pink', 'blue', 'gold', 'plum')):
            x = (i-1.5)*105; p = V(x, 0, z+(46 if i % 2 else 0))
            if burst: q = u(11.1+i*.05, 13); o = V(x*(1.6+.5*q), 110+640*q+22*np.sin(w*1.8+i*2), z+60+40*np.sin(i*2)); floats(s, n, o, V(-x*.001, .1, 1), w, i, 1.0); s.bubble(o+V(0, 8, 0), 112, w+i)
            elif shot == 4: scared(s, n, p+V(0, 0, 60 if b < 9.1 else 90), V(-x*.001, 0, 1) if b > 9.3 else V(0, 0, -1), w, i)
            elif shot == 2: cheers(s, n, p, norm(V(-1, 0, -.1) if i < 2 else V(-1, 0, .3)), w, i, joy=.35)
            else: runs(s, n, p, V(.15*np.sin(w*.9+i), 0, -1), w, i, fast=.9)
        [s.say(x, min(1, (b-q0)*7, (q1-b)*7)) for q0, q1, x in WORDS if q0 <= b < q1]
