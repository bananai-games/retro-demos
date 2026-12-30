"""The wreck, along z with its bow towards -z: a hull with an open side, its deck, masts, what lies in the hold; and the bottom of
the sea round it. Corners in the dark are painted darker, the rest of the light is worked out by the demo."""
from kit import *; from town import lathe, box
import world; from world import rocky, ground, V, norm, rot, WET
WOOD, DARK = Way(LIT, 'hull'), Way(LIT, 'planks'); LONG, WIDE, HIGH = 2500, 400, 640
def ship_at(p=(0, 0, 0)): return V(0, -96, 0)+LEAN@V(*p)
LEAN = rot(-14, 0, 24)
def width(s): return WIDE*np.clip(np.sin(np.pi*np.clip(.02+.70*s, 0, 1)), 0, 1)**.62*(1-.22*np.clip((s-.72)/.28, 0, 1))
def rail(s): return HIGH+250*np.clip((s-.70)/.10, 0, 1)**1.5*(1 if s > .70 else 0)+130*np.clip((.22-s)/.22, 0, 1)**1.4
def side(s, v, f=1, less=0):
    """A place on the hull: s from bow to stern, v from the keel to the rail, f which side."""
    x = max(1., (width(s)-less)*np.sin(np.pi/2*min(1, v*1.45))**.72*(1-.10*np.clip((v-.6)/.4, 0, 1))); y = 60*(1-s)**6+(rail(s))*v; return V(f*x, y+less*(1-v), -LONG/2+LONG*s-150*(1-v)*np.clip(.2-s, 0, 1)*-5)
HOLE = lambda s, v: ((s-.545)/.088)**2+((v-.40)/.235)**2          # below 1: broken away
def hull():
    m = Mesh(); S, U = np.linspace(0, 1, 61), np.linspace(0, 1, 19); r = np.random.default_rng(5); jag = r.uniform(-.30, .30, (60, 18))
    for f in (1, -1):
        for less, how in ((0, WOOD), (22, DARK)):
            P = [[side(s, v, f, less) for v in U] for s in S]; C = [[np.array((235, 205, 172))*(.62+.38*v)*(.90+.1*np.sin(s*47+v*31)) if not less else np.array((205, 170, 140))*(.40+.45*v) for v in U] for s in S]; K = [[m.point(P[i][j], tuple(C[i][j]), (S[i]*LONG/330, U[j]*2.0)) for j in range(19)] for i in range(61)]
            for i in range(60):
                for j in range(18):
                    if f > 0 and HOLE((S[i]+S[i+1])/2, (U[j]+U[j+1])/2) < 1+jag[i, j]: continue
                    q = (K[i][j], K[i+1][j], K[i+1][j+1], K[i][j+1]); m.four(*(q if (f > 0) == (less > 0) else q[::-1]), how)
    P = [side(1, v, 1) for v in U]; K = [[m.point(p*V(x, 1, 1)+V(0, 0, 14*(1-x*x)), (226, 190, 150), (x*1.2, j/9)) for x in np.linspace(-1, 1, 9)] for j, p in enumerate(P)]          # the stern
    for a, b in zip(K, K[1:]):
        for i in range(8): m.four(a[i], a[i+1], b[i+1], b[i], WOOD); m.four(b[i], b[i+1], a[i+1], a[i], DARK)
    for f in (1, -1):       # bands along the side, and ribs inside
        for v, t, c in ((.995, 17, (250, 206, 96)), (.80, 13, (196, 84, 70)), (.60, 9, (226, 180, 110))):
            for a, b in zip(S, S[1:]):
                if f > 0 and HOLE((a+b)/2, v) < 1.2: continue
                p, q = side(a, v, f), side(b, v, f); n = V(f, 0, 0)*t; u = V(0, t, 0); m.quad([q-u+n, p-u+n, p+u+n, q+u+n][::f], Way(LIT), c); m.quad([q+u+n, p+u+n, p+u-n, q+u-n][::f], Way(LIT), c)
        for s in np.arange(.14, .94, .05):
            Q = [side(s, v, f, 24) for v in np.linspace(.03, .74, 9)]
            if f > 0 and abs(s-.545) < .06: Q = Q[-2:]
            for p, q in zip(Q, Q[1:]):
                w = V(0, 0, 15); n = V(-f*20, 8, 0); c = tuple(np.array((190, 150, 118))*(.55+.5*p[1]/HIGH)); m.quad([p-w+n, p+w+n, q+w+n, q-w+n][::-f], DARK, c, ((0, 0), (.2, 0), (.2, .5), (0, .5))); m.quad([p+w, q+w, q+w+n, p+w+n][::f], DARK, c); m.quad([p-w+n, q-w+n, q-w, p-w][::f], DARK, c)
    for i in range(13):         # broken planks round the hole
        a = i*2*np.pi/13; s, v = .545+.095*np.cos(a), .40+.25*np.sin(a); p = side(s, v, 1); q = Mesh(); box(q, (-7, -16, -60), (7, 16, r.uniform(20, 80)), WOOD, (240, 206, 170), 1/160); m.add(q, p+V(4, 0, 0), rot(r.uniform(-60, 60), r.uniform(-60, 60), 0)@rot(256*(1 if abs(np.cos(a)) < .5 else 0)))
    return m
HATCH = lambda x, z: (abs(x) < 105 and -120 < z < 210) or ((x-150)/110)**2+((z+520)/90)**2 < 1 or ((x+130)/90)**2+((z-520)/100)**2 < 1
def decks():
    m = Mesh(); y = 452; Z = np.linspace(-LONG*.44, LONG*.47, 58); X = np.linspace(-1, 1, 17)
    for lo, how, up in ((0, WOOD, 1), (-20, DARK, 0)):
        K = [[m.point(V((w := max(20, side(z/LONG+.5, y/rail(z/LONG+.5), 1, 26)[0]))*x, y+lo+10*(1-x*x), z), (232, 200, 164) if up else (150, 116, 92), (x*w/190, z/300)) for x in X] for z in Z]
        for i in range(57):
            for j in range(16):
                if HATCH(X[j:j+2].mean()*width(Z[i]/LONG+.5), Z[i:i+2].mean()): continue
                q = (K[i][j], K[i+1][j], K[i+1][j+1], K[i][j+1]); m.four(*(q if up else q[::-1]), how)
    for z in np.arange(-900, 1000, 190):
        if -160 < z < 240: continue
        w = side(z/LONG+.5, .7, 1, 30)[0]; box(m, (-w, y-52, z-14), (w, y-20, z+14), DARK, (140, 106, 84), 1/160)
    for a, b in (((-118, y, -134), (-104, y+26, 224)), ((104, y, -134), (118, y+26, 224)), ((-118, y, -134), (118, y+26, -120)), ((-118, y, 210), (118, y+26, 224))): box(m, a, b, WOOD, (250, 210, 160), 1/150)
    box(m, (-330, y, 640), (330, y+230, 662), WOOD, (222, 186, 150), 1/240)
    for x in (-190, 190): box(m, (x-52, y+60, 632), (x+52, y+170, 642), Way(LIT), (250, 196, 90))
    box(m, (-300, y+226, 640), (300, y+244, 1180), WOOD, (226, 196, 160), 1/240)
    for z, h, b in ((-640, 560, 0), (60, 980, 1), (840, 640, 0)):        # masts, one still whole
        M = Mesh(); M.add(lathe([(34, 0), (30, h*.5), (22, h), (6, h+22)], 10, DARK, (244, 206, 164), (1, 1/240)));
        if b: M.add(lathe([(14, -340), (20, 0), (14, 340)], 7, DARK, (240, 200, 156), (1, 1/200)), V(0, h*.72, 26), rot(0, 0, 256)@rot(0, 0, 12)); M.add(lathe([(30, 0), (78, 12), (88, 62), (78, 62), (70, 16), (30, 14)], 12, DARK, (240, 200, 156), (4, 1/100)), V(0, h*.86, 0))
        m.add(M, V(0, y, z), rot(0, 0, 16*(z > 0)-10))
    m.add(lathe([(26, 0), (20, 420), (8, 520)], 9, DARK, (240, 200, 156), (1, 1/200)), V(0, HIGH-10, -1130), rot(-190)); return m
def rag():
    """What is left of the great sail."""
    m = Mesh(); n = 18; r = np.random.default_rng(8); low = np.interp(np.linspace(0, 1, n+1), np.linspace(0, 1, 7), r.uniform(.45, 1, 7)); K = [[m.point(V((i/n-.5)*600, -t*430*low[i], 46*np.sin(np.pi*t)*(1+.4*np.sin(i))), (255, 244, 226), (i/n*2, t*1.4)) for t in np.linspace(0, 1, 8)] for i in range(n+1)]
    for i in range(n):
        for j in range(7):
            if ((i-5)/1.8)**2+((j-4)/1.6)**2 < 1 or ((i-13)/1.4)**2+((j-3)/1.3)**2 < 1: continue
            q = (K[i][j], K[i][j+1], K[i+1][j+1], K[i+1][j]); m.four(*q, Way(LIT, 'sail')); m.four(*q[::-1], Way(LIT, 'sail'))
    return m
def port():
    """A round opening with its ring of brass, along z."""
    m = Mesh(); R = rot(256); m.add(lathe([(62, 0), (66, 9), (78, 12), (86, 6), (86, -10)], 22, Way(LIT | WET), (236, 176, 70)), R=R); m.add(lathe([(64, 2), (1, 1)], 22, Way(LIT), [(20, 16, 22), (8, 8, 14)]), R=R); m.shine()
    return m
def cannon():
    m = Mesh(); R = rot(256); m.add(lathe([(30, -60), (58, -40), (52, 60), (46, 120), (60, 132), (60, 150), (44, 152), (42, 60)], 16, Way(LIT | WET), [(120, 124, 136)]*6+[(60, 62, 72), (10, 10, 14)]), R=R); return m
def coins(r, many, wide, deep, f, how):
    """Loose coins on what f says the ground is."""
    m = Mesh(); one = lathe([(1, 0), (15, 0), (16, 2), (16, 4), (15, 6), (1, 6)], 10, how, (190, 146, 66))
    for _ in range(many): a, q = r.uniform(0, 6.283), np.sqrt(r.uniform(0, 1)); x, z = np.cos(a)*q*wide, np.sin(a)*q*deep; m.add(one, V(x, f(x, z)+r.uniform(-1, 5), z), rot(r.uniform(-90, 90), r.uniform(0, 1024), r.uniform(-90, 90)), r.uniform(.8, 1.25))
    return m
def goblet(): return lathe([(1, 0), (26, 0), (26, 4), (7, 12), (6, 34), (12, 42), (30, 58), (33, 92), (30, 92), (27, 60), (1, 50)], 16, Way(LIT), (255, 214, 104))
def crown():
    m = lathe([(40, 0), (44, 0), (44, 22), (40, 22), (40, 0)], 20, Way(LIT), (255, 210, 96))
    for i in range(8): a = i*np.pi/4; m.add(lathe([(9, 0), (.5, 34)], 5, Way(LIT), (255, 214, 104)), V(np.cos(a)*42, 20, np.sin(a)*42)); m.add(lathe([(.5, -7), (7, 0), (.5, 7)], 6, Way(LIT | WET), [(255, 60, 90), (70, 160, 255)][i & 1]), V(np.cos(a)*42, 56, np.sin(a)*42))
    return m
def gold_at(x, z):
    """How high the gold lies in the hold."""
    return 118*np.exp(-((x+30)/150)**2-((z-20)/210)**2)+66*np.exp(-((x-90)/90)**2-((z+190)/110)**2)+60*np.exp(-((x+60)/110)**2-((z-250)/90)**2)-10
def heap_of_gold():
    f = gold_at; r = np.random.default_rng(6); m = Mesh(); X, Z = np.linspace(-270, 250, 25), np.linspace(370, -330, 31); m.grid([[V(x, f(x, z)+r.uniform(-3, 3), z) for x in X] for z in Z], [[(196, 156, 84)]*25]*31, [[(x/110, z/110) for x in X] for z in Z], Way(LIT, 'coins')); m.add(coins(r, 230, 250, 320, f, Way(LIT))); return m
def chest():
    o = Mesh(); W, B = Way(LIT, 'planks'), Way(LIT | WET); c, g = (214, 150, 110), (240, 184, 80)
    for a, b in (((-92, 0, -60), (92, 78, -50)), ((-92, 0, 50), (92, 78, 60)), ((-92, 0, -50), (-82, 78, 50)), ((82, 0, -50), (92, 78, 50)), ((-92, 0, -60), (92, 8, 60))): box(o, a, b, W, c, 1/90)
    for x in (-60, 60): box(o, (x-9, -2, -64), (x+9, 80, -58), B, g); box(o, (x-9, -2, 58), (x+9, 80, 64), B, g)
    l = Mesh(); A = np.linspace(0, np.pi, 11)
    for rr, s in ((60, 1), (51, -1)):
        K = [[l.point((x, np.sin(a)*rr*.8, 60+np.cos(a)*rr), c, (x/90, a)) for x in (-92, 92)] for a in A]
        for a, b in zip(K, K[1:]): q = (a[0], a[1], b[1], b[0]); l.four(*(q if s > 0 else q[::-1]), W)
    for x, f in ((-92, 1), (92, -1)):
        k = l.point((x, 0, 60), c, (.5, 0)); Q = [l.point((x, np.sin(a)*60*.8, 60+np.cos(a)*60), c, (np.cos(a), a)) for a in A]
        for a, b in zip(Q, Q[1:]): l.face(*((k, a, b)[::f]), W); l.face(*((k, b, a)[::f]), W)
    for x in (-60, 60):
        K = [[l.point((x+d, np.sin(a)*63*.8, 60+np.cos(a)*63), g) for d in (-9, 9)] for a in A]
        for a, b in zip(K, K[1:]): l.four(a[0], a[1], b[1], b[0], B)
    return o, l
def bed(x, z):
    d = np.hypot(x/760, z/1500); return 46*np.sin(x/520+.6)*np.sin(z/610)+24*np.sin(x/210+z/330)+190*np.clip((np.hypot(x, z*.8)-1700)/2600, 0, 1)**1.4+70*np.exp(-((d-1)/.25)**2)-20
def sands(S):
    c = lambda x, z: tuple(np.array((214, 204, 182))*(.80+.2*np.sin(x/310)*np.sin(z/270))); how = Way(LIT, 'sandy'); at, m = ground(bed, -2200, 2200, -2600, 2600, 56, how, c, 1/520); S['SAND'] = m; m.v = [p+at for p in m.v]; far = Mesh(); E = np.linspace(0, 2*np.pi, 41); Q = [1500, 2100, 3000, 4500, 7000, 12000]
    far.grid([[V(np.sin(a)*q*1.05, bed(np.sin(a)*q, np.cos(a)*q)-(60 if q < 2500 else 0), np.cos(a)*q*1.05) for a in E] for q in Q], [[(196, 188, 170)]*41]*6, [[(np.sin(a)*q/520, np.cos(a)*q/520) for a in E] for q in Q], how); far.f = [(a, c, b, h) for a, b, c, h in far.f]; S['SAND_FAR'] = far
def reef(S, r):
    """Stones, coral and weed, in one solid for each lot."""
    HUES = [(255, 96, 120), (255, 160, 60), (232, 120, 226), (110, 226, 190), (255, 220, 100)]
    for k in range(4):
        m = Mesh(); m.add(rocky(lathe([(150, -40), (140, 60), (96, 130), (40, 168), (1, 176)], 11, Way(LIT, 'rock'), (214, 214, 210), (3, 1/170)), 60+k, .2)); c = [HUES[i] for i in r.permutation(5)]
        for i in range(8):
            a, q = r.uniform(0, 6.28), r.uniform(60, 210); h = 150*np.sqrt(max(0, 1-(q/190)**2)); w = c[i % 3]; pale = tuple(min(255, v+60) for v in w)
            if i % 2:
                for j in range(6): l = r.uniform(46, 120); m.add(lathe([(12, 0), (10, l*.6), (8, l), (.5, l+8)], 6, Way(LIT), [w, w, pale, pale]), V(np.cos(a)*q+r.uniform(-20, 20), h-10, np.sin(a)*q+r.uniform(-20, 20)), rot(r.uniform(-90, 90), 0, r.uniform(-90, 90)))
            else: m.add(lathe([(18, 0), (12, 30), (50, 58), (58, 64), (48, 68), (1, 60)], 11, Way(LIT), [w, w, pale, pale, w, w]), V(np.cos(a)*q, h-8, np.sin(a)*q), rot(r.uniform(-50, 50), 0, r.uniform(-50, 50)), r.uniform(.7, 1.3))
        S[f'REEF{k}'] = m
def weed():
    o = []
    for f in (1, -1):
        m = Mesh(); r = np.random.default_rng(3)
        for i in range(9):
            a, h, p = r.uniform(0, 512), r.uniform(150, 330), r.uniform(0, 6.28); R = rot(0, a); at = V(r.uniform(-60, 60), 0, r.uniform(-60, 60)); K = [[m.point(at+R@V(x*12*(1-.85*(j/7)**2)+f*34*np.sin(p+j*.8)*(j/7)**1.4, h*j/7, 0), (24+60*j/7, 74+90*j/7, 40+24*j/7)) for x in (-1, 1)] for j in range(8)]
            for u, v in zip(K, K[1:]): m.four(u[0], u[1], v[1], v[0], Way(LIT)); m.four(v[0], v[1], u[1], u[0], Way(LIT))
        m.n = [norm(V(.3, 1, .3))]*len(m.v); o.append(m)
    return o
def shared(S):
    """What other scenes show too."""
    S['GOBLET'], S['CROWN'] = goblet(), crown(); S['CHEST'], S['LID'] = chest(); m = Mesh(); I = np.linspace(-1, 1, 11)
    for f in (1, -1):
        K = [[m.point((x*62, y*44+5*np.sin(x*2.6), 9*np.sin(x*2.2)+4*y*y), t=((x+1)/2, (1-y)/2)) for x in I] for y in np.linspace(-1, 1, 5)]
        for a, b in zip(K, K[1:]):
            for j in range(10): m.four(*(a[j], a[j+1], b[j+1], b[j])[::f], Way(LIT, 'map'))
    S['MAP'] = m; S['*beam'] = m = Mesh(); m.quad([(-64, -64, 0), (64, -64, 0), (64, 64, 0), (-64, 64, 0)], Way(ADD | BLEND | NOFOG | CLAMP, 'beam')); world.THROUGH.add('*beam')
