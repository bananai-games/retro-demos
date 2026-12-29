"""The other scenes' places: the tunnel, the drowned city, the abyss, the crystals, the stage of the feast."""
import numpy as np
from kit import *
import world
R = np.random.default_rng(21)
def box(s, a, b, m, lit=(150, 210, 90)):
    """From corner a to corner b: light on its sides, top and bottom."""
    a, b = np.array(a, float), np.array(b, float); o = (a+b)/2
    for ax in range(3):
        for side in (0, 1):
            if ax == 1 and side: continue                       # nobody sees a bottom
            c = [np.where(np.arange(3) == ax, (a, b)[side], [a[k] if not u[k] else b[k] for k in range(3)]) for u in (np.insert([p, q], ax, 0) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1)))]
            l = lit[1] if ax == 1 else lit[0]*(1 if ax == 0 and side == 0 else .72 if ax == 2 else .5); i = [s.point(p, l*(1.12 if p[1] < o[1] else .8)) for p in c]; s.face(i[0], i[1], i[2], m, o); s.face(i[0], i[2], i[3], m, o)
def prism(s, at, r0, r1, h, m, n=8, light=(70, 220), top=False):
    lo, hi = [], []; o = (at[0], at[1]-h/2, at[2])
    for q in range(n): a = (q+.5)/n*6.283; e = np.cos(a), np.sin(a); l = light[0]+(light[1]-light[0])*(.5-.5*np.cos(a+.9)); lo.append(s.point((at[0]+e[0]*r0, at[1], at[2]+e[1]*r0), l*.7)); hi.append(s.point((at[0]+e[0]*r1, at[1]-h, at[2]+e[1]*r1), l))
    for q in range(n): j = (q+1) % n; s.face(lo[q], lo[j], hi[j], m, o); s.face(lo[q], hi[j], hi[q], m, o)
    if top: c = s.point((at[0], at[1]-h, at[2]), light[1]); [s.face(hi[q], hi[(q+1) % n], c, m, o) for q in range(n)]
def shard(s, at, d, r, h, c):
    """A crystal: five sides to a point, along d, shining by itself."""
    m = paint(c, True); d = np.array(d, float)/np.linalg.norm(d); u = np.cross(d, [.3, .9, .2]); u /= np.linalg.norm(u); w = np.cross(d, u); at = np.array(at, float); B = [s.point(at+(u*np.cos(a)+w*np.sin(a))*r, 130+80*np.cos(a)) for a in np.arange(5)*1.2566]; t = s.point(at+d*h, 250)
    for k in range(5): s.face(B[k], B[(k+1) % 5], t, m, at+d*h*.3)
# ---- the tunnel
def bore(z): return 300*np.sin(z/1500)+120*np.sin(z/640), 170*np.sin(z/1900)+50*np.sin(z/530)
RING, SIDES, FIRST = 200, 10, -9400
def tunnel():
    N, F = [], []; n = 96; rough = R.normal(size=(n+1, SIDES)); hue = [(110, 70, 190), (70, 80, 200), (150, 70, 160), (60, 110, 190)]; GEM = [(80, 255, 230), (255, 110, 220), (255, 200, 80), (140, 130, 255)]
    def at(r, k): z = FIRST+r*RING; x, y = bore(z); a = (k+.5)/SIDES*6.283; q = 330*(1+.13*rough[r, k])*(1.12 if k in (0, 4, 5, 9) else 1); return np.array([x+q*np.cos(a), y+q*.86*np.sin(a), z+rough[r, (k+3) % SIDES]*16])
    for c in range(n//3):
        z = FIRST+c*3*RING; o = np.array([*map(round, bore(z)), z], float)
        for far, out in ((0, N), (1, F)):
            s = Solid(); G = [0, 3] if far else [0, 1, 2, 3]
            for g in G:
                for k in range(SIDES): s.point(at(c*3+g, k)-o+[0, 0, 10*(g == 3)], 52+13*rough[c*3+g, k]+(22 if k in (1, 2, 3) else 0))
            for g in range(len(G)-1):
                for k in range(SIDES):
                    a, b = g*SIDES+k, g*SIDES+(k+1) % SIDES; m = paint(hue[int(abs(rough[c*3+g, k])*2) % 4]); inn = np.mean(s.v[g*SIDES:(g+2)*SIDES], axis=0)
                    for q in ((a, b, b+SIDES), (a, b+SIDES, a+SIDES)): s.face(*q, m, inn); i, j, k2, mm = s.f[-1]; s.f[-1] = (i, k2, j, mm)
            if not far:
                for _ in range(2):
                    g, k = R.integers(0, 3), R.integers(0, SIDES); p = np.array(s.v[g*SIDES+k]); mid = np.append(np.array(bore(z+g*RING))-o[:2], g*RING); C = GEM[(c//3) % 4]
                    for _ in range(2): shard(s, p+R.normal(size=3)*22, norm3(mid-p)+R.normal(size=3)*.35, R.uniform(16, 26), R.uniform(70, 130), C)
            out.append((s, o))
    return N, F
def norm3(v): return v/np.linalg.norm(v)
# ---- the drowned city
HALL = 480; STONE, WARM, MOSS, GOLD = (235, 215, 180), (250, 190, 140), (110, 190, 150), (255, 200, 70)
def city(n=17):
    N, F = [], []; tile = [(90, 190, 200), (225, 205, 165), (70, 150, 190), (240, 190, 130)]
    for c in range(n):
        o = np.array([0, 250, c*HALL], float); q = np.random.default_rng(c)
        for far, out in ((0, N), (1, F)):
            s = Solid(); X = [-900, -330, 0, 330, 900]; Z = [0, HALL] if far else [0, HALL/2, HALL]
            for z in Z:
                for x in X: s.point((x, 0 if abs(x) < 400 else 50*np.sin(c*1.3+z/160+x), z+8*(z == HALL)), 215-55*abs(x)/900+26*np.sin(x*.7+(z/HALL+c)*2.2))
            for r in range(len(Z)-1):
                for k in range(4):
                    a = r*5+k; m = paint(tile[(k+c+r) % 2 if k in (1, 2) else 2+(k+c) % 2])
                    s.face(a, a+1, a+6, m, (0, 500, 0)); s.face(a, a+6, a+5, m, (0, 500, 0))
            for side in (-1, 1):
                broken = q.random() < .22; h = 250+q.random()*120 if broken else 520; st = paint(STONE if (c+side) % 3 else WARM)
                if far: prism(s, (side*330, 0, HALL/2), 46, 42, h, st, 4)
                else:
                    prism(s, (side*330, 0, HALL/2), 48, 38, h, st, 6, top=broken)
                    if not broken: box(s, (side*330-58, -h-34, HALL/2-58), (side*330+58, -h, HALL/2+58), paint(GOLD))
                    if q.random() < .7: world.weed(s, np.array([side*(430+q.random()*200), 0, HALL*q.random()]), 190, (90, 220, 110))
                    else: world.ball(s, np.array([side*(430+q.random()*200), 0, HALL*q.random()]), 60, world.CORAL[c % 6])
            if c % 3 == 1: box(s, (-400, -620, HALL/2-50), (400, -554, HALL/2+50), paint(WARM), (170, 230, 90))
            out.append((s, o))
    return N, F
def shrine():
    """At the end of the way: steps, four columns, a sun."""
    s = Solid(); [box(s, (-620+90*k, -50*(k+1), 90*k), (620-90*k, -50*k, 700), paint((STONE, WARM)[k % 2])) for k in range(3)]
    for x in (-340, -130, 130, 340): prism(s, (x, -150, 330), 44, 38, 330, paint(STONE), 7)
    box(s, (-420, -540, 280), (420, -480, 560), paint(WARM)); a = [s.point((-440, -540, 285), 170), s.point((440, -540, 285), 150), s.point((0, -740, 285), 235)]; s.face(*a, paint(STONE), (0, -600, 900)); m = paint(GOLD, True); c = s.point((0, -615, 270), 250); w = [s.point((46*np.cos(k*.785), -615+46*np.sin(k*.785), 276), 180+50*(k % 2)) for k in range(8)]; [s.face(w[k], w[(k+1) % 8], c, m, (0, -615, 900)) for k in range(8)]; return s
# ---- the abyss
def spires():
    out = []
    for k in range(9): a = k*.698+.2; r = 900+R.uniform(-150, 200); s = Solid(); h = R.uniform(500, 1100); m = paint([(70, 80, 170), (100, 70, 170), (50, 110, 160)][k % 3]); prism(s, (0, 0, 0), 190, 120, h*.5, m, 6, (25, 100)); prism(s, (20, -h*.5, 0), 120, 26, h*.5, m, 6, (30, 120)); [shard(s, (R.uniform(-150, 150), -h*R.uniform(.1, .5), -110), R.normal(size=3)+[0, -1, -1], 20, 110, world.CORAL[(k+j) % 6]) for j in range(2)]; out.append((s, np.array([np.sin(a)*r, 620, np.cos(a)*r])))
    return out
# ---- the crystals: one net of 30x5 corners, closed both ways, that takes four shapes
def shape(k):
    t = np.arange(30)/30*2*np.pi
    if k == 0: c = np.stack([np.sin(t)+2*np.sin(2*t), np.cos(t)-2*np.cos(2*t), -np.sin(3*t)*1.15], 1)*62; r = np.full(30, 34.)
    elif k == 1: c = np.stack([np.cos(t), np.sin(t), 0*t], 1)*150; r = np.where(np.arange(30) % 3 == 0, 76, 34.)
    elif k == 2: q = 2+np.cos(5*t); c = np.stack([q*np.cos(2*t), q*np.sin(2*t), -np.sin(5*t)*1.3], 1)*62; r = np.full(30, 25.)
    else: q = 122+64*np.cos(5*t); c = np.stack([q*np.sin(t), -q*np.cos(t), 18*np.sin(10*t)], 1); r = np.full(30, 40.)+10*np.cos(5*t)
    T = np.roll(c, -1, 0)-np.roll(c, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array([.11, .17, .98]); A = np.cross(T, up); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(T, A)
    return np.array([[c[i]+(A[i]*np.cos(a)+B[i]*np.sin(a))*r[i] for a in np.arange(5)*1.2566] for i in range(30)]).reshape(-1, 3)
def crystal(a, b, k, hue=((255, 70, 170), (255, 170, 60), (90, 220, 255), (150, 110, 255), (90, 255, 170))):
    s = Solid(); V = shape(a)*(1-k)+shape(b)*k; s.v = [tuple(v) for v in V]; s.i = [0]*150; C = V.reshape(30, 5, 3).mean(1)
    for i in range(30):
        for j in range(5):
            p, q, u, w = i*5+j, i*5+(j+1) % 5, (i+1) % 30*5+(j+1) % 5, (i+1) % 30*5+j; m = paint(hue[i//3 % 5], True); s.f += [(p, u, q, m), (p, w, u, m)]
    A = np.array(s.v); f = s.f[0]; n = -np.cross(A[f[1]]-A[f[0]], A[f[2]]-A[f[0]])
    if np.dot(n, A[f[0]]-C[0]) < 0: s.f = [(x, z, y, m) for x, y, z, m in s.f]
    return s.shine()
def gem(c, r=26):
    s = Solid(); m = paint(c, True); V = [(0, -1.5, 0), (1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (0, 1.5, 0)]; [s.point(np.array(v)*r) for v in V]
    for k in range(4): a, b = 1+k, 1+(k+1) % 4; s.face(0, a, b, m, (0, 0, 0)); s.face(5, a, b, m, (0, 0, 0))
    return s.shine()
# ---- the feast
def stage():
    s = Solid(); G = [0, 330, 700, 1250]; m = [paint((240, 205, 150)), paint((215, 180, 150)), paint((90, 110, 200))]; c = s.point((0, 0, 0), 235); P = []
    for g, r in enumerate(G[1:]): P.append([s.point((r*np.sin(k*.5236), [0, 22, -60][g]+R.uniform(-1, 1)*[0, 14, 70][g], r*np.cos(k*.5236)), [215, 165, 90][g]+R.uniform(-18, 18)) for k in range(12)])
    for k in range(12):
        j = (k+1) % 12; s.face(c, P[0][k], P[0][j], m[0], (0, 900, 0))
        for g in (0, 1): s.face(P[g][k], P[g][j], P[g+1][j], m[g+1], (0, 900, 0)); s.face(P[g][k], P[g+1][j], P[g+1][k], m[g+1], (0, 900, 0))
    out = [(s, np.array([0, 250., 0]))]
    for k in range(5):
        a = k*1.2566+.63; s = Solid(); [world.tube(s, np.array([(q-1)*66, 0, R.uniform(-40, 40)]), R.uniform(20, 32), R.uniform(110, 260), world.CORAL[(k+q) % 6], (R.uniform(-25, 25), 0), 4) for q in range(2)]; out.append((s, np.array([np.sin(a)*760, 262., np.cos(a)*760])))
    return out
