"""The valley under the sea: heights and colours of 256x256 columns that meet themselves:
assets/land.png (heights), assets/land_near.png, assets/land_far.png, and the water above."""
import numpy as np
from PIL import Image
from world_noise import noise
N = 256; y, x = np.mgrid[0:N, 0:N]; w = 2*np.pi/N
mid = 128+34*np.sin(w*y)+16*np.sin(w*2*y+1); d = np.abs((x-mid+128) % N-128); wall = np.clip((d-14)/46, 0, 1); wall = wall*wall*(3-2*wall)
rough = noise(N, 8, 1)*.62+noise(N, 18, 2)*.38; h = 8+wall*(20+rough*62)+(1-wall)*(noise(N, 14, 4)*9+2*np.sin(w*12*y+2*np.sin(w*3*x)))
terr = np.round(h/9)*9; h = np.where(wall > .4, h*.6+terr*.4, h)
r = np.random.default_rng(6); kind = np.zeros((N, N), int)
for _ in range(46):      # heads of coral, columns of a lost town
    cy = int(r.integers(0, N)); side = r.choice((-1, 1)); cx = int(mid[cy, 0]+side*r.uniform(9, 26)); q = r.uniform(2, 5.5); X, Y = (x-cx+128) % N-128, (y-cy+128) % N-128; e = np.hypot(X, Y); m = e < q; b = 9*np.sqrt(np.clip(1-(e/q)**2, 0, 1))*r.uniform(.7, 1.4); h = np.where(m, h+b, h); kind[m] = 1+int(r.integers(0, 2))
for k in range(16):
    cy = (k*16+5) % N; cx = int(mid[cy, 0])+(11 if k % 2 else -11); m = (np.abs(x-cx) < 1.6) & (np.abs(y-cy) < 1.6); h[m] = 24+(k*7 % 14); kind[m] = 3
h = np.clip(h, 1, 126); sx = np.roll(h, 1, 1)-np.roll(h, -1, 1); sy = np.roll(h, 1, 0)-np.roll(h, -1, 0); light = np.clip(.55-sx*.075+sy*.04+(noise(N, 64, 9)-.5)*.5, 0, 1)
dith = np.random.default_rng(1).random((N, N))-.5
sand = [(150, 120, 110), (206, 172, 128), (246, 222, 164)]; rock = [(44, 40, 96), (84, 74, 140), (136, 128, 188)]; weed = [(24, 96, 92), (56, 160, 110)]; coral = [(180, 50, 100), (255, 120, 130)]
def tone(cols, a=1.): return np.clip(np.floor(light*len(cols)*a+dith*.9), 0, len(cols)-1).astype(int)
near = np.where(wall < .3, 1+tone(sand), np.where((noise(N, 20, 12) > .6) & (h < 80) | (sx*sx+sy*sy < 14) & (dith > -.2) & (h > 40), 7+tone(weed), 4+tone(rock, 1.1))); near = np.where(kind == 1, 9+tone(coral), near); near = np.where(kind == 2, 7+tone(weed), near); near = np.where(kind == 3, 1+tone(sand), near)
fog = np.array((40, 130, 176)); PAL = [(0, 0, 0)]+sand+rock+weed+coral+[tuple(np.array(c)*.42+fog*.58) for c in ((236, 208, 156), (60, 50, 110), (130, 120, 180), (40, 130, 100))]+[(255, 255, 255)]
far = np.select([near <= 3, near == 4, near <= 6, near <= 8], [11, 12, np.where(near == 5, 12, 13), 14], 11)
def save(n, a, pal=None): im = Image.fromarray(a.astype('uint8'), 'P' if pal else 'L'); pal and im.putpalette([int(v) for c in pal for v in c]); im.save(f'assets/{n}.png')
save('land', h); save('land_near', near, PAL); save('land_far', far, PAL)
# the water: light from above, broken into rays; 64 wide, it meets itself; four rows of colours
H = 96; yy, xx = np.mgrid[0:H, 0:64]; ray = .5+.5*np.sin(2*np.pi*(xx+yy*.33)/32+1.2*np.sin(2*np.pi*(xx+yy*.33)/64)); t = (yy/H); base = np.array((150, 236, 240))[None, None]*(1-t[..., None])**1.4+fog*(1-(1-t[..., None])**1.4); a = base+(ray*(1-t)**1.5*70)[..., None]; Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save('assets/water.png')
