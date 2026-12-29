"""build/raw/ (art/render.py) and a little drawing of its own into assets/pictures/: the
pictures as the cartridge wants them, before they are cut into tiles and colours."""
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
P = 'assets/pictures/'
def raw(n): return Image.open(f'build/raw/{n}.png').convert('RGBA')
def half(im, k=.5):      # smaller, with the edges' own colour kept
    a = np.asarray(im).astype(float); a[..., :3] *= a[..., 3:]/255; c = [Image.fromarray(a[..., i].astype('float32')).resize((round(im.width*k), round(im.height*k)), Image.LANCZOS) for i in range(4)]; b = np.dstack([np.asarray(q) for q in c]); al = np.clip(b[..., 3:], 1, 255); b[..., :3] = b[..., :3]*255/al
    return Image.fromarray(np.clip(b, 0, 255).astype('uint8'))
def save(n, im, tall=None): im.save(P+n+'.png', optimize=True)
def group(names, w, h):      # one crop and one size for all the pictures of a movement
    I = [raw(n) for n in names]; B = [i.getchannel('A').point(lambda v: 255*(v > 40)).getbbox() for i in I]; b = (min(q[0] for q in B), min(q[1] for q in B), max(q[2] for q in B), max(q[3] for q in B)); k = min(w/(b[2]-b[0]), h/(b[3]-b[1]))
    for n, i in zip(names, I): s = half(i.crop(b), k); o = Image.new('RGBA', (w, h)); o.paste(s, ((w-s.width)//2, (h-s.height)//2)); save(n, o)
def city(seed=4):
    """Far towers, one behind the other, in the haze."""
    W, H = 320, 240; r = np.random.default_rng(seed); o = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(o)
    for lay, (n, lo, hi, col, lit) in enumerate(((13, 150, 226, (58, 44, 140), .10), (11, 100, 175, (42, 30, 112), .22), (10, 50, 120, (27, 19, 82), .36))):
        for i in range(n):
            w = int(r.integers(18, 34)); x = int((i+.5)*W/n-w/2+r.integers(-6, 7)); h = int(r.integers(lo, hi)); y = H-h; k = int(r.integers(0, 3)); hi_ = tuple(min(255, int(v*1.35)+8) for v in col)
            d.rectangle((x, y, x+w, H), fill=(*col, 255)); d.rectangle((x, y, x+2, H), fill=(*hi_, 255))
            if k == 0: d.pieslice((x, y-w//2, x+w, y+w//2), 180, 360, fill=(*hi_, 255))
            elif k == 1: d.polygon([(x-3, y), (x+w+3, y), (x+w//2, y-14)], fill=(*hi_, 255))
            else: d.rectangle((x+w//2-1, y-16, x+w//2, y), fill=(*hi_, 255)); d.rectangle((x+w//2-1, y-17, x+w//2, y-16), fill=(255, 90, 120, 255))
            for yy in range(y+7, H-4, 7):
                for xx in range(x+5, x+w-4, 5):
                    if r.random() < lit: d.rectangle((xx, yy, xx+1, yy+2), fill=(*[(70, 210, 255), (255, 120, 200), (255, 220, 120)][int(r.integers(0, 3))], 255))
    save('city', o)
def floor():
    """The street: a colour's number says how far along its square a dot is, 1 to 15, and the colours turn."""
    W, H = 320, 112; y, x = np.mgrid[0:H, 0:W]; z = 110/(y+3.5); along = z*2/1.2; lane = np.floor((x-159.5)*z/110/.42).astype(int); p = np.floor((along+(lane & 1)*.5) % 1*15).astype(int)+1
    im = Image.fromarray(p.astype('uint8'), 'P'); im.putpalette([v for i in range(16) for v in (i*17,)*3]); im.save(P+'floor.png')
def bubbles():
    for n, w in (('bubble-big', 32), ('bubble', 16)):
        q = w*4; y, x = np.mgrid[0:q, 0:q]-(q-1)/2; d = np.hypot(x, y)/(q/2-3); a = np.zeros((q, q, 4)); e = np.clip(d, 0, 1)**5; a[..., :3] = np.array((60, 120, 255))*(1-e[..., None])+np.array((190, 245, 255))*e[..., None]
        a[..., 3] = ((d < 1) & (d > .80))*255; h = np.hypot(x/q+.17, y/q+.19) < .10; a[h] = (255, 255, 255, 255); h = np.hypot(x/q-.2, y/q-.2) < .045; a[h] = (255, 150, 220, 255); save(n, half(Image.fromarray(a.astype('uint8')), .25))
def metal():
    """The letters' grey becomes sky, horizon and sand, as on the cabinets of the time."""
    S = [(0, (20, 40, 190)), (.18, (40, 150, 255)), (.40, (210, 250, 255)), (.49, (255, 255, 255)), (.50, (90, 10, 90)), (.62, (255, 30, 140)), (.82, (255, 170, 60)), (1, (255, 250, 170))]
    for c in 'AXONEFIHTKRDUG1':
        i = half(raw('letter-'+c)); a = np.asarray(i).astype(float); L = a[..., :3].mean(-1)/255; b = np.where(a[..., 3] > 128)[0]; t = np.clip((np.arange(i.height)-b.min()-4)/(b.max()-b.min()-8), 0, 1); col = np.stack([np.interp(t, [s[0] for s in S], [s[1][j] for s in S]) for j in range(3)], -1)[:, None]
        o = np.where(L[..., None] > .3, col*np.clip(.55+L[..., None]*.6, 0, 1.15)+np.clip(L[..., None]-.86, 0, 1)*500, np.array((30, 10, 70))); a[..., :3] = np.clip(o, 0, 255); save('letter-'+c, Image.fromarray(a.astype('uint8')))
if __name__ == '__main__':
    group(['dive0', 'dive1'], 96, 96); group(['flee0', 'flee1'], 192, 192); group(['ride0', 'ride1'], 96, 96); city(); floor(); bubbles(); metal()
    for n in ('shut', 'open', 'gape', 'sad'): save('giant-'+n, half(raw('giant-'+n)))
    for n in ('shut', 'open'): save('far-'+n, half(raw('giant-'+n), .25))
    for n in (0, 1): save(f'run{n}', half(Image.open(P+f'flee{n}.png')))
    for n in ('block', 'jelly', 'sign'): t = half(raw('tower-'+n)); save(f'tower-{n}-top', t.crop((0, 0, 96, 240))); save(f'tower-{n}-body', t.crop((0, 240, 96, 480)))
    for n in ('jaw-up', 'jaw-low'): save(n, half(raw(n)).crop((8, 0, 328, 160)))
