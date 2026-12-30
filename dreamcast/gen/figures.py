"""Who runs on the roofs: the axolotl, twelve solids that swing, and the closed solids that throw their shadow."""
from kit import *
F = np.diag([1, -1, -1.]); sn = lambda a: np.sin(a*np.pi/512)
LIMBS = [('BODY', (0, 0, 0), (0, 0, 0), 1), ('GILL', (45, -42, 7), (0, 0, -148), .89), ('GILL_L', (-45, -42, 7), (0, 0, 148), .89), ('GILL', (40, -27, 7), (0, 0, -51), 1), ('GILL_L', (-40, -27, 7), (0, 0, 51), 1), ('GILL', (49, -8, 7), (0, 0, 46), .82), ('GILL_L', (-49, -8, 7), (0, 0, -46), .82), ('ARM', (24, 21, -13), (0, 30, 40), 1), ('ARM_L', (-24, 21, -13), (0, -30, -40), 1), ('LEG', (17, 38, 0), (0, 0, 0), 1), ('LEG', (-17, 38, 0), (0, 0, 0), 1), ('TAIL', (0, 34, 13), (0, 0, 0), 1)]
def turned(m): o = Mesh(); D = np.array([-1, -1, 1.]); o.v, o.n, o.c, o.t, o.f = [v*D for v in m.v], [n*D for n in m.n], m.c, m.t, m.f; return o
def friend(S, who):
    for n, p in dict(BODY='', GILL='-gill', ARM='-arm', LEG='-leg', TAIL='-tail').items(): S[f'{who}_{n}'] = model(f'assets/models/o-{who}{p}.obj', Way(LIT, who)); S[f'{who}_{n}.'] = model(f'assets/models/lite-{who}{p}.obj', Way(LIT, who))        # the second for who is far
    for n in ('GILL', 'ARM'): S[f'{who}_{n}_L'], S[f'{who}_{n}_L.'] = turned(S[f'{who}_{n}']), turned(S[f'{who}_{n}.'])
def hulls(G):
    def egg(v, k=.96, N=8, H=5): v = np.array(v); a, b = v.min(0), v.max(0); return ball_hull((a+b)/2, (b-a)/2*k, N, H)
    m = {n: model(f'assets/models/o-pink{p}.obj', Way(LIT)).v for n, p in dict(BODY='', GILL='-gill', ARM='-arm', LEG='-leg', TAIL='-tail').items()}
    G['HEAD'], G['TORSO'], G['GILL'], G['LIMB_ARM'], G['LEG'], G['TAIL'] = egg(m['BODY'][:506], 1, 10, 6), egg(m['BODY'][506:]), egg(m['GILL'], 1.05, 6, 2), egg(m['ARM'], 1.1, 5, 3), egg(m['LEG'], 1.1, 5, 3), egg(m['TAIL'], 1.05, 6, 4)
    G['GILL_L'], G['LIMB_ARM_L'] = (([V(*p)*V(-1, -1, 1) for p in v], f) for v, f in (G['GILL'], G['LIMB_ARM']))
def facing(f, up=(0, 1, 0), roll=0.):
    """Looking along f."""
    f = norm(f); r = norm(np.cross(up, f)); u = np.cross(f, r); c, d = np.cos(roll), np.sin(roll); return np.stack([r*c+u*d, u*c-r*d, f], 1)
def axolotl(s, at, R, who='pink', size=1., t=0, legs=(0, 0), arms=(0, 0), out=(0, 0), flutter=1., tail=None, sun=1., shadow=0, far_at=None):
    """legs, arms: how far forward each is (turns of 1024); out: how far each arm is raised; shadow: how long its shadow is."""
    at = V(*at); far = '.'*int(np.linalg.norm(at-s.eye) > (far_at or (500 if who == 'pink' else 480))); g = sn(t*12)*22*flutter
    for i, (n, p, a, k) in enumerate(LIMBS):
        a = list(a); hold = (V(0, 0, 0), np.eye(3))
        if 0 < i < 7: a[2] += -g if i & 1 else g
        if i == 7: a[2] -= out[0]; X = rot(-arms[0])
        elif i == 8: a[2] += out[1]; X = rot(-arms[1])
        elif i in (9, 10): X = rot(-legs[i-9])
        elif i == 11: a[1] = sn(t*13)*70 if tail is None else tail; X = np.eye(3)
        else: X = np.eye(3)
        q = R@X@(F@rot(*a)@F); w = at+R@(F@V(*p))*size; s.put(f'{who}_{n}{far}', w, q, k*size, sun)
        if shadow:
            for h in {'BODY': ('HEAD', 'TORSO'), 'ARM': ('LIMB_ARM',), 'ARM_L': ('LIMB_ARM_L',)}.get(n, (n,)) if who == 'pink' or n in ('BODY', 'TAIL') or who == 'stone' and n == 'LEG' else (): s.shadow(h, w, q, k*size, shadow)
def dancer(S, who, **pose):
    """The one who is far, all in one solid, in one pose."""
    class Stub:
        eye = V(0, 0, 1e6)
        def put(s, n, at, m=np.eye(3), size=1., *a): o.add(S[n], V(*at), m, size)
    o = Mesh(); axolotl(Stub(), (0, 0, 0), np.eye(3), who, **pose); return o
