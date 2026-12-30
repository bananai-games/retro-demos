"""The friends from Axo Neon's own Blender models, as playstation/art/originals.py makes them, with four times the faces and
skins of 512 by 512: what a Dreamcast can carry. Writes assets/models/o-*.obj and assets/skin-*.png.

    blender -b --factory-startup --python art/originals.py -- pink blue gold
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
exec(compile(t, HERE+'/originals.py', 'exec'), {'__file__': HERE+'/originals.py', '__name__': 'originals'})
