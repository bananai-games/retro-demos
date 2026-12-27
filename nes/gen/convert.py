"""assets/ into the cartridge: tiles, screens, tables, figures, the story, the song."""
import sys, math
import numpy as np
from PIL import Image
sys.path.insert(0, 'gen'); import song
def pic(n): return np.asarray(Image.open(f'assets/{n}.png'))
def tile(t): return bytes(int(''.join(str(v & 1) for v in r), 2) for r in t)+bytes(int(''.join(str(v >> 1 & 1) for v in r), 2) for r in t)
def cells(im, name, tiles=None, at=None):
    """Tiles without repeats, the map of them, and the palette of each 16x16."""
    c = im & 3; h, w = im.shape; tiles = [bytes(16)] if tiles is None else tiles; m = np.zeros((h//8, w//8), int); at = {t: i for i, t in enumerate(tiles)}
    for y in range(h//8):
        for x in range(w//8):
            t = tile(c[y*8:y*8+8, x*8:x*8+8])
            if t not in at: at[t] = len(tiles); tiles.append(t)
            m[y, x] = at[t]
    q = [[im[y:y+16, x:x+16].ravel() for x in range(0, w, 16)] for y in range(0, h, 16)]; pal = np.array([[int(np.bincount(v[v & 3 > 0] >> 2).argmax()) if (v & 3 > 0).any() else 0 for v in r] for r in q])
    print(name, len(tiles), 'tiles'); assert len(tiles) <= 256; return tiles, m, pal
def bank(t): return b''.join(t).ljust(4096, b'\0')
def attr(p): return bytes(int(p[y, x] | p[y, x+1] << 2 | p[y+1, x] << 4 | p[y+1, x+1] << 6) for y in range(0, p.shape[0], 2) for x in range(0, p.shape[1], 2))
def screens(m, p): return b''.join(bytes(int(v) for v in m[s].ravel())+attr(p[s]) for s in (0, 1))
def empty(): return np.zeros((2, 30, 32), int), np.zeros((2, 16, 16), int)
CH = [None]*61      # pictures, 4 KB each: 0-2 reef, 3-5 giant, 6-8 figures, 9-11 lake, 12-13 words, 14-15 columns, 16-17 city, 18-20 street, 21- throat
NT = []             # screens, in the order of the scenes
# ---- the lake, by night and at dawn. What stands above the water stands in it.
def lake(top, one, two):
    L = pic('lake'); m, p = empty(); wide = pic('words') if two else np.hstack([L[:64], np.zeros((64, 256), 'uint8')])
    y = np.arange(112)[:, None]; r = np.random.default_rng(3)
    def water(im, first):   # upside down, darker, crossed by the light
        o = im[::-1].copy(); o = np.where((o & 3) > 1, o-1, o); h, w = o.shape
        for row in range(h):
            if (row+first) % 5 == 4: o[row] = np.where((o[row] & 3) == 1, 0, o[row])
        return o
    a, am, ap = cells(wide, 'name' if not two else 'words'); CH[top] = bank(a)
    b, bm, bp = cells(L[64:], 'horizon'); refl = water(L[64:], 0)
    for k in range(20):
        yy, xx, n = r.integers(4, 46), r.integers(0, 240), r.integers(3, 12); s = refl[yy, xx:xx+n]; refl[yy, xx:xx+n] = np.where(s & 3 == 0, 1, s)
    b, wm, wp = cells(refl, 'horizon and its water', b); CH[10] = bank(b)
    low = np.vstack([water(wide, 48), np.zeros((16, 512), 'uint8')])[:80]
    for k in range(26):
        yy, xx, n = r.integers(2, 80), r.integers(0, 240), r.integers(4, 14)
        for s in (0, 256): q = low[yy, xx+s:xx+s+n]; low[yy, xx+s:xx+s+n] = np.where((q & 3 == 0) & ((yy < 5) | (yy > 52)), 1+(n > 9), q)
    c, cm, cp = cells(low, 'its water'); CH[one] = bank(c)
    for s in (0, 1): m[s, :8], m[s, 8:14], m[s, 14:20], m[s, 20:30] = am[:, s*32:s*32+32], bm, wm, cm[:, s*32:s*32+32]; p[s, :4], p[s, 4:7], p[s, 7:10], p[s, 10:15] = ap[:, s*16:s*16+16], bp, wp, cp[:, s*16:s*16+16]
    return screens(m, p)
NT.append(lake(9, 11, False))
# ---- the reef and the giant
farT, farM, farP = cells(pic('far'), 'far'); reefT, reefM, reefP = cells(pic('reef'), 'reef'); flT, flM, flP = cells(pic('floor')[:, :512], 'floor')
G = pic('giant')
# One map serves the three: a cell keeps its number, only what is drawn in it changes.
gi = [cells(G[:, k*144:k*144+144], f'giant{k}') for k in range(3)]; used = np.any([g[1] > 0 for g in gi], 0); n = int(used.sum()); assert n < 256
gm = np.zeros((16, 18), int); gm[used] = np.arange(1, n+1); gp = np.where(gi[0][2] > 0, gi[0][2], np.where(gi[1][2] > 0, gi[1][2], gi[2][2]))
CH[0], CH[1], CH[2] = bank(farT), bank(flT), bank(reefT)
for k in range(3): CH[3+k] = bank([bytes(16)]+[tile(G[y*8:y*8+8, k*144+x*8:k*144+x*8+8] & 3) for y, x in zip(*np.where(used))])
LEFT = 14  # the giant's first column in its screen
m, p = empty()
for s in (0, 1): m[s, :8], m[s, 24:], p[s, :4], p[s, 12:15] = farM, flM[:, s*32:s*32+32], farP, 3
m[0, 8:24], p[0, 4:12] = reefM, reefP
# The second screen is the same plants in another order.
order = [c for a, b in ((26, 32), (10, 14), (0, 6), (22, 26), (6, 10), (14, 22)) for c in range(a, b)]; m[1, 8:24] = reefM[:, order]; p[1, 4:12] = reefP[:, [c//2 for c in order[::2]]]
NT.append(screens(m, p)); gs = np.zeros((16, 32), int); gs[:, LEFT:LEFT+18] = gm; gq = np.zeros((8, 16), int)+1; gq[:, LEFT//2:LEFT//2+9] = gp
giantnt = bytes(int(v) for v in gs.T.ravel())+attr(gq)  # column by column
# ---- the throat: 40 columns; five bands of 240 tiles, eight pictures
T = pic('throat'); m, p = empty(); w = (np.arange(30)[:, None] % 6)*40+np.arange(40); m[0], m[1, :, :8] = w[:, :32], w[:, 32:]; q = T[:, :2560].reshape(240, 8, 320).max(1) >> 2
z = np.array([[q[y:y+16, x:x+16].max() for x in range(0, 320, 16)] for y in range(0, 240, 16)]); p[0, :15], p[1, :15, :4] = z[:, :16], z[:, 16:]; NT.append(screens(m, p))
for f in range(8):
    for b in range(5): CH[21+f*5+b] = bank([tile(T[b*48+y*8:b*48+y*8+8, f*320+x*8:f*320+x*8+8] & 3) for y in range(6) for x in range(40)])
# ---- the columns: a line for each angle
C = pic('columns'); m, p = empty()
for s in (0, 1):
    m[s, :16, :16] = np.arange(256).reshape(16, 16); m[s, 16] = m[s, 0]; t = [tile(C[y*8:y*8+8, s*128+x*8:s*128+x*8+8] & 3) for y in range(16) for x in range(16)]; assert t[0] == bytes(16); CH[14+s] = bank(t)
NT.append(screens(m, p))
# ---- the city
V = pic('city'); far, fm, fp = cells(V[:96], 'towers'); near, nm, np_ = cells(V[96:], 'houses'); CH[16], CH[17] = bank(far), bank(near); S = pic('street'); m, p = empty()
sm = np.zeros((12, 64), int)
for b in range(3): t, mm, _ = cells(S[b*32:b*32+32], 'street'); CH[18+b] = bank(t); sm[b*4:b*4+4] = mm
for s in (0, 1): m[s, :12], m[s, 12:18], m[s, 18:] = fm, nm, sm[:, s*32:s*32+32]; p[s, :6], p[s, 6:9], p[s, 9:15] = fp, np_, 3
NT.append(screens(m, p)); NT.append(lake(12, 13, True))
# ---- figures: 8x16 pieces, each with its place and palette; a bank for each group
def group(parts):
    spT, at, out = [], {}, []
    for im, first, dy in parts:
        fig = []
        for y in range(0, im.shape[0], 16):
            for x in range(0, im.shape[1], 8):
                c = im[y:y+16, x:x+8]
                if not (c > 0).any(): continue
                b = tile(c[:8] & 3)+tile(c[8:] & 3)
                if b not in at: at[b] = len(spT); spT.append(b)
                fig.append((y+dy, at[b]*2+1, first+(int(c[c > 0][0])-1 >> 2), x))
        out.append(fig)
    print('figures', len(spT)*2, 'tiles', max(map(len, out)), 'pieces'); assert len(spT) <= 128; return b''.join(spT).ljust(4096, b'\0'), out
A, b, sp, hop, th = pic('axolotl'), pic('bits'), pic('spin'), pic('hop'), pic('things'); six = lambda im: [(im[:, k*48:k*48+48], 0, 0) for k in range(im.shape[1]//48)]; bub = [(b[:16, 64+k*16:k*16+80], 2, 0) for k in range(4)]
CH[6], fa = group(six(A)+bub+[(b[:, k*32:k*32+32], 2, 0) for k in (0, 1)]); CH[7], fb = group(six(sp)+bub)
CH[8], fc = group(six(hop)+bub+[(th[:16, k*16:k*16+16], 2, 0) for k in range(3)]+[(th[:16, 48:56], 2, 0), (th[:16, 56:64], 2, 0), (th[:, 64:80], 2, 0), (th[:, 80:96], 2, 0)])
nA, nB, nC = 5, 6, 5; figs = fa+fb+fc; kA, kB, kC = 0, len(fa), len(fa)+len(fb); LAMP = kA+nA+4; BUB = kB+nB; BUBC = kC+nC; SPLASH = BUBC+4; STARK = SPLASH+2; POST = STARK+1
# ---- colours, set by set
SP = [(0x0f, 0x25, 0x30), (0x0f, 0x15, 0x25), (0x28, 0x30, 0x17), (0x11, 0x21, 0x30)]
def dim(c, k): return c if k == 0 else 0x0f if (c >> 4) < k or k >= 3 or c & 15 > 12 else c-16*k
D = lambda q, k: tuple(dim(c, k) for c in q); sets = []; known = {}
def pset(bg, k=0, back=0x0f, ks=None, sp=SP):
    v = bytes(x for q in [D(q, k) for q in bg]+[D(q, k if ks is None else ks) for q in sp] for x in (dim(back, k), *q))
    assert len(v) == 32
    if v not in known: known[v] = len(sets); sets.append(v)
    return known[v]
BAR = 96; TAU = 2*math.pi; ease = lambda t: t*t*(3-2*t)
def seg(t, pts):
    for (a, u), (c, v) in zip(pts, pts[1:]):
        if t <= c: return u+(v-u)*ease(max(0, (t-a)/(c-a)))
    return pts[-1][1]
def fade(t, N, start=8, out=18): return 3-min(3, max(0, t-start)//8) if t < start+24 else min(3, (t-N+out)//5+1) if t >= N-out else 0
NONE = (0, 0, 255)
def record(scene, ax, ay, f, ps, params, e1=NONE, e2=NONE, bub=255, behind=False):
    ax, ay = int(math.floor(ax)), int(ay)
    if f is None or ax <= -48 or ax > 255 or not 0 <= ay < 232: ax, ay, f = 0, 0, 15
    ex = [v if v[2] != 255 and 0 <= int(v[0]) < 256 and 0 <= int(v[1]) < 232 else NONE for v in (e1, e2)]
    return bytes([ax & 255, ay, f | (0x20 if behind else 0) | (0x80 if ax < 0 else 0), params[0] & 255, params[1] & 255, ps, params[2] & 255, params[3] & 255, *(int(v) for e in ex for v in e), bub, scene])
STAR, MOON, HILL, NAME, NAME2, OFF = (0x01, 0x11, 0x30), (0x17, 0x37, 0x30), (0x01, 0x03, 0x13), (0x15, 0x25, 0x35), (0x25, 0x35, 0x30), (0x0f, 0x0f, 0x0f)
def leap(t, a, b, x0, x1, high):    # from a to b, over the water; and the splash of its landing
    u = (t-a)/(b-a); return x0+(x1-x0)*u, 66-high*4*u*(1-u)
def night(N):
    fall = [(8*BAR+k*48, 8*BAR+k*48+48, -56+k*32, -24+k*32, 26+4*(k % 2)) for k in range(5)]+[(12*BAR, 12*BAR+48, 104, 104, 24), (12*BAR+48, 13*BAR+40, 104, 122, 60)]
    for t in range(N):
        s = 256 if t < 4*BAR else int(256*(1-(t-4*BAR)/150)**3) if t < 4*BAR+150 else 0; beat = t % 24; x, y, f, e1, e2 = 0, 0, None, NONE, NONE
        for a, b, x0, x1, high in fall:
            if a <= t < b: x, y = leap(t, a, b, x0, x1, high); f = 0 if (t-a)/(b-a) < .55 else 2
            if b <= t < b+16: px = min(231, x1+16); e2 = (px, 97, SPLASH+(t-b)//8) if px >= 0 else NONE
        if fall[4][1] <= t < 12*BAR: x, y, f = 104, 66-abs(3*math.sin(t*TAU/48)), 4 if t//24 % 4 == 3 else 3 if t//12 % 2 else 0
        for a in (150, 520, 1010):
            if a <= t < a+34: e1 = (232-(t-a)*5, 4+(t-a)*2, STARK)
        ps = pset((STAR if t//10 % 3 else (0x11, 0x01, 0x30), MOON, HILL, NAME2 if t > 6*BAR and beat < 6 else NAME), fade(t, N))
        yield record(1, x, y, f, ps, (s, s >> 8, t//2 & 63, 0), e1, e2)
W, P, GR, F = (0x01, 0x11, 0x21), (0x04, 0x15, 0x35), (0x0c, 0x1c, 0x3c), (0x03, 0x13, 0x2c)
def reef(N):
    dusk = (0x0f, 0x01, 0x11); V, V2, FI, FI2, fl = (0x03, 0x13, 0x30), (0x03, 0x23, 0x30), (0x03, 0x14, 0x25), (0x04, 0x25, 0x35), (0x0f, 0x03, 0x1c)
    load = 5*BAR+34; SPEED = 768/load; done = 0
    for t in range(N):
        beat = t % 24; chase = t >= 6*BAR
        ax = seg(t, [(0, -56), (110, 70), (230, 104), (360, 60), (470, 96), (560, 120), (640, 168), (740, 150), (830, 186), (900, 152), (990, 188), (1090, 160), (1180, 186), (1240, 176), (1290, 170), (N, 150)])
        ay = 118+seg(t, [(0, 10), (150, -14), (300, 26), (420, -6), (560, 0), (700, 14), (800, -26), (930, 20), (1050, -18), (1200, 10), (1290, 6), (N, 8)])+(3*math.sin(t*.09) if not chase else 4*math.sin(t*.26))
        f = [0, 1, 2, 1][t//(5 if chase else 14) % 4]
        if 5*BAR+40 < t < 6*BAR or t > 1262: f = 3
        gx = seg(t, [(0, -144), (6*BAR-20, -144), (6*BAR+70, 6), (7*BAR+48, -30), (8*BAR, 34), (9*BAR, -8), (10*BAR, 44), (11*BAR, 2), (12*BAR-24, 30), (12*BAR+40, 50), (13*BAR-20, 14), (13*BAR+50, 88), (N, 100)]) if chase or t > load else None
        if gx is None: bx = int(t*SPEED); bk = 0
        else: bx = int(LEFT*8-gx) % 512; bk = 3 if beat in range(1, 9) and chase or 1262 < t < 1296 else 1+(t//9 % 2)
        if t < 5*BAR+30: ps = pset((W, P, GR, F), fade(t, N))
        elif t < 5*BAR+60: ps = pset((dusk, P, GR, fl))
        elif t < 6*BAR: ps = pset(((0x0f, 0x0f, 0x01), D(P, 1), D(GR, 1), (0x0f, 0x0f, 0x0c)))
        elif t > N-34: ps = pset((W, V2, FI2, F), min(3, (t-N+34)//7+1))
        elif t % BAR < 5 and t//BAR % 2 == 0: ps = pset(((0x04, 0x05, 0x15), V2, FI2, (0x04, 0x05, 0x26)))
        else: ps = pset((W, V2, FI2, F)) if beat < 5 else pset((dusk, V, FI, fl))
        # What has just left on the left: the second screen empties, the first takes the giant.
        gone = min(64, max(0, (int(t*SPEED)-256)//8 if t < load else 64)); up = 255
        if done < gone: up = done; done += 1
        elif t == load+4: up = 64
        speed = int(seg(t, [(0, 96), (5*BAR, 96), (6*BAR, 230), (N, 230)])); lamp = NONE if gx is None or gx+99 < 4 or gx+99 > 235 else (gx+99, 69, LAMP+(t >> 2 & 1))
        yield record(2, ax, ay, f, ps, (bx, bx >> 8 & 1 | bk << 1, up, speed), lamp, bub=speed, behind=t > 1284)
def throat(N):
    Q = ((0x06, 0x15, 0x36), (0x05, 0x14, 0x25), (0x03, 0x04, 0x14), OFF); H = ((0x16, 0x26, 0x30), (0x15, 0x25, 0x35), (0x04, 0x14, 0x24), OFF); drops = [(k*31 % 48, k*2.4) for k in range(99)]
    for t in range(N):
        a = t*.026; r = 1+.35*math.sin(t*.017); x = 104+78*math.cos(a)*r; y = 96+58*math.sin(a*1.31)*r
        if t < 60: x, y = x, seg(t, [(0, 10), (60, y)])
        e = []
        for k in (0, 1):
            u = (t+k*30) % 60; q = drops[(t+k*30)//60*2+k][1]; d = 8*math.exp(u/60*2.9); e.append((120+d*math.cos(q), 112+d*.9*math.sin(q), BUB+(3 if u < 18 else 2 if u < 34 else 1 if u < 48 else 0)))
        yield record(3, x, y, t//6 % 6, pset(H if t % 24 < 4 and t >= 2*BAR else Q, fade(t, N)), (t//2, t//3 % 8, 0, 0), *e)
def columns(N):
    cols = [(0x04, 0x15, 0x36), (0x0c, 0x1c, 0x3c), (0x03, 0x13, 0x33), (0x07, 0x27, 0x38)]
    for t in range(N):
        bar = t//BAR; c = cols[bar//2 % 4]; c = (dim(c[1], 0), c[2], 0x30) if t % 48 < 5 and bar >= 4 else c; X = 44*math.sin(t*.0131)+14*math.sin(t*.031); k = fade(t, N)
        if t == 8*BAR or 8*BAR < t < 8*BAR+6: c = (0x30, 0x30, 0x30)
        rot = int(t*1.1+70*math.sin(t*.019)); q = t*.05; back = math.sin(q) < 0
        yield record(4, 104+X+92*math.cos(q), 96+60*math.sin(t*.0171)+14*math.sin(q), t//7 % 6, pset((c, c, c, c), k), (t//2, rot, int(192-X), 0 if bar < 8 else 1), bub=120, behind=back)
wide = lambda y: 3+y*.7
def city(N):
    sky, one, two, st = (0x01, 0x11, 0x38), (0x01, 0x15, 0x35), (0x01, 0x1c, 0x3c), (0x03, 0x13, 0x25); pos = 0.; old = 0
    posts = [((-1)**k*2.4, 14+k*6.5) for k in range(200)]
    for t in range(N):
        g = seg(t, [(0, 0), (4*BAR, 1), (N, 1)]); s = g*(1.7*math.sin(t*.0125)+.7*math.sin(t*.029)); lean = s-old; old = s; pos += (4 if t < 8*BAR else 5.5)/64; e = []
        for a, Z in posts:
            z = Z-pos
            if 2.7 < z < 40: w = 160/z; x = 128+(a-s)*w; y = 144+(w-3)/.7; k = 0 if w < 10 else 1 if w < 17 else 2 if w < 32 else 3; wd = (8, 8, 16, 16)[k]; e.append((x-wd/2, y-(16, 16, 32, 32)[k], POST+k))
        e = [v for v in e if 0 <= v[0] < 250 and v[1] < 200][:2]+[NONE]*2
        x = 104+lean*700; y = 150+4*math.sin(t*TAU/48); f = 2 if lean > .012 else 1 if t//12 % 2 else 0
        for a in (8*BAR, 12*BAR, 16*BAR):
            if a <= t < a+BAR: u = (t-a)/BAR; y -= 112*4*u*(1-u); f = 0 if u < .5 else 2
        if t < 60: x = seg(t, [(0, -56), (60, x)])
        if t > N-90: x += (t-N+90)**2/40
        mood = t//BAR//4 % 5; st = ((0x03, 0x13, 0x25), (0x0c, 0x1c, 0x3c), (0x04, 0x14, 0x35), (0x01, 0x12, 0x2c), (0x03, 0x13, 0x25))[mood]; sky = ((0x01, 0x11, 0x38), (0x03, 0x13, 0x3c), (0x04, 0x14, 0x37), (0x02, 0x12, 0x35), (0x01, 0x11, 0x38))[mood]; one, two = (sky[0], 0x15, 0x35), (sky[0], 0x1c, 0x3c)
        hit = t % 24 < 5; yield record(5, x, y, f, pset((sky, (sky[0], 0x25, 0x30) if hit and t//24 % 2 else one, (sky[0], 0x2c, 0x30) if hit and t//24 % 2 == 0 else two, (st[0], st[2], 0x30) if hit and t > 8*BAR else st), fade(t, N)), (int(s*32), int(pos*64), int(s*9), int(s*22)), e[0], e[1])
def dawn(N):
    skies = [(0x0f, MOON, HILL), (0x01, (0x17, 0x27, 0x38), (0x0f, 0x03, 0x13)), (0x03, (0x16, 0x27, 0x38), (0x0f, 0x02, 0x04)), (0x04, (0x16, 0x26, 0x37), (0x0f, 0x03, 0x05)), (0x14, (0x26, 0x37, 0x30), (0x03, 0x04, 0x05)), (0x24, (0x37, 0x38, 0x30), (0x04, 0x05, 0x15))]
    ink = [NAME, NAME, (0x25, 0x35, 0x30), (0x25, 0x35, 0x30), (0x35, 0x30, 0x30), (0x30, 0x30, 0x30)]
    hops = [(BAR, 2*BAR, 60, 104, 60)]+[(b*BAR, b*BAR+48, 104, 104, 24) for b in (4, 5, 6, 7, 10, 11)]+[(8*BAR, 9*BAR, 104, 104, 64), (12*BAR, 13*BAR, 104, 104, 64)]
    for t in range(N):
        s = 0 if t < 7*BAR+48 else 256 if t > 8*BAR+48 else int(256*ease((t-7*BAR-48)/BAR)); i = min(5, max(0, (t-3*BAR)//(2*BAR)+1)); back, sun, hill = skies[i]; name = ink[i]
        name = (back,)*3 if t < 2*BAR else D(name, max(0, 2-(t-2*BAR)//10)); x, y, f, e1, e2 = 104, 66-abs(3*math.sin(t*TAU/48)), 4 if t//24 % 4 == 3 else 3 if t//12 % 2 else 0, NONE, NONE
        if t < BAR: f = None
        for a, b, x0, x1, high in hops:
            if a <= t < b: x, y = leap(t, a, b, x0, x1, high); f = 0 if (t-a)/(b-a) < .55 else 2
            for q, px in ((a, x0), (b, x1)):
                if q <= t < q+16: e2 = (px+16, 97, SPLASH+(t-q)//8)
        water = (dim(back, 1) if back != 0x0f else 0x01, (0x11, 0x11, 0x13, 0x15, 0x25, 0x35)[i], 0x30); yield record(6, x, y, f, pset((water, sun, hill, name), fade(t, N, out=40) if t < N-40 else min(3, (t-N+40)//10+1), back), (s, s >> 8, t//2 & 63, 0), e1, e2)
fr = song.frames(); LEN = [14, 14, 14, 16, 18, 16]; assert sum(LEN)*BAR == len(fr); rec = []
for make, n in zip((night, reef, throat, columns, city, dawn), LEN): r = list(make(n*BAR)); assert len(r) == n*BAR; rec += r
story = b''.join(rec); assert len(sets) < 255; print(len(sets), 'sets of colours')
# ---- tables, 8 KB each: water, throat, columns, street
rnd = lambda v: int(math.floor(v+.5))
wave = bytes(rnd(6+(.5+l/128*3.6)*math.sin(26*math.log(1+l/14)-p*TAU/64)+(.2+l/128*1.4)*math.sin(l*.9+2*p*TAU/64)) for p in range(64) for l in range(128))
sway = bytes(rnd(32+(10+20*abs(l-30)/30)*math.sin(p*TAU/64+l*.05)) for p in range(64) for l in range(64)).ljust(8192, b'\0')
twist = bytes(rnd(30*math.sin(p*TAU/64+l*TAU/120)+16*math.sin(2*p*TAU/64-l*TAU/53)) & 127 for p in range(64) for l in range(128))
steer = bytes(min(255, rnd(p/64*2*wide(min(l, 95)))) for p in range(64) for l in range(128))
nts = b''.join(NT)+giantnt; assert len(nts) == 6*2048+len(giantnt)
banks = [nts[i:i+8192].ljust(8192, b'\xff') for i in range(0, len(nts), 8192)]; TABB = len(banks); banks += [wave, sway, twist, steer]; STORYB = len(banks); banks += [story[i:i+8192].ljust(8192, b'\0') for i in range(0, len(story), 8192)]; SONGB = len(banks)
cur = b''
for q in song.stream(fr):
    if len(cur)+len(q)+1 > 8192: banks.append((cur+b'\xff').ljust(8192, b'\0')); cur = b''
    cur += q
banks.append(cur.ljust(8192, b'\0')); print(len(banks), 'banks,', len(banks)-SONGB, 'of song'); assert len(banks) <= 62; banks += [bytes(8192)]*(62-len(banks))
open('build/banks.bin', 'wb').write(b''.join(banks)); open('build/chr.bin', 'wb').write(b''.join(CH).ljust(262144, b'\0'))
def db(n, v): return f'{n}:\n'+''.join('\t.db '+','.join(str(int(x)) for x in v[i:i+16])+'\n' for i in range(0, len(v), 16))
def dw(n, v): return f'{n}:\n\t.dw '+','.join(v)+'\n'
o = f'FRAMES = {len(fr)}\nTABB = {TABB}\nSTORYB = {STORYB}\nSONGB = {SONGB}\nGIANTB = 1\nGIANTA = 0xb000\n'.replace('0xb000', '0x9000')+'\t.bndry 256\n'+db('sine', [int(round(2.6*math.sin(i*2*math.pi/64)+1.2*math.sin(i*2*math.pi/32*3)))+4 for i in range(256)])
o += db('streetz', [int(64*160/wide(y)) & 127 for y in range(96)])+db('streetw', [min(255, rnd(wide(y))) for y in range(96)])+'\t.bndry 256\n'+db('rowlo', [(l*4 & 0xf8) << 2 & 255 for l in range(64)])+db('rowy', [l*4 & 255 for l in range(64)])+db('rowbank', [l//12*4 if l % 12 == 0 and l < 60 else 0 for l in range(64)])
o += db('sets', b''.join(sets))+''.join(db(f'fig{k}', [v for p in q for v in p]+[255]) for k, q in enumerate(figs))+dw('kinds', [f'fig{k}' for k in range(len(figs))])
for n, k, c in (('A', kA, nA), ('B', kB, nB), ('C', kC, nC)): o += dw('axo'+n, [f'fig{k+j}' for j in range(c)])+dw('bub'+n, [f'fig{k+c+j}' for j in range(4)])
open('build/data.inc', 'w').write(o); print(len(fr), 'frames,', len(sets)*32, 'bytes of colours,', len(known))
