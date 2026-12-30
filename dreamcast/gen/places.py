"""What the scenes after the first share: skies, sprites, the light that something stops, the giant of stone, small things."""
from stage import *; import figures as fg, town; from town import *
LETTERS = [(255, 70, 150), (255, 122, 60), (255, 206, 60), (50, 200, 226), (80, 220, 124), (255, 190, 60), (90, 150, 255)]
FLAT = [(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
def block(a, b): (x0, y0, z0), (x1, y1, z1) = a, b; return ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], FLAT)
def dome(sky, sun, glow=(255, 238, 190), much=.85, sharp=7, E=(-40, -8, -3, 0, 3, 7, 13, 21, 32, 46, 64, 90), N=28):
    m = Mesh(); P, C = [], []; at = [q for q, _ in sky]
    for e in E:
        p, c = [], []; base = np.array([np.interp(e, at, [w[i] for _, w in sky]) for i in range(3)]); f = np.radians(e)
        for j in range(N+1): a = j*2*np.pi/N; d = V(np.sin(a)*np.cos(f), np.sin(f), np.cos(a)*np.cos(f)); k = max(0, d@sun)**sharp*much; p.append(d*20000); c.append(base*(1-k)+np.array(glow)*k)
        P.append(p); C.append(c)
    m.grid(P, C, [[(0, 0)]*(N+1)]*len(E), Way(NOFOG)); return m
def square(n, how): m = Mesh(); m.quad([(-64, -64, 0), (64, -64, 0), (64, 64, 0), (-64, 64, 0)], Way(BLEND | ALPHA | CLAMP | how, n)); return m
def sprites(S):
    for n in ('glow', 'ball', 'spark'): S['*'+n] = square(n if n != 'spark' else 'glow', ADD | NOFOG)
    for n in ('cloud', 'drop', 'foam', 'ring'): S['*'+n] = square(n, 0)
    m = Mesh(); m.quad([(-64, 0, 64), (64, 0, 64), (64, 0, -64), (-64, 0, -64)], Way(BLEND | ALPHA | CLAMP, 'ring')); S['RIPPLE'] = m
def letters(S): 
    for i, (c, m) in enumerate(zip('AXONEON', LETTERS)): S[f'LETTER_{i}'] = model(f'assets/models/letter-{c}.obj', Way(LIT), m)
def gulls(S): S['GULL'], S['GULL~'] = gull(); S['GULL.'], S['GULL.~'] = gull(1)
def fly(s, at, R, size, k): s.put('GULL'+'.'*int(np.linalg.norm(at-s.eye) > 700), at, R, size, k)
def cross(p, d, lo, hi):
    with np.errstate(divide='ignore', invalid='ignore'): a, b = (lo-p)/d, (hi-p)/d
    return np.minimum(a, b).max(), np.maximum(a, b).min()
def sunny(p, boxes, sun):
    for lo, hi in boxes:
        a, b = cross(p, sun, lo, hi)
        if max(a, 1) < b: return 0.
    return 1.
def fall(p, boxes, sun, ground):
    """How far from p, away from the sun, something is met."""
    t = (p[1]-ground(p))/sun[1]
    for lo, hi in boxes:
        a, b = cross(p, -sun, lo, hi)
        if 0 < a < b: t = min(t, a)
    return t
def stage_of(b, bars, first=.4, last=.42): return 255*max(1-ease(b/first), ease((b-(bars-last-.04))/last))
def bubble(N, H, how, c=(255, 255, 255)): e = np.linspace(-np.pi/2, np.pi/2, H+1); return lathe([(max(.02, np.cos(a)), np.sin(a)) for a in e], N, how, c)
def heap(r, h, c, how=Way(SHADED, 'fruit', 'fruit^')): return lathe([(r, 0), (r*.86, h*.5), (r*.5, h*.88), (.5, h)], 9, how, c, (max(1, round(r/22)), 1/60))
def giant(S):
    """An axolotl of old stone: the same solids, cut in rock; its light is worked out by the demo, so that the reliefs live."""
    how = Way(CARVED | SHADED, 'rock', 'rock^')
    def rock(m, k=1/46):
        o = Mesh(); N = np.array(m.n); have = {}
        for a, b, c, _ in m.f:
            n = N[[a, b, c]].sum(0); ax = int(np.argmax(np.abs(n))); I = []
            for i in (a, b, c):
                if (i, ax) not in have: p = m.v[i]; have[i, ax] = o.point(p, (255, 255, 255), ((p[2], -p[1]) if ax == 0 else (p[0], p[2]) if ax == 1 else (p[0], -p[1]))*np.array(k), N[i])
                I.append(have[i, ax])
            o.face(*I, how)
        return o
    for n, p in dict(BODY='', GILL='-gill', ARM='-arm', LEG='-leg', TAIL='-tail').items(): S[f'stone_{n}'] = rock(model(f'assets/models/{"o" if n == "BODY" else "lite"}-pink{p}.obj', Way(LIT))); S[f'stone_{n}.'] = rock(model(f'assets/models/lite-pink{p}.obj', Way(LIT)))
    for n in ('GILL', 'ARM'): S[f'stone_{n}_L'], S[f'stone_{n}_L.'] = fg.turned(S[f'stone_{n}']), fg.turned(S[f'stone_{n}.'])
    v = np.array(model('assets/models/o-pink.obj', Way(LIT)).v[:506]); giant.mid, giant.r = (v.min(0)+v.max(0))/2, (v.max(0)-v.min(0))/2; S['EYE'] = bubble(10, 5, Way(LIT | NOFOG)); 
    m = Mesh(); A = np.linspace(-.9, .9, 9); m.grid([[V(np.sin(a)*.30, -.22-np.cos(a)*.16-w, 1.02-.10*abs(a)) for a in A] for w in (.05, 0)], [[(38, 30, 34)]*9]*2, [[(0, 0)]*9]*2, Way(TWOSIDED)); S['SMILE'] = m
def giant_at(s, at, R, size, t, look=(0, 0), awake=1., glow=(120, 255, 220), smile=0., far=6000, **kw):
    """awake: how open its eyes are; at: its middle, as for the others."""
    fg.axolotl(s, at, R, 'stone', size, t, far_at=far, **kw); at = V(*at); m, r = giant.mid, giant.r
    for f in (-1, 1):
        d = norm(V(f*.50, .10, .86)); p = m+d*r*.97; w = at+R@p*size; e = np.stack([norm(np.cross(R[:, 1], R@d)), R[:, 1], norm(R@d)], 1)
        if awake > .03: s.put('EYE', w, e@np.diag([1, max(.06, awake), .35]), size*12.5, 1, (22, 26, 34)); q = w+R@(d*4+V(look[0]*4, look[1]*4, 0))*size; s.put('EYE', q, e@np.diag([1, max(.06, awake), .35]), size*8, 1, glow); s.spot('*spark', q+norm(s.eye-q)*size*8, size*34*awake, None, glow, 150*awake)
    if smile > .02: s.put('SMILE', at+R@m*size, R@np.diag([smile, 1, 1.02])@np.diag([r[0], r[1], r[2]])/20, size*20, 1)
class Eye:
    """Turns round what it looks at: ang 0 is before who goes towards -z, 180 behind."""
    def __init__(s, ang, dist, up, soft=11): s.a, s.d, s.u = (keys(k, soft) for k in (ang, dist, up))
    def __call__(s, b, C): a = np.radians(s.a(b)); return C+V(np.sin(a)*s.d(b), s.u(b), -np.cos(a)*s.d(b))
