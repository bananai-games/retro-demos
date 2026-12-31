"""What more than one scene uses: the anglerfish's airship, cars, motorbikes, gears, the big signs."""
from director import *; from town import lathe, box
METAL, PLAIN_, SHINY = Way(LIT | WET, 'metal'), Way(LIT), Way(LIT | WET)
def pipe(P, R, how, c=(255, 255, 255), n=8, k=1/60):
    """A tube along the points P, as wide as R says at each."""
    m = Mesh(); P = [V(*p) for p in P]; R = R if hasattr(R, '__len__') else [R]*len(P); K, l = [], 0; up = V(0, 1, .01)
    for i, p in enumerate(P):
        d = norm(P[min(i+1, len(P)-1)]-P[max(i-1, 0)]); a = np.cross(up, d); a = norm(a) if np.linalg.norm(a) > .05 else V(1, 0, 0); b = np.cross(d, a); l += np.linalg.norm(p-P[i-1])*k if i else 0; K.append([m.point(p+(a*np.cos(q)+b*np.sin(q))*R[i], c, (j/n, l)) for j, q in enumerate(np.linspace(0, 2*np.pi, n+1))])
    for A, B in zip(K, K[1:]): [m.four(A[j], A[j+1], B[j+1], B[j], how) for j in range(n)]
    return m
def hull(Z, how, c, n=14, power=.62):
    """A body lengthwise: at each z, how wide, from what height to what height; how: the paint; round, but not quite."""
    m = Mesh(); K = []; e = lambda x: np.sign(x)*abs(x)**power
    for z, w, y0, y1, *q in Z: C = q[0] if q else c; K.append([m.point((w*e(np.sin(a)), (y0+y1)/2+(y1-y0)/2*e(-np.cos(a)), z), C, (j/n, z/200)) for j, a in enumerate(np.linspace(0, 2*np.pi, n+1))])
    for A, B in zip(K, K[1:]): [m.four(A[j], A[j+1], B[j+1], B[j], how) for j in range(n)]
    for k, f in ((K[0], -1), (K[-1], 1)): o = m.point(np.mean([m.v[i] for i in k[:-1]], 0), c); [m.face(*((o, k[j], k[j+1]) if f > 0 else (o, k[j+1], k[j])), how) for j in range(n)]
    return m
def gear(r, teeth, thick, how, c=(255, 255, 255), hole=.18, spokes=0, k=1/220):
    """Flat on the ground, round y, half of `thick` above it: teeth, a rim, a disc or some spokes, a hub."""
    m = Mesh(); N = teeth*4; A = np.arange(N+1)*2*np.pi/N; R = np.array([r*(1.10 if i % 4 in (1, 2) else .94) for i in range(N+1)]); h = thick/2; p = lambda q, a, y: (np.sin(a)*q, y, np.cos(a)*q); uv = lambda q, a: (np.sin(a)*q*k, np.cos(a)*q*k)
    for i in range(N): m.quad([p(R[i], A[i], -h), p(R[i+1], A[i+1], -h), p(R[i+1], A[i+1], h), p(R[i], A[i], h)], how, c, ((A[i]*r*k, h*2*k), (A[i+1]*r*k, h*2*k), (A[i+1]*r*k, 0), (A[i]*r*k, 0)))
    def ring(q0, q1, y, f, col=c):
        for i in range(N):
            P = [(q0(i), A[i]), (q0(i+1), A[i+1]), (q1(i+1), A[i+1]), (q1(i), A[i])]; P = P if f > 0 else P[::-1]; m.quad([p(q, a, y) for q, a in P][::-1], how, col, [uv(q, a) for q, a in P][::-1])
    f_ = lambda q: (lambda i: q*r); full = lambda i: R[i % N]
    def wall(q, y0, y1, f): 
        for i in range(0, N, 2): a, b = (A[i], A[min(i+2, N)])[::f]; m.quad([p(q*r, a, y0), p(q*r, b, y0), p(q*r, b, y1), p(q*r, a, y1)], how, c, ((a*q*r*k, (y1-y0)*k), (b*q*r*k, (y1-y0)*k), (b*q*r*k, 0), (a*q*r*k, 0)))
    inner = .72 if spokes else hole
    for y, f in ((h, 1), (-h, -1)): ring(f_(.80), full, y, f); ring(f_(inner), f_(.80), y-f*h*(0 if spokes else .4), f); ring(f_(.01), f_(hole+.06), y+f*h*.5, f)
    not spokes and [wall(.80, y0, y1, -1) for y0, y1 in ((h*.6, h), (-h, -h*.6))]; spokes and wall(.72, -h, h, -1); wall(hole+.06, -h*1.5, h*1.5, 1)
    for i in range(spokes): b = Mesh(); box(b, (-r*.07, -h*.7, r*hole), (r*.07, h*.7, r*.74), how, c, k); box(b, (-r*.07, -h*.71, r*hole), (r*.07, -h*.7, r*.74), how, c, k); m.add(b, R=rot(0, round(1024*i/spokes)))
    return m
def upright(m): return Mesh().add(m, R=np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]))
def shared(S):
    B = Way(LIT, 'planks'); GOLD_ = (255, 206, 120); m = Mesh(); m.add(hull([(-70, 14, -96, -70), (-56, 30, -104, -64), (10, 36, -108, -64), (56, 30, -104, -64), (74, 10, -92, -70)], B, (214, 150, 110)))
    for z in (-46, 0, 46): [m.add(lathe([(.5, 6), (7, 6), (10, 0)], 10, Way(NOFOG), [(255, 236, 170)]*2+[(160, 110, 60)]), V(35*f, -84, z), rot(0, 0, -256*f)) for f in (1, -1)]; m.add(lathe([(3, -70), (3, -30)], 5, METAL, GOLD_), V(24, 0, z)); m.add(lathe([(3, -70), (3, -30)], 5, METAL, GOLD_), V(-24, 0, z))
    for f in (1, -1): m.add(pipe([(26*f, -84, -50), (58*f, -78, -70)], 5, METAL, GOLD_)); m.add(lathe([(.5, -16), (11, -10), (13, 8), (8, 18), (.5, 20)], 10, METAL, GOLD_), V(58*f, -78, -76), rot(256))
    S['SHIP'] = m; m = Mesh()
    for i in range(4): b = Mesh(); P = [(-5, 6, 1), (5, 6, -2), (9, 34, -4), (-6, 36, 4)]; b.quad(P, SHINY, (255, 120, 120)); b.quad(P[::-1], SHINY, (200, 80, 90)); m.add(b, R=rot(0, 0, 256*i))
    S['PROP'] = m
def airship(s, at, X, k, w, mouth=None):
    """The one who steals the light; gives back where its own is."""
    who(s, 'boss', at, X, k, swing(w*3) if mouth is None else mouth, 9000); s.put('SHIP', at, X, k)
    for f in (1, -1): s.put('PROP', at+X@V(58*f, -78, -98)*k, X@rot(0, 0, w*2600*f), k)
    return at+X@LURE*k
def stream(s, a, b, w, c, many=7, size=1.1, fat=255, bow=160, late=0.):
    """Light that is drawn from a to b in drops."""
    a, b = V(*a), V(*b); o = norm(np.cross(b-a, (0, 1, .2)))*bow
    for i in range(many): u = (w*1.1+i/many+late) % 1; q = u*u*(3-2*u); s.glow(a+(b-a)*q+(o*np.sin(3.1416*q)+V(0, bow*.5*np.sin(3.1416*q), 0))*np.sin(i*2.4+late*9), size*(1.25-.7*u), c, fat*min(1, u*6, (1-u)*6))
