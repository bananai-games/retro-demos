"""The canyon: its way through the sea, its walls, what grows there."""
import numpy as np
from kit import *
R = np.random.default_rng(7); ROW, ROWS, CHUNK = 200, 63, 3
def way(z): return 260*np.sin(z/1700)+140*np.sin(z/700), 60*np.sin(z/1100)
def wide(z): return 1+.9*np.clip((z-8700)/900, 0, 1)
def smooth(n, m, s): a = R.normal(size=(n, m)); [a := (a+np.roll(a, 1, 0)+np.roll(a, -1, 0)+np.roll(a, 1, 1)+np.roll(a, -1, 1))/5 for _ in range(s)]; return a/a.std()
P = [(-900, -640), (-700, -330), (-565, -50), (-420, 165), (-190, 256), (0, 270), (190, 256), (420, 165), (565, -50), (700, -330), (900, -640)]; N = len(P); MID = N//2
ROCK = [(120, 70, 190), (80, 90, 210), (50, 120, 200), (150, 80, 170)]; SAND = [(230, 200, 140), (210, 190, 160)]
CORAL = [(255, 90, 120), (255, 150, 60), (250, 90, 220), (90, 240, 190), (255, 220, 90), (170, 110, 255)]
bump, stain, glow = smooth(ROWS+1, N, 1), smooth(ROWS+1, N, 3), smooth(ROWS+1, N, 1)
def corner(r, k):
    z = r*ROW; x, y = way(z); a, b = P[k]; w = wide(z); wall = abs(k-MID)/MID
    d = bump[r, k]*(18+70*wall**1.5); ledge = 60*np.sin(r*1.3+k*.7)*wall
    return x+a*w-np.sign(a)*(d+ledge), y+b+(bump[r, (k+5) % N]*16 if 2 < k < 8 else d*.4), z+bump[r, (k+3) % N]*22*(0 < r < ROWS)
def light(r, k): h = (P[k][1]+640)/910; return np.clip(200-95*h+34*glow[r, k]+(26 if 2 < k < 8 else 0), 40, 245)
def tube(s, at, r, h, c, lean, n=5):
    lo, hi = [], []; m, tip = paint(c), paint([min(255, v+60) for v in c]); L = R.uniform(.7, 1)
    for q in range(n): a = q/n*6.283; e = (np.cos(a), np.sin(a)); w = 120+70*e[0]; lo.append(s.point((at[0]+e[0]*r*.7, at[1]+14, at[2]+e[1]*r*.7), w*.45*L)); hi.append(s.point((at[0]+e[0]*r+lean[0], at[1]-h, at[2]+e[1]*r+lean[1]), min(255, w*1.25*L)))
    top = s.point((at[0]+lean[0], at[1]-h+r*.5, at[2]+lean[1]), 60); mid = (at[0]+lean[0]/2, at[1]-h/2, at[2]+lean[1]/2)
    for q in range(n): j = (q+1) % n; s.face(lo[q], lo[j], hi[j], m, mid); s.face(lo[q], hi[j], hi[q], m, mid); s.face(hi[q], hi[j], top, tip, mid)
def ball(s, at, r, c):
    m = paint(c); g = (1+5**.5)/2; V = [(a, b*g, 0) for a in (-1, 1) for b in (-1, 1)]; V += [(0, a, b*g) for a in (-1, 1) for b in (-1, 1)]+[(b*g, 0, a) for a in (-1, 1) for b in (-1, 1)]; V = np.array(V)/np.hypot(1, g)
    K = [s.point((at[0]+v[0]*r, at[1]-r*.5+v[1]*r*.85, at[2]+v[2]*r), 135-85*v[1]+R.uniform(-14, 14)) for v in V]; o = (at[0], at[1]-r*.5, at[2])
    for i in range(12):
        for j in range(i):
            for k in range(j):
                if max(np.linalg.norm(V[i]-V[j]), np.linalg.norm(V[j]-V[k]), np.linalg.norm(V[i]-V[k])) < 1.2: s.face(K[i], K[j], K[k], m, o)
def weed(s, at, h, c):
    m = paint(c); a = R.uniform(0, 3.14); d = (np.cos(a)*13, np.sin(a)*13); q = []
    for k in range(3): w = 1-k/3; b = np.sin(k*1.7+a)*16; q.append((s.point((at[0]-d[0]*w+b, at[1]+8-h*k/3, at[2]-d[1]*w), 70+40*k), s.point((at[0]+d[0]*w+b, at[1]+8-h*k/3, at[2]+d[1]*w), 60+45*k)))
    q.append((s.point((at[0]+b, at[1]-h, at[2]), 230),)*2)
    for u, v in zip(q, q[1:]):
        for t in ((u[0], u[1], v[1]), (u[0], v[1], v[0])):
            if len(set(t)) == 3: s.face(*t, m); s.face(t[0], t[2], t[1], m)
def canyon(far):
    """A solid each three rows, about the middle of its first; far: only its first and last, and nothing on them."""
    out = []
    for c in range(ROWS//CHUNK):
        s = Solid(); r0 = c*CHUNK; o = np.array([*map(round, way(r0*ROW)), r0*ROW], float); G = [0, CHUNK] if far else list(range(CHUNK+1))
        for r in G:
            for k in range(N): s.point(np.array(corner(r0+r, k))-o+[0, 0, 10*(r == CHUNK)], light(r0+r, k))      # a little under the next one's edge
        for r in range(len(G)-1):
            for k in range(N-1):
                a = r*N+k; e = r0+r; floor = 2 < k < 7; m = paint(SAND[int(stain[e, k] > .6)] if floor else ROCK[int(np.clip(1.6+stain[e, k]*1.1, 0, 3))]); inn = (0, -300, G[r]*ROW+75)
                for q in ([(a, a+1, a+N+1), (a, a+N+1, a+N)] if (r+k) % 2 else [(a, a+1, a+N), (a+1, a+N+1, a+N)]): s.face(*q, m, inn); i, j, k2, mm = s.f[-1]; s.f[-1] = (i, k2, j, mm)      # seen from within
        for g in () if far else (c % 3, (c+1) % 3, 0, 1):
            r = R.integers(0, CHUNK); k = R.choice([2, 3, 7, 8]); p = np.array(s.v[r*N+k]); col = CORAL[R.integers(0, 6)]
            if g == 0:
                for q in range(3): tube(s, p+[(q-1)*62, 0, R.uniform(-30, 30)], R.uniform(18, 30), R.uniform(80, 190), col, (R.uniform(-25, 25), R.uniform(-25, 25)), 4)
            elif g == 1: ball(s, p, R.uniform(40, 75), col)
            else:
                for q in range(3): weed(s, p+[(q-1)*50, 0, R.uniform(-60, 60)], R.uniform(130, 240), (90, 220, 110))
        out.append((s, o))
    return out
def shoal(wag, c1, c2, n, seed, far=False):
    """n small fish swimming towards +z, their tails to one side or the other."""
    q = np.random.default_rng(seed); s = Solid(); a, b = paint(c1), paint(c2)
    for i in range(n):
        p = q.normal(size=3)*[75, 48, 105]; k = q.uniform(.75, 1.25)*14; w = 0 if far else wag*(1 if i % 2 else -1)*k*.7; A = lambda x, y, z, l: s.point(p+np.array([x, y, z])*k, l)
        if far: q4 = [A(0, 0, 2, 200), A(0, -1, 0, 240), A(0, 0, -2.4, 180), A(0, 1, 0, 120)]; [s.face(q4[0], q4[x], q4[y], a) for x, y in ((1, 2), (2, 1), (2, 3), (3, 2))]; continue
        nose, top, low, l, r = A(0, 0, 2, 200), A(0, -1, .2, 250), A(0, 1, .2, 110), A(-.55, 0, .3, 190), A(.55, 0, .3, 190); t = s.point(p+[w*.4, 0, -1.6*k], 180); u, v = s.point(p+[w, -k, -2.7*k], 240), s.point(p+[w, k, -2.7*k], 170)
        for x, y in ((top, l), (top, r), (low, l), (low, r)): s.face(nose, x, y, a, p); s.face(t, x, y, b if x == low else a, p)
        s.face(t, u, v, b); s.face(t, v, u, b)
    return s
