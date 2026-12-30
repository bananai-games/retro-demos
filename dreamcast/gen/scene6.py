"""Night, the harbour: lanterns on the water, everybody dances, the giant too."""
from places import *; from cast import *; import scene1 as day
SUN = norm(V(.45, .62, .50)); WARM, COLD, HAZE = (96, 112, 176), (58, 60, 112), (34, 30, 74); BARS = 14; SHADE = (150, 120, 150); GROUND = (150, 96, 70); FIRE = (255, 186, 120)
WORDS = [(1.5, 3.2, 'THE FEAST'), (10.5, 11.9, 'BY BANANAI AND CLAUDE')]
SKY = [(-90, (10, 12, 40)), (-3, (60, 44, 96)), (0, (76, 52, 104)), (8, (52, 42, 100)), (24, (26, 28, 78)), (50, (12, 16, 52)), (90, (6, 8, 34))]
low = day.low; QUAY = -7050; GIANT = V(-760, 0, -7760); BOAT = V(240, 0, -8000)
FIRES = [(3.9+i*.31+(i*7 % 3)*.08, ((i*769) % 4400)-2000, 1250+(i*433) % 750, -5300+(i*577) % 1500, LETTERS[i*3 % 7], .8+(i*5 % 4)*.22) for i in range(30)]
def fair():
    """The first row of the town, seen from the sea, with its windows lit."""
    o = []; r = np.random.default_rng(31); x = -3500
    while x < 3500:
        w = r.uniform(360, 470); z1, z0 = -6420+r.uniform(-30, 30), -6420-r.uniform(300, 380) if 0 else -6420-340; k = ['along', 'across', 'flat'][r.integers(3)]; top = r.uniform(330, 620); m, h = house(x+w/2, -6700, -6320, w, 0, top, k, day.WALLS[r.integers(7)], int(700+x) % 991, abs(x) < 2400, ('-z',)); o.append((m, h, x+w/2, w, top)); x += w+r.uniform(8, 90)
    for i in range(9): x = -3300+i*800; m, h = house(x, -5900, -5400, 520, 0, r.uniform(700, 900), 'along' if i % 2 else 'across', day.WALLS[i % 7], 40+i, False, ('-z',)); o.append((m, None, x, 520, 0))
    return o
def garlands():
    """Where the lights hang: from post to post along the quay."""
    P = [V(x, 330, -6960) for x in range(-2600, 2601, 650)]; o = []
    for a, b in zip(P, P[1:]): o += [a*(1-u)+b*u-V(0, 4*62*u*(1-u), 0) for u in np.arange(8)/8]
    return P, o
def stand(add):
    r = np.random.default_rng(33); night = []
    m = Mesh(); X = np.sign(q := np.linspace(-1, 1, 15))*np.abs(q)**1.7*17000; Z = -7050-17000*np.linspace(0, 1, 13)**1.8
    def sea(p): f = np.clip((-7050-p[2])/9000, 0, 1); shore = np.exp(-((-7050-p[2])/1500)); moon = np.exp(-((p[0]-(-7050-p[2])*-.5)/(500+.2*(-7050-p[2])))**2); return np.clip(np.array((16, 34, 74))*(1-f)+np.array((50, 44, 98))*f+np.array((120, 74, 40))*shore*np.exp(-(p[0]/2800)**2)+np.array((40, 44, 60))*moon, 0, 255)
    m.grid([[V(x, 0, z) for x in X] for z in Z], [[(*sea((x, 0, z)), 236) for x in X] for z in Z], [[(x/520, z/520) for x in X] for z in Z], Way(MOVES | WAVE | SHADED, 'waves')); m.n = [V(0, 1, 0)]*len(m.v); add(m, lit=True)
    for x0 in range(-3600, 3600, 900): m = Mesh(); m.grid([[V(x, 30, z) for x in np.linspace(x0, x0+900, 4)] for z in (-6300, -6700, -7050)], [[(255, 240, 220)]*4]*3, [[(x/300, z/300) for x in np.linspace(x0, x0+900, 4)] for z in (-6300, -6700, -7050)], PAVE); m.quad([(x0, -60, -7050), (x0+900, -60, -7050), (x0+900, 30, -7050), (x0, 30, -7050)][::-1], BRICK, (220, 206, 190), ((0, .4), (4, .4), (4, 0), (0, 0))); warmed(m, add)
    for i, (m, h, x, w, top) in enumerate(fair()):
        n = Mesh(); keep = []
        for a, b, c, how in m.f:
            if how is OPEN and r.random() < 1:
                keep.append((a, b, c))
            else: n.f.append((a, b, c, how))
        n.v, n.n, n.c, n.t = m.v, m.n, m.c, m.t; m.f = n.f+[(*f, OPEN) for f in keep]; warmed(m, add, h, 500 if h else 0); g = Mesh()
        for j in range(0, len(keep), 2):
            P = [m.v[k] for k in dict.fromkeys(keep[j]+keep[j+1])]; c = sum(P)/4
            if r.random() < .68: u = 20; g.quad([(c[0]+u, c[1]-46, c[2]-2), (c[0]-u, c[1]-46, c[2]-2), (c[0]-u, c[1]+40, c[2]-2), (c[0]+u, c[1]+40, c[2]-2)], Way(NOFOG, 'panes'), (255, 226, 190))
        g.v and add(g, lit=True)
    m, h = tower(-1100, -5600, 0, 900); warmed(m, add); m, h = tower(1750, -5900, 0, 800); warmed(m, add); P, L = garlands(); m = Mesh()
    for p in P: box(m, (p[0]-5, 30, p[2]-5), (p[0]+5, 338, p[2]+5), WOOD)
    for a, b in zip(L, L[1:]+[P[-1]]): m.quad([a+V(0, 1.5, 0), b+V(0, 1.5, 0), b-V(0, 1.5, 0), a-V(0, 1.5, 0)], Way(SHADED | TWOSIDED), (70, 50, 50))
    warmed(m, add); g = Mesh(); glow = Way(BLEND | ADD | ALPHA | CLAMP | NOFOG, 'glow')
    for i, p in enumerate(L):
        c = LETTERS[i % 7]
        for (x, y, z), w, h, q, a in ((p-V(0, 12, 4), 19, 19, c, 240), (p-V(0, 12, 6), 8, 8, (255, 250, 230), 255))+(((V(p[0], -30, QUAY-12), 12, 90, c, 90),) if i % 2 else ()): g.quad([(x+w, y-h, z), (x-w, y-h, z), (x-w, y+h, z), (x+w, y+h, z)], glow, (*q, a))
    add(g, lit=True); m = day.hills(); m.c = [(*(np.array(c[:3])*(.24, .22, .46)), 255) for c in m.c]; add(m, lit=True); palm = model('assets/models/palm.obj', Way(SHADED), None)
    for x, k in ((-1500, 2.3), (1180, 2.2), (2500, 2.5)): m = Mesh(); m.add(palm, V(x, 28, -6900), rot(0, x), k); warmed(m, add)
def warmed(m, add, h=None, long=0):
    """The night's own light, and that of the lanterns on the quay, which is warm and near the ground."""
    m.shine(); N, P, C = np.array(m.n), np.array(m.v), np.array(m.c, float)[:, :3]/255; up = N[:, 1:2]*.5+.5; moon = np.clip(N@SUN, 0, 1)[:, None]; d = V(0, 250, -6960)-P; d[:, 0] = 0; n = np.linalg.norm(d, axis=1)[:, None]+1; near = np.clip((N*d/n).sum(1)[:, None]*.75+.35, 0, 1)*(1/(1+(n/620)**2)); c = C*(np.array(COLD)*(.55+.45*up)+np.array(WARM)*moon*.8+np.array(FIRE)*near*1.5); m.c = [(*np.clip(q, 0, 255), 255) for q in c]; m.plain, m.relief = np.clip(c, 0, 255), np.zeros(len(c), int)
    m.f = [(a, b, c_, w._replace(bump=None)) for a, b, c_, w in m.f]; add(m, h, long, lit=True)
def solids(S, G):
    for w in ('pink', 'blue', 'gold', 'plum'): fg.friend(S, w)
    fg.hulls(G); cast(S, G, 'kingcrab', 'kraken', 'boss', 'moray', 'octopus', 'crab', 'star', 'puffer', 'cuttle', 'hermit', 'jelly', 'urchin', 'hunter', small=[n for _, n in SMALL]+['kingcrab', 'kraken', 'boss', 'moray']); arms(S, kind='lite'); eel(S, 230, kind='lite'); giant(S); sprites(S); letters(S); S['SKY'] = dome(SKY, SUN, (110, 110, 170), .35, 6); S['BOAT'], S['SAIL'] = boat(), sail(); S['MOON'] = square('ball', ADD | NOFOG)
    S['LANTERN'] = m = lathe([(9, 0), (15, 8), (16, 24), (11, 34), (4, 36)], 5, Way(NOFOG), [(255, 170, 70), (255, 206, 110), (255, 240, 180), (255, 190, 90), (200, 90, 50)]); m.add(lathe([(26, -4), (28, 0), (1, 1)], 6, Way(0), (120, 80, 60)))
    q = Mesh(); q.quad([(-64, -64, 0), (64, -64, 0), (64, 64, 0), (-64, 64, 0)], Way(BLEND | ADD | ALPHA | CLAMP | NOFOG, 'glow')); S['*streak'] = q
    for w in ('pink', 'blue', 'gold', 'plum'): S['ALL_'+w], S['ALL_'+w+'~'] = fg.dancer(S, w, t=0, out=(330, 170), legs=(50, -50)), fg.dancer(S, w, t=20, out=(170, 330), legs=(-50, 50))
    glow = Way(BLEND | ADD | ALPHA | CLAMP | NOFOG, 'glow'); r = np.random.default_rng(9)
    def dab(m, p, w, h, c, a=255, u=V(-1, 0, 0), v=V(0, 1, 0)): p = V(*p); m.quad([p-u*w-v*h, p+u*w-v*h, p+u*w+v*h, p-u*w+v*h], glow, (*c, a))
    m = Mesh()
    for i in range(76): d = norm(V(r.normal(), abs(r.normal())*.8+.1, r.normal())); u = norm(np.cross((0, 1, 0), d)); w = 45+40*(i % 3 == 0); dab(m, d*16000, w, w, (220, 224, 255), 170+80*(i % 2), u, np.cross(d, u))
    S['STARS'] = m; bits = [norm(r.normal(size=3))*r.uniform(.82, 1) for _ in range(26)]
    for n, k in (('BURST', 0), ('BURST_W', 1)):         # they look at us, as the sprites do
        m = Mesh(); [dab(m, d*100, 11 if not k else 7, 11 if not k else 7, (255, 255, 255), 255, V(1, 0, 0)) for d in bits[k::1+k]]; S[n] = m
    m = Mesh(); m.add(S['LANTERN']); dab(m, (0, 20, -20), 52, 52, (255, 170, 80), 200); dab(m, (0, -46, -24), 16, 60, (255, 160, 70), 120); S['FLOAT'] = m
def guests(s, b, w, beat, party, eye):
    """The giants, in the water and on the quay, and the small ones between the friends."""
    look = lambda at, k=.1: fg.facing(norm((eye-at)*V(1, k, 1))); hop = lambda f: abs(np.sin(beat+f))
    at = V(560, 30+60*2.5+40*hop(.4)*party, -6880); who(s, 'kingcrab', at, look(at)@rot(0, 0, 46*np.sin(beat)), 2.5, swing(beat*2), 1500, 0)
    at = V(1080, 190+24*np.sin(w*1.3)+40*hop(0)*party, -7560); R = look(at)@rot(0, 0, 36*np.sin(beat+1)*party); who(s, 'kraken', at, R, 4.2, swing(w*4), 1500)
    for f in (-1, 1): p = at*V(1, 0, 1)+R[:, 0]*f*330+V(0, -50, 0); X = -R[:, 0]*f; s.put('ARM_UP', p, np.stack([X, V(0, 1, 0), np.cross(X, V(0, 1, 0))], 1), 1.5, swing(beat*2+f))
    at = V(-215, 100+18*np.sin(w*1.1+2)+30*hop(1)*party, -7420); R = look(at)@rot(0, 60*np.sin(beat/2), 40*np.sin(beat)*party); who(s, 'boss', at, R, 2., swing(w*5), 1500); q = at+R@LURE*2.; s.spot('*glow', q, 170+30*np.sin(beat*2), None, (255, 236, 150), 200)
    at = V(190+60*np.sin(beat/2), 330+60*np.sin(w*1.6), -7330); R = look(at)@rot(0, 50*np.sin(beat/2), 30*np.sin(beat)); who(s, 'moray', at, R, 2.2, swing(beat*2), 1500); s.put('EEL', at-R@V(0, 14, 30)*2.2, R@rot(-200), 2.2, swing(w*3))
    for i, (x, n) in enumerate(SMALL): f = i*.9; p = V(x, 30+60*.95+46*abs(np.sin(beat+f))*(.25+.75*party), -6975+(i % 2)*70); who(s, n, p, rot(0, 512+60*np.sin(beat+f), 30*np.sin(beat+f)), .95, swing(beat*2+f), 330)
LURE = V(0, 84, 86); SMALL = [(-1335+i*330, n) for i, n in enumerate(('octopus', 'crab', 'star', 'puffer', 'cuttle', 'hermit', 'jelly', 'urchin', 'hunter'))]
def play(s, boxes):
    cam = Eye([(0, -18), (2, 14), (3.8, 34), (4.6, 16), (6, 30), (7.5, 44), (9, 12), (10.4, -8), (12, 4), (14, 0)], [(0, 2300), (2, 1500), (3.6, 760), (4.6, 1250), (6, 1100), (7.5, 900), (9, 1450), (10.4, 1500), (11.6, 1450), (14, 1800)], [(0, 500), (2, 230), (3.6, 60), (4.6, 120), (6, 190), (7.5, 120), (9, 80), (10.4, 150), (11.6, 90), (14, 170)], 14)
    look = keys([(0, (-150, 300, -7300)), (2, (0, 160, -7700)), (3.6, (190, 120, -7950)), (4.7, (-190, 380, -8000)), (6, (-250, 330, -7900)), (7.5, (60, 190, -7950)), (9, (-250, 420, -7900)), (10.4, (-160, 420, -7850)), (11.6, (-170, 420, -7900)), (14, (-170, 500, -7900))], 14)
    r = np.random.default_rng(9); P, L = garlands(); floats = [(r.uniform(-2300, 2300), r.uniform(-11500, -7250), r.uniform(0, 6.28), r.uniform(.8, 1.4)) for _ in range(38)]; floats = [f for f in floats if abs(f[0]-GIANT[0]) > 330 or abs(f[1]-GIANT[2]) > 330]; crowd = [(x, -6800+(i*97 % 170)-80, ('blue', 'gold', 'plum', 'pink')[i % 4], i*1.3) for i, x in enumerate(range(-1170, 1501, 495))]
    for t in range(BARS*BAR):
        b = t/BAR; w = t/60; C = look(b); eye = cam(b, C); eye[1] = max(eye[1], 70); party = ease((b-3.6)/.6); beat = b*4*np.pi/2; flash = np.zeros(3)
        for t0, x, y, z, c, k in FIRES: q = (b-t0)*1.867; flash += np.array(c)*(np.exp(-q*3.2)*.5 if q > 0 else 0)
        flash = np.minimum(flash, 170); warm = np.clip(np.array((244, 188, 146))+flash*.5, 0, 255); cold = np.clip(np.array((112, 96, 150))+flash*.35, 0, 255); up = V(0, 1, 0)
        s.row(eye, C, V(.25, .55, -.8), warm, cold, HAZE, (4200, 20000), .55, roll=.03*np.sin(b*.9), veil=max(255*(1-ease(b/.5)), 255*ease((b-13.35)/.5)), drift=t/1300, wind=1); s.sky('SKY'); m = eye+norm(V(.55, .26, .80))*15000; s.spot('MOON', m, 700, None, (236, 236, 255), 255); s.spot('*glow', m, 2900, None, (120, 130, 210), 130)
        s.put('STARS', eye, a=200+50*np.sin(w*3))
        for x, z, f, k in floats: s.put('FLOAT', V(x+30*np.sin(w*.3+f), 5*np.sin(w*1.3+f)-2, z+26*np.cos(w*.25+f)), rot(0, 0, 20*np.sin(w+f)), k)
        for t0, x, y, z, c, k in FIRES:
            q = (b-t0)*1.867
            if -.75 < q < 0: a = 1+q/.75; p = V(x, y*(1-(1-a)**2), z); [s.spot('*spark', p-V(0, 50*j, 0), 46-7*j, None, (255, 210, 140), 220-40*j) for j in range(4)]
            if 0 <= q < 1.7:
                e = 1-np.exp(-q*3.4); a = 255*np.clip(1.35-q*.85, 0, 1); q < .16 and s.spot('*spark', V(x, y, z), 1300*k, None, c, 200*(1-q/.16)); p = V(x, y-210*q*q, z); W = s.R.T; s.put('BURST', p, W, 7.6*k*e, c=c, a=a); s.put('BURST', p, W[:, [1, 0, 2]]*V(1, 1, 1), 3.9*k*e, c=tuple(np.array(c)*.5+127), a=a); s.put('BURST_W', p, W, 6.2*k*e, c=(255, 246, 214), a=a*(.65+.35*np.sin(w*31)))
                s.put('*glow', V(x*.9, 9, QUAY-800), np.array([[1, 0, 0], [0, 0, 1], [0, .45, 0.]]), 1500*k/64, 0, c, a*.4)
        bob = 5*np.sin(w*1.4); hop = abs(np.sin(beat)); G = GIANT+V(0, 300+60*hop*party+8*np.sin(w), 0); R = fg.facing(norm((eye-G)*V(1, .1, 1)))@rot(0, 40*np.sin(beat/2), 44*np.sin(beat)*party); lift = 210+130*np.sin(beat)*party
        giant_at(s, G, R, 5.4, t*.35, awake=1-(b*1.7 % 1 > .96), smile=1, glow=(255, 226, 120), out=(lift+90, 420-lift+90), arms=(0, 0), legs=(20, 20), flutter=.6, sun=1)
        for i in range(10): q = (beat/np.pi+i*.1) % 1; k = i*.63; party > .5 and s.spot('*foam', V(G[0]+np.cos(k)*(230+130*q), 14, G[2]+np.sin(k)*(230+130*q)), 60+40*q, 30, (170, 160, 210), 120*(1-q))
        M = rot(8*np.sin(w*1.1), 256+30+24*np.sin(w*.4), 12*np.sin(w*1.3)); at = BOAT+V(0, bob-4, 0); s.put('BOAT', at, M, 1.3); 0
        for i, (name, x, z) in enumerate((('pink', -6, -44), ('blue', 6, -134), ('gold', 6, 110), ('plum', -4, 34))):
            q = beat+i*.5; h = 40*abs(np.sin(q))*party; F = fg.facing(norm((eye-at)*V(1, .15, 1)))@rot(0, 60*np.sin(q)*party, 30*np.sin(q)); wv = 90*np.sin(q*2); fg.axolotl(s, at+M@V(x, 78, z)+V(0, h, 0), F, name, .95 if i else 1.05, t+i*20, legs=(40*np.sin(q), -40*np.sin(q)), out=(260+wv, 260-wv), sun=1, far_at=520)
        guests(s, b, w, beat, party, eye)
        for x, z, name, f in crowd:
            q = beat+f*2; p = V(x, 30+58+44*abs(np.sin(q))*(.25+.75*party), z); s.seen(p, 90) and s.put('ALL_'+name, p, rot(0, 512+50*np.sin(q), 24*np.sin(q)), .92, .5+.5*np.sin(q*2))
        if b > 11.7:
            for i in range(7):
                q = (b-11.7-i*.07)/.5
                if q > 0: e = 1-(1-min(1, q))**3+.12*np.sin(min(1, q)*np.pi); W = s.R.T; s.put('LETTER_%d' % i, eye-W[:, 2]*640+W@V((i-3)*76+(16 if i > 2 else -16), 262*e-116+5*np.sin(t/16+i)-10, 0), W@rot(0, (1-min(1, q))*500+30*np.sin(t/22+i*.5)), 1.05, 1, LETTERS[i])
        for x, y, q in WORDS:
            if x <= b < y: s.say(q)
