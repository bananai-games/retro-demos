"""The haunted house: a torch in the dark, shadows as tall as the wall, and a lantern that is not a lantern."""
from director import *; import director
BARS = 13; WORDS = [(.5, 1.9, 'THE HAUNTED HOUSE'), (3.6, 5.0, 'ONE TORCH'), (5.3, 6.6, 'REAL SHADOWS'), (8.9, 10.2, 'NOT A LANTERN!')]
MOON = norm(V(-.35, .42, -.62)); WOOD, PAPER, PLAIN_ = Way(LIT, 'planks'), Way(LIT, 'paper'), Way(LIT); director.STILL_LIT |= {'ROOM', 'HALLWAY', 'HILL', 'WINDOW'}
NIGHT_ = [(-90, (10, 10, 26)), (0, (58, 50, 92)), (8, (44, 40, 86)), (30, (20, 22, 58)), (90, (8, 10, 32))]
hill = lambda x, z: 150*np.exp(-(x/900)**2-((z+1500)/800)**2)+18*np.sin(x/170)*np.sin(z/210)*np.clip((abs(x)-140)/200, 0, 1)
def frame(m, at, R, w, h, c=(206, 160, 70)):
    o = Mesh(); [box(o, a, b, PLAIN_, c) for a, b in (((-w-14, -h-14, 0), (-w, h+14, 16)), ((w, -h-14, 0), (w+14, h+14, 16)), ((-w, h, 0), (w, h+14, 16)), ((-w, -h-14, 0), (w, -h, 16)))]; m.add(o, V(*at), R)
def candles(m, at, k=1.):
    o = lathe([(26, 0), (28, 6), (6, 14), (5, 80), (9, 86), (5, 92), (4, 120)], 9, PLAIN_, (200, 160, 80))
    for x in (-34, 0, 34): o.add(lathe([(9, 0), (10, 10), (6, 12), (6, 44), (.5, 45)], 7, PLAIN_, (244, 236, 214)), V(x, 104+16*(x == 0), 0))
    box(o, (-36, 100, -3), (36, 107, 3), PLAIN_, (200, 160, 80)); m.add(o, V(*at), k=k)
def solids(S):
    r = np.random.default_rng(41); S['NIGHT'] = dome(NIGHT_, norm(V(-.35, .30, -.62)), (170, 180, 230), .9, 60); S['NIGHT'].f = [(a, c, b, h) for a, b, c, h in S['NIGHT'].f]
    c, m = ground(hill, -2200, 2200, -3000, 1400, 48, Way(LIT, 'jungle'), lambda x, z: mix((150, 146, 170), (230, 206, 180), np.clip(1.4-abs(x)/70, 0, 1)), 1/260); m.v = [p+c for p in m.v]; S['HILL'] = m
    m = Mesh(); g = (150, 136, 166)          # the house, from outside
    for a, b in (((-430, 0, -300), (430, 520, 0)), ((-430, 0, -300), (-170, 760, 40)), ((170, 0, -320), (400, 640, 30)), ((-80, 500, -220), (110, 900, -40))): box(m, a, b, WOOD, g, 1/190)
    def roof(x0, x1, y, z0, z1, h):
        k = V((x0+x1)/2, y+h, (z0+z1)/2); P = [V(x0-36, y-14, z0-36), V(x1+36, y-14, z0-36), V(x1+36, y-14, z1+36), V(x0-36, y-14, z1+36)]
        for i in range(4): a, b = P[(i+1) % 4], P[i]; T = [m.point(q, (86, 74, 112), t) for q, t in ((a, (0, 0)), (b, (3, 0)), (k, (1.5, 3)))]; m.face(*T, WOOD); m.face(T[0], T[2], T[1], WOOD)
    roof(-430, -170, 760, -300, 40, 420); roof(170, 400, 640, -320, 30, 330); roof(-80, 110, 900, -220, -40, 460); roof(-430, 430, 520, -300, 0, 200)
    for x, y, z, w, h in ((-300, 600, 41, 44, 70), (-300, 250, 41, 50, 74), (285, 480, 31, 40, 64), (285, 230, 31, 50, 70), (15, 720, -39, 34, 54), (-110, 330, 1, 34, 56), (110, 330, 1, 34, 56)):
        m.quad([(x-w, y-h, z), (x+w, y-h, z), (x+w, y+h, z), (x-w, y+h, z)], Way(NOFOG), (255, 190, 70)); box(m, (x-4, y-h, z), (x+4, y+h, z+5), PLAIN_, (60, 50, 70)); box(m, (x-w, y-4, z), (x+w, y+4, z+5), PLAIN_, (60, 50, 70)); frame(m, (x, y, z-4), np.eye(3), w, h, (110, 96, 130))
    box(m, (-66, 0, 0), (66, 210, 8), PLAIN_, (24, 16, 30)); frame(m, (0, 100, 0), np.eye(3), 66, 110, (130, 110, 140)); box(m, (-150, 0, 0), (150, 14, 120), WOOD, g, 1/150); box(m, (-160, 236, 0), (160, 256, 130), WOOD, (96, 84, 120), 1/150)
    for x in (-140, 140): m.add(lathe([(13, 0), (10, 230), (14, 238)], 8, WOOD, g, (1, 1/150)), V(x, 6, 112))
    S['HOUSE'] = m
    for k in range(2):
        m = Mesh(); q = np.random.default_rng(420+k)
        def branch(p, d, l, w, n):
            e = p+d*l; u = norm(np.cross(d, (.2, .1, 1))); v = np.cross(d, u); A = [[m.point(c+(u*np.cos(a)+v*np.sin(a))*R, (120, 104, 126), (a, i)) for a in np.linspace(0, 2*np.pi, 6)] for i, (c, R) in enumerate(((p, w), (e, w*.62)))]; [m.four(A[0][j], A[1][j], A[1][j+1], A[0][j+1], PLAIN_) for j in range(5)]
            if n: [branch(e, norm(d*.8+V(*q.normal(0, .55, 3))*V(1, .7, 1)+V(0, .1, 0)), l*q.uniform(.6, .8), w*.6, n-1) for _ in range(3 if n > 1 else 2)]
        branch(V(0, -20, 0), norm(V(.1*(1-2*k), 1, 0)), 210, 34, 4); S[f'DEAD{k}'] = m
    m = Mesh()
    for i in range(7): x = i*44; box(m, (x-5, 0, -5), (x+5, 120+10*(i % 2), 5), PLAIN_, (90, 84, 110)); m.add(lathe([(9, 0), (.5, 24)], 4, PLAIN_, (120, 110, 140)), V(x, 120+10*(i % 2), 0))
    box(m, (-6, 30, -4), (270, 38, 4), PLAIN_, (90, 84, 110)); box(m, (-6, 96, -4), (270, 104, 4), PLAIN_, (90, 84, 110)); S['FENCE'] = m
    m = Mesh(); q = Way(LIT, 'rock'); box(m, (-40, -6, -9), (40, 84, 9), q, (170, 170, 190), 1/90); m.add(lathe([(40, -9), (40, 9)], 18, q, (170, 170, 190), (2, 1/60)), V(0, 84, 0), rot(256)); S['GRAVE'] = m; m.quad([(-39, 60, 9.5), (39, 60, 9.5), (30, 112, 9.5), (-30, 112, 9.5)], q, (170, 170, 190))
    m = Mesh(); c = (220, 190, 190)          # the great room
    def wall(a, b, how, c, k):
        """Many small squares, so that the lamps can be seen on it."""
        a, b = V(*a), V(*b); d = b-a; flat_ = V(d[0], 0, d[2]); n = max(2, int(np.linalg.norm(flat_)/130)); v = max(2, int(abs(d[1])/130)); K = [[m.point(a+flat_*i/n+V(0, d[1]*j/v, 0), c, (np.linalg.norm(flat_)*i/n*k, -d[1]*j/v*k)) for i in range(n+1)] for j in range(v+1)]
        for p, q in zip(K, K[1:]): [m.four(p[i], p[i+1], q[i+1], q[i], how) for i in range(n)]
    def floor(x0, x1, z0, z1, y, how, c, k, up=1):
        X, Z = np.linspace(x0, x1, max(3, int((x1-x0)/130))), np.linspace(z1, z0, max(3, int((z1-z0)/130))); K = [[m.point((x, y, z), c, (x*k, z*k)) for x in X] for z in Z]
        for p, q in zip(K, K[1:]): [m.four(*((p[i], p[i+1], q[i+1], q[i])[::up]), how) for i in range(len(X)-1)]
    def lined(a, b): wall(a, (b[0], 190, b[2]), WOOD, (150, 116, 100), 1/180); wall((a[0], 190, a[2]), b, PAPER, c, 1/420)
    lined((-820, 0, -900), (820, 900, -900)); lined((-820, 0, 700), (-820, 900, -900)); lined((820, 0, -900), (820, 900, 700)); lined((820, 0, 700), (-820, 900, 700)); floor(-820, 820, -900, 700, 0, WOOD, (170, 130, 110), 1/210); floor(-820, 820, -900, 700, 900, WOOD, (90, 70, 70), 1/260, -1); floor(-210, 210, -700, 600, 2, PLAIN_, (150, 40, 56), 1); floor(-190, 190, -680, 580, 3, PLAIN_, (110, 26, 44), 1)
    box(m, (-820, 190, -900), (820, 206, -880), PLAIN_, (120, 90, 70)); S['ROOM'] = m
    m = Mesh(); X = V(0, 0, 0)
    lined((-270, 0, -400), (270, 460, -400)) if 0 else None; lined((-270, 0, 0), (-270, 460, -400)); lined((270, 0, -400), (270, 460, 0)); floor(-270, 270, -400, 0, 0, WOOD, (170, 130, 110), 1/210); floor(-270, 270, -400, 0, 460, WOOD, (110, 86, 80), 1/260, -1); floor(-110, 110, -400, 0, 2, PLAIN_, (140, 36, 52), 1); S['HALLWAY'] = m
    m = Mesh(); R = [rot(0, 256), rot(0, -256)]          # what is on the corridor's walls
    for f in (0, 1):
        x = -268 if f == 0 else 268; s_ = 1 if f == 0 else -1; box(m, (min(x, x+s_*12), 0, -270), (max(x, x+s_*12), 290, -130), WOOD, (120, 90, 84), 1/160); frame(m, (x, 145, -200), R[f], 70, 145, (150, 120, 90)); m.add(lathe([(7, -7), (9, 0), (7, 7)], 7, Way(LIT | WET), (250, 200, 90)), V(x+s_*20, 140, -150))
        box(m, (min(x, x+s_*40), 238, -34), (max(x, x+s_*40), 244, -26), PLAIN_, (200, 160, 80)); m.add(lathe([(12, 0), (13, 6), (7, 8), (7, 40), (.5, 41)], 7, PLAIN_, (240, 230, 206)), V(x+s_*40, 244, -30)); frame(m, (x, 270, -350), R[f], 40, 52)
    S['DOORS'] = m
    m = Mesh()          # the furniture, that throws its shadow
    box(m, (-760, 0, -880), (-420, 210, -700), WOOD, (150, 96, 80), 1/170); box(m, (-740, 210, -880), (-440, 470, -800), WOOD, (150, 96, 80), 1/170); box(m, (-740, 190, -700), (-440, 204, -640), PLAIN_, (240, 236, 220))
    for i in range(11): h = 250-abs(i-5)*26; m.add(lathe([(14, 0), (15, h), (12, h+4), (.5, h+2)], 9, Way(LIT | WET), (214, 200, 150)), V(-730+i*28, 470, -840))
    for i in range(14): box(m, (-735+i*21, 204, -700), (-725+i*21, 211, -662), PLAIN_, (30, 26, 34))
    box(m, (560, 0, -860), (690, 430, -760), WOOD, (156, 104, 80), 1/170); m.add(lathe([(.5, 4), (46, 4), (50, 0), (50, -8)], 20, PLAIN_, (244, 236, 210)), V(625, 350, -758), rot(256)); m.add(lathe([(70, 0), (.5, 90)], 4, WOOD, (156, 104, 80)), V(625, 430, -810), rot(0, 128)); box(m, (621, 350, -752), (629, 386, -748), PLAIN_, (20, 20, 20)); box(m, (621, 346, -752), (650, 354, -748), PLAIN_, (20, 20, 20))
    for x, z in ((-600, -200), (600, -300)): m.add(lathe([(70, 0), (60, 12), (14, 24), (12, 120), (130, 130), (136, 138), (.5, 140)], 16, WOOD, (170, 116, 90), (4, 1/90)), V(x, 0, z)); candles(m, (x, 140, z), .9)
    S['THINGS'] = m; m = Mesh()
    for f, x in ((1, -240), (-1, 240)): frame(m, (x, 520, -898), np.eye(3), 90, 120); m.quad([(x-90, 400, -890), (x+90, 400, -890), (x+90, 640, -890), (x-90, 640, -890)], PLAIN_, (54, 44, 66)); S['FRAMES'] = m
    m = Mesh(); m.add(lathe([(4, 0), (4, 220)], 5, PLAIN_, (120, 100, 60))); m.add(lathe([(150, -10), (158, 0), (150, 10), (142, 0), (150, -10)], 24, PLAIN_, (220, 176, 80))); m.add(lathe([(.5, -60), (24, -36), (12, 0), (30, 40), (4, 60)], 12, PLAIN_, (220, 176, 80)))
    for i in range(8): a = i*np.pi/4; p = V(np.cos(a)*150, 0, np.sin(a)*150); m.add(lathe([(16, 0), (18, 8), (8, 10), (8, 50), (.5, 52)], 7, PLAIN_, (244, 236, 214)), p); box(o := Mesh(), (0, -4, -4), (150, 4, 4), PLAIN_, (220, 176, 80)); m.add(o, R=rot(0, -i*128))
    S['CHANDELIER'] = m; m = lathe([(9, -60), (11, 20), (20, 34), (22, 46), (.5, 48)], 9, WOOD, (190, 130, 90), (1, 1/60)); S['TORCH'] = m
    m = Mesh(); m.quad([(-130, 0, 0), (130, 0, 0), (130, 380, 0), (-130, 380, 0)], Way(NOFOG), (120, 140, 214)); [box(m, a, b, PLAIN_, (90, 70, 80)) for a, b in (((-6, 0, 0), (6, 380, 10)), ((-130, 120, 0), (130, 130, 10)), ((-130, 250, 0), (130, 260, 10)))]; frame(m, (0, 190, 0), np.eye(3), 130, 190, (120, 90, 80)); S['WINDOW'] = m
FLASH = [.7, 1.75, 4.6, 7.05, 7.3, 9.4]; bolt = lambda b: sum(np.exp(-(b-f)*14)*(1 if (b-f)*60 % 7 < 5 else .4) for f in FLASH if b >= f)
def flame(s, at, w, k=1., c=(255, 170, 70)): s.put('*glow', at, s.R.T, 2.6*k*(1+.1*np.sin(w*23)), 1, c, 170); [s.put('*glow', at+V(5*np.sin(w*11+j*2), 10*j+12*((w*2.3+j*.4) % 1), 0)*k, s.R.T@np.diag([.6, 1.25, 1]), (.72-.17*j)*k, 1, (255, 220-46*j, 110-30*j), 240) for j in range(3)]
def play(s, first=0, last=1 << 30):
    CX = 6000; peep = [(2, 'urchin', -230, -170, 3.4, 5.0), (1, 'octopus', 190, -190, 3.8, 5.3), (0, 'star', -30, -230, 4.3, 5.7), (3, 'crab', 150, -130, 5.0, 6.9), (4, 'cuttle', -190, -150, 5.3, 6.9), (5, 'hunter', -20, -210, 5.75, 6.9)]
    E1 = keys([(-1, (260, 330, 900)), (0, (230, 300, 820)), (1.2, (80, 210, 420)), (2.2, (0, 170, 60)), (4, (0, 170, 0))], 10); E2 = keys([(2, (60, 290, 670)), (3, (120, 270, 650)), (4.2, (-170, 280, 660)), (5.4, (-60, 300, 670)), (6.3, (170, 280, 660)), (7, (150, 260, 650)), (7.6, (60, 240, 640)), (8.8, (-60, 240, 600))], 10)
    for t in range(first, last):
        b, w = t/BAR, t/60; z = bolt(b); shake = lambda k: V(np.sin(w*31)+np.sin(w*17), np.cos(w*27), 0)*k; part = 0 if b < 2.2 else 1 if b < 8.55 else 2; kw = {}
        if part == 0:
            walk = -150-330*b; eye, see = V(*E1(b))+V(0, 0, walk*.55), V(0, 200+170*(1-ease(b/2)), -1500*(.6+.2*b)); eye[1] = max(eye[1], hill(eye[0], eye[2])+70); sun, warm, amb, sky, fogc, f_ = MOON, (np.array((.34, .42, .72))+z*np.array((.9, 1., 1.3))), (.12, .11, .19), (.12, .14, .26), mix((46, 42, 82), (150, 156, 210), min(1, z)*.6), (900, 6000); H = V(-75, 0, walk); T = H+V(50, 122+hill(-75, walk), -40); lamp, lc, lr = T, np.array((1.5, .95, .4))*(1+.12*np.sin(w*17)), 260; wide = 1100
        elif part == 1:
            on = 1-ease((b-6.85)/.12); lure = ease((b-7.55)/.35); T = V(-28+10*np.sin(w*1.1), 96+6*np.sin(w*1.9), 96); aim = norm(V(.36*np.sin(w*.9+.6), .17+.05*np.sin(w*1.3), -1)); eye, see = V(*E2(b)), V(0, 250+60*ease((b-4.8)/.8)-100*ease((b-6.6)/.6), -420); lamp, lc, lr = T+V(0, 10, 0), np.array((1.3, .8, .34))*on*(1+.12*np.sin(w*17)), 150; sun, amb, sky, fogc, f_ = -aim, mix((.13, .11, .19), (.30, .34, .52), min(1, z*.8)), mix((.05, .05, .11), (.3, .36, .6), min(1, z*.8)), (6, 5, 14), (1500, 4200); warm = np.array((3.1, 2.25, 1.15))*on*(1+.07*np.sin(w*19)+.05*np.sin(w*31)); kw = dict(net='cookie', torch=(T, 74, 130, 1750))
            B = V(0, 270+20*np.sin(w*1.9), -700+240*ease((b-7.7)/.8)); BR = look(norm(V(0, 150, 330)-B), roll=.1*np.sin(w*1.3)); bk = 1.5
            l = B+BR@LURE*bk
            if b > 7.5: lamp, lc, lr = l, np.array((1.9, 1.5, .8))*lure, 330; a_ = norm(V(0, 60, 240)-l); kw = dict(net='cookie', torch=(l, 96, 100, 1500)); sun, warm = -a_, np.array((2.0, 1.6, .85))*lure
            wide = 900
        else:
            go = 560*(b-8.55)*1.0; zz = -400-go*2.2; near = 640-250*ease((b-9.2)/1.6)+130*ease((b-11.0)/.6); B = V(CX+60*np.sin(w*1.4), 250+18*np.sin(w*3), zz+near); BR = look(norm(V(CX, 130, zz)-B), roll=.12*np.sin(w*1.7)); bk = 1.65; l = B+BR@LURE*bk; back = ease((b-9.75)/.01)*(b < 10.75); lamp, lc, lr = l, np.array((1.7, 1.3, .7)), 360; a_ = norm(V(CX, 40, zz-260)-l); sun, warm = -a_, np.array((2.3, 1.8, .95))*(1+.06*np.sin(w*13)); kw = dict(net='cookie', torch=(l, 104, 110, 2000)); amb, sky, fogc, f_, wide = (.30, .27, .40), (.16, .15, .26), (8, 6, 18), (900, 3200), 900
            if back: eye, see = V(CX-196, 412, zz+near+330), V(CX+30, 90, zz-100)
            else: eye, see = V(CX+120*np.sin(w*.5), 105+30*np.sin(w*.7), zz-560-90*np.sin(b)), V(CX, 170, zz+200)
            eye = eye+shake(3); z *= .3
        white_ = ease((b-12.35)/.5); veil = (6, 6, 18, 255*max(1-ease(b/.4), ease((b-2.05)/.13)*(1-ease((b-2.2)/.25)), ease((b-8.42)/.12)*(1-ease((b-8.56)/.2)))) if b < 11 else (226, 240, 255, 255*white_)
        if z > .3 and veil[3] < 10: veil = (190, 206, 255, 90*min(1, z))
        s.row(eye+V(4*np.sin(w), 4*np.sin(w*1.4), 0), see, sun, warm, amb, sky, fogc, f_, V(0, 100, walk-300) if part == 0 else V(0, 200, -400) if part == 1 else V(CX, 100, zz-200), wide, lamp, lc, lr, None, w, 0, 0, .5+.3*min(1, z), over=veil, roll=.03*np.sin(w*.9)*(1+part), b=(900, 160, -1500, 60, 1300, 0, 0, 2.6, LOOK.get('drop', 0), 170, 190, 240, 110) if part == 0 else (240, 5, 6, 4, 1000, 0, 0, 2.2, LOOK.get('glow', 0), 255, 220, 170, 90), **(kw or dict(net='dry')))
        title(s, b, WORDS)
        if part == 0:
            s.put('NIGHT', eye); m = eye+norm(V(-.35, .30, -.62)*V(1, 1, 1))*15000; s.put('MOON', m, s.R.T, 24, 1, (236, 240, 255)); s.put('MOON.', m, s.R.T, 70, 1, (120, 130, 220), 130); s.put('HILL', (0, 0, 0)); s.put('HOUSE', V(0, 140, -1560)); s.put('*glow', V(0, 700, -1500), s.R.T, 12, 1, (90, 80, 190), 60)
            for i in range(9): f = -1 if i & 1 else 1; q = V(f*(330+(i*97 % 340)), 0, 200-i*210); s.put(f'DEAD{i//2 % 2}', q+V(0, hill(q[0], q[2]), 0), rot(0, i*330), .8+.09*(i % 4)); q = V(f*(170+(i*53 % 120)), 0, 60-i*170); s.put('GRAVE', q+V(0, hill(q[0], q[2]), 0), rot(14*(i % 3-1), 60*f, 20*np.sin(i)), 1)
            for i in range(10): f = -1 if i & 1 else 1; s.put('FENCE', V(f*150, hill(150, 200-(i//2)*300), 200-(i//2)*300), rot(0, 256))
            if .7 < b < .86 or 1.75 < b < 1.86: s.put('*bolt', V(-1500 if b < 1 else 1300, 1600, -5200), s.R.T@np.diag([.4, 1, 1]), 22, 1, (235, 240, 255), 255)
            for i, n in enumerate(FRIENDS): p = V(-75+50*i, 0, walk+60*(i % 2)); p[1] = hill(p[0], p[2]); runs(s, n, p, V(.1*np.sin(w+i), 0, -1), w, i, .9, .55, up=.5)
            for i in range(4): k = 3.4+i; q = V((-1 if i & 1 else 1)*(420+60*i), 90+20*np.sin(w*2+i), -500-260*i); who(s, ENEMIES[i*2], q, look(flat(V(0, 0, walk)-q)), 1, swing(w*4+i), 900) if b > .5+i*.3 else None
            flame(s, T+V(0, 40, 0), w); s.put('TORCH', T, np.eye(3), .9)
        elif part == 1:
            s.put('ROOM', (0, 0, 0)); s.put('THINGS', (0, 0, 0)); s.put('FRAMES', (0, 0, 0)); s.put('CHANDELIER', V(0, 690, -330), rot(40*np.sin(w*1.2), w*20, 50*np.sin(w*1.5))); s.put('WINDOW', V(-815, 300, -330), rot(0, 256), c=tuple(np.minimum(255, 90+165*min(1, z)*np.ones(3)))); s.put('WINDOW', V(815, 300, -330), rot(0, -256), c=tuple(np.minimum(255, 90+165*min(1, z)*np.ones(3))))
            for i, n in enumerate(FRIENDS):
                p = V((-70, 66, -190, 180)[i], 0, (150, 210, 200, 240)[i]); afraid = b > 5.2 or z > .3; d = V(.3*np.sin(w*.9+i), 0, -1)
                if b < 2.9: runs(s, n, p+V(0, 0, 330*(1-ease((b-2.2)/.7))), d, w, i, .95, .6, up=.5)
                elif afraid: scared(s, n, p+V(0, 0, 90*ease((b-7.7)/.6)), d, w, i, .95)
                else: cheers(s, n, p, d, w, i, .95, .08)
            if on > .05: flame(s, T+V(0, 18, 0), w, .7*on)
            s.put('TORCH', T-V(0, 16, 0), np.eye(3), .62)
            for i, n, x, zz, b0, b1 in peep:
                k = ease((b-b0)/.22)*(1-ease((b-b1)/.2)); j = 42*abs(np.sin(w*5+i)); f = np.sign(x)
                if k > .02: p = V(x, -110+186*k+1.5*j*k, zz); who(s, n, p, look(flat(V(0, 0, 420)-p), roll=.2*np.sin(w*5+i)), 1.05, swing(w*9+i), 1100)
            q = V(-590, 262, -600); b < 7 and who(s, 'hermit', q+V(0, 8*abs(np.sin(w*6)), 0), look(V(0, 0, -1)), .95, swing(w*12))
            for i, (n, x) in enumerate((('jelly', -240), ('puffer', 240))): s.put(n, V(x, 520, -872), look(norm(V(eye[0]-x, eye[1]-520, 1300))), .92, .5, (150, 140, 170), plain=1)
            if b > 7.05: s.put('*glow', l, s.R.T, 3.6*lure, 1, (255, 226, 150), 230*lure); z > .15 or lure > .05 and who(s, 'boss', B, BR, bk, swing(w*3), 3000)
            if b > 7.05 and z > .15: who(s, 'boss', B, BR, bk, swing(w*3), 3000)
        else:
            i0 = int((-eye[2])//400)-6
            for i in range(max(0, i0), i0+13): s.put('HALLWAY', V(CX, 0, -400*i)); s.put('DOORS', V(CX, 0, -400*i)); (i % 2 == 0) and [s.put('*glow', V(CX+x, 296, -400*i-30), s.R.T, .8+.1*np.sin(w*15+i), 1, (255, 170, 80), 200) for x in (-228, 228)]
            for i, n in enumerate(FRIENDS): runs(s, n, V(CX+(-140, -45, 50, 145)[i]+16*np.sin(w*3+i*2), 0, zz-(0, 90, 20, 110)[i]), V(.12*np.sin(w*2+i), 0, -1), w, i, 1, 1.5, up=1.2)
            who(s, 'boss', B, BR, bk, swing(w*9), 3000); s.put('*glow', l, s.R.T, 3.8, 1, (255, 226, 150), 230)
            for i, n in enumerate(ENEMIES):          # the ghosts come out of the doors
                f = -1 if i & 1 else 1; q0 = -900-i*330; k = np.clip((zz+330-q0)/-900+.5, 0, 1); p = V(CX+f*(330-430*ease(k*1.3)), 210+60*np.sin(w*2+i), q0-220*k)
                if .02 < k < .98: s.put(n, p, look(flat(V(-f, 0, .8))+V(0, .1, 0), roll=.2*np.sin(w*3+i)), 1.1, swing(w*6+i), (150, 200, 255), 150*np.sin(np.pi*k)+20, plain=1); s.put('*glow', p, s.R.T, 3, 1, (70, 120, 220), 110*np.sin(np.pi*k))
            if b > 11.5: q = V(CX, 220, zz-1500+900*ease((b-11.6)/.9)); s.put('*glow', q, s.R.T, 10+16*white_, 1, (200, 226, 255), 255*ease((b-11.6)/.5))
