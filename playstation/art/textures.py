"""Paints assets/*.png, the drawings laid on the solids. Black, said (0,0,0), is what is not there."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from world_noise import noise
S = 64; y, x = np.mgrid[0:S, 0:S]; w = 2*np.pi/S
def save(n, a): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'assets/{n}.png')
def ramp(t, P): t = np.clip(t, 0, 1); return np.stack([np.interp(t, np.linspace(0, 1, len(P)), [p[k] for p in P]) for k in range(3)], -1)
per = lambda f, s: noise(S, f, s)
n = per(8, 1)*.5+per(16, 2)*.3+per(32, 3)*.2; pud = per(4, 9)
a = ramp(n, [(70, 72, 96), (120, 122, 150), (176, 176, 206)]); seam = (y % 32 < 1) | ((x+16*(y//32)) % 32 < 1); a[seam] *= .45; a[pud > .62] = a[pud > .62]*.6+np.array((60, 60, 110))*.6; save('floor', a)
v = .5+.5*np.sin(w*(2*x+y)+1.6*np.sin(w*(2*y-x))); u = .5+.5*np.sin(w*(3*y-x)+1.4*np.sin(w*(x*2+y)+2)); t = (1-np.abs(v-.5)*2)**3*.7+(1-np.abs(u-.5)*2)**4*.6; save('water', ramp(t*.8+.1, [(112, 118, 134), (128, 140, 154), (150, 170, 182), (196, 214, 222)]))
n = per(4, 21)*.4+per(9, 22)*.35+per(22, 23)*.25; g = n-np.roll(np.roll(n, 2, 0), 2, 1); save('rock', ramp(.5+g*1.5+(n-.5)*.5, [(70, 66, 80), (112, 106, 122), (150, 144, 158), (200, 194, 206)]))
s = (x//16) % 2; a = np.where(s[..., None] == 0, np.array((255, 255, 255)), np.array((205, 215, 235)))*(1-.25*(np.abs((x % 16)-7.5)/8)[..., None]**3); a[(y % 32) < 2] = (150, 160, 190); a[(y % 32) == 2] = (255, 255, 255); save('slide', a)
c = np.hypot(x-31.5, y-31.5)/32; save('glow', np.repeat((np.clip(1-c, 0, 1)**2.2*255)[..., None], 3, 2)); q = np.abs(x-31.5)/32; r = np.abs(y-31.5)/32; save('star', np.repeat((np.clip(np.clip(1-c, 0, 1)**4*1.2+np.clip(1-q*9*(r+.12)*3-r, 0, 1)+np.clip(1-r*9*(q+.12)*3-q, 0, 1), 0, 1)*255)[..., None], 3, 2))
save('sun', np.where((c < .97)[..., None], ramp(1-c*.7-(y/64)*.35, [(255, 120, 90), (255, 190, 90), (255, 250, 190)]), 0))
# the room that the mirrors see: a sky with a sun and curtains of light above, a dark sea below
N = 128; Y, X = np.mgrid[0:N, 0:N]; h = Y/N; a = np.where((h < .54)[..., None], ramp(h/.54, [(255, 255, 255), (120, 190, 255), (90, 60, 210), (255, 90, 170), (255, 220, 170)]), ramp((h-.54)/.46, [(40, 10, 70), (20, 30, 110), (0, 110, 160), (120, 240, 230)])); a += (np.exp(-((X-38)**2+(Y-34)**2)/160.)*190+np.exp(-((X-92)**2+(Y-24)**2)/60.)*150)[..., None]
for k in range(5): b = np.exp(-((X-20-k*24-7*np.sin(Y*.09+k))/2.4)**2)*(h < .5); a += b[..., None]*np.array(((90, 255, 200), (255, 120, 200))[k % 2])*.5
save('mirror', a)
c4 = Image.open('assets/clouds.png').convert('RGBA').resize((256, 32), Image.LANCZOS); q = np.asarray(c4).astype(float); o = np.zeros((32, 256, 3)); m = q[..., 3] > 120; o[m] = np.maximum(q[..., :3][m], 9); save('cloud', o)
F = '../../game-kit/crates/game-kit-native/fonts/outfit-variable.ttf'      # Outfit, SIL OFL
T = ['AXO NEON', 'THIRTY-TWO BITS', 'AND A LOT OF TRIANGLES', 'MADE WITH CLAUDE', 'PLAY AXO NEON ON', 'BANANAI.GAMES', 'SEE YOU SOON!']; o = Image.new('L', (256*4, 32*4*len(T))); d = ImageDraw.Draw(o)
for i, l in enumerate(T):
    s = 112
    while True:
        f = ImageFont.truetype(F, s); f.set_variation_by_axes([800]); W = d.textlength(l, font=f)
        if W < 1010: break
        s -= 2
    d.text(((1024-W)/2, 64+i*128), l, font=f, fill=255, anchor='lm')
g = np.asarray(o.resize((256, 32*len(T)), Image.LANCZOS)).astype(float)/255; fat = g.copy()
for dy in (-1, 0, 1, 2):
    for dx in (-1, 0, 1): fat = np.maximum(fat, np.roll(np.roll(g, dy, 0), dx, 1))
yy = np.mgrid[0:g.shape[0], 0:256][0] % 32; face = ramp((yy-6)/20, [(255, 255, 255), (255, 244, 190), (255, 190, 80)]); a = np.where((fat > .35)[..., None], np.array((60, 16, 90))*(1-g[..., None])+face*g[..., None], 0); save('words', a)
