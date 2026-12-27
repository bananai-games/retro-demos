"""Paints assets/: the far water, the reef, the sea floor, and Axo Neon's
axolotl and anglerfish brought down to three colours a palette."""
import numpy as np
from PIL import Image, ImageDraw
from nes import RGB, save, BAYER
AXO = '../../axo-neon/assets/pictures/'
rng = np.random.default_rng(5)
WATER, PINK, GREEN, FLOOR = (0x01, 0x11, 0x21), (0x04, 0x15, 0x35), (0x0c, 0x1c, 0x3c), (0x03, 0x13, 0x2c)
VIOLET, FIN = (0x03, 0x23, 0x30), (0x03, 0x14, 0x35)
def bayer(h, w): return np.tile(BAYER, (h//4+1, w//4+1))[:h, :w]
def far():
    h, w = 64, 256; y, x = np.mgrid[0:h, 0:w]
    light = 3.0*(1-y/46)**1.0
    for c, k, wide in ((20, .7, 9), (75, .9, 16), (128, .6, 7), (170, .8, 13), (225, .75, 10)):
        d = (x-y*k-c+128) % w-128; light = light+1.1*np.exp(-(d/(wide*(1+y/50)))**2)*np.clip(1-y/64, 0, 1)
    v = np.clip(np.floor(light+bayer(h, w)-.35), 0, 3).astype(int)
    # Spires against the light, with a lit side.
    top = np.full(w, 64.)
    for c, r, t in ((10, 16, 22), (34, 11, 36), (62, 20, 30), (96, 9, 14), (108, 14, 34), (142, 24, 38), (170, 10, 20), (184, 15, 32), (216, 18, 26), (238, 9, 38)):
        d = np.abs((np.arange(w)-c+128) % w-128)/r; top = np.minimum(top, t+(d**1.6)*26)
    top = np.round(top+np.sin(np.arange(w)*2*np.pi*9/256)*2+np.sin(np.arange(w)*2*np.pi*21/256)*1.5)
    ground = y >= top; v[ground] = 0
    rim = ground & (y < top+2) & (np.roll(top, 1)[None] > top[None]-.5); v[rim] = 2
    v[(y >= 58) & ~rim] = 0
    save('far', v, (0x0f, WATER))
def reef():
    h, w, Z = 128, 256, 4; out = np.zeros((h, w), int)
    def plant(x0, wide, pal, draw):
        tone = np.zeros((h, wide), int)
        for level, (grow, shift) in enumerate(((1.0, 0), (.62, -.6), (.22, -1.3)), 1):
            im = Image.new('L', (wide*Z, h*Z)); draw(ImageDraw.Draw(im), grow, shift*Z, wide*Z); a = np.asarray(im.resize((wide, h), Image.BOX)) > 110; tone[a] = level
        cell = out[:, x0:x0+wide]; cell[tone > 0] = tone[tone > 0]+4*pal
    def fan(seed, height, spread=.42, thick=7):
        def draw(d, grow, sh, W):
            r = np.random.default_rng(seed)
            def limb(x, y, a, l, t):
                x2, y2 = x+np.sin(a)*l, y-np.cos(a)*l; t2 = t*grow
                d.line((x+sh, y+sh, x2+sh, y2+sh), fill=255, width=max(1, int(t2))); d.ellipse((x2+sh-t2/2, y2+sh-t2/2, x2+sh+t2/2, y2+sh+t2/2), fill=255)
                if l > 7*Z: [limb(x2, y2, a+s*spread*r.uniform(.6, 1.2), l*r.uniform(.68, .84), max(t*.76, 3.4*Z)) for s in (-1, 1)]
                else: b = 2.6*Z*grow; d.ellipse((x2+sh-b, y2+sh-b, x2+sh+b, y2+sh+b), fill=255)
            limb(W/2, h*Z+4, 0, height*Z*.3, thick*Z)
        return draw
    def tubes(seed, height):
        def draw(d, grow, sh, W):
            r = np.random.default_rng(seed); n = W//(11*Z)
            for i in range(n):
                cx = (i+.5)*W/n; t = h*Z-height*Z*r.uniform(.55, 1); b = 5.2*Z*grow
                d.rounded_rectangle((cx-b+sh, t+sh, cx+b+sh, h*Z+20), radius=b, fill=255)
        return draw
    def kelp(seed, height):
        def draw(d, grow, sh, W):
            r = np.random.default_rng(seed); n = max(1, W//(14*Z))
            for i in range(n):
                cx, top, ph = (i+.5)*W/n, height*r.uniform(.7, 1), r.uniform(0, 6)
                for k in range(int(top)):
                    X = cx+np.sin(k*.1+ph)*4*Z*k/top; Y = (h-k)*Z; b = 1.8*Z*grow; d.ellipse((X-b+sh, Y-b, X+b+sh, Y+b), fill=255)
                    if k % 9 == 4 and k < top-4: s = 1 if k % 18 > 9 else -1; q = 3.6*Z*grow; d.ellipse((X+s*4*Z-q+sh, Y-q*.6-3*Z, X+s*4*Z+q+sh, Y+q*.6-3*Z), fill=255)
        return draw
    for x0, wide, pal, draw in ((0, 48, 1, fan(3, 78, .36)), (48, 32, 2, tubes(1, 44)), (80, 32, 2, kelp(2, 104)), (112, 64, 1, fan(8, 98, .34, 8)), (176, 32, 2, tubes(6, 60)), (208, 48, 1, fan(12, 62, .42))): plant(x0, wide, pal, draw)
    save('reef', out, (0x0f, WATER, PINK, GREEN))
def floor():
    h, w = 48, 512; out = np.zeros((h, w), int); B = bayer(h, w)
    for y in range(h):
        p = 32+y; z = 2600/(y+14); x = np.arange(w)-128; u = x/p; cell = (np.floor(u*2)+np.floor(z/26)) % 2; edge = np.minimum((u*2) % 1, 1-(u*2) % 1)*p/2
        depth = np.clip(y/30, 0, 1); lit = np.where(cell == 0, .55+1.1*depth, .15+.55*depth); v = np.floor(lit+B[y]).astype(int); v = np.clip(v, 0, 2)
        line = (edge < .5+y/60) | (np.floor(z/26) != np.floor((2600/(y+13))/26)); v[line] = 3 if y > 1 else 2; out[y] = v
    out[:, 336:] = 0
    save('floor', out+12*(out > 0), (0x0f, WATER, PINK, GREEN, FLOOR))
def fit(rgb, mask, pals, cw, ch, back=(0, 0, 0)):
    """The best palette for each cell, the nearest colour for each point."""
    h, w = mask.shape; out = np.zeros((h, w), int)
    for y in range(0, h, ch):
        for x in range(0, w, cw):
            q, m = rgb[y:y+ch, x:x+cw], mask[y:y+ch, x:x+cw]
            if not m.any(): continue
            best = None
            for i, p in enumerate(pals):
                c = RGB[list(p)]; d = ((q[..., None, :]-c)**2*(1, 1.3, .9)).sum(-1); e = d.min(-1)[m].sum()
                if best is None or e < best[0]: best = (e, np.where(m, d.argmin(-1)+1+4*i, 0))
            out[y:y+ch, x:x+cw] = best[1]
    return out
def small(im, size): a = np.asarray(im.resize(size, Image.LANCZOS), float); return a[..., :3], a[..., 3] > 120
def axolotl():
    names = [l.split()[0] for l in open(AXO+'sprites.txt') if l.strip()]; sheet = Image.open(AXO+'sprites.png').convert('RGBA'); fr = []
    for n, turn, up in (('one-walk1', -24, 0), ('one-jump', -20, 1), ('one-walk2', -24, 0), ('one-fall', -30, -1), ('one-hurt', -16, 0)):
        k = names.index(n); im = sheet.crop((k % 8*192, k//8*192, k % 8*192+192, k//8*192+192)); im = Image.fromarray((np.asarray(im)).astype('uint8')).rotate(turn, Image.BICUBIC, center=(96, 100))
        rgb, m = small(im.crop((8, 8, 184, 184)), (48, 48)); fr.append(np.roll(fit(rgb, m, ((0x0f, 0x25, 0x30), (0x0f, 0x15, 0x25)), 8, 16), 0, 0))
    save('axolotl', np.hstack(fr), (0x0f, (0x0f, 0x25, 0x30), (0x0f, 0x15, 0x25)))
def giant():
    sheet = Image.open(AXO+'boss.png').convert('RGBA'); boxes = [sheet.crop((k*480, 0, k*480+480, 480)).getbbox() for k in range(3)]
    x0, y0, x1, y1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes); k = max((x1-x0)/136, (y1-y0)/128); print('giant', x1-x0, y1-y0, k)
    # The palettes change every 16 dots: of the places it could stand, the one
    # where fins and body share fewest of those squares.
    def at(dx, dy):
        fr, bad = [], 0
        for n in range(3):
            im = sheet.crop((n*480, 0, n*480+480, 480)).crop((int(x0-dx*k), int(y0-dy*k), int(x0-dx*k)+int(144*k), int(y0-dy*k)+int(128*k))); rgb, m = small(im, (144, 128)); m &= rgb.sum(-1) >= 175
            v = fit(rgb, m, ((0x03, 0x13, 0x30), (0x03, 0x14, 0x25)), 16, 16); c = RGB[[0x0f, 0x03, 0x13, 0x30, 0x0f, 0x03, 0x14, 0x25]]; bad += (((rgb-c[v])**2).sum(-1)*m).sum(); v[v > 0] += 4; fr.append(v)
        return bad, dx, dy, fr
    bad, dx, dy, fr = min((at(dx, dy) for dx in range(0, 9) for dy in (0, 1)), key=lambda q: q[0]); print('giant stands at', dx, dy)
    save('giant', np.hstack(fr), (0x0f, WATER, VIOLET, FIN))
def bits():
    """Lamp, its glow, twice, 32x32; three bubbles and a speck, 16x16."""
    y, x = np.mgrid[0:16, 0:16]-7.5; d = np.hypot(x, y); B = np.tile(BAYER, (4, 4)); cells = []
    Y, X = np.mgrid[0:32, 0:32]-15.5; D = np.hypot(X, Y); BB = np.tile(BAYER, (8, 8))
    for far in (14, 16): cells.append(np.where((D > 9.5) & (BB < ((far-D)/(far-9.5))**1.2), np.where(D < 11.5, 1, 3), 0)+np.where(D < 4+(far-14)/2, 1, 0))
    for r in (6.6, 4.4, 2.6):
        q = np.where(np.abs(d-r) < .62, 2, 0); q[(np.hypot(x+r*.4, y+r*.4) < r*.24)] = 3; q[(np.abs(d-r+1.2) < .5) & (x+y > r*.6)] = 1; cells.append(q)
    cells.append(np.where(d < 1, 2, 0)); v = np.hstack([cells[0], cells[1], np.vstack([np.hstack(cells[2:]), np.zeros((16, 64), int)])]); v[:, 64:] += 4*(v[:, 64:] > 0)
    save('bits', v, (0x0f, (0x28, 0x30, 0x17), (0x11, 0x21, 0x30)))
if __name__ == '__main__': far(); reef(); floor(); axolotl(); giant(); bits()
