"""The trial scene's movements: the camera, the axolotl and the dark, a row a picture."""
import numpy as np, struct
from world import way
BAR = 112; LAST = 11*BAR; T = np.arange(0, LAST+40, 1, float)
def keys(k, soft=28):
    t, v = zip(*k); a = np.interp(T, t, v); q = np.exp(-.5*(np.arange(-3*soft, 3*soft+1)/soft)**2); q /= q.sum(); return np.convolve(np.pad(a, 3*soft, mode='edge'), q, 'valid')
norm = lambda v: v/np.linalg.norm(v)
BOSS_Z = 9550; BOSS_X = 230
def rows():
    za = np.cumsum(np.pad(keys([(0, 7.4), (690, 7.4), (840, 1.2), (1300, 1.2)]), (1, 0))[:-1])+2500
    ang = keys([(0, 35), (120, 14), (330, -24), (440, -20), (590, -128), (720, -172), (900, -180), (1300, -180)]); d = keys([(0, 900), (170, 330), (420, 270), (560, 330), (760, 400), (900, 430), (1300, 380)]); h = keys([(0, -110), (180, -25), (400, 25), (560, -60), (760, -95), (1300, -80)])
    boss = keys([(0, 0), (740, 0), (900, 1), (1300, 1)], 40); dark = keys([(0, 0), (480, 0), (730, 1), (1300, 1)], 40); o = b''; W = []
    for i, t in enumerate(T):
        z = za[i]; x, y = way(z); x1, y1 = way(z+60); y -= 30+18*np.sin(t/31); y1 -= 30+18*np.sin((t+8)/31); x += 34*np.sin(t/57); a = np.radians(ang[i]); A = np.array([x, y, z])
        eye = A+[np.sin(a)*d[i], h[i], np.cos(a)*d[i]]; tw = np.array([*way(BOSS_Z), BOSS_Z])+[BOSS_X*.6, -170, 0]; see = A*(1-.62*boss[i])+tw*.62*boss[i]
        f = norm(see-eye); r = norm(np.cross([0, 1, 0], f)); u = np.cross(f, r); W.append((eye, A, f))
        yaw = np.arctan2(x1-x, 60)+.1*np.cos(t/57); pitch = np.arctan2(y1-y, 60)*.8; roll = .22*np.sin(t/43)
        o += struct.pack('>20h', *map(round, eye), *[round(v*16384) for v in (*r, *u, *f)], *map(round, A), round(yaw*512/np.pi) & 1023, round(pitch*512/np.pi) & 1023, round(roll*512/np.pi) & 1023, round(118*(1-.93*dark[i])), round(900-500*dark[i]))
    return o, W
