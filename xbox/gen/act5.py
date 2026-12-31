"""The factory of lightning: the kraken's machine keeps the stolen light in a ball of glass; the four pull its cables out. All the
light comes from the ball, or from the lightning, and so do the shadows."""
from director import *; import director, props; from props import *; from town import lathe, box; import figures as fg, act3
from act1 import NEON
BARS = 14; WORDS = [(.6, 1.9, 'THE LIGHTNING FACTORY'), (3.0, 4.6, 'EVERY FLASH THROWS ITS OWN SHADOWS'), (7.7, 9.3, 'PULL!')]; OWN = ('floor', 'deep')
PLATE, BRASS = Way(LIT | BUMP, 'plates'), Way(LIT | BUMP, 'brass'); W = (255, 255, 255); STEEL, GOLD, DARK = (196, 206, 232), (255, 206, 124), (120, 126, 160); world.STILL |= {'HALL', 'BALL', 'ROOF'}; B0 = V(0, 560, -640)
def pictures():
    o = act3.pictures(); f = director.world.old.noise; n = 256; y, x = np.mgrid[:n, :n]/n; u, v = (x*2) % 1, (y*2) % 1; g = np.clip(np.minimum(np.minimum(u, 1-u), np.minimum(v, 1-v))*34, 0, 1); l = (92+16*f(n, 101, 1.4)+9*f(n, 102, .8))*(.4+.6*g); st = ((x*4+y*4) % 1 < .5) & (np.abs(x-.5) < .035); o['floor'] = np.dstack([np.where(st, 210, l*.98), np.where(st, 160, l), np.where(st, 40, l*1.12)]).clip(0, 255); l = np.clip(.5+.34*f(n, 88, 1.9), 0, 1); o['deep'] = np.dstack([60+150*l**3, 50+110*l**3, 110+140*l**3]); return o
def solids(S):
    m = Mesh(); X, Y = 1250, 1950
    for P, nx, ny in (([(-X, 0, -1450), (X, 0, -1450), (X, Y, -1450), (-X, Y, -1450)], 8, 5), ([(-X, 0, 1500), (-X, 0, -1450), (-X, Y, -1450), (-X, Y, 1500)], 10, 5), ([(X, 0, -1450), (X, 0, 1500), (X, Y, 1500), (X, Y, -1450)], 10, 5), ([(X, 0, 1500), (-X, 0, 1500), (-X, Y, 1500), (X, Y, 1500)], 8, 5)):
        P = [V(*p) for p in P]; at = lambda a, b: P[0]+(P[1]-P[0])*a+(P[3]-P[0])*b; n = norm(np.cross(P[1]-P[0], P[3]-P[0])); K = [[m.point(at(i/nx, j/ny), DARK, (i*1.0, -j*1.0), n) for i in range(nx+1)] for j in range(ny+1)]; [m.four(K[j][i], K[j][i+1], K[j+1][i+1], K[j+1][i], PLATE) for j in range(ny) for i in range(nx)]
    for x in (-X+30, X-30):
        for z in (-1000, -300, 400, 1100): box(m, (x-46, 0, z-46), (x+46, Y, z+46), PLATE, STEEL, 1/200)
        for y in (330, 980): m.add(pipe([(x*.95, y, -1440), (x*.95, y, 1500)], 34, BRASS, GOLD, 12, 1/220))
    S['HALL'] = m; m = Mesh(); [box(m, (-X, 1180, z-34), (X, 1260, z+34), PLATE, DARK, 1/200) for z in (900, 1300)]; m.quad([(-X, 1950, -1450), (X, 1950, -1450), (X, 1950, 1500), (-X, 1950, 1500)], Way(LIT), (60, 60, 90)); S['ROOF'] = m
    m = Mesh(); m.add(lathe([(420, 0), (420, 40), (330, 60), (300, 200), (200, 236), (180, 290), (236, 330), (.5, 330)], 28, PLATE, STEEL, (8, 1/200))); m.add(lathe([(262, 316), (262, 372), (212, 372)], 28, BRASS, GOLD, (6, 1/160)))
    for i in range(4): q = rot(0, 128+256*i); m.add(pipe([(290, 40, 0), (330, 330, 0), (286, 560, 0), (180, 790, 0), (40, 850, 0)], [24, 24, 20, 18, 18], BRASS, GOLD, 10, 1/180), R=q)
    m.add(lathe([(.5, 960), (60, 930), (90, 880), (90, 830), (40, 800)], 16, BRASS, GOLD, (3, 1/150))); S['MACHINE'] = m
    S['BALL'] = m = bubble(26, 13, Way(GLASS, 'glassy'), (224, 236, 250)); m.v = [p*236 for p in m.v]; m.t = [(norm(p)[0]*.5+.5, .5-norm(p)[1]*.5) for p in m.v]
    m = Mesh(); m.add(lathe([(130, 0), (130, 50), (56, 70), (50, 560)], 16, PLATE, STEEL, (4, 1/200))); [m.add(lathe([(56, y), (84, y+14), (84, y+30), (56, y+44)], 18, BRASS, (255, 170, 120), (4, 1/120))) for y in range(110, 540, 56)]; m.add(lathe([(50, 560), (110, 590), (134, 640), (110, 690), (.5, 716)], 18, BRASS, GOLD, (4, 1/150))); S['COIL'] = m
    m = Mesh(); box(m, (-110, 0, -900), (110, 96, 900), PLATE, STEEL, 1/200); box(m, (-84, 96, -900), (84, 100, 900), Way(LIT), (40, 38, 52)); [m.add(lathe([(.5, -10), (40, -10), (40, 10), (.5, 10)], 12, BRASS, GOLD, (2, 1/60)), V(118*f, 52, z), rot(0, 0, 256)) for f in (1, -1) for z in range(-800, 900, 200)]; S['BELT'] = m
    m = Mesh(); box(m, (-52, 0, -36), (52, 46, 36), Way(NOFOG), (255, 146, 40)); box(m, (-40, 46, -26), (40, 54, 26), Way(NOFOG), (255, 226, 130)); S['INGOT'] = m
    m = Mesh(); m.add(lathe([(40, -14), (40, 30), (26, 40), (.5, 40)], 14, BRASS, GOLD, (3, 1/90))); [box(m, (x-6, 40, -6), (x+6, 76, 6), METAL) for x in (-14, 14)]; S['PLUG'] = m; S['LINK'] = lathe([(15, 0), (17, 50), (15, 100)], 9, Way(LIT | WET), [(60, 54, 80), (90, 84, 120), (60, 54, 80)])
    m = Mesh(); box(m, (-60, 0, -50), (60, 120, 50), PLATE, STEEL, 1/160); box(m, (-40, 60, 50), (40, 100, 54), Way(NOFOG), (90, 255, 160)); S['DESK'] = m; m = Mesh(); m.add(lathe([(7, 0), (7, 90)], 8, METAL)); m.add(lathe([(.5, 84), (18, 92), (20, 104), (.5, 122)], 10, SHINY, (255, 60, 70))); S['LEVER'] = m
def between(s, name, a, b, thick, long, **k):
    a, b = V(*a), V(*b); y = b-a; n = np.linalg.norm(y); y /= n; r = norm(np.cross(y, V(.13, .1, 1))); q = n/long; s.put(name, a, np.stack([r*thick/q, y, np.cross(r, y)*thick/q], 1) if thick/q < 3.9 else np.eye(3), q, **k)
def zap(s, a, b, t, wide=150, c=(200, 220, 255), a_=255, i=0):
    a, b = V(*a), V(*b); r_ = np.random.default_rng((t//3)*7+i); m = (a+b)/2+r_.normal(0, .07, 3)*np.linalg.norm(b-a); f = 1 if r_.random() < .5 else -1
    for p, q in ((a, m), (m, b)): y = p-q; n = np.linalg.norm(y); y /= n; x = norm(np.cross(y, s.eye-(p+q)/2)); s.put('*bolt', (p+q)/2, np.stack([x*wide*f/n, y, np.cross(x*f, y)*wide/n], 1), n/128, 1, c, a_, last=1)
OUT_AT = (8.4, 9.1, 9.8, 10.4); FEET = [V(-330, 0, 330), V(-140, 0, 470), V(140, 0, 470), V(330, 0, 330)]; SOCKET = [B0+V(x, -330+y, 300) for x, y in ((-190, 0), (-70, -40), (70, -40), (190, 0))]; COILS = [V(-760, 0, -560), V(760, 0, -560)]
def play(s, first=0, last=1 << 30):
    for t in range(first, last):
        b, w = t/BAR, t/60; u = lambda a, c: ease((b-a)/(c-a)); lin = lambda a, c: (b-a)/(c-a); shot = sum(b >= q for q in (2.4, 5.0, 7.4, 10.5, 12.0)); beat = b*4
        blow = u(10.5, 12.0); burst = b >= 12.0; bang = max(0, 1-(beat % 1)*3.2) if (b > 1.6 and int(beat) % 4 in (0, 3) and b < 10.5) or 10.5 <= b < 12 else 0; side = COILS[int(beat//1) % 2]+V(0, 690, 0); flick = .86+.14*np.sin(w*23)*np.sin(w*37); roll = 0
        if shot == 0: q = u(0, 2.4); eye, see = V(-760+520*q, 640-330*q, 1240-260*q), V(60*q, 700-150*q, -640)
        elif shot == 1: q = lin(2.4, 5); eye, see = V(-200+260*q, 100, 960-40*q), V(-30+60*q, 170, 200)
        elif shot == 2: q = u(5, 7.4); eye, see = V(420-700*q, 430+200*q, 760-160*q), V(0, 960, -900)
        elif shot == 3 and b < 9.35: q = lin(7.4, 9.35); eye, see = V(430-760*q, 330-30*q, -190), V(10-20*q, 80, 440)
        elif shot == 3: q = lin(9.35, 10.5); eye, see = V(560-300*q, 200, 1000-60*q), V(-20, 230, 60)
        elif shot == 4: q = u(10.5, 12); eye, see = V(-420+240*q, 170, 900+160*q), V(0, 480, -500); roll = .03*blow*np.sin(w*44)
        else: q = u(12, 14); eye, see = V(-60+60*q, 130, 1160+150*q), V(0, 330+620*q, -300)
        lit = np.array((.72, .86, 1.28))*(1.5*flick+.8*blow); src = B0+V(26*np.sin(w*1.7), 40, 60); reach_ = 2600
        if bang > .12: src, lit = side+V(0, 60, 130), np.array((1.5, 1.62, 2.1))*(.6+1.3*bang)
        if burst: src, lit = B0+V(0, 420+300*u(12, 13), 360), np.array((1.7, 1.5, 1.25))*1.5
        at = V(0, 60, 120) if shot != 2 else V(0, 420, -200); veil = max(0, 1-b*2.4, .9*max(0, 1-(b-12.0)*4)*(b >= 12), ease((b-13.5)/.46))
        lamps = [(V(-880, 220, 200), 900, np.array((1.2, .5, .12))), (V(880, 220, 200), 900, np.array((1.2, .5, .12))), (eye+V(0, 160, 0), 1100, np.array((.34, .30, .52))), (B0+V(0, 420, -200), 900, np.array((.8, .4, 1.1)))]
        s.row(eye, see, (0, 1, .2), lit, (.27, .25, .42), (.24, .17, .24), (22, 16, 42), (900, 5200), at, 1300, lamps, w, 0, .7, .5, .6, (1, .97, .9, veil) if b > 5 else (0, 0, 0, veil), roll, torch=(src, reach_, 1.25), ground='floor', tile=1/420, bump=5, sky='deep', skyv=(.4, .3, 1/900, w*.12), pane=12)
        s.put('HALL', (0, 0, 0)); s.put('ROOF', (0, 0, 0)); s.put('MACHINE', V(B0[0], 0, B0[2])); shake = V(6*np.sin(w*61), 5*np.sin(w*53), 0)*blow
        burst or s.put('BALL', B0+shake, rot(0, w*40), 1+.03*np.sin(w*6)+.10*blow, last=1)
        for i in range(34 if not burst else 0): a, q = i*2.4+w*(1.1+.1*(i % 5)), .35+.6*((i*7) % 10)/10; s.glow(B0+shake+V(np.cos(a)*q, np.sin(a*1.3+i)*.9*q, np.sin(a)*q)*190, .75+.4*(i % 3)+.6*blow, tuple(255*x for x in NEON[i % 10]), 235)
        s.glow(B0, 13+9*bang+16*blow, (150, 176, 255), 70+60*bang+60*blow)
        for i, c in enumerate(COILS): s.put('COIL', c); s.glow(c+V(0, 640, 0), 4+6*bang, (170, 200, 255), 110+130*bang)
        if bang > .1 and not burst: zap(s, side, B0+V(60*np.sign(side[0]), 270, 0), t, 210, a_=255*min(1, bang*1.6), i=1); zap(s, side, V(side[0]*.55, 1240, -250), t, 150, a_=220*min(1, bang*1.6), i=2)
        (blow > 0 and not burst) and [zap(s, B0+V(0, 100, 0), B0+V(np.cos(i*1.3+t//4)*700, 300+260*np.sin(i*2.1), 420*np.sin(i+t//5)), t, 120, (255, 220, 255), 230*blow, i) for i in range(5)]
        for f in (-1, 1):
            s.put('BELT', V(880*f, 0, 100))
            for i in range(9): z = -800+((i*200+w*90) % 1800); s.put('INGOT', V(880*f, 100, z)); s.glow(V(880*f, 140, z), 2.1, (255, 120, 40), 120)
        for i in range(3):
            q = V((-560, 560, -430)[i], 0, (-120, -80, -900)[i]); s.put('DESK', q, rot(0, (100, -100, 60)[i])); s.put('LEVER', q+V(0, 116, 0), rot(0, 0, 90*np.sin(w*4+i*2))); o = q+V((-110, 110, 0)[i], 70+18*abs(np.sin(w*6+i)), 40); who(s, 'octopus', o, look(norm(V((1, -1, .3)[i], 0, .9)), roll=.14*np.sin(w*5+i)), 1.15, swing(w*7+i), 3000)
        for i in range(14): v = (w*.45+i/14) % 1; q = V((-1)**i*(1010-120*v), 330+(0, 650)[i//2 % 2]+260*v, -1000+(i*331) % 2100); s.put('*puff', q, s.R.T@rot(0, 0, i*77+w*30), .5+1.9*v, 1, (150, 146, 190), 70*np.sin(np.pi*v))
        # the kraken, behind its machine
        KS = V(0, 1130-240*blow*(1-burst)-1000*u(12.1, 13.4), -1130); R = look(norm(V(.10*np.sin(w*.8), -.26, 1)), roll=.07*np.sin(w*1.3)+.1*blow*np.sin(w*20))
        for _ in kraken(s, KS, R, 3.6, w*(1+blow), 820-900*u(12.1, 13.4), wide=260, curl=.5, wild=.5+.3*blow, reach=2.5, rise=1.): pass
        if shot in (0, 4, 5): a = V(620-300*u(0, 2.2), 900+16*np.sin(w*1.5), 60) if shot == 0 else V(680, 700+20*np.sin(w*1.5)+700*u(12.2, 13.4), -260); X = look(norm(B0-a+V(-60, 60, 240) if shot == 0 else V(-.5, -.05, .9)), roll=.08*np.sin(w*(1.4+9*blow))); l = props.airship(s, a, X, 1.45, w); s.glow(l, 5, (255, 232, 170), 235*(1-u(1.6, 2.4)*.5)); shot == 0 and props.stream(s, l, B0, w*1.3, (255, 226, 160), 16, 1.8)
        for i, n in enumerate(('pink', 'blue', 'gold', 'plum')):
            gone = b >= OUT_AT[i]; sk = SOCKET[i]; o = FEET[i]
            if shot == 1:       # on tiptoe, one after the other
                p = V(-350+200*i+70*lin(2.4, 5), 0, 300+30*(i % 2)); runs(s, n, p, V(1, 0, .55+.3*np.sin(w*1.3+i)), w*.62, i, 1, 1, up=.6)
            elif shot in (0, 2): runs(s, n, V(-150+i*100, 0, 330), V(0, 0, 1), w*.6, i) if shot == 2 else None
            elif burst: cheers(s, n, V((i-1.5)*190, 0, 420), V(-(i-1.5)*.1, 0, 1), w, i)
            else:
                pull = max(0, np.sin(b*4*np.pi+i*.2))**2; away = norm((o-sk)*V(1, 0, 1)); back = 130*ease((b-OUT_AT[i])*4) if gone else 0; p = o+away*(26*pull+back); fell = gone and b < OUT_AT[i]+.35
                if gone and not fell: cheers(s, n, p, V(-p[0]*.0012, 0, 1), w, i)
                else: fg.axolotl(s, p+V(0, 54, 0), look(-away if not fell else -away)@rot(-70-50*pull if not fell else -190), n, 1, w*60+i*9, legs=(120*np.sin(w*8+i), -120*np.sin(w*8+i)), arms=(190, 190), out=(10, 10), flutter=2, tail=60*np.sin(w*9))
            if shot >= 2 and not burst or shot in (0, 1):
                hand = (p+V(0, 40, 0)-away*50) if shot >= 3 else o+V(0, 12, 0)
                if gone and shot >= 3: end = hand+V((i-1.5)*30, -50, -170); s.put('PLUG', end, rot(200, 100*i))
                else: end = sk; s.put('PLUG', sk, look(V(0, 1, .01))@rot(0))
                m = 9; P = [end+(hand-end)*v-V(0, (70 if not (shot >= 3 and not gone) else 16)*np.sin(np.pi*v), 0) for v in np.linspace(0, 1, m+1)]; P = [V(q[0], max(14, q[1]), q[2]) for q in P]; [between(s, 'LINK', P[j], P[j+1], 1, 100) for j in range(m)]
                if gone and b < OUT_AT[i]+.8: [s.glow(sk+V(np.sin(j*2.4)*150*v, 60*v-190*v*v, 180*v+30*np.cos(j)), .5*(1-v), (255, 226, 150), 255) for j in range(14) for v in [(w*2.2+j/14) % 1]]; b < OUT_AT[i]+.25 and zap(s, sk, sk+V(60*np.sin(t//3), -200, 160), t, 90, i=5)
        if burst:
            for i in range(90): q = np.clip((b-12)*1.6-(i % 9)*.07, 0, 9); a = i*2.4; v = min(1, q/1.5); q > 0 and v < 1 and s.glow(B0+V(np.cos(a)*(90+640*v*(.4+.6*(i % 7)/7)), 1500*v**1.4, np.sin(a)*(90+420*v)), 1.5+1.2*(i % 3), tuple(255*x for x in NEON[i % 10]), 250*(1-v**3))
            s.shaft(B0-V(0, 100, 0), (0, 1, 0), 800, 1500, 150*u(12, 12.4), (255, 240, 214))
        [s.say(x, min(1, (b-q0)*7, (q1-b)*7)) for q0, q1, x in WORDS if q0 <= b < q1]
