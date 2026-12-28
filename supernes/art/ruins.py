"""The abyss: a near row of ruins and a far one, 512x224 each, from Axo Neon's grey pictures."""
import numpy as np
from PIL import Image
from world_noise import noise
B = Image.open('../../axo-neon/assets/pictures/backdrops.png').convert('RGBA'); K = 'column broken arch temple amphora statue weeds coral crystals ship flag anchor wheel barrels'.split()
def thing(n, h): k = K.index(n); im = B.crop((k % 8*224, k//8*224, k % 8*224+224, k//8*224+224)); im = im.crop(im.getbbox()); return im.resize((round(im.width*h/im.height), h), Image.LANCZOS)
def tint(im, dark, light): a = np.asarray(im).astype(float); g = a[..., :3].mean(-1)/255; lo, hi = np.percentile(g[a[..., 3] > 128], (2, 98)); g = np.clip((g-lo)/(hi-lo), 0, 1)[..., None]; o = np.dstack([np.array(dark)*(1-g)+np.array(light)*g, a[..., 3]]); return Image.fromarray(o.astype('uint8'))
def row(name, items, floor, seed, sand):
    W, H = 512, 224; o = Image.new('RGBA', (W, H)); top = floor+5*noise(256, 3, seed)[0]-3*noise(256, 9, seed)[1]; top = np.tile(top, 2)
    for n, x, h, d, l in items:
        t = tint(thing(n, h), d, l)
        for q in (-W, 0, W): o.alpha_composite(t, (max(0, x+q), int(floor+10-h))) if 0 <= x+q < W else None
        if x+t.width > W: o.alpha_composite(t.crop((W-x, 0, t.width, h)), (0, int(floor+10-h)))
    a = np.asarray(o).copy(); y, x = np.mgrid[0:H, 0:W]; g = np.tile(noise(128, 16, seed+2)*.6+noise(128, 32, seed+3)*.4, (2, 4))[:H]; m = y >= top[None]; s = np.clip(.95-(y > 200)*(floor < 180)*9-(y-top[None])/70+(g-.5)*.7, 0, 1)[..., None]; c = np.array(sand[0])*(1-s)+np.array(sand[1])*s
    a[m, :3] = c[m]; a[m, 3] = 255; e = m & (y < top[None]+2); a[e, :3] = sand[2]; Image.fromarray(a.astype('uint8')).save(f'assets/{name}.png')
S = ((60, 44, 70), (236, 214, 190)); C = ((90, 20, 60), (255, 150, 140)); G = ((16, 60, 70), (120, 240, 170)); Y = ((50, 30, 110), (180, 230, 255))
row('ruins', (('column', 16, 150, *S), ('coral', 74, 62, *C), ('statue', 130, 116, *S), ('weeds', 196, 84, *G), ('broken', 236, 100, *S), ('crystals', 300, 60, *Y), ('arch', 340, 136, *S), ('amphora', 392, 40, *C), ('weeds', 456, 70, *G)), 190, 5, ((70, 40, 80), (232, 190, 150), (255, 232, 200)))
D = ((20, 30, 70), (120, 150, 210)); row('far', tuple((n, x+q, h, *D) for q in (0, 256) for n, x, h in (('temple', 6, 116), ('column', 120, 100), ('broken', 154, 72), ('arch', 186, 92))), 166, 9, ((24, 30, 80), (110, 120, 190), (150, 170, 230)))
