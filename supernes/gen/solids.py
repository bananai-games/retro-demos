"""Scene 5: solids by the Super FX. Here a solid is turned, sorted and cut into slices; the chip
fills thirty pictures a second, plain in two alternating colours or with a drawing on every face."""
import sys; sys.path.insert(0, '../shared')
from snes import *
import valley, models
BAR = 112
def rot(a, b, c): ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c); Y = np.array(((ca, 0, sa), (0, 1, 0), (-sa, 0, ca))); X = np.array(((1, 0, 0), (0, cb, -sb), (0, sb, cb))); Z = np.array(((cc, -sc, 0), (sc, cc, 0), (0, 0, 1))); return Z@X@Y
def slices(P):      # a convex outline: (top, height, left side and its step, right side and its step)
    P = [(float(x), float(y)) for x, y in P]; row = lambda y: math.ceil(y-.5); n = len(P); cut = sorted({row(y) for _, y in P}); E = [(P[i], P[(i+1) % n]) for i in range(n)]; o = []
    for a, b in zip(cut, cut[1:]):
        a, b = max(a, 0), min(b, 160)
        if a >= b: continue
        m = (a+b)/2; X = sorted((x0+(m-y0)*(x1-x0)/(y1-y0), x0+(a+.5-y0)*(x1-x0)/(y1-y0), (x1-x0)/(y1-y0)) for (x0, y0), (x1, y1) in E if min(row(y0), row(y1)) <= a and max(row(y0), row(y1)) >= b and y0 != y1)
        if len(X) >= 2: o.append((a, b-a, *X[0][1:], *X[-1][1:]))
    return o
fx8 = lambda v: round(v*256); inside = lambda v: max(0, min(65535, fx8(v)))
def flat(m, pose, size, ramp):
    v = np.array(m.v)@rot(*pose).T*size; z = v[:, 2]; k = 420/(420-z); s = np.stack((128+v[:, 0]*k*1.12, 80-v[:, 1]*k), 1); L = np.array((-.45, .62, .64)); L = L/np.linalg.norm(L); F = []
    for c, ink, sb, both, nn in m.f:
        q = s[list(c)]; area = sum(q[i][0]*q[(i+1) % len(c)][1]-q[(i+1) % len(c)][0]*q[i][1] for i in range(len(c))); n = rot(*pose)@(np.array(nn)/127); eye = np.array((0, 0, 420))-v[list(c)].mean(0); see = n@eye
        if see < 0 and not both: continue
        if see < 0: n = -n
        sh, bias = sb & 15, sb >> 4; l = max(0, n@L)*.8+.2; h = n@(L+np.array((0, 0, 1)))/np.linalg.norm(L+np.array((0, 0, 1))); t = min(sh-1, l*(sh-1)*1.05+(max(0, h)**24)*1.2); a = int(t); f = t-a; lo, hi = ink+a, ink+min(sh-1, a+1); col = lo*17 if f < .3 else hi*17 if f > .75 else lo | hi << 4; F.append((z[list(c)].mean()+bias*4*size, q, col))
    b = bytearray()
    for _, q, col in sorted(F, key=lambda f: f[0]):
        for y, h, xl, dl, xr, dr in slices(q):
            if abs(dl) < 127 and abs(dr) < 127: b += bytes([h, y, col, 0])+w16(inside(xl+.5), fx8(dl), inside(xr+.5), fx8(dr))
    return bytes(b)+b'\0'
CUBE = [((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, 0, -1), (0, 1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (1, 0, 0), (0, 0, -1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1))]
def cube(pose, size, cx, cy, tv):
    R = rot(*pose); b = bytearray()
    for i, (n, u, v) in enumerate(CUBE):
        n, u, v = (R@np.array(q, float) for q in (n, u, v))
        if n[2] <= .02: continue
        asp = 1.12; c = n*size; U, V = u*size, v*size; corner = lambda a, d: (cx+(c[0]+a*U[0]+d*V[0])*asp, cy-(c[1]+a*U[1]+d*V[1])); q = [corner(*k) for k in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        M = np.array(((U[0]*asp, V[0]*asp), (-U[1], -V[1]))); I = np.linalg.inv(M); o = np.array((cx+c[0]*asp, cy-c[1])); du, dv = I[0]*39.4, -I[1]*39.4; tu, tw = i % 3*80+40, tv+i//3*80+40
        for y, h, xl, dl, xr, dr in slices(q):
            if h > 255 or abs(dl) > 120 or abs(dr) > 120: continue
            tex = lambda x, yy: (tu+du@(np.array((x, yy))-o), tw+dv@(np.array((x, yy))-o)); u0, v0 = tex(xl+.3, y+.5); b += bytes([h, y])+w16(fx8(v0), fx8(dv[1]+dv[0]*dl), fx8(u0), fx8(du[1]+du[0]*dl), inside(xl+.5), fx8(dl), inside(xr+.5), fx8(dr), fx8(dv[0]), fx8(du[0]))
    return bytes(b)+b'\0'
def pack(L):      # lists, whole within a bank
    at = []; b = bytearray(); start = 0
    out = []
    for l in L:
        if len(b)+len(l) > 65536: base = put(None, b); out += [base+a for a in at]; at = []; b = bytearray()
        at.append(len(b)); b += l
    base = put(None, b); return out+[base+a for a in at]
def make(N):
    s = Script(); fc = Image.open('assets/faces.png'); a = np.array(fc); page = np.zeros((160, 256), 'uint8'); page[:, :240] = a; blob.extend(bytes(-len(blob) % 65536)) if len(blob) % 65536 > 65536-41200 else None; blob.extend(bytes(-len(blob) % 256)); snes_holes, holes[:] = holes[:], []; fa = put(None, page.tobytes()); holes[:] = snes_holes; tv = (fa >> 8) & 255; assert not fa & 255; assert tv+160 <= 256
    pl = np.asarray(Image.open('assets/plasma.png')).astype(float)/255; D = np.tile(B8, (16, 8)); i = 1+np.clip(np.floor(pl*15+D*.9), 0, 14).astype(int); T = [i[y:y+8, x:x+8] for y in range(0, 128, 8) for x in range(0, 64, 8)]; m = np.zeros((32, 32), int); m[4:24] = np.arange(32)[None]*20+np.arange(20)[:, None]; mm = 128+np.arange(32)[:, None] % 16*8+np.arange(32)[None] % 8 | 2 << 10
    s.vram(0, bytes(49152)).vram(0x2800, w16(*m.ravel())).vram(0x5800, b''.join(tile(t) for t in T)).vram(0x2c00, w16(*mm.ravel()))
    F = Figures(); pic = lambda n: Image.open(f'assets/figures/{n}.png')
    for g in (('one-walk1', 'one-jump'), ('two-walk1', 'two-jump'), [f'gem{k}-{i}' for k in (1, 3) for i in range(4)], ('spark1', 'spark2')): p = F.palette([pic(n) for n in g]); [F.add(n, pic(n), p) for n in g]
    s.vram(0x6000, F.data()).colours(0, bytes(256)).colours(128, F.colours()).regs(r2101=0x63, r2105=1, r2107=0x28, r2108=0x2c, r210B=0x50, r212C=0x13, r212D=0, r2130=0, r2131=0, r210D=0, r212E=0).regs(r210D=0).regs(r210E=0xff).regs(r210E=0xff)
    t1, t2 = 5*BAR, 9.5*BAR; L = []; CU = {}
    for t in range(0, int(t1), 2): size = seg(t, [(0, 3), (BAR, 52), (2*BAR, 56), (3*BAR, 47), (4.5*BAR, 58), (t1, 4)])*(1+.05*math.exp(-(t % 28)/7)); CU[t] = len(L); L.append(cube((t*.031, .55*math.sin(t*.017)+t*.012*(t > 2*BAR), .3*math.sin(t*.013)), size, 128+18*math.sin(t*.019), 80, tv))
    K = 50; M = [models.fish(), models.axolotl()]; loop = {}
    for j, m in enumerate(M):
        big = (.76, .82)[j]
        for k in range(K): p = 2*math.pi*k/K; loop[j, k] = len(L); L.append(flat(m, (p+(.0 if j else 0), .22*math.sin(p*2)+(.1 if j else 0), .14*math.sin(p)), big, None))
        for k in range(9): q = (k+1)/10; loop[j, 'in', k] = len(L); L.append(flat(m, (-2*math.pi*(1-ease(q)), 0, 0), big*ease(q)*(1+.18*math.sin(math.pi*q)), None))
    at = pack(L); print('  lists', len(L), sum(map(len, L))//1024, 'KB, longest', max(map(len, L)))
    c8 = lambda P: cg([tuple(int(v)*255//7 for v in q) for q in P[1:]]); fp = np.array(fc.getpalette()[:48]).reshape(16, 3); sp = put(None, cg(fp[1:])+c8(models.FISH)+c8(models.AXO)); PH = 120; HU = [[(20, 0, 60), (90, 10, 130), (240, 60, 150), (255, 170, 80), (90, 10, 130)], [(0, 14, 50), (0, 70, 120), (20, 190, 190), (150, 250, 190), (0, 70, 120)], [(30, 0, 50), (130, 20, 90), (255, 120, 60), (255, 230, 120), (130, 20, 90)]]; pb = b''
    for h in HU:
        h = np.array(h, float)*.62
        for f in range(PH): pb += cg([(h[int(q)]*(1-q % 1)+h[(int(q)+1) % 5]*(q % 1)) for q in [((j/15*2.5+f/PH*5) % 5) for j in range(15)]])
    pa = put(None, pb); rec = b''
    for t in range(N):
        if t < t1: part, l, tx = 0, at[CU[int(t)//2*2]], fa >> 16
        else:
            j = 0 if t < t2 else 1; part = j+1; k = int(t-(t1, t2)[j]); end = (t2, N)[j]-t; tx = 0
            l = at[loop[j, 'in', k//3]] if k < 27 else at[loop[j, 'in', max(0, int(end)//3)]] if end < 27 and j == 0 else at[loop[j, (k-27)//3 % K]]
        beat = math.exp(-(t % 28)/7); o = []
        if t % 2 == 0:
            for i in (0, 1): up = abs(math.sin(math.pi*(t+14*i)/28))*20; o += F.at(('one', 'two')[i]+('-jump' if up > 7 else '-walk1'), 28+i*200, 166-up, i)
            for i in range(10): p = t*.03+i*2*math.pi/10; z = math.sin(p); o += F.at(f'gem{1+2*(i % 2)}-{1 if z > .5 else 2 if z > -.3 else 3}', 128+104*math.cos(p), 112+26*z+10*math.sin(t*.02), 0, 3 if z > 0 else 0)
            show = MAKE['shows'].add(o)
        br = round(seg(t, [(0, 0), (16, 15), (N-30, 15), (N-1, 0)])); rec += frame(br, 0, show, 0, w16(round(40*math.sin(t*.011)+t*.4), round(30*math.sin(t*.017)-t*.3), pa+part*PH*30+(t+int(6*beat)) % PH*30, sp+part*30, l & 0xffff, l >> 16, tx))
    return dict(script=s, rec=put(None, rec), n=N, size=len(rec)//N, hdma=0, hook='solids', body='shapes', defs=dict(PLASMA=pa, SOLIDPAL=sp))
