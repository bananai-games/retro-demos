"""The enemies and the giants of Axo Neon: each is one solid in two poses, a finer one when it is near. They look along z, and
where they stand their middle is 60 above the ground, as the axolotl's."""
from kit import *; from figures import facing
def posed(name, pic, k=1.):
    """Two meshes with the same corners."""
    path = f'assets/models/{name}.obj'; m = model(path, Way(LIT, pic)); o = Mesh(); W, N = [], []
    for l in open(path):
        w = l.split()
        if w and w[0] in ('w', 'wn'): (W if w[0] == 'w' else N).append(V(*(float(q) for q in w[1:4])))
    o.v, o.n, o.c, o.t, o.f = W or list(m.v), [norm(n) for n in N] or list(m.n), list(m.c), list(m.t), list(m.f); return m, o
def cast(S, G, *names, large=(), small=(), near=()):
    """large: whose skin is taken in its full size; small: who is only seen from afar; near: who never is."""
    for n in names:
        p = n+'+'*(n in large); S[n], S[n+'~'] = posed(('lite-' if n in small else 'o-')+n, p)
        if n not in small and n not in near: S[n+'.'], S[n+'.~'] = posed('lite-'+n, p)
        v = np.array(S[n].v); a, b = v.min(0), v.max(0); G[n] = ball_hull((a+b)/2, (b-a)/2*.86, 8, 5)
def bent(m, s, across, turn, long):
    """A straight thing along a line that turns: s is how far along it each corner is, 0 to 1, and turn(s) which way it goes there."""
    n = 200; q = np.linspace(0, 1, n+1); a = np.array([turn(x) for x in q]); step = np.stack([np.sin(a), np.cos(a), 0*a], 1)*long/n; line = np.concatenate([[V(0, 0, 0)], np.cumsum((step[1:]+step[:-1])/2, 0)]); o = Mesh(); o.c, o.t, o.f = list(m.c), list(m.t), list(m.f); o.n = [None]*len(m.v)
    for u, (x, z) in zip(s, across): c = V(*(np.interp(u, q, line[:, i]) for i in range(3))); e = np.interp(u, q, a); o.v.append(c+V(np.cos(e), -np.sin(e), 0)*x+V(0, 0, z))
    return o
def arms(S, long=330, wide=1.25, pic='arm', kind='o'):
    """The kraken's arm, which stands on its thick end and curls towards x: one that waves, and one that reaches over."""
    m = model(f'assets/models/{kind}-arm.obj', Way(LIT, pic)); v = np.array(m.v); top, low = v[:, 1].max(), v[:, 1].min(); s = (top-v[:, 1])/(top-low); X = v[:, [0, 2]]*wide
    for n, a, b in (('ARM_UP', lambda u: -.35+2.9*u**2.2, lambda u: .35-1.5*u+3.6*u**3), ('ARM_OVER', lambda u: -.25+2.2*u+1.3*u**4, lambda u: .1+1.2*u+2.1*u**3)): S[n], S[n+'~'] = bent(m, s, X, a, long), bent(m, s, X, b, long)
def eel(S, long=420, pic='eel', kind='o'):
    """The moray's body, that goes from its neck towards -z."""
    m = model(f'assets/models/{kind}-eel.obj', Way(LIT, pic)); v = np.array(m.v); far, near = v[:, 0].min(), v[:, 0].max(); s = (near-v[:, 0])/(far*-1+near); X = np.stack([v[:, 2], v[:, 1]+61], 1)
    for n, f in (('EEL', 1), ('EEL~', -1)): S[n] = bent(m, s, X, lambda u: f*1.0*np.sin(u*7)*min(1, u*2), long)
    for n in ('EEL', 'EEL~'): o = S[n]; o.v = [V(p[0], p[2], -p[1]) for p in o.v]; o.n = [None]*len(o.v)
    for n in ('EEL', 'EEL~'):       # seen from outside, whichever way it was turned
        o = S[n]; P = np.array(o.v); F = np.array([f[:3] for f in o.f]); vol = np.einsum('ij,ij->i', P[F[:, 0]], np.cross(P[F[:, 1]], P[F[:, 2]])).sum()
        if vol < 0: o.f = [(a, c, b, h) for a, b, c, h in o.f]
def who(s, name, at, R, size=1., k=0., far_at=None, shadow=0, c=(255, 255, 255)):
    """k: from one pose to the other."""
    at = V(*at)
    if (s.R@(at-s.eye))[2] < 60*size: s.put(name+'.'*int(name+'.' in s.names and np.linalg.norm(at-s.eye) > (far_at or 430*size)), at, R, size, k, c)
    if shadow: s.shadow(name, at, R, size, shadow)
def swing(x): return .5+.5*np.sin(x)
