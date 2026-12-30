"""Who flies in it: the axolotl, twelve solids that swing."""
from kit import *; import places
SKINS = {n: (n, np.asarray(Image.open(f'assets/skin-{n}.png').convert('RGB'))) for n in 'pink blue gold plum crab jelly star octopus puffer'.split()}; WHO = dict(pink='', blue='B_', gold='G_', plum='P_', chrome='C_'); F = np.diag([1, -1, -1.])
LIMBS = [('BODY', (0, 0, 0), (0, 0, 0), 1), ('GILL', (45, -42, 7), (0, 0, -148), .89), ('GILL_L', (-45, -42, 7), (0, 0, 148), .89), ('GILL', (40, -27, 7), (0, 0, -51), 1), ('GILL_L', (-40, -27, 7), (0, 0, 51), 1), ('GILL', (49, -8, 7), (0, 0, 46), .82), ('GILL_L', (-49, -8, 7), (0, 0, -46), .82), ('ARM', (24, 21, -13), (0, 30, 40), 1), ('ARM_L', (-24, 21, -13), (0, -30, -40), 1), ('LEG', (17, 38, 0), (60, 0, 0), 1), ('LEG', (-17, 38, 0), (60, 0, 0), 1), ('TAIL', (0, 34, 13), (0, 0, 0), 1)]
def turned(m): o = Mesh(); D = np.array([-1, -1, 1.]); o.v, o.n, o.c, o.t, o.f = [v*D for v in m.v], [n*D for n in m.n], m.c, m.t, m.f; return o
def friend(S, who='pink', wet=True):
    w = WHO[who]
    q = {n: model(f'assets/models/o-pink{p}.obj', SKINS['pink' if who == 'chrome' else who]) for n, p in dict(BODY='', GILL='-gill', ARM='-arm', LEG='-leg', TAIL='-tail').items()}
    q.update({n+'.': model(f'assets/models/lite-pink{p}.obj', SKINS['pink' if who == 'chrome' else who]) for n, p in dict(BODY='', GILL='-gill', ARM='-arm', LEG='-leg', TAIL='-tail').items()})          # for who is far
    for n in ('GILL', 'ARM', 'GILL.', 'ARM.'):
        if n in q: q[n.replace('.', '')+'_L'+'.'*('.' in n)] = turned(q[n])
    for n, m in q.items(): 
        S[w+n] = m if who != 'chrome' else ways(m, places.METAL)
        if wet and '.' not in n: S[w+n+'_WET'] = ways(m, places.MIRROR)
def doll(S, who='pink'):
    """All of it in one piece, for a crowd far away."""
    m = Mesh()
    for n, p, a, k in LIMBS: m.add(S[WHO[who]+n+'.'], F@V(*p), F@rot(*a)@F, k)
    S['DOLL_'+who] = m
def letter(c, colour): m = model(f'assets/models/letter-{c}.obj', None, (PLAIN, None), colour); return m
sn = lambda a: np.sin(a*np.pi/512)
def axolotl(s, at, R, t, wet=0, size=1., spread=0., swing=1., who='pink', c=(255, 255, 255)):
    """t: its time, in pictures of a sixtieth; spread: arms out, as wings; wet: how much it mirrors the sky."""
    at = V(*at); far = '.'*int(np.linalg.norm(at-s.eye) > 620*size and not wet); g = sn(t*9)*16*swing; u = sn(t*14)*128*swing*(1-.8*spread); l = sn(t*14+200)*64*swing
    if 'DOLL_'+who in s.names and np.linalg.norm(at-s.eye) > (1000 if who == 'pink' else 600)*size: s.put('DOLL_'+who, at, R, size, 0, c); return
    for i, (n, p, a, k) in enumerate(LIMBS):
        a = list(a)
        if 0 < i < 7: a[2] += -g if i & 1 else g
        if i == 7: a[1] += u/2; a[2] -= u+70*spread
        if i == 8: a[1] -= u/2; a[2] += u+70*spread
        if i == 9: a[0] += l
        if i == 10: a[0] -= l
        if i == 11: a[1] = sn(t*11)*64
        q = R@(F@rot(*a)@F); w = at+R@(F@V(*p))*size; s.put(WHO[who]+n+far, w, q, k*size, 0, c)
        if wet > 0: s.blend(WHO[who]+n+'_WET', w, q, k*size, 0, (255, 250, 240), 255*wet, near=6)
def facing(f, up=(0, 1, 0), roll=0.):
    """Looking along f."""
    f = norm(f); r = norm(np.cross(up, f)); u = np.cross(f, r); c, d = np.cos(roll), np.sin(roll); return np.stack([r*c+u*d, u*c-r*d, f], 1)
