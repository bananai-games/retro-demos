"""What the generators share: the machine's colours, solids, and how they are packed for it."""
import numpy as np, struct
from PIL import Image
HUE = np.array([[int(w[i:i+2], 16) for i in (0, 2, 4)] for w in open('assets/hues.txt').read().split()], float)/255
UNIT = HUE/np.linalg.norm(HUE, axis=1, keepdims=True)
def cry(c, k=1):
    """Colours (0-255, any shape by 3) as the machine keeps them: a hue and a light."""
    c = np.asarray(c, float); s = c.shape[:-1]; c = c.reshape(-1, 3)/255; n = np.linalg.norm(c, axis=1, keepdims=True); u = c/np.maximum(n, 1e-6)
    q, at = np.unique(np.round(u*48), axis=0, return_inverse=True); h = np.argmax(q@UNIT.T, axis=1)[at.ravel()]
    i = np.clip((c*HUE[h]).sum(1)/(HUE[h]**2).sum(1)*255*k, 0, 255).round().astype(int); return (h << 8 | i).reshape(s)
def picture(path, k=1): return cry(np.asarray(Image.open(path).convert('RGB')), k)
FOG = (14, 70, 150)                      # what everything turns to, far away
MATTER = []                              # the paints, each in sixteen steps towards the fog
def paint(c, near=False):
    """near: the fog does not change it."""
    c = (*(int(v) for v in c), near)
    if c not in MATTER: MATTER.append(c)
    return MATTER.index(c)
def hues():
    o = bytearray()
    for *c, near in MATTER:
        c = np.array(c)/max(c)*255
        for f in range(16): k = 0 if near else min(1, f/14)**.8; o.append(max(1, int(cry(c*(1-k)+np.array(FOG)*1.7*k)) >> 8))
    return bytes(o)
def rot(x=0, y=0, z=0):
    """About z, then x, then y, in turns of 1024, as turn() in src/main.c."""
    x, y, z = (v*np.pi/512 for v in (x, y, z)); a, b, c, d, e, f = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[c*e+b*d*f, b*d*e-c*f, d*a], [a*f, a*e, -b], [b*c*f-d*e, d*f+b*c*e, c*a]])
def angles(m):
    x = np.arcsin(np.clip(-m[1, 2], -1, 1)); return [round(v*512/np.pi) & 1023 for v in (x, np.arctan2(m[0, 2], m[2, 2]), np.arctan2(m[1, 0], m[1, 1]))]
class Solid:
    """Corners (x, y down, z away) with a light each, or a direction and a place on the skin; faces."""
    def __init__(s): s.v, s.i, s.n, s.uv, s.f, s.skin = [], [], [], [], [], 0
    def point(s, p, light=128): s.v.append(tuple(p)); s.i.append(light); return len(s.v)-1
    def face(s, a, b, c, m, out=None, skin=False):
        """out: a point inside; the face is turned to look away from it."""
        if out is not None:
            A, B, C = (np.array(s.v[k], float) for k in (a, b, c))
            if np.dot(np.cross(B-A, C-A), (A+B+C)/3-np.array(out)) > 0: b, c = c, b
        s.f.append((a, b, c, m | (0x8000 if skin else 0)))
    def pack(s):
        lit = bool(s.n); o = bytearray(); c = lambda x: int(max(-32768, min(32767, round(x))))
        for k, p in enumerate(s.v):
            o += struct.pack('>hhhBB', *map(c, p), 0 if lit else int(np.clip(s.i[k], 0, 255)), 0)
            if lit: n = [int(np.clip(round(x*127), -127, 127)) & 255 for x in s.n[k]]; o += struct.pack('>BBBBhh', *n, 0, int(s.uv[k][0]*128), int(s.uv[k][1]*128))
        f = b''.join(struct.pack('>HHHH', a*16, b*16, d*16, m) for a, b, d, m in s.f)
        return bytes(o), f, lit, int(max(np.linalg.norm(p) for p in s.v))+1
    def shine(s, k=1):
        """Directions from the faces around each corner."""
        N = np.zeros((len(s.v), 3)); V = np.array(s.v, float)
        for a, b, c, _ in s.f:
            n = -np.cross(V[b]-V[a], V[c]-V[a])
            for q in (a, b, c): N[q] += n
        s.n = [tuple(x/max(1e-6, np.linalg.norm(x))) for x in N]; s.uv = [(0, 0)]*len(s.v); return s
