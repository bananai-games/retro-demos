"""What a scene is written with: figures, colours, words and the sky of each picture, and how all
of it is packed for the program, which places every strip of sixteen dots by itself."""
import numpy as np, math, struct, sys
sys.path.insert(0, 'gen'); import tiles
BAR = 112; TILES, ROWS, PICS, AT = tiles.kept(); FIX, GLYPH = tiles.fix(); LAST = 82*BAR
# the giant is taller than a strip should be: two halves
for p in ('shut', 'open', 'gape'):
    w, h, m = PICS.pop('giant-'+p); PICS[f'giant-{p}^t'] = w, 13, [m[x*h+y] for x in range(w) for y in range(13)]; PICS[f'giant-{p}^b'] = w, h-13, [m[x*h+y] for x in range(w) for y in range(13, h)]
NAMES = list(PICS)
# how a figure shrinks: the console's own table, line by line (see bios/zoom.py)
import importlib.util; s = importlib.util.spec_from_file_location('zoom', 'bios/zoom.py'); z = importlib.util.module_from_spec(s); s.loader.exec_module(z); ZOOM = z.table()
shown = lambda level, lines: int((ZOOM[level] < lines).sum())
ease = lambda t: t*t*(3-2*t); clamp = lambda v, a=0., b=1.: max(a, min(b, v)); mix = lambda a, b, t: a+(b-a)*t
class Set:
    """The strips a scene uses: laid out once when it begins, the later in front. kind: the scene's
    letter in tiles.SETS, whose colours are all handed over as it begins, under a white flash."""
    def __init__(s, start, kind, flash=(255, 255, 255)):
        s.start = start; s.n = 1; s.put = []; s.sets = [n for n in AT if kind in AT[n][2]]; SCENES.append(s)
        for n in s.sets:
            if n in ROWS: palette(start, AT[n][0], ROWS[n])
        for k in (0, 1): F[start+k]['sky'] = sky([(0, flash), (1, flash)])
    def add(s, pic, flip=0, shade=0): k = s.n; s.put.append((k, NAMES.index(pic), flip, shade << 8)); s.n += PICS[pic][0]; assert s.n <= 381, s.n; return k, pic
    def fade(s, f, light, step=2):      # all the colours at once, from black or to it: as many in a darkness as it can take
        part = [[]]
        for n in s.sets:
            if n not in ROWS: continue
            if sum(len(ROWS[m]) for m in part[-1])+len(ROWS[n]) > 60: part.append([])
            part[-1].append(n)
        step = max(step, len(part))
        for i, k in enumerate(light):
            for j, L in enumerate(part):
                for n in L: palette(f+i*step+j, AT[n][0], [[dim(c, k) for c in r] for r in ROWS[n]])
    def glow(s, f, name, light, step=2):      # one set towards white
        for i, k in enumerate(light): palette(f+i*step, AT[name][0], [[r[0]]+[lit(c, k) for c in r[1:]] for r in ROWS[name]])
SCENES = []; F = [dict(obj=[], pal=[], fix=[], sky=0, cloud=None, loose=True) for _ in range(LAST)]; SKY = []; BLOB = bytearray(); SEEN = {}
def blob(b):
    if b not in SEEN: SEEN[b] = len(BLOB); BLOB.extend(b)
    return SEEN[b]
words = lambda L: struct.pack(f'>{len(L)}H', *L)
def draw(f, o, x, y, sx, sy=None):
    if 0 <= f < LAST: F[f]['obj'].append((o[0], NAMES.index(o[1]), round(x), round(y), int(clamp(sx, 0, 1)*4096), int(clamp(sx if sy is None else sy, 0, 1)*4096)))
def middle(f, o, x, y, sx, sy=None): w, h, _ = PICS[o[1]]; draw(f, o, x-w*8*sx, y-h*8*(sx if sy is None else sy), sx, sy)
def palette(f, first, rows, loose=False):      # loose: a late picture may do without
    F[f]['pal'].append((first*16, len(rows)*16, blob(b''.join(words(r) for r in rows)))); F[f]['loose'] &= loose
def small(f, s, col, row, ink=0): F[f]['loose'] = False; F[f]['fix'] += [(0x7000+(col+i*2+k)*32+row+half, ink << 12 | GLYPH[c][k*2+half]) for half in (0, 1) for i, c in enumerate(s) for k in (0, 1)]
def text(f, s, row): small(f, s, 20-len(s), row)      # in the middle, two rows tall
def wipe(f, s, row): text(f, ' '*len(s), row)
def say(a, b, s, row=25): text(a, s, row); wipe(b, s, row)
KNOWN = {}
def sky(stops):      # a colour every two lines
    k = str(stops)
    if k not in KNOWN:
        x = np.arange(-8, 124)/112; g = tuple(map(tiles.word, np.stack([np.interp(x, [q[0] for q in stops], [q[1][j] for q in stops]) for j in range(3)], 1).tolist()))
        if g not in SEEN: SEEN[g] = len(SKY); SKY.append(g)
        KNOWN[k] = SEEN[g]
    return KNOWN[k]
blend = lambda A, B, t: [(a[0], tuple(mix(p, q, t) for p, q in zip(a[1], b[1]))) for a, b in zip(A, B)]
SURFACE = [(0, (60, 190, 230)), (.35, (30, 110, 210)), (.7, (30, 50, 160)), (1, (24, 24, 110))]; DEEP = [(0, (24, 40, 140)), (.35, (40, 24, 120)), (.7, (90, 20, 130)), (1, (190, 40, 140))]; NIGHT = [(0, (4, 2, 24)), (.35, (14, 6, 50)), (.52, (120, 16, 110)), (1, (10, 4, 30))]; FEAR = [(0, (30, 0, 20)), (.35, (70, 0, 40)), (.52, (230, 40, 70)), (1, (30, 0, 20))]; STAGE = [(0, (6, 4, 40)), (.35, (30, 10, 100)), (.7, (150, 20, 130)), (1, (255, 110, 90))]; WHITE = [(q, (255, 255, 255)) for q in (0, .3, .6, 1)]; BLACK = [(q, (0, 0, 0)) for q in (0, .3, .6, 1)]
def dim(c, k): r, g, b = (c >> 8 & 15) << 1 | c >> 14 & 1, (c >> 4 & 15) << 1 | c >> 13 & 1, (c & 15) << 1 | c >> 12 & 1; r, g, b = (int(v*k) for v in (r, g, b)); return (r & 1) << 14 | (g & 1) << 13 | (b & 1) << 12 | r >> 1 << 8 | g >> 1 << 4 | b >> 1
def lit(c, k): r, g, b = (c >> 8 & 15) << 1 | c >> 14 & 1, (c >> 4 & 15) << 1 | c >> 13 & 1, (c & 15) << 1 | c >> 12 & 1; r, g, b = (int(v+(31-v)*k) for v in (r, g, b)); return (r & 1) << 14 | (g & 1) << 13 | (b & 1) << 12 | r >> 1 << 8 | g >> 1 << 4 | b >> 1
mixc = lambda a, b, t: tuple(mix(p, q, t) for p, q in zip(a, b))
def giant(f, o, x, y, s):      # two pieces, one above the other; o: the first strip and the picture
    lv = max(0, int(clamp(s, 0, 1)*4096)//16-1); w, h, _ = PICS[o[0][1]]; top = round(y-h*16*s); draw(f, o[0], x-w*8*s, top, s); draw(f, o[1], x-w*8*s, top+shown(lv, h*16), s)
def bubbles(S, a, b, small, big, speed=1.3, seed=1):
    r = np.random.default_rng(seed); O = [(S.add('bubble' if i < small else 'bubble-big'), r.uniform(0, 340), r.uniform(0, 260), r.uniform(.7, 1.3), r.uniform(0, 6)) for i in range(small+big)]
    for f in range(a, b):
        for o, x, y, v, p in O: q = (y-(f-a)*v*speed*(1.5 if o[1] == 'bubble-big' else 1)) % 270-32; draw(f, o, x+7*math.sin(f*.05+p)-10, q, .75+.25*math.sin(p))
def lines(q):
    n = np.zeros(224, int)
    for slot, im, x, y, sx, sy in q['obj']:
        w, h, _ = PICS[NAMES[im]]; e = [int(x+i*16*sx/4096) for i in range(w+1)]; k = sum(p > -16 and p < 320 and r > p for p, r in zip(e, e[1:])); hh = -(-(h*16*(sy//16)//256)//16)*16; n[max(0, y):max(0, min(224, y+hh))] += k
    return n
def thin(a, b, kind='tower'):      # the farthest go when a line has too many strips
    for q in F[a:b]:
        while (n := lines(q)).max() > 94:
            row = n.argmax(); t = [i for i, o in enumerate(q['obj']) if NAMES[o[1]].startswith(kind) and o[3] <= row < o[3]+PICS[NAMES[o[1]]][1]*o[5]/256]
            if not t: break
            q['obj'].pop(min(t, key=lambda i: (q['obj'][i][4]*PICS[NAMES[q['obj'][i][1]]][0], q['obj'][i][0])))
def crowd():      # how many strips each line asks for: past 96 the console leaves the last ones out
    worst = []
    for f, q in enumerate(F):
        n = np.zeros(224, int); tot = 0
        for slot, im, x, y, sx, sy in q['obj']:
            w, h, _ = PICS[NAMES[im]]; e = [int(x+i*16*sx/4096) for i in range(w+1)]; k = sum(p > -16 and p < 320 and r > p for p, r in zip(e, e[1:])); hh = -(-(h*16*(sy//16)//256)//16)*16; n[max(0, y):max(0, min(224, y+hh))] += k; tot += k
        worst.append((int(n.max()), f, tot))
    return worst
def pack(base):
    """The records, as the program reads them: colours, skies and drawings from address `base` of the
    megabyte that is always there, the pictures' lists in megabytes that take turns at 0x200000."""
    o = bytearray(); banks = bytearray(); clouds = [q['cloud'] for q in F]; c0 = next(i for i, c in enumerate(clouds) if c); c1 = c0+sum(c is not None for c in clouds)
    def here():
        while len(o) % 4: o.append(0)
        return base+len(o)
    b0 = here(); o.extend(BLOB); skies = here(); [o.extend(words(g)) for g in SKY]; pics = []
    for n in NAMES: w, h, m = PICS[n]; pics.append((w, h, here())); o.extend(b''.join(struct.pack('>HH', t & 0xffff, p << 8 | (t >> 16) << 4) for t, p in m))
    ptab = here(); [o.extend(struct.pack('>HHI', *p)) for p in pics]; fr = []
    for q in F:
        r = struct.pack('>IHHHH', skies+264*q['sky'], len(q['obj']), len(q['pal']), len(q['fix']), q['loose'])
        r += b''.join(struct.pack('>HHhhHH', *v) for v in q['obj'])+b''.join(struct.pack('>HHI', d*2, n, b0+at) for d, n, at in q['pal'])+b''.join(struct.pack('>HH', *v) for v in q['fix'])
        if len(banks) % 0x100000+len(r) > 0xffff0: banks += bytes(-len(banks) % 0x100000)      # the last sixteen bytes choose the bank
        fr.append(len(banks) >> 20 << 24 | 0x200000 | len(banks) & 0xfffff); banks += r
    ftab = here(); o.extend(struct.pack(f'>{len(fr)}I', *fr)); ctab = here(); o.extend(b''.join(struct.pack('>4B2hH', *c) for c in clouds[c0:c1])); st = here()
    for s in SCENES:
        o.extend(struct.pack('>HH', s.start, len(s.put))); [o.extend(struct.pack('>HHHH', *p)) for p in s.put]
    o.extend(b'\xff\xff\0\0'); return bytes(o), bytes(banks), dict(PICS=ptab, FRAMES=ftab, SETS=st, LAST=LAST, CLOUDS=ctab, CLOUD0=c0, CLOUD1=c1)
unword = lambda c: ((c >> 8 & 15) << 1 | c >> 14 & 1, (c >> 4 & 15) << 1 | c >> 13 & 1, (c & 15) << 1 | c >> 12 & 1)
def mixw(a, b, t): r, g, b = (int(round(mix(p, q, t))) for p, q in zip(unword(a), unword(b))); return (r & 1) << 14 | (g & 1) << 13 | (b & 1) << 12 | r >> 1 << 8 | g >> 1 << 4 | b >> 1
CAST_, FRIENDS_, THINGS_ = tiles.CAST, tiles.FRIENDS, tiles.THINGS
