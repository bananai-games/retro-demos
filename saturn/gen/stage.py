"""What a scene is directed with: every two pictures the eye, the light and a list of figures,
packed as src/main.c reads them (Row, Item)."""
from kit import *
BAR, PACE = 112, 2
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
    def row(s, eye, see, roll=0, sun=(900, -560, 5200), base=.34, fog=5200, veil=0, tint=0, glow=56, pan=0):
        """sun: where it stands from the eye; base: the light of what it does not reach; fog: where the haze is all."""
        f = norm(V(*see)-eye); r = norm(np.cross([0, 1, 0], f)); u = np.cross(f, r); c, d = np.cos(roll), np.sin(roll); r, u = r*c+u*d, u*c-r*d
        s.items = []; s.eye, s.look, s.sun = V(*eye), np.array([r, u, f]), V(*sun); L = norm(V(sun[0], sun[1]*2.2, sun[2]*-.10))      # it lights our side of things too, or they would all be black
        hor = 120-280*(-f[1])/max(.2, u[1]) if abs(u[1]) > .1 else 120; hor = 120+280*f[1]/-max(.2, u[1]); yaw = np.arctan2(f[0], f[2])
        s.head = [*map(round, eye), *[round(v*16384) for v in (*r, *u, *f)], *(round(v*16*256*1.0) for v in L), round(base*31), round(16*65536/256/fog*256/16), (round(yaw*280)+pan) & 511, int(np.clip(190-hor, 0, 255)) & 511, round(veil), tint, glow, *map(round, sun), 0]; s.rows.append((s.head, s.items))
    def put(s, name, at, m=None, size=1, more=0, wet=False, mirror=False):
        a = angles(np.eye(3) if m is None else m); pack = lambda w: struct.pack('>H3h3HBb', s.names[name] | w, *map(round, at), *a, int(np.clip(round(size*128), 1, 255)), int(np.clip(more, -128, 127)))
        s.items.append(pack(0x4000 if wet else 0))
        if mirror: s.items.append(pack(0x2000))
    def sprite(s, name, at, wide, tall=None, more=0, sky=0): s.items.append(struct.pack('>H3h3HBb', 0x8000 | s.sprites[name], *map(round, at), round(wide), round(tall or wide), sky, 0, more))
    def say(s, text, y=80): s.items.insert(0, struct.pack('>H3h3HBb', 0x9000 | s.sprites[text], -128, y, 0, 0, 0, 0, 0, 0))
    # ---- the cast
    def axolotl(s, at, m, t, who='pink', size=1, swing=1, more=0, wet=False, mirror=False):
        """Its body and limbs, swimming; m: which way (it looks towards its own -z)."""
        at = V(*at); g = 16*sin(t*9); u = 128*sin(t*14)*swing; l = 64*sin(t*14+200)*swing; P = lambda n, p, r, k=1: s.put(n+'_'+who, at+m@(V(*p)*size), m@r, k*size, more, wet, mirror and n != 'GILL')
        P('BODY', (0, 0, 0), np.eye(3))
        for y, z, a, k, x in ((42, 7, 148, .891, 45), (27, 7, 51, 1, 40), (8, 7, -46, .823, 49)): P('GILL', (x, -y, z), rot(0, 0, -(a+g)), k); P('GILL_L', (-x, -y, z), rot(0, 0, a+g), k)
        P('ARM', (24, 21, -13), rot(0, 30+u/2, 40-u)); P('ARM_L', (-24, 21, -13), rot(0, -30-u/2, -40+u)); P('LEG', (17, 38, 0), rot(60+l)); P('LEG', (-17, 38, 0), rot(60-l)); P('TAIL', (0, 34, 13), rot(0, 64*sin(t*11)))
    def pack(s): return [struct.pack('>26h', *((v+32768) % 65536-32768 for v in h[:-1]), len(i))+b''.join(i) for h, i in s.rows]
