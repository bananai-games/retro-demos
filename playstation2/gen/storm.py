"""The storm of bubbles: a raft on real waves, the kraken that rises, and thousands of bubbles that carry everybody up."""
from places import *; from cast import *; from stage import *; import cast as cast_, figures as fg, pictures as old
import os
import kit; from pack import GLASS, WET
BARS = 11; WORDS = [(.5, 2.0, 'A PLAYSTATION 2 OF 2000'), (2.4, 3.8, 'REAL WAVES'), (4.7, 6.4, 'THE KRAKEN'), (7.3, 8.7, 'THOUSANDS OF BUBBLES')]
# how high, which way and how close, how fast, from where, how sharp: the same numbers move the water in src/main.c
def wave(high, long, angle, phase, sharp): k = 2*np.pi/long; a = np.radians(angle); return (high, k*np.sin(a), k*np.cos(a), np.sqrt(980*k)*.72, phase, sharp)
WAVES = [wave(118, 2900, 10, 0, .85), wave(66, 1700, -24, 1.3, .9), wave(38, 980, 38, 4, .9), wave(20, 560, -50, 2.2, .85), wave(12, 330, 18, 5.1, .8), wave(7, 205, 64, .7, .7), wave(4.5, 130, -12, 3.3, .7)]
def lift(x, z, t, sea):
    """Where the water that was at x, z is now, and which way it looks."""
    o = V(x, 0, z); n = V(0, 1, 0)
    for h, kx, kz, w, p, q in WAVES: a = kx*x+kz*z-w*t+p; k = np.hypot(kx, kz); h = h*sea; o += V(-kx/k*q*h*np.sin(a), h*np.cos(a), -kz/k*q*h*np.sin(a)); n += V(kx, 0, kz)*h*np.sin(a)*(k < .009)
    return o, norm(n)
FIRST = ['SKY', 'DAWN', 'CLOUDS', '*bolt', 'SUN']; THROUGH = {'BUBBLE', 'GREAT', '*foam', '*glow', '*cloud', '*drop', 'BLOB'}; SOFT = {}
STORM = [(-90, (30, 44, 58)), (0, (92, 110, 124)), (5, (78, 94, 112)), (20, (48, 58, 78)), (50, (30, 36, 54)), (90, (20, 24, 40))]
DAWN = [(-90, (120, 90, 110)), (0, (236, 172, 132)), (6, (226, 146, 124)), (18, (170, 112, 150)), (40, (84, 84, 160)), (90, (40, 54, 120))]
SUN0, SUN1 = norm(V(.45, .62, -.35)), norm(V(-.42, .50, -.76)); SEEN = norm(V(-.30, .16, .92))
def pictures():
    P = {}; n = 128; f = old.noise; y, x = np.mgrid[:n, :n]/n
    for w in ('pink', 'blue', 'gold', 'plum'): P[w] = np.asarray(Image.open(f'../dreamcast/assets/skin-{w}.png').convert('RGB').resize((256, 256), Image.LANCZOS)).astype(float)
    for w in 'urchin crab puffer jelly hermit cuttle octopus star hunter boss kingcrab kraken moray arm eel'.split(): k = 256 if w in ('boss', 'kingcrab', 'kraken', 'moray') else 128; P[w] = P[w+'+'] = np.asarray(Image.open(f'../dreamcast/assets/skin-{w}.png').convert('RGB').resize((k, k), Image.LANCZOS)).astype(float)
    h = f(n, 5, 1.5)+.5*f(n, 6, 1.0); l = np.clip(190+58*h, 60, 255); P['water'] = np.dstack([l*.96, l, l]); r = np.random.default_rng(3); p = r.uniform(0, 1, (46, 2)); u, v = x+.03*f(n, 7, 1.7), y+.03*f(n, 8, 1.7); d = np.sort(np.stack([np.hypot((u-a+.5) % 1-.5, (v-b+.5) % 1-.5) for a, b in p]), 0); a = np.clip(1.15-(d[1]-d[0])*17, 0, 1)**.8*np.clip(.75+.5*f(n, 9, 1.4), .15, 1); P['foam'] = np.dstack([np.full((n, n), 255.)]*3+[255*a])
    y, x = np.mgrid[:64, :16]; P['streak'] = np.dstack([np.full((64, 16), 255.)]*3+[255*np.exp(-((x-7.5)/2.6)**2)*np.sin(np.pi*(y+.5)/64)])
    y, x = (np.mgrid[:64, :64]+.5)/32-1; r = np.hypot(x, y); t = 6.2832*(r*1.5+.35*x-.2*y); c = 178+74*np.stack([np.sin(t), np.sin(t+2.1), np.sin(t+4.2)], -1); spot = lambda a, b, w: np.exp(-(((x-a)/w)**2+((y-b)/w)**2)); s = np.clip(1.2*spot(-.42, -.46, .16)+.6*spot(.45, .5, .10)+.35*spot(-.2, -.62, .12), 0, 1); a = np.clip(.10+.80*r**5+s, 0, 1)*np.clip((1-r)*14, 0, 1); P['soap'] = np.dstack([c*(1-s[..., None])+255*s[..., None], 255*a])
    g = np.clip(1.1*spot(-.3, -.5, .22)+.45*np.clip(-y-.1, 0, 1)+.25*spot(.5, .3, .25), 0, 1); P['gloss'] = np.dstack([g*235, g*245, g*255])
    n = 256; a = np.clip(f(n, 21, 1.75)*.8+.42, 0, 1); l = np.clip(.62+.3*np.roll(f(n, 21, 1.75), 6, 0)-.35*a+.2*f(n, 22, 1.2), .1, 1); P['clouds'] = np.dstack([l*200, l*214, l*236, 255*a])
    im = Image.new('L', (128, 512)); d = ImageDraw.Draw(im); r = np.random.default_rng(12)
    def bolt(x, y, w, end, lean):
        while y < end: X, Y = x+r.normal(lean, 13), y+r.uniform(12, 30); d.line((x, y, X, Y), 255, w); r.random() < .16 and w > 2 and bolt(X, Y, w-2, Y+r.uniform(60, 150), r.choice([-9, 9])); x, y = min(120, max(8, X)), Y
    bolt(64, 0, 6, 505, 0); a = np.asarray(im.resize((64, 256), Image.BOX)).astype(float); b = np.asarray(im.filter(ImageFilter.GaussianBlur(9)).resize((64, 256), Image.BOX))*1.3; P['bolt'] = np.dstack([np.full((256, 64), 225.), np.full((256, 64), 235.), np.full((256, 64), 255.), np.clip(a+b, 0, 255)])
    P['planks'] = old.planks(); dot = old.dot; P['glow'] = dot(64, lambda r, a: np.clip(1-r, 0, 1)**2.4); P['drop'] = dot(32, lambda r, a: (.85-r)*3); P['foamy'] = dot(64, lambda r, a: np.clip(1-r, 0, 1)**1.1*(.72+.28*old.noise(64, 5, 1.2))); P['cloth'] = np.asarray(Image.new('RGB', (64, 64), (250, 240, 225))).astype(float)
    y, x = np.mgrid[:64, :64]/64; e = np.where(((y*4) % 1 < .5)[..., None], (250, 238, 224), (228, 78, 72)); P['sail'] = e*(1+.05*old.noise(64, 51, 1.2))[..., None]; P['sail'] = P['sail'].clip(0, 255); return P
from PIL import ImageDraw, ImageFilter
def raft():
    m = Mesh(); W = Way(LIT | WET, 'planks'); r = np.random.default_rng(4)
    for i in range(9): x = -200+i*50; box(m, (x-23, -8, -210-r.uniform(0, 26)), (x+23, 6, 210+r.uniform(0, 26)), W, (255, 236, 205), 1/110)
    for z in (-150, 0, 150): box(m, (-232, -24, z-16), (232, -8, z+16), W, (190, 160, 130), 1/110)
    B = Way(LIT | WET, 'planks')
    for x in (-170, 170):
        for z in (-130, 130): m.add(lathe([(.5, -62), (30, -62), (42, -30), (46, 0), (42, 30), (30, 62), (.5, 62)], 12, B, (236, 150, 90), (3, 1/90)), V(x, -46, z), rot(256))
    m.add(lathe([(13, 0), (10, 330), (.5, 338)], 8, B, (220, 190, 150), (1, 1/90)), V(0, 0, 34)); m.add(lathe([(6, -170), (8, 0), (6, 170)], 6, B, (220, 190, 150), (1, 1/90)), V(0, 306, 26), rot(0, 0, 256)); return m
def sail_(k):
    m = Mesh(); U, T = np.linspace(-1, 1, 11), np.linspace(0, 1, 9); m.grid([[V(u*160*(1-.12*t), 300-t*215, 22-np.sin(np.pi*min(1, t*1.05))*(62+k*22)*(1-u*u*.6)-k*10*np.sin(u*5+t*4)) for u in U] for t in T[::-1]], [[(255, 255, 255)]*11]*9, [[((u+1)/2, t) for u in U] for t in T[::-1]], Way(LIT, 'sail')); return m
def soft_arm(S, n, wide=1.25, kind='o'):
    """The kraken's arm as src/main.c bends it."""
    m = model(f'assets/models/{kind}-arm.obj', Way(LIT | WET, 'arm')); v = np.array(m.v); N = np.array(m.n); top, low = v[:, 1].max(), v[:, 1].min(); s = (top-v[:, 1])/(top-low); S[n] = m; SOFT[n] = [(s[i], v[i, 0]*wide, v[i, 2]*wide, N[i, 0], -N[i, 1], N[i, 2]) for i in range(len(v))]; m.v = [V(p[0]*wide, (1-q)*0+q*330, p[2]*wide) for p, q in zip(m.v, s)]
def front(N, H):
    """The half of a ball that looks at us: bubbles are always turned this way."""
    m = lathe([(max(.02, np.sin(a)), np.cos(a)) for a in np.linspace(np.pi/2, 0, H+1)], N, Way(GLASS)); m.v = [V(p[0], -p[2], p[1]) for p in m.v]; m.n = [norm(p) for p in m.v]; return m
def shiny(m): m.f = [(a, b, c, h._replace(kind=h.kind | WET)) for a, b, c, h in m.f]
ENEMIES = 'crab urchin puffer jelly hermit cuttle octopus star hunter'.split()
def solids(S):
    os.chdir('../dreamcast')
    for w in ('pink', 'blue', 'gold', 'plum'): fg.friend(S, w)
    cast(S, {}, *ENEMIES, 'kingcrab', 'boss', 'moray', 'kraken', near=('boss', 'moray', 'kraken')); eel(S, 230); letters(S); soft_arm(S, 'ARM'); soft_arm(S, 'ARM.', kind='lite'); os.chdir('../playstation2')
    for n in list(S):
        if n.strip('~') in ('boss', 'moray', 'kraken', 'kingcrab', 'EEL', 'crab', 'cuttle', 'octopus') or n.split('_')[0] in ('pink', 'blue', 'gold', 'plum') and '.' not in n: shiny(S[n])
    S['RAFT'] = raft(); S['SAIL'], S['SAIL~'] = sail_(0), sail_(1); S['SKY'] = dome(STORM, SUN0, (150, 166, 190), .5, 5); S['DAWN'] = dome(DAWN, SEEN, (255, 226, 160), .8, 24); S['BUBBLE'] = front(20, 7); S['GREAT'] = front(30, 10); S['GREAT'].v = [p*100 for p in S['GREAT'].v]
    m = Mesh(); X = np.linspace(-1, 1, 13); m.grid([[V(x*15000, 2600-2100*(x*x+z*z), -z*15000) for x in X] for z in X], [[(255, 255, 255, 235*np.clip(1.25-np.hypot(x, z), 0, 1)) for x in X] for z in X], [[(x*3.4, z*3.4) for x in X] for z in X], Way(BLEND | ALPHA | NOFOG | MOVES, 'clouds')); S['CLOUDS'] = m
    for n, p, k in (('*bolt', 'bolt', ADD | NOFOG), ('SUN', 'glow', ADD | NOFOG), ('*glow', 'glow', ADD | NOFOG), ('*foam', 'foamy', 0), ('*drop', 'drop', 0), ('BLOB', 'drop', 0)): S[n] = square(p, k)
    S['BLOB'].v = [V(p[0], 0, -p[1]) for p in S['BLOB'].v]
mix = lambda a, b, k: tuple(np.asarray(a, float)*(1-k)+np.asarray(b, float)*k)
BOLTS = [(.9, 700, -9000), (2.05, -4200, -8600), (3.7, 3600, -8800), (4.25, -900, -9000), (4.5, 1500, -8800), (5.9, -3600, -8800), (6.75, 2400, -9000)]
def play(s, first=0, last=1 << 30):
    look = fg.facing; ang = keys([(-.5, 318), (0, 322), (1, 340), (2, 384), (2.8, 408), (3.6, 392), (4.2, 362), (4.7, 354), (5.5, 368), (6.6, 354), (7.6, 350), (8.6, 354), (9.4, 360), (10, 364), (11.5, 366)], 13); dist = keys([(0, 1500), (.8, 1020), (1.8, 700), (3, 760), (4, 820), (4.8, 980), (6, 900), (7, 980), (8.2, 1150), (9.4, 1050), (10.2, 900), (11.5, 860)], 13); up = keys([(0, 330), (1, 250), (2, 200), (3, 260), (4.2, 230), (5, 130), (6, 170), (7, 240), (8.2, 210), (9.4, 130), (11.5, 120)], 13); aim = keys([(0, 60), (2, 90), (4, 120), (4.8, 330), (6, 330), (7, 380), (8.2, 440), (9.4, 365), (10.2, 330), (11.5, 330)], 13)
    sea = keys([(0, 1), (6.5, 1.1), (7.6, .9), (8.8, .38), (9.8, .2), (12, .17)], 13); calm = lambda b: ease((b-7.7)/1.6); seat = None; r = np.random.default_rng(6); far = lambda p: np.linalg.norm(p-s.eye)
    SEATS = [('pink', V(8, 66, -120), 180, 1), ('blue', V(-96, 66, -96), 200, .94), ('gold', V(100, 66, -92), 165, .94), ('plum', V(-178, 66, -40), 215, .94)]
    for t in range(BARS*BAR):
        b, w, k = t/BAR, t/60, calm(t/BAR); h = sea(b); z0 = -95*w; Q = [lift(x, z0+z, w, h)[0] for x, z in ((0, 0), (-190, 0), (190, 0), (0, -200), (0, 200))]; C = sum(Q)/5; n = norm(np.cross(Q[4]-Q[3], Q[2]-Q[1])); n = norm(n+V(0, .25, 0)); f = norm(V(.12*np.sin(w*.7), 0, -1)); f = norm(f-n*(f@n)); X = np.cross(n, -f); Rr = np.stack([X, n, -f], 1); C = C+V(0, 34, 0)
        seat = C*V(1, 1, 1) if seat is None else seat*.94+C*.06
        if not first <= t < last: continue
        a = np.radians(ang(b)); eye = V(seat[0]+np.sin(a)*dist(b), max(0, seat[1])*.6+up(b), C[2]+np.cos(a-np.pi)*-dist(b)*-1); eye = V(seat[0]-np.sin(a)*dist(b), seat[1]*.6+up(b), C[2]-np.cos(a)*dist(b)); under = max(lift(eye[0]+x, eye[2]+z, w, h)[0][1] for x in (-60, 60) for z in (-60, 60)); eye[1] = max(eye[1], under+85); shake = sum(np.exp(-max(0, b-q)*9)*(b >= q) for q in (4.55, 5.9))*14
        see = V(seat[0], seat[1]*.6+aim(b), C[2])+V(np.sin(w*47), np.sin(w*39+1), 0)*shake; flash = sum((b >= q)*np.exp(-(b-q)*13)*(1 if (b-q) < .03 or (b-q) > .07 else .35) for q, *_ in BOLTS); sun = norm(SUN0*(1-k)+SUN1*k); warm = mix(mix((150, 168, 196), (225, 235, 255), min(1, flash)), (222, 186, 144), k); cold = mix(mix((92, 108, 134), (170, 185, 220), min(1, flash)*.7), (120, 114, 146), k); fog = mix(mix((92, 110, 124), (170, 184, 205), min(1, flash)*.6), (236, 172, 132), k)
        s.row(eye, see, sun, warm, cold, fog, (1500+1500*k, 11000), .6, roll=.05*np.sin(w*.9)*(1-k)+.012*np.sin(w*1.7), veil=stage_of(b, BARS, .5, .55), drift=w*.030)
        s.sky('SKY'); s.put('DAWN', s.eye, a=255*k); s.put('CLOUDS', s.eye*V(1, .6, 1), c=mix(mix((150, 158, 176), (255, 255, 255), min(1, flash)*.7), (255, 226, 216), k), a=255*(1-.80*k))
        for q, x, z in BOLTS:
            if q <= b < q+.20: s.put('*bolt', V(x+C[0], 1750, z+C[2]), s.R.T@np.diag([1, 4, 1])/4, 4*480/64*1., 1, (235, 240, 255), 255*np.exp(-(b-q)*11))
        if k > 0: at = s.eye+SEEN*15000; s.put('SUN', at, s.R.T, 60, 1, (255, 200, 130), 150*k); s.put('SUN', at, s.R.T, 17, 1, (255, 250, 230), 255*k)
        # the raft and who is on it
        s.put('RAFT', C, Rr); s.put('SAIL', C, Rr, 1, .5+.5*np.sin(w*5)); fear = (1-k)*ease((b-4.3)/.5); joy = k
        for i, (who_, p, yaw, size) in enumerate(SEATS):
            bob = 9*abs(np.sin(w*5+i))*(.35+joy*3.2); at = C+Rr@(p+V(0, bob, 0)); d = np.radians(yaw+14*np.sin(w*.9+i*2)); d2 = V(np.sin(d), 0, np.cos(d)); K = V(0, 0, 0)
            u = ease((b-4.2)/.6)*(1-joy)*(i in (1, 3)); d2 = norm(d2*(1-u)+norm(V(C[0]+(-900 if i == 1 else 900), 0, C[2]+1500)-at)*V(1, 0, 1)*u*1.2+norm((s.eye-at)*V(1, 0, 1))*joy*2)
            R = Rr@look(d2, roll=.10*np.sin(w*2.2+i)); wa = 90*np.sin(w*8+i*2); fg.axolotl(s, at, R, who_, size, t+i*13, legs=(30*np.sin(w*5+i)*(1-joy), -30*np.sin(w*5+i)*(1-joy)), arms=(140+40*np.sin(w*3+i)+joy*170+wa*joy, 120-40*np.sin(w*3+i)+joy*170-wa*joy) if not fear > .5 else (330+wa*.5, 330-wa*.5), out=(60+100*joy, 60+100*joy), flutter=1.6+fear, far_at=900); s.put('BLOB', C+Rr@(p*V(1, 0, 1)+V(0, 8, 0)), Rr, .66*size, 1, (20, 18, 30), 120)
        for i in range(10): q = (w*1.5+i*.1) % 1; side = -1 if i & 1 else 1; p = C+Rr@V(side*(150+q*150), 0, -230+(i % 5)*40+q*330); l = lift(p[0], p[2], w, h)[0]; s.spot('*foam', V(p[0], l[1]+20+50*np.sin(q*3.1), p[2]), 44+90*q, None, mix((214, 226, 236), (255, 236, 226), k), 190*(1-q)*min(1, h*1.6), turn=i+q)
        # the enemies, each in its bubble
        for i, who_ in enumerate(ENEMIES):
            on = ease((b-1.0-i*.10)/.7); lifted = ease((b-7.0-i*.05)/2.4); a = i*2*np.pi/9+w*(.16+.02*(i % 3))+.4; rad = 370+75*(i % 3)+(1-on)*1700; p = V(C[0]+np.sin(a)*rad, 210+60*(i % 4)+46*np.sin(w*1.3+i*1.9)+(1-on)*700, C[2]+np.cos(a)*rad)
            side = -1 if i < 4 else 1; j = i if i < 4 else i-4
            aside = ease((b-3.9-j*.04)/.6); by = V(C[0]+side*(470+170*(j % 3)), 170+(j >> 1)*210+30*np.sin(w*1.3+i*1.9), C[2]+150+120*j); p = p*(1-aside)+by*aside
            hi = V(C[0]+side*(430+j*235), 760+40*(j % 2)+26*np.sin(w*1.4+i), C[2]+1150) if i < 8 else V(C[0]-500, 150+20*np.sin(w*1.4), C[2]+420); p = p*(1-lifted)+hi*lifted; l = lift(p[0], p[2], w, h)[0][1]; p[1] = max(p[1], l+130)
            if on <= .02: continue
            d = p-s.eye; q = np.linalg.norm(d); p = s.eye+d/q*max(q, 520)
            R = look(norm(s.eye*.8+C*.2-p), roll=.5*np.sin(w*.8+i))@rot(30*np.sin(w*1.1+i*2), 60*np.sin(w*.7+i)*(1-lifted), 0); who(s, who_, p, R, 1.05, swing(w*7+i), 1100); u = 1+.035*np.sin(w*5+i); s.put('BUBBLE', p, s.R.T@np.diag([u, 1/u, 1]), 104, 1)
        # the moray and the anglerfish leap
        for name, t0, long, A, B, high, size in (('moray', 1.75, 1.15, V(-1500, 0, 900), V(1400, 0, 600), 900, 3.0), ('boss', 3.0, 1.1, V(1500, 0, 700), V(-1300, 0, 900), 860, 2.6), ('moray', 3.35, 1.1, V(-1500, 0, 1300), V(1300, 0, 1500), 1000, 3.0)):
            u = (b-t0)/long
            if -.1 < u < 1.3:
                way = lambda u: C*V(1, 0, 1)+A+(B-A)*u+V(0, high*4*u*(1-u)-160, 0); p = way(u); d = norm(way(u+.02)-way(u-.02)); R = look(d, roll=.35*np.sin(w*5)); who(s, name, p, R, size, swing(w*9), 9000)
                if name == 'moray': s.put('EEL', p-R@V(0, 6, 34)*size, R, size, swing(w*6))
            for e in (0.05, .95):
                v = (u-e)*2.4
                if 0 < v < 1:
                    q = C*V(1, 0, 1)+A+(B-A)*e
                    for j in range(14): g = j*2.4; o = V(np.cos(g)*(90+j*8)*v*2.2, (260+j*36)*v*(1.25-v*1.3)*1.7, np.sin(g)*(90+j*8)*v*2.2); s.spot('*foam', q+o+V(0, 30, 0), 60+90*v+j*3, None, (222, 232, 240), 220*(1-v), turn=g)
        # the kraken, and the great bubble that takes it away
        if b > 4.15:
            rise = ease((b-4.3)/.9); go_ = ease((b-7.75)/1.7); K = V(C[0]+60*np.sin(w*.4)*(1-go_), -1050+1400*rise+34*np.sin(w*2)*rise, C[2]+1450+450*go_); K = K+V(0, 1, 0)*go_*420; shrink = 1-.50*go_; size = 8*shrink; face = norm(s.eye*V(1, 0, 1)+V(0, K[1]-80, 0)-K); R = look(face, roll=.06*np.sin(w*1.7))@rot(24*np.sin(w*1.4), 34*np.sin(w*.9), 0); who(s, 'kraken', K+V(0, 120*shrink, 0), R, size, swing(w*3), 20000)
            for i in range(8):
                f = -1 if i & 1 else 1; j = i >> 1; g = np.radians(28+j*36)*f; dirn = R[:, 0]*np.sin(g)+R[:, 2]*np.cos(g); dirn = norm(dirn*V(1, 0, 1)); foot = 560+70*j; low = (-900*(1-rise)*(1+.15*j)); p = K*V(1, 0, 1)+dirn*foot*shrink+V(0, low-60, 0); p = p*(1-go_)+(K+dirn*230*shrink+V(0, -150*shrink, 0))*go_; T = np.stack([dirn, V(0, 1, 0), np.cross(dirn, V(0, 1, 0))], 1); reach = (3.0-.22*j)*(1-.68*go_)
                s.put('ARM.' if go_ > .55 else 'ARM', p, T, reach, .75+.25*np.sin(w*.8+i), flags=2, bend=(.62+.42*np.sin(w*1.05+i*1.3)*(1-.6*go_)+.45*go_, w*2.5+i*1.7))
                if go_ < .3:
                    q = (w*.9+i*.37) % 1; l = lift(p[0], p[2], w, h)[0]; s.spot('*foam', V(l[0], l[1]+30, l[2]), 190+230*q, 90+60*q, (214, 226, 236), 200*(1-q)*rise*(1-go_*3))
            ball = ease((b-7.55)/.7)
            if ball > .02: u = 1+.05*np.sin(w*4.2)*(1.4-go_); s.put('GREAT', K+V(0, 60*shrink, 0), s.R.T@np.diag([u, 1/u, 1])/1.2, ball*7.8*(shrink*1.0+.12)*1.2, 1)
        # those who are too big for a small one
        for j, (name, x, y, z, size, rad, when) in enumerate((('moray', -1010, 500, 1450, 3.7, 2.4, 8.0), ('boss', 1010, 510, 1450, 2.0, 2.3, 8.15), ('kingcrab', 470, 130, 380, 1.0, 1.32, 7.9))):
            u = ease((b-when)/1.3)
            if u > .01:
                p = V(C[0]+x, -300+(y+300)*u+24*np.sin(w*1.2+j*2), C[2]+z); R = look(norm(s.eye-p), roll=.25*np.sin(w+j))@rot(0, 120*(name == 'moray'), 0); who(s, name, p, R, size, swing(w*5+j), 900); v = 1+.03*np.sin(w*4+j)
                if name == 'moray': s.put('EEL', p-R@V(0, 6, 34)*size, R@np.diag([1, 1, .42]), size, swing(w*4))
                s.put('GREAT', p, s.R.T@np.diag([v, 1/v, 1])/1.1, rad*1.1, 1)
        if b > 8.9:
            for i in range(7): u = ease((b-8.95-i*.07)/.5); at = V(C[0]-(i-3)*135-(-30 if i < 3 else 30), 770-(1-u)*500+18*np.sin(w*2.4+i*.8), C[2]+500); s.put(f'LETTER_{i}', at, look(norm(s.eye-at)*V(1, .4, 1)+V(0, 0, .001), roll=.08*np.sin(w*2+i)), 1.5*u+.01, 1, a=255)
        for x, y, q in WORDS:
            if x <= b < y: s.say(q)
        many = 3000*ease((b-6.7)/1.5)*(1-.55*ease((b-9.4)/1.2)); deep = mix((16, 62, 74), (26, 116, 146), k); s.moods.append((h, 1-.55*k, ease(b/.3)*(1-ease((b-7.6)/1.1)), many, C[0], -80, C[2]+1500-300*k, 1050+500*k, 2100, .34-.12*k+.2*min(1, flash), min(1, flash)*.55, k, *deep, *mix(mix((84, 102, 122), (190, 205, 230), min(1, flash)*.7), (156, 104, 108), k), 1-.72*k, 1., *norm(SUN0*(1-k)+SEEN*k)))
