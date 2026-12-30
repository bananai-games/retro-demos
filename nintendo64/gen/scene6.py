"""The last: at night, on the whale's back, everybody is there; lanterns go up, then fireworks."""
from lands import *; from stage import *; import figures as fg, scene2, scene5
from scene1 import WHITE, mist
BARS, WORDS = 17, [(1.0, 2.8, 'ALL TOGETHER NOW'), (13.0, 14.4, 'MADE WITH CLAUDE'), (14.5, 16.3, 'PLAY IT: BANANAI.GAMES')]
MOON = V(-.45, .42, -.78); SKY = [(-90, (30, 30, 84)), (-12, (52, 50, 122)), (-2, (108, 84, 156)), (3, (116, 82, 150)), (14, (54, 50, 124)), (40, (20, 22, 74)), (90, (8, 10, 44))]; HAZE = (72, 62, 132); BIG = 1.75
GOLD = [(255, 190, 80), (255, 140, 70), (255, 220, 130), (255, 110, 120)]
def night():
    m = dome(MOON, SKY, (120, 120, 200)); R = np.random.default_rng(2)
    for _ in range(70):
        e = np.arcsin(R.uniform(.03, .98)); a = R.uniform(0, 6.283); d = V(np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)); u = norm(np.cross(d, (0, 1, 0))); v = np.cross(u, d); k = R.choice([3.4, 4.6, 7.5], p=[.6, .3, .1]); c = np.array(R.choice([(255, 255, 255), (200, 214, 255), (255, 232, 200)]))*R.uniform(.5, 1); K = [m.point(d*2900+u*x*k+v*y*k, c) for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))]; m.four(*K, (LIGHT, None))
    m.n = [V(0, 1, 0)]*len(m.v); return m
def lantern(c, N=6):
    c = np.array(c, float); return lathe([(13, 0), (21, 12), (23, 30), (15, 46)], N, (LAMP, None), [np.minimum(c*1.1+60, 255), np.minimum(c*1.05+30, 255), c, c*.6])
def lanterns(seed):
    R = np.random.default_rng(seed); m = Mesh()
    for i in range(13):
        c = np.array(GOLD[i % 4], float); k = R.uniform(.8, 1.5); m.add(lathe([(13, 0), (23, 26), (14, 46)], 3, (LAMP, None), [np.minimum(c+60, 255), c, c*.6]), R.uniform(-1, 1, 3)*V(620, 420, 620), rot(0, R.uniform(0, 1024)), k)
    return m
def burst(seed, n=46):
    R = np.random.default_rng(seed); m = Mesh()
    for i in range(n):
        h = 1-2*(i+.5)/n; a = i*2.39996; d = V(np.cos(a)*(1-h*h)**.5, h, np.sin(a)*(1-h*h)**.5); u = norm(np.cross(d, R.normal(size=3))); r = R.uniform(.86, 1.05)*100; K = [m.point(p, (255, 255, 255, q)) for p, q in ((d*r*.45, 0), (d*r*.88+u*3.4, 230), (d*r, 255), (d*r*.88-u*3.4, 230))]; m.four(*K, (VEIL, None))
    return m.shine()
def bunting():
    """Little flags on a string, between two poles."""
    m = Mesh(); P = [V(x*200, 150-52*(1-x*x), 0) for x in np.linspace(-1, 1, 11)]; m.add(tube(P[::2], 1.6, 3, (PLAIN, None), (250, 240, 220)))
    for i in range(10): a, b = P[i], P[i+1]; c = [(255, 90, 120), (90, 210, 240), (255, 214, 80), (140, 230, 120)][i % 4]; K = [m.point(p, c) for p in (a*.85+b*.15, a*.15+b*.85, (a+b)/2-V(0, 34, 0))]; m.face(K[0], K[2], K[1], (LAMP, None)); m.face(K[0], K[1], K[2], (LAMP, None))
    for q in (-1, 1): m.add(tube([(q*200, -20, 0), (q*200, 152, 0)], 5, 3, (PLAIN, None), (170, 120, 90)))
    return m.shine()
def solids(S):
    for w in ('pink', 'blue', 'gold', 'plum'): fg.friend(S, w, w == 'pink'); fg.doll(S, w)
    fg.friend(S, 'chrome', False); S['NIGHT'], S['SEA_N'] = night(), sea((118, 112, 196)); S['WHALE'], S['WHALE~'] = whale(-1), whale(1); S['ISLE'] = island(235, 60, 21, 0, hill=34, flat=True); S['PALM_F'] = palm(); scene2.ladybug(S); scene5.giant(S)
    for k in range(3): S[f'LANTS_{k}'] = lanterns(k)
    for k in range(4): S[f'LANT_{k}'] = lantern(GOLD[k])
    S['BURST_0'], S['BURST_1'], S['FLAGS'] = burst(1), burst(2, 30), bunting()
    for n in ('crab', 'jelly', 'star', 'octopus', 'puffer'): S['X_'+n] = model(f'assets/models/o-{n}.obj', fg.SKINS[n]); S['X_'+n+'.'] = model(f'assets/models/lite-{n}.obj', fg.SKINS[n])
    for i, (c, m) in enumerate(zip('AXONEON', [(255, 70, 160), (255, 130, 60), (255, 215, 70), (60, 215, 235), (90, 235, 130), (255, 200, 60), (90, 160, 255)])): S[f'LETTER_{i}'] = fg.letter(c, m)
    for n in SPOTS: S['*'+n] = square(n)
FIRE = [(5.0+i*.5+(i % 3)*.12, (-1)**i*(500+(i*337) % 900), 760+(i*211) % 420, -900-(i*173) % 700, i) for i in range(20)]+[(14.6+i*.22, (-1)**i*(420+(i*337) % 1000), 700+(i*211) % 420, -1000-(i*173) % 500, i) for i in range(8)]
HUES = [(255, 110, 150), (120, 220, 255), (255, 214, 110), (150, 255, 160), (220, 150, 255)]
CROWD = [('pink', 0, 70), ('blue', -118, 40), ('gold', 118, 30), ('plum', -210, -70), ('chrome', 212, -80), ('X_crab', 250, 90), ('X_octopus', -262, 84), ('X_star', 70, -170), ('X_puffer', -80, -190), ('X_jelly', 0, -290)]
def play(s):
    ang = keys([(0, 58), (2.5, 34), (4, 8), (5.6, -26), (7.2, -8), (9, 40), (10.6, 12), (12, -8), (14, 6), (17, -4)], 22); dist = keys([(0, 3300), (2.4, 1750), (3.8, 560), (5.4, 470), (7.0, 900), (9, 1500), (10.6, 900), (12, 760), (14, 800), (17, 1250)], 20); up = keys([(0, 700), (2.4, 330), (3.8, 90), (5.4, 60), (7.2, 40), (9, 260), (10.8, 60), (12, 24), (14, 24), (17, 160)], 20); look = keys([(0, 0), (4, 70), (6.4, 110), (7.4, 260), (9, 200), (10.8, 130), (12, 176), (17, 210)], 18)
    for r in range(BARS*BAR):
        b = r/BAR; t = r*2; beat = b*4; hop = abs(np.sin(beat*np.pi)); W = V(0, -300+14*sin(t*1.3), 0); top = W+V(0, 212*BIG, 0); a = np.radians(ang(b)); C = top+V(0, look(b), 0); eye = C+V(np.sin(a)*dist(b), up(b)-look(b)*.55, np.cos(a)*dist(b)); eye[1] = max(eye[1], top[1]+58 if np.hypot(eye[0], eye[2]) < 460 else -200); dark = max(1-ease(b/.5), ease((b-(BARS-.8))/.7))
        lit = sum(np.exp(-(b-f[0])*3.2) for f in FIRE if 0 <= b-f[0] < 1); hue = np.array(HUES[int(b*2) % 5])
        s.row(eye, C, MOON*V(1, 1, -1)+norm(eye-C)*.8, tuple(np.minimum(np.array((226, 196, 190))+hue*.12*lit, 255)), tuple(np.minimum(np.array((104, 92, 140))+hue*.10*lit, 255)), HAZE, (1300, 6400), roll=.05*sin(t*.8), veil=255*dark); s.sky('NIGHT')
        m = eye+norm(MOON)*2850; s.spot('*glow', m, 900, None, (190, 200, 255), 120, near=-9000); s.spot('*ball', m, 190, None, (250, 246, 228), 255, near=-8000)
        s.blend('SEA_N', (eye[0]//520*520, -760, eye[2]//520*520), size=2, arg=t/3 % 256, near=-6000)
        for i in range(8): k = i*1.31; mist(s, (np.sin(k*7.7)*2100+t*.6 % 300, -700+50*np.sin(k*3), 1300-i*330), 480, 120, (170, 164, 236), i)
        M = rot(0, 0, 14*sin(t*.7)); s.put('WHALE', W, M, BIG, .5+.5*np.sin(t/34)); s.put('ISLE', top-V(0, 26*BIG, 0), rot(0, 60), BIG)
        G = top+V(0, 34*BIG-26*BIG-4, 0); y0 = lambda x, z: G[1]+(30*BIG)*(1-min(1, np.hypot(x, z)/410))**.8*.72
        for x, z, k in ((330, -190, 2.0), (-330, -160, 2.2), (-90, -360, 1.7)): s.put('PALM_F', (x, y0(x, z)-8, z), rot(0, x*3, 16*sin(t*2+x)), k)
        for x, z, w in ((-215, -210, 60), (215, -210, -60), (0, -250, 0))[:3*(np.linalg.norm(eye-top) < 2300)]: s.put('FLAGS', (x, y0(x, z)+36, z), rot(0, w), 1.05)
        near = np.linalg.norm(eye-top) < 2300
        for i in range(8*near): w = i*np.pi/4+.39; x, z = np.cos(w)*330, np.sin(w)*330; p = V(x, y0(x, z)+30, z); s.put(f'LANT_{i%4}', p, rot(0, i*70), .9); s.spot('*glow', p+V(0, 20, 0), 105, None, GOLD[i % 4], 120+20*sin(t*20+i*200))
        for i, (n, x, z) in enumerate(CROWD if near else CROWD[:4]):
            j = hop if i % 2 == int(beat) % 2 or b > 11 else .15*hop; p = V(x, y0(x, z)+66+38*j, z); f = fg.facing(norm(eye-p)*V(1, 0, 1)+V(0, 0, .5))@rot(0, 70*np.sin(beat*np.pi+i), 34*np.sin(beat*np.pi/1+i*2))
            if n[0] == 'X': s.put(n+'.'*int(np.linalg.norm(p-eye) > 480), p+V(0, {'X_jelly': 130+30*sin(t*3), 'X_puffer': 70+20*sin(t*4)}.get(n, -14), 0), f, 1.25)
            else: fg.axolotl(s, p, f, t*1.15+i*90, 0, 1, .75*(int(beat/2)+i) % 2*(b > 4), 1.4, n)
        w = t/170+1.2*(b > 11.4); p = top+V(np.cos(w)*620, 330+60*sin(t*2), np.sin(w)*620-60); scene2.bug(s, p, fg.facing(V(-np.sin(w), .1, np.cos(w))), t, 1, 0, .62, np.linalg.norm(p-eye) > 420)
        P, hand, head, H = scene5.giant_at(6.65, t)          # the giant looks on from the clouds
        if b < 3 or 6.2 < b < 11.4:
            o = V(0, -1080, 100)
            for n, q, mm, k in P+[('T_SMILE', head+H@V(0, -100, 290), H, 1)]:
                if n not in ('T_LEG', 'T_LID', 'T_HAND'): s.put(n, q+o, mm, k)
        for i in range(7):
            q = ((t/900+i*.143+.3) % 1); k = i*2.4; R1 = 900+(i*277) % 1300; p = V(np.cos(k)*R1, -900+2500*q, np.sin(k)*R1-300); far = np.linalg.norm(p-eye)
            if far > 1000: s.put(f'LANTS_{i%3}', p, rot(0, t*.6+i*90), min(1, (far-1000)/500+.05)*min(1, q*8))
        for i in range(8):
            q = (t/620+i*.125) % 1; k = i*1.9+1; p = V(np.cos(k)*(430+20*(i % 4)), G[1]-60+900*q, np.sin(k)*(430+20*(i % 4)))
            if np.linalg.norm(p-eye) > 260: s.put(f'LANT_{i%4}', p, rot(20*sin(t*3+i*99), t+i*50), 1.1); s.spot('*glow', p+V(0, 26, 0), 100, None, GOLD[i % 4], 130*(1-q))
        for f, x, y, z, i in FIRE:
            q = (b-f)/1.0
            if -.35 < q < 0: s.spot('*glow', (x, y+1500*q*(1-q*.4)*.9, z), 34, None, (255, 236, 190), 230)
            elif 0 <= q < 1: g = 1-(1-q)**3; p = V(x, y-170*q*q, z); h = HUES[i % 5]; k = (3.2+1.5*(i % 3 == 0))*g+.1; s.blend(f'BURST_{i%2}', p, rot(i*77, i*50), k, 0, h, 255*(1-q)**.8); i % 2 or s.blend('BURST_1', p, rot(i*30, i*150), k*.6, 0, WHITE, 230*(1-q)); q < .4 and s.spot('*glow', p, 620*g+60, None, h, 190*(1-q/.4))
        if b > 11.6:
            for i in range(7):
                q = (b-11.6-i*.1)/.6
                if q > 0: e = 1-(1-min(1, q))**3+.14*np.sin(min(1, q)*np.pi); Fr = s.R.T; k = 1.32+.06*np.exp(-(beat % 1)*4); s.put('LETTER_%d' % i, C+Fr@V((i-3)*100+(22 if i > 2 else -22), 420*e-268+9*sin(t*6+i*90), 60), Fr@rot(0, (1-min(1, q))*600+34*sin(t*4+i*60)), k)
        for x, y, w in WORDS:
            if x <= b < y: s.say(w)
