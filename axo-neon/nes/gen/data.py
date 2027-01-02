"""Everything that is not code: build/chr.bin (the pictures), build/bank2.bin to bank5.bin
and build/data.h, which says where each thing is. Figures, letters and tunes begin as the
ColecoVision's (../colecovision/assets); here they get a third colour and another chip."""
import sys, os, re, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE, '..')); os.makedirs('build', exist_ok=True)
sys.path.insert(0, '../caves'); import caves
OLD = '../colecovision/'; H = []; chars = bytearray()
def blocks(path): return [l.rstrip('\n') for l in open(path, encoding='utf-8') if not l.startswith(';')]
def tile(a): return bytes(sum((int(a[y][x]) & 1) << (7-x) for x in range(8)) for y in range(8))+bytes(sum((int(a[y][x]) >> 1) << (7-x) for x in range(8)) for y in range(8))
def bank(name, d, size):
    """A run of pictures at a place the mapper can show: in units of 1 KB."""
    assert len(d) <= size, (name, len(d)); H.append(f'#define CHR_{name} {len(chars)//1024}'); chars.extend(d.ljust(size, b'\0'))
# ---- letters: the tile is the letter's own number less 32
G, F = re.search(r"^G = '(.*)'$", open(OLD+'gen/data.py').read(), re.M)[1], re.search(r"^F = '(.*)'\.split", open(OLD+'gen/data.py').read(), re.M)[1].split()
font = [np.zeros((8, 8), int) for _ in range(64)]
for g, f in zip(G, F):
    c = bytes.fromhex(f)
    for y in range(7): v = sum((c[x] >> y & 1) << (6-x) for x in range(5)); v |= v >> 1; font[ord(g)-32][y] = [3*(v >> (7-x) & 1) for x in range(8)]
font[ord('*')-32] = np.array([[int(k) for k in r] for r in ('00000000', '03303300', '33333330', '33333330', '03333300', '00333000', '00030000', '00000000')])       # a heart
font[ord('+')-32] = np.array([[int(k) for k in r] for r in ('00000000', '33000000', '33330000', '33333300', '33330000', '33000000', '00000000', '00000000')])       # what is chosen
letters = b''.join(map(tile, font))
# ---- rock: five kinds, and for each a tile for every choice of open sides (1 above, 2 right, 4 below, 8 left)
KINDS = (('22222222', '22222221', '21222222', '22222222', '22222222', '22221222', '22222222', '12222222'),         # sand
         ('22212222', '22212222', '22212222', '11111111', '22222221', '22222221', '22222221', '11111111'),         # bricks
         ('22222212', '22222122', '22221222', '22212222', '22222222', '21222222', '12222222', '22222222'),         # ice
         ('22112222', '21221222', '21221222', '22112211', '22221122', '11222222', '22122112', '22212222'),         # coral
         ('22222222', '11112222', '22221111', '22222222', '22222222', '22211112', '11122221', '22222222'))         # wood
def rocks(k):
    o = b''
    for m in range(16):
        a = np.array([[int(c) for c in r] for r in KINDS[k]])
        if m & 4: a[7] = 1; a[6][a[6] == 2] = 1 if k != 1 else 2
        if m & 2: a[:, 7] = 1
        if m & 8: a[:, 0] = 3
        if m & 1: a[0] = 3; a[1] = [3, 3, 2, 3, 3, 3, 2, 3]; a[2] = [2, 3, 2, 2, 3, 2, 2, 2]
        if m & 9 == 9: a[0][0] = 0
        if m & 3 == 3: a[0][7] = 0
        if m & 12 == 12: a[7][0] = 0
        if m & 6 == 6: a[7][7] = 0
        o += tile(a)
    return o
# ---- light from the surface, aslant and fainter with the depth: 8 tiles by 6, over and over, and it trembles in four pictures
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16+1/32
def rays(p):
    t = (0, .6, 1.2, .6)[p]; W = lambda n, s: .5+.5*math.sin(n*math.tau/64+s)
    z = np.array([[int((.15+.85*W(2*(x+y*.5), t)*W(3*(x+y*.5), 1-t)+.3*W(x+y*.5, 2+t))*(1-y/48) > BAYER[y & 3][x & 3]) for x in range(64)] for y in range(48)])
    return b''.join(tile(z[r*8:r*8+8, c*8:c*8+8]) for r in range(6) for c in range(8))
RAYS = [rays(p) for p in range(4)]
for k in range(5):
    for p in range(4): bank(f'ROCK{k}{p}', letters+rocks(k)+RAYS[p], 2048)
H += ['#define ROCK 64', '#define RAYS 80']
# ---- plants far away, in the one dark colour all palettes share; they sway: four pictures of the same tiles
reef = np.array(Image.open('../../nes/assets/reef.png').convert('L'))[:, 64:192]; PH = 4; field = []
def swaying(p): return np.stack([np.roll(reef[y] > 24, round((0, 1, 0, -1)[p]*1.9*((128-y)/128)**1.5)) for y in range(128)])
H.append('#define CHR_PLANT0 CHR_PLANT00')
for b, name in enumerate(('reef', 'kelp', 'temple', 'vents')):
    ways = [swaying(p) for p in range(PH)] if not b else list(np.array(Image.open(f'assets/{name}.png').convert('L')).reshape(4, 96, 128) > 0)
    seen = {(b'\0'*16,)*PH: 0}; plants = [bytearray(16) for _ in range(PH)]
    for r in range(12):
        for c in range(16):
            k = tuple(tile(w[r*8:r*8+8, c*8:c*8+8].astype(int)) for w in ways)
            if k not in seen:
                seen[k] = len(seen)
                for p in range(PH): plants[p] += k[p]
            field.append(128+seen[k] if seen[k] else 0)
    print(name, len(seen), 'tiles'); assert len(seen) <= 128
    field += [0]*64                         # under the floor, where there are holes
    for p in range(PH): bank(f'PLANT{b}{p}', bytes(plants[p]), 2048)
# ---- figures of 16 by 16: the body 2, the light 3, and around them and in their holes the dark, 1
def sprites():
    S, L, i = {}, blocks(OLD+'assets/sprites.txt'), 0
    while i < len(L):
        if not L[i].strip(): i += 1; continue
        names = [n.split()[0] for n in L[i].split('|')]; rows = [r.split() for r in L[i+1:i+17]]; i += 17
        for k, n in enumerate(names): S[n] = np.array([[{'#': 2, 'o': 3}.get(x, 0) for x in r[k][:16].ljust(16, '.')] for r in rows])
    return S
def rim(a):
    o = a.copy(); p = np.pad(a, 1) > 0; n = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]; o[(a == 0) & n] = 1; return o
def lit(a):
    """A little light on the body, from above."""
    o = a.copy()
    for y in range(1, 15):
        for x in range(1, 15):
            if a[y][x] == 2 and a[y-1][x] == 0 and a[y][x-1] == 2 and a[y][x+1] == 2 and y < 7: o[y][x] = 3
    return o
S = sprites(); ring = S['bubble']; fig = bytearray(); E = []
def add(name, a):
    E.append(name); a = np.asarray(a)
    for x in (0, 8): fig.extend(tile(a[:8, x:x+8])+tile(a[8:, x:x+8]))
def bubble(inside=None):
    o = np.zeros((16, 16), int); o[ring > 0] = 2
    for y, x in ((4, 5), (4, 6), (5, 4), (5, 5), (6, 4)): o[y][x] = 3
    if inside is not None: i = rim(inside); o = np.where(i > 0, i, o)
    return o
for n in ('axo_stand', 'axo_walk1', 'axo_walk2', 'axo_jump', 'axo_blow', 'axo_hurt'): add(n, rim(S[n]))
for n in ('urchin', 'crab', 'jelly', 'puffer'):
    for k in '12': add(f'{n}_{k}', rim(lit(S[f'{n}_{k}'])))
add('small', rim(S['small_urchin'])); add('bubble', bubble()); add('lit', np.where(S['spark'] > 0, 3, bubble()))
for n in ('urchin', 'crab', 'jelly', 'puffer'): add('caught_'+n, bubble(S['small_'+n]))
add('burst_1', S['burst_1']); add('burst_2', S['burst_2']); add('bolt', rim(np.where(S['bolt'] > 0, 3, 0)))
for n in ('banana', 'cherry', 'grapes', 'orange', 'pine', 'gem'): add(n, rim(lit(S[n])))
D35 = {'0': (7,5,5,5,7), '1': (2,6,2,2,7), '2': (7,1,7,4,7), '3': (7,1,7,1,7), '4': (5,5,7,1,1), '5': (7,4,7,1,7), '8': (7,5,7,5,7)}
for w in ('500', '1000', '2000', '4000', '8000', '3000'):
    a = np.zeros((16, 16), int); x = 8-len(w)*2
    for k, ch in enumerate(w):
        for r in range(5):
            for b in range(3): a[5+r][x+k*4+b] = 3*(D35[ch][r] >> (2-b) & 1)
    add('p'+w, rim(a))
y, x = np.mgrid[0:16, 0:16]-7.5; add('lamp', np.where(x*x+y*y < 30, np.where((x+2)**2+(y+2)**2 < 6, 3, 2), 0))
bank('FIGURES', bytes(fig), 4096); H.append('enum { '+', '.join('S_'+n.upper() for n in E)+' };'); print('figures:', len(E))
ART = '../../../axo-neon/art/frames/'
# ---- the giant, 80 by 72, in tiles: two poses, two ways, at every second dot across and down. 11 tiles by 10 each, always the
# same numbers: to move it less than a tile is to show another bank
def fish(n, w, h):
    f = Image.open(ART+n+'.png').convert('RGBA'); f = f.crop(f.getbbox()).resize((w, h), Image.LANCZOS); p = np.array(f).astype(int); r, g, b, al = (p[:, :, k] for k in range(4)); l = (r+g+b)/3
    o = np.full((h, w), 2); o[l < 88] = 1; o[(r > 185) & (l > 150)] = 3; o[al < 120] = 0
    y, x = np.nonzero((r > 190) & (g > 180) & (b < 190) & (al > 200) & (np.arange(h)[:, None] < h/3)); return o, (int(x.mean().round()), int(y.mean().round())) if len(x) else None
at_lamp = []
for pose, n in enumerate(('boss-swim0', 'boss-spit')):
    a, lamp = fish(n, 80, 72); at_lamp.append(lamp)
    for way in range(2):
        q = a if not way else a[:, ::-1]
        for y in range(4):
            for x in range(4):
                z = np.zeros((80, 88), int); z[y*2:y*2+72, x*2:x*2+80] = q; bank(f'GIANT{pose}{way}{y}{x}', b''.join(tile(z[r*8:r*8+8, c*8:c*8+8]) for r in range(10) for c in range(11)), 2048)
H.append('#define LAMPS '+', '.join(f'{{{x}, {y}}}' for x, y in at_lamp)); print('lamps', at_lamp)
# ---- whole pictures: 0 to 3 a dot, a palette every 16 dots; the letters stay where they are
def picture(name, a, pal, words):
    keep = {ord(c)-32 for c in words+' '}; free = [k for k in range(256) if k not in keep]; T = {tile(font[k]): k for k in keep}; store = bytearray(letters.ljust(4096, b'\0')); nt = bytearray()
    for r in range(30):
        for c in range(32):
            t = tile(a[r*8:r*8+8, c*8:c*8+8])
            if t not in T: T[t] = free.pop(0) if free else 999; store[T[t]*16:T[t]*16+16] = t
            nt.append(T[t] & 255)
    print(name, len(T), 'tiles'); assert len(T) < 256, name; bank(name, bytes(store), 4096); pal = np.pad(pal, ((0, 1), (0, 0)))
    return bytes(nt)+bytes(int(pal[r][c] | pal[r][c+1] << 2 | pal[r+1][c] << 4 | pal[r+1][c+1] << 6) for r in range(0, 16, 2) for c in range(0, 16, 2))
def dots(p): return np.array(Image.open(OLD+'assets/'+p).convert('L')) > 127
a = np.zeros((240, 256), int); g = dots('logo.png'); box = np.where(g, 3, 2)
for y in range(88):
    for x in range(88):
        i, j = min(x//8, 10-x//8), min(y//8, 10-y//8)
        if i*j == 0 and i+j < 3: box[y][x] = 2*g[y][x]          # in the round corners the picture says where the blue is
a[56:144, 84:172] = box; a[168:200, 24:232] = np.where(dots('maker.png'), 3, 0); logo = picture('LOGO', a, np.zeros((15, 16), int), '')
def axo(n, h, flip):
    f = Image.open(ART+n+'.png').convert('RGBA'); f = f.crop(f.getbbox()); f = f.resize((round(f.width*h/f.height), h), Image.LANCZOS)
    if flip: f = f.transpose(0)
    p = np.array(f).astype(int); l = p[:, :, :3].sum(2)/3; s = p[:, :, :3].max(2)-p[:, :, :3].min(2); o = np.full(l.shape, 2); o[l < 112] = 1; o[(l > 196) & (s < 62)] = 3; o[p[:, :, 3] < 120] = 0; return o
a = np.zeros((240, 256), int); pal = np.zeros((15, 16), int); f = ImageFont.truetype('../../dreamcast/assets/outfit-variable.ttf', 40); f.set_variation_by_axes([900])
m = Image.new('L', (256, 240)); d = ImageDraw.Draw(m); d.text((128, 56), 'AXO NEON', font=f, fill=255, anchor='mm'); m = m.point(lambda v: 255 if v > 120 else 0); big = lambda n: np.array(m.filter(ImageFilter.MaxFilter(n))) > 0
a[big(7)] = 1; a[big(3)] = 3; a[np.array(m) > 0] = 2
for r, k in ((2, 0), (3, 1), (4, 2)): pal[r] = k
for n, x, flip, k in (('one-jump', 40, 0, 0), ('two-jump', 168, 1, 3)):
    z = axo(n, 48, flip); y = 96; u = a[y:y+z.shape[0], x:x+z.shape[1]]; u[z > 0] = z[z > 0]; pal[6:9, x//16:(x+63)//16] = k
title = picture('TITLE', a, pal, '+12 PLAYERS BANANAI.GAMES FREE 2027')
a = np.zeros((240, 256), int); pal = np.zeros((15, 16), int)
def put(z, x, y, k): u = a[y:y+z.shape[0], x:x+z.shape[1]]; u[z > 0] = z[z > 0]; pal[y//16:(y+z.shape[0]+15)//16, x//16:(x+z.shape[1]+15)//16] = k
put(axo('one-jump', 48, 0), 16, 112, 1); put(axo('two-jump', 48, 1), 192, 112, 2); put(fish('boss-sad', 90, 80)[0], 83, 80, 0)
end = picture('END', a, pal, 'THE SEA IS SAFE! SCORE 0123456789 THANK YOU FOR PLAYING THE WHOLE GAME IS FREE AT BANANAI.GAMES')
# ---- a word for every fifth cave, the same as on the ColecoVision
def word(k): h = (k*0x6B5D+0x35A7) & 0xFFFF; h ^= h >> 7; return ''.join('BCDFGHJKLMNPRSTV'[h >> 4*i & 15] for i in range(4))
H.append('#define WORDS '+', '.join(f'"{word(k)}"' for k in range(1, 20)))
# ---- the tunes: notes as periods, a byte a sixteenth and voice
src = open(OLD+'gen/data.py').read(); ns = {'blocks': lambda p: blocks(OLD+p)}; i = src.index("N = {'C'"); exec(src[i:src.index('def hz')], ns); exec(src[src.index('KEEP, OFF'):src.index('# ---- a game to look at')], ns); T = ns['tunes']()
notes = b''.join(min(2047, round(1789773/16/(440*2**((m-69)/12)))-1).to_bytes(2, 'little') for m in range(ns['LOW'], 110))
# ---- the banks
def write(n, at, things):
    b = bytearray()
    for name, d in things: H.append(f'#define {name} ((const u8 *)0x{at+len(b):X})'); b += d
    assert len(b) <= 8192, (n, len(b)); open(f'build/bank{n}.bin', 'wb').write(b.ljust(8192, b'\xff')); print('bank', n, len(b))
C = list(caves.packed()); HALF = 60; H.append(f'#define HALF {HALF}')
write(2, 0xA000, [('CAVES_0', b''.join(C[:HALF]))]); write(3, 0xA000, [('CAVES_1', b''.join(C[HALF:]))])
write(4, 0xA000, [('FIELD', bytes(field)), ('NT_LOGO', logo), ('NT_TITLE', title), ('NT_END', end)]); write(5, 0xA000, [('NOTES', notes)]+[(f'TUNE{k}', bytes(t[3])) for k, t in enumerate(T)])
for k, t in enumerate(T): H.append(f'#define T_{t[0].upper()} {k}')
H.append('#define TUNES '+', '.join(f'{{TUNE{k}, {t[4]}, {t[1]}, {int(t[2])}}}' for k, t in enumerate(T)))
assert len(chars) <= 262144; n = 32768
while n < len(chars): n *= 2
open('build/chr.bin', 'wb').write(bytes(chars).ljust(n, b'\0')); print('pictures:', len(chars)//1024, 'of', n//1024, 'KB')
h = '/* Made by gen/data.py. */\n'+'\n'.join(H)+'\n'
if not os.path.exists('build/data.h') or open('build/data.h').read() != h: open('build/data.h', 'w', newline='\n').write(h)
