"""Pictures into tiles of 16x16 dots and palettes of fifteen colours. Every tile may use a
palette of its own choice: pictures of a kind share a set, and each tile takes what serves it best."""
import numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
P = 'assets/pictures/'
# set: how many palettes, which pictures
SETS = dict(giant=(44, ['giant-shut', 'giant-open', 'giant-gape', 'far-shut', 'far-open']), tower=(44, [f'tower-{n}-{p}' for n in ('block', 'jelly', 'sign') for p in ('top', 'body')]), city=(12, ['city']), axo=(30, ['flee0', 'flee1', 'run0', 'run1', 'dive0', 'dive1', 'ride0', 'ride1']), jaw=(14, ['jaw-up', 'jaw-low']), letter=(14, ['letter-'+c for c in 'AXONE']), bubble=(2, ['bubble', 'bubble-big']))
word = lambda c: (lambda r, g, b: (r & 1) << 14 | (g & 1) << 13 | (b & 1) << 12 | r >> 1 << 8 | g >> 1 << 4 | b >> 1)(*[int(np.clip(round(v/255*31), 0, 31)) for v in c])
W = np.array((1., 1.25, .8))
def kmeans(px, k, w, rounds=8):
    c = [px[w.argmax()]]; d = ((px-c[0])**2).sum(1)
    for _ in range(k-1): i = (d*w**.5).argmax(); c.append(px[i]); d = np.minimum(d, ((px-c[-1])**2).sum(1))
    c = np.array(c)
    for _ in range(rounds):
        a = ((px[:, None]-c[None])**2).sum(-1).argmin(1); n = np.bincount(a, w, k); c = np.where(n[:, None] > 0, np.stack([np.bincount(a, w*px[:, j], k) for j in range(3)], 1)/np.maximum(n, 1e-9)[:, None], c)
    return c
def fit(px, count, k=15): u, i = np.unique(px, axis=0, return_inverse=True); return kmeans(u, k, np.bincount(i.ravel(), count).astype(float))
def solve(T, A, n):      # T tiles x 256 x 3 (weighted), A which dots are there
    m = np.array([t[a].mean(0) if a.any() else (0, 0, 0) for t, a in zip(T, A)]); s = np.array([t[a].std(0) if a.any() else (0, 0, 0) for t, a in zip(T, A)]); f = np.hstack([m, s*1.5]); own = np.zeros(len(T), int); live = np.where(A.any(1))[0]; n = min(n, len(live)); q = [live[0]]; d = ((f[live]-f[q[0]])**2).sum(1)
    for _ in range(n-1): i = d.argmax(); q.append(live[i]); d = np.minimum(d, ((f[live]-f[live[i]])**2).sum(1))
    own[live] = ((f[live][:, None]-f[q][None])**2).sum(-1).argmin(1); pal = np.zeros((n, 15, 3))
    for turn in range(5):
        for p in range(n):
            I = [i for i in live if own[i] == p]
            if I: px = np.concatenate([T[i][A[i]] for i in I]); px = px[::max(1, len(px)//5000)]; pal[p] = fit(np.round(px), np.ones(len(px)))
        err = np.zeros((len(T), n))
        k = 1 if turn == 4 else 5; t = T[:, ::k].astype('f4'); al = A[:, ::k]
        for p in range(n): c = pal[p].astype('f4'); e = ((t**2).sum(-1)[..., None]-2*t@c.T+(c**2).sum(-1)).min(-1); err[:, p] = np.maximum(0, (e*al).sum(1))
        own[live] = err[live].argmin(1)
    return own, pal, np.sqrt(err[live, own[live]].sum()/A.sum())
def planes(t):      # 256 numbers into the 128 bytes the video chip reads
    t = t.reshape(16, 16); o = bytearray()
    for half in (t[:, 8:], t[:, :8]):
        for r in half: b = [sum(int(v >> p & 1) << x for x, v in enumerate(r)) for p in range(4)]; o += bytes((b[0], b[2], b[1], b[3]))
    return bytes(o)
def one(name):
    n, L = SETS[name]; T = []; A = []; size = []
    for f in L:
        a = np.asarray(Image.open(P+f+'.png').convert('RGBA')).astype(float); h, w = a.shape[0]//16, a.shape[1]//16; size.append((w, h))
        for x in range(w):
            for y in range(h): c = a[y*16:y*16+16, x*16:x*16+16].reshape(256, 4); T.append(c[:, :3]*W); A.append(c[:, 3] > 128)
    T = np.array(T); A = np.array(A); return T, A, size, *solve(T, A, n)
def make(first=16):
    """-> tiles, palettes {number: 16 words}, pictures {name: (columns, rows, [(tile, palette)] down each column)}, first palette of each set"""
    tiles = {bytes(128): 0}; pals = {}; pics = {}; at = {}; pn = first
    def add(t): b = planes(t); return tiles.setdefault(b, len(tiles))
    with ProcessPoolExecutor(7) as pool: done = list(pool.map(one, SETS))
    for name, (T, A, size, own, pal, e) in zip(SETS, done):
        n, L = SETS[name]; at[name] = pn, len(pal)
        for p, c in enumerate(pal): pals[pn+p] = [0]+[word(v/W) for v in c]
        i = 0
        for f, (w, h) in zip(L, size):
            m = []
            for _ in range(w*h): v = ((T[i][:, None]-pal[own[i]][None])**2).sum(-1).argmin(-1)+1; v[~A[i]] = 0; k = add(v); m.append((k, pn+own[i] if k else 0)); i += 1
            pics[f] = w, h, m
        print(f'{name}: {len(pal)} palettes, {len(T)} tiles, error {e:.1f}'); pn += len(pal)
    # the street: its numbers are phases, a palette for each row
    a = np.asarray(Image.open(P+'floor.png')).astype(int); w, h = a.shape[1]//16, a.shape[0]//16; at['floor'] = pn, h; pics['floor'] = w, h, [(add(a[y*16:y*16+16, x*16:x*16+16].ravel()), pn+y) for x in range(w) for y in range(h)]
    return [t for t in tiles], pals, pics, at, pn+h
def fix():
    """The letters of the flat layer, 8x8: each of ours is two by two."""
    im = np.asarray(Image.open(P+'text.png')).astype(int); names = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.-,\':!/'; T = [np.zeros((8, 8), int)]; where = {' ': (0, 0, 0, 0)}
    for i, c in enumerate(names):
        g = im[i//16*16:i//16*16+16, i % 16*16:i % 16*16+16].copy(); q = np.pad(g, 1) > 0; near = np.zeros((16, 16), bool)
        for dx in (0, 1, 2):
            for dy in (0, 1, 2): near |= q[dy:dy+16, dx:dx+16]
        g[near & (g == 0)] = 7; w = []      # a dark edge, to be read over anything
       
        for x in (0, 8):
            for y in (0, 8): w.append(len(T)); T.append(g[y:y+8, x:x+8])
        where[c] = tuple(w)
    o = b''
    for t in T:
        for pair in (4, 6, 0, 2):
            for r in t: o += bytes((int(r[pair]) & 15 | (int(r[pair+1]) & 15) << 4,))
    return o, where
def kept():      # the search for palettes takes a minute: once is enough while the pictures are the same
    import glob, hashlib, os, pickle
    key = hashlib.md5(b''.join(open(f, 'rb').read() for f in sorted(glob.glob(P+'*.png'))+['gen/tiles.py'])).hexdigest(); f = 'build/tiles.bin'
    if os.path.exists(f):
        k, v = pickle.load(open(f, 'rb'))
        if k == key: return v
    os.makedirs('build', exist_ok=True); v = make(); pickle.dump((key, v), open(f, 'wb')); return v
