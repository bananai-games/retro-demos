"""The whirlpool: the weave in four depths, and three lists of moves, one a shape."""
from blob import *
from song import STEP
BAR = 16*STEP
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16+1/32
def make(N):
    w = pic('swirl').astype(float)/255; tex = np.zeros((4, 128, 128), 'uint8')
    for d in range(4):      # a byte is two dots side by side, one shade apart where the light falls between two
        k = (.3, .55, .8, 1.02)[d]; v = np.clip(w*k, 0, .999)*14; y, x = np.mgrid[0:64, 0:64]; a = np.minimum(14, np.floor(v+B4[y % 4, x*2 % 4])); b = np.minimum(14, np.floor(v+B4[y % 4, (x*2+1) % 4])); q = ((a+1).astype(int) << 4 | (b+1).astype(int)).astype('uint8'); tex[d] = np.tile(q, (2, 2))
    put('WEAVE', tex.tobytes())
    y, x = np.mgrid[0:104, 0:160]; x = (x-79.5)*1.; y = (y-51.5)*1.; r = np.hypot(x, y)+.01; th = np.arctan2(y, x)/(2*np.pi); dith = B4[np.mgrid[0:104, 0:160][0] % 4, np.mgrid[0:104, 0:160][1] % 4]; codes = []
    rf = r*(1+.28*np.sin(th*2*np.pi*5+r*.05)); d2 = np.abs(y)+.12*np.abs(x)*np.sin(x*.05)+3
    shapes = [(th*128+9*np.log(r), 1500/(r+5), r/17), (th*64*3+r*.25, 1900/(rf+6), rf/15), (x*42/(np.abs(y)+7)+0*d2, 1700/(np.abs(y)+7)+np.where(y > 0, 32, 0), np.abs(y)/12+.1)]
    for u, v, s in shapes:
        u = np.floor(u).astype(int) % 64; v = np.floor(v).astype(int) % 64; s = np.clip(np.floor(s+dith-.5), 0, 3).astype(int); o = (s*16384+v*128+u-32768) & 0xffff
        c = o.reshape(13, 8, 40, 4).transpose(0, 2, 1, 3).ravel(); b = np.empty((len(c), 2), '>u2'); b[:, 0] = 0x12e8; b[:, 1] = c; codes.append(put(None, b.tobytes()+b'\x4e\x75'))
    put('WHIRLCODE', b''.join(k.to_bytes(4, 'big') for k in codes)); H['OPEN'], H['SHUT'], H['BLANK'] = 29+14, 14, 1752
    ramps = dict(sea=[(0, 0, 1), (0, 2, 3), (0, 4, 5), (3, 7, 6), (7, 7, 7)], wine=[(1, 0, 1), (3, 0, 3), (6, 1, 4), (7, 4, 3), (7, 7, 5)], deep=[(0, 0, 1), (1, 0, 3), (2, 2, 6), (4, 5, 7), (7, 7, 7)]); ramp = lambda n, i: grad([(k*3.5, q) for k, q in enumerate(ramps[n])], i)
    sets = Sets(); o = b''; rc, gc = colours('rider'), colours('giant'); du = dv = 0
    for t in range(N):
        b = t/BAR; fade = min(1, t/20)*min(1, max(0, (N-8-t)/40)); flash = max([0]+[1-(t-q*BAR)/12 for q in (7, 10.98) if t >= q*BAR]) if b > 7 else 0; hit = math.exp(-(t % (4*STEP))/8) if b > 1 else 0
        a, c, k = ('sea', 'sea', 0) if b < 5 else ('sea', 'wine', min(1, (b-5)/1.8)) if b < 7 else ('wine', 'wine', 0) if b < 9.5 else ('wine', 'deep', min(1, (b-9.5)/1.2))
        P = [lit((ramp(a, i)*(1-k)+ramp(c, i)*k)*(.86+.2*round(hit*3)/3), 1, round(fade*7)/7, round(flash*4)/5) for i in range(15)]; dim = round(fade*7)/7
        s = sets.add(be(*([0]+P+[0]*16+[lit(q, 1, dim) for q in rc]+[lit(q, 1, dim) for q in gc])))
        speed = seg(t, [(0, .25), (3*BAR, .5), (7*BAR, .8), (N, 1.2)]); dv += speed; du += .22+.3*math.sin(t*.008); table = 0 if b < 7 else 1 if b < 11 else 2
        rad = seg(t, [(0, 150), (1.2*BAR, 92), (7*BAR, 56), (9*BAR, 74), (N-BAR, 60), (N, 0)]); an = t*.03+2.2; rx, ry = 160+rad*1.25*math.cos(an)-32, 112+rad*.62*math.sin(an)-32; rf = 9+int(t*.32) % 24
        g = 255; gx = gy = fl = 0
        if 7.9 < b: ga = an-1.25-.35*math.sin(t*.02); g = int((t % (8*STEP)) < 4*STEP); near = seg(t, [(7.9*BAR, 250), (9*BAR, 84), (N-1.4*BAR, 70), (N-.5*BAR, 0), (N, 0)]); gx, gy = 160+near*1.35*math.cos(ga)-72, 112+near*.62*math.sin(ga)-72; fl = int(math.sin(ga) > 0)
        o += be(s, round(rx), round(ry), round(gx), round(gy))+bytes([rf, g, fl, table, int(du) % 64, int(-dv if table != 2 else dv) % 64])
    put('WHIRLS', o); sets.put('WHIRLSETS')
