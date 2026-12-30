"""The crystal cave: the dark, the anglerfish's lantern, a floor that mirrors, and the moray."""
from world import *
BARS = 13; WORDS = [(1.6, 3.2, 'ONE LANTERN'), (4.6, 6.2, 'EVERYTHING TWICE'), (7.4, 8.8, 'THE MORAY')]
LONG, WIDE = 900, 620; WARM, COLD, HAZE = (255, 214, 150), (34, 44, 92), (8, 10, 30); HUES = [(120, 220, 255), (190, 130, 255), (255, 130, 210), (130, 255, 200), (255, 206, 120)]
def cut_gem(r, h, n=6): return lathe([(r*.82, 0), (r, h*.30), (r*.94, h*.72), (.5, h)], n, Way(LIT | WET, 'ice'), (255, 255, 255), (2, 1/140))
def faceted(m):
    o = Mesh()
    for a, b, c, h in m.f:
        q = np.cross(m.v[b]-m.v[a], m.v[c]-m.v[a])
        if np.linalg.norm(q) > 1e-3: o.face(*(o.point(m.v[i], m.c[i], m.t[i], norm(q)) for i in (a, b, c)), h)
    return o
def solids(S):
    f = old.noise(64, 401, 1.5); g = old.noise(64, 402, 1.1)
    for k in range(2):
        A, Z = np.linspace(-.20, np.pi+.20, 25), np.linspace(0, 1, 14); m = Mesh(); P = []
        for z in Z:
            row = []
            for i, a in enumerate(A): n = f[int(z*64) % 64, (i*3+k*17) % 64]*150+g[int(z*64) % 64, (i*3+k*29) % 64]*60; R = WIDE+n*(.35+.65*abs(np.cos(a)))+70*np.sin(z*2*np.pi+a*2); row.append(V(np.cos(a)*R*1.15, np.sin(a)*R*.92, -z*LONG+LONG/2))
            P.append(row)
        P[-1] = [V(p[0], p[1], -LONG/2) for p in P[0]]; m.grid(P[::-1], [[(255, 255, 255)]*25]*14, [[(i*.31, z*2) for i in range(25)] for z in Z[::-1]], Way(LIT, 'rock')); S[f'CAVE{k}'] = m
    for k in range(4):
        r = np.random.default_rng(410+k); m = Mesh()
        for i in range(6): d = r.uniform(0, 6.28); lean = r.uniform(20, 120)*(i > 0); u = V(np.cos(d), 0, np.sin(d))*30*(i > 0); h = r.uniform(110, 230) if i else 300; Y = norm(V(np.cos(d)*lean, 256, np.sin(d)*lean)); X = norm(np.cross(Y, (0, 0, 1))); m.add(cut_gem(r.uniform(20, 34) if i else 42, h), u, np.stack([X, Y, np.cross(X, Y)], 1))
        S[f'GEM{k}'] = faceted(m)
    m = faceted(cut_gem(70, 420)); o = Mesh(); o.v, o.n, o.c, o.t = m.v, m.n, m.c, m.t; o.f = [(a, b, c, Way(GLASS)) for a, b, c, _ in m.f]; S['PRISM'] = o
    m = Mesh(); X = np.linspace(-900, 900, 13); Z = np.linspace(-1500, 1500, 25); m.grid([[V(x, 0, z) for x in X] for z in Z[::-1]], [[(255, 255, 255, 255)]*13]*25, [[(x/420, z/420) for x in X] for z in Z[::-1]], Way(BLEND | MOVES, 'water')); S['POOL'] = m
    m = Mesh(); m.quad([(-64, 0, 64), (64, 0, 64), (64, 0, -64), (-64, 0, -64)], Way(BLEND | ALPHA | CLAMP | ADD, 'ring')); S['RIPPLE'] = m
def play(s, first=0, last=1 << 30):
    r = np.random.default_rng(42); gems = [(-i*170+r.uniform(-60, 60), (f := (-1) ** i)*r.uniform(370, 560), r.integers(4), r.uniform(.7, 1.5), r.uniform(0, 1024), HUES[r.integers(5)]) for i in range(4, 52)]; prisms = [(-520-i*640, (-1)**i*r.uniform(250, 300), r.uniform(.6, .95), r.uniform(-50, 50), HUES[i % 5]) for i in range(11)]
    walk = keys([(-1, 0), (.8, 0), (3, -520), (6, -1700), (7.2, -2050), (8.8, -2250), (10, -2900), (13, -5200)], 20); ang = keys([(0, 20), (2, 40), (3.6, 60), (5, 24), (6.6, -28), (7.6, -8), (8.8, 34), (10, 120), (11.4, 172), (13, 180)], 14); dist = keys([(0, 520), (1.6, 620), (3.6, 680), (5, 800), (6.6, 620), (7.6, 700), (8.8, 640), (10, 680), (11.4, 740), (13, 760)], 14); up = keys([(0, 70), (2, 110), (3.6, 60), (5, 150), (6.6, 80), (8, 120), (10, 170), (13, 190)], 14); lamp_ = keys([(-1, (300, 60, -1500)), (.4, (240, 160, -900)), (1.8, (60, 190, -330)), (3, (-200, 250, -40)), (4.6, (230, 300, 90)), (6.8, (-190, 310, 110)), (8, (200, 330, 160)), (9.6, (150, 300, -200)), (13, (0, 260, -420))], 14)
    for t in range(BARS*BAR):
        if not first <= t < last: continue
        b, w = t/BAR, t/60; z0 = walk(b); C = V(26*np.sin(w*.6), 0, z0); L = V(0, 0, z0)+lamp_(b)+V(18*np.sin(w*1.7), 14*np.sin(w*2.3), 0); a = np.radians(ang(b)); eye = C+V(np.sin(a)*dist(b)*.72, up(b), -np.cos(a)*dist(b)); eye[0] = np.clip(eye[0], -380, 380); see = C+V(0, 100+40*ease((b-9.5)/2), -60*ease((b-9)/2)); all_ = ease((b-8.6)/1.6); scare = np.exp(-max(0, b-7.5)*2.2)*(b > 7.45)
        s.glass = 0; s.row(eye, see, V(0, .5, .8), mix(WARM, (255, 236, 220), all_), mix(COLD, (120, 116, 196), all_*.9), mix(HAZE, (70, 60, 130), all_), (700, 3600+1400*all_), .6, roll=.03*np.sin(w*.8)+.02*np.sin(w*41)*scare, veil=max(255*(1-ease(b/1.0)), 255*ease((b-12.3)/.65)), over=(0, 0, 0) if b < 6 else (214, 206, 236), drift=w*.02, lamp=(*L, 330+340*all_))
        s.glass = 1; k0 = int(round((eye[2]-450)/-LONG))
        for k in range(k0-2, k0+4) if see[2] < eye[2] else range(k0-4, k0+2): s.put(f'CAVE{k % 2}', V(0, 0, -k*LONG), rot(0, 512*(k//2 % 2)), 1, 1, (214, 220, 255))
        for z, x, k, size, y, hue in gems:
            if abs(z-eye[2]) > 2900 or (z-eye[2])*(see[2]-eye[2]) < -300*abs(see[2]-eye[2]): continue
            d = np.linalg.norm(V(x, 60, z)-L); lit = min(1, np.exp(-(d/430)**2)+ease((all_*1.35-(abs(z-z0)/3600))/.3)); c = mix(tuple(.62*q for q in hue), hue, lit); s.put(f'GEM{k}', V(x, -12, z), rot(0, y), size, 1, c); s.spot('*glow', V(x*.96, 130*size, z), 330*size, None, hue, 130*lit+18); 
            if x > 0 and k == 1: s.put(f'GEM{(k+1) % 4}', V(-x*.72, 640, z+90), rot(512, y), size*.9, 1, c)
        for z, x, size, tilt, hue in prisms:
            if abs(z-eye[2]) < 3000 and np.linalg.norm(V(x, 100, z)-eye) > 260: s.put('PRISM', V(x, 0, z), rot(tilt*.4, z % 1024, tilt), size, 1, hue)
        # who walks, close together, and who keeps still on the stones
        go_ = abs(walk(b+.02)-walk(b-.02))/.04/1.867; fast = min(1, go_/330)
        for i, n in enumerate(FRIENDS):
            p = C+V((-46, 52, -40, 60)[i], 0, (-60, 10, 110, 170)[i]); gaze = flat(L-p)*(1-all_)+flat(V(np.sin(w*.8+i*2), 0, -.4 if b > 10 else .8))*all_; d = flat(V(0, 0, -1)*fast*1.3+gaze)
            if scare > .12: scared(s, n, p, flat(V(0, 0, -1)+V(.3*np.sin(i), 0, 0)), w, i)
            elif all_ > .5 and b < 10.2: cheers(s, n, p, d, w, i)
            else: runs(s, n, p, d, w, i, fast=.35+.5*fast, up=.4*fast+.05)
            q = (w*1.6+i*.25) % 1; s.put('RIPPLE', p*V(1, 0, 1)+V(0, 2, 0), np.eye(3), .7+2.2*q, 1, (110, 130, 190), 150*(1-q)*(.3+fast), first=.8)
        R = look(norm(C+V(0, 80, 0)-L)*V(1, .35, 1)*(1 if b > 1.2 else 1), roll=.12*np.sin(w*1.3)); F = 1.25; at = L-R@LURE*F; who(s, 'boss', at, R, F, swing(w*5), 9000); s.spot('*glow', L, 300+22*np.sin(w*9), None, (255, 220, 150), 255); s.spot('*glow', L, 90, None, (255, 250, 230), 255)
        for i, (n, z, x, y) in enumerate((('octopus', -900, -330, 130), ('star', -1330, 330, 90), ('octopus', -2500, 340, 120), ('star', -2660, -330, 100), ('star', -3700, 320, 100), ('octopus', -4200, -330, 120))): p = V(x, y, z); who(s, n, p, look(flat(C-p), roll=.2*np.sin(w*1.5+i)), 1.15, swing(w*3+i), 480); s.put('ROCK%d' % (i % 5), p*V(1, 0, 1)+V(0, y-76, 0), rot(0, i*200), .40)
        # the moray: out of the dark, close to us, round them and away
        u = (b-6.7)/3.0
        if 0 < u < 1:
            line = lambda u: V(*(np.interp(u, (0, .16, .30, .42, .55, .70, .85, 1), q) for q in ((60, 90, 150, 60, -260, -230, 160, 60), (190, 180, 210, 260, 200, 190, 280, 330), (-1700, -900, -330, -60, 20, 330, 60, -1500))))+V(0, 0, z0); soft_ = lambda u: sum(line(u+d)*k for d, k in ((-.05, .2), (0, .6), (.05, .2))); p = soft_(u); d = norm(soft_(u+.02)-soft_(u-.02)); R = look(d, roll=.2*np.sin(w*3)); who(s, 'moray', p, R, 1.9, swing(w*7), 9000); s.put('EEL', p-R@V(0, 6, 34)*1.9, R, 1.9, swing(w*5)); p = soft_(max(.02, u-.05)); 
        s.put('POOL', V(0, 0, round(eye[2]/100)*100-1100), np.eye(3), 1, 1, mix((26, 38, 82), (60, 66, 130), all_), 150-40*all_, first=.7)
        for x, y, q in WORDS:
            if x <= b < y: s.say(q)
        s.mood(t=w, bloom=.5+.2*all_, a=dict(many=240*all_, at=C+V(0, -40, -500), wide=460, tall=760, look=LOOK['glow']+LIGHT, speed=.05, grow=1.3, c=(150, 140, 255, 128)), b=dict(many=260, v=(6, 9, 4), box=1300, high=800, w=3.2, h=3.2, look=LOOK['glow']+LIGHT, c=mix((120, 110, 90), (128, 128, 160), all_)+(110,), sway=30))
    s.glass = 0
