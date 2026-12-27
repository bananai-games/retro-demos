"""The sign: which tubes are lit, how it folds."""
from blob import *
from song import STEP
BAR = 16*STEP
CORE, PINK, CYAN, GOLD = (7, 7, 7), (7, 1, 5), (1, 6, 7), (7, 5, 1)
TUBES = [PINK]*3+[GOLD]*2+[CYAN]*4
def tubes(on):      # nine letters and poses, three colours each
    o = []
    for c, q in zip(TUBES, on): c = np.array(c, float); o += [np.array(CORE)*q+np.array((1, 1, 2))*(1-q), c*q+np.array((0, 0, 1))*(1-q), c*.42*q+np.array((0, 0, 1.4))*(1-q)]
    return o
def make(N):
    im = pic('sign').copy(); top, low = im.copy(), im.copy(); top[56:] = 0; low[:56] = 0
    n = picture('NIGHT', pic('night'), 1)
    t1, m1 = plane(top, n, 1); t2, m2 = plane(low, n+len(t1), 2); m = [a or b for a, b in zip(m1, m2)]; put('SIGN_T', b''.join(t1+t2)); H['SIGN_N'] = 32*(len(t1)+len(t2)); H['SIGN_AT'] = 32*n; put('SIGN_M', be(*m)); print('SIGN', len(t1+t2), 'tiles'); assert n+len(t1+t2) < 1536
    nc = colours('night'); sets = Sets(); o = b''; r = np.random.default_rng(12)
    when = [4, 4.5, 5, 8, 8, 5.75, 6, 6.25, 6.5]      # A X O, the axolotl's two, N E O N
    for t in range(N):
        b = t/BAR; fade = min(1, t/70)*min(1, max(0, (N-10-t)/50)); beat = math.exp(-(t % (4*STEP))/9) if b >= 7 else 0; on = []
        for i, w in enumerate(when):
            u = t-w*BAR; q = 0 if u < 0 else (1, 0, 0, .6, 0, 1, 1, 0, .8, 1, 1, .3)[int(u)//2] if u < 24 else .86+.14*beat
            if i in (3, 4): q *= (t//28) % 2 == i-3
            if 2.9 < b < 4 and i == 0: q = max(q, .5*((t*7 % 23) < 2))      # the first tube tries
            on.append(q)
        glow = sum(on)/8; tw = [1 if (t//9+i*2) % 5 else .45 for i in range(3)]; tint = np.array((1+.25*glow, 1, 1+.08*glow))
        a = [lit(nc[i], tint if i < 7 else (tw[i-13] if i > 12 else 1), fade) for i in range(16)]; T = [lit(np.clip(np.round(q*fade*8)/8, 0, 7)) for q in tubes(on)]
        p = a+[0]+T[:15]+[0]+T[15:]+[0]*3+[0]*16; assert len(p) == 64
        # it folds from bar 8: slowly, then twice as fast, and lies down into the water
        turn = seg(t, [(8.5*BAR, 0), (9.5*BAR, 2*math.pi), (10*BAR, 2*math.pi), (11*BAR, 6*math.pi), (N, 6*math.pi)]); c = math.cos(turn); c = max(.02, abs(c))*(1 if c >= 0 else -1); size = 1+.05*beat*(b < 8.5)
        if b > 11: size *= 1+1.2*((b-11)**2)
        inv = max(-32000, min(32000, 256/(c*size))); cy = 72+4*math.sin(t*.035)-seg(t, [(0, 0), (11*BAR, 0), (N, 20)]); sway = seg(t, [(0, 0), (7*BAR, 0), (7.5*BAR, 5), (8.5*BAR, 2), (10*BAR, 6), (11*BAR, 10), (N, 60)])
        o += be(sets.add(be(*p)), round(cy), round(inv), round(sway), 0, round(3*math.sin(t*.021)))
    put('SIGNS', o); sets.put('SIGNSETS')
