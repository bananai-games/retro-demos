"""The shapes of the 240 bubbles: three signed bytes each, about 100 at the edge; and the tables with
which the program turns them."""
import numpy as np, struct
from PIL import Image
N = 240; i = np.arange(N); G = np.pi*(3-5**.5); T = 2*np.pi
def sphere(): y = 1-2*(i+.5)/N; r = np.sqrt(1-y*y); return np.stack([np.cos(G*i)*r, y, np.sin(G*i)*r], 1)*82
def cube():      # the edges, twenty on each
    o = []
    for a in range(3):
        for u in (-1, 1):
            for v in (-1, 1): p = np.zeros((20, 3)); p[:, a] = np.linspace(-1, 1, 21)[:-1]+.05; p[:, (a+1) % 3] = u; p[:, (a+2) % 3] = v; o.append(p)
    return np.concatenate(o)*58
def ring(): u = i//10*T/24; v = i % 10*T/10+i//10*.3; return np.stack([(68+26*np.cos(v))*np.cos(u), 26*np.sin(v), (68+26*np.cos(v))*np.sin(u)], 1)
def helix():
    at = lambda y, s: np.array((np.cos(y*.045+s)*50, y, np.sin(y*.045+s)*50)); o = [at(y, s) for s in (0, np.pi) for y in np.linspace(-98, 98, 70)]      # two threads and ten steps
    for y in np.linspace(-88, 88, 10): o += [at(y, 0)*(1-q)+at(y, np.pi)*q for q in np.linspace(.09, .91, 10)]
    return np.array(o)
def wave(): x, z = np.meshgrid(np.linspace(-1, 1, 16), np.linspace(-1, 1, 15)); r = np.hypot(x, z); return np.stack([x*92, 34*np.cos(r*7)*(1.2-r*.6), z*92], 2).reshape(-1, 3)
def galaxy(): a = i % 3; r = (i//3+3)/83; g = a*T/3+r*5; w = np.random.default_rng(3).normal(0, 1, (N, 3)); return np.stack([r*98*np.cos(g), 0*g, r*98*np.sin(g)], 1)+w*np.array((4, 5, 4))+np.stack([0*g, w[:, 1]*14*np.exp(-r*4), 0*g], 1)
def heart():
    o = []
    for k, (s, n) in enumerate(((1, 72), (.8, 56), (.6, 46), (.4, 34), (.2, 20), (.02, 12))):
        t = np.arange(n)*T/n; z = 26*np.sqrt(1-s*s*.98)*(np.arange(n) % 2*2-1); o.append(np.stack([16*np.sin(t)**3*5.4*s, -(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))*5.4*s-6, z], 1))
    return np.concatenate(o)
def axo():      # the face: an outline, three gills on each side, two eyes, a smile
    o = [np.stack([62*np.cos(t := np.arange(64)*T/64), 48*np.sin(t)+8, 0*t], 1)]
    for s in (-1, 1):
        for a, l in ((-38, 44), (-8, 48), (20, 40)):
            g = np.radians(a); d = np.array((np.cos(g)*s, np.sin(g))); b = np.array((58*np.cos(g)*s, 46*np.sin(g)+8)); k = np.linspace(.15, 1, 9); o.append(np.stack([b[0]+d[0]*l*k, b[1]+d[1]*l*k-6*k*k, 0*k-8], 1)); k = np.linspace(.4, 1, 6)
            for q in (-1, 1): o.append(np.stack([b[0]+d[0]*l*k+q*8*-d[1], b[1]+d[1]*l*k-6*k*k+q*8*d[0], 0*k-8], 1))
        t = np.arange(12)*T/12; o.append(np.stack([s*30+10*np.cos(t), 12*np.sin(t), 0*t+14], 1)); o.append(np.array([(s*30, 0, 18), (s*30-4, -4, 20), (s*30+4, 4, 18)]))
    t = np.linspace(.35, np.pi-.35, N-sum(map(len, o))); o.append(np.stack([18*np.cos(t), 18+14*np.sin(t), 0*t+14], 1)); return np.concatenate(o)
SHAPES = dict(sphere=sphere, cube=cube, ring=ring, helix=helix, wave=wave, galaxy=galaxy, heart=heart, axo=axo); NAMES = list(SHAPES)
def header():
    o = 'static const signed char shape[%d][240][3] = {\n' % len(NAMES)
    for n in NAMES: p = np.clip(np.round(SHAPES[n]()), -105, 105).astype(int); assert p.shape == (N, 3), (n, p.shape); o += '{'+','.join('{%d,%d,%d}' % tuple(q) for q in p)+'},\n'
    o += '};\nstatic const short wave[320] = {'+','.join(str(round(256*np.sin(k*T/256))) for k in range(320))+'};\n'
    k = np.arange(80); o += 'static const short nearer[80] = {'+','.join(str(round(256*330/(330+(q-40)*4))) for q in k)+'};\n'; return o      # by depth, in steps of four
if __name__ == '__main__':
    im = Image.new('L', (8*220, 220))
    for k, n in enumerate(NAMES):
        for x, y, z in SHAPES[n](): im.paste(int(np.clip(170+z*.8, 40, 255)), (int(k*220+110+x-4), int(110+y-4), int(k*220+110+x+5), int(110+y+5)))
    im.save('build/shapes.png')
