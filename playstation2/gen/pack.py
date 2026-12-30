"""What the program reads: solids as VU1 wants them, already cut in handfuls inside chains that the DMA follows by itself, and
pictures of 256 colours. The solids themselves are made as for the Dreamcast (../dreamcast/gen)."""
import sys, struct, numpy as np; sys.path.insert(0, '../dreamcast/gen')
from PIL import Image
from kit import *; import kit
GLASS, WET = 4096, 8192
MOST = dict(posed=61, plain=82, baked=82)
vif = lambda cmd, num=0, imm=0: struct.pack('<I', cmd << 24 | (num & 255) << 16 | imm); TOPS, UNSIGNED = 0x8000, 0x4000
def pad(b, k=16, by=0): return b+bytes([0])*((by-len(b)) % k)
class Shelf(Data):
    """Pictures by name, as arrays; `paint` comes from the Dreamcast's: the colours of what has no picture, on a small one."""
    def picture(s, name, a, fmt=None):
        if name not in s.names: s.names[name] = len(s.pics); s.pics.append(np.asarray(a, float))
        return s.names[name]
    def painted(s):
        if 'paints' in s.names:
            a = np.zeros((32, 64, 3))
            for c, i in s.paints.items(): a[i//16*4:i//16*4+4, i % 16*4:i % 16*4+4] = c
            s.pics[s.names['paints']] = a
def shrunk(a, most):
    h, w = a.shape[:2]
    if max(h, w) <= most: return a
    k = max(h, w)//most; return a.reshape(h//k, k, w//k, k, -1).mean((1, 3))
def indexed(a):
    """256 colours and a byte a point; the colours in the order the GS wants, 128 is one."""
    h, w, n = a.shape; a = np.clip(a, 0, 255).round().astype('u1')
    if n == 4:
        flat = a.reshape(-1, 4); alone = np.unique(flat, axis=0)
        if len(alone) > 256: q = Image.fromarray(a, 'RGBA').quantize(256, method=Image.Quantize.FASTOCTREE, dither=0); p = np.array(q.getpalette('RGBA'), int).reshape(-1, 4); i = np.asarray(q)
        else: p, i = np.unique(flat, axis=0, return_inverse=True); i = i.reshape(h, w); p = p.astype(int)
    else: q = Image.fromarray(a[..., :3], 'RGB').quantize(256, method=Image.Quantize.MEDIANCUT, dither=1); p = np.array(q.getpalette('RGB'), int).reshape(-1, 3); p = np.column_stack([p, np.full(len(p), 255)]); i = np.asarray(q)
    P = np.zeros((256, 4), int); P[:len(p)] = p; P[:, 3] = (P[:, 3]*128+127)//255; order = np.arange(256); k = order & 0x18; order = np.where(k == 8, order+8, np.where(k == 16, order-8, order)); return P[order].astype('u1').tobytes(), i.astype('u1').tobytes()
def handfuls(s, most):
    """One long strip list (each strip's last corner has 0x8000) cut in pieces of `most`: which corners, and which draw nothing."""
    o, a = [], []; at = 0
    while at < len(s):
        e = at
        while not s[e] & 0x8000: e += 1
        t = [i & 0x7fff for i in s[at:e+1]]; at = e+1; odd = 0
        while len(t) > 2:
            room = most-len(a)
            if room < 3: o.append(a); a = []; room = most
            k = min(room, len(t)); a += [(i, q < 2) for q, i in enumerate(t[:k])]; t = t[k-2:] if k < len(t) else []
    return o+[a] if a else o
def stream(m, I, kind, pose, scale):
    """Corners I of a mesh for VU1: unpacked into place, then the program is told to go on."""
    out = b''; more = []
    for h in handfuls(I, MOST[kind]):
        n = len(h); c = 5 if kind == 'posed' else 3; b = vif(0x01, 0, 0x0101)+vif(0x6c, 1, TOPS)+struct.pack('<4I', n, 0, 0, 0)+vif(0x01, 0, 0x0100 | c); ix = [i for i, _ in h]; quiet = np.array([-32768 if q else 0 for _, q in h], 'i2'); at = len(out)
        def place(P): return np.column_stack([np.round(np.array([P[i] for i in ix])*scale).astype('<i2'), quiet]).astype('<i2').tobytes()
        def way(N): return np.column_stack([np.round(np.array([N[i] for i in ix])*127), np.zeros(n)]).astype('i1').tobytes()
        A = len(b)+4; b += vif(0x6d, n, TOPS | 1)+place(m.v)
        B = len(b)+4
        if kind == 'baked': C = np.array([m.c[i] for i in ix], float); C[:, :3] = C[:, :3]/255*128; C[:, 3] = C[:, 3]*128/255; b += vif(0x6e, n, TOPS | UNSIGNED | 2)+np.clip(C.round(), 0, 255).astype('u1').tobytes()
        else: b += vif(0x6e, n, TOPS | 2)+way(m.n)
        if pose: b += vif(0x6d, n, TOPS | 3)+place(pose.v)+vif(0x6e, n, TOPS | 4)+way(pose.n)
        T = np.array([m.t[i] for i in ix], float); T -= np.floor(T.mean(0)) if np.abs(T).max() > 7.9 else 0; assert np.abs(T).max() < 8, np.abs(T).max(); b += vif(0x65, n, TOPS | (c))+np.round(T*4096).astype('<i2').tobytes()+vif(0x17); b = pad(b); out += b; more.append((at+A, at+B, ix))
    return out, more
def solid(D, m, pictures, pose=None, soft=None):
    """Its parts, one for each way of being drawn. soft: for what the program bends, by corner: how far along, across, up, and how it looks in the same three ways."""
    m.shine(); pose and pose.shine(); W, o = {}, []; any(f[3].kind & LIT and not f[3].pic and any(min(m.c[i][:3]) < 240 for i in f[:3]) for f in m.f) and D.paint(m, pose)
    for f in m.f: W.setdefault(f[3], []).append(f[:3])
    r = max(np.linalg.norm(np.array(q.v), axis=1).max() for q in (m, pose) if q); scale = 32000/r
    for w, F in W.items():
        have = {}; tri = [tuple(have.setdefault(tuple(np.round((*m.v[i], *m.t[i], *m.n[i], *m.c[i]), 3)), (len(have), i))[0] for i in f) for f in F]; tri = [t for t in tri if len(set(t)) == 3]; ids = [i for _, i in have.values()]; s = strips(tri); I = [ids[i & 0x7fff] | (i & 0x8000) for i in s] if max(ids) < 32768 else 1/0
        lit = w.kind & (LIT | GLASS); kind = 'posed' if lit and pose else 'plain' if lit else 'baked'; b, more = stream(m, I, kind, pose, scale); q = len(b)//16; assert q < 65536; b = struct.pack('<4I', 6 << 28 | q, 0, 0, 0)+b; at = D.put(b, 16); bend = 0
        if soft: use = sorted({i for *_, ix in more for i in ix}); to = {i: k for k, i in enumerate(use)}; L = [struct.pack('<4I', at+16+a, at+16+c, len(ix), 0)+pad(np.array([to[i] for i in ix], '<u2').tobytes()) for a, c, ix in more]; assert len(use) <= 1024; bend = D.put(struct.pack('<4I', len(more), len(use), D.put(np.array([soft[i] for i in use], '<f4').tobytes(), 16), 0)+b''.join(L), 16)
        o.append(struct.pack('<Ii2If3I', w.kind, D.picture(w.pic, pictures[w.pic]) if w.pic and w.pic != 'paints' else D.names['paints'] if w.pic else -1, {'posed': 0, 'plain': 1, 'baked': 2}[kind], at, 1/scale, bend, len(b), len(I)))
    return struct.pack('<f3I', r, len(o), D.put(b''.join(o), 16), 0)
