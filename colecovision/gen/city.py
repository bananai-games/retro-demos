"""A city at night in the rain, painted by numbers: 256x152, and what may change in it."""
from common import *
H = 152
def paint():
    rng = np.random.default_rng(5); im = Image.new('L', (256, H), 0); d = ImageDraw.Draw(im)
    def r(x, y, w, h, c): d.rectangle([x, y, x+w-1, y+h-1], fill=c)
    # the moon, and far towers against the glow
    d.ellipse([150, 10, 205, 65], fill=15)
    for x, y, q in ((165, 24, 6), (186, 40, 8), (170, 50, 4), (190, 20, 3)): d.ellipse([x-q, y-q, x+q, y+q], fill=14)
    x = 0
    while x < 256:
        w = int(rng.choice([16, 24, 24, 32])); h = int(rng.integers(26, 72)); r(x, 128-h, w, h+24, 4)
        for yy in range(128-h+5, 148, 6):
            for xx in range(x+3, x+w-3, 4):
                if rng.random() < .3: r(xx, yy, 2, 2, 5 if rng.random() < .7 else 7)
        if rng.random() < .5: r(x+w//2, 128-h-8, 1, 8, 4)
        x += w
    win = []
    def tower(x, top, w, step=8, p=.45, col=11, body=1):
        r(x, top, w, H-top, body); r(x, top, w, 1, 5); r(x, top, 1, H-top, 4)
        for yy in range((top+15)//8*8, 144, step):
            for xx in range(x+8 if x % 8 == 0 else x, x+w-8, 8):
                c = 10 if rng.random() < .25 else col
                if rng.random() < p: r(xx+1, yy+1, 6, 5, c); win.append((xx, yy))
    tower(0, 40, 56); tower(216, 28, 40, col=7); tower(168, 84, 48, p=.4); tower(56, 96, 40, p=.35, col=11); tower(96, 112, 72, p=.3)
    r(8, 28, 2, 12, 5); r(20, 20, 1, 20, 5); r(232, 12, 2, 16, 5); r(226, 18, 14, 1, 5)
    r(60, 84, 20, 12, 5); r(60, 86, 20, 1, 4); r(60, 91, 20, 1, 4); d.polygon([(58, 84), (70, 77), (81, 84)], fill=4); r(62, 96, 2, 2, 5); r(76, 96, 2, 2, 5)    # a water tank
    signs = {}
    def sign(name, x, y, words, col, vertical, frame):
        s = 2; w = 16 if vertical else 12*len(words)+4; h = 18*len(words)+4 if vertical else 20
        w = (w+7)//8*8; h = (h+7)//8*8; r(x, y, w, h, 1)
        d.rectangle([x, y, x+w-1, y+h-1], outline=frame)
        for i, ch in enumerate(words):
            g = glyph(ch); ox = x+3+(0 if vertical else i*12); oy = y+4+(i*18 if vertical else 1)
            for yy in range(7):
                for xx in range(5):
                    if g[yy] >> (6-xx) & 1: r(ox+xx*2, oy+yy*2, 2, 2, col)
        signs[name] = (x//8, y//8, w//8, h//8)
    sign('axo', 24, 48, 'AXO', 9, True, 13); sign('ban', 104, 120, 'BANANAI', 7, False, 5) if 0 else sign('ban', 88, 120, 'BANANAI', 7, False, 5)
    sign('arcade', 176, 96, '1982', 11, False, 8) if 0 else sign('arcade', 224, 40, 'NEON', 3, True, 2)
    # a quay, with lamps
    r(0, 146, 256, 6, 1); r(0, 146, 256, 1, 14)
    for x in (12, 60, 196, 244): r(x, 128, 2, 18, 14); r(x-2, 126, 6, 3, 11)
    # a wide umbrella over the one who watches
    ax = 112
    r(ax+40, 58, 2, 52, 14); d.pieslice([ax+8, 50, ax+72, 94], 180, 360, fill=8)
    for i in range(4): d.pieslice([ax+8+i*16, 68, ax+24+i*16, 78], 180, 360, fill=1 if 0 else 6)
    a = np.array(im); gl = np.zeros((H, 256, 3)); y, x = np.mgrid[0:H, 0:256]
    st = PAL[[1, 4, 13, 9, 9]]; f = np.clip((y-4)/84, 0, 1)*2.55; k = np.minimum(f.astype(int), 3); f = (f-k)[..., None]
    gl = st[k]*(1-f)+st[k+1]*f; rgb = np.where((a == 0)[..., None], gl, PAL[a])
    sky = (a == 0)
    ay = 112-38-PAD+1
    pat, col, out = quant(rgb, [1, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 2, 3], 1.6)
    p2, c2, o2 = axolotl(0); y0 = 72                     # the axolotl, sat on the roof
    p2, c2 = p2.T, c2.T
    for yy in range(40):
        for xx in range(6):
            if p2[yy+PAD, xx]:
                q = c2[yy+PAD, xx]; b = p2[yy+PAD, xx]; line = [(q >> 4 if b >> (7-k) & 1 else q & 15) for k in range(8)]
                outside = all(o2[yy+PAD, :xx*8+k+1].max() == 0 or o2[yy+PAD, xx*8+k:].max() == 0 for k in range(8) if line[k] == 1)
                if outside: q = (4 if q >> 4 == 1 else q >> 4) << 4 | (4 if q & 15 == 1 else q & 15)
                c2[yy+PAD, xx] = q; pat[y0+yy, 14+xx+2-2] = p2[yy+PAD, xx]; col[y0+yy, 14+xx] = c2[yy+PAD, xx]; 
    bits = ((pat[..., None] >> np.arange(7, -1, -1)) & 1).astype(bool); view = np.where(bits[..., None], PAL[col >> 4][:, :, None], PAL[col & 15][:, :, None]).reshape(H, 256, 3)
    s8 = sky.reshape(H, 32, 8).all(2); t = s8 & ((col & 15) == 1); col[t] &= 0xF0          # black sky is see-through: lightning is one register
    t = s8 & ((col >> 4) == 1); col[t] &= 0x0F
    return pat, col, view, signs, [w for w in win if not any(sx <= w[0]//8 < sx+sw and sy <= w[1]//8 < sy+sh for sx, sy, sw, sh in signs.values())]
def city():
    pat, col, view, signs, win = paint(); o = Out('bank5')
    o.c('city_pat', cells(pat)); o.c('city_col', cells(col)); print(signs, len(win), 'windows')
    win = [w for w in win if w[1] < 144][:64]; o.c('city_win', [[w[0]//8, w[1]//8] for w in win]); define('WINDOWS', len(win))
    o.c('city_signs', [v for s in signs.values() for v in s])
    d = {0:1,1:1,2:12,3:2,4:4,5:4,6:6,7:5,8:6,9:8,10:10,11:10,12:12,13:13,14:4,15:7}; o.c('city_wet', [d[i >> 4] << 4 | d[i & 15] for i in range(256)])
    o.c('city_off', [{0:0,1:1}.get(i, 4) for i in range(16)]); o.close()
    Image.fromarray(view.astype('uint8')).resize((1024, H*4), 0).save('build/city.png')
if __name__ == '__main__': city()
