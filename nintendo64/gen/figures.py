"""Who flies in it: the axolotl, twelve solids that swing."""
from kit import *; import places
PINK = ('pink', np.asarray(Image.open('assets/skin-pink.png').convert('RGB'))); F = np.diag([1, -1, -1.])
LIMBS = [('BODY', (0, 0, 0), (0, 0, 0), 1), ('GILL', (45, -42, 7), (0, 0, -148), .89), ('GILL_L', (-45, -42, 7), (0, 0, 148), .89), ('GILL', (40, -27, 7), (0, 0, -51), 1), ('GILL_L', (-40, -27, 7), (0, 0, 51), 1), ('GILL', (49, -8, 7), (0, 0, 46), .82), ('GILL_L', (-49, -8, 7), (0, 0, -46), .82), ('ARM', (24, 21, -13), (0, 30, 40), 1), ('ARM_L', (-24, 21, -13), (0, -30, -40), 1), ('LEG', (17, 38, 0), (60, 0, 0), 1), ('LEG', (-17, 38, 0), (60, 0, 0), 1), ('TAIL', (0, 34, 13), (0, 0, 0), 1)]
def turned(m): o = Mesh(); D = np.array([-1, -1, 1.]); o.v, o.n, o.c, o.t, o.f = [v*D for v in m.v], [n*D for n in m.n], m.c, m.t, m.f; return o
def friend(S):
    q = {n: model(f'assets/models/o-pink{p}.obj', PINK) for n, p in dict(BODY='', GILL='-gill', ARM='-arm', LEG='-leg', TAIL='-tail').items()}
    for n in ('GILL', 'ARM'): q[n+'_L'] = turned(q[n])
    for n, m in q.items(): S[n] = m; S[n+'_WET'] = ways(m, places.MIRROR)
def letter(c, colour): m = model(f'assets/models/letter-{c}.obj', None, (PLAIN, None), colour); return m
sn = lambda a: np.sin(a*np.pi/512)
def axolotl(s, at, R, t, wet=0, size=1., spread=0., swing=1.):
    """t: its time, in pictures of a sixtieth; spread: arms out, as wings; wet: how much it mirrors the sky."""
    at = V(*at); g = sn(t*9)*16*swing; u = sn(t*14)*128*swing*(1-.8*spread); l = sn(t*14+200)*64*swing
    for i, (n, p, a, k) in enumerate(LIMBS):
        a = list(a)
        if 0 < i < 7: a[2] += -g if i & 1 else g
        if i == 7: a[1] += u/2; a[2] -= u+70*spread
        if i == 8: a[1] -= u/2; a[2] += u+70*spread
        if i == 9: a[0] += l
        if i == 10: a[0] -= l
        if i == 11: a[1] = sn(t*11)*64
        q = R@(F@rot(*a)@F); w = at+R@(F@V(*p))*size; s.put(n, w, q, k*size)
        if wet > 0: s.blend(n+'_WET', w, q, k*size, 0, (255, 250, 240), 255*wet, near=6)
def facing(f, up=(0, 1, 0), roll=0.):
    """Looking along f."""
    f = norm(f); r = norm(np.cross(up, f)); u = np.cross(f, r); c, d = np.cos(roll), np.sin(roll); return np.stack([r*c+u*d, u*c-r*d, f], 1)
