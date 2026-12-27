"""Paints the pictures of the scenes around the wave."""
import sys; sys.path.insert(0, 'art')
from paint import *
def strokes(h, w, lines):      # distance from a set of bent tubes
    y, x = np.mgrid[0:h, 0:w]+.5; best = np.full((h, w), 99.)
    for l in lines:
        for (x0, y0), (x1, y1) in zip(l, l[1:]):
            dx, dy = x1-x0, y1-y0; t = np.clip(((x-x0)*dx+(y-y0)*dy)/max(1e-6, dx*dx+dy*dy), 0, 1); best = np.minimum(best, np.hypot(x-x0-t*dx, y-y0-t*dy))
    return best
def arc(cx, cy, rx, ry, a, b, n=24): return [(cx+rx*np.cos(t), cy+ry*np.sin(t)) for t in np.radians(np.linspace(a, b, n))]
def sign():
    """The name in tubes, 320x112. Each letter has three colours of its own, so that it lights alone."""
    H, W = 112, 320; v = np.zeros((H, W), int); D = bayer(H, W); T, B = 9, 47
    A = lambda x: [[(x, B), (x+3, T+14)]+arc(x+18, T+14, 15, 14, 180, 360)+[(x+36, B)], [(x+3, T+25), (x+33, T+25)]]
    X = lambda x: [[(x, T), (x+34, B)], [(x+34, T), (x, B)]]; O = lambda x: [arc(x+18, (T+B)/2, 18, 19, 0, 360, 40)]
    N = lambda x: [[(x, B), (x, T), (x+34, B), (x+34, T)]]; E = lambda x: [[(x+32, T), (x, T), (x, B), (x+32, B)], [(x, (T+B)/2), (x+26, (T+B)/2)]]
    def ink(ls, first, dy, box, thin=1):
        d = strokes(H, W, [[(x, y+dy) for x, y in l] for l in ls]); y, x = np.mgrid[0:H, 0:W]; free = (v == 0) & (y >= box[0]) & (y < box[1])
        halo = (d < 11*thin) & (D < .62*(1-(d-3*thin)/8/thin)); v[free & halo] = first+2; v[free & (d < 3.6*thin)] = first+1; v[free & (d < 1.5*thin)] = first
    ink(A(34), 1, 0, (0, 56)); ink(X(90), 4, 0, (0, 56)); ink(O(142), 7, 0, (0, 56))
    # the axolotl, in one tube, twice: 10-12 and 13-15 take turns
    for k, (dy, a) in enumerate(((0, 0), (-3, 9))):
        cx, cy = 252, 25+dy; g = [arc(cx, cy, 20, 14, 0, 360, 40), arc(cx, cy+3, 5, 3, 10, 170, 8)]+[arc(cx+q, cy-3, 1, 1, 0, 360, 6) for q in (-9, 9)]
        for q in (-1, 1):
            for j, (b, l) in enumerate(((-38, 16), (-6, 18), (24, 13))): r = np.radians(b+(a if j != 1 else -a)); x0, y0 = cx+q*25*np.cos(r), cy+18*np.sin(r); g.append([(x0, y0), (x0+q*l*np.cos(r), y0+l*np.sin(r))])
            g.append([(cx+q*8, cy+19), (cx+q*(10+k*4), cy+26)])
        ink(g, 10+3*k, 0, (0, 56), .62)
    for f, x, k in ((N, 40, 1), (E, 104, 4), (O, 164, 7), (N, 232, 10)): ink(f(x), k, 56, (56, 112))
    save('sign', v, [(int(i)*17,)*3 for i in range(16)])
def night():
    """Sky over a still sea, 256 wide, down to the horizon at 150."""
    H, W = 152, 256; y, x = np.mgrid[0:H, 0:W]; D = bayer(H, W); v = np.clip(1+np.floor((y/150)**1.5*5+D-.5), 1, 6).astype(int); r = np.random.default_rng(4)
    for _ in range(90): a, b = int(r.integers(0, W)), int(r.integers(0, 120)); v[b, a] = 13+int(r.integers(0, 3))
    d = np.hypot(x-196, y-40); m = d < 21; t = np.clip(3-(d/21)**2*1.6-(x-196)/22+D-.5, 0, 3).astype(int); v[m] = 7+t[m]
    for cx, cy, q in ((190, 32, 5), (203, 45, 4), (191, 50, 3), (206, 30, 3)): c1 = np.hypot(x-cx, y-cy) < q; v[c1] = np.maximum(7, v[c1]-1)
    for h, col, s, k in ((22, 11, 1.3, 1), (12, 12, 4., 2)):
        top = 150-h*(.35+.65*noise(1, W, 1, 5*k, k+3)[0])*(.5+.5*np.sin(np.arange(W)*2*np.pi/W*k+s)); q = y >= top[None]; v[q] = col
    save('night', v, c('000 001 002 102 103 203 304 545 656 766 777 101 001 446 667 777'))
def swirl():
    """A 64x64 weave that meets itself: strands of light water, bubbles, dark between; four depths."""
    n = 64; y, x = np.mgrid[0:n, 0:n]; w = 2*np.pi/n
    a = .5+.5*np.sin(w*(2*x+3*y)+1.3*np.sin(w*2*y)+.8*np.sin(w*(x-y))); b = .5+.5*np.sin(w*(4*x-2*y)+1.7*np.sin(w*(x+2*y))); t = np.clip(.72*a**2.2+.4*(b**6), 0, 1)
    r = np.random.default_rng(3)
    for _ in range(16):
        cx, cy, q = r.uniform(0, n), r.uniform(0, n), r.uniform(1.5, 4); d = np.hypot((x-cx+32) % n-32, (y-cy+32) % n-32); t = np.where(np.abs(d-q) < .8, 1, np.where(d < q, t*.6, t))
    im = Image.fromarray((t*255).astype('uint8')); im.save('assets/swirl.png')
def temple():
    """Sunken columns in three depths and a sandy floor; colour 0 is the water, painted a line at a time."""
    H, W = 224, 512; v = np.zeros((H, W), int); y, x = np.mgrid[0:H, 0:W]; D = bayer(H, W)
    def column(cx, w, top, foot, tones, broken):
        for X in range(int(cx-w*.75), int(cx+w*.75)+1):
            u = (X-cx)/w; q = X % W
            if abs(u) <= .5: g = int(np.clip((.5-u)*len(tones)-.01, 0, len(tones)-1)); flute = (X-int(cx-w/2)) % max(3, w//5) == 0; a = top+(8 if not broken else int(10*abs(np.sin(X*.9+cx)))); v[a:foot, q] = tones[max(0, g-1 if flute else g)]
            if not broken: v[top:top+max(3, w//4), q] = tones[-1 if u < .1 else 0]
            v[foot-max(2, w//6):foot, q] = tones[-1 if u < 0 else 0]
    for i in range(8): column(18+i*64, 14, 62+(i*37 % 23), 142, (1, 2), i % 3 == 1)
    v[142:150] = 1; v[146:150][D[146:150] > .5] = 2
    for i in range(4): column(50+i*128, 30, 34+(i*29 % 31), 158, (3, 4, 5), i % 2 == 1)
    for Y in range(150, 224):
        k = Y-150; t = 6+np.clip(k/74*3+D[Y]*1.2-.4, 0, 3).astype(int); free = (v[Y] == 0) | (Y >= 158); v[Y][free] = t[free]
    r = np.random.default_rng(8)
    for Y in range(153, 224, 2):
        k = Y-150
        for _ in range(12): a, l = int(r.integers(0, 256)), int(3+k*.2*r.random()); X = (np.arange(a, a+l)) % 256; q = 10 if r.random() < .5 else 6; v[Y, X] = q; v[Y, X+256] = q
    v[158:, 256:] = v[158:, :256]; save('temple', v, c('000 024 035 013 124 236 122 233 344 455 566 777 777 777 777 777'))
def kelp():
    """Looking up from among the weeds: the bright skin of the sea, stems, a dark bottom."""
    H, W = 224, 256; y, x = np.mgrid[0:H, 0:W]; D = bayer(H, W); d = np.clip(y/200, 0, 1); n = noise(H, W, 9, 4, 5)
    v = np.clip(1+np.floor(d**.8*6+(n-.5)*1.1+D-.5), 1, 7).astype(int); skin = (y < 26) & (noise(H, W, 40, 7, 9)+.25*D > .62+y/70); v[skin] = 8
    for cx, w, s, col in ((20, 5, .3, 9), (64, 4, 1.7, 9), (108, 5, 2.2, 9), (176, 6, .9, 9), (222, 4, 2.9, 9), (44, 9, 1.1, 10), (146, 8, 4, 10), (240, 9, 3.3, 10)):
        for Y in range(18 if col == 9 else 40, H):
            m = cx+7*np.sin(Y*.028+s)+3*np.sin(Y*.07+s*2); v[Y, np.arange(int(m-w/4), int(m+w/4)+1) % W] = col
        im = Image.fromarray(v.astype('uint8'), 'L'); d2 = ImageDraw.Draw(im)
        for k, Y in enumerate(range(30 if col == 9 else 50, H, 11)):
            m = cx+7*np.sin(Y*.028+s)+3*np.sin(Y*.07+s*2); q = 1 if k % 2 else -1; l = w*(2.2+.5*np.sin(k*1.7))
            for o in (-W, 0, W): d2.polygon([(m+o, Y+3), (m+o+q*l*.5, Y-1), (m+o+q*l, Y-11), (m+o+q*l*.35, Y-7)], fill=col); d2.line([(m+o, Y+1), (m+o+q*l*.8, Y-8)], fill=col+2 if col == 10 else 11)
        v = np.array(im).astype(int)
    top = 204-9*noise(1, W, 1, 6, 2)[0]-5*noise(1, W, 1, 17, 3)[0]; v[y >= top[None]] = 11; v[(y >= top[None]) & (y < top[None]+2)] = 12
    save('kelp', v, c('000 257 246 236 135 024 013 012 577 014 023 012 145 000 000 000'))
def balls():
    o = []; y, x = np.mgrid[0:16, 0:16]-7.5
    for r in (7.6, 6.4, 5.2, 4.):
        z = np.hypot(x, y)/r; l = np.clip(1-np.hypot(x+r*.32, y+r*.36)/(r*1.45), 0, 1); q = np.where(z < 1, 1+np.clip(np.floor(l*5+bayer(16, 16)*.8-.2), 0, 4).astype(int), 0); q[(z < 1) & (np.hypot(x+r*.38, y+r*.42) < r*.2)] = 6; o.append(q)
    save('balls', np.hstack(o), [(int(i)*17,)*3 for i in range(16)])
def letters():
    f = np.asarray(Image.open('../mastersystem/assets/bigfont.png').resize((256, 64), 0)); y = np.mgrid[0:64, 0:256][0] % 16; v = np.where(f == 1, 1+np.clip((y-1)//3, 0, 4), np.where(f == 15, 6, 0)); save('letters', v, c('000 777 776 764 753 744 201 000 000 000 000 000 000 000 000 000'))
if __name__ == '__main__': [globals()[n]() for n in (sys.argv[1:] or 'sign night swirl temple kelp balls letters'.split())]
