"""The sunken galleon: from the sunny sea through its surface, down to the wreck, and into the hold full of gold."""
import world; from world import *; from galleon import *; from gx import GOLD
BARS = 11; LEVEL = 1900; SUN = norm(V(.40, .84, -.30)); LOOK = {}
WORDS = [(2.0, 3.3, 'THROUGH THE SURFACE'), (3.7, 5.1, 'THE SUNKEN GALLEON'), (5.5, 6.7, 'LIGHT AND SHADOW'), (8.3, 9.5, 'THE GOLD SEES YOU')]
STILL_LIT = {'SAND', 'SAND_FAR'}; USES = [f'{w}_' for w in FRIENDS]+ENEMIES+'kingcrab boss moray kraken EEL ARM LETTER_ BUBBLE GREAT *glow *foam *drop *shaft SUN RAFT SAIL HULL DECKS FLOOR RAG PORT CANNON HEAP GOBLET CROWN CHEST LID SAND REEF WEED SKY FAR'.split()
def solids(S):
    S['RAFT'] = raft(); S['SAIL'], S['SAIL~'] = sail_(-1), sail_(1)
    for n in ('SAIL', 'SAIL~'): m = S[n]; k = len(m.v); m.n = [None]*k; m.shine(); q = Mesh(); q.add(m); q.v += [p.copy() for p in m.v]; q.n += [-a for a in m.n]; q.c += m.c; q.t += m.t; q.f += [(a+k, c+k, b+k, h) for a, b, c, h in m.f]; S[n] = q
    S['HULL'], S['DECKS'], S['RAG'], S['PORT'], S['CANNON'] = hull(), decks(), rag(), port(), cannon(); S['HEAP'] = heap_of_gold(); S['GOBLET'], S['CROWN'] = goblet(), crown(); S['CHEST'], S['LID'] = chest(); sands(S); reef(S, np.random.default_rng(17)); S['WEED'], S['WEED~'] = weed()
    m = Mesh(); Z = np.linspace(-1000, 1000, 41); X = np.linspace(-1, 1, 13); m.grid([[V((w := side(z/LONG+.5, .16, 1, 24)[0])*x, 100, z) for x in X] for z in Z], [[(150, 116, 92)]*13]*41, [[(x*1.8, z/300) for x in X] for z in Z], DARK); S['FLOOR'] = m
    S['SKY'] = dome([(-40, (170, 214, 240)), (0, (196, 228, 246)), (10, (150, 208, 246)), (30, (84, 164, 238)), (90, (40, 110, 214))], SUN, (255, 246, 214), .9, 24); S['FAR'] = dome([(-90, (8, 60, 92)), (-12, (12, 82, 118)), (0, (18, 104, 140)), (20, (36, 140, 172)), (50, (84, 190, 206)), (90, (150, 228, 226))], SUN, (190, 250, 236), .5, 5)
    for n in ('SKY', 'FAR'): S[n].f = [(a, c, b, h) for a, b, c, h in S[n].f]          # seen from inside
SHIP = lambda *p: ship_at(p or (0, 0, 0)); HOLD = lambda *p: ship_at(V(*(p or (0, 0, 0)))+V(0, 100, 0))
EYE = keys([(-1, (330, LEVEL+150, 2130)), (0, (290, LEVEL+140, 2090)), (.9, (190, LEVEL+116, 2010)), (1.35, (160, LEVEL+76, 1990)), (1.62, (150, LEVEL+14, 1970)), (1.85, (160, LEVEL-80, 1940)), (2.3, (260, LEVEL-210, 1880)), (3.1, (760, 1430, 1560)), (4.0, (1420, 920, 700)), (4.8, (1330, 600, -640)), (5.4, (1130, 460, -1150)), (6.1, (1080, 400, -700)), (6.8, (960, 360, 0)), (7.4, SHIP(640, 310, 140)), (8.0, SHIP(390, 325, 140)), (9.0, SHIP(335, 322, 190)), (10, SHIP(330, 306, 90)), (11, SHIP(372, 316, 60)), (12, SHIP(380, 318, 50))], 9)
SEE = keys([(-1, (0, LEVEL+110, 1250)), (0, (0, LEVEL+110, 1250)), (1.0, (0, LEVEL+80, 1300)), (1.6, (0, LEVEL-40, 1330)), (2.0, (0, LEVEL-190, 1330)), (2.5, (60, LEVEL-330, 1180)), (3.1, (110, 960, 380)), (4.0, (60, 540, 0)), (4.8, (250, 440, -420)), (5.4, (340, 330, -640)), (6.1, (330, 310, -380)), (6.8, (300, 290, 40)), (7.4, SHIP(0, 240, 100)), (8.0, SHIP(-90, 215, 50)), (9, SHIP(-110, 205, 20)), (10, SHIP(-130, 215, 0)), (12, SHIP(-130, 230, 0))], 9)
SWIM = keys([(1, (60, LEVEL-160, 1500)), (1.8, (30, LEVEL-230, 1480)), (2.4, (110, LEVEL-400, 1340)), (3.1, (380, 1110, 980)), (4.0, (860, 640, 140)), (4.8, (780, 420, -720)), (5.4, (640, 330, -860)), (6.1, (600, 270, -420)), (6.8, SHIP(500, 230, 60)), (7.4, SHIP(230, 200, 110)), (8.0, SHIP(20, 200, 40)), (12, SHIP(0, 200, 40))], 9)
STAND = [(-60, 0, -112), (-60, 0, 134), (-50, 0, -184), (-40, 0, 198)]
HOLES = [(-960, .62), (-770, .40), (-770, .66), (-580, .42), (-580, .68), (-390, .42), (-390, .68), (-200, .70), (430, .66)]; GUN = [(-200, .42), (430, .40), (620, .42)]
def way_out(z, v):
    """Where on the hull, and which way it looks there."""
    s = z/LONG+.5; p = side(s, v); a, b = side(s+.01, v)-p, side(s, v+.02)-p; n = norm(np.cross(b, a)); n = n*np.sign(n[0]); u = norm(b-n*(b@n)); return p, np.stack([np.cross(u, n), u, n], 1)
def shaft(s, at, wide, long, a, c=(190, 246, 236)):
    r = norm(np.cross(SUN, at-s.eye)); s.put('*shaft', at, np.stack([r*wide/long, SUN, np.cross(r, SUN)*wide/long], 1), long/64, 1, c, a, last=1)
def play(s, first=0, last=1 << 30):
    r = np.random.default_rng(23); stones = [(a := r.uniform(0, 6.283), q := r.uniform(560, 2300), V(np.sin(a)*q*1.02+(80 if q < 700 else 0), 0, np.cos(a)*q*1.3), r.integers(4), r.uniform(.6, 1.5), r.uniform(0, 1024)) for _ in range(46)]; stones = [q for q in stones if not (abs(q[2][0]) < 560 and abs(q[2][2]) < 1500) and not (300 < q[2][0] < 1500 and -1500 < q[2][2] < 1100)]; weeds = [(V(x := r.uniform(-1700, 1900), 0, z := r.uniform(-2100, 2200)), r.uniform(.6, 1.4), r.uniform(0, 6)) for _ in range(74)]; weeds = [q for q in weeds if (q[0][0] < -470 or q[0][0] > 1500 or abs(q[0][2]) > 1500) and not (100 < q[0][0] < 1500 and q[0][2] > 0)]
    rays = [(V(r.uniform(-1700, 1700), 1000, r.uniform(-2000, 1700)), r.uniform(60, 210), r.uniform(0, 6)) for _ in range(26)]; gems = [(V(r.uniform(-230, 210), 0, r.uniform(-270, 320)), r.uniform(0, 1024), r.uniform(-150, 150), i % 3) for i in range(17)]
    G = gold_at
    for t in range(first, min(last, BARS*BAR)):
        b, w = t/BAR, t/60; eye, see = V(*EYE(b)), V(*SEE(b)); dive = ease((b-1.55)/.25); inside = ease((b-7.1)/.7); opened = ease((b-9.55)/.35); deep = np.clip((LEVEL-eye[1])/1600, 0, 1); shine = opened*(1+.12*np.sin(w*9)); eye = eye+V(np.sin(w*.9)*6, np.sin(w*1.25)*7*(1-dive), np.cos(w*.8)*6)
        fog = mix(mix((168, 212, 240), (26, 122, 158), dive), (12, 82, 118), deep*.8); L = SHIP(-190+24*np.sin(w*.9), 345+9*np.sin(w*1.7), 130+30*np.cos(w*.7)); B = look(SHIP(120, 190, 60)-L, roll=.1*np.sin(w*1.1)); lamp = L+B@LURE*.52; lc = np.array((1.9, 1.45, .75))*(.94+.06*np.sin(w*13)); lr = 230
        CH = HOLD(-150, G(-150, 10)-6, 10); CR = LEAN@rot(0, 256)
        if opened > 0: k = opened; lamp = lamp*(1-k)+(CH+V(60, 150, 0))*k; lc = lc*(1-k)+np.array((1.5, 1.15, .55))*k*(1+.08*np.sin(w*9)); lr = 230+130*k
        warm = np.array(mix((1.25, 1.18, 1.05), (1.35, 1.55, 1.45), dive))*(1-.10*deep); amb = np.array(mix(mix((.42, .48, .58), (.17, .31, .38), dive), (.24, .22, .27), inside)); sky = np.array(mix(mix((.30, .36, .44), (.22, .44, .50), dive), (.26, .24, .24), inside)); c = SWIM(b)
        look_at = see*(1-inside)+SHIP(40, 200, 60)*inside; wide = 760+500*ease((b-2.3)/.8)-560*ease((b-4.7)/.8)-160*inside; many = 150*(b > 1.55)*(1-ease((b-2.6)/.6)); trail = many > 1; over = (255, 255, 255, 215*np.exp(-((b-1.665)/.045)**2)); veil = stage_of(b, BARS, .30, .5)
        if veil > 0: over = (4, 16, 30, veil)
        s.row(eye, see, SUN, warm, amb, sky, fog, (1500-1240*dive, 9500-5200*dive), look_at, wide, lamp, lc*dive, lr, HOLD(-40, 150, 20) if b > 6.6 else None, w, LEVEL, 1 if b < 6.6 else 0, .55+.35*opened, .92*ease((b-1.6)/.1)*(1-.90*ease((b-2.1)/1.6)), over,
              a=(1000*(1-ease((b-2.7)/.5)), 190, LEVEL-330, 1800, 250, 330, .8, 5.5, LOOK.get('soap', 0), 235, 250, 255, 235) if trail else (260, *SHIP(300, 150, -100), 520, 900, .11, 7, LOOK.get('soap', 0), 235, 250, 255, 210), b=(420*dive, 9, -7, 5, 1500, 0, 0, 3.4, LOOK.get('glow', 0), 150, 220, 210, 150), shoal=(520*(b > 1.6), 0, 1010+60*np.sin(w*.4), 40, 760, 150, .42, 17, 2.2, 1.15), roll=.016*np.sin(w*1.1)+.05*np.sin((b-2)*1.6)*dive*(1-inside))
        if eye[1] > LEVEL-60: s.put('SKY', eye)
        if eye[1] < LEVEL+40: s.put('FAR', eye)
        for q0, q1, word in WORDS: q0 <= b < q1 and s.say(word)
        s.put('SAND', (0, 0, 0)); s.put('SAND_FAR', (0, 0, 0)); s.put('HULL', SHIP(), LEAN); s.put('DECKS', SHIP(), LEAN); s.put('FLOOR', SHIP(), LEAN); s.put('RAG', SHIP(0, 1130, 92), LEAN@rot(0, 0, 22), 1, 1)
        for _, _, p, k, z, a in stones: s.put(f'REEF{k}', V(p[0], bed(p[0], p[2])-14, p[2]), rot(0, a), z)
        for i, (p, z, a) in enumerate(weeds): s.put('WEED', V(p[0], bed(p[0], p[2])-8, p[2]), rot(0, a*160), z, swing(w*1.3+a))
        if b > 1.5 and inside < 1:
            for i, (p, wd, a) in enumerate(rays): d = np.linalg.norm((p-eye)*V(1, 0, 1)); shaft(s, p, wd, 1000, (46+34*np.sin(w*.8+a))*dive*(1-inside)*np.clip((d-240)/500, 0, 1))
        # on the raft, and off it
        n = V(0, 9*np.sin(w*1.7), 0); Rr = rot(22*np.sin(w*1.4), 590, 20*np.sin(w*1.9+1)); C = V(0, LEVEL+20, 1200)+n; s.put('RAFT', C, Rr); s.put('SAIL', C, Rr, 1, swing(w*2.2))
        for i, f in enumerate(FRIENDS):
            j = .98+i*.15; seat = C+Rr@V(-120+80*i, 8, -120); o = V(np.cos(i*1.571+w*.5)*92, np.sin(i*1.571+w*.5)*70, np.sin(i*2.4+w*.4)*60); land = V(150-85*i, LEVEL-20, 1530)
            if b < j: cheers(s, f, seat, V(.2, 0, 1), w, i, 1, .55*(b > .25)); continue
            u = (b-j)/.42
            if u < 1: p = seat*(1-u)+land*u+V(0, 60+230*4*u*(1-u)*.8, 0); d = norm((land-seat)*V(1, 0, 1)+V(0, 700*(1-2*u), 0)); fg.axolotl(s, p, look(norm(d+V(0, .2, 0)))@rot(60+230*u), f, 1, w*60, legs=(60, -60), arms=(460, 460), out=(60, 60), flutter=2); continue
            if u < 1.5: s.put('*foam', land*V(1, 0, 1)+V(0, LEVEL+20+60*np.sin((u-1)*6.28), 0), s.R.T, (.5+2.2*(u-1)), 1, (255, 255, 255), 230*(1.5-u)*2, last=1)
            into = ease((u-1)/1.2); p = land*(1-into)+(c+o)*into-V(0, 190*np.sin(np.pi*into)*.6, 0); h = ease((b-7.5-i*.12)/.7); d = norm(V(*SWIM(b+.12))-c+V(0, 1e-3, 0)); st = HOLD(STAND[i][0], G(STAND[i][0], STAND[i][2]), STAND[i][2])
            if h < 1: q = w*9+i; fg.axolotl(s, p*(1-h)+(st+V(0, 50, 0))*h, look(norm(d*(1-h)+norm(CH-st)*h))@rot(130*(1-h)+20*np.sin(w*2+i), 0, 30*np.sin(w*1.7+i*2)), f, 1-.2*h, w*60+i*13, legs=(110*np.sin(q), -110*np.sin(q)), arms=(330+90*np.sin(q*.5), 330-90*np.sin(q*.5)), out=(70, 70), flutter=1.5)
            else: cheers(s, f, st, flat(CH-st)+(V(.5, 0, .2)*opened if b < 10 else flat(eye-st)*1.6), w, i, .8, .12+.8*opened)
        # who lives in the wreck
        for i, (z, v) in enumerate(HOLES):
            p, Q = way_out(z, v); p, Q = SHIP(*p), LEAN@Q; s.put('PORT', p, Q)
            q = ease((b-(4.0+.27*i if z < 300 else 3.6))/.30); q *= 1+.14*np.sin(w*5+i)*(q > .5)
            if q > .02 and b < 7.9: g = norm(Q[:, 2]+norm(eye-p)*.55); who(s, ENEMIES[i], p+Q[:, 2]*(-34+104*q)+Q[:, 1]*6*np.sin(w*4+i), look(g, roll=.22*np.sin(w*4.4+i*2)), .74*min(1, .3+q), swing(w*7+i), 900)
        for i, (z, v) in enumerate(GUN):
            p, Q = way_out(z, v); p, Q = SHIP(*p), LEAN@Q; s.put('PORT', p, Q, 1); s.put('CANNON', p+Q[:, 2]*20, Q, .95)
            if i == 0: q = ease((b-5.55)/.3)*(1-ease((b-6.9)/.3)); m = p+Q[:, 2]*(90+190*q)+V(0, 14*np.sin(w*3), 0); X = look(norm(Q[:, 2]+.35*V(0, np.sin(w*2.2), np.cos(w*1.9)))); q > .02 and (who(s, 'moray', m, X, 1.02, swing(w*6)), s.put('EEL', m-X@V(0, 6, 34), X, .92, swing(w*4)))
        K = SHIP(-300, 800+14*np.sin(w*1.5), 330)
        if b < 8:
            for _ in kraken(s, K, look(flat(eye-K)+V(0, .12, 0), roll=.06*np.sin(w)), 2.7, w, K[1]-150, 170, .95, .30, 2.5, 1.): pass
        for i in range(5): a = w*.35+i*1.257; p = SHIP(560+200*np.cos(a), 640+130*np.sin(a*1.7+i), -300+640*np.sin(a)); b < 7.2 and who(s, ('jelly', 'puffer', 'hunter', 'cuttle', 'octopus')[i], p, look(V(-np.sin(a)*200, 40*np.cos(a*1.7), 640*np.cos(a))), .62, swing(w*6+i), 900)
        # the hold
        if b > 5.6:
            s.put('HEAP', HOLD(), LEAN, flags=GOLD); s.put('CHEST', CH, CR); s.put('LID', CH+CR@V(0, 78, -60), CR@rot(-300*opened-10), 1)
            for p, a, e, k in gems: h = G(p[0], p[2]); (abs(p[0]+150) > 120 or abs(p[2]-10) > 110) and s.put(('GOBLET', 'CROWN', 'GOBLET')[k], HOLD(p[0], h-6, p[2]), LEAN@rot(e, a, e/2), .52, flags=GOLD)
            who(s, 'boss', L, B, .52, swing(w*3)); s.put('*glow', L+B@LURE*.52, s.R.T, 1.9, 1, (255, 226, 150), 210*(1-.6*opened)); KC = HOLD(-255, 128+7*abs(np.sin(w*3)), 10); who(s, 'kingcrab', KC, look(flat(CR[:, 2]+V(0, 0, .25*np.sin(w*1.3))), roll=.08*np.sin(w*3)), 1.22, swing(w*(3+6*opened)))
            if opened > 0:
                m = CH+V(0, 80, 0); s.put('HEAP', m-V(0, 30, 0), CR, .24, flags=GOLD); s.put('*glow', m+V(20, 40, 0), s.R.T, 4.2*opened, 1, (255, 200, 96), 120*opened)
                for i in range(7): u = ease((b-9.7-i*.07)/.5); u > 0 and s.put(f'LETTER_{i}', m*(1-u)+(SHIP(60, 338, 62)+LEAN@V(0, 8*np.sin(w*4+i), 0)+s.R[0]*(-106+(37*i+(24 if i > 2 else 0))))*u, s.R.T@rot(0, 1024*(1-u)+26*np.sin(w*2.6+i)), .50*(.2+.8*u), first=None)
            for x, z in ((0, 40), (150, -520), (-130, 520)): shaft(s, SHIP(x, 230, z)+SUN*60, 120 if x == 0 else 90, 230, 90*(.8+.2*np.sin(w+x))*inside)
        if trail: [s.bubble(V(190+130*np.sin(i*2.4), LEVEL-60-250*((i*.37-w*.5) % 1), 1780+130*np.cos(i*3.1)), 9+17*((i*.61) % 1), w+i) for i in range(16)]
        else: [s.bubble(SHIP(430+260*np.sin(i*2.4), 120+1300*((i*.37+w*.085) % 1), 760*np.sin(i*5.1)), 14+22*((i*.61) % 1), w+i) for i in range(18) if inside < 1]
