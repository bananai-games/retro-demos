"""What a scene is directed with: every three pictures the eye, the light, and a list of figures,
packed as src/main.c reads them (Row, Item)."""
import numpy as np, struct
from kit import *
BAR, PACE = 112, 3
norm = lambda v: np.asarray(v, float)/max(1e-9, np.linalg.norm(v))
V = lambda *a: np.array(a, float)
sin = lambda a: np.sin(a*np.pi/512)
def ease(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def keys(k, soft=9):
    """A value through given (bar, value), without corners: a function of the bar."""
    t, v = np.array([a for a, _ in k], float), np.array([b for _, b in k], float); T = np.arange(t[0]-2, t[-1]+2, 1/37); a = np.array([np.interp(T, t, c) for c in (v.T if v.ndim > 1 else [v])])
    q = np.exp(-.5*(np.arange(-3*soft, 3*soft+1)/soft)**2); q /= q.sum(); a = np.array([np.convolve(np.pad(c, 3*soft, mode='edge'), q, 'valid') for c in a]); return lambda x: np.array([np.interp(x, T, c) for c in a]) if v.ndim > 1 else float(np.interp(x, T, a[0]))
class Scene:
    def __init__(s, names, sprites): s.names, s.sprites, s.rows = names, sprites, []
    def row(s, eye, see, roll=0, light=118, fog=900, lamp=(0, 0, 0), reach=0, sun=(5200, -12500, 9000), bright=109, dull=147, set=-1, near=1300, back=1, pan=0, tilt=0, dim=0, veil=0):
        f = norm(V(*see)-eye); r = norm(np.cross([0, 1, 0], f)); u = np.cross(f, r); c, d = np.cos(roll), np.sin(roll); r, u = r*c+u*d, u*c-r*d
        yaw = np.arctan2(f[0], f[2])*512/(2*np.pi)+pan; s.items = []; s.eye, s.look = V(*eye), np.array([r, u, f])
        s.head = [*map(round, eye), *[round(v*16384) for v in (*r, *u, *f)], round(light), round(fog), *map(round, lamp), round(reach), *map(round, sun), round(bright), round(dull), set, round(near), back, round(yaw) & 511, int(np.clip(35+f[1]*64+tilt, 0, 79)), round(dim), round(veil)]; s.rows.append((s.head, s.items))
    def put(s, name, at, m=None, size=1, more=0, ours=False):
        a = angles(np.eye(3) if m is None else m); s.items.append(struct.pack('>HhhhIBb', s.names[name] | (0x4000 if ours else 0), *map(round, at), a[0] << 20 | a[1] << 10 | a[2], int(np.clip(round(size*128), 1, 255)), int(np.clip(more, -128, 127))))
    def sprite(s, name, at, size): s.items.append(struct.pack('>HhhhIH', 0x8000 | s.sprites[name], *map(round, at), 0, max(1, round(size))))
    def say(s, text, y=204): s.items.append(struct.pack('>HhhhIH', 0xC000 | s.sprites[text], 32, y, 0, 0, 0))
    # ---- the cast
    def axolotl(s, at, m, t, who='pink', size=1, full=False, swing=1, arms=None, more=0, near=True):
        """Its body and limbs, swimming; m: which way (it looks towards its own -z)."""
        at = V(*at); g = 16*sin(t*9); u = 128*sin(t*14)*swing; l = 64*sin(t*14+200)*swing; P = lambda n, p, r, k=1: s.put(n, at+m@(V(*p)*size), m@r, k*size, more)
        if full:
            P('AXO_'+who, (0, 0, 0), np.eye(3))
            for y, z, a, k, x in ((42, 7, 148, .891, 45), (27, 7, 51, 1, 40), (8, 7, -46, .823, 49)): P('GILL_'+who, (x, -y, z), rot(0, 0, -(a+g)), k); P('GILL_L_'+who, (-x, -y, z), rot(0, 0, a+g), k)
        else: P('WHOLE_'+who, (0, 0, 0), np.eye(3))
        if not near: return
        a, b = arms if arms else ((0, 30+u/2, 40-u), (0, -30-u/2, -40+u))
        P('ARM_'+who, (24, 21, -13), rot(*a)); P('ARM_L_'+who, (-24, 21, -13), rot(*b)); P('LEG_'+who, (17, 38, 0), rot(60+l)); P('LEG_'+who, (-17, 38, 0), rot(60-l)); P('TAIL_'+who, (0, 34, 13), rot(0, 64*sin(t*11)))
    def boss(s, at, m, t, size=1, more=0, bite=0, lite=''):
        s.put(f'BOSS{lite}_%d' % round(np.clip(bite, 0, 1)*2), at, m, size, more); lamp = V(*at)+m@(V(-24, -239, -203)*size); return lamp
    def animal(s, who, at, m, beat, size=1, more=0): s.put(f'{who.upper()}_%d' % round(1-np.cos(beat*2*np.pi)), at, m, size, more)
    def logo(s, t, y=-100, z=440):
        for i, c in enumerate('AXONEON'):
            a = t-i*9
            if a < 0: continue
            far = max(0, 56-a); s.put('LETTER_'+c, ((i-3)*62+(12 if i > 2 else -14), y-far*far/8+8*sin(t*7+i*90), z+far*12), rot(0, far*4+64*sin(t*5+i*60)), ours=True)
    def bubbles(s, about, t, n=9, wide=210, high=230):
        for i in range(n): q = i*7919; a = t*(3+i % 2)+q % 1024; s.sprite('bubble', V(*about)+V(q % (2*wide)-wide+16*sin(a*5), high-a % (2*high), (q >> 5) % 460-230), 13+(i & 3)*5)
    def shoals(s, about, t, n=5, limit=None):
        for i in range(n):
            a = t*9+i*520; p = V(*about)+V(170 if i & 1 else -190, 0, 0)+V(32*sin(t*3+i*300), -90+(i*53 & 127)+16*sin(t*4+i*170), -1900+a % 2600)
            if limit is not None and p[2] > about[2]+limit: continue
            s.put(f'FAR_SHOAL_{i % 3}' if abs(p[2]-s.eye[2]) > 700 else f'SHOAL_{i % 3*2+(int(t+i*5) >> 3 & 1)}', p)
    def pack(s): return [struct.pack('>31h', *h, len(i))+b''.join(i) for h, i in s.rows]
