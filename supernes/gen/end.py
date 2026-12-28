"""Scene 6: the beach. The tide is see-through (half itself, half what is behind); the words wave
and shine a line at a time."""
from snes import *
from sign import lines
BAR = 112
def make(N):
    s = Script(); a = np.asarray(Image.open('assets/beach.png')).astype(float); T = [np.zeros((8, 8), int)]; at = {bytes(64): 0}; m = np.zeros((32, 32), int); cols = []
    for k, (r0, r1) in enumerate(((0, 11), (11, 20), (20, 28))):
        p = kmeans(a[r0*8:r1*8], 15); cols.append(p); i = fit(a[r0*8:r1*8], p, 8)+1; t, mm = tiles(i, pal=2+k, first=len(T)); T += t; m[r0:r1] = mm
    assert len(T) <= 768, len(T); print('  beach', len(T)); td = np.array(Image.open('assets/tide.png')); tp = Image.open('assets/tide.png').getpalette()[:48]; tp = np.array(tp+[0]*(48-len(tp))).reshape(-1, 3); tt, tm = tiles(td, pal=1, prio=1); b1 = np.zeros((32, 32), int); b1[24:30] = np.tile(tm, (1, 4)); b1[30:] = 0
    wd = np.array(Image.open('assets/words.png')); nw = wd.shape[0]//48; wt = [put(None, b''.join(tile(wd[k*48+y:k*48+y+8, x:x+8], 2) for y in range(0, 48, 8) for x in range(0, 256, 8))) for k in range(nw)]; b3 = np.full((32, 32), 192 | 1 << 13); b3[3:9] = np.arange(192).reshape(6, 32) | 1 << 13
    s.vram(0, b''.join(tile(t) for t in T)).vram(0x3000, b''.join(tile(t) for t in tt)).vram(0x4000, bytes(4096)).vram(0x4800, w16(*m.ravel())).vram(0x4c00, w16(*b1.ravel())).vram(0x5000, w16(*b3.ravel())).vram(0x5400, w16(*[192 | 1 << 13]*1024))
    F = Figures(); pic = lambda n: Image.open(f'assets/figures/{n}.png')
    for g in (('one-walk1', 'one-jump'), ('two-walk1', 'two-jump'), ('three-walk1', 'three-jump'), ('four-walk1', 'four-jump'), ('crab-walk', 'hermit-walk', 'star-walk'), ('urchin-walk', 'octopus-walk', 'jelly-walk'), ('puffer-walk', 'cuttle-walk'), ('spark0', 'spark1', 'spark2')):
        p = F.palette([pic(n) for n in g]); [F.add(n, pic(n), p) for n in g]
    s.vram(0x6000, F.data()).colours(0, cg([(0, 0, 0), (255, 200, 80), (255, 255, 255), (60, 20, 90)], 16)+cg(tp)+b''.join(cg([(0, 0, 0), *p]) for p in cols)).colours(128, F.colours())
    P = 32; col = b''; wav = b''
    for f in range(P):
        p = 2*math.pi*f/P; col += bytes([20])+w16(0, 0x101*0+0) [:0]+w16(0x0101, 0x2bff)+lines([w16(0x0101, rgb15(np.clip(np.array((255, 176, 70))+np.array((0, 70, 150))*(.5+.5*math.sin(y*.16-p))**2, 0, 255))) for y in range(60)]); wav += bytes([20])+w16(0)+lines([w16(round(2.6*math.sin(y*.11+p))) for y in range(60)])
    ca, wa = put(None, col), put(None, wav); s.regs(r2101=0x63, r2105=9, r2107=0x4c, r2108=0x48, r2109=0x52, r210B=0x03, r210C=4, r212C=0x17, r212D=0x12, r2130=2, r2131=0x41, r212E=0, r210F=0, r4310=3, r4311=0x21, r4314=ca >> 16, r4320=2, r4321=0x11, r4324=wa >> 16).regs(r210F=0, r2110=0xff).regs(r2110=0xff)
    when = [(0, 0), (2.6, 1), (5, 2), (7.6, 3), (11.4, 4)]; r = np.random.default_rng(9); boom = [(float(q*BAR), 40+r.integers(0, 176), 34+r.integers(0, 60), r.random()) for q in (0.5, 1, 1.5, 2.25, 3.5, 5.5, 8, 8.5, 9, 9.5, 10, 10.25, 10.5, 10.75, 11, 11.5, 12, 12.25, 12.5, 12.75, 13)]; rec = b''
    beasts = 'crab hermit star urchin octopus jelly puffer cuttle'.split(); who = ('one', 'two', 'three', 'four')
    for t in range(N):
        b = t/BAR; k = max(i for i, (w, _) in enumerate(when) if b >= w); t0 = when[k][0]*BAR; te = when[k+1][0]*BAR if k+1 < len(when) else 1e9; rise = 90*(1-min(1, (t-t0)/26))**2+(90*max(0, (t-te+22)/22)**2 if t > te-22 else 0); load = MAKE['loads'].add((wt[k], 0x4000, 3072)) if t in (round(t0), round(t0)+1, round(t0)+2) else 0
        beat = t % 28/28; o = []
        if t % 2 == 0:
            line = t < 7.2*BAR
            for i, w in enumerate(who):
                up = 15*math.sin(math.pi*((beat*2+i*.25) % 1)) if not line else 7*abs(math.sin(t*.14+i)); x = -30-i*52+t*1.05 if line else seg(t, [(7.2*BAR, -240+i*56), (8.4*BAR, 44+i*56), (N, 44+i*56)]); o += F.at(f'{w}-'+('jump' if up > 6 else 'walk1'), x, 192-up) if x < 290 else []
            for i, w in enumerate(beasts):
                up = 9*math.sin(math.pi*((beat*2+i*.125) % 1)) if not line else 5*abs(math.sin(t*.17+i*2)); x = -250-i*46+t*1.05 if line else seg(t, [(7.2*BAR, 286+i*38), (8.6*BAR, 24+i*38), (N, 24+i*38)]); o += F.at(f'{w}-walk', x, (194 if line else 150)-up) if x < 280 and (line or i < 6) else []
            for q, x, y, p in boom:
                e = t-q
                if 0 <= e < 54:
                    rad = 46*(1-math.exp(-e/14)); n = 14
                    for j in range(n): c = 2*math.pi*j/n+p; o += F.at('spark2' if e < 12 else 'spark1' if e < 34 or (e//2+j) % 2 else 'spark0', x+rad*math.cos(c)*1.1, y+rad*math.sin(c)+e*e*.006, 0, 2)
            show = MAKE['shows'].add(o)
        br = round(seg(t, [(0, 0), (24, 15), (N-70, 15), (N-4, 0)])); swell = round(5*math.sin(t*.023)-4)
        rec += frame(br, 0, show, load, w16(ca+(t//2 % P)*(len(col)//P), wa+(t//2 % P)*(len(wav)//P), round(t*.5+6*math.sin(t*.03)), swell, round(rise)))
    return dict(script=s, rec=put(None, rec), n=N, size=len(rec)//N, hdma=6, hook='end')
