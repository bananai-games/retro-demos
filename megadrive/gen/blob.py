"""What every scene's converter uses: pictures, tiles, colours, the cartridge's data."""
import math, numpy as np
from PIL import Image
pic = lambda n: np.asarray(Image.open(f'assets/{n}.png')); be = lambda *v: b''.join((int(q) & 0xffff).to_bytes(2, 'big') for q in v)
def colours(n): p = Image.open(f'assets/{n}.png').getpalette()[:48]; p += [0]*(48-len(p)); return [tuple(round(v/255*7) for v in p[i*3:i*3+3]) for i in range(16)]
word = lambda q: int(q[2]) << 9 | int(q[1]) << 5 | int(q[0]) << 1
def lit(q, tint=1., fade=1., white=0.): return word(np.clip(np.round(np.array(q, float)*tint*fade*(1-white)+7*white), 0, 7))
def tile(t): return bytes(int(r[i]) << 4 | int(r[i+1]) for r in t for i in range(0, 8, 2))
blob = bytearray(); H = {}
def put(name, b, whole=False):      # whole: the chip that copies it cannot cross 128 KB
    b = bytes(b); blob.extend(bytes(-len(blob) % 2))
    if whole and len(blob)//131072 != (len(blob)+len(b)-1)//131072: blob.extend(bytes(-len(blob) % 131072))
    at = len(blob)+0x20000; blob.extend(b)
    if name: H[name] = at
    return at
def plane(im, first, line=0, high=0):
    at = {bytes(32): 0}; tiles = []; m = []
    for y in range(0, im.shape[0], 8):
        for x in range(0, im.shape[1], 8):
            t = im[y:y+8, x:x+8]; k = tile(t); q = None
            for flip, w in ((0, t), (0x800, t[:, ::-1]), (0x1000, t[::-1]), (0x1800, t[::-1, ::-1])):
                if tile(w) in at: q = at[tile(w)] | flip; break
            if q is None: q = at[k] = first+len(tiles); tiles.append(k)
            m.append(q | line << 13 | high << 15 if q & 0x7ff else 0)
    return tiles, m
def picture(name, im, first, line=0, high=0): t, m = plane(im, first, line, high); put(name+'_T', b''.join(t)); H[name+'_N'] = 32*len(t); H[name+'_AT'] = 32*first; put(name+'_M', be(*m)); print(name, len(t), 'tiles'); return first+len(t)
def grad(st, y): i = max(k for k in range(len(st)) if st[k][0] <= y); a, b = st[i], st[min(i+1, len(st)-1)]; u = 0 if a[0] == b[0] else (y-a[0])/(b[0]-a[0]); return np.array(a[1])*(1-u)+np.array(b[1])*u
ease = lambda t: t*t*(3-2*t)
def seg(t, p, soft=True):
    for (a, u), (c, v) in zip(p, p[1:]):
        if t <= c: q = max(0, (t-a)/(c-a)); return u+(v-u)*(ease(q) if soft else q)
    return p[-1][1]
class Sets:      # the same colours are kept once
    def __init__(s): s.at = {}; s.all = []
    def add(s, b):
        if b not in s.at: s.at[b] = len(s.all); s.all.append(b)
        return s.at[b]
    def put(s, name): put(name, b''.join(s.all), True); print(name, len(s.all), 'of', len(s.all[0]))
