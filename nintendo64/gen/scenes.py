"""What happens, bar by bar."""
from stage import *; import figures as fg, places
SUN = V(-.55, .16, -.82); WORDS = [(.5, 2.0, 'BANANAI PRESENTS'), (2.6, 4.1, 'A NINTENDO 64 OF 1996'), (5.5, 6.8, 'SMOOTH AND SHINY')]; BARS = 11
SKY = [(-90, (96, 100, 172)), (-25, (150, 140, 204)), (-7, (214, 178, 214)), (0, (255, 206, 190)), (6, (255, 196, 176)), (16, (214, 160, 200)), (34, (122, 128, 212)), (90, (58, 78, 170))]; HAZE = (232, 190, 210)
PINK, WHITE = (255, 214, 222), (255, 255, 255)
LAND = [('ISLAND_0', (-520, -150, -500), .9), ('ISLAND_1', (560, 60, -1150), 1.), ('ISLAND_2', (-640, 210, -1750), 1.), ('ISLAND_0', (430, -260, -2000), .7), ('ISLAND_1', (-980, -120, -2900), 1.2), ('ISLAND_2', (900, 330, -2500), .9), ('ISLAND_0', (1250, -200, -4100), 1.4), ('ISLAND_2', (-1150, 260, -4500), 1.3), ('ISLAND_1', (-1900, -60, -6100), 1.6), ('ISLAND_0', (1800, 240, -6900), 1.5), ('ISLAND_2', (300, 520, -8600), 1.6), ('ISLAND_1', (-900, 380, -8200), 1.2)]
FALL, LOW = V(60, 560, -3250), -760
def solids():
    import assets
    S = {}; fg.friend(S); S['SKY'] = places.dome(SUN, SKY, (255, 236, 176)); S['SEA'] = places.sea((206, 176, 224))
    for i, (r, d, t, h) in enumerate(((210, 230, 2, 24), (270, 330, 3, 34), (240, 420, 2, 30))): S[f'ISLAND_{i}'], S[f'ISLAND_{i}_F'] = (places.island(r, d, 3+i, t, hill=h, far=f) for f in (False, True))
    S['CLIFF'], S['CLIFF_F'] = (places.island(520, 430, 11, 4, hill=40, far=f) for f in (False, True)); S['FALL'] = places.fall(300, 1240); S['BACK'] = places.island(235, 60, 21, 0, hill=34, flat=True); S['PALM'] = model('assets/models/palm.obj', None, (PLAIN, None)); S['WHALE_0'], S['WHALE_1'] = places.whale(-1), places.whale(1)
    for i, (c, m) in enumerate(zip('AXONEON', [(255, 70, 160), (255, 130, 60), (255, 215, 70), (60, 215, 235), (90, 235, 130), (255, 200, 60), (90, 160, 255)])): S[f'LETTER_{i}'] = fg.letter(c, m)
    for n in places.SPOTS: S['*'+n] = places.square(n)
    return S
def mist(s, at, wide, a, c=WHITE, seed=0):
    """It thins out close to the eye, where it would cover the screen again and again."""
    a = a*np.clip((-(s.R@(V(*at)-s.eye))[2]-wide*.7)/500, 0, 1)
    s.spot('*puff', at, wide, wide*.62, c, a, turn=.12*np.sin(seed*2.1))
def spray(s, at, age, n, seed, wide, high, size=9, c=WHITE):
    """Drops thrown from a place; age 0 to 1."""
    if not 0 < age < 1: return
    R = np.random.default_rng(seed)
    for _ in range(n): a, k, h = R.uniform(0, 6.283), R.uniform(.25, 1), R.uniform(.5, 1); s.spot('*drop', V(*at)+V(np.cos(a)*wide*k*age, high*h*4*age*(1-age)-high*.9*age**2, np.sin(a)*wide*k*age), size*R.uniform(.5, 1.2)*(1-age*.5), None, c, 230*min(1, (1-age)*3))
def sunrise(s):
    Z = keys([(-1, 700), (0, 260), (5, -3050), (6, -3750), (8, -5100), (11, -6150), (12, -6500)], 12); X = keys([(0, 60), (1.5, -90), (3, 130), (4.5, 40), (5.6, 60), (6.6, -40), (8, 0), (12, 0)], 14); Y = keys([(0, 60), (1.5, -40), (2.6, 90), (4, 20), (5, 30), (6.3, 60), (7, 200), (7.6, 260), (8.15, 0), (12, 0)], 10)
    W = keys([(0, -1700), (6.2, -1500), (7.0, -640), (7.5, -215), (7.9, -262), (8.6, -232), (12, -236)], 5); ang = keys([(0, 196), (1.2, 160), (2.4, 60), (3.4, 14), (4.6, -16), (5.6, 8), (6.4, -8), (7.2, 40), (8.4, 66), (9.6, 34), (11, 22), (12, 20)], 16); dist = keys([(0, 520), (1.2, 380), (2.6, 330), (4, 420), (5.3, 330), (6.1, 260), (6.9, 900), (7.6, 1240), (8.6, 900), (9.7, 430), (12, 380)], 13); up = keys([(0, 130), (1.4, 40), (2.6, 90), (4, 30), (5.6, 20), (6.4, 60), (7.2, 190), (8.4, 260), (9.7, 40), (12, 24)], 14)
    P = lambda b: V(X(b), Y(b), Z(b))
    for r in range(BARS*BAR):
        b = r/BAR; t = r*2; land = ease((b-7.75)/.4); wz = Z(b)+60; whale = V(0, W(b)+10*np.sin(t/50), wz); top = whale+V(0, 212, -40); fly = P(b); A = fly*(1-land)+(top+V(0, 74+3*np.sin(t/14)+90*np.exp(-max(0, b-8.1)*5)*abs(np.sin((b-8.1)*9))*(b > 8.1), 60))*land; vel = P(b+.03)-P(b-.03)
        a = np.radians(ang(b)); C = A*(1-(q := ease((b-6.35)/.65)*(1-ease((b-8.6)/1.1)*.8)))+(whale+V(0, 150, 60))*q+V(0, 40, 0)*ease((b-8.6)/1.1); eye = C+V(np.sin(a)*dist(b), up(b), -np.cos(a)*dist(b)); dark = max(1-ease((b-.06)/.6), ease((b-(BARS-.62))/.5)); shake = 5*max(0, 1-abs(b-7.35)/.5)
        s.row(eye+V(0, shake*np.sin(t*.9), 0), C+V(0, 10, 0), norm(norm(SUN)+norm(eye-C)*.9+V(0, .35, 0)), (255, 226, 186), (118, 104, 148), HAZE, (900, 6800), roll=.10*np.sin(t/95)*(1-land), veil=255*dark); s.sky('SKY')
        sun = eye+norm(SUN)*2900; s.spot('*glow', sun, 1500, None, (255, 226, 150), 190, near=-9000); s.spot('*ball', sun, 210, None, (255, 250, 220), 255, near=-8000)
        for i in range(9): q = i*.7+.4; e = (.09, .16, .24)[i % 3]; s.spot('*streak', eye+V(np.sin(q)*2600, 2600*e+90, np.cos(q)*2600), 900, 130, (255, 222, 226), 150, near=-7000)
        s.blend('SEA', (eye[0]//520*520, LOW, eye[2]//520*520), size=2, arg=t/8 % 256, a=255, near=-6000)
        for i, (n, p, k) in enumerate(LAND): s.put(n+'_F'*int(np.linalg.norm(V(*p)-eye) > 1500*k), V(*p)+V(0, 14*np.sin(t/80+i*1.7), 0), rot(0, i*170+t/14), k)
        s.put('CLIFF'+'_F'*int(eye[2] < -4900), FALL+V(40, -14, -470), rot(0, 90)); s.blend('FALL', FALL, arg=t*5.2 % 256)
        for i in range(8): q = (t/90+i/8) % 1; mist(s, FALL+V(-130+i*37, -1130-60*np.sin(i)+q*90, 60+20*np.sin(i*3)), 170+150*q, 190*np.sin(q*np.pi), seed=i)
        for i in range(26): k = i*1.31; z = eye[2]//700*700+1400-(i % 13)*620; mist(s, (np.sin(k*7.7)*1900+30*np.sin(t/70+i), LOW+40+60*np.sin(k*3), z), 420+130*np.sin(k*5), 150*np.clip((abs(z-eye[2])-150)/500, 0, 1)*np.clip((3000-abs(z-eye[2]))/1200, 0, 1), PINK if i % 3 else WHITE, i)
        wet = ease((b-5.02)/.12)*(1-.35*ease((b-7)/3)); spread = ease((b-.4)/.6)*(1-land)
        d = V(*vel); d[1] *= .8; body = fg.facing(d, roll=-np.clip(vel[0]*.020, -.7, .7))@rot(150*(1-land)); stand = fg.facing(V(np.sin(a)*.8, 0, -np.cos(a)*1.))@rot(0, 0, 26*np.sin(t/14)*land); R = body if land < .5 else stand; fg.axolotl(s, A, R, t*(1.1 if land < .5 else .8), wet, 1., spread, .7 if land < .5 else 1.)
        cross = 5.03
        for k in range(3): spray(s, P(cross)+V(0, 20, -20-k*40), (b-cross-k*.04)/.7, 16, 50+k, 260, 150, 13)
        for k in range(14):         # drops that stay behind, while it is wet
            q = (t/26+k/14) % 1; n = int(t/26+k/14); g = np.random.default_rng(n*31+k); w = 1-ease((b-5.2)/2.2)
            if b > 5.06 and w > .02: s.spot('*drop', P(b-q*.16)+V(g.uniform(-46, 46), g.uniform(-50, 40)-90*q*q, 30), 6*(1-q*.5), None, WHITE, 230*w)
        if b > 6.1:
            f = .5+.5*np.sin(t/34); tilt = np.clip(-(W(b+.03)-W(b-.03))*.9, -120, 40)*(b < 8.2); M = fg.facing((0, 0, -1.))@rot(tilt, 0, 14*np.sin(t/61)); s.put('WHALE_0', whale, M, 1, f)
            s.put('BACK', whale+M@V(0, 174, 40), M@rot(0, 60)); s.put('PALM', whale+M@V(140, 182, -20), M@rot(0, 200), 1.5); s.put('PALM', whale+M@V(-130, 182, -30), M@rot(0, 610, 20), 1.2)
            for k in range(12): q = k/12*6.283; w = np.clip(1-abs(b-7.15)/.9, 0, 1); mist(s, V(np.cos(q)*330, LOW+110+60*w, wz+np.sin(q)*820), 310+110*w, 235*w, WHITE, k)
            for k in range(3): spray(s, whale+M@V(0, 200, 470), (b-7.62-k*.10)/.62, 14, 80+k, 110, 330, 16)
        if b > 8.35:
            for i in range(7):
                q = (b-8.35-i*.09)/.6
                if q > 0: e = 1-(1-min(1, q))**3+.12*np.sin(min(1, q)*np.pi); F = s.R.T; s.put('LETTER_%d' % i, C+F@V((i-3)*62+(14 if i > 2 else -14), 210*e-124+6*sin(t*7+i*90), 60), F@rot(0, (1-min(1, q))*400+26*sin(t*5+i*60)), .86)
        for x, y, w in WORDS:
            if x <= b < y: s.say(w)
