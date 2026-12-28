"""The anglerfish and the axolotl as solids: corners and faces, made for the Mega Drive's demo.
A face is (corners, first shade, how many shades and how near, seen from both sides, which way it looks)."""
import math, numpy as np
class Mesh:
    def __init__(s): s.v = []; s.f = []
    def p(s, *q): s.v.append(q); return len(s.v)-1
    def face(s, c, ink, shades, both=0, bias=0, out=None):
        """out: a point inside, or a way to look, that says which side is the outer one"""
        a, b, d = (np.array(s.v[i], float) for i in (c[0], c[1], c[-1])); n = np.cross(b-a, d-a); m = np.mean([s.v[i] for i in c], 0)
        if out is not None and np.dot(n, m-np.array(out)) < 0: c = c[::-1]; n = -n
        n = n/max(1e-6, np.linalg.norm(n))*127; s.f.append((c, ink, shades | bias << 4, both, np.round(n).astype(int)))
    def rings(s, rs, n, ink, shades, inside, ends=(1, 1), turn=0.):
        """rings of (centre, rx, ry) along z, joined"""
        R = [[s.p(cx+rx*math.cos((k+turn)*2*math.pi/n), cy+ry*math.sin((k+turn)*2*math.pi/n), z) for k in range(n)] for (cx, cy, z), rx, ry in rs]
        for i in range(len(R)-1):
            for k in range(n): s.face([R[i][k], R[i][(k+1) % n], R[i+1][(k+1) % n], R[i+1][k]], ink(i, k) if callable(ink) else ink, shades, 0, 0, inside)
        return R
    def disc(s, at, ax, ay, n, ink, shades, bias, out, turn=0.): c = [s.p(*(np.array(at)+np.array(ax)*math.cos((k+turn)*2*math.pi/n)+np.array(ay)*math.sin((k+turn)*2*math.pi/n))) for k in range(n)]; [s.face(q, ink, shades, 0, bias, out) for q in ([c[:4], [c[0], c[3], c[4], c[5]]] if n == 6 else [c])]
def fish():
    m = Mesh(); n = 10; R = m.rings([((0, -14, 50), 38, 25), ((0, 0, 30), 58, 54), ((0, 3, 4), 66, 63), ((0, 3, -24), 56, 54), ((0, 2, -50), 34, 34), ((0, 0, -68), 12, 14)], n, 1, 5, (0, 0, -10), turn=.5)
    m.face(R[-1][:4], 1, 5, 0, 0, (0, 0, 0)); back = m.p(0, -14, 14)
    for k in range(n):
        a, b = R[0][k], R[0][(k+1) % n]; m.face([a, b, back], 9, 1, 0, 0, (0, -16, -100)); va, vb = np.array(m.v[a]), np.array(m.v[b]); mid = (va+vb)/2; tip = mid+(np.array((0, -14, 46))-mid)*(.3 if k % 2 else .46)+np.array((0, 0, 6)); q = m.p(*tip); m.face([a, b, q], 10, 2, 1, 3)
    for s in (-1, 1):
        m.disc((s*27, 44, 42), (15, -s*3, -s*5), (0, 13, -11), 6, 10, 2, 5, (0, 0, 0)); m.disc((s*24, 43, 48), (7, 0, -s*2), (0, 7, -5), 6, 12, 1, 8, (0, 0, 0))
        a = [m.p(s*10, 52, 49), m.p(s*44, 66, 33), m.p(s*42, 58, 39), m.p(s*10, 44, 53)]; m.face(a, 12, 1, 1, 10)
        a = [m.p(s*60, 6, 6), m.p(s*98, 34, -20), m.p(s*104, 2, -34), m.p(s*60, -14, -8)]; m.face(a, 6, 3, 1)
    a = [m.p(0, 62, 14), m.p(0, 92, -10), m.p(0, 84, -40), m.p(0, 50, -34)]; m.face(a, 6, 3, 1)
    a = [m.p(0, 0, -62), m.p(0, 52, -100), m.p(0, 20, -92)]; m.face(a, 6, 3, 1); b = [m.p(0, 0, -64), m.p(0, 18, -92), m.p(0, -44, -100)]; m.face(b, 6, 3, 1)
    a = [m.p(-2, 62, 24), m.p(2, 62, 24), m.p(2, 92, 38), m.p(-2, 92, 38)]; m.face(a, 7, 2, 1); b = [m.p(-2, 92, 38), m.p(2, 92, 38), m.p(2, 86, 60), m.p(-2, 86, 60)]; m.face(b, 7, 2, 1)
    c = np.array((0, 82, 68)); o = [m.p(*(c+np.array(d)*11)) for d in ((1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (0, 1, 0), (0, -1, 0))]
    for k in range(4): m.face([o[k], o[(k+1) % 4], o[4]], 13, 3, 0, 1, c); m.face([o[k], o[(k+1) % 4], o[5]], 13, 3, 0, 1, c)
    return m
def ball(m, c, r, rows, n, ink, shades, turn=0.):
    rs = []
    for i in range(rows): a = math.pi*(i+.55)/(rows+.1)-math.pi/2; rs.append(((c[0], c[1], c[2]+r[2]*math.sin(a)), r[0]*math.cos(a), r[1]*math.cos(a)))
    R = m.rings(rs, n, ink, shades, c, turn=turn)
    for q in (R[0], R[-1]): m.face(q[:4], ink(0, 0) if callable(ink) else ink, shades, 0, 0, c); m.face([q[0], *q[3:6]], ink(0, 0) if callable(ink) else ink, shades, 0, 0, c); n > 6 and m.face([q[0], *q[5:8]], ink(0, 0) if callable(ink) else ink, shades, 0, 0, c)
def axolotl():
    m = Mesh(); ball(m, (0, 26, 4), (46, 34, 34), 5, 8, 1, 5, .5); ball(m, (0, -24, -4), (24, 26, 20), 4, 6, 1, 5)
    for s in (-1, 1):
        for y0, y1, x1, w in ((44, 74, 72, 8), (28, 34, 86, 8), (12, -4, 74, 7)): a = [m.p(s*38, y0+w, -6), m.p(s*x1, y1+w*.4, -20), m.p(s*(x1-3), y1-w*.6, -20), m.p(s*38, y0-w, -6)]; m.face(a, 6, 3, 1)
        m.disc((s*21, 30, 36), (6, 0, -s*3), (0, 8, 1), 6, 9, 1, 6, (0, 26, 4)); a = [m.p(s*21-3, 37, 39), m.p(s*21+1, 37, 39), m.p(s*21-1, 32, 40)]; m.face(a, 11, 1, 1, 9)
        a = [m.p(s*20, -20, 8), m.p(s*42, -34, 14), m.p(s*38, -42, 14), m.p(s*18, -34, 8)]; m.face(a, 1, 5, 1, 1)
        a = [m.p(s*6, -44, 8), m.p(s*18, -44, 8), m.p(s*20, -60, 14), m.p(s*5, -60, 14)]; m.face(a, 1, 5, 1, 1)
    a = [m.p(-9, 17, 37), m.p(9, 17, 37), m.p(5, 12, 36), m.p(-5, 12, 36)]; m.face(a, 9, 1, 1, 6)
    m.disc((0, -24, 17), (13, 0, 0), (0, 17, 0), 6, 10, 2, 3, (0, -24, -4)); a = [m.p(0, -30, -20), m.p(0, -6, -44), m.p(0, -26, -72), m.p(0, -42, -40)]; m.face(a, 6, 3, 1)
    k = 6; up = [m.p(88*math.cos(q), -61, 26*math.sin(q)) for q in (0, 1., 2.14, 3.14, 4.14, 5.28)]; dn = [m.p(84*math.cos(q), -69, 22*math.sin(q)) for q in (0, 1., 2.14, 3.14, 4.14, 5.28)]; c = (0, -65, 0)
    for r, ink in ((up, 13), (dn, 12)): m.face(r[:4], ink, 2, 0, 0, c); m.face([r[0], *r[3:]], ink, 2, 0, 0, c)
    for i in range(k): m.face([up[i], up[(i+1) % k], dn[(i+1) % k], dn[i]], 12, 2, 0, 0, c)
    return m
FISH = [(0, 0, 0), (1, 0, 3), (1, 0, 5), (2, 1, 6), (3, 2, 7), (4, 4, 7), (4, 1, 4), (6, 2, 5), (7, 5, 7), (1, 0, 2), (5, 5, 6), (7, 7, 7), (1, 0, 2), (5, 4, 1), (7, 6, 2), (7, 7, 5)]
AXO = [(0, 0, 0), (4, 1, 3), (5, 2, 4), (6, 3, 4), (7, 4, 5), (7, 5, 6), (4, 0, 2), (6, 1, 3), (7, 2, 3), (1, 0, 1), (5, 5, 6), (7, 7, 7), (5, 2, 0), (7, 4, 0), (7, 6, 1), (7, 7, 3)]
