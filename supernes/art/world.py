"""A world of islands, 1024 wide and high, that meets itself, out of at most 256 cells of 8x8:
assets/world.png (the cells), assets/world_map.png (which one goes where), and the clouds."""
import numpy as np
from PIL import Image
N = 128
from world_noise import noise
h = noise(N, 5, 11)*.6+noise(N, 11, 12)*.27+noise(N, 24, 13)*.13; h = (h-h.min())/(h.max()-h.min()); c = np.clip(np.round((h-.47)*15+1.2), 0, 7).astype(int)
for _ in range(20):      # no step higher than one
    m = np.min([np.roll(np.roll(c, y, 0), x, 1) for y in (-1, 0, 1) for x in (-1, 0, 1)], 0); c = np.minimum(c, m+1)
R = np.random.default_rng(3); PAL = np.zeros((128, 3))
L = [(10, 60, 150), (16, 92, 184), (60, 190, 210), (240, 214, 140), (112, 200, 72), (44, 132, 62), (138, 118, 110), (240, 244, 255)]
for k, q in enumerate(L):
    for s in range(4): PAL[4+k*4+s] = np.clip(np.array(q)*(.74, .88, 1., 1.14)[s]+(0, 0, 0), 0, 255)
PAL[36:44] = [(200, 240, 255)]*8      # the glitter: eight that take turns
PAL[0:4] = (12, 60, 150)
grain = [np.random.default_rng(50+i).normal(0, 1, (8, 8)) for i in range(40)]
def tile(q, var):
    y, x = (np.mgrid[0:8, 0:8]+.5)/8; a, b, d, e = q; v = (a*(1-x)+b*x)*(1-y)+(d*(1-x)+e*x)*y; g = grain[(var*7+a+b*2+d*3+e*5) % 40]; k = np.clip(np.round(v+g*.13), min(q), max(q)).astype(int)
    slope = (e-a)*.7+(b+d-a-e)*0; s = 1.6+g*.42-slope*(k > 3)*1.1-(k == 5)*(np.roll(g, 1, 0) > .5)*1.2+((v-k)*.9)*(k < 3); s = np.clip(np.round(s), 0, 3).astype(int); o = 4+k*4+s
    if max(q) <= 2:
        r = np.random.default_rng(var*31+a+b*3+d*7+e*11)
        for _ in range(2 if max(q) < 2 else 1): yy, xx = r.integers(0, 8), r.integers(0, 6); o[yy, xx:xx+int(r.integers(1, 4))] = 36+int(r.integers(0, 8))
    if min(q) == max(q) == 5: o[(np.roll(g, 2, 1) > 1.1)] = 4+4*4+1
    return o
T = []; at = {}; M = np.zeros((N, N), int); full = {0: 12, 1: 10, 2: 6, 3: 2, 4: 6, 5: 6, 6: 2, 7: 1}
for y in range(N):
    for x in range(N):
        q = (c[y, x], c[y, (x+1) % N], c[(y+1) % N, x], c[(y+1) % N, (x+1) % N]); var = int(R.integers(0, full[q[0]] if len(set(q)) == 1 else 1)); k = (q, var)
        if k not in at: at[k] = len(T); T.append(tile(q, var))
        M[y, x] = at[k]
print('cells', len(T)); assert len(T) <= 256
while len(T) < 256: T.append(np.zeros((8, 8), int))
s = np.vstack([np.hstack(T[i:i+16]) for i in range(0, 256, 16)]).astype('uint8'); im = Image.fromarray(s, 'P'); im.putpalette([int(v) for q in PAL for v in q]); im.save('assets/world.png'); Image.fromarray(M.astype('uint8')).save('assets/world_map.png'); Image.fromarray((c*30).astype('uint8')).save('assets/world_height.png')
# clouds: a strip 512x64, sixteen colours, white above and shade below
H, W = 64, 512; y, x = np.mgrid[0:H, 0:W]; a = np.zeros((H, W)); r = np.random.default_rng(8); top = np.full((H, W), 0.)
for cx, base, w in ((40, 60, 60), (150, 62, 46), (235, 60, 70), (330, 62, 50), (420, 60, 64), (490, 62, 40), (90, 22, 26), (290, 16, 30), (450, 26, 24)):
    for _ in range(26):
        X = cx+r.normal(0, w*.42); q = max(4, w*.24*(1-abs(X-cx)/w/1.3)*r.uniform(.6, 1.15)); Y = base-q*.5-r.uniform(0, 1)*w*.34*max(0, 1-abs(X-cx)/w)
        for o in (-W, 0, W): d2 = (x-X-o)**2+(y-Y)**2; k = (d2 < q*q) & (y <= base); lum = .62+.38*((-(x-X-o)-1.6*(y-Y))/(q*1.9)); a[k] = 1; top[k] = np.maximum(top[k]*.55, lum[k])
top *= 1-.35*np.clip((y-30)/40, 0, 1); rgb = np.array((120, 130, 200))*(1-top[..., None])+np.array((255, 252, 246))*top[..., None]; Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a*255]).astype('uint8')).save('assets/clouds.png')
