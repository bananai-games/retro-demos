"""The name in tubes, 208x72, in 256 colours: every letter has sixteen of its own, so it lights alone."""
import numpy as np
from PIL import Image
H, W = 72, 208; K = .65
def strokes(lines):
    y, x = np.mgrid[0:H, 0:W]+.5; best = np.full((H, W), 99.)
    for l in lines:
        for (x0, y0), (x1, y1) in zip(l, l[1:]): dx, dy = x1-x0, y1-y0; t = np.clip(((x-x0)*dx+(y-y0)*dy)/max(1e-6, dx*dx+dy*dy), 0, 1); best = np.minimum(best, np.hypot(x-x0-t*dx, y-y0-t*dy))
    return best
def arc(cx, cy, rx, ry, a, b, n=30): return [(cx+rx*np.cos(t), cy+ry*np.sin(t)) for t in np.radians(np.linspace(a, b, n))]
T, B = 7, 31
A = lambda x: [[(x, B), (x+2, T+9)]+arc(x+12, T+9, 10, 9, 180, 360)+[(x+24, B)], [(x+2, T+16), (x+22, T+16)]]
X = lambda x: [[(x, T), (x+23, B)], [(x+23, T), (x, B)]]; O = lambda x: [arc(x+12, (T+B)/2, 12, 12.4, 0, 360, 40)]
N = lambda x: [[(x, B), (x, T), (x+22, B), (x+22, T)]]; E = lambda x: [[(x+21, T), (x, T), (x, B), (x+21, B)], [(x, (T+B)/2), (x+17, (T+B)/2)]]
v = np.zeros((H, W), int); near = np.full((H, W), 99.)
def ink(ls, k, dy=0, thin=1.):      # 1-15 of a letter: from the far glow to the white heart
    global near
    d = strokes([[(x, y+dy) for x, y in l] for l in ls])/thin; q = np.where(d < 5.6, np.where(d < 2.2, 15-np.clip(d*2.2, 0, 4.9), 9.9-(d-2.2)*1.95), 0); m = (d < 5.6) & (d < near); near = np.where(m, d, near); v[m] = (k*16-16+np.clip(q, 1, 15)).astype(int)[m]
ink(A(22), 1); ink(X(60), 2); ink(O(96), 3)
def axo(a, dy):
    cx, cy = 164, 18+dy; g = [arc(cx, cy, 13, 9.4, 0, 360, 40), arc(cx, cy+2, 3.4, 2.2, 10, 170, 8)]+[arc(cx+q, cy-2, .6, .6, 0, 360, 6) for q in (-6, 6)]
    for q in (-1, 1):
        for j, (b, l) in enumerate(((-38, 10), (-6, 12), (24, 9))): r = np.radians(b+(a if j != 1 else -a)); x0, y0 = cx+q*16.5*np.cos(r), cy+12*np.sin(r); g.append([(x0, y0), (x0+q*l*np.cos(r), y0+l*np.sin(r))])
    return g
ink(axo(0, 0), 4, 0, .75)
for f, x, k in ((N, 26, 5), (E, 68, 6), (O, 106, 7), (N, 150, 8)): ink(f(x), k, 36)
im = Image.fromarray(v.astype('uint8'), 'P'); im.putpalette([q for i in range(256) for q in (i % 16*17,)*3]); im.save('assets/sign.png'); print(len({v[y:y+8, x:x+8].tobytes() for y in range(0, H, 8) for x in range(0, W, 8)}))
