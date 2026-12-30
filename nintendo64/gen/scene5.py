"""The fifth: a storm in the valley. A mountain opens its eyes and stands up; it only wanted somebody to play with."""
from lands import *; from stage import *; import figures as fg
from scene1 import WHITE, mist
from scene2 import tuft
BARS, WORDS = 14, [(2.9, 4.2, 'THE MOUNTAIN WAKES'), (9.0, 10.4, 'JUST A BIG FRIEND')]
SUN = V(.55, .55, .62)
SKY = [(-90, (150, 170, 190)), (-3, (214, 222, 226)), (3, (232, 232, 224)), (14, (190, 214, 236)), (36, (110, 170, 232)), (90, (54, 116, 208))]
hill = lambda x, z: 26*np.sin(x*.004+1)*np.sin(z*.005)+.00016*max(0, abs(x)-300)**2*.55+10*np.sin(x*.013+z*.011)*(abs(x) > 160)
def ground():
    m = Mesh(); X = np.array([-2600, -1700, -1050, -600, -300, -110, 110, 300, 600, 1050, 1700, 2600]); Z = np.linspace(-1300, 4050, 17); m.grid([[V(x, hill(x, z), -z) for x in X] for z in Z], [[np.clip(np.array((120, 156, 96) if abs(x) > 150 else (156, 140, 112))*(1+.12*np.sin(x*.01+z*.013)), 0, 255) for x in X] for z in Z], [[(x*.06, z*.06) for x in X] for z in Z], GRASS); return m.shine()
def pine():
    m = tube([(0, -20, 0), (0, 90, 0)], 11, 3, (PLAIN, None), (110, 80, 66)); [m.add(lathe([(74-i*18, 60+i*56), (3, 160+i*60)], 5, (PLAIN, None), [(44, 92, 74), (90, 150, 104)])) for i in range(3)]; return m
def peak(seed, r, h):
    R = np.random.default_rng(seed); N = 9; m = Mesh(); P = [[V(np.cos(-a)*r*(1-q)**.8*(1+R.uniform(-.12, .12)), h*q-60, np.sin(-a)*r*(1-q)**.8) for a in np.arange(N)*2*np.pi/N] for q in (0, .3, .6, .85, .995)]
    m.grid(P, [[np.array(c)*R.uniform(.9, 1.1)]*N for c in ((96, 120, 96), (128, 124, 128), (146, 138, 146), (232, 236, 244), (255, 255, 255))], [[(j*64/N*2, p[1]*.05) for j, p in enumerate(q)] for q in P], ROCK, True); return m.shine()
STONE = (170, 160, 158)
def boulder(r, seed, s=(1, 1, 1), c=STONE, moss=.35, N=10, H=7, rough=.13):
    """A rock with moss where the rain lands."""
    R = np.random.default_rng(seed); m = Mesh(); P, C = [], []
    for i, e in enumerate(np.linspace(-np.pi/2, np.pi/2, H)):
        row = [V(np.cos(-a)*np.cos(e), np.sin(e), np.sin(-a)*np.cos(e))*(1+(R.uniform(-rough, rough) if 0 < i < H-1 else 0)) for a in np.arange(N)*2*np.pi/N]; P.append([p*V(*s)*r for p in row]); C.append([np.array((112, 160, 84) if p[1] > 1-moss*1.4+.25*R.uniform(-1, 1)*.6 else c)*R.uniform(.88, 1.1)*(.8+.2*i/H) for p in row])
    m.grid(P, C, [[(j*64/N*2, i*64/H*1.5) for j in range(N)] for i in range(H)], ROCK, True); return m.shine()
def giant(S):
    h = boulder(300, 1, (1, .86, .92), rough=.07, N=12, H=8); [h.add(boulder(70, 4+q, (1.5, .55, .8), (150, 142, 142), .5, 7, 5), V(q*115, 96, 226), rot(0, 0, q*-26)) for q in (-1, 1)]; h.add(boulder(62, 9, (.9, .9, 1), (186, 170, 164), 0, 7, 5), V(0, 0, 286)); h.add(boulder(250, 12, (.86, .36, .72), (156, 146, 146), 0, 10, 5), V(0, -176, 66))
    for x, z, k in ((-90, 0, 1.0), (30, -70, 1.3), (120, 20, .85), (-10, 60, .6)): h.add(pine(), V(x, 224, z), np.eye(3), k)
    S['T_HEAD'] = h; e = egg(1, (255, 244, 190), (LAMP, None), 8, 5, (60, 60, 14)); S['T_EYE'] = e; S['T_PUPIL'] = egg(1, (40, 28, 50), (LAMP, None), 7, 4, (30, 34, 16)); S['T_LID'] = boulder(74, 21, (1.02, .98, .5), (150, 142, 142), 0, 9, 6, .04)
    S['T_SMILE'] = tube([(np.sin(a)*132, -np.cos(a)*60, np.cos(a)*22) for a in np.linspace(-1.15, 1.15, 8)], [5, 11, 13, 14, 14, 13, 11, 5], 5, (PLAIN, None), (86, 60, 72))
    b = boulder(500, 2, (1, 1.02, .76), moss=.42, N=11, H=7); [b.add(boulder(210, 30+q, (1.1, .9, 1), moss=.8, N=9, H=6), V(q*430, 330, 0)) for q in (-1, 1)]; b.add(pine(), V(-430, 500, 0), np.eye(3), .9); b.add(tuft(5, 4), V(420, 500, 20), np.eye(3), .35); S['T_BODY'] = b
    S['T_ARM'], S['T_FORE'], S['T_LEG'] = boulder(1, 14, (118, 300, 118), N=8, H=6), boulder(1, 15, (140, 300, 140), moss=.2, N=8, H=6), boulder(1, 16, (190, 330, 200), moss=.2, N=8, H=6)
    p = boulder(1, 17, (190, 62, 170), (184, 172, 166), 0, 10, 5, .05)
    for i, (x, z, r) in enumerate(((-125, 150, -90), (-42, 185, -30), (42, 185, 30), (125, 150, 90))): p.add(boulder(1, 18+i, (42, 40, 100), (176, 164, 160), 0, 7, 5, .06), V(x, 16, z), rot(-46, r*.5))
    p.add(boulder(1, 24, (100, 40, 44), (176, 164, 160), 0, 7, 5, .06), V(200, 16, -10), rot(0, 0, 60)); S['T_HAND'] = p
def rain():
    R = np.random.default_rng(6); m = Mesh()
    for _ in range(46): x, y, z = R.uniform(-420, 420), R.uniform(0, 700), R.uniform(-420, 420); K = [m.point(p, (200, 220, 245, a)) for p, a in (((x-1.5, y, z), 150), ((x+1.5, y, z), 150), ((x+7, y+62, z), 0), ((x+4, y+62, z), 0))]; m.four(*K, (VEIL, None))
    return m.shine()
def bolt(seed):
    R = np.random.default_rng(seed); m = Mesh(); x = 0; P = []
    for i in range(9): P.append([V(x-16+i*1.2, 2600-i*330, 0), V(x+16-i*1.2, 2600-i*330, 0)]); x += R.uniform(-190, 190)
    m.grid(P[::-1], [[(255, 250, 255)]*2]*9, [[(0, 0)]*2]*9, (LAMP, None)); return both(m.shine())
def rainbow():
    m = Mesh(); C = [(255, 90, 90), (255, 170, 70), (255, 236, 90), (110, 230, 120), (90, 170, 255), (170, 110, 240)]; A = np.linspace(.05, np.pi-.05, 15); m.grid([[V(np.cos(-a+np.pi)*r, np.sin(a)*r, 0) for a in A] for r in np.linspace(1900, 2300, 8)], [[(*c, q) for _ in A] for c, q in zip([C[5]]+C[::-1]+[C[0]], (0, 80, 110, 110, 110, 110, 80, 0))], [[(0, 0)]*15]*8, (VEIL, None)); return m.shine()
def ball():
    m = Mesh(); N = 12; C = [(255, 80, 90), (255, 250, 240), (70, 170, 255), (255, 250, 240), (255, 214, 60), (255, 250, 240)]
    for j in range(6): P = [[V(np.cos(-a)*np.cos(e), np.sin(e), np.sin(-a)*np.cos(e))*62 for a in (j*np.pi/3, (j+.5)*np.pi/3, (j+1)*np.pi/3)] for e in np.linspace(-np.pi/2, np.pi/2, 8)]; m.grid(P, [[C[j]]*3]*8, [[(0, 0)]*3]*8, (PLAIN, None))
    m.n = [norm(v) for v in m.v]; return m
def bone(a, b):
    """Turned so that its y goes from a to b."""
    y = norm(b-a); x = norm(np.cross(y, (0, 0, 1) if abs(y[2]) < .95 else (1, 0, 0))); return np.stack([x, y, np.cross(x, y)], 1)
def solids(S):
    fg.friend(S); S['CLEAR'] = dome(SUN, SKY, (255, 246, 206)); S['VALLEY'], S['PINE'] = ground(), pine(); S['PEAK_0'], S['PEAK_1'] = peak(1, 1000, 1900), peak(2, 1300, 1500); giant(S); S['RAIN'], S['BOLT_0'], S['BOLT_1'], S['RAINBOW'], S['TOY'] = rain(), bolt(3), bolt(8), rainbow(), ball()
    from scene2 import leafboat; S['LEAF'] = leafboat()
    for n in ('glow', 'puff', 'drop', 'ball'): S['*'+n] = square(n)
R0 = np.random.default_rng(8); PINES = []
while len(PINES) < 34:
    x, z = R0.uniform(-1900, 1900), R0.uniform(-900, 3900)
    if abs(x) > 260 and not (abs(x) < 1000 and 1200 < z < 3100): PINES.append((x, z, R0.uniform(.8, 1.7)))
PEAKS = [(-2300, 3300, 0, 1.), (2200, 3600, 1, 1.1), (-900, 4500, 1, 1.2), (900, 4700, 0, 1.2), (-3000, 1200, 1, 1.), (3000, 1500, 0, .9), (-2900, -900, 0, .9), (2900, -1000, 1, 1.)]
FLASH = [1.6, 2.6, 2.78, 3.6, 4.62, 5.5, 5.68, 6.9, 8.0]
def giant_at(b, t):
    """Its joints at a bar: (name, place, turn, size)."""
    up = ease((b-4.7)/1.9); G = V(0, 0, -2150); bow = ease((b-7.0)/1.4)*(1-ease((b-10.2)/1.3)); step = ease((b-6.7)/.5)*220; G = G+V(0, 0, step); breath = 10*sin(t*2)
    body = G+V(0, 160+up*1010+breath*up-600*bow-60*abs(np.sin((b-6.7)*np.pi*2))*(6.7 < b < 7.2), 0); lean = 34+40*bow-34*up; B = rot(lean, 0, 8*sin(t*1.5)*up); head = body+B@V(0, 640-190*(1-up), 60+150*(1-up)+110*bow); nod = 30*bow+26*(1-up)-8*ease((b-11)/1); H = rot(nod, 26*sin(t*1.1)*up*(1-bow)*(b < 11), 10*sin(t*1.7)*up); L = []
    L += [('T_BODY', body, B, 1), ('T_HEAD', head, H, 1)]; wake = ease((b-3.0)/.35); blink = 1 if (t % 230) > 9 or b < 4 else .1
    lid = (1-wake*(.55+.45*ease((b-8.8)/.5)))*1+(1-blink)
    for q in (-1, 1):
        e = head+H@V(q*112, 24, 276)
        if wake > 0: L += [('T_EYE', e, H, 1), ('T_PUPIL', e+H@V(q*-8+10*sin(t*3)*(b < 5), -4-6*bow, 30), H, 1.0+.25*ease((b-9)/.5))]
        L.append(('T_LID', e+H@V(0, 100*(1-min(1, lid)), 0), H, 1))
    if b > 8.8: L.append(('T_SMILE', head+H@V(0, -100, 290), H@np.diag([1, max(.1, ease((b-8.8)/.5)), 1]), 1))
    lift = ease((b-10.6)/1.3)
    down = ease((b-7.3)/1.2); hand = (body+V(520, -480, 160))*(1-down)+(V(60, 66, -760))*down; hand = hand*(1-lift)+(head+V(20, -420+160*ease((b-12)/.5), 560))*lift
    for q in (-1, 1):
        s0 = body+B@V(q*470, 300, 0); h = hand if q > 0 else body+B@V(-600+20*sin(t*2), -430+(900*ease((b-11.7)/.5)+120*sin(t*14))*(b > 11.7), 180); mid = (s0+h)/2+V(q*(200-90*down*(q > 0)), 40*(b < 11.7), -80); L += [('T_ARM', (s0+mid)/2, bone(s0, mid), max(.45, np.linalg.norm(mid-s0)/560)), ('T_FORE', (mid+h)/2, bone(mid, h), max(.45, np.linalg.norm(h-mid)/560))]
        L.append(('T_HAND', h, (rot(0, 512, 0) if q > 0 else rot(-200, 512, 0))@np.diag([1, 1, 1]), 1))
    for q in (-1, 1): L.append(('T_LEG', (body*V(1, 0, 1))+V(q*250, max(-200, body[1]+430*bow-820), -20+(110 if q > 0 else 0)*bow), np.eye(3), 1.0))
    return L, hand, head, H
def play(s):
    eyek = keys([(0, (-260, 90, 40)), (1.4, (-190, 60, 60)), (2.4, (90, 60, 330)), (3.4, (120, 50, 420)), (4.5, (200, 60, 520)), (5.6, (-340, 70, 900)), (6.8, (-560, 200, 1100)), (7.6, (-420, 70, 420)), (8.6, (-430, 90, 330)), (9.6, (-330, 90, 260)), (10.5, (-460, 330, 260))], 14)
    seek = keys([(0, (0, 80, 0)), (1.6, (0, 90, 0)), (2.5, (0, 200, -900)), (3.6, (0, 330, -1500)), (4.8, (0, 420, -1500)), (6.0, (0, 1000, -1600)), (6.9, (0, 1080, -1500)), (7.7, (30, 520, -1100)), (8.8, (40, 400, -1100)), (9.8, (40, 400, -1100)), (10.5, (40, 560, -1000))], 14)
    Z = keys([(0, 260), (2.6, -330), (3.2, -470), (4.6, -480), (5, -470), (8, -440), (9.3, -470), (13, -480)], 10)
    for r in range(BARS*BAR):
        b = r/BAR; t = r*2; w = ease((b-10.0)/2.2); fl = max([np.exp(-(b-f)*9) for f in FLASH if 0 <= b-f < .5] or [0]); L, hand, head, H = giant_at(b, t); dark = max(1-ease(b/.5), ease((b-(BARS-.5))/.45)); ride = ease((b-10.0)/.5); hop = np.sin(min(1, max(0, (b-10.0)/.5))*np.pi)
        A = V(0, hill(0, -Z(b))+66, Z(b)); on = hand+V(0, 128, 0); top = head+H@V(-10, 262, 175)+V(0, 66, 0); k2 = ease((b-12.3)/.45); at = A*(1-ride)+on*ride+V(0, 130*hop, 0); at = at*(1-k2)+top*k2+V(0, 190*np.sin(np.clip((b-12.3)/.45, 0, 1)*np.pi), 0)
        k = ease((b-10.4)/1.3); eye, C = eyek(b)+V(0, 0, 0 if b > 2 else Z(b)*(1-ease(b-1))), seek(b)+V(0, 0, 0 if b > 2 else (Z(b))*(1-ease(b-1)))
        a2 = np.radians(-26+22*(b-11)); e2 = head+V(np.sin(a2)*1500, 120, np.cos(a2)*1500); eye, C = eye*(1-k)+e2*k, C*(1-k)+(head+V(30, 90, 120))*k; q = max(0, 1-abs(b-5.6)/1.1)*9+16*np.exp(-max(0, b-7.2)*7)*(b > 7.2); eye = eye+V(q*sin(t*70), q*sin(t*93+100), 0); eye[1] = max(eye[1], hill(eye[0], -eye[2])+34)
        mixc = lambda a, c: tuple(np.array(a)*(1-w)+np.array(c)*w+(np.array((226, 230, 255))-np.array(a))*fl*.65*(1-w)); fogc = mixc((74, 88, 110), (206, 220, 232))
        s.row(eye, C, SUN+norm(eye-C)*(.5*(1-w)+.2), mixc((140, 152, 180), (255, 240, 204)), mixc((92, 102, 124), (126, 122, 130)), fogc, (500+1100*w, 3300+2700*w), roll=.03*sin(t*1.3), veil=max(255*dark, 0)); s.sky('CLEAR', c=mixc((84, 96, 118), (255, 255, 255)))
        s.put('VALLEY', (0, 0, 0))
        for x, z, i, kk in PEAKS: s.put(f'PEAK_{i}', (x, 0, -z), rot(0, x), kk)
        for x, z, kk in PINES:
            d = np.linalg.norm(V(x, 60, -z)-eye)
            if 170 < d < 3000+2000*w: s.put('PINE', (x, hill(x, z)-6, -z), rot(9*sin(t*4+x)*(1-w*.7), x), kk)
        for n, p, m, kk in L: s.put(n, p, m, kk)
        glowing = ease((b-3.0)/.35)*(1-w)
        if glowing > 0:
            for q in (-1, 1): s.spot('*glow', head+H@V(q*112, 24, 300), 330, None, (255, 226, 130), 130*glowing)
        if w > .1: s.blend('RAINBOW', (300, -500, -4300), a=230*w, near=-1500)
        scared = ease((b-3.1)/.2)*(1-ease((b-9.1)/.4)); f = norm(eye-at)*V(1, 0, 1) if b > 10.3 else V(0, 0, -1)+V(.9*sin(t*2)*(b < 2.6), 0, 0) if b < 2.9 or 3.3 < b < 5 or b > 6.6 else norm(eye-at)*V(1, 0, 1)
        walk = b < 2.7; fg.axolotl(s, at+V(0, 7*abs(sin(t*9)) if walk else 0, 0), fg.facing(f)@rot(0, 9*sin(t*66)*scared, 26*sin(t*6)*(b > 10.6)), t*(1.2+.9*scared), 0, 1, .5*(b > 10.6), 1.2 if walk or b > 10.4 else .3+.7*scared)
        if b < 4.9:          # a leaf against the rain, until it flies away
            q = max(0, b-4.45); s.put('LEAF', at+V(16+900*q, 92+500*q, -500*q*q), rot(520+q*900, 256+q*700, 14*sin(t*5)), .95)
        if 8.7 < b: s.put('TOY', hand+V(0, 116+(150*abs(sin(t*6)) if b > 9 else 0), 30) if b < 10.5 else hand*(1-k)+V(0, 116, 30)*(1-k)+k*(head+V(-600, -60+260*abs(sin(t*5)), 260)), rot(t*3, t*4), 1)
        if w < 1:
            g = np.stack([s.R[0]*V(1, 0, 1), V(0, 1, 0), s.R[2]*V(1, 0, 1)], 1); g[:, 0] = norm(g[:, 0]); g[:, 2] = norm(g[:, 2])
            for i in range(2): s.blend('RAIN', eye-s.R[2]*(330+330*i)+V(0, -560+(700-(t*26+i*350) % 700), 0)*V(1, 1, 1), g, 1, 0, WHITE, 215*(1-w)); s.blend('RAIN', eye-s.R[2]*(330+330*i)+V(0, -560-(t*26+i*350) % 700, 0), g, 1, 0, WHITE, 215*(1-w))
        for i, f in enumerate(FLASH):
            if 0 <= b-f < .16: s.put(f'BOLT_{i%2}', ((-1)**i*(700+200*(i % 3)), 0, -3000), rot(0, 0, i*8), 1)
        if 4.7 < b < 7.6:
            for i in range(12): q = (t/70+i/12) % 1; mist(s, V(np.cos(i*2.6)*620, 40+260*q, -2150+np.sin(i*2.6)*420), 300+300*q, 150*np.sin(q*np.pi)*ease((b-4.7)/.3)*(1-ease((b-7.2)/.4)), (196, 190, 190), i)
        for i in range(10): mist(s, V((i*760+t*.9) % 4600-2300, 60+30*(i % 3), -500-i*330), 760, 95*(1-w*.8), (200, 212, 226) if w > .5 else (150, 164, 188), i)
        for x, y, word in WORDS:
            if x <= b < y: s.say(word)
