"""Scene 1: the sign, turned and drawn near by Mode 7, over an aurora and its own reflection."""
from snes import *
BAR = 112; SEA = 128
LETTERS = [(255, 60, 150), (255, 150, 40), (255, 225, 60), (255, 120, 200), (60, 230, 255), (90, 255, 150), (110, 150, 255), (210, 110, 255)]
def lines(rows, first=0):      # an HDMA table: four bytes a line
    o = b''; rows = list(rows)
    while rows: k = rows[:127]; rows = rows[127:]; o += bytes([128 | len(k)])+b''.join(k)
    return o+b'\0'
def make(N):
    im = np.array(Image.open('assets/sign.png')); T = []; at = {}; m = np.zeros((128, 128), int)
    def cell(t):
        k = t.tobytes()
        if k not in at: at[k] = len(T); T.append(t)
        return at[k]
    cell(np.zeros((8, 8), 'uint8')); g = np.array([[cell(im[y:y+8, x:x+8]) for x in range(0, 208, 8)] for y in range(0, 72, 8)])
    for by in range(4):
        for bx in range(2): m[by*32+16-4:by*32+16+5, bx*64+32-13:bx*64+32+13] = g
    chars = b''.join(t.tobytes() for t in T); chars += bytes(16384-len(chars)); v7 = np.empty(32768, 'uint8'); v7[0::2] = m.ravel(); v7[1::2] = np.frombuffer(chars, 'u1')
    F = Figures(); pic = lambda n: Image.open(f'assets/figures/{n}.png'); a, b = F.palette([pic('one-ring0')]), F.palette([pic('two-ring0')]); c = F.palette([pic('moon'), pic('spark2')])
    for n, p in (('one-ring0', a), ('one-ring1', a), ('two-ring0', b), ('two-ring1', b), ('moon', c), ('spark0', c), ('spark1', c), ('spark2', c)): F.add(n, pic(n), p)
    # the sky: curtains of light that breathe, mirrored in the sea
    P = 64; y = np.arange(224); sky = b''
    for f in range(P):
        p = 2*np.pi*f/P; Y = np.where(y < SEA, y, 2*SEA-y+3*np.sin(y*.9+p*3)*(y-SEA)/60); d = np.clip(Y/SEA, 0, 1); base = np.array([6, 8, 40])*(1-d[:, None])+np.array([40, 24, 90])*d[:, None]
        for k, (col, at0, w, s) in enumerate((((30, 220, 150), .34, .15, 1), ((120, 60, 220), .56, .13, 2), ((20, 150, 230), .16, .1, 1), ((255, 90, 140), .97, .12, 1))): c0 = at0+.05*np.sin(p*s+k*2); base = base+np.array(col)[None]*(np.exp(-((d-c0)/w)**2)*(.5+.16*np.sin(p*(1+k % 2)+k)+.1*np.sin(d*40+p*2+k)))[:, None]
        base = np.where((y < SEA)[:, None], base, base*.5+np.array([0, 8, 26])); err = np.zeros(3); rows = []
        for r in base: q = r/255*31+err; w = np.clip(np.round(q), 0, 31); err = (q-w)*.85; rows.append(w16(0, int(w[0]) | int(w[1]) << 5 | int(w[2]) << 10))
        sky += lines(rows)
    sky_at = put(None, sky); size = len(sky)//P
    R = 32; rip = b''; cx = 256; cy = 16*8+4+256
    for f in range(R):
        p = 2*np.pi*f/R; rows = [w16(cx-128+round((1+(q-SEA)/26)*math.sin(q*.55+p)+(q-SEA)/60*math.sin(q*.21-p*2)), cy-72+2*SEA-2*q+round(1.3*math.sin(q*.8+p*2))) for q in range(SEA, 224)]; rip += bytes([127])+w16(cx-128, cy-72)+bytes([1])+w16(cx-128, cy-72)+lines(rows)
    rip_at = put(None, rip); rs = len(rip)//R
    dim = put(None, bytes([127, 0x00, 1, 0x00, 96, 0x81, 0]))
    s = Script().vram(0, v7.tobytes()).vram(0x6000, F.data()).colours(128, F.colours()).regs(r2101=0x63, r2105=7, r211A=0, r212C=0x11, r212D=0, r2130=0, r2131=0, r2132=0x20 | 7, r211F=cx & 255)
    s.b += b'\x03'+w16(0x211f)+bytes([cx >> 8])+b'\x03'+w16(0x2120)+bytes([cy & 255])+b'\x03'+w16(0x2120)+bytes([cy >> 8])
    s.regs(r2132=0x40 | 6).regs(r2132=0x80 | 3).regs(r4310=3, r4311=0x21, r4314=sky_at >> 16, r4320=3, r4321=0x0d, r4324=rip_at >> 16, r4330=0, r4331=0x31, r4332=dim & 255, r4333=dim >> 8 & 255, r4334=dim >> 16)
    shows = MAKE['shows']; pals = {}; pb = bytearray(); rec = b''; r = np.random.default_rng(5); stars = [(int(r.integers(4, 252)), int(r.integers(2, 104)), r.random()*6.28, int(r.integers(0, 3))) for _ in range(22)]
    for t in range(N):
        b = t/BAR; beat = math.exp(-(t % 28)/7); z = seg(t, [(0, 9), (3.6*BAR, 1.5), (4.4*BAR, 1), (11*BAR, .94), (N-14, .5), (N, .06)]); ang = seg(t, [(0, 2.4), (3.4*BAR, .5), (4.4*BAR, 0), (10.9*BAR, 0), (N, -1.3)]); sw = .05*math.sin(t*.035)*seg(t, [(4*BAR, 0), (5*BAR, 1), (N, 1)]); z *= 1-.05*beat*(b > 8); q = 256*z; ca, sa = math.cos(ang+sw), math.sin(ang+sw)
        sq = 1+.0*b; rows = []
        for i, col in enumerate(LETTERS):
            on = .3+.35*math.sin(t//4*.2+i)**2*(b < 4); strike = 3.4*BAR+i*24
            if t > strike: k = t-strike; on = 1 if k > 26 or (k*7919 % 13) > 6 else .2
            if b > 8: on = .72+.28*(beat if (int(t/28)+i) % 2 == 0 else 1-beat*.6)
            if i == 3 and b > 4: col = [(255, 120, 200), (90, 220, 255)][int(t/56) % 2]
            on = round(on*14)/14
            for j in range(16): e = min(1, j/9.5)**1.7; hot = max(0, (j-10)/5); rows.append(np.array(col)*e*on*(1-hot*.75)+255*hot*.75*on**.5)
        on8 = cg(rows)
        if on8 not in pals: pals[on8] = len(pb); pb += on8
        o = []; fl = 0
        if b > 1:
            for i, x0 in ((0, 62), (1, 194)):
                x = x0+18*math.sin(t*.011+i*2); y0 = seg(t, [(BAR, 250), (3*BAR, 178+i*8), (N, 178+i*8)])+3*math.sin(t*.05+i*2); o += F.at(('one', 'two')[i]+f'-ring{1 if beat > .5 and b > 8 else 0}', x, y0-(8*beat if b > 8 else 0), i)
        o += F.at('moon', 226, seg(t, [(0, 60), (N, 26)]), 0, 0)
        for i, (x, y0, p, k) in enumerate(stars): w = math.sin(t*.06+p); o += F.at(f'spark{max(0, min(2, int(1+w*1.4)) if k == 0 else int(w > .5))}', x, y0, 0, 0)
        br = round(seg(t, [(0, 0), (50, 15), (N-22, 15), (N-1, 3)]))
        if t % 2 == 0 or t == 0: show = shows.add(o)
        rec += frame(br, 0, show, 0, w16(sky_at+(t//4 % P)*size, rip_at+(t//3 % R)*rs, q*ca, q*sa, -q*sa, q*ca, pals[on8]))
    pal_at = put(None, bytes(pb)); rec_at = [put(None, rec)]; return dict(script=s, rec=rec_at[0], n=N, size=len(rec)//N, hdma=0x0e, hook='sign', defs={'SIGNPAL': pal_at})
