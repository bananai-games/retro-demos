"""The friends from Axo Neon's own Blender models, as playstation/art/originals.py makes them, with four times the faces and
skins of 512 by 512: what a Dreamcast can carry. Writes assets/models/o-*.obj and assets/skin-*.png.

The enemies and the giants too, with four or five times the faces and skins of 256 or 512; each in two poses.

    blender -b --factory-startup --python art/originals.py -- pink blue gold plum crab kraken
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); t = open(HERE+'/../../playstation/art/originals.py', encoding='utf-8').read(); fine = lambda a: tuple(range(10, 91, 10))
def rep(a, b, n=1):
    global t
    assert t.count(a) == n, (a, t.count(a)); t = t.replace(a, b)
rep('SIDE, FINE = 64, 61, 128, 4', 'SIDE, FINE = 64, 61, 128, 8'); rep('im.scale(SIDE, SIDE)', 'im.scale(512, 512)', 2)
rep("['vt %d %d' % (round(min(SIDE-1, max(0, u))), round(min(SIDE-1, max(0, v)))) for u, v in s.t]", "['vt %.2f %.2f' % (min(SIDE-1, max(0, u)), min(SIDE-1, max(0, v))) for u, v in s.t]")
rep("'front', 14, (24, 46, 68, 90), (30, 60, 90)", "'front', 28, range(10, 91, 10), range(10, 91, 10)"); rep('1+14*3', '1+28*8')
rep("'front', 10, (32, 62, 90), (45, 90)", "'front', 20, range(15, 91, 15), range(15, 91, 15)")
rep("'front', 6, (50, 90), (50, 90)", "'front', 14, range(18, 91, 18), range(18, 91, 18)"); rep("'up', 8, (50, 90), (90,)", "'up', 14, range(18, 91, 18), range(30, 91, 30)")
rep("'side', 8, (50, 90), (50, 90)", "'side', 16, range(18, 91, 18), range(18, 91, 18)"); rep("'side', 8, (90,), (90,)", "'side', 14, range(30, 91, 30), range(30, 91, 30)")
rep("rim += [(x, -z) for x, z in rim[-2::-1]]", "rim += [(x, -z) for x, z in rim[-2::-1]]; rim = smooth(rim)"); rep('(.12, .5), .11', '[.04+.1*i for i in range(7)], .11')
rep('class Low:', '''def smooth(p, k=3):      # a round line through the same points
    n = len(p); o = []
    for i in range(n):
        a, b, c, d = (p[(i+j) % n] for j in (-1, 0, 1, 2))
        for q in range(k): u = q/k; o.append(tuple(.5*(2*b[z]+(c[z]-a[z])*u+(2*a[z]-5*b[z]+4*c[z]-d[z])*u*u+(3*b[z]-a[z]-3*c[z]+d[z])*u**3) for z in (0, 1)))
    return o
class Low:''')
# ---- the enemies and the giants
rep("'vt %d %d' % (round(min(SIDE-1, max(0, u))), round(min(SIDE-1, max(0, v)))) for u, v in low.t]", "'vt %.2f %.2f' % (min(SIDE-1, max(0, u)), min(SIDE-1, max(0, v))) for u, v in low.t]")
rep("'triangles')\n    im.scale(512, 512)", "'triangles')\n    k = 512 if name in ('boss', 'kingcrab', 'kraken', 'moray') else 256; im.scale(k, k)")
rep("(10, [30, 60, 90])); a = make(0)", "(18, range(15, 91, 15))); a = make(0)"); rep("seg=(12, [24, 46, 68, 90])", "seg=(24, range(10, 91, 10))", 2); rep("seg=(14, [22, 44, 66, 90])", "seg=(28, range(10, 91, 10))"); rep("seg=(12, [30, 60, 90])", "seg=(24, range(10, 91, 10))"); rep("seg=(10, [30, 60, 90])", "seg=(22, range(10, 91, 10))")
rep("else (8, [50, 90])", "else (14, range(18, 91, 18))"); rep("how.get('round', 4)", "2*how.get('round', 4)"); rep("4 if r[0] > .15 else 3)", "8 if r[0] > .15 else 6)"); rep("6 if s > .25 else 5 if s > .12 else 4, s > .17", "12 if s > .25 else 9 if s > .12 else 7, s > .17")
rep("((-1, -.55, .55, 1) if two else (-1, 0, 1))", "((-1, -.92, -.7, -.3, .3, .7, .92, 1) if two else (-1, -.75, 0, .75, 1))"); rep("*(1.08 if two else 1.12)", "*1.01")
rep('    P = [w[0] for w in whats]; R', """    k = 3; n = len(whats); at = lambda i, q: float(whats[min(n-1, max(0, i))][1 if q == 3 else 0][q] if q < 3 else sorted(whats[min(n-1, max(0, i))][1])[1]); more = []; hue = []
    for i in range(n):
        for j in range(k if i < n-1 else 1): u = j/k; a = [.5*(2*at(i, q)+(at(i+1, q)-at(i-1, q))*u+(2*at(i-1, q)-5*at(i, q)+4*at(i+1, q)-at(i+2, q))*u*u+(3*at(i, q)-at(i-1, q)-3*at(i+1, q)+at(i+2, q))*u**3) for q in range(4)]; more.append((Vector(a[:3]), (a[3],)*3)); hue.append(dots[min(n-1, i+(u > .5))])
    whats, dots = more, hue; P = [w[0] for w in whats]; R""")
rep("for j in range(4): a = math.pi*(h+j/3)", "for j in range(9): a = math.pi*(h+j/8)"); rep("(2+38*j/3+44*h,", "(2+38*j/8+44*h,"); rep("for j in range(3): b = h*n*4+i*4+j; low.f.append((b, b+1, b+5, b+4))", "for j in range(8): b = h*n*9+i*9+j; low.f.append((b, b+1, b+10, b+9))")
rep("[5.04*(i/13)**.9 for i in range(14)]", "[5.04*(i/30)**.9 for i in range(31)]"); rep("[3.42*i/12 for i in range(13)]", "[3.42*i/24 for i in range(25)]")
exec(compile(t, HERE+'/originals.py', 'exec'), {'__file__': HERE+'/originals.py', '__name__': 'originals'})
