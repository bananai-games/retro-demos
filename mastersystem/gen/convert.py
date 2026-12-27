"""assets/ -> build/data.bin (the banks after the code) and src/data.h, src/tables.c."""
import numpy as np, sys
from PIL import Image
sys.path.insert(0, 'gen'); import song
TURNS = 75
H, T = [], []; banks = []; FIRST = 2
def alloc(blob, align=1, only=None):
    assert len(blob) <= 16384, len(blob)
    for i, b in enumerate(banks):
        o = -(-len(b)//align)*align
        if (only is None and o+len(blob) <= 16384) or only == i: break
    else:
        banks.append(bytearray()); i = len(banks)-1; o = 0
    b = banks[i]; b += bytes(o-len(b))+blob; assert len(b) <= 16384, ('bank', i, len(b)); return i, o

def put(name, blob, align=1, only=None):
    i, o = alloc(bytes((np.asarray(blob).astype(np.int64).ravel() & 255).astype('uint8') if not isinstance(blob, (bytes, bytearray)) else blob), align, only); H.append(f'#define {name}_B {i+FIRST}\n#define {name} ((const u8 *)0x{0x8000+o:04X})'); return i
def tab(name, v, kind='u8'): v = [int(i) for i in np.asarray(v).ravel()]; T.append(f'const {kind} {name}[{len(v)}] = {{{",".join(map(str, v))}}};'); H.append(f'extern const {kind} {name}[{len(v)}];')
def pic(n): im = Image.open(f'assets/{n}.png'); return np.array(im), pal(im)
def pal(im): p = im.getpalette(); p = (p+[0]*48)[:48]; return [p[i*3]//85 | p[i*3+1]//85 << 2 | p[i*3+2]//85 << 4 for i in range(16)]
def planar(t): return bytes(int(sum(((int(r[x]) >> p) & 1) << (7-x) for x in range(8))) for r in t for p in range(4))
def tiles(a, base=0, flips=True):
    """Unique tiles, and the names of the picture: flips are used."""
    h, w = a.shape; seen, out, names = {}, [], []
    for y in range(0, h, 8):
        for x in range(0, w, 8):
            t = a[y:y+8, x:x+8].astype('uint8')
            for f, v in ((0, t), (2, t[:, ::-1]), (4, t[::-1]), (6, t[::-1, ::-1])):
                k = v.tobytes()
                if k in seen: break
                if not flips: f = 9; break
            else: f = 9
            if f == 9: k = t.tobytes(); seen[k] = len(out); out.append(planar(t)); f = 0
            i = seen[k]+base; names += [i & 255, i >> 8 | f]
    return b''.join(out), names, len(out)
def screen(name, a, group=None, limit=256, base=0):
    t, n, c = tiles(a, base); assert c <= limit, (name, c); print(name, c, 'tiles'); put(name+'_T', t); H.append(f'#define {name}_N {c}'); put(name+'_M', n)
def meta(a, x0, y0, w, h, store):
    """A figure as sprites of 8x16: how many, then dy, dx, tile; empty ones are left out."""
    l = []
    for y in range(0, h, 16):
        for x in range(0, w, 8):
            t = a[y0+y:y0+y+16, x0+x:x0+x+8]
            if t.any():
                k = t.astype('uint8').tobytes()
                if k not in store: store[k] = (len(store)*2, planar(t[:8])+planar(t[8:]))
                l += [y, x, store[k][0]]
    return [len(l)//3]+l
# --- the pictures
sc, p = pic('sunset'); tab('pal_sunset', p); screen('SUNSET', sc)
st = {}; su, p = pic('surfer'); fa, _ = pic('far'); tab('pal_spr', p)
for i in (0, 1): tab(f'surf{i}', meta(su, i*48, 0, 48, 48, st))
for i, (x, w) in enumerate(((0, 24), (24, 24), (48, 16), (64, 16))): tab(f'far{i}', meta(fa, x, 0, w, 16, st))
put('SURF_T', b''.join(v[1] for v in st.values())); H.append(f'#define SURF_N {len(st)*2}'); print('surfer sprites', len(st)*2)
lo, p = pic('logo'); tab('pal_logo', p); screen('LOGO', lo, limit=200)
bf, p = pic('bigfont'); tab('pal_big', p); t = []
for i in range(43):
    g = bf[i//16*16:i//16*16+16, i % 16*16:i % 16*16+16]; t += [planar(g[y:y+8, x:x+8]) for x in (0, 8) for y in (0, 8)]
put('BIG_T', b''.join(t)); f, _ = pic('font')
def font_as(v, back): return b''.join(planar(np.where(f[i//16*8:i//16*8+8, i % 16*8:i % 16*8+8] > 0, v, back)) for i in range(44))
put('FONT_T', font_as(15, 0))
from importlib.util import spec_from_file_location
ORDER = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.-,':!/ "
ro, p = pic('road'); tab('pal_road', p); screen('ROAD', ro)
st = {}; ca, p = pic('car'); rs, _ = pic('roadside'); tab('pal_car', p)
for i in range(3): tab(f'car{i}', meta(ca, i*48, 0, 48, 48, st))
sz = []
for k in (0, 1):
    for i, (w, h, x) in enumerate(((24, 64, 0), (16, 48, 24), (16, 32, 40), (8, 16, 56))): tab(f'side{k}{i}', meta(rs, k*64+x, 64-h, w, h, st))
T.append('const u8 *const side[8] = {side00,side01,side02,side03,side10,side11,side12,side13};'); H.append('extern const u8 *const side[8];')
assert len(st)*2 <= 192, len(st)*2; put('CAR_T', b''.join(v[1] for v in st.values())); H.append(f'#define CAR_N {len(st)*2}'); print('road sprites', len(st)*2)
q, p = pic('plasma'); q = np.hstack([q, q[:, ::-1]]); q = np.vstack([q, q[::-1]]); screen('PLASMA', q); ramp = p[1:16]
rgb = np.array([[c & 3, c >> 2 & 3, c >> 4] for c in ramp], float); wheel = []
for i in range(60): a, f_ = i//4, i % 4/4; c = rgb[a]*(1-f_)+rgb[(a+1) % 15]*f_; c = np.floor(c+.5).astype(int); wheel.append(c[0] | c[1] << 2 | c[2] << 4)
tab('wheel', [wheel[(ph+4*i) % 60] for ph in range(4) for i in range(30)])
sg_, _ = pic('stage'); screen('STAGE', sg_, limit=128, base=256)
bu, p = pic('bubbles'); tab('pal_bub', p); put('BUB_T', b''.join(planar(bu[:, x:x+8]) for x in range(0, 144, 8)))
# --- the turning picture: 32x32 repeated to 256x128, two whole banks
tu, p = pic('turning'); tab('pal_zoom', p); big = np.tile(tu, (4, 8))*0x55
for k in (0, 1): banks.append(bytearray(big[k*64:k*64+64].astype('uint8').tobytes())); H.append(f'#define ZOOM{k}_B {len(banks)-1+FIRST}') if k else H.append(f'#define ZOOM0_B {len(banks)-1+FIRST}')
put('CHUNK_T', b''.join(planar(np.kron([[i >> 6, i >> 4 & 3], [i >> 2 & 3, i & 3]], np.ones((4, 4), int))) for i in range(256)))
# --- what the scenes read while they run, a bank each
def sms(r): r = np.clip(r, 0, 3).astype(int); return r[..., 0] | r[..., 1] << 2 | r[..., 2] << 4
def grad(stops, n):
    """Colours down n lines between (place, r, g, b), shaken line by line."""
    s = np.array(stops, float); y = np.arange(n)/(n-1); c = np.stack([np.interp(y, s[:, 0], s[:, i]) for i in (1, 2, 3)], 1)
    return sms(np.floor(c+np.array([.125, .625, .375, .875])[np.arange(n) % 4][:, None]))
SKY = [((0, 0, 1, 2.6), (.5, .6, 1.8, 3), (.8, 2, 2.4, 3), (1, 3, 3, 2)), ((0, .3, .5, 2), (.4, 1.6, 1, 2.2), (.75, 3, 1.8, 1), (1, 3, 2.8, .8)), ((0, .2, 0, 1.2), (.4, 1.4, .2, 1.8), (.75, 2.8, .7, 1), (1, 3, 2, 0)), ((0, 0, 0, .5), (.4, .5, 0, 1.2), (.75, 1.6, 0, 1.4), (1, 2.8, .8, .8))]
SEA = [((0, 1, 2.6, 3), (.4, 0, 1.6, 2.4), (1, 0, .6, 1.6)), ((0, 2.4, 1.6, 1.6), (.4, .8, 1, 2), (1, 0, .4, 1.4)), ((0, 2, .7, 1.4), (.4, .7, .4, 1.6), (1, 0, .1, 1.1)), ((0, 1.2, .2, 1.3), (.4, .2, .1, 1), (1, 0, 0, .7))]
SUN = [((0, 3, 3, 1), (.5, 3, 3, 0), (1, 3, 2.6, 0)), ((0, 3, 3, 0), (.5, 3, 2, 0), (1, 3, 1.2, .4)), ((0, 3, 2.4, 0), (.5, 3, 1, .4), (1, 3, .2, 1.4)), ((0, 3, 1.4, .2), (.5, 3, .2, 1), (1, 2, 0, 2))]
def mix(a, k): i = min(int(k), len(a)-2); u = k-i; return np.array(a[i])*(1-u)+np.array(a[i+1])*u
sky = []
for m in range(20):
    k = m/19*3; c0 = np.concatenate([grad(mix(SKY, k), 104), grad(mix(SEA, k), 88)]); c1 = np.concatenate([np.full(62, 0), grad(mix(SUN, k), 42), grad(mix(SUN, k), 88)]); sky.append(np.stack([c0, c1], 1))
b = put('SKIES', np.array(sky), 1, 'new'); H.append('#define SKY_N 20')
yy = np.arange(48); wob = [np.round((1+yy*.13)*np.sin(yy*.55/(1+yy*.02)-t/32*2*np.pi)) for t in range(32)]; put('WOB', np.array(wob), 1, b)
s = np.arange(256); tab('sine', np.round(127*np.sin(s*2*np.pi/256)), 'signed char')
lw = [np.round(a*np.sin((np.arange(64)*1.2+t*2)*2*np.pi/64)+a*.4*np.sin((np.arange(64)*2+t*4)*2*np.pi/64)) for a in (0, 3, 7, 14) for t in range(32)]; b2 = put('LWAVE', np.array(lw), 256, 'new')
BARS = [('300', '311', '322', '333'), ('310', '320', '330', '333'), ('030', '131', '232', '333'), ('013', '023', '133', '333'), ('203', '303', '313', '333')]
sg = lambda c: int(c[0]) | int(c[1]) << 2 | int(c[2]) << 4
dim = lambda c: ''.join(str(max(0, int(x)-1)) for x in c); d2 = lambda c: ''.join(str(max(0, int(x)-2)) for x in c)
put('BARS', [[sg(x) for x in (d2(c[0]), dim(c[0]), c[0], c[0], c[1], c[2], c[3], c[3], c[2], c[1], c[0], c[0], dim(c[0]), d2(c[0]))] for c in BARS], 1, b2)
put('RAINBOW', [wheel[(i*2) % 60] for i in range(120)], 1, b2)
k = np.arange(128); curve = [np.round((c-32)/32*84*(1-np.minimum(k, 112)/112)**2.1) for c in range(64)]; b3 = put('CURVE', np.array(curve), 256, 'new')
put('DEPTH', np.floor(2200/(k+4)), 1, b3); d = np.arange(256); put('LINE_OF', np.clip(np.round(2200/np.maximum(d, 1)-4), 0, 255), 1, b3)
put('NIGHT', grad([(0, 0, 0, .4), (.45, .2, 0, 1.3), (.8, 1.6, 0, 1.8), (.93, 3, .6, 1.6), (1, 3, 1.8, 1.2)], 97), 1, b3)
i = np.arange(768); b4 = put('W1', np.round(22*np.sin(i*2*np.pi/256)+9*np.sin(i*6*np.pi/256)), 256, 'new'); put('W2', np.round(14*np.sin(i*4*np.pi/256)+6*np.sin(i*10*np.pi/256)), 256, b4)
squares = ([round((v if v < 128 else v-256)**2/4*2/64/2) if 0 else int(np.floor(((v if v < 128 else v-256)**2)/128+.5)) for v in range(256)]); bs = put('SQ', squares, 256)
# shapes made of 36 bubbles
def shape(p): p = np.array(p, float); p -= p.mean(0); p *= 38/np.abs(np.linalg.norm(p, axis=1)).max(); return np.round(p)
n = 36; g = np.pi*(3-5**.5); ball = [(np.cos(g*i)*np.sqrt(1-(1-2*(i+.5)/n)**2), 1-2*(i+.5)/n, np.sin(g*i)*np.sqrt(1-(1-2*(i+.5)/n)**2)) for i in range(n)]
E = [(a, b_, s_, x) for x in range(3) for a in (-1, 1) for b_ in (-1, 1) for s_ in (-1/3, 1/3)]; cube = [(a, b_, c) for a in (-1, 1) for b_ in (-1, 1) for c in (-1, 1)]+[np.roll((s_, a, b_), x) for a, b_, s_, x in E]; cube += [(0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)]
t = np.arange(n)/n*2*np.pi; heart = [(16*np.sin(a)**3, -(13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a)), (i % 2)*8-4) for i, a in enumerate(t)]
ring = [(np.cos(a)*(1+.38*np.cos(a*9)), np.sin(a)*(1+.38*np.cos(a*9)), .38*np.sin(a*9)) for a in t]
tab('shapes', np.array([shape(x).T for x in (ball, heart, cube, ring)]), 'signed char')
wv = [sg(c) for c in '001 001 002 002 012 012 013 013 023 023 013 013 012 012 002 002 102 102 103 103 203 203 202 202 201 201 101 101 102 102 002 002'.split()]; put('WAVES', wv*3)
# --- the song
bars, where, pool, psg, fm = song.pack(); assert True
pb = bytearray(); at = {}; order = sorted(set(where)); ends = {}
def size(o): a = pool[o]; return 2+a+pool[o+1+a]*2
for o in order:
    if len(pb)//16384 != (len(pb)+size(o)-1)//16384: pb += bytes(-len(pb) % 16384)
    at[o] = len(pb); pb += pool[o:o+size(o)]
start = len(banks)
for i in range(0, len(pb), 16384): banks.append(bytearray(pb[i:i+16384]))
w = b''.join(int(at[o]).to_bytes(2, 'little') for o in where); H.append(f'#define SONG_B {start+FIRST}\n#define SONG_FRAMES {len(where)}')
H.append(f'#define WHERE_B {len(banks)+FIRST}')
for i in range(0, len(w), 16384): banks.append(bytearray(w[i:i+16384]))
# --- the axolotl all the way round: frames one after the other, across the banks, 32 bytes at a time
im = Image.open('assets/turn.png'); a = np.array(im); tab('pal_turn', pal(im)); st_ = bytearray(); where_, cnt = [], []
for i in range(TURNS):
    g = a[i//8*128:i//8*128+128, i % 8*128:i % 8*128+128]; t, nm, c = tiles(g); assert c <= 128, c
    nm = [v | (0x10 if (j % 2 and j < 512*9//16) else 0) for j, v in enumerate(nm)]                # the upper part stands before the bubbles
    where_.append(len(st_)//32); cnt.append(c); st_ += bytes(nm)+t
H.append(f'#define TURNS {TURNS}'); tab('turn_at', where_, 'u16'); tab('turn_n', cnt); H.append(f'#define TURN_B {len(banks)+FIRST}'); print('turn', len(st_), 'bytes, tiles', min(cnt), max(cnt))
for i in range(0, len(st_), 16384): banks.append(bytearray(st_[i:i+16384]))
out = b''.join(bytes(b)+b'\xff'*(16384-len(b)) for b in banks); open('build/data.bin', 'wb').write(out)
open('src/data.h', 'w', newline='\n').write('/* Made by gen/convert.py. */\n'+'\n'.join(H)+'\n'); open('src/tables.c', 'w', newline='\n').write('/* Made by gen/convert.py. */\n#include "engine.h"\n'+'\n'.join(T)+'\n')
print(len(banks)+FIRST, 'banks', [len(b) for b in banks])
