"""What every scene uses: colours, tiles, figures, the cartridge's data and its records."""
import math, numpy as np
from PIL import Image
BASE = 0x410000; blob = bytearray(); H = {}
w16 = lambda *v: b''.join((int(q) & 0xffff).to_bytes(2, 'little') for q in v); l24 = lambda q: int(q).to_bytes(3, 'little')
holes = []; same = {}
def put(name, b):      # the chip that copies cannot cross a bank of 64 KB: what is left at a bank's end is used by the small ones
    b = bytes(b); n = max(1, len(b)); assert n <= 65536, (name, n)
    if b in same: at = same[b]
    else:
        for i, (x, y) in enumerate(holes):
            if y-x >= n: holes[i] = (x+n, y); blob[x:x+len(b)] = b; at = x; break
        else:
            if len(blob)//65536 != (len(blob)+n-1)//65536: e = -len(blob) % 65536; holes.append((len(blob), len(blob)+e)); blob.extend(bytes(e))
            at = len(blob); blob.extend(b)
        at = same[b] = BASE+at
    if name: H[name] = at
    return at
def rgb15(c): c = np.clip(np.round(np.asarray(c, float)/255*31), 0, 31).astype(int); return int(c[0]) | int(c[1]) << 5 | int(c[2]) << 10
def cg(cols, n=None): b = w16(*(rgb15(c) for c in cols)); return b+bytes(max(0, 2*n-len(b))) if n else b
def kmeans(px, n, keep=(), it=14, seed=1):
    px = np.asarray(px, float).reshape(-1, 3)
    if len(px) > 40000: px = px[np.random.default_rng(seed).choice(len(px), 40000, False)]
    q = np.round(px/255*31); u, k = np.unique(q, axis=0, return_counts=True); u = u*255/31; w = k**.65; cen = [np.array(c, float) for c in keep] or [u[k.argmax()]]
    d = np.min([((u-c)**2).sum(1) for c in cen], 0)
    while len(cen) < n: c = u[(d*w).argmax()]; cen.append(c); d = np.minimum(d, ((u-c)**2).sum(1))
    cen = np.array(cen)
    for _ in range(it):
        a = ((u[:, None]-cen[None])**2).sum(-1).argmin(1)
        for i in range(len(keep), n):
            if (a == i).any(): cen[i] = np.average(u[a == i], axis=0, weights=w[a == i])
    return cen
B8 = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]])/64-.5+1/128
def fit(rgb, pal, dither=0.):
    rgb = np.asarray(rgb, float)
    if dither: h, w = rgb.shape[:2]; rgb = rgb+np.tile(B8, (h//8+1, w//8+1))[:h, :w, None]*dither
    out = np.empty(rgb.shape[:2], int)
    for i in range(0, len(rgb), 64): out[i:i+64] = ((rgb[i:i+64, :, None]-pal)**2*(1, 1.5, .7)).sum(-1).argmin(-1)
    return out
def tile(t, planes=4):
    t = np.asarray(t, int); o = bytearray()
    for p in range(0, planes, 2):
        for r in t:
            for q in (p, p+1): o.append(sum(int(v >> q & 1) << 7-i for i, v in enumerate(r)))
    return bytes(o)
def tiles(im, planes=4, flips=True, first=0, pal=0, prio=0):      # a picture into cells said once, and its map
    at = {}; T = []; m = np.zeros((im.shape[0]//8, im.shape[1]//8), int)
    if first == 0: at[bytes(64)] = 0; T.append(np.zeros((8, 8), int))
    for y in range(m.shape[0]):
        for x in range(m.shape[1]):
            t = im[y*8:y*8+8, x*8:x*8+8].astype('uint8'); q = None
            for f, u in ((0, t), (0x4000, t[:, ::-1]), (0x8000, t[::-1]), (0xc000, t[::-1, ::-1])) if flips else ((0, t),):
                if u.tobytes() in at: q = at[u.tobytes()] | f; break
            if q is None: q = at[t.tobytes()] = first+len(T); T.append(t)
            m[y, x] = q | pal << 10 | prio << 13
    return T, m
class Figures:
    """Pictures cut into squares of 32 and 16 in the figures' own memory, 128 dots wide; and their colours."""
    def __init__(s, rows=32): s.sheet = np.zeros((rows*8, 128), int); s.used = np.zeros((rows, 16), bool); s.pals = []; s.pic = {}
    def palette(s, ims, keep=((20, 8, 30),)): px = np.concatenate([np.asarray(i)[..., :3][np.asarray(i)[..., 3] > 128] for i in ims]); s.pals.append(kmeans(px, 15, keep)); return len(s.pals)-1
    def add(s, name, im, pal):
        a = np.asarray(im.convert('RGBA')); h, w = a.shape[:2]; H2, W2 = -(-h//16)*16, -(-w//16)*16; v = np.zeros((H2, W2), int); v[:h, :w] = np.where(a[..., 3] > 128, fit(a[..., :3], s.pals[pal])+1, 0); parts = []; done = np.zeros((H2//16, W2//16), bool)
        for y in range(0, H2, 16):
            for x in range(0, W2, 16):
                if done[y//16, x//16] or not v[y:y+16, x:x+16].any(): continue
                big = y+32 <= H2 and x+32 <= W2 and not done[y//16:y//16+2, x//16:x//16+2].any() and sum(v[y+j:y+j+16, x+i:x+i+16].any() for j in (0, 16) for i in (0, 16)) > 2; n = 32 if big else 16
                done[y//16:(y+n)//16, x//16:(x+n)//16] = True; t = s.room(n//8); s.sheet[t[0]*8:t[0]*8+n, t[1]*8:t[1]*8+n] = v[y:y+n, x:x+n]; parts.append((x, y, t[0]*16+t[1], big))
        s.pic[name] = (parts, W2, H2, pal); return s
    def room(s, n):
        for y in range(0, s.used.shape[0]-n+1, 2):
            for x in range(0, 16-n+1, 2):
                if not s.used[y:y+n, x:x+n].any() and (y//16 == (y+n-1)//16): s.used[y:y+n, x:x+n] = True; return y, x
        raise Exception('no room for the figures')
    def data(s): return b''.join(tile(s.sheet[y*8:y*8+8, x*8:x*8+8]) for y in range(s.used.shape[0]) for x in range(16))
    def colours(s): return b''.join(cg([(0, 0, 0), *p]) for p in s.pals)
    def at(s, name, x, y, flip=0, prio=2):      # x, y: the middle
        parts, w, h, pal = s.pic[name]; o = []
        for px, py, t, big in parts:
            n = 32 if big else 16; X = round(x-w/2+(w-px-n if flip else px)); Y = round(y-h/2+py)
            if -n < X < 256 and -n < Y < 224: o.append((X, Y, t, prio << 4 | pal << 1 | (0x40 if flip else 0), big))
        return o
class Shows:
    """The figures of every picture, as the chip wants them; the same ones are kept once."""
    def __init__(s): s.at = {}; s.dir = []
    def add(s, o):
        line = np.zeros((224, 2), int); keep = []      # 32 figures and 34 cells a line, or the chip drops the nearest
        for q in o:
            n = 32 if q[4] else 16; a, b = max(0, q[1]), min(224, q[1]+n)
            if a < b and (line[a:b, 0] < 32).all() and (line[a:b, 1]+n//8 <= 34).all() and len(keep) < 128: line[a:b] += (1, n//8); keep.append(q)
        o = keep or [(0, 224, 0, 0, False)]; lo = b''.join(bytes([x & 255, y & 255, t & 255, a | t >> 8]) for x, y, t, a, b in o); hi = bytearray(32)
        for i, (x, y, t, a, b) in enumerate(o): hi[i//4] |= ((x >> 8 & 1) | (2 if b else 0)) << i % 4*2
        k = lo+bytes(hi[:(len(o)+3)//4])
        if k not in s.at: s.at[k] = len(s.dir); s.dir.append(l24(put(None, k))+bytes([len(o)]))
        return s.at[k]
class Loads:
    """What is copied to video memory while the television is dark, picture by picture."""
    def __init__(s): s.dir = [bytes(8)]
    def add(s, *jobs):      # (address, video memory, bytes)
        for i, (a, v, n) in enumerate(jobs): s.dir.append(l24(a)+w16(v, n)+bytes([i+1 < len(jobs)]))
        return len(s.dir)-len(jobs)
ease = lambda t: t*t*(3-2*t)
def seg(t, p, soft=True):
    for (a, u), (c, v) in zip(p, p[1:]):
        if t <= c: q = max(0, (t-a)/(c-a)); return u+(v-u)*(ease(q) if soft else q)
    return p[-1][1]
class Script:
    """What a scene puts in place before it begins."""
    def __init__(s): s.b = b''
    def vram(s, at, data, name=None): s.b += b'\x01'+l24(put(name, data))+w16(at, len(data)); return s
    def colours(s, first, data): s.b += b'\x02'+l24(put(None, data))+bytes([first])+w16(len(data)); return s
    def regs(s, **k): s.b += b''.join(b'\x03'+w16(int(r[1:], 16))+bytes([v]) for r, v in k.items()); return s
    def ram(s, at, data): s.b += b'\x04'+l24(put(None, data))+l24(at)+w16(len(data)); return s
    def done(s): return s.b+b'\0'
def frame(bright, mosaic, show, load, *params): return bytes([bright, mosaic])+w16(show, load)+b''.join(params)
