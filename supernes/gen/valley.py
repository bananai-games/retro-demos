"""Scene 4: a valley of columns, sixteen thousand steps a picture, by the Super FX."""
from snes import *
BAR = 112; S = 104.
def sheets(s, water):      # the two sheets' map, and what is behind them
    m = np.zeros((32, 32), int); m[4:24] = np.arange(32)[None]*20+np.arange(20)[:, None]; s.vram(0, bytes(40960+8192)).vram(0x2800, w16(*(m+(0 << 10)).ravel()))
    rows = water.shape[0]//8; T = []; mm = np.zeros((32, 32), int); cols = []
    for k in range(0, rows, 3):
        p = kmeans(water[k*8:k*8+24], 15); cols.append(p); i = fit(water[k*8:k*8+24], p, 7)+1
        for y in range(i.shape[0]//8):
            for x in range(water.shape[1]//8): mm[4+k+y, x::water.shape[1]//8] = 128+len(T) | (2+k//3) << 10; T.append(i[y*8:y*8+8, x*8:x*8+8])
    mm[4+rows:] = mm[3+rows]; assert len(T) <= 128, len(T); s.vram(0x5800, b''.join(tile(t) for t in T)).vram(0x2c00, w16(*mm.ravel()))
    return b''.join(cg([(0, 0, 0), *p]) for p in cols)
def make(N):
    H_, near, far = (np.array(Image.open(f'assets/{n}.png')) for n in ('land', 'land_near', 'land_far')); hs, cn, cf = (put(None, a.tobytes()) for a in (H_, near, far)); assert not (hs | cn | cf) & 0xffff
    z = 0; dt = b''
    for k in range(4):
        for i in range(12): z += 1 << k; dt += w16(round(S*256/z), (cn if k < 2 else cf) >> 16)
    dep = put(None, dt); s = Script(); wc = sheets(s, np.asarray(Image.open('assets/water.png')).astype(float))
    F = Figures(); pic = lambda n: Image.open(f'assets/figures/{n}.png')
    for g in (('one-jump',), ('two-jump',), [f'gem{k}-{i}' for k in (1, 3) for i in range(4)], ('jelly', 'jelly-small'), ('puffer', 'puffer-small'), ('spark1', 'spark2')):
        p = F.palette([pic(n) for n in g]); [F.add(n, pic(n), p) for n in g]
    pal = np.array(Image.open('assets/land_near.png').getpalette()[:48]).reshape(16, 3)
    s.vram(0x6000, F.data()).colours(0, cg(pal)+bytes(32)+wc).colours(128, F.colours()).regs(r2101=0x63, r2105=1, r2107=0x28, r2108=0x2c, r210B=0x50, r212C=0x13, r212D=0, r2130=0, r2131=0, r210D=0, r212E=0).regs(r210D=0).regs(r210E=0xff).regs(r210E=0xff).regs(r2110=0xff).regs(r2110=0xff)
    mid = lambda y: 128+34*math.sin(2*math.pi*y/256)+16*math.sin(4*math.pi*y/256+1); ground = lambda x, y: float(H_[int(y) % 256, int(x) % 256])
    y = 0.; rec = b''; hh = 60.; bub = []; r = np.random.default_rng(2); gems = [(k*13, k) for k in range(40)]; pop = {}
    for t in range(N):
        b = t/BAR; sp = seg(t, [(0, .25), (2*BAR, .42), (7*BAR, .62), (9*BAR, .8), (N, .8)]); y += sp; ahead = 16; x = mid(y)+seg(t, [(0, 0), (N, 0)]); a = math.atan2(mid(y+ahead)-mid(y-2), ahead+2)+.18*math.sin(t*.009)+seg(t, [(0, 0), (4*BAR, 0), (5*BAR, .8), (6*BAR, 0), (9.6*BAR, 0), (10.4*BAR, -.8), (11.2*BAR, 0), (N, 0)])
        g = max(ground(x+math.sin(a)*q, y+math.cos(a)*q) for q in range(0, 9)); want = max(g+13, seg(t, [(0, 118), (1.5*BAR, 86), (3*BAR, 32), (6*BAR, 27), (7.5*BAR, 76), (9*BAR, 28), (12.6*BAR, 34), (N, 118)])); hh += (want-hh)*(.12 if want > hh else .06)
        hor = seg(t, [(0, 30), (2*BAR, 52), (4*BAR, 72), (7*BAR, 60), (8*BAR, 46), (9.5*BAR, 74), (12.5*BAR, 70), (N, 120)])
        # along the map y grows: forward is (cos, sin) in (y, x), the right is (-sin, cos)
        fy, fx = math.cos(a), math.sin(a); ry, rx = -fx, fy; tan = 1.0; roll = 0; K = 4096
        o = []
        if t % 2 == 0:
            tn = math.sin(t*.009)
            for i in (0, 1): sx = 128+(-30 if i == 0 else 30)+20*math.sin(t*.021+i*2.6); sy = seg(t, [(0, 250), (1.6*BAR, 122), (N-60, 122), (N, 20)])+(8 if i else -6)+8*math.sin(t*.037+i*1.9); o += F.at(('one', 'two')[i]+'-jump', sx, sy)
            P = []
            for gy, k in gems+[(q*41+20, 100+q) for q in range(12)]:
                wy = gy; wx = mid(gy)+(6*math.sin(k*1.3) if k < 100 else 16*math.sin(k*2.1+t*.01)); dy, dx = wy-y, wx-x; d = dy*fy+dx*fx; l = dy*ry+dx*rx
                if 2.2 < d < 60:
                    gh = max(ground(wx, wy)+(7 if k < 100 else 26), 0); px, py = 128+128*l/d/tan, 32+hor+(hh-gh)*S/d; size = 5.5*S/d*(1 if k < 100 else 1.7)
                    hid = any(ground(x+(wx-x)*q, y+(wy-y)*q) > hh+(gh-hh)*q+2 for q in (.3, .5, .7, .85, .95))
                    if not hid and 30 < py < 190 and -16 < px < 272: P.append((d, px, py+(2.5*math.sin(t*.1+k)), size, k))
            for d, px, py, size, k in sorted(P)[:16]:
                if k < 100: i = 0 if size > 27 else 1 if size > 19 else 2 if size > 11 else 3; n = f'gem{1+2*(k % 2)}-{i}'
                else: n = ('jelly', 'puffer')[k % 2]+('' if size > 20 else '-small')
                if size > 3: o += F.at(n, px, py, 0, 2)
            for i in range(9): o += F.at('spark1', (i*61+13*math.sin(t*.03+i)) % 256, 200-(t*(1+i % 3*.4)+i*47) % 180, 0, 2)
            o = [q for q in o if 16 < q[1]+(32 if q[4] else 16) and q[1] < 192]; show = MAKE['shows'].add(o)
        br = round(seg(t, [(0, 0), (30, 15), (N-24, 15), (N-1, 0)]))
        rec += frame(br, 0, show, 0, w16(round(-a*110+t*.2), round(y*256), round(x*256), round((fy-ry*tan)*K), round((fx-rx*tan)*K), round(ry*tan*K/64), round(rx*tan*K/64), min(32000, round(hh*256)), round(hor), 0))
    return dict(script=s, rec=put(None, rec), n=N, size=len(rec)//N, hdma=0, hook='valley', body='voxels', defs=dict(HEIGHTS=hs, DEPTHS=dep, DEPTHS_LEN=len(dt)))
