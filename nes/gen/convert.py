"""assets/ into the cartridge: tiles, screens, figures, the story, the song."""
import sys, math
import numpy as np
from PIL import Image
sys.path.insert(0, 'gen'); import song
def pic(n): return np.asarray(Image.open(f'assets/{n}.png'))
def tile(t): return bytes(int(''.join(str(v & 1) for v in r), 2) for r in t)+bytes(int(''.join(str(v >> 1 & 1) for v in r), 2) for r in t)
def cells(im, name, first=(bytes(16),)):
    """Tiles without repeats, the map of them, and the palette of each 16x16."""
    c = im & 3; h, w = im.shape; tiles = list(first); at = {t: i for i, t in enumerate(tiles)}; m = np.zeros((h//8, w//8), int)
    for y in range(h//8):
        for x in range(w//8):
            t = tile(c[y*8:y*8+8, x*8:x*8+8])
            if t not in at: at[t] = len(tiles); tiles.append(t)
            m[y, x] = at[t]
    pal = np.array([[(lambda q: int(q[q > 0][0]) >> 2 if (q > 0).any() else 0)(im[y:y+16, x:x+16].ravel()) for x in range(0, w, 16)] for y in range(0, h, 16)])
    assert len(tiles) <= 256, (name, len(tiles)); print(name, len(tiles), 'tiles'); return b''.join(tiles).ljust(4096, b'\0'), m, pal
def attr(p): return bytes(int(p[y, x] | p[y, x+1] << 2 | p[y+1, x] << 4 | p[y+1, x+1] << 6) for y in range(0, p.shape[0], 2) for x in range(0, p.shape[1], 2))
farT, farM, farP = cells(pic('far'), 'far'); reefT, reefM, reefP = cells(pic('reef'), 'reef'); flT, flM, flP = cells(pic('floor')[:, :512], 'floor')
G = pic('giant'); gi = [cells(G[:, k*144:k*144+144], f'giant{k}') for k in range(3)]
# One map serves the three: a cell keeps its number, only what is drawn in it changes.
used = np.zeros((16, 18), bool)
for k in range(3): used |= gi[k][1] > 0
n = int(used.sum()); print('giant, cells used', n); gm = np.zeros((16, 18), int); gm[used] = np.arange(1, n+1); assert n < 256
gT = [b''.join([bytes(16)]+[tile(G[y*8:y*8+8, k*144+x*8:k*144+x*8+8] & 3) for y, x in zip(*np.where(used))]).ljust(4096, b'\0') for k in range(3)]
gp = np.where(gi[0][2] > 0, gi[0][2], np.where(gi[1][2] > 0, gi[1][2], gi[2][2]))
# Screens: rows 0-7 far, 8-23 reef or giant, 24-29 floor.
LEFT = 14  # the giant's first column in its screen
scr = np.zeros((2, 30, 32), int); pal = np.zeros((2, 16, 16), int)
for s in (0, 1): scr[s, :8], scr[s, 24:], pal[s, :4], pal[s, 12:15] = farM, flM[:, s*32:s*32+32], farP, 3
scr[0, 8:24], pal[0, 4:12] = reefM, reefP
# The second screen is the same plants in another order.
order = [c for a, b in ((26, 32), (10, 14), (0, 6), (22, 26), (6, 10), (14, 22)) for c in range(a, b)]; scr[1, 8:24] = reefM[:, order]; pal[1, 4:12] = reefP[:, [c//2 for c in order[::2]]]
gs = np.zeros((16, 32), int); gs[:, LEFT:LEFT+18] = gm; gq = np.zeros((8, 16), int)+1; gq[:, LEFT//2:LEFT//2+9] = gp
# Figures: 8x16 pieces, each with its place and palette.
spT = []; sat = {}
def piece(c):
    b = tile(c[:8] & 3)+tile(c[8:] & 3)
    if b not in sat: sat[b] = len(spT); spT.append(b)
    return sat[b]*2+1
def figure(im, first=0, ox=0, oy=0):
    out = []
    for y in range(0, im.shape[0], 16):
        for x in range(0, im.shape[1], 8):
            c = im[y:y+16, x:x+8]
            if (c > 0).any(): out.append((y+oy, piece(c), first+(int(c[c > 0][0])-1 >> 2), x+ox))
    return out
A = pic('axolotl'); axo = [figure(A[:, k*48:k*48+48]) for k in range(A.shape[1]//48)]; b = pic('bits'); lamp = [figure(b[:, k*32:k*32+32], 2) for k in (0, 1)]; bub = [figure(b[:16, 64+k*16:k*16+80], 2) for k in range(4)]
print('figures', len(spT)*2, 'tiles', max(map(len, axo)), 'pieces'); assert len(spT) <= 128
sprT = b''.join(spT).ljust(4096, b'\0')
# Colours, set by set.
W, P, GR, F, S = (0x01, 0x11, 0x21), (0x04, 0x15, 0x35), (0x0c, 0x1c, 0x3c), (0x03, 0x13, 0x2c), [(0x0f, 0x25, 0x30), (0x0f, 0x15, 0x25), (0x28, 0x30, 0x17), (0x11, 0x21, 0x30)]
def dim(c, k): return 0x0f if (c >> 4) < k or k == 3 else c-16*k if c & 15 < 13 else 0x0f
def pset(bg, sp=S): return bytes(v for q in (*bg, *sp) for v in (0x0f, *q))
D = lambda q, k: tuple(dim(c, k) for c in q)
night = (0x0f, 0x01, 0x11); V, V2, FI, FI2 = (0x03, 0x13, 0x30), (0x03, 0x23, 0x30), (0x03, 0x14, 0x25), (0x04, 0x25, 0x35); fl = (0x0f, 0x03, 0x1c); hot = (0x05, 0x15, 0x36)
sets = [pset([D(q, 3) for q in (W, P, GR, F)], [D(q, 3) for q in S])]+[pset([D(q, k) for q in (W, P, GR, F)], [D(q, k) for q in S]) for k in (2, 1, 0)]
sets += [pset([(0x0f, 0x01, 0x11), P, GR, (0x0f, 0x03, 0x1c)]), pset([(0x0f, 0x0f, 0x01), D(P, 1), D(GR, 1), (0x0f, 0x0f, 0x0c)])]  # 4, 5: it gets dark
sets += [pset([night, V, FI, fl]), pset([(0x01, 0x11, 0x21), V2, FI2, F]), pset([(0x04, 0x05, 0x15), V2, FI2, (0x04, 0x05, 0x26)])]  # 6 the chase, 7 on the beat, 8 the bite
sets += [pset([D(q, k) for q in ((0x01, 0x11, 0x21), V2, FI2, F)], [D(q, k) for q in S]) for k in (1, 2, 3)]
# The story, a television frame at a time.
fr = song.frames(); N = len(fr); BAR = 96; rec = []; ease = lambda t: t*t*(3-2*t)
def seg(t, pts):
    for (a, u), (c, v) in zip(pts, pts[1:]):
        if t <= c: return u+(v-u)*ease(max(0, (t-a)/(c-a)))
    return pts[-1][1]
load = 5*BAR+34; SPEED = 768/load; done = 0
for t in range(N):
    beat = t % 24; bar = t/BAR; chase = t >= 6*BAR
    ax = seg(t, [(0, -56), (110, 70), (230, 104), (360, 60), (470, 96), (560, 120), (640, 168), (740, 150), (830, 186), (900, 152), (990, 188), (1090, 160), (1180, 186), (1240, 178), (N, 262)])
    ay = 118+seg(t, [(0, 10), (150, -14), (300, 26), (420, -6), (560, 0), (700, 14), (800, -26), (930, 20), (1050, -18), (1200, 10), (N, -30)])+(3*math.sin(t*.09) if not chase else 4*math.sin(t*.26))
    fast = 14 if not chase else 5; f = [0, 1, 2, 1][t//fast % 4]
    if 5*BAR+40 < t < 6*BAR: f = 3
    gx = seg(t, [(0, -144), (6*BAR-20, -144), (6*BAR+70, 6), (7*BAR+48, -30), (8*BAR, 34), (9*BAR, -8), (10*BAR, 44), (11*BAR, 2), (12*BAR-24, 30), (12*BAR+40, 50), (13*BAR, 10), (N, -100)]) if chase or t > load else None
    if gx is None: bx = int(t*SPEED); bank = 0
    else:
        bx = int(LEFT*8-gx-.0) % 512; bank = 3 if beat in range(1, 9) and chase else 1+(t//9 % 2)
    if t < 5*BAR+30: ps = min(3, t//8)
    elif t < 6*BAR: ps = 4 if t < 5*BAR+60 else 5
    elif t > N-30: ps = 9+min(2, (t-N+30)//10)
    else: ps = 8 if t % BAR < 5 and t//BAR % 2 == 0 else 7 if beat < 5 else 6
    # What has just left on the left: the second screen empties, the first takes the giant.
    gone = min(64, max(0, (int(t*SPEED)-256)//8 if t < load else 64)); up = 255
    if done < gone: up = done; done += 1
    elif t == load+4: up = 64
    speed = 60 if not chase else 200; speed = int(seg(t, [(0, 96), (5*BAR, 96), (6*BAR, 230), (N, 230)]))
    lamp_x = 255 if gx is None or gx+99 < 4 else int(gx+99)
    rec.append(bytes([int(ax) & 255, int(ay), f | (0x80 if ax < 0 else 0)|(0x40 if ax > 255 else 0), bx & 255, bx >> 8 & 1 | bank << 1, ps, up, speed, lamp_x, 0, 0, 0, 0, 0, 0, 0]))
story = b''.join(rec)
# Banks of 8 KB. 0: screens. 1-3: the story. 4-5: the song.
nt = b''.join(bytes(int(v) for v in scr[s].ravel())+attr(pal[s][:16]) for s in (0, 1)); assert len(nt) == 2048
giantnt = bytes(int(v) for v in gs.T.ravel())+attr(gq)  # column by column
banks = [(nt+giantnt).ljust(8192, b'\xff')]; banks += [story[i:i+8192].ljust(8192, b'\0') for i in range(0, 3*8192, 8192)]
cur = b''; music = []
for q in song.stream(fr):
    if len(cur)+len(q)+1 > 8192: music.append((cur+b'\xff').ljust(8192, b'\0')); cur = b''
    cur += q
music.append(cur.ljust(8192, b'\0')); assert len(music) <= 2, len(music); banks += music+[bytes(8192)]*(2-len(music))
open('build/banks.bin', 'wb').write(b''.join(banks)); open('build/chr.bin', 'wb').write(b''.join((farT, flT, reefT, *gT, sprT)).ljust(32768, b'\0'))
def db(n, v): return f'{n}:\n'+''.join('\t.db '+','.join(str(int(x)) for x in v[i:i+16])+'\n' for i in range(0, len(v), 16))
def fig(n, q): return db(n, [v for p in q for v in (p[0], p[1], p[2], p[3])]+[255])
o = f'FRAMES = {N}\n'+'\t.bndry 256\n'+db('sine', [int(round(2.6*math.sin(i*2*math.pi/64)+1.2*math.sin(i*2*math.pi/32*3)))+4 for i in range(256)])
o += db('sets', b''.join(sets))+''.join(fig(f'axo{k}', q) for k, q in enumerate(axo))+''.join(fig(f'lamp{k}', q) for k, q in enumerate(lamp))+''.join(fig(f'bub{k}', q) for k, q in enumerate(bub))
o += 'axos:\n\t.dw '+','.join(f'axo{k}' for k in range(len(axo)))+'\nbubs:\n\t.dw '+','.join(f'bub{k}' for k in range(4))+'\nlamps:\n\t.dw lamp0,lamp1\n'
open('build/data.inc', 'w').write(o); print(N, 'frames,', len(b''.join(music)), 'of song')
