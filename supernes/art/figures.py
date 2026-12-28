"""The cast, from Axo Neon's own pictures, at the sizes the scenes want: assets/figures/."""
import numpy as np, math
from PIL import Image, ImageDraw
AXO = '../../axo-neon/assets/pictures/'
names = [l.split()[0] for l in open(AXO+'sprites.txt') if l.strip()]; tn = [l.split()[0] for l in open(AXO+'things.txt') if l.strip()]
S = Image.open(AXO+'sprites.png').convert('RGBA'); T = Image.open(AXO+'things.png').convert('RGBA')
def cell(n):
    if n in names: k = names.index(n); return S.crop((k % 8*192, k//8*192, k % 8*192+192, k//8*192+192))
    k = tn.index(n); return T.crop((k % 8*128, k//8*128, k % 8*128+128, k//8*128+128))
def small(im, w, h=None):      # as large as fits
    im = im.crop(im.getbbox()); k = min(w/im.width, (h or w)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS); o = Image.new('RGBA', (w, h or w)); o.alpha_composite(im, ((w-im.width)//2, (h or w)-im.height)); return o
def save(n, im): im.save(f'assets/figures/{n}.png')
def ring(n, w=48):
    im = cell(n); im = im.crop(im.getbbox()); im = im.resize((int(im.width*200/im.height), 200), Image.LANCZOS); o = Image.new('RGBA', (256, 256)); d = ImageDraw.Draw(o)
    d.ellipse((4, 184, 252, 250), fill=(150, 20, 60, 255)); d.ellipse((4, 176, 252, 240), fill=(255, 84, 112, 255))
    for a in range(0, 360, 60): d.pieslice((4, 176, 252, 240), a, a+30, fill=(255, 250, 240, 255))
    o.alpha_composite(im, (128-im.width//2, 6)); f = Image.new('RGBA', (256, 256)); d = ImageDraw.Draw(f); d.chord((4, 176, 252, 240), 0, 180, fill=(255, 84, 112, 255))
    for a in range(0, 180, 60): d.pieslice((4, 176, 252, 240), a, a+30, fill=(255, 250, 240, 255))
    d.ellipse((60, 186, 196, 214), fill=(0, 0, 0, 0)); m = np.asarray(f).copy(); m[:208] = 0; o.alpha_composite(Image.fromarray(m)); return o.resize((w, w), Image.LANCZOS)
def glow(w, r, col, core=(255, 255, 255)):
    y, x = np.mgrid[0:w, 0:w]-(w-1)/2; d = np.hypot(x, y); a = np.zeros((w, w, 4)); t = np.clip(1-d/r, 0, 1)[..., None]; a[..., :3] = np.array(col)*(1-t)+np.array(core)*t; a[..., 3] = (d < r)*255; return Image.fromarray(a.astype('uint8'))
def moon(w=48):
    y, x = np.mgrid[0:w, 0:w]-(w-1)/2; r = w/2-1; d = np.hypot(x, y); sh = np.clip(.5-(x+y)/r*.35, 0, 1)
    for cx, cy, q in ((-6, -8, 6), (8, 3, 5), (-3, 11, 4), (12, -10, 3), (-14, 3, 3)): k = np.hypot(x-cx, y-cy) < q; sh[k] *= .8
    a = np.zeros((w, w, 4)); a[..., :3] = np.array((120, 110, 190))*(1-sh[..., None])+np.array((255, 250, 225))*sh[..., None]; a[..., 3] = (d < r)*255; return Image.fromarray(a.astype('uint8'))
def star(w, r):
    y, x = np.mgrid[0:w, 0:w]-(w-1)/2; d = np.abs(x)**.6+np.abs(y)**.6; a = np.zeros((w, w, 4)); a[..., :3] = (255, 250, 220); a[..., 3] = (d < r**.6)*255; return Image.fromarray(a.astype('uint8'))
if __name__ == '__main__':
    for who in ('one', 'two', 'three', 'four'):
        save(f'{who}-ring0', ring(who+'-stand')); save(f'{who}-ring1', ring(who+'-jump'))
        for p in ('walk1', 'walk2', 'jump', 'stand', 'blow'): save(f'{who}-{p}', small(cell(f'{who}-{p}'), 48))
    save('moon', moon())
    for i, r in enumerate((2, 4.5, 8)): save(f'spark{i}', star(16, r))
    # the flight: the two under their umbrellas, palms and a lighthouse near and far, the kraken
    for who, u in (('one', 'umbrella2'), ('two', 'umbrella5')):
        for i, p in enumerate(('jump', 'fall')):
            o = Image.new('RGBA', (64, 80)); o.alpha_composite(small(cell(u), 44), (12, 0)); o.alpha_composite(small(cell(f'{who}-{p}'), 44), (6, 36)); save(f'{who}-fly{i}', o)
    def palm():
        o = Image.new('RGBA', (192, 256)); d = ImageDraw.Draw(o); r = np.random.default_rng(2)
        for y in range(80, 250): x = 96+26*math.sin((y-80)/170*1.5); w = 7+(y-80)/26; d.line((x-w, y, x+w, y), fill=(150, 96, 52, 255) if y//9 % 2 else (118, 70, 40, 255)); d.line((x-w, y, x-w*.3, y), fill=(196, 140, 84, 255))
        for a, l in ((200, 88), (160, 84), (232, 78), (308, 78), (340, 88), (20, 84), (268, 60), (180, 70), (0, 70)):
            for k in range(14):
                t = k/13; x = 98+math.cos(math.radians(a))*l*t; y = 80+math.sin(math.radians(a))*l*t*.6+58*t*t; q = 15*(1-t*.7); c = (54, 170+int(40*(1-t)), 70, 255) if a > 180 else (24, 120, 60, 255); d.polygon([(x-q*.5, y-q*.4), (x+q*.5, y-q*.4), (x+q*.2, y+q*1.4), (x-q*.6, y+q*1.2)], fill=c)
        for x, y in ((88, 92), (104, 96), (96, 102)): d.ellipse((x-7, y-7, x+7, y+7), fill=(120, 70, 30, 255)); d.ellipse((x-4, y-5, x, y-1), fill=(200, 150, 90, 255))
        return o
    p = palm(); p.save('assets/palm.png')
    for i, h in enumerate((62, 44, 30, 20, 12)): save(f'palm{i}', small(p, -(-round(h*.8)//16)*16 if h > 16 else 16, -(-h//16)*16))
    def tower():
        o = Image.new('RGBA', (96, 256)); d = ImageDraw.Draw(o)
        for y in range(50, 252): w = 17+(y-50)/9.5; c = np.array((232, 60, 60) if (y//29) % 2 else (250, 246, 240)); [d.line((48-w+j*w/8, y, 48-w+(j+1)*w/8, y), fill=(*(int(v*(1.05-abs(j-5)/15)) if v*(1.05-abs(j-5)/15) < 255 else 255 for v in c), 255)) for j in range(16)]
        d.rectangle((32, 24, 64, 50), fill=(255, 230, 110, 255)); d.rectangle((26, 46, 70, 52), fill=(60, 60, 90, 255)); d.polygon([(28, 24), (68, 24), (48, 4)], fill=(200, 40, 50, 255)); return o
    t = tower()
    for i, (w, h) in enumerate(((32, 64), (16, 44), (16, 26))): save(f'tower{i}', small(t, w, -(-h//16)*16))
    K = Image.open(AXO+'kraken.png').convert('RGBA')
    for i in (0, 1): save(f'kraken{i}', small(K.crop((i*480, 0, i*480+480, 480)), 96))
    save('kraken-far', small(K.crop((0, 0, 480, 480)), 48))
    # the abyss
    A = Image.open(AXO+'boss.png').convert('RGBA')
    for i, k in enumerate((0, 2)): save(f'angler{i}', small(A.crop((k*480, 0, k*480+480, 480)), 96))
    for n in ('jelly-calm0', 'crab-calm0', 'octopus-calm0', 'cuttle-calm0', 'urchin-calm0', 'puffer-calm0'): save(n[:-6], small(cell(n), 32))
    e = Image.new('RGBA', (128, 128)); d = ImageDraw.Draw(e)
    for x in (34, 94): d.ellipse((x-24, 40, x+24, 100), fill=(255, 240, 120, 255)); d.ellipse((x-7, 52, x+7, 92), fill=(30, 10, 40, 255))
    save('eyes', e.resize((16, 16), Image.LANCZOS))
    # the valley: the two on a manta of cushions, gems near and far, passers-by
    for i, w in enumerate((32, 24, 16, 8)):
        for k in (1, 3): save(f'gem{k}-{i}', small(cell(f'gem{k}'), w, 32 if w > 16 else 16))
    for n in ('jelly-calm0', 'puffer-calm0'): save(n[:-6]+'-small', small(cell(n), 16))
    # the parade
    for n in 'crab hermit urchin octopus puffer jelly star cuttle'.split(): save(n+'-walk', small(cell(n+'-calm0'), 32))
