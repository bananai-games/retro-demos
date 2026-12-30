"""Solids, pictures and rows as the GameCube's src/main.c reads them: the high byte first, triangles in long strips already written
as orders for the GX, pictures in tiles. The solids themselves are made as for the Dreamcast and the PS2."""
import sys, struct, numpy as np; sys.path[:0] = ['../playstation2/gen', '../dreamcast/gen']
from kit import *
GLASS, WET = 4096, 8192; I8, IA8, RGB565, RGB5A3, RGBA8 = 1, 3, 4, 5, 6; CLAMPED = 256
SOFT_, LAST, CASTS, UNSEEN, MIRRORED, GOLD, DRY, DOUBLED, FLOOR = 2, 4, 8, 16, 32, 64, 128, 256, 512; FROST, FLOWS = 16384, 32768
def tiled(a, w, h):
    """a: points of any size, in tiles w by h, one after the other."""
    H, W = a.shape[:2]; a = np.pad(a, ((0, -H % h), (0, -W % w))+((0, 0),)*(a.ndim-2), mode='edge'); H, W = a.shape[:2]; return a.reshape(H//h, h, W//w, w, *a.shape[2:]).swapaxes(1, 2).reshape(-1, w*h, *a.shape[2:])
def encoded(a, fmt):
    a = np.asarray(a, float); h, w = a.shape[:2]; d = np.tile(DITHER, (h//4+1, w//4+1))[:h, :w]; f = lambda c, m: np.clip(np.round(c*m/255+d*.9), 0, m).astype(int); g = lambda c: np.clip(np.round(c), 0, 255).astype(int)
    if fmt == I8: return tiled(g(a[..., 0]).astype('u1'), 8, 4).tobytes()
    if fmt == IA8: return tiled((g(a[..., -1]) << 8 | g(a[..., 0])).astype('>u2'), 4, 4).tobytes()
    if fmt == RGB565: return tiled((f(a[..., 0], 31) << 11 | f(a[..., 1], 63) << 5 | f(a[..., 2], 31)).astype('>u2'), 4, 4).tobytes()
    if fmt == RGB5A3: return tiled((f(a[..., 3], 7) << 12 | f(a[..., 0], 15) << 8 | f(a[..., 1], 15) << 4 | f(a[..., 2], 15)).astype('>u2'), 4, 4).tobytes()
    q = tiled(g(a).astype('u1'), 4, 4); return np.concatenate([q[:, :, [3, 0]].reshape(-1, 32), q[:, :, [1, 2]].reshape(-1, 32)], 1).tobytes()
class Shelf:
    """Everything the demo holds, and where."""
    def __init__(s, base=0, names={}, first=0): s.b, s.pics, s.names, s.base, s.first = bytearray(96), [], dict(names), base, first
    def put(s, b, k=32): s.b.extend(bytes(-len(s.b) % k)); s.b += b; return s.base+len(s.b)-len(b)
    def picture(s, name, a, fmt=None, clamp=False):
        """a: h by w by 3 (colours) or 4 (with how much it hides); square ones have their smaller copies too."""
        if name in s.names: return s.names[name]
        a = np.asarray(a, float); h, w, n = a.shape; fmt = fmt or (RGB565 if n == 3 else IA8 if np.ptp(a[..., :3], 2).max() < 3 else RGBA8); L = [a]
        while h == w and L[-1].shape[0] > 8 and not clamp: q = L[-1]; L.append((q[::2, ::2]+q[1::2, ::2]+q[::2, 1::2]+q[1::2, 1::2])/4)
        s.names[name] = s.first+len(s.pics); s.pics.append(struct.pack('>2H3I', w, h, fmt | CLAMPED*clamp, len(L), s.put(b''.join(encoded(q, fmt) for q in L)))); return s.names[name]
def solid(D, m, pictures, pose=None, soft=None):
    """The mesh, part by part; pose: the same mesh, bent; soft: how each corner lies along an arm that bends."""
    m.shine(); pose and pose.shine(); W, o = {}, []; r = np.linalg.norm(np.array(m.v), axis=1).max()
    for f in m.f: W.setdefault(f[3]._replace(bump=None), []).append(f[:3])
    for w, F in W.items():
        have, tri = {}, []
        for f in F: tri.append(tuple(have.setdefault(tuple(np.round((*m.v[i], *m.t[i], *m.n[i], *m.c[i]), 3)), (len(have), i))[0] for i in f))
        tri = [t for t in tri if len(set(t)) == 3]; ids = [i for _, i in have.values()]; assert len(ids) < 32768; l, run = bytearray(), []
        for q in strips(tri):
            run.append(q & 0x7fff)
            if q & 0x8000: l += struct.pack('>BH', 0x98, len(run))+np.repeat(np.array(run, '>u2'), 5).tobytes(); run = []
        l += bytes(-len(l) % 32); place = lambda m: np.array([(*m.v[i], *m.n[i]) for i in ids], '>f4').tobytes(); b = b''.join(struct.pack('>4B2f', *(int(np.clip(c, 0, 255)) for c in m.c[i]), *m.t[i]) for i in ids); clamp = bool(w.kind & CLAMP)
        o.append(struct.pack('>Ii7I', w.kind, D.picture(w.pic, pictures[w.pic], clamp=clamp) if w.pic else -1, len(ids), D.put(place(m)), D.put(b), D.put(bytes(l)), len(l), D.put(place(pose)) if pose else 0, D.put(np.array([soft[i] for i in ids], '>f4').tobytes()) if soft else 0))
    return struct.pack('>f3I', r, len(o), D.put(b''.join(o)), 0)
