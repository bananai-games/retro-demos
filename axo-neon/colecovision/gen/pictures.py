"""The pictures of assets/, from Axo Neon's own figures (../../../axo-neon/art/frames):
the giant in three greys, the title and the end as the video chip keeps them."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); F = '../../../axo-neon/art/frames/'; FONT = '../../dreamcast/assets/'
PAL = np.array([(0,0,0),(0,0,0),(33,200,66),(94,220,120),(84,85,237),(125,118,252),(212,82,77),(66,235,245),(252,85,84),(255,121,120),(212,193,84),(230,206,128),(33,176,59),(201,91,186),(204,204,204),(255,255,255)], float)
def fig(n, h, flip=0, turn=0):
    a = Image.open(F+n+'.png').convert('RGBA'); a = a.crop(a.getbbox()); a = a.resize((round(a.width*h/a.height), h), Image.LANCZOS)
    if flip: a = a.transpose(0)
    return a.rotate(turn, Image.BICUBIC, expand=True) if turn else a
def giant():
    for k, n in enumerate(('boss-swim0', 'boss-spit')):
        a = fig(n, 56); a = a.resize((min(64, a.width), 56)); o = Image.new('RGBA', (64, 56)); o.paste(a, ((64-a.width)//2, 0)); p = np.array(o).astype(int); g = np.zeros((56, 64), 'uint8')
        for y in range(56):
            for x in range(64):
                r, gg, b, al = p[y, x]; l = (r+gg+b)/3
                if al < 110 or l < 92: continue
                white = l > 185 and max(r, gg, b)-min(r, gg, b) < 75; lamp = r > 190 and gg > 180 and b < 190 and y < 20
                if lamp: g[y, x] = 200
                elif white: g[y, x] = 255
                else: g[y, x] = 120
        Image.fromarray(g).save(f'assets/giant{k}.png')
def sc2(im, path):
    """256 by 192: two colours every eight pixels across, what is left over handed on."""
    a = np.array(im.convert('RGB')).astype(float); err = np.zeros((194, 260, 3)); pat = np.zeros((192, 32), int); col = np.zeros((192, 32), int); seen = np.zeros((192, 256, 3), 'uint8')
    I, J = np.triu_indices(15, 0); I, J = I+1, J+1; W = np.array((.6, 1., .5)); two = np.stack([PAL[I], PAL[J]], 1)                       # pairs, 2, 3
    for y in range(192):
        carry = np.zeros(3)
        for c in range(32):
            t = a[y, c*8:c*8+8]+err[y, c*8+1:c*8+9]; e = np.repeat(carry[None], len(I), 0); tot = np.zeros(len(I)); bits = np.zeros((len(I), 8), int); rest = np.zeros((len(I), 8, 3))
            for x in range(8):
                want = np.clip(t[x]+e*.42, -30, 285); d = (((two-want[:, None])**2)*W).sum(2); k = d.argmin(1); bits[:, x] = k; got = two[np.arange(len(I)), k]; tot += d.min(1)+.35*(((two-a[y, c*8+x])**2)*W).sum(2).min(1); e = want-got; rest[:, x] = e
            b = tot.argmin(); carry = e[b]; pat[y, c] = sum((1-bits[b, x]) << (7-x) for x in range(8)); col[y, c] = I[b] << 4 | J[b]
            for x in range(8): err[y+1, c*8+x+1] += rest[b, x]*.34; err[y+1, c*8+x+2] += rest[b, x]*.08; err[y+1, c*8+x] += rest[b, x]*.12; seen[y, c*8+x] = two[b, bits[b, x]]
    o = bytearray()
    for m in (pat, col):
        for r in range(24):
            for c in range(32): o += bytes(int(v) for v in m[r*8:r*8+8, c])
    open(path, 'wb').write(o); Image.fromarray(seen).resize((768, 576), 0).save('build/'+os.path.basename(path)+'.png')
def sea(stops):
    y = np.linspace(0, len(stops)-1, 192); k = np.minimum(y.astype(int), len(stops)-2); f = (y-k)[:, None]; s = np.array(stops, float); return Image.fromarray(np.repeat((s[k]*(1-f)+s[k+1]*f)[:, None], 256, 1).astype('uint8'))
def put(o, a, x, y, rim=2):
    """With a dark rim, so that it stands out of what is behind it."""
    m = a.split()[3].point(lambda v: 255 if v > 110 else 0); big = Image.new('L', (a.width+8, a.height+8)); big.paste(m, (4, 4)); big = big.filter(ImageFilter.MaxFilter(rim*2+1)); o.paste((0, 0, 0), (x-4, y-4), big); o.paste(a, (x, y), m)
def name(o, text, y, size, a, b):
    f = ImageFont.truetype([FONT+n for n in os.listdir(FONT) if n.lower().startswith('outfit') and n.endswith('.ttf')][0], size)
    try: f.set_variation_by_axes([900])
    except Exception: pass
    m = Image.new('L', (256, 192)); d = ImageDraw.Draw(m); w = d.textlength(text, font=f); d.text(((256-w)/2, y), text, font=f, fill=255); m = m.point(lambda v: 255 if v > 120 else 0); o.paste((0, 0, 0), (0, 0), m.filter(ImageFilter.MaxFilter(7))); o.paste((255, 255, 255), (0, 0), m.filter(ImageFilter.MaxFilter(3)))
    g = np.zeros((192, 256, 3)); bb = m.getbbox()
    for r in range(bb[1], bb[3]): t = (r-bb[1])/(bb[3]-bb[1]); g[r] = np.array(a)*(1-t)+np.array(b)*t
    o.paste(Image.fromarray(g.astype('uint8')), (0, 0), m)
def rays(o, tint):
    a = Image.new('L', (256, 192)); d = ImageDraw.Draw(a)
    for x, w in ((20, 16), (78, 26), (150, 14), (200, 24)): d.polygon([(x, 0), (x+w, 0), (x+w*2-60, 192), (x-60-w//2, 192)], fill=70)
    o.paste(tint, (0, 0), a.filter(ImageFilter.GaussianBlur(3)))
def title():
    o = sea([(66, 210, 240), (70, 110, 240), (60, 60, 190), (10, 10, 60), (0, 0, 0)]); rays(o, (120, 240, 250))
    put(o, fig('boss-spit', 104), 138, 50); put(o, fig('crab-calm0', 46), 92, 120); put(o, fig('one-jump', 92), 12, 70)
    name(o, 'AXO NEON', 2, 46, (255, 130, 200), (255, 210, 90)); d = ImageDraw.Draw(o); d.rectangle((0, 168, 255, 191), fill=(0, 0, 0)); sc2(o, 'assets/title.sc2')
def end():
    o = sea([(252, 120, 120), (255, 170, 110), (230, 206, 128), (70, 110, 240), (20, 20, 90), (0, 0, 0)]); d = ImageDraw.Draw(o); d.ellipse((88, 34, 168, 114), fill=(255, 235, 150))
    for x, n, h in ((6, 'one-jump', 84), (176, 'four-jump', 84), (62, 'fruit-grapes', 34), (160, 'fruit-orange', 30), (118, 'fruit-banana', 30)):
        y = 70 if h > 50 else 44
        if os.path.exists(F+n+'.png'): put(o, fig(n, h, flip=n.startswith('four')), x, y)
    put(o, fig('boss-sad', 80), 84, 84); d.rectangle((0, 168, 255, 191), fill=(0, 0, 0)); d.rectangle((0, 0, 255, 31), fill=(0, 0, 0)); sc2(o, 'assets/end.sc2')
def logo():
    """The maker's, from the site's own banner, in one colour: the blue is the chip's."""
    a = Image.open('../../../bananai/public/assets/brand/youtube-banner.png').convert('RGB'); b = a.crop((332, 426, 632, 726)).resize((88, 88), Image.LANCZOS); p = np.array(b).astype(int); o = p[:, :, 0] > 175
    ins = p[:, :, 2] > 140
    for y in range(88):
        for x in range(88):
            i, j = min(x//8, 10-x//8), min(y//8, 10-y//8)
            if i*j == 0 and i+j < 3: o[y, x] = ins[y, x]                 # in the tiles of the round corners: the blue, over black
    Image.fromarray((o*255).astype('uint8')).save('assets/logo.png')
    c = a.crop((690, 470, 1722, 596)); c = c.resize((200, round(200*c.height/c.width)), Image.LANCZOS).convert('L').point(lambda v: 255 if v > 135 else 0); m = Image.new('L', (208, 32)); m.paste(c, (4, 4)); m.save('assets/maker.png')
if __name__ == '__main__': giant(); title(); end(); logo()
