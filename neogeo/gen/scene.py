"""What the 68000 is told, picture by picture: which figures, where, how small; which colours
change; which words are written. The program places every strip of sixteen dots by itself."""
import numpy as np, math, struct, sys
sys.path.insert(0, 'gen'); import tiles
BAR = 112; T = tiles.kept(); TILES, PALS, PICS, AT, NPAL = T; FIX, GLYPH = tiles.fix(); NAMES = list(PICS); LAST = 12*BAR
# how a figure shrinks: the console's own table, line by line (see bios/zoom.py)
import importlib.util; s = importlib.util.spec_from_file_location('zoom', 'bios/zoom.py'); z = importlib.util.module_from_spec(s); s.loader.exec_module(z); ZOOM = z.table()
shown = lambda level, lines: int((ZOOM[level] < lines).sum())
ease = lambda t: t*t*(3-2*t); clamp = lambda v, a=0., b=1.: max(a, min(b, v)); mix = lambda a, b, t: a+(b-a)*t
class Set:
    """The strips a scene uses: laid out once when it begins, the later in front."""
    def __init__(s, start): s.start = start; s.n = 1; s.put = []
    def add(s, pic, flip=0): k = s.n; s.put.append((k, NAMES.index(pic), flip)); s.n += PICS[pic][0]; assert s.n <= 381, s.n; return k, pic
SCENES = []; F = [dict(obj=[], pal=[], fix=[], sky=0) for _ in range(LAST)]; SKY = []; BLOB = bytearray(); SEEN = {}
def blob(b):
    if b not in SEEN: SEEN[b] = len(BLOB); BLOB.extend(b)
    return SEEN[b]
words = lambda L: struct.pack(f'>{len(L)}H', *L)
def draw(f, o, x, y, sx, sy=None):
    if 0 <= f < LAST: F[f]['obj'].append((o[0], NAMES.index(o[1]), round(x), round(y), int(clamp(sx, 0, 1)*4096), int(clamp(sx if sy is None else sy, 0, 1)*4096)))
def middle(f, o, x, y, sx, sy=None): w, h, _ = PICS[o[1]]; draw(f, o, x-w*8*sx, y-h*8*(sx if sy is None else sy), sx, sy)
def palette(f, first, rows): F[f]['pal'].append((first*16, len(rows)*16, blob(b''.join(words(r) for r in rows))))
def text(f, s, row, n=None):      # a line in the middle, two rows tall; n: letters shown
    col = 20-len(s)
    for half in (0, 1):
        for i, c in enumerate(s): F[f]['fix'] += [(0x7000+(col+i*2+k)*32+row+half, GLYPH[c][k*2+half]) for k in (0, 1)]
def wipe(f, s, row): text(f, ' '*len(s), row)
def sky(stops):      # a colour every two lines
    g = [tiles.word([np.interp(i/112, [q[0] for q in stops], [q[1][j] for q in stops]) for j in range(3)]) for i in range(-8, 124)]
    if g not in SKY: SKY.append(g)
    return SKY.index(g)
blend = lambda A, B, t: [(a[0], tuple(mix(p, q, t) for p, q in zip(a[1], b[1]))) for a, b in zip(A, B)]
SURFACE = [(0, (60, 190, 230)), (.35, (30, 110, 210)), (.7, (30, 50, 160)), (1, (24, 24, 110))]; DEEP = [(0, (24, 40, 140)), (.35, (40, 24, 120)), (.7, (90, 20, 130)), (1, (190, 40, 140))]; NIGHT = [(0, (4, 2, 24)), (.35, (14, 6, 50)), (.52, (120, 16, 110)), (1, (10, 4, 30))]; FEAR = [(0, (30, 0, 20)), (.35, (70, 0, 40)), (.52, (230, 40, 70)), (1, (30, 0, 20))]; STAGE = [(0, (6, 4, 40)), (.35, (30, 10, 100)), (.7, (150, 20, 130)), (1, (255, 110, 90))]; WHITE = [(q, (255, 255, 255)) for q in (0, .3, .6, 1)]; BLACK = [(q, (0, 0, 0)) for q in (0, .3, .6, 1)]
rng = np.random.default_rng(5)
def bubbles(S, a, b, small, big, speed=1.3, seed=1):
    r = np.random.default_rng(seed); O = [(S.add('bubble' if i < small else 'bubble-big'), r.uniform(0, 340), r.uniform(0, 260), r.uniform(.7, 1.3), r.uniform(0, 6)) for i in range(small+big)]
    for f in range(a, b):
        for o, x, y, v, p in O: q = (y-(f-a)*v*speed*(1.5 if o[1] == 'bubble-big' else 1)) % 270-32; draw(f, o, x+7*math.sin(f*.05+p)-10, q, .75+.25*math.sin(p))
def dive(a, b):
    S = Set(a); SCENES.append(S); city = S.add('city'); K = ('jelly', 'block', 'sign'); mid = [[S.add(f'tower-{K[i % 3]}-'+('top' if j == 0 else 'body'), i & 1) for j in range(4)] for i in range(5)]
    near = [[S.add(f'tower-{K[(i+1) % 3]}-'+('top' if j == 0 else 'body'), i) for j in range(4)] for i in range(2)]; axo = [S.add('dive0'), S.add('dive1')]; bubbles(S, a, b, 9, 3, 2.2)
    for f in range(a+2, b):
        t = (f-a)/(b-a); go = 1150*(t*.72+.28*t*t); F[f]['sky'] = sky(blend(BLACK, blend(SURFACE, DEEP, round(clamp(t*1.25)*20)/20), clamp(((f-a-2)//3+1)/9))); draw(f, city, 0, 250-go*.215, 1)
        for i, col in enumerate(mid):
            s = .6; top = 300+(0, 120, 40, 170, 70)[i]-go*.6; h = shown(int(s*4096)//16-1, 240)
            for j, o in enumerate(col):
                y = round(top)+j*h
                if j and y < -h: y += 3*h*math.ceil((-h-y)/(3*h))      # what has gone by comes back below
                if y < 224: draw(f, o, 6+i*63+(0, 3, -3, 4, 0)[i], y, s)
        for i, col in enumerate(near):
            top = 620+i*170-go*1.35
            for j, o in enumerate(col):
                y = round(top)+j*240
                if y < -240 and j: y += 720*math.ceil((-240-y)/720)
                if -240 < y < 224: draw(f, o, -34 if i == 0 else 258, y, 1)
        turn = clamp(((f-a)-224)/28) if f-a >= 224 else 0; s = math.cos(turn*math.pi*2); beat = math.exp(-((f-a) % 28)/7)
        inn = ease(clamp((f-a-10)/60)); x = 160+26*math.sin((f-a)*.035); y = mix(-60, 96, inn)+10*math.sin((f-a)*.06); middle(f, axo[(f//7) & 1], x, y, max(.08, abs(s)), 1-.10*beat)
    rows = [PALS[p] for p in range(16, NPAL) if p in PALS]
    for k in range(9): third(a+2+k*3, [[dim(c, k/8) for c in r] for r in rows])
    for q, (s, u, v) in enumerate((('BANANAI PRESENTS', 14, 104), ('380 SPRITES', 118, 216), ('NO BACKGROUND', 230, 328))):
        text(a+u, s, 25); wipe(a+v, s, 25)
def third(f, rows):      # all the colours do not fit in one darkness: three pictures, no figure cut in two
    e = [16, AT['tower'][0], AT['axo'][0], 16+len(rows)]
    for j in range(3): palette(f+j, e[j], rows[e[j]-16:e[j+1]-16])
def dim(c, k): r, g, b = (c >> 8 & 15) << 1 | c >> 14 & 1, (c >> 4 & 15) << 1 | c >> 13 & 1, (c & 15) << 1 | c >> 12 & 1; r, g, b = (int(v*k) for v in (r, g, b)); return (r & 1) << 14 | (g & 1) << 13 | (b & 1) << 12 | r >> 1 << 8 | g >> 1 << 4 | b >> 1
def lit(c, k): r, g, b = (c >> 8 & 15) << 1 | c >> 14 & 1, (c >> 4 & 15) << 1 | c >> 13 & 1, (c & 15) << 1 | c >> 12 & 1; r, g, b = (int(v+(31-v)*k) for v in (r, g, b)); return (r & 1) << 14 | (g & 1) << 13 | (b & 1) << 12 | r >> 1 << 8 | g >> 1 << 4 | b >> 1
def street(f, t, danger):      # the squares run away: fifteen colours turn
    first, n = AT['floor']; k = int(t*15/(62/1.7*1.2/2)) % 15; q = round(danger*4)/4; rows = []
    for y in range(n):
        fog = clamp((y+.3)/2.4); a = np.array(mixc((24, 200, 255), (255, 60, 60), q)); b = np.array(mixc((44, 12, 96), (60, 0, 30), q)); far = np.array(mixc((150, 24, 130), (230, 40, 70), q)); r = [0]
        for i in range(15): p = (i+k) % 15; c = a*(.55+.45*math.sin(p/7*math.pi)) if p < 7 else b; r.append(tiles.word(far*(1-fog)+c*fog))
        rows.append(r)
    palette(f, first, rows)
mixc = lambda a, b, t: tuple(mix(p, q, t) for p, q in zip(a, b))
def giant(f, o, x, y, s):      # two pieces, one above the other; o: the first strip and the picture
    lv = max(0, int(clamp(s, 0, 1)*4096)//16-1); w, h, _ = PICS[o[0][1]]; top = round(y-h*16*s); draw(f, o[0], x-w*8*s, top, s); draw(f, o[1], x-w*8*s, top+shown(lv, h*16), s)
def chase(a, b):
    S = Set(a); SCENES.append(S); fl = S.add('floor'); K = ('block', 'sign', 'jelly'); D = 1.7; EV = 62; N = 12
    pairs = [(S.add(f'tower-{K[i % 3]}-top', 0), S.add(f'tower-{K[(i+1) % 3]}-top', 1)) for i in range(N)]; G = [[S.add(f'giant-{p}^{q}') for q in 'tb'] for p in ('shut', 'open')]; H = [S.add('far-shut'), S.add('far-open')]; axo = [S.add('run0'), S.add('run1')]; bubbles(S, a, b, 6, 2, 1.0, 3)
    for f in range(a+2, b):
        t = f-a; u = t/(b-a); beat = math.exp(-(t % 28)/6); hor = 128+3*math.sin(t*.05); danger = clamp((t-224)/120); street(f, t, danger); F[f]['sky'] = sky(blend(NIGHT, FEAR, round(danger*12)/12)); draw(f, fl, 0, hor-3, 1)
        step = t//28+ease(clamp((t % 28)/9)); gs = .05*(1.0/.05)**(clamp(step/16)**.9); gs = min(gs, 1)
        for i, (l, r) in enumerate(pairs):
            zz = 1+D*((t+3.5*EV)/EV-i)
            if zz < 1 or zz > 7: continue
            s = 1/zz; y = hor+110*s-240*s
            if (130+96)*s < 200*gs*.9: continue
            draw(f, l, 160-130*s-96*s, y, s); draw(f, r, 160+130*s, y, s)
        shut = (t % 28) > 13; gx, gy = 160+22*math.sin(t*.045)*(1-gs*.6), hor-8+20*gs+5*math.sin(t*.11)
        if gs <= .5: middle(f, H[0 if shut else 1], gx, gy, gs*2)
        else: giant(f, G[0 if shut else 1], gx, gy, gs)
        inn = ease(clamp((t-4)/40)); middle(f, axo[(t//6) & 1], 160+52*math.sin(t*.043+2.2), mix(-60, hor+44, inn)+8*abs(math.sin(t*.11)), 1, 1-.12*beat)
    palette(a, 16, [PALS[p] for p in range(16, NPAL) if p in PALS])
    text(a+20, 'SOMETHING IS HUNGRY', 4); wipe(a+108, 'SOMETHING IS HUNGRY', 4)
def jaws(a, b):
    S = Set(a); SCENES.append(S); G = [S.add('giant-gape^'+q) for q in 'tb']; back = S.add('flee0'), S.add('flee1'); up, low = S.add('jaw-up'), S.add('jaw-low'); front = S.add('flee0'), S.add('flee1'); bubbles(S, a, b, 5, 4, 3, 8)
    for f in range(a+2, b):
        t = f-a; F[f]['sky'] = sky(blend(FEAR, BLACK, .5)); near = clamp((t-28)/56)**2; hit = t-84; sh = 0 if hit < 0 else 7*math.exp(-hit/6)*math.cos(hit*2.1)
        giant(f, G, 160+rng.integers(-2, 3), mix(118, 38, ease(clamp(t/40)))+rng.integers(-2, 3)+sh, 1); gap = mix(118, 4, near) if hit < 0 else 4*0+abs(sh)*.6
        draw(f, up, 0, -18-gap+sh*.3, 1); draw(f, low, 0, 112-30+gap+sh*.3, 1)
        s = mix(.18, .40, clamp(t/60)) if t < 60 else mix(.40, 1, ease(clamp((t-60)/22))); y = mix(196, 122, ease(clamp(t/44))) if t < 76 else 122-(t-76)**1.6*1.3; o = (back if t < 70 else front)[(t//4) & 1]
        if y > -100: middle(f, o, 160+10*math.sin(t*.4), y, s)
def logo(a, b):
    S = Set(a); SCENES.append(S); city = S.add('city'); axo = [S.add('ride0'), S.add('ride1')]; L = [(S.add('letter-'+c), x, y, i) for i, (c, x, y) in enumerate((('A', 52, 54), ('X', 112, 54), ('O', 172, 54), ('N', 70, 134), ('E', 130, 134), ('O', 190, 134), ('N', 250, 134)))]; bubbles(S, a, b, 10, 4, 1.2, 12)
    for f in range(a+2, b):
        t = f-a; F[f]['sky'] = sky(STAGE); draw(f, city, 0, mix(150, 96, ease(clamp(t/120))), 1)
        for o, x, y, i in L:      # each turns like a card as it comes
            q = t-6-i*14
            if q < 0: continue
            k = clamp(q/34); turn = math.cos((1-ease(k))*math.pi*3); wave = 0 if t < 150 else 5*math.sin((t-150)*.09-i*.6)*clamp((t-150)/20); middle(f, o, x, y-90*(1-ease(k))**2+wave, max(.07, abs(turn)))
        q = ease(clamp((t-96)/30)); middle(f, axo[(t//14) & 1], mix(380, 256, q), 58-8*abs(math.sin(t*math.pi/28)), 1, 1-.08*math.exp(-(t % 28)/5))
    first, n = AT['letter']; rows = [PALS[first+i] for i in range(n)]
    for t0 in (112, 140, 224):
        for k in range(8): palette(a+t0+k*2, first, [[r[0]]+[lit(c, 1-k/7) for c in r[1:]] for r in rows])
    s = 'PLAY AT BANANAI.GAMES'[:20]; line = 'BANANAI.GAMES'
    for t0 in range(130, 290, 56): text(a+t0, line, 27); wipe(a+t0+42, line, 27)
    text(a+300, line, 27); allp = [PALS[p] for p in range(16, NPAL) if p in PALS]
    for k in range(8): third(b-24+k*3, [[dim(c, 1-(k+1)/8) for c in r] for r in allp])
    for k in range(24): F[b-24+k]['sky'] = sky(blend(STAGE, BLACK, ((k//3)+1)/8))
    wipe(b-6, line, 27)
# the giant is taller than a strip should be: two halves
for p in ('shut', 'open', 'gape'):
    w, h, m = PICS.pop('giant-'+p); PICS[f'giant-{p}^t'] = w, 13, [m[x*h+y] for x in range(w) for y in range(13)]; PICS[f'giant-{p}^b'] = w, h-13, [m[x*h+y] for x in range(w) for y in range(13, h)]
PICS = {k: v for k, v in PICS.items() if k != 'giant-sad'}; NAMES = list(PICS)
dive(0, 4*BAR); chase(4*BAR, 8*BAR); jaws(8*BAR, 9*BAR); logo(9*BAR, LAST)
for s, c in zip(SCENES, (BLACK, WHITE, WHITE, WHITE)):
    for k in (0, 1): F[s.start+k]['sky'] = sky(c)
def lines(q):
    n = np.zeros(224, int)
    for slot, im, x, y, sx, sy in q['obj']:
        w, h, _ = PICS[NAMES[im]]; e = [int(x+i*16*sx/4096) for i in range(w+1)]; k = sum(p > -16 and p < 320 and r > p for p, r in zip(e, e[1:])); hh = -(-(h*16*(sy//16)//256)//16)*16; n[max(0, y):max(0, min(224, y+hh))] += k
    return n
for q in F[4*BAR:8*BAR]:
    while lines(q).max() > 94:
        t = sorted((o[4], i) for i, o in enumerate(q['obj']) if NAMES[o[1]].startswith('tower'))
        if not t: break
        q['obj'] = [o for i, o in enumerate(q['obj']) if i not in (t[0][1], t[1][1])]
def crowd():      # how many strips each line asks for: past 96 the console leaves the last ones out
    worst = []
    for f, q in enumerate(F):
        n = np.zeros(224, int); tot = 0
        for slot, im, x, y, sx, sy in q['obj']:
            w, h, _ = PICS[NAMES[im]]; e = [int(x+i*16*sx/4096) for i in range(w+1)]; k = sum(p > -16 and p < 320 and r > p for p, r in zip(e, e[1:])); hh = -(-(h*16*(sy//16)//256)//16)*16; n[max(0, y):max(0, min(224, y+hh))] += k; tot += k
        worst.append((int(n.max()), f, tot))
    return worst
def pack(base):
    """The records, as the program reads them, from address `base`."""
    o = bytearray(); ref = []
    def here():
        while len(o) % 4: o.append(0)
        return base+len(o)
    b0 = here(); o.extend(BLOB); skies = here(); [o.extend(words(g)) for g in SKY]; pics = []
    for n in NAMES: w, h, m = PICS[n]; pics.append((w, h, here())); o.extend(b''.join(struct.pack('>HH', t & 0xffff, p << 8 | (t >> 16) << 4) for t, p in m))
    ptab = here(); [o.extend(struct.pack('>HHI', *p)) for p in pics]; fr = []
    for q in F:
        fr.append(here()); o.extend(struct.pack('>IHHHH', skies+264*q['sky'], len(q['obj']), len(q['pal']), len(q['fix']), 0))
        for v in q['obj']: o.extend(struct.pack('>HHhhHH', *v))
        for d, n, at in q['pal']: o.extend(struct.pack('>HHI', d*2, n, b0+at))
        for v in q['fix']: o.extend(struct.pack('>HH', *v))
    ftab = here(); o.extend(struct.pack(f'>{len(fr)}I', *fr)); st = here()
    for s in SCENES:
        o.extend(struct.pack('>HH', s.start, len(s.put))); [o.extend(struct.pack('>HHHH', *p, 0)) for p in s.put]
    o.extend(b'\xff\xff\0\0'); return bytes(o), dict(PICS=ptab, FRAMES=ftab, SETS=st, LAST=LAST)
