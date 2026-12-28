"""Scene 2: over the islands. The Super FX works out the plane, a line at a time; Mode 7 draws it."""
from snes import *
from sign import lines
BAR = 112; F0 = 220.
def two(rows):      # three colour parts a line and only two may be said: the two that are most wrong
    now = [-9., -9., -9.]; o = []
    for i, r in enumerate(rows):
        r = np.clip(np.asarray(r)/255*31+(.25 if i % 2 else -.25), 0, 31); e = sorted(range(3), key=lambda k: -abs(now[k]-r[k]))[:2]; b = b''
        for k in e: now[k] = int(round(r[k])); b += bytes([(0x20, 0x40, 0x80)[k] | now[k]])
        o.append(b)
    return lines(o)
SKY = [((40, 100, 220), (150, 214, 250), (90, 130, 160)), ((74, 40, 130), (255, 150, 70), (170, 80, 50)), ((4, 6, 34), (50, 50, 130), (20, 24, 70))]
def make(N):
    w = np.array(Image.open('assets/world.png')); m = np.array(Image.open('assets/world_map.png')); hgt = np.array(Image.open('assets/world_height.png'))//30; pal = np.array(Image.open('assets/world.png').getpalette()).reshape(-1, 3)[:44].astype(float)
    v7 = np.empty(32768, 'uint8'); v7[0::2] = m.ravel(); v7[1::2] = np.concatenate([w[i//16*8:i//16*8+8, i % 16*8:i % 16*8+8].ravel() for i in range(256)])
    cl = np.asarray(Image.open('assets/clouds.png')).astype(float); cp = kmeans(cl[..., :3][cl[..., 3] > 0], 15); ci = np.where(cl[..., 3] > 0, fit(cl[..., :3], cp, 10)+1, 0); ct, cm = tiles(ci, pal=7); cm = np.vstack([cm, np.zeros((24, 64), int)]); assert len(ct) < 384, len(ct)
    F = Figures(); pic = lambda n: Image.open(f'assets/figures/{n}.png'); G = [('one-fly0',), ('two-fly0',), [f'palm{i}' for i in range(5)], [f'tower{i}' for i in range(3)], ('kraken0', 'kraken-far')]
    for g in G:
        p = F.palette([pic(n) for n in g]); [F.add(n, pic(n), p) for n in g]
    op = [np.array([(0, 0, 0), *p]) for p in F.pals]
    r = np.random.default_rng(12); trees = []
    while len(trees) < 90:
        x, y = r.integers(0, 1024, 2); c = hgt[y//8, x//8]
        if c in (3, 4, 5) and all(abs(x-a)+abs(y-b) > 34 for a, b, k in trees): trees.append((int(x), int(y), 1 if c == 3 and r.random() < .3 else 0))
    recip = put(None, w16(*(32767//max(1, n) for n in range(256)))); A = dict(memo={}, pal={}, tab={}); pb = bytearray()
    def table(h, kind):
        k = (h, kind)
        if k not in A['tab']:
            L = 224-h
            if kind < 3: p = (0, 0x400, 0x800)[kind]; z = 2 if kind == 2 else 4; b = bytes([h])+w16(p)+bytes([0x80 | 64])+w16(p)+bytes([0x80 | L-64])+w16(p+64*z)+b'\0'
            elif kind == 3: b = bytes([h, 1, 1, 7, 0])
            else: b = bytes([h, 0x12, 1, 0x11, 0])
            A['tab'][k] = b
        return k
    s = Script().vram(0, v7.tobytes()).vram(0x4000, b''.join(tile(t) for t in ct)).vram(0x5800, w16(*cm[:32, :32].ravel(), *cm[:32, 32:].ravel())).vram(0x6000, F.data()).regs(r2101=0x63, r2105=7, r2108=0x59, r210B=0x40, r211A=0, r212C=0x12, r212D=0, r2130=0, r2131=0x21, r4310=0x43, r4311=0x1b, r4317=0x70, r4320=0x43, r4321=0x1d, r4327=0x70, r4330=0x42, r4331=0x0e, r4337=0x70, r4340=0, r4341=5, r4350=0, r4351=0x2c, r4360=2, r4361=0x32)
    x, y, a = 512., 900., 0.; recs = []; fogs = {}; pals = {}
    for t in range(N):
        b = t/BAR; beat = math.exp(-(t % 28)/7)
        turn = seg(t, [(0, 0), (1.5*BAR, .2), (3*BAR, .75), (4*BAR, -.2), (5.5*BAR, -.8), (7*BAR, .3), (8.5*BAR, .9), (10*BAR, -.5), (12*BAR, -1.), (13*BAR, .6), (N, 1.2)]); a += turn*.0125
        z = seg(t, [(0, 118), (2*BAR, 62), (4*BAR, 44), (6*BAR, 78), (8*BAR, 40), (10*BAR, 96), (12*BAR, 46), (N, 120)]); sp = seg(t, [(0, 1.6), (2*BAR, 2.6), (8*BAR, 3.1), (N, 3.4)]); x = (x+math.sin(a)*sp) % 1024; y = (y-math.cos(a)*sp) % 1024
        h = int(round(seg(t, [(0, 60), (2*BAR, 92), (4*BAR, 98), (6*BAR, 80), (8*BAR, 100), (10*BAR, 72), (12*BAR, 98), (N, 70)]))); day = seg(t, [(0, 0), (4*BAR, 0), (7*BAR, 1), (9*BAR, 1), (12*BAR, 2), (N, 2)]); step = int(round(day*6))
        if (h, step) not in fogs:
            q = step/6; i = min(1, int(q)); f = q-i; top, low, haze = (np.array(SKY[i][k])*(1-f)+np.array(SKY[i+1][k])*f for k in range(3)); rows = [top+(low-top)*(j/h)**1.6 for j in range(h)]+[haze*1.25*math.exp(-(j/17)**1.2) for j in range(224-h)]; fogs[h, step] = two(rows)
        if step not in pals or 1:
            g = t//5 % 8; k = (step, g)
            if k not in pals:
                q = step/6; i = min(1, int(q)); f = q-i; tint = np.array(((1, 1, 1), (1.02, .74, .72), (.36, .42, .78))[i])*(1-f)+np.array(((1, 1, 1), (1.02, .74, .72), (.36, .42, .78))[i+1])*f; pp = pal.copy()
                sea = [pal[13].copy(), pal[9]*1.05]
                for j in range(8): d = (j-g) % 8; pp[36+j] = np.array((235, 250, 255)) if d == 0 else np.array((130, 190, 230)) if d in (1, 7) else pal[6+j % 2]
                o1 = np.vstack([pp*tint, np.zeros((68, 3)), (0, 0, 0), cp*tint]); pals[k] = len(pb); pb += cg(np.clip(o1, 0, 255)); t2 = tint*.6+.4; pals['o', step] = len(pb); pb += b''.join(cg(np.clip(p*(t2 if n > 1 else tint*.35+.65), 0, 255)) for n, p in enumerate(op))+bytes(32*(8-len(op)))
        ca, sa = math.cos(a), math.sin(a); o = []
        if t % 2 == 0:
            lean = turn*26
            for i in (0, 1): sx = 128+(-34 if i == 0 else 34)+lean+7*math.sin(t*.03+i*2.4); sy = seg(t, [(0, -60), (1.4*BAR, 118), (N-BAR, 118), (N, -60)])+(12 if i else 0)+6*math.sin(t*.047+i*1.7)-5*beat*(i == t//28 % 2); o += F.at(('one', 'two')[i]+'-fly0', sx, sy, 1 if turn > 0.05 and i == 9 else 0)
            for t0, near, x0, dx in ((5.5*BAR, 0, 60, .9), (7.6*BAR, 1, 20, 2.1), (9.1*BAR, 1, 236, -2.1), (12*BAR, 1, 40, 1.6)):
                k = t-t0
                if 0 <= k < 100: o += F.at('kraken0' if near else 'kraken-far', x0+dx*k, (h+(70 if near else 26))-(150 if near else 60)*4*(k/100)*(1-k/100)+(48 if near else 24), dx > 0, 2)
            P = []
            for X, Y, k in trees:
                rx, ry = (X-x+512) % 1024-512, (Y-y+512) % 1024-512; d = rx*sa-ry*ca; l = rx*ca+ry*sa
                if d > 40 and d < 430:
                    n = z*F0/d; px = 128+l*F0/d; tall = (26 if k == 0 else 40)*F0/d
                    if h+n < 236 and -20 < px < 276: P.append((d, px, h+n, tall, k))
            for d, px, py, tall, k in sorted(P)[:26]:
                hs = (62, 44, 30, 20, 12) if k == 0 else (64, 44, 26); i = min(range(len(hs)), key=lambda j: abs(math.log(hs[j]/tall))); nme = ('palm', 'tower')[k]+str(i); o += F.at(nme, px, py-F.pic[nme][2]/2+1, 0)
            show = MAKE['shows'].add(o)
        br = round(seg(t, [(0, 0), (24, 15), (N-24, 15), (N-1, 2)])); L = 224-h; q = 32767
        recs.append((br, show, [table(h, j) for j in range(5)], (h, step), (min(32767, round(z*256)), round(ca*q), round(sa*q), round(F0-h+y), L, round(x), round(y), round(a*120+t*.3), pals[step, t//5 % 8], pals['o', step], 63-h)))
    TA = {}; tb = b''
    for k, b in A['tab'].items(): TA[k] = len(tb); tb += b
    ta = put(None, tb); fa = {}; fb = b''
    for k, b in fogs.items(): fa[k] = len(fb); fb += b
    fo = put(None, fb); wp = put(None, bytes(pb)); s.regs(r4314=ta >> 16, r4324=ta >> 16, r4334=ta >> 16, r4344=ta >> 16, r4354=ta >> 16, r4364=fo >> 16)
    print('  fogs', len(fogs), len(fb), 'palettes', len(pb), 'clouds', len(ct))
    rec = b''.join(frame(br, 0, sh, 0, w16(*(ta+TA[k] for k in tk), fo+fa[fk], *p)) for br, sh, tk, fk, p in recs); n = len(rec)//N
    i = 0; half = 65536//n; assert len(rec) < 65536
    return dict(script=s, rec=put(None, rec), n=N, size=n, hdma=0x7e, hook='flight', defs=dict(RECIP=recip+4, WORLDPAL=wp))
