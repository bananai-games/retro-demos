"""Inside the clock tower: great wheels that turn, carved point by point, with the moon behind the clock's face; four friends climb
from wheel to wheel, and the king of the crabs climbs after them."""
from director import *; import director, props; from props import *; from town import lathe, box; import figures as fg; from looks import leaning
BARS = 13; WORDS = [(.6, 1.9, 'INSIDE THE OLD CLOCK'), (3.0, 4.6, 'EVERY SCRATCH IS CARVED BY THE LIGHT')]; world.STILL |= {'SHELL', 'VOID'}
WHEEL, STONE_, SHEET = (Way(LIT | BUMP, q) for q in ('brass', 'blocks', 'plates')); GOLD, IRON, COPPER = (255, 206, 124), (206, 214, 236), (255, 176, 140)
def pictures():
    from PIL import Image, ImageDraw
    f = director.world.old.noise; n = 256; y, x = np.mgrid[:n, :n]/n; r = np.random.default_rng(61); q_ = np.fft.fftfreq(n)*2*np.pi; soft = lambda a, k: np.fft.ifft2(np.fft.fft2(a)*np.exp(-(q_[:, None]**2+q_**2)*k*k/2)).real
    def relief(draw): im = Image.new('F', (n*3, n*3), 0); d = ImageDraw.Draw(im); [draw(d, a*n, b*n) for a in range(3) for b in range(3)]; return np.asarray(im)[n:2*n, n:2*n]
    P = [(*r.uniform(0, n, 2), r.uniform(0, 6.28), r.uniform(20, 90)) for _ in range(110)]
    def curls(d, X, Y):
        for cx, cy, s in ((64, 64, 1), (192, 64, -1), (64, 192, -1), (192, 192, 1)):
            for q in range(4): p = [(X+cx+s*np.cos(a*1.0+q*1.5708)*(8+a*8.4), Y+cy+np.sin(a+q*1.5708)*(8+a*8.4)) for a in np.linspace(0, 5.2, 40)]; d.line(p, 1., 7, 'curve')
            d.ellipse((X+cx-9, Y+cy-9, X+cx+9, Y+cy+9), 1.)
    def scratch(d, X, Y): [d.line((X+a, Y+b, X+a+np.cos(q)*l, Y+b+np.sin(q)*l), 1., 1) for a, b, q, l in P]
    h = soft(relief(curls), 1.6)*2.6; e = soft(relief(scratch), .6)*-.7+.25*f(n, 62, .9); h = h+e; l = np.clip(178+34*f(n, 63, 1.5)+30*soft(relief(curls), 2)+40*e, 60, 255); o = dict(brass=np.dstack([leaning(h, 1.1), l]))
    Y = y*4; row = np.floor(Y).astype(int); X = x*2+.5*(row % 2); u, v = X % 1, Y % 1; g = np.clip(np.minimum(np.minimum(u, 1-u)*2, np.minimum(v, 1-v))*14, 0, 1); t = r.uniform(.7, 1.1, (4, 2))[row, np.floor(X).astype(int) % 2]; h = g*3+f(n, 64, 1.3)*.9+f(n, 65, .7)*.35; o['blocks'] = np.dstack([leaning(h, 1.3), np.clip((150+30*f(n, 66, 1.4))*t*(.45+.55*g), 20, 255)])
    u, v = (x*2) % 1, (y*2) % 1; g = np.clip(np.minimum(np.minimum(u, 1-u), np.minimum(v, 1-v))*40, 0, 1); q = np.zeros((n, n))
    for a in (.12, .5, .88):
        for c in (.12, .5, .88): q = q+(np.clip(1-np.hypot(u-a, v-c)/.045, 0, 1)**.5 if (a, c) != (.5, .5) else 0)
    h = g*2.4+q*2.2+.3*f(n, 67, 1.)+soft(relief(scratch), .6)*-.6; o['plates'] = np.dstack([leaning(h, 1.2), np.clip((168+26*f(n, 68, 1.6))*(.5+.5*g)+30*q, 20, 255)]); return o
DISC = V(0, 1500, -1120); SPIN = 1
#        name, where, how it lies, size, how fast, colour of the wheel
W_ = [('G16', (-60, 200, -60), 0, 1.0, 1, GOLD), ('G10', (470, 236, -300), 0, 1.0, -1.6, COPPER), ('G10', (-560, 420, 120), 0, 1.1, 1.3, IRON), ('G16', (380, 660, 160), 0, .9, -.8, COPPER), ('G10', (-240, 880, -340), 0, 1.15, 1.1, GOLD), ('G16', (330, 1120, -260), 0, .9, -.7, IRON), ('G10', (-420, 1280, 180), 0, 1.2, .9, COPPER),
      ('S24', (840, 1960, -960), 1, .8, .35, GOLD), ('S24', (-900, 760, -760), 1, .85, -.45, IRON), ('S24', (930, 1050, -700), 1, .9, .4, COPPER), ('S16', (-900, 1330, -800), 1, .8, -.6, GOLD), ('S16', (-840, 2000, -860), 1, .9, .55, COPPER), ('S16', (820, 330, -840), 1, 1.0, .7, GOLD)]
top = lambda i: V(*W_[i][1])+V(0, 34*W_[i][3]+(6 if W_[i][0] == 'G16' else 0), 0)
def solids(S):
    W = (255, 255, 255)
    S['G16'] = gear(330, 20, 68, WHEEL, W, .16); S['G10'] = gear(215, 13, 60, WHEEL, W, .2); S['S24'] = upright(gear(520, 28, 70, WHEEL, W, .16, 6)); S['S16'] = upright(gear(330, 18, 60, WHEEL, W, .18, 5)); S['AXLE'] = lathe([(34, -900), (34, 900)], 12, SHEET, IRON, (1, 1/220)); S['ROD'] = Mesh().add(lathe([(30, -500), (30, 300)], 12, SHEET, IRON, (1, 1/220)), R=rot(256))
    m = Mesh(); N = 20; A = np.linspace(0, 2*np.pi, N+1); Y = np.linspace(-1500, 3000, 13); m.grid([[V(np.sin(a)*1500, y, np.cos(a)*1300) for a in A] for y in Y], [[(150, 160, 214)]*(N+1)]*13, [[(j/N*13, -y/520) for j in range(N+1)] for y in Y], STONE_)
    P = np.array(m.v); a, b, c, _ = m.f[0]; inward = np.cross(P[b]-P[a], P[c]-P[a])@(V(0, P[a][1], 0)-P[a]) > 0; m.f = [f if inward else (f[0], f[2], f[1], f[3]) for f in m.f]
    keep = lambda f: not all(np.hypot(P[i][0]-DISC[0], P[i][1]-DISC[1]) < 780 and P[i][2] < 0 for i in f[:3]); m.f = [f for f in m.f if keep(f)]; S['SHELL'] = m
    m = Mesh(); f = Way(NOFOG); R = 640; m.add(lathe([(.5, 0), (R*.5, 0), (R, 0)], 40, f, [(214, 236, 255), (176, 214, 255), (110, 160, 240)]), R=rot(256)); P = np.array(m.v); m.f = [q if np.cross(P[q[1]]-P[q[0]], P[q[2]]-P[q[0]])[2] >= 0 else (q[0], q[2], q[1], q[3]) for q in m.f]
    for i in range(12): q = i*1024//12; h = 120 if i % 3 == 0 else 76; b = Mesh(); box(b, (-13 if i % 3 else -20, R-150-h+90, 4), (13 if i % 3 else 20, R-60, 12), f, (28, 30, 74)); m.add(b, R=rot(0, 0, q))
    m.add(lathe([(R-16, -30), (R+70, -30), (R+70, 40), (R-16, 40)], 40, WHEEL, GOLD, (12, 1/200)), R=rot(256)); m.add(lathe([(R+430, -60), (R+60, -60)], 40, STONE_, (150, 160, 214), (14, 1/300)), R=rot(256)); S['FACE'] = m
    for n, w, l in (('HOUR', 22, 330), ('MINUTE', 15, 520)): m = Mesh(); m.quad([(-w, -90, 0), (w, -90, 0), (w*.3, l, 0), (-w*.3, l, 0)], f, (24, 22, 60)); m.add(Mesh().add(lathe([(.5, 4), (w*2.2, 4)], 16, f, (24, 22, 60)), R=rot(256))); S[n] = m
    m = Mesh(); m.add(lathe([(16, 0), (16, -1500)], 8, SHEET, IRON, (1, 1/220))); m.add(Mesh().add(lathe([(.5, 26), (120, 22), (150, 6), (150, -6), (120, -22), (.5, -26)], 28, WHEEL, GOLD, (4, 1/200)), R=rot(256)), V(0, -1560, 0)); S['PENDULUM'] = m
    m = Mesh(); m.quad([(-3000, 0, 3000), (3000, 0, 3000), (3000, 0, -3000), (-3000, 0, -3000)], Way(NOFOG), (16, 12, 40)); S['VOID'] = m
    m = Mesh(); box(m, (-150, -16, -46), (150, 0, 46), SHEET, IRON, 1/160); S['PLANK'] = m; S['BOLT'] = lathe([(.5, 12), (26, 10), (30, -10), (.5, -12)], 6, WHEEL, GOLD, (1, 1/60))
PATH = [0, 1, 3, 4, 5, 6]                   # which wheels they climb, one after the other
def climb(b, lag=0):
    """Where on their way: they stay on a wheel, then jump to the next."""
    q = np.clip((b-lag-1.2)/1.75, 0, 4.999); i = int(q); f = q-i; j = ease((f-.62)/.36); a, c = top(PATH[i]), top(PATH[min(i+1, 5)]); return a+(c-a)*j+V(0, 260*j*(1-j)*2, 0), j, norm((c-a)*V(1, 0, 1)), i
def play(s, first=0, last=1 << 30):
    for t in range(first, last):
        b, w = t/BAR, t/60; u = lambda a, c: ease((b-a)/(c-a)); lin = lambda a, c: (b-a)/(c-a); shot = sum(b >= q for q in (2.0, 4.6, 6.9, 8.9, 10.9)); P, j, d, step = climb(b); tick = np.floor(w*8.571/2)+ease((w*8.571/2 % 1)*3.2); sun = norm(V(.10+.12*np.sin(w*.35), .36, -1)); key = np.array((.86, 1.0, 1.36)); wide = 760; roll = 0; lampc = np.array((1.3, .74, .34))
        KP = V(-60, 0, 0)+V(60+70*np.sin(w*.8), P[1]-250-110*(1-u(4.6, 8.4)), -60); KP[0] = P[0]*.5-60
        if shot == 0: q = u(0, 2); eye, see = V(-160-420*q, 1420-760*q, 420+440*q), V(60*q, 1500-1180*q, -1100+900*q); at = V(0, 700, -300); wide = 1300
        elif shot == 1: eye, see = P+V(-330+120*lin(2, 4.6), 150, 500), P+V(0, 90, -60); at = P; wide = 620
        elif shot == 2: eye, see = P+V(230-160*lin(4.6, 6.9), 140, -470), P+V(0, 40, 80); at = P; wide = 620; sun = norm(V(.45, .62, -.8))
        elif shot == 3: eye, see = P+V(120, 70, 640), P+V(-20, 40, -200); at = P; wide = 700; roll = .05*np.sin(w)
        elif shot == 4: q = u(8.9, 10.9); eye, see = V(-250+500*q, P[1]+60, 900), V(0, P[1]+60, -500); at = P; wide = 900
        else: q = u(10.9, 12.8); eye, see = V(-40, 1400+60*q, 560-460*q), V(0, 1430+60*q, -1000); at = V(0, 1330, -200); wide = 760
        chase = u(4.4, 5.2)*(1-u(10.6, 11.0)); hit = max(0, 1-abs(b-10.75)*3); C_ = eye if shot in (0, 5) else P; lamps = [(C_+norm(eye-see)*300+V(-260, 200, 0), 1300, lampc*.62), (C_+V(460, -160, 60), 1000, np.array((.42, .22, .8))), (V(0, P[1]+260, -700), 1000, np.array((.2, .36, .8)))]
        s.row(eye, see, sun, key*1.25, (.34, .34, .56), (.27, .19, .28), (26, 24, 62), (900, 4600), at, wide, lamps, w, 0, -1, .5, .5, (0, 0, 0, max(0, 1-b*2.4)) if b < 6 else (1, 1, 1, ease((b-12.62)/.36)), roll)
        s.put('SHELL', (0, 0, 0)); s.put('VOID', (0, -1400, 0), plain=1); s.put('FACE', DISC+V(0, 0, -30)); s.glow(DISC+V(0, 0, 60), 17, (120, 180, 255), 70)
        s.put('HOUR', DISC+V(0, 0, 6), rot(0, 0, -round(tick*2+300))); s.put('MINUTE', DISC+V(0, 0, 12), rot(0, 0, -round(tick*17)))
        for n, p, up, k, v, c in W_: a = (tick*22*v) % 1024; s.put(n, V(*p), rot(0, 0, a) if up else rot(0, a), k, 0, c); up and s.put('ROD', V(*p), c=(220, 220, 240))
        for i in ((0, 1, 2, 3, 5, 6) if shot == 0 else (0, 1, 2)): p = V(*W_[i][1]); s.put('AXLE', p-V(0, 890, 0))
        s.put('PENDULUM', V(-60, 1900, -640), rot(0, 0, 90*np.sin(w*np.pi*8.571/8)), 1, plain=0)
        for i in range(4): a = V((-1)**i*700, 300+430*i, 330-160*i); s.put('PLANK', a, rot(0, 90*(-1)**i)); s.put('hermit' if i % 2 else 'star', a+V(0, 62, 0), look(norm(V(-(-1)**i*.7, 0, .8)), roll=.12*np.sin(w*3+i)), .95, swing(w*4+i))
        # the four, one behind the other; whoever is on a wheel turns with it
        for i, n in enumerate(('blue', 'pink', 'gold', 'plum')):
            if shot == 5: break
            p, f, d_, k = climb(b, i*.10); o = p+norm(np.cross(see-eye, (0, 1, 0)))*(i-1.5)*88*(1-f*.6)+V(0, 0, 24*(i % 2)); face = d_ if f > .02 or shot in (0, 4) else flat(V(eye[0]-p[0], 0, eye[2]-p[2])+d_*140)
            if .02 < f < .98: runs(s, n, o, d_, w, i, 1, 1.5, up=.2)
            elif shot == 2: scared(s, n, o, face, w, i)
            else: runs(s, n, o, face, w, i, 1, .9)
        for i in range(3): a = w*.5+i*2.1; g = [2, 5, 6][i]; q = top(g)+V(np.sin(a)*120, 58, np.cos(a)*120); s.put(('hermit', 'star', 'crab')[i], q, look(V(np.cos(a), 0, -np.sin(a)), roll=.1*np.sin(w*5)), 1, swing(w*6+i))
        if 4.2 < b < 12.4:
            fall = ease((b-10.95)/1.2); k = 1.9; q = KP-V(0, 700*(1-chase)*(b < 7), 0) if b < 10.9 else V(-380+90*np.sin(w), 990-1500*fall, 60); X = look(norm(V((P[0]-q[0])*.0012, .22, 1 if shot != 2 else -1)), roll=.14*np.sin(w*3)+2.4*fall); q = q+V(0, 34*abs(np.sin(w*4.3)), 260 if shot == 2 else -430 if shot in (1, 3) else -260); who(s, 'kingcrab', q, X, k, swing(w*7), 9000)
            for i in range(10): v = (w*1.6+i/10) % 1; s.glow(q+V((-1)**i*(150+90*v), 40-160*v*v, 120+40*np.sin(i*3)), .55*(1-v), (255, 200, 110), 255)
        if shot == 5:           # out through the face of the clock, after the light
            q = u(11.3, 12.6)
            for i, n in enumerate(('blue', 'pink', 'gold', 'plum')): x = (i-1.5)*150; o = V(x*(1-.35*q), 1270+260*u(12.0, 12.7)+40*abs(np.sin(w*6+i))*(b < 11.35), -220-760*q-20*i); (runs(s, n, o, V(0, 0, -1), w, i, 1.0, 1.2) if b > 11.35 else cheers(s, n, o, V(-x*.002, 0, 1), w, i))
            s.glow(DISC+V(0, 0, 80), 20+60*q, (235, 244, 255), 60+190*q); L = V(0, 1270, -220); [s.put('PLANK', L+V(x, 0, z)) for x in (-300, 0, 300) for z in range(-900, 100, 92)]
        else:
            f = norm(V(.10, .02, 1)); [s.shaft(DISC+V(x, y, 160), V(-.1*np.sign(x or 1)-sun[0], -.36, 1), 330, 2300, 34, (150, 196, 255)) for x, y in ((-330, 160), (0, -160), (330, 180))]
        for i in range(40): q = V(np.sin(i*7.3)*640, (i*197+w*26*(1+i % 3)) % 1700-200+P[1]-600, np.cos(i*4.1)*560); s.glow(q, .10+.05*np.sin(w*2+i), (190, 214, 255), 170)
        [s.say(x, min(1, (b-q0)*7, (q1-b)*7)) for q0, q1, x in WORDS if q0 <= b < q1]
