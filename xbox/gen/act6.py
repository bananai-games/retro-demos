"""The dawn: the light comes home. The signs and the windows go on again, street after street, and on the roof everybody dances,
friends and enemies, until the sun is up."""
from director import *; import director, props, act1; from props import *; from town import lathe, box; from act1 import NEON, SIZE
BARS = 14; WORDS = [(.7, 2.1, 'THE LIGHT COMES HOME'), (5.2, 6.8, 'THE WHOLE CITY IS UP'), (11.0, 13.1, 'MADE WITH CLAUDE')]; OWN = ('roof',); LOW = -430; world.STILL |= {'EDGE', 'SUNRISE', 'FAR'}
def pictures():
    f = director.world.old.noise; n = 256; y, x = np.mgrid[:n, :n]/n; r = np.random.default_rng(111); Y = y*4; row = np.floor(Y).astype(int); X = x*4+.5*(row % 2); g = np.clip(np.minimum(np.minimum(X % 1, 1-X % 1), np.minimum(Y % 1, 1-Y % 1))*22, 0, 1); t = r.uniform(.8, 1.1, (4, 4))[row, np.floor(X).astype(int) % 4]; l = (112+18*f(n, 112, 1.4)+8*f(n, 113, .7))*t*(.45+.55*g); return dict(roof=np.dstack([l*1.02, l*.95, l*1.02]).clip(0, 255))
def solids(S):
    act1.solids(S); [S.pop(n) for n in list(S) if n[:4] in ('UMBR', 'HOLE', 'LID', 'LAMP')]; S['SUNRISE'] = dome([(-90, (90, 40, 60)), (-3, (255, 120, 70)), (0, (255, 176, 90)), (5, (255, 150, 110)), (14, (226, 110, 150)), (30, (110, 90, 190)), (60, (50, 80, 180)), (90, (40, 70, 170))], norm(V(-.12, .05, -1)), (255, 236, 170), 1.0, 14); S['SUNRISE'].f = [(a, c, b, h._replace(kind=h.kind | ADD)) for a, b, c, h in S['SUNRISE'].f]
    m = Mesh(); B, K = Way(LIT, 'brick'), Way(LIT | WET, 'metal')
    for a, b in (((-1240, -400, -1000), (1240, 74, -960)), ((-1240, -400, -1000), (-1200, 74, 1300)), ((1200, -400, -1000), (1240, 74, 1300))): box(m, a, b, B, (226, 214, 236), 1/260); box(m, (a[0]-8, 74, a[2]-8), (b[0]+8, 88, b[2]+8), K, (150, 156, 190), 1/200)
    S['EDGE'] = m; m = Mesh(); m.add(lathe([(150, 60), (150, 250), (156, 252), (156, 262), (128, 262), (128, 230), (.5, 230)], 22, Way(LIT | WET, 'planks'), [(230, 170, 130)]*5+[(60, 120, 160)]*2, (6, 1/200))); [m.add(lathe([(9, 0), (9, 70)], 6, K), V(110*f, 0, 110*g)) for f in (1, -1) for g in (1, -1)]; [m.add(lathe([(153, y), (157, y+6), (153, y+12)], 22, K), V(0, 0, 0)) for y in (90, 200)]; S['TANK'] = m
    m = Mesh(); [box(m, (x-9, 0, -9), (x+9, 560, 9), K, (130, 136, 170), 1/160) for x in range(-660, 661, 220)]; [box(m, (-670, y-7, -7), (670, y+7, 7), K, (130, 136, 170), 1/160) for y in (300, 552)]
    for i in range(6): m.add(pipe([(-660+220*i, 300, 0), (-440+220*i, 552, 0)], 5, K, (130, 136, 170), 5))
    S['FRAME'] = m; m = Mesh(); box(m, (-90, 0, -70), (90, 110, 70), K, (200, 206, 226), 1/150); m.add(lathe([(56, 110), (56, 122), (.5, 122)], 16, K, (90, 94, 120))); S['FAN'] = m
def plan():
    r = np.random.default_rng(118); o = []
    for x, z in [(x, z) for z in (-1750, -2400, -3200) for x in range(-3300, 3301, 520)]+[(f*(1750+q*620), z) for f in (1, -1) for q in range(2) for z in range(-1150, 1500, 470)]:
        k = int(r.integers(5)); q = (k, V(x+r.uniform(-60, 60), LOW-r.uniform(0, 330)-(90 if x*x < 9e5 else 0), z), rot(0, -256) if z < -1300 else rot(0, 512*(x > 0)), int(r.integers(10)), np.hypot(x, z)/2300+r.uniform(-.1, .25)); o.append(q)
    return o
HOUSES = plan()
def play(s, first=0, last=1 << 30):
    for t in range(first, last):
        b, w = t/BAR, t/60; u = lambda a, c: ease((b-a)/(c-a)); lin = lambda a, c: (b-a)/(c-a); shot = sum(b >= q for q in (2.6, 4.9, 7.4, 9.7)); beat = b*4*np.pi; dawn = u(1.5, 11.5); hop = lambda i: abs(np.sin(beat/2+i*.4)); far = s
        if shot == 0: q = u(0, 2.6); eye, see = V(-500+420*q, 560-250*q, 1500-250*q), V(0, 60+120*q, -900); at = V(0, 0, 0); wide = 1100
        elif shot == 1: q = lin(2.6, 4.9); eye, see = V(330-560*q, 92+10*q, 900), V(-30+50*q, 150, 100); at = V(0, 0, 330); wide = 620
        elif shot == 2: q = lin(4.9, 7.4); eye, see = V(-720+1440*q, 130, 640), V(-330+660*q, 110, -120); at = V(-330+660*q, 0, 0); wide = 760
        elif shot == 3: q = lin(7.4, 9.7); a = -.62+1.24*q; eye, see = V(np.sin(a)*1500, 190, np.cos(a)*1500-160), V(0, 350, -240); at = V(0, 0, 0); wide = 1150
        else: q = u(9.7, 13); eye, see = V(-90*(1-q), 120+76*q, 1010+390*q), V(0, 262+26*q, -200); at = V(0, 0, 80); wide = 1000
        night, day = np.array((.74, .80, 1.2)), np.array((1.42, 1.06, .78)); sun = norm(V(-.62, .62-.12*dawn, .52)); on = b*1.35-.25
        lamps = [(V(-700, 330, 120), 1100, np.array(act1.PINK)*(1-.6*dawn)), (V(700, 330, 120), 1100, np.array(act1.CYAN)*(1-.6*dawn)), (V(0, 480, 60), 900, np.array((1, .7, .3))*(.9*(1-.5*dawn))*(b > 9.7))]
        s.row(eye, see, sun, night*(1-dawn)+day*dawn, mix((.24, .22, .42), (.50, .44, .56), dawn), mix((.16, .11, .24), (.40, .25, .26), dawn), mix((46, 28, 76), (246, 150, 120), dawn), (1500, 9500), at, wide, lamps, w, 0, .75-.2*dawn, .42, .5, (0, 0, 0, max(1-b*3 if 0 else 0, ease((b-13.62)/.34))) if b > 1 else (1, 1, 1, max(0, 1-b*2.4)), ground='roof', tile=1/420, bump=3, confetti=np.clip((b-7.2)*.8, 0, 1)*.9)
        s.put('NIGHT', s.eye, c=(255*(1-.92*dawn),)*3); s.put('SUNRISE', s.eye, c=(236*dawn,)*3); s.put('FAR', V(0, -700, 0), c=mix((255, 255, 255), (255, 170, 160), dawn), plain=1); sunp = V(-1500, -900+5400*u(5.5, 13), -17000); s.glow(sunp, 60, (255, 236, 190), 255*u(5, 8)); s.glow(sunp, 190, (255, 170, 100), 130*u(4, 9))
        s.put('EDGE', (0, 0, 0)); TK = V(690, 0, -330); s.put('TANK', TK); s.put('FRAME', V(0, 0, -620)); s.put('FAN', V(-930, 0, 420), rot(0, 90)); s.put('FAN', V(960, 0, 520), rot(0, -60))
        src = V(0, 900, -900)
        for k, p, R, g, d in HOUSES:
            k_ = np.clip((on-d)*5, 0, 1); s.put(f'HOUSE{k}', p, R, 1, 0, mix(mix((46, 46, 74), (170, 160, 186), k_), (255, 214, 196), .6*dawn*k_), plain=1)
            if g > 6 and k > 2: continue
            q = p+R@V(26, 760+90*(k % 3), 0); face = np.eye(3)
            if on > d and not (on < d+.25 and t % 5 < 2): s.put(f'SIGN{g}', q, face, 1.5, last=1, plain=1); s.glow(q, 6, tuple(255*x for x in NEON[g]), 70*(1-.5*dawn))
            if d-.55 < on < d+.12 and shot < 2: props.stream(s, src, q, w*.9, tuple(255*x for x in NEON[g]), 5, 1.9, late=g*.17+p[0]*.001, bow=300)
        AIR = V(-560-300*(shot == 4)+50*np.sin(w*.7), 560+24*np.sin(w*1.5), -420) if shot > 0 else V(-60*np.sin(w*.8), 660+18*np.sin(w*1.4), -760); X = look(norm(V(.30 if shot else .1, -.12, 1)), roll=.12*np.sin(beat/4)); l = props.airship(s, AIR, X, 1.75, w, hop(0)); s.glow(l, 3.4+1.5*hop(1), (255, 226, 150), 170)
        if shot > 0 or b > 1.2:       # the giants
            T = V(480, 330-900*(1-u(2.4, 4.4))+30*hop(2), -1250); keep = s.wet, s.wide; s.wet, s.wide = -1, 0; [None for _ in kraken(s, T, look(norm(V(-.14+.1*np.sin(w), -.10, 1)), roll=.10*np.sin(beat/4)), 3.4, w*1.6, 210, wide=230, curl=.40, wild=.5, reach=2.5, rise=u(2.4, 4.4))]; s.wet, s.wide = keep          # so far behind that neither its shadow nor its mirror picture is seen
            who(s, 'kingcrab', V(-640, 118+34*hop(1), -260), look(V(.34, 0, 1), roll=.12*np.sin(beat/2)), 1.75, swing(beat), 6000)
            X = look(norm(V(-.62, -.22+.05*np.sin(w*2), 1)), roll=.12*np.sin(beat/4)); k = 1.55; h = TK+V(-60+24*np.sin(beat/4), 372+16*hop(0), 90); who(s, 'moray', h, X, k, swing(w*5), 6000); A, B, C, D_ = h-X@V(0, 8, 30)*k, h-X@V(0, -8, 110)*k, TK+V(20, 420, -40), TK+V(0, 180, -20); neck(s, [A*(1-v)**3+B*3*v*(1-v)**2+C*3*v*v*(1-v)+D_*v**3 for v in np.linspace(0, 1, 11)], k)
        for i, n in enumerate(('gold', 'pink', 'blue', 'plum')):
            x = (i-1.5)*(150 if shot == 4 else 170); p = V(x, 0, 330-abs(x)*.12)
            if shot == 0: runs(s, n, V(x*.8, 0, 700-560*u(.2, 2.6)), V(0, 0, -1), w, i)
            else: turn = 1024*ease(((b*2+i*.25) % 4-3.2)/.7)*(shot >= 2); cheers(s, n, p, V(np.sin(turn*np.pi/512)-x*.0010, 0, np.cos(turn*np.pi/512)), w, i, 1.08, beat=beat/2+i*.0)
        if shot > 0:
            for i, n in enumerate(ENEMIES): x = (i-4)*142; up = 66 if n in ('jelly', 'puffer') else 0; step = 40*np.sin(beat/4)*(1 if shot != 4 else .5); who(s, n, V(x+step, 66+up+44*hop(i*2), 40-46*(i % 2)), look(V(-x*.0007, 0, 1), roll=.16*np.sin(beat/2+i*.4)), 1.1, swing(beat+i), 4000, (150, 152, 176) if n == 'hunter' else (255, 255, 255))
        for i in range(7):
            g = u(4.2+i*.10, 4.7+i*.10); q = V((i-3)*176+(-34 if i < 3 else 34), 440, -590); H = (act1.PINK, act1.CYAN)[i > 2]
            if g > .01: c_ = 1 if b > 5.4 or t % 6 < 4 else .4; s.put(f'LETTER_{i}', q, rot(0, 0, 12*np.sin(beat/4+i)), (2.6+.12*hop(i))*g, 0, (255*c_,)*3); s.glow(q-V(0, 0, 16), 7, tuple(255*x for x in H), 88*g*c_)
        if b > 6:       # fireworks, while it is still dark enough
            for j in range(3):
                v = (w*.55+j*.36) % 1; n_ = int(w*.55+j*.36)*4+j; c = V(np.sin(n_*2.7)*1700, 1050+300*np.cos(n_*1.9), -2300); [s.glow(c+V(np.cos(i*2.4)*np.sqrt(1-((i+.5)/8-1)**2), (i+.5)/8-1, np.sin(i*2.4)*np.sqrt(1-((i+.5)/8-1)**2))*520*(1-(1-v)**3)-V(0, 260*v*v, 0), 2.1*(1-v)+.5, tuple(255*x for x in NEON[n_ % 10]), 255*(1-v**2)*(1-.35*dawn)) for i in range(16)]
        [s.say(x, min(1, (b-q0)*7, (q1-b)*7)) for q0, q1, x in WORDS if q0 <= b < q1]
