"""Scene 3: the dark. The Super FX cuts two circles of light; outside the first the colours are
taken away, outside the second the ruins are not drawn at all."""
from snes import *
from sign import lines
BAR = 112
def make(N):
    s = Script(); vp = []
    for k, (n, base, at) in enumerate((('ruins', 0, 0x5000), ('far', 0x3000, 0x5800))):
        a = np.asarray(Image.open(f'assets/{n}.png')).astype(float); p = kmeans(a[..., :3][a[..., 3] > 128], 15); i = np.where(a[..., 3] > 128, fit(a[..., :3], p, 9)+1, 0); T, m = tiles(i, pal=k, first=0); m = np.vstack([m, np.zeros((32-m.shape[0], 64), int)]); print('  ', n, len(T)); assert len(T) <= (768, 512)[k]
        s.vram(base, b''.join(tile(t) for t in T)).vram(at, w16(*m[:, :32].ravel(), *m[:, 32:].ravel())); vp += [(0, 0, 0), *p]
    vp[0] = (10, 18, 60); F = Figures(); pic = lambda n: Image.open(f'assets/figures/{n}.png')      # figures 0-3 shine by themselves, 4-7 want light
    G = [('eyes',), ('spark1', 'spark2'), ('one-jump',), ('two-jump',), ('angler0', 'angler1'), ('one-jump', 'two-jump'), ('jelly', 'octopus', 'cuttle'), ('crab', 'urchin', 'puffer')]; keep = {}
    for k, g in enumerate(G):
        p = F.palette([pic(n) for n in g])
        for n in g:
            if n not in F.pic: F.add(n, pic(n), p)
    s.vram(0x6000, F.data()).colours(0, cg(vp)).colours(128, F.colours())
    half = put(None, w16(*(round(32767*math.sqrt(max(0, 1-(i/128)**2))) for i in range(130)))); tab = 0x7f0800; s.ram(tab, bytes([0x80 | 112])+w16(0)+bytes([0x80 | 112])+w16(448)+b'\0')      # not in the cartridge: the Super FX has it
    s.regs(r2101=0x63, r2105=1, r2107=0x51, r2108=0x59, r210B=0x30, r212C=0x13, r212D=0, r2123=0xcc, r2125=0x20, r212E=3, r2130=0x20, r2131=0xb3, r4310=0x44, r4311=0x26, r4312=tab & 255, r4313=tab >> 8 & 255, r4314=tab >> 16, r4317=0x7f, r210E=0).regs(r210E=0)
    r = np.random.default_rng(4); beasts = [('jelly', 40, 90), ('octopus', 210, 120), ('cuttle', 330, 70), ('crab', 120, 178), ('urchin', 440, 96), ('puffer', 270, 60), ('crab', 380, 178), ('jelly', 480, 50)]; rec = b''; bub = [(r.integers(0, 256), r.random()*240, r.uniform(.5, 1.2)) for _ in range(9)]
    for t in range(N):
        b = t/BAR; beat = math.exp(-(t % 56)/12); cam = t*.75
        ax = seg(t, [(0, 128), (4.6*BAR, 300), (5.4*BAR, 330), (6.2*BAR, 40), (7.4*BAR, 150), (8.4*BAR, 70), (9.6*BAR, 170), (10.6*BAR, 60), (12*BAR, 120), (13*BAR, 128), (N, 128)]); ay = 104+18*math.sin(t*.023)+10*math.sin(t*.041)
        if b < 5: lx, ly = 128+92*math.sin(t*.0125-1.2), 92+50*math.sin(t*.0171+.6)      # a lamp alone
        else: lx, ly = ax+30, ay-33
        r1 = seg(t, [(0, 0), (40, 6), (BAR, 40), (5*BAR, 52), (5.6*BAR, 58), (12*BAR, 66), (13.2*BAR, 250), (N-1, 330)])+4*beat+1.5*math.sin(t*.7); r2 = r1*1.5+seg(t, [(0, 0), (BAR, 6), (N, 20)]); o = []
        dark = seg(t, [(0, 1), (12*BAR, 1), (13.2*BAR, .2), (N, 0)])
        if t % 2 == 0:
            f = 'spark2' if t//6 % 2 else 'spark1'; o += F.at(f, lx, ly, 0, 3) if b < 5 or 1 else []
            hero = seg(t, [(0, -60), (5.8*BAR, -60), (6.4*BAR, 200), (7.4*BAR, 220), (9*BAR, 196), (10.6*BAR, 214), (12*BAR, 200), (N, 210)])
            for i, w in enumerate(('one', 'two')): o += F.at(w+'-jump', hero-34*i+6*math.sin(t*.05+i), 120+26*math.sin(t*.043+i*1.5), 0, 3) if hero > -50 else []
            for q, (n, bx, by) in enumerate(beasts):
                x = (bx-cam*1+16) % 512-16; y = by+(0 if n == 'crab' else 9*math.sin(t*.03+q)); d = math.hypot(x-lx, y-ly); scared = b > 12.4
                if scared: x += (x-128)*.02*(t-12.4*BAR); 
                if -32 < x < 272: o += (F.at(n, x, y, 0, 3) if d < r2+24 or r1 > 120 else F.at('eyes', x, y-2, 0, 3) if (t+q*37) % 190 > 12 else [])
            o += F.at(f'angler{1 if t % 28 < 12 and b > 6 else 0}', ax, ay, 0, 2) if b > 4.6 else []
            for x, y, v in bub: o += F.at('spark1', x+6*math.sin(t*.05+x), 232-(y+t*v) % 240, 0, 1)
            show = MAKE['shows'].add(o)
        k = lambda q: min(32767, round(128*1024/max(4, q))); wave = 2.2*math.sin(t*.04); br = round(seg(t, [(0, 0), (30, 15), (N-16, 15), (N-1, 4)])); d = [round(v*dark) for v in (17, 15, 9)]
        rec += frame(br, 0, show, 0, w16(round(lx), round(-ly)*64, min(32767, round(r1*2)), k(r1), min(32767, round(r2*2)), k(r2), round(cam), round(cam*.5), round(wave)), bytes([0x20 | d[0], 0x40 | d[1], 0x80 | d[2], 3]))
    return dict(script=s, rec=put(None, rec), n=N, size=len(rec)//N, hdma=2, hook='abyss', body='dark', defs=dict(HALF=half))
