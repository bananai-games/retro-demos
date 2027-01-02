"""Everything that is not code: build/bank0.bin to bank6.bin, and build/data.h that
says where each thing is. The pictures in assets/ are made once by gen/pictures.py."""
import sys, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE, '..'))
sys.path.insert(0, '../caves'); import caves
def blocks(path): return [l.rstrip('\n') for l in open(path, encoding='utf-8') if not l.startswith(';')]
# ---- figures: 32 bytes each, left half then right half
def sprites():
    S, order, L, i = {}, [], blocks('assets/sprites.txt'), 0
    while i < len(L):
        if not L[i].strip(): i += 1; continue
        names = [n.split() for n in L[i].split('|')]; rows = [r.split() for r in L[i+1:i+17]]; i += 17
        for k, n in enumerate(names): S[n[0]] = ([r[k][:16].ljust(16, '.') for r in rows], 'lr' in n); order.append(n[0])
    return S, order
def pack(g, c):
    b = [int(''.join('01'[x == c] for x in r), 2) for r in g]; return bytes(v >> 8 for v in b)+bytes(v & 255 for v in b)
figures = 0
TWO = ('axo', 'urchin', 'crab', 'small', 'jelly', 'puffer'); H = []; pats = bytearray()
def add(name, d): H.append(f'#define S_{name.upper()} {(figures+len(pats))//8}'); pats.extend(d)
S, order = sprites()
# ---- what fruit was worth
D35 = {'0': (7,5,5,5,7), '1': (2,6,2,2,7), '2': (7,1,7,4,7), '3': (7,1,7,1,7), '4': (5,5,7,1,1), '5': (7,4,7,1,7), '8': (7,5,7,5,7)}
def worths():
    for w in ('500', '1000', '2000', '4000', '8000', '3000'):
        g = [0]*16; x = 8-len(w)*2
        for k, ch in enumerate(w):
            for r in range(5): g[5+r] |= D35[ch][r] << (13-x-k*4)
        add('p'+w, bytes(v >> 8 & 255 for v in g)+bytes(v & 255 for v in g))
LAST = ['jelly_1', 'jelly_2', 'puffer_1', 'puffer_2', 'small_jelly', 'small_puffer', 'crab_1', 'crab_2', 'small_crab']
order = [n for n in order if n not in ['bubble', 'spark', 'life']+LAST]
for n in order+['bubble', 'p']+LAST:               # the last ones are not where the giant is, who takes their place
    if n == 'p': worths(); continue
    g, lr = S[n]
    for way, h in ((('_R', g), ('_L', [r[::-1] for r in g])) if lr else (('', g),)):
        add(n+way, pack(h, '#'))
        if n.startswith(TWO): add(n+way+'_O', pack(h, 'o'))
H.append(f'#define CRABS {len(pats)-18*32}'); pats, base = bytearray(), bytes(pats); figures = len(base)-18*32
# ---- the giant: a picture of 64 by 56 in 9 by 8 tiles at every second pixel, and its white parts as figures
def giant(path):
    im = Image.open(path).convert('L'); return [[im.getpixel((x, y)) for x in range(64)] for y in range(56)]       # 0 water, 120 body, 255 white, 200 lantern
PARTS = ((32, 18, 255), (48, 18, 255), (28, 36, 255), (44, 36, 255), (43, 3, 200)); B = {}
for pose in (0, 1):
    g = giant(f'assets/giant{pose}.png')
    for way in (0, 1):
        h = [r[::-1] for r in g] if way else g
        out = bytearray()
        for sy in (0, 2, 4, 6):
            for sx in (0, 2, 4, 6):
                box = [[0]*72 for _ in range(64)]
                for y in range(56):
                    for x in range(64): box[y+sy][x+sx] = h[y][x] == 120
                for r in range(8):
                    for c in range(9):
                        for y in range(8): out.append(sum(box[r*8+y][c*8+x] << (7-x) for x in range(8)))
        B[pose*2+way] = bytes(out); assert len(out) == 9216
        for k, (x, y, v) in enumerate(PARTS):
            if pose and k not in (2, 3): continue
            q = [''.join('#' if 0 <= x+a < 64 and g[y+b][x+a] == v else '.' for a in range(16)) for b in range(16)]
            if way: q = [r[::-1] for r in q]
            add(f'giant{pose}_{"RL"[way]}{k}', pack(q, '#'))
H.append('#define GIANT_PARTS '+', '.join(f'{x}, {y}' for x, y, v in PARTS))
print('figures', len(base)//32, (figures+len(pats))//32); assert figures+len(pats) <= 2048
# ---- the bubble on the canvas: 3 columns of 16, four shifts; the plain one and the one with lightning
def rise(g): h = g+['.'*16]*2; d = ['.'*16]*2+g; return [''.join('#' if a != b else '.' for a, b in zip(r, q)) for r, q in zip(h, d)]      # from one place to the one two dots higher
def shifted(g):
    o = bytearray()
    for s in (0, 2, 4, 6):
        v = [int(''.join('01'[x == '#'] for x in r), 2) << (8-s) for r in g]
        for c in (16, 8, 0): o += bytes(r >> c & 255 for r in v)
    return o
ring = S['bubble'][0]; lit = [''.join('#' if '#' in (a, b) else '.' for a, b in zip(r, q)) for r, q in zip(ring, S['spark'][0])]
# ---- rock
def rocks():
    L = blocks('assets/rocks.txt'); o = []; i = 0
    def tiles(rows):
        out = bytearray()
        for r in range(0, len(rows), 8):
            for c in (0, 8):
                out += bytes(int(''.join('01'[x == '#'] for x in t[0][c:c+8]), 2) for t in rows[r:r+8]); out += bytes(int(t[1]) << 4 | int(t[2]) for t in rows[r:r+8])
        return out
    while i < len(L):
        n = L[i].strip(); k = 8 if n == 'top' else 16
        if not n: i += 1; continue
        o.append((n, tiles([r.split() for r in L[i+1:i+1+k]]))); i += k+1
    return o
R = rocks(); rock = b''.join(d for n, d in R[:-1]); plant = R[-1][1]; assert len(rock) == 5*96
# The same five in other colours, for the hundred caves: every cave's `look` is rock + 5 * tint.
def tint(d, t):
    F = ((4, 5, 7), (12, 2, 3), (6, 8, 9), (4, 13, 9)); own = [f for f in F[:3] if sum(v >> 4 in f for v in d) > 40]; own = own[0] if own else None
    m = {}
    if t:
        new = F[({(4, 5, 7): 0, (12, 2, 3): 1, (6, 8, 9): 2}.get(own, 3)+t) % 4]; m = dict(zip(own or (), new))
        if not own: m = {10: new[1], 11: new[2], 13: new[1], 4: new[0] if new[0] != 4 or t else 4}
    return bytes(b if k & 8 == 0 else m.get(b >> 4, b >> 4) << 4 | m.get(b & 15, b & 15) for k, b in enumerate(d))
looks = b''.join(tint(rock[k*96:k*96+96], t) for t in range(4) for k in range(5))
# ---- who made it: the B on its own blue, and the name
def dots(path, w, h):
    im = Image.open(path).convert('L'); assert im.size == (w, h), im.size; return b''.join(bytes(sum((im.getpixel((c+x, r+y)) > 127) << (7-x) for x in range(8)) for y in range(8)) for r in range(0, h, 8) for c in range(0, w, 8))
# ---- letters, 5 by 7 made bold
G = ' !-./0123456789:?ABCDEFGHIJKLMNOPQRSTUVWXYZ*'
F = '0000000000 00005F0000 0808080808 0060600000 2010080402 3E5149453E 00427F4000 4261514946 2141454B31 1814127F10 2745454539 3C4A494930 0171090503 3649494936 064949291E 0036360000 0201510906 7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E4149497A 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543 2A1C7F1C2A'.split()
assert len(G) == len(F); font = bytearray()
for f in F:
    c = bytes.fromhex(f)
    for y in range(8): v = sum((c[x] >> y & 1) << (6-x) for x in range(5)); font.append((v | v >> 1) if y < 7 else 0)
H.append('#define LETTERS "'+G+'"')
# ---- the tunes: notes as periods for each chip; a byte a sixteenth and voice
N = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11}
def midi(s): return N[s[:-1]]+12*(int(s[-1])+1)
LOW = 33                                # A1
def hz(m): return 440*2**((m-69)/12)
notes = range(LOW, 98); psg = b''.join(min(1023, round(3579545/32/hz(m))).to_bytes(2, 'little') for m in notes); ay = b''.join(round(1789773/16/hz(m)).to_bytes(2, 'little') for m in notes)
KEEP, OFF = 0, 1
def code(m): return m-LOW+2
def tunes():
    L = [l for l in blocks('assets/song.txt') if l.strip()]; T = []; i = 0
    while i < len(L):
        a, ch = L[i].split('|'); a, style = a.split(':'); w = a.split(); style = style.strip(); ch = ch.split(); lead, bass, arp, drum = [], [], [], []
        for k, c in enumerate(ch):
            n = L[i+1+k].split(); assert len(n) == 16, (w[1], k, len(n)); lead += [KEEP if x == '.' else OFF if x == '-' else code(midi(x)) for x in n]
            root = N[c.rstrip('m')]; lo = root+24+(12 if root < 9 else 0); third = 3 if c.endswith('m') else 4; up = root+(60 if root < 8 else 48); A = [code(up+t) for t in (0, third, 7, 12)]
            if style == 'soft': bass += [code(lo+12)]+[0]*7+[code(lo+19)]+[0]*7; arp += [A[x] if x is not None else 0 for x in (0, None, 1, None, 2, None, 3, None, 2, None, 1, None, 2, None, 1, None)]; drum += [0]*16
            elif style == 'bounce': bass += [code(lo+12), 0, OFF, 0, code(lo+19), 0, OFF, 0, code(lo+12), 0, OFF, code(lo+12), code(lo+19), 0, code(lo+24), 0]; arp += [OFF, 0, A[1], A[2], OFF, 0, A[2], A[3], OFF, 0, A[1], A[2], OFF, 0, A[3], A[2]]; drum += [1, 0, 3, 0, 2, 0, 3, 0, 1, 0, 1, 0, 2, 0, 3, 3 if k & 1 else 0]
            else: bass += [code(lo+12+(12 if x % 4 == 2 else 0)) if x % 2 == 0 else 0 for x in range(16)]; arp += [A[x] for x in (0, 1, 2, 3)*4]; drum += [1, 0, 3, 3, 2, 0, 3, 0, 1, 1, 3, 0, 2, 0, 3, 2 if k % 4 == 3 else 0]
        T.append((w[1], int(w[2]), 'once' in w, [v for q in zip(lead, bass, arp, drum) for v in q], len(ch)*16)); i += 1+len(ch)
    return T
# ---- a game to look at, made by core/play.c, a byte a tick of what was held:
# here how long and what. FILM=file: that one in its place, from the title to the end
film = os.environ.get('FILM', ''); demo = bytearray()
for h in open(film or 'assets/demo.bin', 'rb').read():
    if demo and demo[-1] == h and demo[-2] < 255: demo[-2] += 1
    else: demo += bytes((1, h))
# ---- the banks
def load(p): return open(p, 'rb').read() if os.path.exists(p) else b'\0'*12288
bank = {k: B[k] for k in B}; bank[4] = load('assets/title.sc2'); bank[5] = load('assets/end.sc2'); m = bytearray()
def put(name, d): H.append(f'#define {name} ((const u8 *)0x{0xC000+len(m):X})'); m.extend(d)
put('PATTERNS', base); H.append(f'#define PATTERNS_N {len(base)}'); put('GIANT_PATTERNS', pats); H.append(f'#define GIANT_N {len(pats)}'); put('RINGS', shifted(ring)+shifted(lit)); put('RISES', shifted(rise(ring))+shifted(rise(lit))); put('PLANT', plant); put('FONT', font); 
bank[6] = bytes(m); print('bank 6:', len(m)); assert len(m) <= 0x1400
cave = list(caves.packed()); HALF = 55
for k, L in ((0, cave[:HALF]), (1, cave[HALF:])): m = bytearray(bank[k]); put(f'CAVES_{k}', b''.join(L)); bank[k] = bytes(m)
H.append(f'#define HALF {HALF}'); m = bytearray(bank[2]); put('LOOKS', looks); put('LOGO', dots('assets/logo.png', 88, 88)); put('MAKER', dots('assets/maker.png', 208, 32)); bank[2] = bytes(m)
m = bytearray(bank[4]); put('DEMO', demo+b'\0'); H.append(f'#define FILM {int(bool(film))}'); H.append(f'#define START {os.environ.get("START", 100)}'); H.append(f'#define SEED {0x5A31+int(os.environ.get("SEED", 2))}'); bank[4] = bytes(m)
m = bytearray(bank[3]); T = tunes(); put('PSG_NOTES', psg); put('AY_NOTES', ay)
for k, (n, sp, once, d, c) in enumerate(T): H.append(f'#define T_{n.upper()} {k}'); put(f'TUNE{k}', bytes(d))
H.append('#define TUNES '+', '.join(f'{{TUNE{k}, {c}, {sp}, {int(once)}}}' for k, (n, sp, once, d, c) in enumerate(T)))
bank[3] = bytes(m); print('bank 3:', len(m)); assert len(m) <= 0x3400
for k, d in bank.items(): assert len(d) <= 16384-64, k; open(f'build/bank{k}.bin', 'wb').write(d)
h = '/* Made by gen/data.py. */\n'+'\n'.join(H)+'\n'
if not os.path.exists('build/data.h') or open('build/data.h').read() != h: open('build/data.h', 'w', newline='\n').write(h)
