"""Solids, pictures and orders as the Xbox's chip reads them: pictures with their points in the order that the NV2A likes best,
solids as lists of corners already written as orders for its queue. The solids are made as for the Dreamcast and the PS2."""
import sys, struct, numpy as np; sys.path[:0] = ['../playstation2/gen', '../dreamcast/gen']
from kit import *
WET, GLASS, CHROME, BUMP = 8192, 4096, 32768, 65536; SOFT_, LAST, CASTS, UNSEEN, DOUBLED = 2, 4, 8, 16, 256
def places(w, h):
    """Where each point goes: the bits of x and y take turns, x first, for as long as both have some."""
    x, y = np.arange(w), np.arange(h); X, Y = np.zeros(w, int), np.zeros(h, int); o = 0; b = 0
    while 1 << b < max(w, h):
        if 1 << b < w: X |= (x >> b & 1) << o; o += 1
        if 1 << b < h: Y |= (y >> b & 1) << o; o += 1
        b += 1
    return Y[:, None]+X
def swizzled(a):
    a = np.clip(np.round(np.asarray(a, float)), 0, 255).astype('<u4'); h, w = a.shape[:2]; q = (a[..., 3] if a.shape[2] > 3 else 255) << 24 | a[..., 0] << 16 | a[..., 1] << 8 | a[..., 2]; o = np.empty(w*h, '<u4'); o[places(w, h)] = q; return o.tobytes()
class Shelf:
    """Everything a scene holds, or all of them together (base: bit 31), and where."""
    def __init__(s, base=0, names=(), n=0): s.b, s.pics, s.names, s.base, s.n = bytearray(2048), [], dict(names), base, n
    def put(s, b, k=16): s.b.extend(bytes(-len(s.b) % k)); s.b += b; return len(s.b)-len(b) | s.base
    def picture(s, name, a, clamp=False, cube=False):
        """a: h by w by 3 (colours) or 4 (with how much it hides); its smaller copies come with it. cube: six of them."""
        if name in s.names: return s.names[name]
        L = [a] if cube else [np.asarray(a, float)]; h, w = (a[0] if cube else L[0]).shape[:2]
        while not cube and min(L[-1].shape[:2]) > 1 and not clamp: q = L[-1]; L.append((q[::2, ::2]+q[1::2, ::2]+q[::2, 1::2]+q[1::2, 1::2])/4)
        b = b''.join(map(swizzled, a if cube else L)); lg = lambda n: n.bit_length()-1; f = 0x620 | len(L) << 16 | lg(w) << 20 | lg(h) << 24 | (4 if cube else 0) | int(clamp or cube)
        s.names[name] = s.n+len(s.pics); s.pics.append(struct.pack('<4I', w, h, f, s.put(b, 128))); return s.names[name]
def along(m):
    """Which way each corner's picture goes, and on which side its other way is: for what is carved."""
    P, U, N = np.array(m.v), np.array(m.t), np.array(m.n); T, B = np.zeros((len(P), 3)), np.zeros((len(P), 3)); F = np.array([f[:3] for f in m.f]); e, f = P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]; (u1, v1), (u2, v2) = (U[F[:, 1]]-U[F[:, 0]]).T, (U[F[:, 2]]-U[F[:, 0]]).T; D = np.sign(u1*v2-u2*v1)[:, None]
    for i in range(3): np.add.at(T, F[:, i], (e*v2[:, None]-f*v1[:, None])*D); np.add.at(B, F[:, i], (f*u1[:, None]-e*u2[:, None])*D)
    T = T-N*(T*N).sum(1)[:, None]; k = np.linalg.norm(T, axis=1); T[k < 1e-6] = (1, 0, 0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-6)[:, None]; return np.concatenate([T, np.where((np.cross(N, T)*B).sum(1) < 0, -1, 1)[:, None]], 1)
def solid(D, m, pictures, pose=None, soft=None):
    """The mesh, part by part; pose: the same mesh, bent; soft: how each corner lies along an arm that bends."""
    m.shine(); pose and pose.shine(); W, o = {}, []; r = np.linalg.norm(np.array(m.v), axis=1).max()
    for f in m.f: W.setdefault(f[3]._replace(bump=None), []).append(f[:3])
    A = along(m) if any(w.kind & BUMP for w in W) else None
    for w, F in W.items():
        have, tri = {}, []
        for f in F: tri.append(tuple(have.setdefault(tuple(np.round((*m.v[i], *m.t[i], *m.n[i], *m.c[i], *(A[i] if w.kind & BUMP else ())), 3)), (len(have), i))[0] for i in f))
        tri = [t for t in tri if len(set(t)) == 3]; ids = [i for _, i in have.values()]; assert len(ids) < 65536; T = np.array(tri, '<u2').ravel(); n = len(T); T = np.concatenate([T, T[-1:]]*(1)) if n % 2 else T
        if n % 2: T = np.concatenate([T, T[-1:], T[-1:]])           # orders carry two corners each
        E = np.frombuffer(T.tobytes(), '<u4'); l = [1 << 18 | 0x17fc, 5]
        for k in range(0, len(E), 1024): q = E[k:k+1024]; l += [0x40000000 | len(q) << 18 | 0x1800, *q.tolist()]
        l += [1 << 18 | 0x17fc, 0, 0x20000]; place = lambda m: np.array([(*m.v[i], *m.n[i]) for i in ids], '<f4').tobytes(); a = np.array([(*soft[i][1:2], 0, soft[i][2], *soft[i][3:]) for i in ids], '<f4').tobytes() if soft else place(m)
        b = b''.join(struct.pack('<4B2f', *(int(np.clip(m.c[i][k], 0, 255)) for k in (2, 1, 0, 3)), *m.t[i]) for i in ids); clamp = bool(w.kind & CLAMP)
        o.append(struct.pack('<Ii8I', w.kind, D.picture(w.pic+' '*clamp, pictures[w.pic], clamp=clamp) if w.pic else -1, len(ids), D.put(a), D.put(b), D.put(np.array(l, '<u4').tobytes()), n, D.put(place(pose)) if pose else 0, D.put(np.array([soft[i][0] for i in ids], '<f4').tobytes()) if soft else 0, D.put(A[ids].astype('<f4').tobytes()) if w.kind & BUMP else 0))
    return struct.pack('<f3I', r, len(o), D.put(b''.join(o)), 0)
