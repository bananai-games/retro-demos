"""assets/ into build/data.bin and build/data.h."""
import sys, math
import numpy as np
from PIL import Image
sys.path.insert(0, 'gen'); import song
pic = lambda n: np.asarray(Image.open(f'assets/{n}.png')); be = lambda *v: b''.join((int(q) & 0xffff).to_bytes(2, 'big') for q in v)
def colours(n): p = Image.open(f'assets/{n}.png').getpalette()[:48]; return [tuple(round(v/255*7) for v in p[i*3:i*3+3]) for i in range(16)]
word = lambda q: int(q[2]) << 9 | int(q[1]) << 5 | int(q[0]) << 1
def tile(t): return bytes(int(r[i]) << 4 | int(r[i+1]) for r in t for i in range(0, 8, 2))
blob = bytearray(); H = {}
def put(name, b, whole=False):      # whole: the chip that copies it cannot cross 128 KB
    global blob
    blob += bytes(-len(blob) % 2)
    if whole and len(blob)//131072 != (len(blob)+len(b)-1)//131072: blob += bytes(-len(blob) % 131072)
    at = len(blob)+0x20000; blob += b
    if name: H[name] = at
    return at
def plane(im, first, line, high):
    at = {bytes(32): 0}; tiles = []; m = []
    for y in range(0, im.shape[0], 8):
        for x in range(0, im.shape[1], 8):
            t = im[y:y+8, x:x+8]; k = tile(t); f = tile(t[:, ::-1])
            if k in at: q = at[k]
            elif f in at: q = at[f] | 0x800
            else: q = at[k] = first+len(tiles); tiles.append(k)
            m.append(q | line << 13 | high << 15 if q else 0)
    return tiles, m
# ---- video memory: 1- planes, 888- two giants, then tables; 0xd000 drops, 0xf000 two riders
S = pic('sky').copy(); S[176:] = 0      # always behind the wave
sky, ms = plane(S, 1, 0, 0); W = pic('wave')[:144]; wave, mw = plane(W, 1+len(sky), 1, 1); print('tiles', len(sky), len(wave)); assert 1+len(sky)+len(wave) <= 888
put('TILES', b''.join(sky+wave)); H['TILES_LEN'] = 32*(len(sky)+len(wave)); put('SKYMAP', be(*ms)); put('WAVEMAP', be(*mw)); put('CREST', bytes(int(round(v)) for v in np.load('build/crest.npy')))
D = pic('drops'); put('DROPS', b''.join(tile(D[y:y+8, k*16+x:k*16+x+8]) for k in range(4) for x in (0, 8) for y in (0, 8)))
def blocks(im, sizes):      # sprites, column by column
    out = []; mask = 0; y0 = 0; n = 0
    for h in sizes:
        x0 = 0
        for w in sizes:
            p = im[y0*8:(y0+h)*8, x0*8:(x0+w)*8]; mask |= int((p > 0).any()) << n; n += 1; out += [tile(p[y*8:y*8+8, x*8:x*8+8]) for x in range(w) for y in range(h)]; x0 += w
        y0 += h
    return b''.join(out), mask
G = pic('giant'); gt = b''
for k in range(58): b, m = blocks(G[:, k*144:k*144+144], (4, 4, 4, 4, 2)); assert len(b) == 10368; gt += put(None, b[:5184], True).to_bytes(4, 'big')+put(None, b[5184:], True).to_bytes(4, 'big')+m.to_bytes(4, 'big')
put('GIANTS', gt); R = pic('rider'); rt = b''
for k in range(33): b, m = blocks(R[:, k*64:k*64+64], (4, 4)); rt += put(None, b, True).to_bytes(4, 'big')
put('RIDERS', rt); put('SINE', bytes(int(round(math.sin(i*math.pi/128)*127)) & 255 for i in range(256)))
# ---- skies: a colour a line, then one every eight, and the four lines of colours
DAY = [(0, (1, 0, 3)), (26, (3, 0, 4)), (52, (5, 1, 4)), (76, (7, 2, 2)), (96, (7, 4, 1)), (111, (7, 6, 2)), (112, (6, 3, 2)), (124, (4, 1, 3)), (150, (2, 0, 3)), (224, (1, 0, 2))]
DUSK = [(0, (0, 0, 1)), (40, (1, 0, 2)), (76, (2, 0, 3)), (100, (4, 0, 3)), (111, (5, 1, 2)), (112, (3, 0, 2)), (130, (1, 0, 2)), (224, (0, 0, 1))]
def grad(st, y): i = max(k for k in range(len(st)) if st[k][0] <= y); a, b = st[i], st[min(i+1, len(st)-1)]; u = 0 if a[0] == b[0] else (y-a[0])/(b[0]-a[0]); return np.array(a[1])*(1-u)+np.array(b[1])*u
base = [colours(n) for n in ('sky', 'wave', 'rider', 'giant')]; sets = {}; packed = []
def scene(dusk, fade, white=0):
    k = (round(dusk*8), round(fade*7), round(white*4))
    if k in sets: return sets[k]
    d, f, w = k[0]/8, k[1]/7, k[2]/4; mix = lambda q, tint: np.clip(np.round((np.array(q, float)*tint*f)*(1-w)+7*w), 0, 7).astype(int); err = np.zeros(3); g = []
    for y in [*range(113), *range(120, 240, 8)]:
        if y == 112: err[:] = 0
        c = (grad(DAY, y)*(1-d)+grad(DUSK, y)*d)*f*(1-w)+7*w+err; q = np.clip(np.round(c), 0, 7); err = (c-q)*(.95 if y < 113 else 0); g.append(word(q.astype(int)))
        if y == 112: g.append(0xffff)
    dark = [1-d*np.array((.35, .5, .2)), 1-d*np.array((.4, .45, .15)), 1-d*np.array((.1, .15, .05)), np.ones(3)]; pal = [word(mix(q, dark[l])) for l in range(4) for q in base[l]]; pal[0] = g[0]; sets[k] = len(packed); packed.append(be(*g, *pal)); return sets[k]
# ---- the story
BAR = 16*song.STEP; fr = song.frames(); N = len(fr); ease = lambda t: t*t*(3-2*t); story = b''
def seg(t, p):
    for (a, u), (c, v) in zip(p, p[1:]):
        if t <= c: return u+(v-u)*ease(max(0, (t-a)/(c-a)))
    return p[-1][1]
LEAPS = [(6*BAR, 7*BAR+70, -150, 330, 0), (8*BAR-6, 9*BAR+64, 330, -150, 1), (10*BAR-8, 11*BAR+30, -150, 250, 0)]
HOPS = [(2*BAR, 2*BAR+70, 46), (3*BAR+28, 3*BAR+100, 62), (6*BAR+30, 6*BAR+104, 58), (8*BAR+28, 8*BAR+110, 76), (10*BAR+20, 11*BAR+20, 100)]
for t in range(N):
    dusk = seg(t, [(0, 0), (3.5*BAR, 0), (5*BAR, 1), (9.5*BAR, 1), (11*BAR, .1), (N, 0)]); fade = min(1, t/28)*min(1, max(0, (N-6-t)/34)); beat = max(0, 1-(t-LEAPS[0][0]-2)/8) if t >= LEAPS[0][0]+2 else 0
    rx = seg(t, [(0, -70), (90, 90), (190, 130), (300, 100), (420, 160), (560, 120), (6*BAR, 170), (6*BAR+100, 120), (8*BAR, 90), (8*BAR+110, 170), (10*BAR, 130), (N, 128)]); lift, rf = 0, 255
    for a, b, h in HOPS:
        if a <= t < b: u = (t-a)/(b-a); lift = h*4*u*(1-u); rf = 9+int(24*ease(min(1, u*1.08))) % 24
    gx = gy = 0; gf = 255; flip = 0; sp = 0; sx = 0
    if 4.4*BAR < t < 5.9*BAR:     # only the lamp and the brow, behind the wave
        gx, gy, gf = seg(t, [(4.4*BAR, 250), (5.2*BAR, 150), (5.9*BAR, 60)]), seg(t, [(4.4*BAR, 170), (4.9*BAR, 96), (5.5*BAR, 88), (5.9*BAR, 190)])+3*math.sin(t*.11), 14; flip = 1
    for a, b, x0, x1, fl in LEAPS:
        if a <= t < b: u = (t-a)/(b-a); gx = x0+(x1-x0)*u; gy = 186-190*(4*u*(1-u))**.85; ang = min(1, u*1.02); gf = int(28*ang)+(29 if .2 < u < .75 else 0); flip = fl
        for at, w in ((a+6, .06), (b-8, .95)):
            if t == int(at): sp = 1; sx = x0+(x1-x0)*w+72
    for a, b, h in HOPS:
        if t == b and not sp: sp = 2; sx = rx+32
    story += be(round(rx), round(lift))+bytes([rf, scene(dusk, fade, .75*beat)])+be(round(gx), round(gy))+bytes([gf, flip, sp, 0])+be(round(sx), 0)
assert len(story) == 18*N and len(packed) < 256; put('STORY', story); put('SETS', b''.join(packed)); put('SONG', b''.join(song.stream(fr))); H['FRAMES'] = N; H['SETSIZE'] = len(packed[0]); H['SETPAL'] = len(packed[0])-128
open('build/data.bin', 'wb').write(blob); open('build/data.h', 'w').write(''.join(f'#define {k} 0x{v:x}\n' for k, v in H.items())); print(N, 'frames', len(packed), 'skies', len(blob)//1024, 'KB')
