"""The feast of the lanterns: home, at dusk; hundreds of lights rise over the harbour and the sea shows them all again."""
from director import *; import director, pictures as old
BARS = 16; WORDS = [(1.0, 2.6, 'HOME'), (4.0, 5.6, 'FOUR HUNDRED LANTERNS'), (13.4, 14.8, 'MADE WITH CLAUDE')]
SUN = norm(V(-.45, .42, .62)); DUSK = norm(V(-.25, .10, -1)); SKY = [(-90, (40, 40, 80)), (0, (244, 150, 110)), (5, (214, 116, 124)), (15, (120, 78, 140)), (36, (48, 44, 108)), (90, (16, 18, 60))]; WOOD, PLAIN_ = Way(LIT, 'planks'), Way(LIT); QUAY = 60
def house(m, r, w, d, h, wall, tiles):
    box(m, (-w, 0, -d), (w, h, d), PLAIN_, wall); box(m, (-w-4, 0, -d-4), (w+4, 40, d+4), Way(LIT, 'blocks'), (200, 190, 190), 1/120); k = h+w*.95; e = 26
    for f in (-1, 1):
        P = [V(f*(w+e), h-e*.9, d+e), V(f*(w+e), h-e*.9, -d-e), V(0, k, -d-e), V(0, k, d+e)]; T = ((0, 0), (d/50, 0), (d/50, 3), (0, 3)); m.quad(P if f > 0 else P[::-1], Way(LIT, 'planks'), tiles, T if f > 0 else T[::-1]); m.quad([p-V(0, 9, 0) for p in (P[::-1] if f > 0 else P)], PLAIN_, (110, 80, 80)); I = [m.point(p, wall) for p in (V(-w, h, f*d), V(w, h, f*d), V(0, k-8, f*d))]; m.face(*(I if f > 0 else I[::-1]), PLAIN_)
    for x in np.linspace(-w*.55, w*.55, 2 if w < 130 else 3):
        for y in np.arange(110, h-30, 110):
            on = r.random() < .8; z = d+2; m.quad([(x-24, y-30, z), (x+24, y-30, z), (x+24, y+30, z), (x-24, y+30, z)], Way(NOFOG), (255, 196, 96) if on else (70, 70, 110)); [box(m, a, b, PLAIN_, (240, 230, 220)) for a, b in (((x-30, y-37, z-2), (x+30, y-30, z+7)), ((x-30, y+30, z-2), (x+30, y+36, z+6)), ((x-3, y-30, z), (x+3, y+30, z+4)))]; box(m, (x-52, y-32, z-2), (x-30, y+32, z+4), PLAIN_, tiles); box(m, (x+30, y-32, z-2), (x+52, y+32, z+4), PLAIN_, tiles)
    box(m, (-24, 0, d), (24, 84, d+5), WOOD, (190, 130, 100), 1/90); box(m, (w*.4, k-w*.5, -14), (w*.4+34, k+34, 20), Way(LIT, 'blocks'), (210, 180, 170), 1/90)
def solids(S):
    r = np.random.default_rng(61); S['DUSK'] = dome(SKY, DUSK, (255, 220, 160), .9, 16); S['DUSK'].f = [(a, c, b, h) for a, b, c, h in S['DUSK'].f]; stone = Way(LIT, 'blocks')
    H = [((250, 214, 190), (214, 96, 84)), ((196, 220, 232), (90, 110, 170)), ((250, 230, 176), (190, 90, 110)), ((224, 196, 226), (120, 84, 150)), ((206, 232, 204), (200, 120, 70))]
    for k in range(5): m = Mesh(); house(m, r, (104, 130, 150, 100, 124)[k], 110, (260, 340, 240, 400, 300)[k], *H[k]); S[f'HOUSE{k}'] = m
    m = Mesh(); X = np.linspace(-2600, 2600, 27); Z = [260, 0, -260, -520, -780, -1040]; K = [[m.point((x, QUAY, z), (206, 190, 190), (x/260, z/260)) for x in X] for z in Z]; [m.four(a[i], a[i+1], b[i+1], b[i], stone) for a, b in zip(K, K[1:]) for i in range(26)]          # the quay: the sea is at z above 260
    K = [[m.point((x, y, 260), (150, 140, 160), (x/260, y/260)) for x in X] for y in (QUAY, -160)]; [m.four(K[1][i], K[1][i+1], K[0][i+1], K[0][i], stone) for i in range(26)]
    for x in range(-2500, 2600, 250): m.add(lathe([(16, 0), (14, 26), (20, 30), (20, 40), (.5, 42)], 9, Way(LIT | WET), (90, 80, 110)), V(x, QUAY, 232))
    S['QUAY'] = m; m = Mesh()          # the round pier where they dance
    N = 36; A = np.linspace(0, 2*np.pi, N+1); R = [0, 130, 260, 390, 520]; K = [[m.point((np.cos(a)*q, QUAY, np.sin(a)*q), mix((255, 226, 196), (220, 180, 150), j % 2), (np.cos(a)*q/170, np.sin(a)*q/170)) for a in A] for j, q in enumerate(R)]; [m.four(a[i+1], b[i+1], b[i], a[i], WOOD) for a, b in zip(K, K[1:]) for i in range(N)]
    K = [[m.point((np.cos(a)*q, y, np.sin(a)*q), c, (i/3, y/90)) for i, a in enumerate(A)] for q, y, c in ((520, QUAY, (200, 150, 120)), (532, QUAY-8, (240, 190, 90)), (520, QUAY-36, (140, 100, 90)))]; [m.four(a[i+1], b[i+1], b[i], a[i], WOOD) for a, b in zip(K, K[1:]) for i in range(N)]; [m.add(lathe([(24, -240), (24, 30)], 8, WOOD, (150, 110, 100), (1, 1/120)), V(np.cos(a)*470, 0, np.sin(a)*470)) for a in A[:-1:4]]
    box(m, (-110, QUAY-30, -900), (110, QUAY, -500), WOOD, (240, 206, 176), 1/170); S['PIER'] = m; m = Mesh()
    for a in A[1:-1:3]:
        if abs(np.sin(a)+1) < .1: continue
        p = V(np.cos(a)*505, QUAY, np.sin(a)*505); m.add(lathe([(9, 0), (7, 210), (12, 214), (.5, 226)], 7, PLAIN_, (110, 80, 120)), p)
    S['POLES'] = m; m = Mesh(); q = [(1, .2, .3), (.3, .8, 1), (1, .8, .2), (.5, 1, .4), (1, .5, 1)]          # small flags and lights from pole to pole
    B = [a for a in A[1:-1:3] if abs(np.sin(a)+1) >= .1]
    for a, b in zip(B, B[1:]):
        if b-a > .8: continue
        P = [V(np.cos(a+(b-a)*t)*0+(np.cos(a)*(1-t)+np.cos(b)*t)*505, QUAY+212-44*4*t*(1-t), (np.sin(a)*(1-t)+np.sin(b)*t)*505) for t in np.linspace(0, 1, 7)]
        for i, (u, v) in enumerate(zip(P, P[1:])): c = tuple(255*x for x in q[i % 5]); I = [m.point(p, c) for p in (u, v, (u+v)/2-V(0, 34, 0))]; m.face(I[0], I[1], I[2], PLAIN_); m.face(I[0], I[2], I[1], PLAIN_); m.add(lathe([(.5, -9), (8, 0), (.5, 9)], 6, Way(NOFOG), (255, 214, 130)), u-V(0, 6, 0))
    S['FLAGS'] = m; m = lathe([(150, -200), (140, 0), (128, 20), (104, 470), (100, 640), (128, 650), (128, 672), (84, 674)], 22, PLAIN_, [(140, 130, 150)]*2+[(250, 240, 236), (250, 240, 236), (240, 90, 90), (240, 230, 226), (240, 230, 226), (200, 190, 200)]); m.add(lathe([(70, 674), (70, 760)], 16, Way(NOFOG), (255, 226, 140))); m.add(lathe([(96, 758), (.5, 850)], 16, PLAIN_, (220, 70, 80))); m.add(rocky(lathe([(520, -160), (420, 10), (260, 60), (.5, 70)], 14, Way(LIT, 'rock'), (190, 176, 196), (4, 1/200)), 64, .16)); S['TOWER'] = m
    m = Mesh()          # hills behind the town
    for k, (R, h, c) in enumerate(((5200, 700, (70, 56, 100)), (8200, 1500, (104, 74, 124)))): X = np.linspace(-1.35, 1.35, 40); K = [[m.point((np.sin(a)*R, (h*(.6+.3*np.sin(a*5+k)+.18*np.sin(a*13+k*2)) if y else -60), -np.cos(a)*R), c) for a in X] for y in (0, 1)]; [m.four(K[0][i], K[0][i+1], K[1][i+1], K[1][i], Way(NOFOG)) for i in range(39)]
    S['HILLS'] = m; m = Mesh()          # a boat with its oars drawn in
    U, T = np.linspace(0, 1, 11), np.linspace(-1, 1, 9)
    for f in (1, -1): K = [[m.point((x*70*np.sin(np.pi*min(1, .12+u*.94))**.7*(1 if f > 0 else .9), 46*abs(x)**2.2+18*(2*u-1)**2-20+(6 if f < 0 else 0), (u-.5)*320), (240, 240, 250) if abs(x) > .8 else (210, 80, 90) if f > 0 else (200, 150, 110), (x, u*3)) for x in T] for u in U]; [m.four(*((K[i][j], K[i][j+1], K[i+1][j+1], K[i+1][j])[::-f]), WOOD) for i in range(10) for j in range(8)]
    S['BOAT'] = m
    import galleon; from world import raft, sail_
    S['RAFT'] = raft(); S['SAIL'] = sail_(1); q = S['SAIL']; k = len(q.v); q.n = [None]*k; q.shine(); q.v += [p.copy() for p in q.v]; q.n += [-a for a in q.n]; q.c += q.c; q.t += q.t; q.f += [(a+k, c+k, b+k, h) for a, b, c, h in q.f]
C0 = V(0, QUAY, 1300); FIRE = [(255, 60, 60), (60, 160, 255), (255, 180, 50), (90, 255, 90), (220, 70, 255), (255, 110, 30)]
def play(s, first=0, last=1 << 30):
    r = np.random.default_rng(66); town = [(r.integers(5), V(x+r.uniform(-20, 20), QUAY+60*row, -430-row*420), r.uniform(.95, 1.2)*(1+.12*row)) for row in range(3) for x in range(-2300+150*(row % 2), 2400, 330)]; boats = [(V(x, 0, z), a) for x, z, a in ((-900, 520, 30), (-1300, 620, 300), (840, 560, 200), (1250, 700, 420), (1500, 1500, 90), (-1500, 1700, 180))]
    ang = keys([(-1, 180), (0, 184), (2, 200), (3.4, 170), (5, 120), (6.6, 60), (8, 20), (9.4, -10), (11, -6), (12.4, 0), (16, 0)], 14); dist = keys([(-1, 1300), (0, 1290), (2, 1130), (3.4, 900), (5, 1050), (6.6, 1100), (8, 1000), (9.4, 1150), (11, 1400), (12.4, 1750), (14, 2050), (16, 2300)], 14); up = keys([(-1, 420), (0, 400), (2, 250), (3.4, 170), (5, 260), (6.6, 190), (8, 150), (9.4, 170), (11, 260), (12.4, 330), (16, 420)], 14); aim = keys([(0, 160), (2, 130), (3.4, 160), (5, 330), (6.6, 260), (8, 160), (9.4, 250), (11, 420), (12.4, 520), (16, 640)], 14)
    ring = [(n, V(np.cos(a)*330, 0, np.sin(a)*330), i) for i, n in enumerate(ENEMIES) for a in [i*2*np.pi/9+.2]]; shots = [(7.0+k*.42 if k < 6 else 10.0+(k-6)*.30, V(r.uniform(-1900, 1900), r.uniform(1100, 1900), -1500-r.uniform(0, 900)) if k < 6 else V(r.uniform(-1700, 1700), r.uniform(1000, 1900), r.uniform(-900, -300)), FIRE[k % 6], r.uniform(900, 1400)) for k in range(24)]
    for t in range(first, last):
        b, w = t/BAR, t/60; beat = b*4*np.pi; a = np.radians(ang(b)); eye = C0+V(np.sin(a)*dist(b), up(b)-QUAY, -np.cos(a)*dist(b)*-1); see = C0+V(0, aim(b)-QUAY, 0); dance = ease((b-3.0)/.5); dark = ease(b/6); lit = [(b-q)*1.867 for q, *_ in shots]; fire = [(p, u, c, z) for u, (_, p, c, z) in zip(lit, shots) if 0 < u < 2.2][:6]; blaze = sum(max(0, 1-u) for _, u, _, _ in fire); tint = np.sum([np.array(c)/255*max(0, 1-u) for _, u, c, _ in fire], 0) if fire else np.zeros(3)
        lan_t = max(0, (b-3.4)*1.867); glow = ease((b-3.6)/2.5)
        s.row(eye, see, SUN, mix((.92, .62, .52), (.44, .40, .62), dark)+.30*tint, mix((.34, .26, .34), (.24, .19, .26), dark), mix((.40, .30, .42), (.32, .24, .30), dark), mix((214, 130, 124), (110, 76, 120), dark), (2200, 11500), C0, 900, C0+V(0, 330, 0), np.array((1.5, .98, .52))*(.25+.75*glow), 900, None, w, 0, .22, .42+.16*glow, over=(236, 170, 130, 255*(1-ease(b/.6))) if b < 6 else (0, 0, 0, 255*ease((b-15.2)/.65)), mirror=0., tint=(.34, .38, .62), net='dry', sway=w*14,
              lan=(400, lan_t, *(C0+V(0, 40, -120)), 1500, 2300, 30) if lan_t > 0 else (), bursts=[(p, u, c, z) for p, u, c, z in fire], b=(150, 14, 8, 6, 1500, 0, 0, 3, LOOK.get('glow', 0), 255, 200, 130, 130), roll=.012*np.sin(w*.7)); title(s, b, WORDS)
        s.put('DUSK', eye, c=(255*(1-.50*dark),)*3); s.put('STARS', eye, a=60+150*dark); s.put('SUN.', eye+DUSK*V(1, .4, 1)*15000, s.R.T, 90, 1, (255, 150, 90), 150*(1-.7*dark)); s.put('HILLS', (0, 0, 0)); s.put('QUAY', (0, 0, 0)); s.put('PIER', C0*V(1, 0, 1)); s.put('POLES', C0*V(1, 0, 1)); s.put('FLAGS', C0*V(1, 0, 1)); s.put('TOWER', V(2300, 20, 1900)); L = V(2300, 740, 1900); s.put('*glow', L, s.R.T, 6, 1, (255, 220, 130), 200); la = w*.7; s.put('*glow', L, s.R.T, 16*max(0, np.cos(la))**6+.1, 1, (255, 230, 160), 120)
        for k, p, z in town: s.put(f'HOUSE{k}', p, rot(0, 0), z, plain=p[2] < -500)
        for p, a_ in boats: s.put('BOAT', p+V(0, 6+5*np.sin(w*1.2+p[0]), 0), rot(12*np.sin(w+p[0]), a_, 20*np.sin(w*1.1+p[2])), 1.2); s.put('*glow', p+V(0, 70, 0), s.R.T, 1.5, 1, (255, 170, 80), 190)
        for x in range(-2200, 2300, 440): s.put('*glow', V(x, QUAY+250, -300), s.R.T, 3, 1, (255, 170, 90), 110)
        # the raft comes home, and they jump off it
        home = ease(b/2.2); away = ease((b-4.2)/2.5); RP = V(-190-1500*(1-home)-800*away, 8+6*np.sin(w*1.5), 1960+500*(1-home)-150*away); G = rot(14*np.sin(w*1.4), 300+120*home, 16*np.sin(w*1.7)); s.put('RAFT', RP, G); s.put('SAIL', RP, G)
        for i, n in enumerate(FRIENDS):
            q = ease((b-2.15-i*.12)/.55); to = C0+V((i-1.5)*118, 0, 40-46*(i in (1, 2))); fr = RP+G@V(-105+70*i, 8, -110); p = fr*(1-q)+to*q+V(0, 320*4*q*(1-q)*.6, 0); spin = 1024*ease((b*1.0 % 4)-3)*(b > 5); d = flat(eye-p)
            cheers(s, n, p, d if q > .5 else flat(C0-fr), w, i, 1.12, .35+.65*dance if q < 1 else dance, beat=beat/2+(i % 2)*np.pi/2)
        for n, p, i in ring:          # round and round the four
            on = ease((b-3.0-i*.12)/.5); g = (w*.35)*(b > 3); R = rot(0, g*163); q = C0+R@p*(1+.05*np.sin(beat/2)); q = q+V(0, 0, -700)*(1-on); h = 56*abs(np.sin(beat/2+i*np.pi/2)); on > .02 and who(s, n, q+V(0, 62+h, 0), look(flat(eye-q), roll=.2*np.sin(beat/2+i))@rot(0, 60*np.sin(beat/4+i)), 1.12, swing(beat+i), 800)
        for j, (n, p, k, when) in enumerate((('kingcrab', V(-820, 190, 1180), 2.5, 5.0), ('boss', V(850, 345, 1100), 2.4, 7.5), ('moray', V(610, 0, 1660), 2.4, 10.5))):
            on = ease((b-when)/.8); y = 60*abs(np.sin(beat/2+j)); P = p+V(0, -520*(1-on)+y, 0)
            if on > .01:
                R = look(flat(eye-P)+(V(-1.6+.2*np.sin(w*1.1), -.17, 0) if n == 'moray' else V(0, .1, 0)), roll=.15*np.sin(beat/2+j)); who(s, n, P+V(0, 160*(n == 'moray'), 0), R, k, swing(beat), 1200)
                if n == 'moray': X = look(V(.1*np.sin(w), 1, .2)); s.put('EEL', P+V(0, 160, 0)-R@V(0, 6, 34)*k, X, k, swing(w*4))
                n == 'boss' and s.put('*glow', P+R@LURE*k, s.R.T, 3.4, 1, (255, 226, 150), 230)
                b < when+1.2 and [s.put('*foam', V(p[0]+130*np.cos(i), 20+60*(i % 2), p[2]+130*np.sin(i)), s.R.T, 2.4, 1, (240, 236, 255), 200*(1-abs(on*2-1)), last=1) for i in range(8)]
        if b > 7.4:          # the last one comes with a lantern on each arm
            rise = ease((b-7.6)/1.1); K = V(-1290, -900+1230*rise+50*abs(np.sin(beat/2))*rise, 560)
            for p in kraken(s, K, look(flat(eye-K)+V(0, .08, 0), roll=.10*np.sin(beat/2)), 4.6, w*1.2, -40, 360, .42, .42, 3.0, rise=rise): q = (w*.9+p[0]*.01) % 1; s.put('*foam', V(p[0], 14, p[2]), s.R.T@np.diag([1, .5, 1]), 1.8+2*q, 1, (236, 220, 240), 150*(1-q)*rise, last=1); s.put('*glow', p+V(0, 960*rise, 0), s.R.T, 3.4, 1, (255, 150, 70), 220*rise)
        if b > 10.6:
            for i in range(7): u = ease((b-10.8-i*.10)/.7); at = C0+V((i-3)*196+(-40 if i < 3 else 40), 640-(1-u)*900+24*np.sin(w*2.4+i*.8)+26*abs(np.sin(beat/2+i*.4)), -80); u > .01 and s.put(f'LETTER_{i}', at, look(flat(eye-at), roll=.07*np.sin(w*2+i))@rot(0, 1024*(1-u)), 2.25*u+.01)
