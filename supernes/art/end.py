"""The last beach (assets/beach.png), the tide in front of it (tide.png), the words (words.png)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from world_noise import noise
W, H = 256, 224; y, x = np.mgrid[0:H, 0:W].astype(float); SEA = 118
ramp = lambda t, P: np.stack([np.interp(t, np.linspace(0, 1, len(P)), [p[k] for p in P]) for k in range(3)], -1)
a = ramp(np.clip(y/SEA, 0, 1), [(46, 30, 110), (120, 50, 150), (230, 80, 130), (255, 150, 90), (255, 220, 130)]); d = np.hypot(x-128, y-104); a = a+np.clip(1-d/110, 0, 1)[..., None]**2*np.array((70, 60, 20)); m = d < 40; a[m] = ramp((y[m]-64)/60, [(255, 250, 190), (255, 210, 90), (255, 130, 90)])
c = np.asarray(Image.open('assets/clouds.png')).astype(float)
for ox, oy, k in ((40, 2, .8), (300, 40, .35)):
    q = c[:, (np.arange(W)+ox) % 512]; al = (q[..., 3] > 0)[..., None]*k; t = q[..., :3].mean(-1, keepdims=True)/255; s = a[oy:oy+64]; a[oy:oy+64] = s*(1-al)+(np.array((150, 60, 130))*(1-t)+np.array((255, 190, 170))*t)*al
sea = y >= SEA; t = (y-SEA)/60; b = ramp(np.clip(t, 0, 1), [(255, 190, 120), (170, 90, 150), (60, 80, 170), (60, 170, 190)]); gl = (noise(256, 64, 3)[:H, :W]*.5+noise(256, 24, 4)[:H]*.5 > .56) & (np.abs(x-128) < 26+(y-SEA)*.9) & (y.astype(int) % 2 == 0); b[gl] = (255, 236, 170); a[sea] = b[sea]
shore = 166+4*np.sin(x*2*np.pi/256*2)+2*np.sin(x*2*np.pi/256*5+1); sand = y >= shore; n = np.tile(noise(64, 16, 7), (4, 4))[:H]; e = np.clip((y-shore)/50, 0, 1); a[sand] = (ramp(e, [(236, 180, 130), (244, 206, 150), (206, 146, 120)])+((n-.5)*34)[..., None])[sand]; f = (y >= shore-3) & (y < shore); a[f] = (255, 250, 240)
im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')).convert('RGBA'); d2 = ImageDraw.Draw(im); isl = lambda cx, w, h: d2.polygon([(cx+q, SEA+1-h*np.sqrt(max(0, 1-(q/w)**2))*(1+.12*np.sin(q*.5))) for q in range(-w, w+1)], fill=(74, 40, 110, 255)); isl(34, 30, 13); isl(214, 40, 18); isl(236, 24, 9)
for x0, h, fl in ((0, 124, 0), (178, 108, 1)):
    p = Image.open('assets/palm.png').convert('RGBA'); p = p.crop(p.getbbox()).resize((h*3//4, h), Image.LANCZOS); p = p.transpose(0) if fl else p; q = np.asarray(p).astype(float); q[..., :3] = q[..., :3]*np.array((.72, .5, .62)); im.alpha_composite(Image.fromarray(q.astype('uint8')), (max(0, x0-10) if not fl else 256-p.width, 176-h))
im.convert('RGB').save('assets/beach.png')
yy, xx = np.mgrid[0:48, 0:64]; w = 2*np.pi/64; edge = 6+3*np.sin(w*xx)+1.5*np.sin(w*3*xx+1); v = np.zeros((48, 64), int); lines = np.sin(w*(2*xx+yy*1.5)+1.5*np.sin(w*(yy*2-xx))); v[yy >= edge] = 1; v[(yy >= edge) & (lines > .3)] = 2; v[(yy >= edge) & (lines > .82)] = 3; v[(yy >= edge) & (yy < edge+4)] = 4; v[(yy >= edge+1) & (yy < edge+2.5)] = 5
t = Image.fromarray(v.astype('uint8'), 'P'); t.putpalette([0, 0, 0, 10, 140, 240, 50, 200, 255, 170, 250, 255, 220, 245, 255, 255, 255, 255]); t.save('assets/tide.png')
F = '../../game-kit/crates/game-kit-native/fonts/outfit-variable.ttf'      # Outfit, SIL OFL
def words(lines):
    o = Image.new('L', (256*4, 48*4)); d = ImageDraw.Draw(o); sizes = {1: 34, 2: 21}[len(lines)]
    for i, l in enumerate(lines):
        s = sizes*4
        while True:
            f = ImageFont.truetype(F, s); f.set_variation_by_axes([800]); w = d.textlength(l, font=f)
            if w < 246*4: break
            s -= 2
        d.text(((1024-w)/2, (24*4 if len(lines) == 1 else (12+23*i)*4)), l, font=f, fill=255, anchor='lm')
    g = np.asarray(o.resize((256, 48), Image.LANCZOS)) > 110; v = np.zeros((48, 256), 'uint8'); fat = np.zeros_like(g)
    for dy in (-1, 0, 1, 2):
        for dx in (-1, 0, 1): fat |= np.roll(np.roll(g, dy, 0), dx, 1)
    v[fat] = 3; v[g] = 1; v[g & ~np.roll(g, 1, 0)] = 2; return v
T = [['AXO NEON'], ['SIXTEEN BITS AND', 'ONE CHIP MORE'], ['MADE WITH', 'CLAUDE'], ['PLAY AXO NEON ON', 'BANANAI.GAMES'], ['SEE YOU SOON!']]
s = Image.fromarray(np.vstack([words(l) for l in T]), 'P'); s.putpalette([0, 0, 0, 255, 200, 80, 255, 255, 255, 60, 20, 90]); s.save('assets/words.png')
