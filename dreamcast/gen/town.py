"""What the town is built from: houses with their roofs, awnings, chimneys, trees, boats; and what throws their shadow."""
from kit import *
WALL, ROOF, PAVE, BRICK = Way(SHADED, 'plaster', 'plaster^'), Way(SHADED, 'tiles', 'tiles^'), Way(SHADED, 'stones', 'stones^'), Way(SHADED, 'bricks', 'bricks^')
WOOD, OPEN, STRIPE, LEAF = Way(SHADED, 'planks'), Way(SHADED | NOMIP*0, 'openings'), Way(SHADED | TWOSIDED, 'stripes'), Way(SHADED, 'leaves')
def lathe(prof, N, how, c=(255, 255, 255), k=(1, 1)):
    A = np.arange(N+1)*2*np.pi/N; m = Mesh(); C = c if isinstance(c, list) else [c]*len(prof); L = np.cumsum([0]+[np.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(prof, prof[1:])]); m.grid([[V(np.cos(-a)*r, y, np.sin(-a)*r) for a in A] for r, y in prof], [[q]*(N+1) for q in C], [[(j/N*k[0], -l*k[1]) for j in range(N+1)] for l in L], how); return m.shine()
def cloth_of(w, h, how, c=(255, 255, 255), nx=8, ny=6):
    """A sheet that hangs from its upper side; how far down says how much the wind takes it."""
    m = Mesh(); m.grid([[V((i/nx-.5)*w, -j/ny*h, 0) for i in range(nx+1)] for j in range(ny, -1, -1)], [[c]*(nx+1)]*(ny+1), [[(i/nx, j/ny) for i in range(nx+1)] for j in range(ny, -1, -1)], how); m.n = [V(0, 0, 1)]*len(m.v); return m
def box(m, a, b, how, c=(255, 255, 255), k=1/200, skip=()):
    (x0, y0, z0), (x1, y1, z1) = a, b; w, h, d = (x1-x0)*k, (y1-y0)*k, (z1-z0)*k; T = lambda w, h: ((0, h), (w, h), (w, 0), (0, 0))
    for n, P, t in (('+z', ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), T(w, h)), ('-z', ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)), T(w, h)), ('+x', ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)), T(d, h)), ('-x', ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)), T(d, h)), ('+y', ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)), T(w, d))):
        if n not in skip: m.quad(P, how, c, t)
def windows(m, a, b, side, rng, y0, y1, pic, story=190, wide=170):
    """Rows of them on one wall."""
    (x0, _, z0), (x1, _, z1) = a, b; along = (x1-x0) if side in ('+z', '-z') else (z1-z0); n = int(along//wide); e = 1.5; u, v = {'+z': (V(1, 0, 0), V(x0, 0, z1+e)), '-z': (V(-1, 0, 0), V(x1, 0, z0-e)), '+x': (V(0, 0, -1), V(x1+e, 0, z1)), '-x': (V(0, 0, 1), V(x0-e, 0, z0))}[side]
    for r in range(int((y1-y0)//story)):
        for i in range(n):
            if rng.random() < .16: continue
            p = v+u*(i+.5)*along/n+V(0, y0+r*story+52, 0); w, h = 47, 104; m.quad([p-u*w, p+u*w, p+u*w+V(0, h, 0), p-u*w+V(0, h, 0)], OPEN, (255, 255, 255), [((q+pic[0])/2+(.004 if q == 0 else -.004), (t+pic[1])/2+(.004 if t == 0 else -.004)) for q, t in ((0, 1), (1, 1), (1, 0), (0, 0))])
def house(x, z0, z1, wide, y0, y1, kind, colour, seed, rich=True, faces=('+z', '-z', '+x', '-x')):
    """Walls from y0 to y1 and a roof: 'flat' (a terrace), 'along' (its ridge goes with z), 'across'. Returns the mesh and its hull."""
    m = Mesh(); r = np.random.default_rng(seed); x0, x1 = x-wide/2, x+wide/2; a, b = (x0, y0, z0), (x1, y1, z1); shade = tuple(c*.86 for c in colour); pic = [(0, 0), (1, 0), (0, 1)][r.integers(3)]
    box(m, a, b, WALL, colour, skip=('+y',))
    for s in faces: windows(m, a, b, s, r, y0, y1, pic)
    if kind == 'flat':
        t, e = 16, 13; box(m, (x0, y1-2, z0), (x1, y1, z1), PAVE, skip=('+z', '-z', '+x', '-x'))
        for p, q in (((x0-e, y1-30, z0-e), (x0+t, y1+34, z1+e)), ((x1-t, y1-30, z0-e), (x1+e, y1+34, z1+e))): box(m, p, q, WALL, (250, 240, 224))
        H = ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], [(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])
    else:
        o = 26; up = (wide if kind == 'along' else z1-z0)*.30; k = 1/210
        if kind == 'along':
            xm = (x0+x1)/2; s = np.hypot(wide/2+o, up*(1+2*o/wide)); lo = y1-up*2*o/wide; n = max(2, int((z1-z0)//400)+1); Z = np.linspace(z0-o, z1+o, n+1)
            for p, q in zip(Z, Z[1:]):
                m.quad([(x1+o, lo, q), (x1+o, lo, p), (xm, y1+up, p), (xm, y1+up, q)], ROOF, (255, 255, 255), [(q*-k, s*k), (p*-k, s*k), (p*-k, 0), (q*-k, 0)]); m.quad([(x0-o, lo, p), (x0-o, lo, q), (xm, y1+up, q), (xm, y1+up, p)], ROOF, (255, 255, 255), [(p*k, s*k), (q*k, s*k), (q*k, 0), (p*k, 0)])
            for z, f in ((z1, 1), (z0, -1)): i = [m.point(p, colour, ((p[0]-x0)/200, -p[1]/200), V(0, 0, f)) for p in ((x0, y1, z), (x1, y1, z), (xm, y1+up, z))]; m.face(*(i if f > 0 else i[::-1]), WALL)
            R = [(xm, y1+up, z0), (xm, y1+up, z1)]; box(m, (xm-9, y1+up-5, z0-o), (xm+9, y1+up+9, z1+o), Way(SHADED), (214, 116, 78), skip=('+z', '-z'))
            T = [(0, 1, 2), (0, 2, 3), (0, 1, 8), (0, 8, 4), (1, 5, 8), (3, 2, 9), (2, 6, 9), (3, 9, 7), (4, 8, 9), (4, 9, 7), (5, 9, 8), (5, 6, 9), (1, 2, 6), (1, 6, 5), (3, 0, 4), (3, 4, 7)]
        else:
            zm = (z0+z1)/2; d = z1-z0; s = np.hypot(d/2+o, up*(1+2*o/d)); lo = y1-up*2*o/d; n = max(2, int(wide//400)+1); X = np.linspace(x0-o, x1+o, n+1)
            for p, q in zip(X, X[1:]):
                m.quad([(p, lo, z1+o), (q, lo, z1+o), (q, y1+up, zm), (p, y1+up, zm)], ROOF, (255, 255, 255), [(p*k, s*k), (q*k, s*k), (q*k, 0), (p*k, 0)]); m.quad([(q, lo, z0-o), (p, lo, z0-o), (p, y1+up, zm), (q, y1+up, zm)], ROOF, (255, 255, 255), [(-q*k, s*k), (-p*k, s*k), (-p*k, 0), (-q*k, 0)])
            for xx, f in ((x1, 1), (x0, -1)): i = [m.point(p, colour, (p[2]/200, -p[1]/200), V(f, 0, 0)) for p in ((xx, y1, z1), (xx, y1, z0), (xx, y1+up, zm))]; m.face(*(i if f > 0 else i[::-1]), WALL)
            R = [(x0, y1+up, zm), (x1, y1+up, zm)]; box(m, (x0-o, y1+up-5, zm-9), (x1+o, y1+up+9, zm+9), Way(SHADED), (214, 116, 78), skip=('+x', '-x'))
            T = [(0, 1, 2), (0, 2, 3), (0, 4, 8), (0, 8, 3), (3, 8, 7), (1, 9, 5), (1, 2, 9), (2, 6, 9), (4, 5, 9), (4, 9, 8), (7, 8, 9), (7, 9, 6), (0, 1, 5), (0, 5, 4), (3, 7, 6), (3, 6, 2)]
        H = ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), *R], T)
        if rich and wide > 260:
            cx, cz = (x+wide*.26, z0+(z1-z0)*r.uniform(.2, .35)); cy = y1+up*(1-abs(cx-x)/(wide/2)) if kind == 'along' else y1+up*(1-abs(cz-(z0+z1)/2)/((z1-z0)/2)); box(m, (cx-20, cy-40, cz-20), (cx+20, cy+52, cz+20), BRICK); box(m, (cx-26, cy+52, cz-26), (cx+26, cy+62, cz+26), Way(SHADED), (214, 116, 78))
    return m, H
def tower(x, z, y0, high, r=95):
    """A bell tower, with a dome."""
    m = Mesh(); box(m, (x-r, y0, z-r), (x+r, y0+high, z+r), BRICK, (255, 246, 230)); box(m, (x-r-14, y0+high, z-r-14), (x+r+14, y0+high+20, z+r+14), WALL, (255, 244, 224)); y = y0+high+20
    for i in (-1, 1):
        for j in (-1, 1): box(m, (x+i*(r-14)-16, y, z+j*(r-14)-16), (x+i*(r-14)+16, y+130, z+j*(r-14)+16), WALL, (255, 244, 224))
    box(m, (x-r-10, y+130, z-r-10), (x+r+10, y+150, z+r+10), WALL, (255, 244, 224)); m.add(lathe([(r*.95, 0), (r*.92, 40), (r*.7, 84), (r*.36, 112), (4, 124)], 16, Way(SHADED, 'tiles', 'tiles^'), k=(6, 1/210)), V(x, y+150, z)); m.add(lathe([(26, 0), (24, 26), (12, 46), (2, 50)], 12, Way(SHADED), (226, 170, 70)), V(x, y+62, z)); m.add(lathe([(3, 0), (3, 60), (.5, 62)], 5, Way(SHADED), (120, 90, 70)), V(x, y+272, z))
    t = y+230; v = [(x-r, y0, z-r), (x+r, y0, z-r), (x+r, y0, z+r), (x-r, y0, z+r), (x-r, t, z-r), (x+r, t, z-r), (x+r, t, z+r), (x-r, t, z+r)]; return m, (v, [(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])
def cypress(h=300, r=44): return lathe([(5, 0), (7, 20), (r, 48), (r*.95, h*.35), (r*.62, h*.7), (r*.25, h*.92), (1, h)], 9, LEAF, [(90, 70, 60), (90, 70, 60)]+[(255, 255, 255)]*5, (3, 1/90))
def boat(colour=(236, 92, 80)):
    """A wooden boat, along z, its bow towards -z."""
    m = Mesh(); S = np.linspace(0, 1, 13); w = lambda s: 78*np.sin(np.pi*min(1, .22+s*.78))**.7*(1 if s > .02 else .0)+1; y = lambda s: 46+34*(1-s)**3+10*s**3; Z = lambda s: -190+360*s; how = Way(LIT, 'planks'); white = (250, 244, 232)
    for q, c in ((0, colour), (1, white)):
        for f in (-1, 1):
            if q == 0: P = [[V(f*w(s)*k, -34+(y(s)-12+34)*h, Z(s)) for s in S] for k, h in ((.25, 0), (.72, .28), (.95, .65), (1, 1))]
            else: P = [[V(f*(w(s)+4), y(s)-12, Z(s)) for s in S], [V(f*(w(s)+4), y(s)+4, Z(s)) for s in S], [V(f*(w(s)-5), y(s)+4, Z(s)) for s in S], [V(f*(w(s)*.8), 4, Z(s)) for s in S]]
            m.grid(P if f > 0 else [r[::-1] for r in P], [[c]*13]*4, [[(j/3, i*4/12) for i in range(13)] for j in range(4)], how)
    m.grid([[V(-w(s)*.86, 6, Z(s)) for s in S[::-1]], [V(w(s)*.86, 6, Z(s)) for s in S[::-1]]], [[(226, 190, 150)]*13]*2, [[(0, s*3) for s in S], [(1, s*3) for s in S]], how); m.add(lathe([(6, 0), (5, 380), (1, 384)], 8, how, (230, 190, 140)), V(0, 6, 110)); return m.shine()
def sail(h=330, w=170, how=Way(LIT | WAVE | TWOSIDED, 'cloth'), c=(255, 244, 226)):
    m = Mesh(); n = 7; K = [[m.point(V(0, h*(1-j/n), 0)+V(0, 0, w*(j/n)*i/n)+V(26*np.sin(np.pi*i/n)*np.sin(np.pi*j/n), 0, 0), c, (i/n, .02+.12*np.sin(np.pi*i/n)*j/n)) for i in range(n+1)] for j in range(n+1)]; [m.four(a[i], b[i], b[i+1], a[i+1], how) for a, b in zip(K, K[1:]) for i in range(n)]; return m.shine()
def gull(k=0):
    """Two poses: wings up and wings down; k: 1 for who is far, with fewer faces."""
    o = []; how = Way(LIT | TWOSIDED); W, G, K, Y = (250, 250, 248), (190, 198, 212), (60, 62, 74), (255, 178, 60)
    for up in (1, -1):
        m = Mesh(); b = lathe([(.5, -34), (9, -18), (11.5, 4), (6, 24), (.2, 46)], 7-3*k, how, [W]*5); m.add(b, R=rot(256)@np.eye(3)); m.add(lathe([(.4, -8), (7, -2), (6, 5), (.4, 9)], 6-2*k, how, W), V(0, 5, -32)); m.add(lathe([(2.6, 0), (.2, 12)], 4-k, how, Y), V(0, 4, -39), rot(-256)); 
        for f in (-1, 1):
            P = [(0, 0), (30, 13*up), (58, 11*up-3), (92, -2*up-6)]; C = [13, 14, 10, 2]; K0 = [[m.point(V(f*(6+x), 4+y+(2.5 if j == 1 else 0), z+(j-1)*c+(x*.10)), q if j < 2 else G) for j in range(3)] for (x, y), c, z, q in zip(P, C, (0, -4, 2, 16), (W, W, G, K))]
            for a, b_ in zip(K0, K0[1:]): [m.four(a[j], b_[j], b_[j+1], a[j+1], how) for j in range(2)]
            for e in (-1, 1)[2*k:]: m.add(lathe([(.2, -1.8), (1.8, 0), (.2, 1.8)], 3, how, K), V(e*6.2, 7, -35))
        o.append(m.shine())
    return o
