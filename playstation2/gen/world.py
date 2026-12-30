"""What the scenes share: pictures, waves, the cast and how it moves."""
import sys; sys.path[:0] = ["gen", "../dreamcast/gen"]
from places import *; from cast import *; from stage import *; import cast as cast_, figures as fg, pictures as old
import os
import kit; from pack import GLASS, WET
# how high, which way and how close, how fast, from where, how sharp: the same numbers move the water in src/main.c
def wave(high, long, angle, phase, sharp): k = 2*np.pi/long; a = np.radians(angle); return (high, k*np.sin(a), k*np.cos(a), np.sqrt(980*k)*.72, phase, sharp)
def lift(x, z, t, sea, W):
    """Where the water that was at x, z is now, and which way it looks."""
    o = V(x, 0, z); n = V(0, 1, 0)
    for h, kx, kz, w, p, q in W: a = kx*x+kz*z-w*t+p; k = np.hypot(kx, kz); h = h*sea; o += V(-kx/k*q*h*np.sin(a), h*np.cos(a), -kz/k*q*h*np.sin(a)); n += V(kx, 0, kz)*h*np.sin(a)*(k < .009)
    return o, norm(n)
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
mix = lambda a, b, k: tuple(np.asarray(a, float)*(1-k)+np.asarray(b, float)*k)
SOFT = {}; HEAT = 16384; STONE = Way(LIT, 'rock'); FRIENDS = ('pink', 'blue', 'gold', 'plum'); LURE = V(0, 84, 86)
# the pictures that water and what flies are made of: they come first, so that their numbers are known
FIXED = 'soap gloss streak water foam glow fluff puffs lava crust petal sandy'.split(); LOOK = {n: i for i, n in enumerate(FIXED)}; LIGHT = 1000
FIRST = {n: i for i, n in enumerate('SKY NIGHT FIRE PINK DAWN STARS MOON MOON. CLOUDS *bolt SUN SUN. FAR'.split())}; THROUGH = {'PRISM', 'BUBBLE', 'GREAT', '*soap', '*foam', '*glow', '*puff', '*drop', 'BLOB', 'HEAT', '*shaft', '*ring', '*petal'}
def more(P):
    """The pictures of the scenes after the first."""
    f = old.noise; small = lambda a, k: a.reshape(a.shape[0]//k, k, a.shape[1]//k, k, -1).mean((1, 3)); n = 128
    h = f(n, 31, 1.8); l = np.clip(214+34*h, 120, 255); P['fluff'] = np.dstack([l, l, np.clip(l*1.03, 0, 255)]); a = np.clip(f(n, 32, 1.7)*.9+.35, 0, 1); l = np.clip(232+30*f(n, 33, 1.5), 150, 255); P['puffs'] = np.dstack([l, l, l, 255*a])
    y, x = np.mgrid[:n, :n]/n; r = np.random.default_rng(34); p = r.uniform(0, 1, (22, 2)); u, v = x+.05*f(n, 35, 1.7), y+.05*f(n, 36, 1.7); d = np.sort(np.stack([np.hypot((u-a+.5) % 1-.5, (v-b+.5) % 1-.5) for a, b in p]), 0); e = d[1]-d[0]; q = f(n, 37, 1.4)
    l = np.clip(.74+.30*q, .3, 1); P['lava'] = np.dstack([255*np.ones((n, n)), 255*l**1.5, 190*l**4]); a = np.clip(e*11-.55+.25*q, 0, 1); l = np.clip(120+60*q+60*np.clip(.4-e*3, 0, 1), 40, 255); P['crust'] = np.dstack([l, l*.86, l*.84, 255*a])
    y, x = (np.mgrid[:32, :32]+.5)/16-1; b = (x*.8+y*.6); c = (y*.8-x*.6); a = np.clip((1-(b/.92)**2-(c/(.52*(1.15-b*.4)))**2)*6, 0, 1); P['petal'] = np.dstack([np.full((32, 32), 255.), 226-40*b, 236-24*b, 255*a]); P['sandy'] = small(old.sand(256)[0], 2)
    P['rock'] = small(old.rock(256)[0]*np.array([.9, .92, 1.]), 2); g = f(n, 38, 1.5); k = np.clip(1-np.abs(f(n, 39, 1.8))*7, 0, 1); l = np.clip(150+60*g+26*f(n, 40, .8), 50, 255)*(1-.45*k); P['basalt'] = np.dstack([l, l*.93, l*.92]); P['cloudy'] = small(old.sky_cloud(256), 2); P['ring'] = old.dot(64, lambda r, a: np.exp(-((r-.82)/.07)**2)); P['shaft'] = old.shaft()
    y, x = np.mgrid[:64, :32]/64; P['blade'] = np.dstack([30+120*(1-y)**1.3, 66+112*(1-y), 28+34*(1-y)]); y, x = np.mgrid[:64, :64]/32-1; r = np.hypot(x, y); l = np.clip(236+26*f(64, 41, 1.6)-50*(f(64, 42, 1.9) > .5), 120, 255); P['moon'] = np.dstack([l, l, l*.98, 255*np.clip((.93-r)*18, 0, 1)]); g = f(n, 43, 1.3); P['grass'] = np.dstack([44+18*g, 84+24*g, 38+10*g]).clip(0, 255); y, x = np.mgrid[:64, :64]/64; P['ice'] = np.dstack([np.clip(205+40*np.sin(9*(x+y*.6))+30*f(64, 44, 1.2), 90, 255)]*3); P['silver'] = np.dstack([np.clip(96+110*np.sin(3.1416*np.clip(1-y, 0, 1)**1.5)+18*f(64, 45, .8), 0, 255)]*3)*(.94, .98, 1.04); P['silver'] = P['silver'].clip(0, 255); return P
def tiny(m, pose, most):
    """The same figure with about so many triangles: near corners become one."""
    P, Q, T = np.array(m.v), np.array(pose.v), np.array(m.t); lo, hi = 4., 90.
    for _ in range(12):
        c = (lo+hi)/2; k = np.floor(P/c+.5).astype(int); ids = {}; at = [ids.setdefault(tuple(q), len(ids)) for q in k]; F = {tuple(sorted(t)) for t in (tuple(at[i] for i in f[:3]) for f in m.f) if len(set(t)) == 3}
        if len(F) > most: lo = c
        else: hi = c
    at = np.array(at); n = len(ids); w = np.bincount(at, minlength=n)[:, None]; mean = lambda A: np.stack([np.bincount(at, A[:, i], n) for i in range(3)], 1)/w; A, B = mean(P), mean(Q); o, p = Mesh(), Mesh(); have, seen = {}, set(); how = m.f[0][3]
    for a, b, c_, _ in m.f:
        t = (at[a], at[b], at[c_])
        if len(set(t)) < 3 or tuple(sorted(t)) in seen: continue
        seen.add(tuple(sorted(t))); I = []
        for i in (a, b, c_):
            q = (at[i], *np.floor(T[i]*5).astype(int))
            if q not in have: have[q] = o.point(A[at[i]]*1.04, (255, 255, 255), m.t[i]); p.point(B[at[i]]*1.04, (255, 255, 255), m.t[i])
            I.append(have[q])
        o.face(*I, how); p.face(*I, how)
    return o, p
def everybody(S):
    """The cast; a name with '.' is the plainer one for who is far, with ':' the smallest, for crowds."""
    os.chdir('../dreamcast')
    for w in FRIENDS: fg.friend(S, w)
    cast(S, {}, *ENEMIES, 'kingcrab', 'boss', 'moray', 'kraken', near=('boss', 'moray', 'kraken')); eel(S, 230); letters(S); soft_arm(S, 'ARM'); soft_arm(S, 'ARM.', kind='lite')
    for n in ENEMIES: S[n+':'], S[n+':~'] = tiny(S[n+'.'], S[n+'.~'], 100)
    os.chdir('../playstation2')
    for n in list(S):
        if n.strip('~') in ('boss', 'moray', 'kraken', 'kingcrab', 'EEL', 'crab', 'cuttle', 'octopus') or n.split('_')[0] in FRIENDS and n.endswith(('BODY', 'TAIL')): shiny(S[n])
    S['BUBBLE'] = front(20, 7); S['GREAT'] = front(30, 10); S['GREAT'].v = [p*100 for p in S['GREAT'].v]
    for n, p, k in (('*bolt', 'bolt', ADD | NOFOG), ('SUN', 'glow', ADD | NOFOG), ('SUN.', 'glow', ADD | NOFOG), ('MOON', 'moon', NOFOG), ('MOON.', 'glow', ADD | NOFOG), ('*glow', 'glow', ADD | NOFOG), ('*foam', 'foamy', 0), ('*puff', 'cloudy', 0), ('*drop', 'drop', 0), ('*soap', 'soap', 0), ('*ring', 'ring', 0), ('*petal', 'petal', 0), ('*shaft', 'shaft', ADD | NOFOG), ('BLOB', 'drop', 0)): S[n] = square(p, k)
    S['BLOB'].v = [V(p[0], 0, -p[1]) for p in S['BLOB'].v]
    m = Mesh(); U = np.linspace(-1, 1, 13); r = np.random.default_rng(2); K = Way(GLASS | HEAT); top = lambda x, y: np.clip(1-np.hypot(x, y)**2, 0, 1)
    I = [[m.point((x*100, y*100, 0), n=norm(V(.5*top(x, y)*np.sin(y*9+x*3), .42*top(x, y)*np.sin(y*7-x*4+1), 1))) for x in U] for y in U]
    for a, b in zip(I, I[1:]):
        for j in range(12): m.four(a[j], a[j+1], b[j+1], b[j], K)
    S['HEAT'] = m
bright = lambda sky: [(e, tuple(2*q for q in c)) for e, c in sky]          # what has no picture is painted at half its light
def stars(S, n=260, low=.05):
    m = Mesh(); r = np.random.default_rng(7); how = Way(BLEND | ADD | ALPHA | CLAMP | NOFOG, 'glow')
    for i in range(n):
        d = norm(V(r.normal(), abs(r.normal())*.7+low, r.normal())); u = norm(np.cross((0, 1, 0), d)); v = np.cross(d, u); w = r.choice((34, 46, 80), p=(.6, .32, .08)); p = d*17000; m.quad([p-u*w-v*w, p+u*w-v*w, p+u*w+v*w, p-u*w+v*w], how, (*mix((190, 206, 255), (255, 240, 220), r.random()), r.uniform(120, 255)))
    S['STARS'] = m
MOOD = 't sea foam cover first waves level tile over_ under'.split()
class Mood(dict):
    """What src/main.c calls Mood; a: what rises round a place, b: what blows past the eye."""
    def packed(s):
        g = lambda d, *k: [d.get(n, z) for n, z in k]; a, b = s.get('a', {}), s.get('b', {})
        o = g(s, ('t', 0), ('sea', 1), ('foam', 0), ('cover', 0), ('first', 0), ('waves', 0), ('level', 0), ('tile', 1), ('over_', LOOK['foam']), ('under', LOOK['water']))+[*s.get('deep', (0, 0, 0)), *s.get('sky', (0, 0, 0)), s.get('glint', 1), *s.get('sun', (0, 1, 0)), 0]
        o += [a.get('many', 0), *a.get('at', (0, 0, 0)), *g(a, ('wide', 1), ('tall', 1), ('speed', .1), ('grow', 1), ('look', 0)), *a.get('c', (122, 122, 128, 120))]+[b.get('many', 0), *b.get('v', (0, 0, 0)), *g(b, ('box', 1500), ('high', 1300), ('w', 1), ('h', 1), ('look', 0)), *b.get('c', (128, 128, 128, 128)), b.get('sway', 0)]+g(s, ('bloom', .2), ('flash', 0), ('spare', 0)); assert len(o) == 51; return struct.pack('<51f', *map(float, o))
class Show(Scene):
    """As the Dreamcast's, but every picture has its row; what shows through goes last, the farthest first."""
    glass = 0           # above 0: the floor at height 0 is a mirror
    def __init__(s, names, words, first): super().__init__(names, {}, words); s.first, s.moods = first, []
    def put(s, name, at, m=np.eye(3), size=1., k=1., c=(255, 255, 255), a=255, flags=0, bend=(0, 0), first=None, last=0):
        i, r = s.names[name]; at = V(*at); last = last or name in THROUGH or a < 255
        if s.glass and not flags & 8 and name not in FIRST and first is None and at[1]-r*size < 900 and np.linalg.norm(at-s.eye)-r*size < 1500: s.put(name+'.'*(name+'.' in s.names and name not in ('SUN', 'MOON')), at*V(1, -1, 1), np.diag([1, -1, 1])@np.asarray(m), size, k, c, a, flags | 8, bend, .5 if last else None)
        if a < 1 or not s.seen(at, r*size): return
        key = (0, FIRST[name]) if name in FIRST else (1+first, -np.linalg.norm(at-s.eye)) if first is not None else (2, -np.linalg.norm(at-s.eye)) if last else (1, i)
        q = np.clip(np.round(np.asarray(m)*8192), -32768, 32767).astype(int).ravel(); s.items.append((key, struct.pack('<3fH2BI12h', *at, i, int(np.clip(round(k*255), 0, 255)), flags | 4*(key[0] == 2), argb(c, a), *q, int(np.clip(round(size*256), 1, 32767)), *(int(np.clip(b*1000, -32000, 32000)) for b in bend))))
    def shadow(s, *a): pass
    def blob(s, at, size=1., a=110, y=None): s.put('BLOB', V(at[0], (0 if y is None else y)+3, at[2]), np.eye(3), .66*size, 1, (16, 14, 26), a)
    def bubble(s, at, r, t=0, name='BUBBLE', k=1): u = 1+.035*np.sin(t*5); s.put(name, at, s.R.T@np.diag([u, 1/u, 1])/(1.1 if name == 'GREAT' else 1), r*(1.1/100 if name == 'GREAT' else 1), k)
    def mood(s, **k): s.moods.append(Mood({**k, 'first': s.first}).packed())
    def packed(s): return [h[0]+struct.pack('<2H', len(i), h[1])+h[2]+m+b''.join(b for _, b in sorted(i, key=lambda q: q[0])) for (h, i), m in zip(s.rows, s.moods)]
look = fg.facing; flat = lambda v: norm(V(v[0], 0, v[2])+V(0, 0, 1e-6))
def runs(s, name, at, d, w, i=0, size=1., fast=1., pitch=0, roll=0, up=1., far=900, blob=None):
    """A friend that runs along d; at: the ground under its feet."""
    q = w*11*fast+i*1.7; g = np.sin(q); h = abs(np.cos(q))*20*up; at = V(*at); fg.axolotl(s, at+V(0, 60*size+h, 0), look(d, roll=roll+.07*g)@rot(24+pitch, 20*g), name, size, w*60+i*13, legs=(150*g, -150*g), arms=(-130*g, 130*g), out=(40, 40), flutter=1.7, tail=70*np.sin(q+1), far_at=far); blob is None or s.blob(at, size, blob, at[1])
def cheers(s, name, at, d, w, i=0, size=1., joy=1., beat=None, far=900, blob=None):
    """One that jumps for joy; joy 0 is only breathing."""
    q = w*6+i if beat is None else beat; h = abs(np.sin(q))*46*joy; at = V(*at); wa = 80*np.sin(q*2+i); fg.axolotl(s, at+V(0, 60*size+h, 0), look(d, roll=.12*np.sin(q)*joy)@rot(0, 40*np.sin(q/2)*joy), name, size, w*60+i*17, legs=(36*np.sin(q)*joy, -36*np.sin(q)*joy), arms=(60+240*joy+wa*joy, 60+240*joy-wa*joy), out=(40+90*joy, 40+90*joy), flutter=1+joy*.6, far_at=far); blob is None or s.blob(at, size*(1-h/200), blob, at[1])
def scared(s, name, at, d, w, i=0, size=1., far=900, blob=None):
    g = np.sin(w*31+i*2)*3; at = V(*at); wa = 40*np.sin(w*17+i); fg.axolotl(s, at+V(g, 58*size, 0), look(d)@rot(-14), name, size, w*60+i*13, legs=(20, -20), arms=(330+wa, 330-wa), out=(60, 60), flutter=2.4, far_at=far); blob is None or s.blob(at, size, blob, at[1])
def floats(s, name, at, d, w, i=0, size=1., far=900):
    """In a bubble, or in the air: arms and legs swim."""
    q = w*2.4+i*1.9; fg.axolotl(s, at, look(d, roll=.35*np.sin(w*.8+i))@rot(40*np.sin(w*.7+i*2)), name, size, w*60+i*13, legs=(60*np.sin(q), -60*np.sin(q)), arms=(200+80*np.sin(q), 200-80*np.sin(q)), out=(80, 80), flutter=1.3, far_at=far)
def kraken(s, K, R, size, w, sit, wide=560, curl=.62, wild=.42, reach=3., shrink=1., far=0, rise=1.):
    """Its head at K, and round it eight arms that come out at height `sit`."""
    who(s, 'kraken', K+V(0, 15*size, 0), R, size, swing(w*3), 30000)
    for i in range(8):
        f = -1 if i & 1 else 1; j = i >> 1; g = np.radians(28+j*36)*f; d = flat(R[:, 0]*np.sin(g)+R[:, 2]*np.cos(g)); p = V(K[0], sit, K[2])+d*(wide+70*j)*shrink+V(0, -900*(1-rise)*(1+.15*j), 0); s.put('ARM.' if far else 'ARM', p, np.stack([d, V(0, 1, 0), np.cross(d, V(0, 1, 0))], 1), (reach-.22*j*reach/3)*shrink, .75+.25*np.sin(w*.8+i), flags=2, bend=(curl+wild*np.sin(w*1.05+i*1.3), w*2.5+i*1.7)); yield p
def ground(f, x0, x1, z0, z1, n, how, colour, tile=1/300):
    """A piece of land; f says how high it is, colour what it is like there."""
    X, Z = np.linspace(x0, x1, n+1), np.linspace(z1, z0, n+1); c = V((x0+x1)/2, 0, (z0+z1)/2); m = Mesh(); m.grid([[V(x, f(x, z), z)-c for x in X] for z in Z], [[colour(x, z) for x in X] for z in Z], [[(x*tile, z*tile) for x in X] for z in Z], how); e = 8; m.n = [norm(V(f(p[0]+c[0]-e, p[2]+c[2])-f(p[0]+c[0]+e, p[2]+c[2]), 2*e, f(p[0]+c[0], p[2]+c[2]-e)-f(p[0]+c[0], p[2]+c[2]+e))) for p in m.v]; return c, m
def rocky(m, seed, much=.16):
    """Pushed about, and with flat faces."""
    r = np.random.default_rng(seed); P = np.array(m.v); k = r.uniform(.6, 1.4, (6, 3))*np.array([1, 1.4, 1])*5/np.abs(P).max(); ph = r.uniform(0, 6.28, 6); d = sum(np.sin(P@q+f) for q, f in zip(k, ph))/2.4; o = Mesh(); N = np.array(m.shine().n); Q = P+N*d[:, None]*np.abs(P).max()*much; keep = {}
    for p, q in zip(P, Q): keep.setdefault(tuple(p.round(1)), q)
    Q = np.array([keep[tuple(p.round(1))] for p in P])
    for a, b, c, h in m.f:
        n = np.cross(Q[b]-Q[a], Q[c]-Q[a])
        if np.linalg.norm(n) > 1e-3: o.face(*(o.point(Q[i], m.c[i], m.t[i], norm(n)) for i in (a, b, c)), h)
    return o
