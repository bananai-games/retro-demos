"""Makes assets/models/*.obj: the cast and the things, by arithmetic. A corner carries its colour
(v x y z r g b) and the way it looks (vn); y is up, z comes towards the eye; about 100 to a body."""
import numpy as np, math
rng = np.random.default_rng(4)
def R(ax=0, ay=0, az=0):
    ax, ay, az = np.radians((ax, ay, az)); X = np.array(((1, 0, 0), (0, math.cos(ax), -math.sin(ax)), (0, math.sin(ax), math.cos(ax)))); Y = np.array(((math.cos(ay), 0, math.sin(ay)), (0, 1, 0), (-math.sin(ay), 0, math.cos(ay)))); Z = np.array(((math.cos(az), -math.sin(az), 0), (math.sin(az), math.cos(az), 0), (0, 0, 1))); return Z@Y@X
class Obj:
    def __init__(s): s.v = []; s.n = []; s.c = []; s.t = []; s.f = []
    def add(s, v, n, c, f, uv=None, M=None, at=(0, 0, 0)):
        v, n = np.asarray(v, float), np.asarray(n, float); M = np.eye(3) if M is None else M; b = len(s.v); s.v += list(v@M.T+np.asarray(at, float)); s.n += [q/max(1e-9, np.linalg.norm(q)) for q in n@M.T]; c = np.asarray(c, float); s.c += list(np.broadcast_to(c, (len(v), 3)) if c.ndim == 1 else c); s.f += [tuple(b+i for i in q) for q in f]
        s.t += list(uv) if uv is not None else [None]*len(v); return s
    def surface(s, P, c, close=True, N=None, flip=False, M=None, at=(0, 0, 0), uv=None):
        """rows of points, each row a ring; the way out is worked out from the neighbours"""
        P = np.asarray(P, float); h, w = P.shape[:2]; du = np.roll(P, -1, 1)-np.roll(P, 1, 1) if close else np.gradient(P, axis=1); dv = np.gradient(P, axis=0); n = np.cross(du, dv) if N is None else np.asarray(N, float); z = np.linalg.norm(n, axis=-1); mid = P.mean(1, keepdims=True)
        for i in range(h):
            for j in range(w):
                if z[i, j] < 1e-6: n[i, j] = mid[i, 0]-P[min(h-1, max(0, i+(1 if i == 0 else -1)))].mean(0)
        n = -n if flip and N is None else n; f = []
        for i in range(h-1):
            for j in range(w if close else w-1):
                a, b, c1, d = i*w+j, i*w+(j+1) % w, (i+1)*w+(j+1) % w, (i+1)*w+j; q = [a, b, c1, d]
                same = lambda p, r: np.linalg.norm(P.reshape(-1, 3)[p]-P.reshape(-1, 3)[r]) < 1e-6
                if same(a, b): q = [a, c1, d]
                elif same(c1, d): q = [a, b, c1]
                f.append(tuple(q[::-1]) if flip else tuple(q))
        col = np.asarray(c, float); return s.add(P.reshape(-1, 3), n.reshape(-1, 3), col.reshape(-1, 3) if col.ndim == 3 else col, f, None if uv is None else np.asarray(uv).reshape(-1, 2), M, at)
    def ball(s, r, c, n=8, m=6, M=None, at=(0, 0, 0), shape=None, col=None):
        r = np.broadcast_to(np.asarray(r, float), (3,)); a = np.linspace(0, 2*np.pi, n, endpoint=False); b = np.linspace(-np.pi/2, np.pi/2, m+1); P = np.array([[(math.cos(q)*math.cos(p), math.sin(q), math.cos(q)*math.sin(p)) for p in a] for q in b]); N = P/r
        if shape: P = np.array([[shape(p) for p in row] for row in P])
        C = np.array([[col(p) for p in row] for row in P]) if col else c; return s.surface(P*r, C, N=N, flip=True, M=M, at=at)
    def tube(s, path, rad, c, n=6, M=None, at=(0, 0, 0), up=(0, 1, 0)):
        path = np.asarray(path, float); rows = []; T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.asarray(up, float)
        for i, (p, t) in enumerate(zip(path, T)): x = np.cross(t, u); x = x/max(1e-6, np.linalg.norm(x)); y = np.cross(x, t); q = rad(i/(len(path)-1)) if callable(rad) else rad; rows.append([p+q*(x*math.cos(a)+y*math.sin(a)) for a in np.linspace(0, 2*np.pi, n, endpoint=False)])
        C = np.array([[c(i/(len(path)-1))]*n for i in range(len(path))]) if callable(c) else c; return s.surface(rows, C, M=M, at=at, flip=True)
    def plate(s, pts, c, both=True, M=None, at=(0, 0, 0)):      # a flat fin, seen from both sides
        p = np.asarray(pts, float); n = np.cross(p[1]-p[0], p[2]-p[0]); f = [(0, i, i+1) for i in range(1, len(p)-1)]; s.add(p, np.tile(n, (len(p), 1)), c, f, M=M, at=at)
        if both: s.add(p, np.tile(-n, (len(p), 1)), c, [q[::-1] for q in f], M=M, at=at)
        return s
    def box(s, r, c, M=None, at=(0, 0, 0)):
        r = np.asarray(r, float)
        for ax in range(3):
            for sg in (-1, 1):
                n = np.zeros(3); n[ax] = sg; u = np.roll(np.abs(n), 1); v = np.cross(n, u); s.add([(n+a*u+b*v)*r for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [n]*4, c, [(0, 1, 2, 3)], M=M, at=at)
        return s
    def save(s, name):
        V = {}; idx = []; L = []
        for v, n, c, t in zip(s.v, s.n, s.c, s.t):
            k = (*np.round(v, 2), *np.round(n, 2), *np.round(np.clip(c, 0, 255)).astype(int), *(np.round(t, 1) if t is not None else ()))
            if k not in V: V[k] = len(V)+1
            idx.append(V[k])
        o = ['# made by art/models.py']+['v %g %g %g %d %d %d' % (*k[:3], *k[6:9]) for k in V]+['vn %g %g %g' % k[3:6] for k in V]+(['vt %g %g' % k[9:11] for k in V] if s.t and s.t[0] is not None else [])
        n = 0
        for f in s.f:
            q = [idx[i] for i in f]; q = [a for i, a in enumerate(q) if a != q[i-1]]
            if len(q) > 2: o.append('f '+' '.join(map(str, q))); n += 1
        open(f'assets/models/{name}.obj', 'w').write('\n'.join(o)+'\n'); print(f'{name}: {len(V)} corners, {n} faces')
def lighter(c, k): return np.clip(np.asarray(c, float)*k, 0, 255)
KIND = dict(pink=((255, 150, 190), (255, 225, 230), (232, 50, 120)), blue=((80, 205, 235), (225, 250, 255), (245, 150, 50)), gold=((255, 205, 70), (255, 245, 205), (70, 130, 225)), plum=((176, 130, 240), (238, 226, 255), (130, 205, 60)))
def axolotl(name, skin, belly, gill):
    o = Obj(); face = lambda p: np.array(belly)*.35+np.array(skin)*.65 if p[2] > .55 and p[1] < 0 else skin
    o.ball((44, 33, 34), skin, 14, 9, at=(0, 34, 2), shape=lambda p: (p[0]*(1+.08*(p[1] < 0)), p[1], p[2])); o.ball((23, 28, 19), skin, 10, 6, at=(0, -14, -2), col=lambda p: belly if p[2] > .5 and abs(p[0]) < .62 else skin)
    for s in (-1, 1):
        o.ball((8.5, 10.5, 5), (26, 14, 40), 8, 6, M=R(-6, s*26, 0), at=(s*19, 38, 32)); o.ball((3.2, 3.6, 2), (255, 255, 255), 6, 4, M=R(0, s*26, 0), at=(s*19+2, 42, 36.4)); o.ball((7, 4, 2.4), (255, 100, 150), 6, 4, M=R(0, s*38, 0), at=(s*30, 25, 26))
    o.tube([(-9, 25, 34.6), (-5, 21.5, 35.6), (0, 20.4, 36), (5, 21.5, 35.6), (9, 25, 34.6)], 1.5, (120, 20, 60), 4, up=(0, 0, 1)); o.save(name)
    g = Obj(); path = [(0, 0, 0), (10, 2.5, -1), (22, 6, -3), (34, 11, -7), (42, 17, -11)]; g.tube(path, lambda t: 5.6*(1-t)**.7+.5, lambda t: np.array(gill)*(1-t)+lighter(gill, 1.35)*t, 6)
    for t, (x, y, z) in zip((.8, 1, .8), ((14, 3, -1), (23, 6, -3), (32, 10, -6))):
        for q in (-1, 1): g.plate([(x-3, y, z), (x+4, y+1, z), (x+5, y+q*11*t, z-1)], lighter(gill, 1.25))
    g.save(name+'-gill')
    a = Obj(); a.tube([(0, 0, 0), (8, -3, 2), (17, -7, 4), (24, -8, 6)], lambda t: 6.4-1.8*t, skin, 6); a.ball((6.4, 5.6, 6), skin, 6, 4, at=(25, -8, 6)); a.save(name+'-arm')
    l = Obj(); l.tube([(0, 0, 0), (0, -8, 0), (0, -17, 1)], lambda t: 7.6-1.4*t, skin, 6); l.ball((8, 5, 11), skin, 7, 4, at=(0, -20, 4)); l.save(name+'-leg')
    t = Obj(); t.tube([(0, 0, 0), (0, -2, -12), (0, 2, -26), (0, 10, -40), (0, 20, -50)], lambda q: 9*(1-q)**.8+.6, skin, 7); t.plate([(0, 5, -4), (0, 20, -22), (0, 36, -44), (0, 24, -52), (0, 12, -40), (0, 4, -26)], lighter(gill, 1.1)); t.save(name+'-tail')
def angler():
    o = Obj(); n = 18; m = 11; rows = []; C = []; top, low = np.array((92, 70, 225)), np.array((180, 160, 255))      # a sack open at the front
    for i in range(m+1):
        q = -np.pi/2+(np.pi*.5+.72)*i/m; z = math.sin(q); r = math.cos(q); row = []; cr = []
        for k in range(n): a = 2*np.pi*k/n; x, y = math.cos(a)*r, math.sin(a)*r; e = 1+.02*math.sin(5*a+i); row.append((x*98*e, (y*88-8*(z+1)*.4)*e, z*104)); t = np.clip((y+.75)*.9, 0, 1); cr.append(low*(1-t)+top*t+((-26, -20, -30) if (i*7+k*5) % 11 == 0 else (0, 0, 0)))
        rows.append(row); C.append(cr)
    P = np.array(rows); o.surface(P, np.array(C), flip=False); lip = P[-1]; cen = lip.mean(0)
    o.surface([cen+(lip-cen)*1.05+(0, 0, 3), cen+(lip-cen)*.97+(0, 0, 9), cen+(lip-cen)*.88+(0, 0, 2)], (238, 110, 190)); o.surface([cen+(lip-cen)*.9+(0, 0, 2), cen+(lip-cen)*.74+(0, 0, -30), cen+(lip-cen)*.4+(0, 0, -58), cen+(lip-cen)*.001+(0, 0, -66)], np.array([[(130, 20, 70)]*n, [(90, 10, 60)]*n, [(40, 4, 40)]*n, [(16, 0, 24)]*n]))
    for k in range(16):
        a = 2*np.pi*(k+.5)/16; p = cen+np.array((math.cos(a)*np.ptp(lip[:, 0])/2, math.sin(a)*np.ptp(lip[:, 1])/2, 3))*.93; inn = cen+(p-cen)*(.42 if k % 2 else .62)+(0, 0, 12); d = inn-p; o.tube([p, p+d*.5, p+d], lambda t: 8*(1-t)+.3, (255, 252, 230), 5, up=(0, 0, 1))
    for s in (-1, 1):
        o.ball((23, 25, 17), (255, 255, 255), 10, 7, M=R(-14, s*24, 0), at=(s*45, 62, 58)); o.ball((9, 11, 6), (30, 10, 50), 8, 5, M=R(-14, s*18, 0), at=(s*46, 61, 73)); o.ball((3.4, 3.8, 3), (255, 255, 255), 6, 4, at=(s*46+4, 66, 79)); o.box((26, 5, 7), (60, 34, 160), M=R(0, s*20, s*24), at=(s*46, 87, 62))
        o.surface([[(s*88, 16, 10), (s*92, 0, 14), (s*88, -18, 10)], [(s*124, 30, -20), (s*132, -4, -12), (s*120, -40, -20)], [(s*150, 40, -52), (s*160, -6, -46), (s*142, -56, -48)]], (236, 90, 190), close=False); o.surface([[(s*88, 16, 10), (s*92, 0, 14), (s*88, -18, 10)], [(s*124, 30, -20), (s*132, -4, -12), (s*120, -40, -20)], [(s*150, 40, -52), (s*160, -6, -46), (s*142, -56, -48)]], (200, 60, 160), close=False, flip=True)
    for p in ([(0, 84, 20), (0, 130, -20), (0, 138, -62), (0, 104, -84), (0, 76, -60)],): o.plate(p, (236, 90, 190))
    o.save('angler'); t = Obj(); t.plate([(0, 0, 0), (0, 40, -34), (0, 74, -74), (0, 38, -66), (0, 0, -48)], (236, 90, 190)); t.plate([(0, 0, 0), (0, 0, -48), (0, -34, -66), (0, -66, -72), (0, -36, -32)], (210, 70, 170)); t.save('angler-tail')
    s = Obj(); s.tube([(0, 88, 40), (0, 124, 44), (0, 152, 66), (0, 160, 96), (0, 150, 122)], lambda t: 5-2*t, (120, 90, 235), 6, up=(1, 0, 0)); s.ball(17, (255, 244, 160), 10, 7, at=(0, 136, 132)); s.save('angler-lamp')
def things():
    o = Obj()      # the ring that floats
    n, m, Q, q = 18, 8, 58, 19; P = [[((Q+q*math.cos(b))*math.cos(a), q*math.sin(b), (Q+q*math.cos(b))*math.sin(a)) for b in np.linspace(0, 2*np.pi, m, endpoint=False)] for a in np.linspace(0, 2*np.pi, n+1)]
    for k in range(n): o.surface(P[k:k+2], (255, 84, 112) if k // 3 % 2 else (255, 250, 240), flip=True, N=[[(math.cos(b)*math.cos(a), math.sin(b), math.cos(b)*math.sin(a)) for b in np.linspace(0, 2*np.pi, m, endpoint=False)] for a in np.linspace(0, 2*np.pi, n+1)[k:k+2]])
    o.save('ring')
    o = Obj(); n = 8; T = [(math.cos(2*np.pi*k/n)*r, y, math.sin(2*np.pi*k/n)*r) for r, y in ((20, 14), (32, 2), (0, -34)) for k in range(n)]      # a gem
    for k in range(n): a, b = k, (k+1) % n; o.plate([T[b], T[a], T[8+a], T[8+b]], (255, 255, 255), False); o.plate([T[8+b], T[8+a], T[16]], (225, 225, 225) if k % 2 else (190, 190, 190), False)
    o.plate([T[k] for k in range(n)][::-1], (255, 255, 255), False); o.save('gem')
    def shade(o2, col, edge):
        n = 12
        for k in range(n):
            a0, a1 = 2*np.pi*k/n, 2*np.pi*(k+1)/n; c = col[k % len(col)]; rows = [[(math.cos(a)*r, y, math.sin(a)*r) for a in (a0, (a0+a1)/2, a1)] for j, (r, y) in enumerate(((.1, 40), (26, 36), (50, 22), (66, 0)))]; rows[-1][1] = tuple(np.array(rows[-1][1])*(.92, 1, .92)+(0, 6, 0)); o2.surface(rows, c, close=False, flip=True); o2.surface(rows, lighter(c, .62), close=False)
        o2.tube([(0, 48, 0), (0, 0, 0), (0, -46, 0), (3, -56, 0), (10, -58, 0), (14, -52, 0)], 2.2, edge, 5, up=(0, 0, 1)); return o2
    shade(Obj(), ((255, 140, 50), (255, 250, 240)), (120, 70, 40)).save('umbrella1'); shade(Obj(), ((120, 80, 230), (255, 224, 80)), (90, 60, 50)).save('umbrella2')
    o = Obj(); o.tube([(0, 0, 0), (3, 22, 0), (9, 46, 1), (18, 70, 1), (30, 92, 0)], lambda t: 7.5-3.4*t, lambda t: (150, 100, 60) if int(t*4.01) % 2 else (190, 134, 84), 6, up=(0, 0, 1))      # a palm
    for k in range(9):
        a = 2*np.pi*k/9+.2; c = (60, 180, 80) if k % 2 else (34, 140, 70); d = np.array((math.cos(a), 0, math.sin(a))); e = np.array((-d[2], 0, d[0])); base = np.array((30, 92, 0)); L = [(0, 0, 5), (20, 11, 10), (42, 7, 9), (60, -12, 5), (70, -30, 1)]; rows = [[base+d*x+(0, y, 0)-e*w-(0, w*.6, 0), base+d*x+(0, y+2, 0), base+d*x+(0, y, 0)+e*w-(0, w*.6, 0)] for x, y, w in L]; o.surface(rows, c, close=False); o.surface(rows, lighter(c, .6), close=False, flip=True)
    for a in (0, 2.1, 4.2): o.ball(5.5, (110, 66, 36), 6, 4, at=(30+6*math.cos(a), 86, 6*math.sin(a)))
    o.save('palm')
    o = Obj()      # a lighthouse
    for k in range(6): o.tube([(0, k*26, 0), (0, k*26+26, 0)], lambda t, k=k: 26-2.2*(k+t), (235, 60, 60) if k % 2 else (252, 248, 240), 12, up=(0, 0, 1))
    o.tube([(0, 156, 0), (0, 160, 0)], 19, (70, 70, 100), 10, up=(0, 0, 1)); o.tube([(0, 160, 0), (0, 178, 0)], 10, (255, 240, 150), 8, up=(0, 0, 1)); o.tube([(0, 178, 0), (0, 196, 0)], lambda t: 15*(1-t)+.4, (210, 40, 50), 10, up=(0, 0, 1)); o.ball((44, 14, 44), (130, 118, 116), 9, 4, at=(0, -4, 0)); o.save('tower')
def fish(name, a, b):
    o = Obj(); o.ball((10, 16, 26), a, 8, 6, col=lambda p: b if int((p[2]+1)*3.4) % 2 else a)
    for s in (-1, 1): o.ball((2.4, 4, 4), (255, 255, 255), 6, 4, at=(s*8, 5, 14)); o.ball((1.4, 2.2, 2.2), (20, 10, 30), 5, 4, at=(s*10, 5, 15))
    o.plate([(0, 0, -22), (0, 16, -42), (0, 4, -36), (0, -12, -42)], b); o.plate([(0, 14, 6), (0, 26, -8), (0, 12, -14)], b); o.save(name)
def sign():
    """The name in tubes, every letter its own model, so that it lights alone."""
    arc = lambda cx, cy, rx, ry, a, b, n: [(cx+rx*math.cos(t), cy+ry*math.sin(t), 0) for t in np.radians(np.linspace(a, b, n))]; q = lambda *p: [(x, y, 0) for x, y in p]; D = lambda p, n=3: [tuple(np.array(a)*(1-t)+np.array(b)*t) for a, b in zip(p, p[1:]) for t in np.linspace(0, 1, n, endpoint=False)]+[p[-1]]
    G = dict(A=[q((-24, -34), (-21, 12))+arc(0, 12, 21, 21, 180, 0, 9)[1:-1]+q((21, 12), (24, -34)), q((-22, -8), (22, -8))], X=[q((-24, 34), (24, -34)), q((-24, -34), (24, 34))], O=[arc(0, 0, 25, 34, 0, 360, 17)], N=[q((-22, -34), (-22, 34)), q((-22, 34), (22, -34)), q((22, -34), (22, 34))], E=[q((22, 34), (-22, 34)), q((-22, 34), (-22, -34)), q((-22, -34), (22, -34)), q((-22, 0), (16, 0))])
    for k, L in G.items():
        o = Obj()
        for l in L: o.tube(l, 4.2, (255, 255, 255), 6, up=(0, 0, 1))
        for l in L:
            for e in (l[0], l[-1]):
                if k != 'O': o.ball(4.2, (255, 255, 255), 6, 4, at=e)
        o.save('letter-'+k)
def mirrors():
    """Three shapes of the same 60x8 corners, so that one can become another; only where a corner is
    and the way it looks matter: the mirror does the rest."""
    n, m = 60, 8; t = np.linspace(0, 2*np.pi, n+1); r = 60+24*np.cos(3*t); path = np.stack((r*np.cos(2*t), r*np.sin(2*t), 34*np.sin(3*t)), 1); T = np.gradient(path, axis=0); T[0] = T[-1] = path[1]-path[-2]; T /= np.linalg.norm(T, axis=1, keepdims=True); S = {'knot': []}
    for p, d in zip(path, T): c = p*(1, 1, 0); x = np.cross(d, c); x /= np.linalg.norm(x); y = np.cross(x, d); S['knot'].append([p+17*(x*math.cos(a)+y*math.sin(a)) for a in np.linspace(0, 2*np.pi, m, endpoint=False)])
    b = np.linspace(0, 2*np.pi, m, endpoint=False); S['wheel'] = [[((66+(26+7*math.cos(6*u))*math.cos(v))*math.cos(u), (66+(26+7*math.cos(6*u))*math.cos(v))*math.sin(u), (26+7*math.cos(6*u))*math.sin(v)) for v in b] for u in t]
    S['coil'] = [[((70*math.sin(u/2)**.7+4+14*math.cos(v))*math.cos(4*u), 88*math.cos(u/2)+14*math.sin(v), (70*math.sin(u/2)**.7+4+14*math.cos(v))*math.sin(4*u)) for v in b] for u in t]
    for k, P in S.items():
        P = np.array(P); du = np.roll(P, -1, 1)-np.roll(P, 1, 1); dv = np.gradient(P, axis=0)
        if k != 'coil': dv[0] = dv[-1] = P[1]-P[-2]
        N = np.cross(dv, du); mid = P.mean(1, keepdims=True); N *= np.sign((N*(P-mid)).sum(-1, keepdims=True)); N /= np.linalg.norm(N, axis=-1, keepdims=True); f = [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(n) for j in range(m)]; q = P.reshape(-1, 3); g = f[0]; out = np.cross(q[g[1]]-q[g[0]], q[g[2]]-q[g[0]])@N.reshape(-1, 3)[g[0]] > 0
        L = ['# made by art/models.py; all corners kept, in order']+['v %.2f %.2f %.2f 128 128 128' % tuple(v) for v in q]+['vn %.3f %.3f %.3f' % tuple(v) for v in N.reshape(-1, 3)]+['f '+' '.join(str(i+1) for i in (a if out else a[::-1])) for a in f]; open(f'assets/models/{k}.obj', 'w').write('\n'.join(L)+'\n')
def island():
    for k, (R0, H, seed) in enumerate(((150, 62, 1), (110, 90, 2))):
        r = np.random.default_rng(seed); n = 14; w = 1+.16*np.sin(3*np.linspace(0, 2*np.pi, n, endpoint=False)+seed)+r.uniform(-.06, .06, n); rows = []; C = []
        for q, h, c in ((1.12, -14, (110, 190, 190)), (1, 0, (246, 220, 150)), (.82, 7, (238, 206, 130)), (.74, 14, (110, 196, 80)), (.52, H*.45, (70, 160, 70)), (.3, H*.78, (120, 104, 98)), (.12, H, (150, 134, 126)), (.0, H*1.04, (200, 190, 184))):
            rows.append([(math.cos(a)*R0*q*w[i], h+(r.uniform(-4, 4) if 0 < h < H else 0), math.sin(a)*R0*q*w[i]) for i, a in enumerate(np.linspace(0, 2*np.pi, n, endpoint=False))]); C.append([np.array(c)*r.uniform(.9, 1.08) for _ in range(n)])
        o = Obj(); o.surface(rows, np.array(C), flip=True); o.save(f'island{k+1}')
if __name__ == '__main__':
    for k, v in KIND.items(): axolotl(k, *v)
    angler(); things(); sign(); mirrors(); island(); fish('fish1', (255, 150, 40), (255, 245, 230)); fish('fish2', (70, 120, 240), (255, 225, 60)); fish('fish3', (240, 80, 130), (255, 200, 210))
