"""What the scenes with the expansion module need: tables, and two unrolled loops."""
from common import *
def dith(l, row): return sum(int(l > BAYER[row % 8, x]) << (7-x) for x in range(8))
def level_tiles(stops, n=15):
    """n levels of light from two neighbours of a list of colours, four rows of dots each."""
    pat, col = [], []
    for i in range(16):
        f = min(i, n-1)/(n-1)*(len(stops)-1); k = min(int(f), len(stops)-2)
        pat.append([dith(f-k, r) for r in range(4)]); col.append(stops[k+1] << 4 | stops[k])
    return pat, col
def noise(h, w, cy, cx, rng):
    g = rng.random((cy, cx)); y = np.arange(h)*cy/h; x = np.arange(w)*cx/w
    def s(t): f = t % 1; return t.astype(int), f*f*(3-2*f)
    iy, fy = s(y); ix, fx = s(x); fy = fy[:, None]
    a = g[iy % cy][:, ix % cx]*(1-fx)+g[iy % cy][:, (ix+1) % cx]*fx; b = g[(iy+1) % cy][:, ix % cx]*(1-fx)+g[(iy+1) % cy][:, (ix+1) % cx]*fx
    return a*(1-fy)+b*fy
DEPTHS = 12
def sea(words, spare2):
    o = Out('bank3'); rng = np.random.default_rng(11); Z, X = 128, 64
    h = noise(Z, X, 6, 3, rng)*.68+noise(Z, X, 14, 7, rng)*.32
    h = (h-h.min())/np.ptp(h); h = h**1.5*19
    yy, xx = np.mgrid[0:Z, 0:X]
    for _ in range(12):                                                     # corals and rocks, steep
        cz, cx, r, t = rng.integers(Z), rng.integers(X), rng.uniform(2, 5), rng.uniform(7, 17)
        d = np.hypot((yy-cz+Z/2) % Z-Z/2, (xx-cx+X/2) % X-X/2); h = h+t*np.clip(1.25-(d/r)**2, 0, 1)
    h = np.clip(h, 0, 31); sl = np.roll(h, 1, 1)-np.roll(h, -1, 1); sf = h-np.roll(h, 1, 0)
    s = np.clip(np.round(3+sl*.8-sf*.45+rng.random((Z, X))*.5+(h > 20)*1.2), 0, 7).astype(int); hi = h.astype(int)
    o.c('sea_map', hi << 3 | s)
    zs = np.round(8*1.262**np.arange(DEPTHS)).astype(int); print('depths', zs)
    pr = np.zeros((DEPTHS, 256), int); lv = np.zeros((DEPTHS, 8), int)
    for d, z in enumerate(zs):
        pr[d] = np.clip(np.round(15+(33-(np.arange(256) >> 3))*9.5/z*1.05), 0, 48)
        for q in range(8): f = 1-d/(DEPTHS+1); l = int(np.clip(round((5.6+q*1.15)*f**1.3+3.4*(1-f**1.3)), 1, 14)); lv[d, q] = l*17
    o.c('sea_proj', pr); o.c('sea_lev', lv); o.c('sea_z', zs); define('DEPTHS', DEPTHS)
    o.c('sea_x', [[int(round((c-15.5)/16*z*.95)) & 63 for z in zs] for c in range(32)])
    wat = np.zeros((16, 48))
    for v in range(16):
        for y in range(48):
            base = 7.6-y*.25; ray = max(0, 1-abs((v+y*.33) % 16-3)/2.2)*max(0, 1-y/30)*1.8+max(0, 1-abs((v+y*.33) % 16-10)/1.4)*max(0, 1-y/22)*1.2
            wat[v, y] = np.clip(round(base+ray), 2, 8)
    w = wat.astype(int); o.c('sea_water', np.pad(w[:, 0:20:2] << 4 | w[:, 1:20:2], ((0, 0), (0, 6))))
    p, c = level_tiles([1, 4, 5, 7, 11, 15]); o.c('sea_pat', p); o.c('sea_col', c)
    words(o, 'mod', ['THE SUPER GAME MODULE', 'FROM 1 KB TO 32 KB OF RAM'], spare2); o.close()
    # A column of the sea bed, sixteen depths from near to far, each asked for in turn.
    a = ''';\tMade by gen/live.py
\t.module voxel
\t.globl _v_x, _v_xo, _v_fb, _v_rows, _column
\t.area _BANK3
_column::\tpush ix
\t.db 0xDD, 0x2E, 48\t\t; ld ixl,48: the line reached
\tld hl, (_v_fb)
\tld de, #23
\tadd hl, de
\tex de, hl
\texx
\tld de, (_v_xo)
\tld a, (_v_x)
\tld c, a
'''
    for d in range(DEPTHS):
        a += f'''\tld a, (de)
\tinc de
\tadd a, c
\tand #63
\tld hl, (_v_rows+{d*2})
\tor l
\tld l, a
\tld a, (hl)
\tld b, a
\tld l, a
\tld h, #0x{0xE0+d:X}
\tld a, (hl)
\t.db 0xDD, 0xBD\t\t; cp ixl
\tjr nc, {10+d}$
\t.db 0xDD, 0x67\t\t; ld ixh,a
\tld a, b
\tand #7
\tor #{d*8}
\tld l, a
\tld h, #0x{0xE0+DEPTHS:X}
\tld a, (hl)
\tcall run
{10+d}$:
'''
    a += '''\tpop ix
\tret
;\tfrom the line reached up to ixh, with the level twice in a
run:\texx
\tld c, a
\t.db 0xDD, 0x7D\t\t; ld a,ixl
\t.db 0xDD, 0x94\t\t; sub ixh
\tld b, a
\t.db 0xDD, 0x7D
\trrca
\tjr nc, 1$
\tld a, (de)
\txor c
\tand #0x0F
\txor c
\tld (de), a
\tdec de
\tdec b
\tjr z, 4$
1$:\tsrl b
\tjr z, 3$
\tld a, c
2$:\tld (de), a
\tdec de
\tdjnz 2$
3$:\tjr nc, 4$
\tld a, (de)
\txor c
\tand #0xF0
\txor c
\tld (de), a
4$:\t.db 0xDD, 0x7C\t\t; ld a,ixh
\t.db 0xDD, 0x6F\t\t; ld ixl,a
\texx
\tret
'''
    open('src/voxel.s', 'w', newline='\n').write(a.replace('_column\n\t.area', '_column\n\t.area'))

def solids():
    """Three solids, half of their corners (the others are opposite), and their faces."""
    o = Out('bank4'); g = (1+5**.5)/2
    def hull(half):
        v = np.array(half, float); v = np.concatenate([v, -v]); v /= np.linalg.norm(v[0]); n = len(v); faces = {}
        for i in range(n):
            for j in range(i+1, n):
                for k in range(j+1, n):
                    nn = np.cross(v[j]-v[i], v[k]-v[i]); q = np.linalg.norm(nn)
                    if q < 1e-6: continue
                    nn /= q; d = nn@v[i]
                    if d < 0: nn, d = -nn, -d
                    if (v@nn > d+1e-6).any(): continue
                    on = [m for m in range(n) if abs(v[m]@nn-d) < 1e-6]
                    c = v[on].mean(0); e = v[on[0]]-c; f = np.cross(nn, e); on.sort(key=lambda m: np.arctan2((v[m]-c)@f, (v[m]-c)@e))
                    faces[tuple(np.round(nn, 4))] = on
        return v[:n//2], faces
    for name, half in (('cube', [(1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1)]), ('octa', [(1, 0, 0), (0, 1, 0), (0, 0, 1)]),
                       ('icosa', [(0, 1, g), (0, 1, -g), (1, g, 0), (1, -g, 0), (g, 0, 1), (-g, 0, 1)])):
        v, f = hull(half); print(name, len(v)*2, len(f))
        o.c(name+'_v', np.round(v*62).astype(int) & 255)
        out = [len(v), len(f)]
        for nn, on in f.items(): out += [int(round(t*62)) & 255 for t in nn]+[len(on)]+on+[on[0]]
        o.c(name+'_f', out)
    s = [int(round((((i+128) % 256)-128)**2/4/62*2)) for i in range(256)]; o.c('sq', np.minimum(s, 255))
    o.c('persp', [int(round(62*2.6/(2.6-(((i+128) % 256)-128)/126)*.72)) for i in range(256)])   # by twice the depth
    o.c('rec', [0]+[min(65535, 65536//i) for i in range(1, 128)], 'int')
    o.c('tone', [[dith(max(.06, min(1.02, l)), r) for r in range(8)] for l in np.linspace(.06, 1.02, 12)])
    o.c('masks', [255 ^ (255 >> i) for i in range(8)]+[255 >> (i+1) for i in range(8)])
    o.close()
