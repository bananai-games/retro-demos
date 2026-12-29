"""What a scene is directed with: every four television pictures the eye, the light and a list of figures,
packed as src/main.c reads them (Row, Item)."""
from kit import *
BAR, PACE = 112, 4
norm = lambda v: np.asarray(v, float)/max(1e-9, np.linalg.norm(v))
V = lambda *a: np.array(a, float)
sin = lambda a: np.sin(a*np.pi/512)
def ease(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def keys(k, soft=9):
    """A value through given (bar, value), without corners: a function of the bar."""
    t, v = np.array([a for a, _ in k], float), np.array([b for _, b in k], float); T = np.arange(t[0]-2, t[-1]+2, 1/37); a = np.array([np.interp(T, t, c) for c in (v.T if v.ndim > 1 else [v])])
    q = np.exp(-.5*(np.arange(-3*soft, 3*soft+1)/soft)**2); q /= q.sum(); a = np.array([np.convolve(np.pad(c, 3*soft, mode='edge'), q, 'valid') for c in a]); return lambda x: np.array([np.interp(x, T, c) for c in a]) if v.ndim > 1 else float(np.interp(x, T, a[0]))
FLAGS = dict(wet=0x4000, mirror=0x2000)
class Scene:
    """rows: what changes; set: what stands still, (name, place, matrix, size, how far it is seen, wet, mirror)."""
    def __init__(s, names, sprites, look): s.names, s.sprites, s.look0, s.rows, s.set = names, sprites, look, [], b''
    def row(s, eye, see, roll=0, sun=None, base=None, fog=None, veil=0, wave=None, haze=None, glow=None, pan=0):
        """sun: where it stands from the eye; base: the light of what it does not reach; fog: where the haze is all; wave: how high the sea; haze: how thick on it."""
        g = lambda v, n: s.look0[n] if v is None else v; sun = g(sun, 'sun'); eye = V(*eye); f = norm(V(*see)-eye); r = norm(np.cross([0, 1, 0], f)); u = np.cross(f, r); c, d = np.cos(roll), np.sin(roll); r, u = r*c+u*d, u*c-r*d
        s.items = []; s.eye = eye; L = norm(V(*s.look0['lit'])); hor = 120-280*f[1]/max(.2, u[1]); yaw = np.arctan2(f[0], f[2])
        s.head = [*map(round, eye), *[round(v*16384) for v in (*r, *u, *f)], *(round(v*5120) for v in L), round(g(base, 'base')*31), round(65536/g(fog, 'fog')), (round(yaw*280)+pan) & 511, int(np.clip(s.look0['line']-hor, 0, 16 if s.look0['line'] < 100 else 255)), round(veil), g(wave, 'wave'), g(haze, 'haze'), g(glow, 'glow'), *map(round, sun)]; s.rows.append((s.head, s.items))
    def put(s, name, at, m=None, size=1, more=0, wet=False, mirror=False, to=None, body=False):
        """to: 0 to 1, half way to the solid after it."""
        a = angles(np.eye(3) if m is None else m); s.items.append(struct.pack('>H3h3HBB', s.names[name] | (0x4000 if wet else 0) | (0x2000 if mirror else 0) | (0x400 if to is not None else 0) | (0x800 if body else 0), *map(round, at), *a, int(np.clip(round(size*128), 1, 255)), int(np.clip(round(to*255), 0, 255)) if to is not None else int(more) & 255))
    def still(s, name, at, m=None, size=1, far=4600, wet=False, mirror=False): s.items = []; s.put(name, at, m, size, min(255, far//32), wet, mirror); s.set += s.items[0]
    def sprite(s, name, at, wide, tall=None, more=0, sky=0): s.items.append(struct.pack('>H3h3HBb', 0x8000 | s.sprites[name], *map(round, at), round(wide), round(tall or wide), sky, 0, more))
    def cloud(s, name, at, kind, age, n, wide, high, seed=1): s.items.append(struct.pack('>H3h3HBB', 0xC000 | s.sprites[name], *map(round, at), int(age) & 1023, kind << 8 | n, round(wide), int(np.clip(high/4, 1, 255)), seed & 255))
    def splash(s, at, age, n, seed, wide, high):
        """What a body throws up when it breaks the water; age in bars."""
        if 0 < age < .8: s.cloud('drop', (at[0], 0, at[2]), 0, age/.8*1023, n, wide, high, seed)
    def rain(s, n): s.items.append(struct.pack('>H3h3HBB', 0xA000 | s.sprites['rain'], n, 0, 0, 0, 0, 0, 0, 0))
    def foam(s, at, wide): s.sprite('foam', V(at[0], -3, at[2]), wide, wide*.22, more=6)
    def say(s, text, y=80): s.items.insert(0, struct.pack('>H3h3HBb', 0x9000 | s.sprites[text], -128, y, 0, 0, 0, 0, 0, 0))
    def friend(s, at, m, t, who='pink', size=1, wet=False, mirror=False): s.put('BODY_'+who, at, m, size, round(t/4) & 255, wet, mirror, body=True)
    def pack(s): return [struct.pack('>27h', *((round(v)+32768) % 65536-32768 for v in h), len(i))+b''.join(i) for h, i in s.rows]
