"""The rest of the cast, from Axo Neon's own sheets, and what is drawn for the other scenes: into assets/pictures/."""
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
from paint import half, save, P, raw
AXO = '../../axo-neon/assets/pictures/'; names = [l.split()[0] for l in open(AXO+'sprites.txt') if l.strip()]; tn = [l.split()[0] for l in open(AXO+'things.txt') if l.strip()]
sheet = {f: Image.open(AXO+f+'.png').convert('RGBA') for f in ('sprites', 'things', 'kingcrab', 'kraken', 'backdrops')}
def cell(n):
    if n in names: k = names.index(n); return sheet['sprites'].crop((k % 8*192, k//8*192, k % 8*192+192, k//8*192+192))
    k = tn.index(n); return sheet['things'].crop((k % 8*128, k//8*128, k % 8*128+128, k//8*128+128))
def fits(im, w, h=None, foot=True): h = h or w; b = im.crop(im.getbbox()); k = min(w/b.width, h/b.height); s = half(b, k); o = Image.new('RGBA', (w, h)); o.paste(s, ((w-s.width)//2, h-s.height if foot else (h-s.height)//2)); return o
def pair(a, b, w, out):      # two pictures of one movement: the same crop, the same size
    I = [cell(a), cell(b)]; q = [i.getbbox() for i in I]; bb = (min(v[0] for v in q), min(v[1] for v in q), max(v[2] for v in q), max(v[3] for v in q)); k = min(w/(bb[2]-bb[0]), w/(bb[3]-bb[1]))
    for n, i in zip(out, I): s = half(i.crop(bb), k); o = Image.new('RGBA', (w, w)); o.paste(s, ((w-s.width)//2, w-s.height)); save(n, o)
CAST = 'jelly puffer octopus cuttle star crab hermit urchin'.split(); THINGS = 'burger clock umbrella3 chest shoe fishbone donut lamp'.split()
def tint(im, dark, light): a = np.asarray(im).astype(float); g = (a[..., :3].mean(-1, keepdims=True)/255-.3)/.6; a[..., :3] = np.clip(np.array(dark)*(1-g)+np.array(light)*g, 0, 255); return Image.fromarray(a.astype('uint8'))
def arena():
    """An arena among ruins, 448 x 240; above it the console's own colours show."""
    W, H = 448, 240; o = Image.new('RGBA', (W, H)); B = sheet['backdrops']; piece = lambda i: B.crop((i % 8*224, i//8*224, i % 8*224+224, i//8*224+224)); r = np.random.default_rng(3)
    def put(i, x, foot, k, d, l): s = piece(i); s = s.crop(s.getbbox()); s = tint(half(s, k), d, l); o.alpha_composite(s, (int(x-s.width/2), int(foot-s.height)))
    for x, i, k in ((60, 5, .7), (388, 3, .75), (224, 2, 1.0)): put(i, x, 150, k, (40, 24, 110), (120, 80, 200))
    for x, i in ((20, 0), (120, 0), (328, 0), (430, 0)): put(i, x, 160, .8, (30, 40, 120), (110, 190, 240))
    d = ImageDraw.Draw(o)
    for row, (y, k) in enumerate(((150, 38), (166, 44))):      # the public
        for i in range(13): n = (CAST+['two-stand', 'three-stand', 'four-stand'])[int(r.integers(0, 11))]; s = fits(cell(n if '-' in n else n+f'-calm{i % 2}'), k); a = np.asarray(s).astype(float); a[..., :3] *= (.5, .75)[row]; s = Image.fromarray(a.astype('uint8')); o.alpha_composite(s, (int(i*36-10+row*18), y-k+int(r.integers(-4, 5))))
    d.rectangle((0, 160, W, 172), fill=(60, 26, 110, 255)); d.rectangle((0, 160, W, 162), fill=(255, 60, 170, 255)); d.rectangle((0, 170, W, 171), fill=(30, 230, 255, 255))
    for y in range(172, H):      # the boards, running away from us
        t = (y-172)/(H-172); base = np.array((92, 44, 140))*(1-t)+np.array((214, 110, 150))*t
        for x in range(W): u = (x-W/2)/(1+t*1.5); f = (u/22) % 1; c = base*(.62 if f < .06/(1+t) else 1.12 if f < .16 else 1-.08*(int(u//22) % 3)); o.putpixel((x, y), (*[int(min(255, v)) for v in c], 255))
    for x in range(14, W, 84):
        for q, c in ((9, (90, 40, 150)), (6, (255, 200, 80)), (3, (255, 255, 230))): d.ellipse((x-q, 166-q, x+q, 166+q), fill=(*c, 255))
    save('arena', o)
def deck():
    W, H = 352, 64; o = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(o)
    for x in range(0, W, 32):
        d.rectangle((x, 6, x+31, H), fill=(70, 34, 130, 255)); d.rectangle((x, 6, x+15, 26), fill=(96, 48, 160, 255)); d.rectangle((x+16, 27, x+31, H), fill=(54, 24, 108, 255)); d.line((x, 26, x+31, 26), fill=(40, 16, 90, 255)); d.ellipse((x+11, 36, x+20, 45), fill=(255, 210, 90, 255)); d.ellipse((x+13, 38, x+17, 42), fill=(255, 255, 220, 255))
    d.rectangle((0, 0, W, 3), fill=(60, 230, 255, 255)); d.rectangle((0, 4, W, 6), fill=(20, 110, 200, 255)); save('deck', o)
if __name__ == '__main__':
    for n in CAST: pair(n+'-calm0', n+'-calm1', 64, (n+'0', n+'1'))
    for w in ('one', 'two', 'three', 'four'): pair(w+'-walk1', w+'-walk2', 64, (w+'0', w+'1'))
    for n in THINGS: save('t-'+n, fits(cell(n), 64, foot=False))
    save('cup', fits(cell('cup'), 64)); save('crown', fits(cell('crown'), 64)); save('spark', fits(cell('star'), 64, foot=False))
    for p in ('stand', 'walk1', 'walk2', 'jump', 'blow', 'hurt', 'fall'): save('f-'+p, half(cell('one-'+p), .75))
    for i, n in enumerate(('a', 'b', 'up', 'sad')): save('king-'+n, half(sheet['kingcrab'].crop((i*480, 0, i*480+480, 480))))
    for i in (0, 1): save(f'kraken{i}', half(sheet['kraken'].crop((i*480, 0, i*480+480, 480)), 1/3)); save(f'king-far{i}', half(sheet['kingcrab'].crop((i*480, 0, i*480+480, 480)), 1/3))
    save('far-sad', half(raw('giant-sad'), .25)); g = raw('gum')
    for w in (96, 64, 48, 32, 16): save(f'gum{w}', half(g, w/192))
    for i in (0, 1): save(f'back{i}', half(raw(f'back{i}'), .375))
    arena(); deck(); y, x = np.mgrid[0:192, 0:192]-95.5; d = np.hypot(x, y)/94; a = np.zeros((192, 192, 4), 'uint8'); g = np.clip((np.hypot(x+40, y+46)/150)[..., None], 0, 1); a[..., :3] = np.array((200, 240, 255))*(1-g)+np.array((90, 120, 255))*g
    grain = np.tile(np.array(((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5)))/16., (48, 48)); a[..., 3] = np.where((d < 1) & ((d > .945) | (grain+.04 < np.clip((d-.62)/.33, 0, 1)**1.6*.9)), 255, 0)      # seen through: only its edge is there
    for u, v, p, q, w in ((-38, -46, 24, 13, -.8), (44, 50, 12, 6, -.8)): c, s = np.cos(w), np.sin(w); m = (((x-u)*c+(y-v)*s)/p)**2+((-(x-u)*s+(y-v)*c)/q)**2 < 1; a[m] = 255
    a[(d > .975) & (d < 1)] = (40, 40, 130, 255); save('great', Image.fromarray(a))
    y, x = np.mgrid[0:64, 0:64]-31.5; d = np.hypot(x, y)/30; L = np.clip(1.05-np.hypot(x+9, y+9)/38, 0, 1); a = np.where(d < 1, np.clip((L*14).astype(int)+1, 1, 14), 0); a[np.hypot(x+11, y+12) < 6] = 15; Image.fromarray(a[2::4, 2::4].astype('uint8'), 'L').save(P+'ball.png')
