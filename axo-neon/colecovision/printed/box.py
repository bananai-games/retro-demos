"""The box, in the manner of those sold in Europe in 1983 (grey pinstripes, five languages) but a drawing of its own: box.pdf is an A3 sheet with everything
to cut, fold and glue; box-front.png is the front alone; mock.png shows box, booklet and cartridge.
No official measures were found: python box.py {width} {height} {depth} in millimetres."""
import style
style.DPI = 300
from style import *
import label, booklet
W, H, T = (float(a) for a in (sys.argv[1:4] or (140, 190, 22))); TUCK, GLUE, DUST = 14, 12, 18
BLACK, RED, SILVER, GREY, CREAM = (10, 10, 14, 255), (208, 34, 40, 255), (190, 192, 197, 255), (70, 70, 78, 255), (247, 240, 220, 255)
def rect(o, x, y, w, h, **k): d = ImageDraw.Draw(o); b = (px(x), px(y), px(x+w), px(y+h)); r = k.pop('r', 0); d.rounded_rectangle(b, px(r), **k) if r else d.rectangle(b, **k)
def panel(w, h, c): return Image.new('RGBA', (px(w), px(h)), c)
def silver(w, h, upright=False):
    """Grey with fine pinstripes, which run round the box: a spine is drawn lying down, so there they stand."""
    o = panel(w, h, SILVER); d = ImageDraw.Draw(o)
    for k in range(6, o.width if upright else o.height, 13): d.rectangle((k, 0, k+3, o.height) if upright else (0, k, o.width, k+3), fill=(160, 162, 169, 255))
    return o
TONGUES = ('Video game cartridge for ColecoVision', 'Cartouche de jeu vid\u00e9o pour ColecoVision', 'Videospiel-Kassette f\u00fcr ColecoVision', 'Cartucho de videojuego para ColecoVision', 'Cartuccia di videogioco per ColecoVision')
def ribbon(o, x, y, w, h, text):
    d = ImageDraw.Draw(o); q = lambda *p: [(px(a), px(b)) for a, b in p]; ink = px(.35)
    for s, e in ((1, x), (-1, x+w)): p = q((e-s*4, y+2.5), (e+s*5, y+2.5), (e+s*5, y+h+2.5), (e-s*4, y+h+2.5), (e-s*1.4, y+h/2+2.5)); d.polygon(p, fill=(222, 206, 166, 255)); d.line(p+p[:1], fill=BLACK, width=ink); p = q((e, y+h), (e+s*5, y+h), (e+s*5, y+h+2.5)); d.polygon(p, fill=(120, 100, 66, 255)); d.line(p+p[:1], fill=BLACK, width=ink)
    rect(o, x, y, w, h, fill=CREAM, outline=BLACK, width=ink); words(o, text, x+w/2, y+h/2, 4.6, 800, BLACK, most=w-8)
def console(mm):
    """The console as everybody remembers it, drawn: two controllers asleep in it, the slot, the module in front. 120 x 74."""
    z = mm*DPI/25.4/120*2; o = Image.new('RGBA', (round(120*z), round(74*z))); d = ImageDraw.Draw(o); b = lambda x, y, w, h, r=0, **k: d.rounded_rectangle([round(v*z) for v in (x, y, x+w, y+h)], round(r*z), **k); e = lambda x, y, r, **k: d.ellipse([round(v*z) for v in (x-r, y-r, x+r, y+r)], **k); t = round(.5*z); dark, mid, light = (26, 26, 31, 255), (52, 52, 60, 255), (198, 200, 206, 255)
    b(1, 1, 118, 50, 3, fill=dark, outline=(0, 0, 0, 255), width=t); b(4, 4, 112, 44, 2, outline=light, width=t); b(7, 8, 50, 17, 1.5, fill=mid); b(12, 13, 40, 6, 1, fill=(6, 6, 8, 255)); [b(7, 29+k*3.2, 50, 1.3, fill=mid) for k in range(5)]; b(8, 46, 9, 1.6, .6, fill=RED)
    for x in (63, 89):
        b(x, 6.5, 22, 39, 2, fill=mid, outline=light, width=t); e(x+11, 15, 6.2, fill=(8, 8, 10, 255)); e(x+11, 15, 4.2, fill=(104, 104, 114, 255)); [b(x+3.6+k % 3*5.3, 24+k//3*5, 4.2, 3.6, .6, fill=light) for k in range(12)]
    b(20, 52, 80, 20, 2.5, fill=dark, outline=(0, 0, 0, 255), width=t); b(23, 55, 74, 14, 1.5, outline=light, width=t); b(38, 58.5, 44, 7, 1, fill=(6, 6, 8, 255)); return o.resize((o.width//2, o.height//2), Image.LANCZOS)
def front():
    o = silver(W, H); words(o, 'A BANANAI GAMES VIDEO GAME CARTRIDGE', W/2, 8, 4.4, 800, BLACK, most=W-18)
    for k, t in enumerate(TONGUES): words(o, t, W/2, 13.6+k*3.5, 2.9, 600, BLACK)
    x, y, w, h = 8, 32, W-16, H-41; s = sea(px(w), px(h), DEEP[:4]); r = Image.new('L', s.size); d = ImageDraw.Draw(r)
    for a, k in ((10, 9), (38, 6), (66, 12), (98, 7)): d.polygon([(px(a), 0), (px(a+k), 0), (px(a+k*2-26), px(h)), (px(a-28-k), px(h))], fill=55)
    s.paste((190, 250, 255, 255), (0, 0), r.filter(ImageFilter.GaussianBlur(px(1.4)))); R = random.Random(11); [bubble(s, R.uniform(4, w-4), R.uniform(48, h-4), R.choice((1.5, 2, 3, 4, 5.5))) for _ in range(24)]
    rect(s, 0, 0, w, 32, fill=BLACK); logo(s, w/2, 16.5, 27, w-12); m = Image.new('L', s.size); ImageDraw.Draw(m).rounded_rectangle((0, 0, *(v-1 for v in s.size)), px(4), fill=255); o.paste(s, (px(x), px(y)), m); rect(o, x, y, w, h, r=4, outline=WHITE, width=px(1.1))
    put(o, fig('boss-spit', W*.52), W*.645, H*.6, mm=2.5, tint=(255, 120, 220), k=.5); put(o, fig('one-jump', W*.35), W*.245, H*.65, mm=2, tint=(255, 170, 225), k=.6)
    for n, mm, a, b in (('urchin-calm0', 14, W*.2, H*.48), ('jelly-calm0', 9, W*.545, H*.825)): put(o, fig(n, mm), a, b, mm=.6, k=.3); bubble(o, a, b, mm*1.45)
    put(o, fig('fruit-banana', 12, turn=12), W*.8, H*.835, mm=.8, tint=(255, 230, 120), k=.5); ribbon(o, 17, y+35, W-34, 9, 'ONE HUNDRED CAVES, ONE SMALL AXOLOTL!')
    rect(o, 4, H-42, 62, 38, r=2, fill=CREAM, outline=(170, 160, 130, 255), width=px(.25)); c = 35
    for t, yy, mm, k in (('HIGH RESOLUTION', 37.3, 4, 600), ('VIDEO GAME', 32.7, 4, 600), ('CARTRIDGE FOR THE', 28.1, 4, 600), ('ColecoVision', 21.3, 8.6, 900), ('CONSOLE', 14.8, 4, 600)): words(o, t, c, H-yy, mm, k, RED, most=56)
    words(o, 'Super Game Module required', c, H-8.6, 3.2, 800, BLACK, most=56); brand(o, W-12-43, H-20, 12); return o
def back():
    o = silver(W, H); para = lambda *a, **k: booklet.para(o, *a, **k); rect(o, 7, 7, W-14, 19, r=3, fill=BLACK, outline=WHITE, width=px(.8)); logo(o, W/2, 16.5, 15, W-50)
    sw = (W-20-8)/3; sh = sw*.75
    for k, t in enumerate(('Catch them in bubbles...', '...in a hundred caves...', '...and mind the giant!')): x = 10+k*(sw+4); a = Image.open(f'assets/shot{k+1}.png').convert('RGBA').resize((2048, 1536), Image.NEAREST).resize((px(sw), px(sh)), Image.LANCZOS); o.paste(a, (px(x), px(31))); rect(o, x-.6, 30.4, sw+1.2, sh+1.2, outline=WHITE, width=px(.6)); rect(o, x-.6, 32+sh, sw+1.2, 5.4, r=1, fill=BLACK); words(o, t, x+sw/2, 34.7+sh, 2.9, 700, WHITE, most=sw-2)
    y = 42+sh; rect(o, 7, y, W-14, 61, r=3, fill=CREAM, outline=WHITE, width=px(.8)); words(o, 'They took the sea. Take it back, one bubble at a time.', W/2, y+6, 4.1, 800, RED, most=W-24)
    z = para('The giant anglerfish has filled the caves with urchins, crabs, jellyfish and pufferfish. Blow a bubble, catch them, and burst the lot at once: the more go together, the better the fruit that rains down.', 11, y+13.5, W-22, 3.3, fill=BLACK)+2
    for t in ('100 caves with passwords, and a short game of five', 'Four battles with the giant', 'Lightning bubbles, and bubbles to ride', 'For one player'): ImageDraw.Draw(o).ellipse((px(11.5), px(z-2), px(13), px(z-.5)), fill=RED); words(o, t, 15.5, z, 3.3, 700, BLACK, 'ls'); z += 5
    for n, x, mm in (('urchin-calm0', .15, 12), ('crab-calm0', .33, 13.5), ('jelly-calm0', .5, 11), ('puffer-calm0', .67, 12), ('fruit-grapes', .85, 9)): a = fig(n, mm*.82); o.alpha_composite(a, (px(W*x)-a.width//2, px(y+59)-a.height))
    y += 64; a = console(50); o.alpha_composite(a, (px(9), px(y))); words(o, 'You need', 64, y+2.5, 4, 800, RED, 'lm'); words(o, 'A ColecoVision console', 64, y+8.5, 3.5, 700, BLACK, 'lm'); words(o, 'and Opcode\'s Super Game Module', 64, y+13.3, 3.5, 700, BLACK, 'lm', most=W-72); oneline(o, 64, y+25, 7.5, BLACK, 'ls')
    rect(o, 7, H-21, W-14, 16, r=2, fill=CREAM, outline=WHITE, width=px(.8)); para('An unofficial game: not made, licensed or approved by the owners of the ColecoVision and Super Game Module names. Game and characters (c) 2027 Bananai. Copy it freely, unchanged and at no charge; to sell it, ask first. Pictures taken on an emulator. Program, pictures and music made with Claude.', 10.5, H-15.8, W-21, 2.45, fill=BLACK); return o
def spine():
    o = silver(H, T, True); brand(o, 7, T/2, 10, fill=BLACK); rect(o, H/2-1-H*.22, 2.5, H*.44, T-5, r=2.5, fill=BLACK); logo(o, H/2-1, T/2, 12, H*.39); rect(o, H-49, 3.5, 44, T-7, r=2, fill=CREAM); words(o, 'ColecoVision', H-27, T/2-2, 5.8, 900, RED, most=39); words(o, 'Super Game Module required', H-27, T/2+4, 2.7, 700, BLACK, most=40); return o.transpose(Image.ROTATE_270)
def lid(): o = silver(W, T); rect(o, 6, 2.5, W*.52, T-5, r=2.5, fill=BLACK); logo(o, 6+W*.26, T/2, 11, W*.45); oneline(o, W-8, T/2, 6.5, BLACK, 'rm'); return o
def net():
    o = Image.new('RGBA', (px(420), px(297)), WHITE); x0, y0 = (420-2*W-2*T-GLUE)/2, (297-H)/2; X = [x0, x0+W, x0+W+T, x0+2*W+T, x0+2*W+2*T, x0+2*W+2*T+GLUE]; d = ImageDraw.Draw(o); q = lambda *p: [(px(a), px(b)) for a, b in p]; y1 = y0+H
    if x0 < 4 or y0-T-TUCK < 4: sys.exit('this box does not fit on an A3 sheet')
    cut = lambda *p: d.line(q(*p), fill=(0, 0, 0, 255), width=px(.2))
    def fold(a, b, c, e):
        n = int(max(c-a, e-b)/4)
        for k in range(n): d.line(q((a+(c-a)*k/n, b+(e-b)*k/n), (a+(c-a)*(k+.5)/n, b+(e-b)*(k+.5)/n)), fill=(90, 90, 98, 255), width=px(.25))
    for s, y in ((-1, y0), (1, y1)):
        a, b = X[2], X[3]; d.polygon(q((a, y), (b, y), (b, y+s*T), (b-5, y+s*(T+TUCK)), (a+5, y+s*(T+TUCK)), (a, y+s*T)), fill=SILVER)
        for a, b in ((X[1], X[2]), (X[3], X[4])): p = ((a, y), (a+2, y+s*DUST), (b-2, y+s*DUST), (b, y)); d.polygon(q(*p), fill=SILVER); cut(*p)
    a = lid(); o.paste(a, (px(X[2]), px(y0-T))); o.paste(a.rotate(180), (px(X[2]), px(y1)))
    for s, y in ((-1, y0), (1, y1)): a, b = X[2], X[3]; cut((a, y), (a, y+s*T), (a+5, y+s*(T+TUCK)), (b-5, y+s*(T+TUCK)), (b, y+s*T), (b, y)); fold(a, y+s*T, b, y+s*T); cut((X[0], y), (X[1], y))
    for a, x in ((back(), 0), (spine(), 1), (front(), 2), (spine(), 3)): o.paste(a, (px(X[x]), px(y0)))
    g = ((X[4], y0), (X[5], y0+6), (X[5], y1-6), (X[4], y1)); cut(*g); cut((X[0], y0), (X[0], y1)); a = Image.new('RGBA', (px(70), px(8)), WHITE); words(a, 'glue under the back', 35, 4, 4, 600, GREY); a = a.rotate(90, expand=True); o.paste(a, (px(X[4]+2), px(y0+H/2-35)))
    for x in X[1:5]: fold(x, y0, x, y1)
    for a, b in ((1, 2), (2, 3), (3, 4)): fold(X[a], y0, X[b], y0); fold(X[a], y1, X[b], y1)
    words(o, 'AXO NEON: box. A3, print at 100 %.', x0, 14, 4.5, 800, BLACK, 'lm'); words(o, 'Cut the black lines, fold the dashed ones. This bar is 50 mm:', x0, 20, 3.5, 500, BLACK, 'lm'); rect(o, x0, 24, 50, 1.6, fill=BLACK); return o
def warp(o, a, quad):
    """Lays picture `a` on four corners: upper left, upper right, lower right, lower left."""
    w, h = a.size; M = []
    for (x, y), (u, v) in zip(quad, ((0, 0), (w, 0), (w, h), (0, h))): M += [[x, y, 1, 0, 0, 0, -u*x, -u*y], [0, 0, 0, x, y, 1, -v*x, -v*y]]
    c = np.linalg.solve(np.array(M, float), np.array((0, 0, w, 0, w, h, 0, h), float)); o.alpha_composite(a.transform(o.size, Image.PERSPECTIVE, tuple(c), Image.BICUBIC))
def shade(a, k): b = Image.new('RGBA', a.size, (0, 0, 0, int(255*k))); a = a.copy(); a.alpha_composite(b); return a
def cartridge(face, notched, s=14):
    """The shell as it is: shoulders beside the upper part, a sunken label nearly as wide as the body,
    and below it a plain grained band. The European one is as large, but its upper end has a flange and,
    on each side, a hollow as deep as a fingertip. 88 x 106 mm."""
    w, h = 88*s, 106*s; z = lambda *b: tuple(round(v*s) for v in b); R = np.random.default_rng(3)
    shape = Image.new('L', (w, h)); d = ImageDraw.Draw(shape)
    for b in ((7.5, 2, 80.5, 30), (3, 2, 85, 5.2), (3, 20, 85, 31), (4.6, 24, 83.4, 104)) if notched else ((6, 2, 82, 104), (4.2, 2, 83.8, 24)): d.rounded_rectangle(z(*b), 1.1*s, fill=255)
    grain = np.array(Image.fromarray(R.integers(0, 255, (h, w), 'uint8')).filter(ImageFilter.GaussianBlur(s*.14))).astype(float); grain = (grain-grain.mean())/grain.std()
    m = np.array(shape.filter(ImageFilter.GaussianBlur(s*.35))).astype(float)/255; gy, gx = np.gradient(m); light = -(gx+gy)*s*-26          # lit from the upper left
    y = np.linspace(1, 0, h)[:, None]; v = 33+y*12+grain*2.6+light; a = np.zeros((h, w, 4), 'uint8')
    for k, t in enumerate((.95, .97, 1.14)): a[:, :, k] = np.clip(v*t, 4, 150)
    a[:, :, 3] = np.array(shape); a = Image.fromarray(a); d = ImageDraw.Draw(a); line = lambda c, t, *p: d.line([(x*s, y_*s) for x, y_ in p], fill=c, width=round(t*s))
    line((88, 90, 104, 255), .25, (8.2, 2.6), (8.2, 74.6)); line((12, 12, 16, 255), .5, (8.6, 2.6), (8.6, 74.6)); line((12, 12, 16, 255), .5, (79.4, 2.6), (79.4, 74.6)); line((92, 94, 108, 255), .25, (79.8, 2.6), (79.8, 74.6))
    l = face().convert('RGBA'); b = px(BLEED); l = l.crop((b, px(BLEED+label.STRIP), l.width-b, l.height-b)).resize((70*s, 71*s), Image.LANCZOS); n = np.array(l).astype(float); g = np.linspace(20, 0, 70*s)[None, :]+np.linspace(12, 0, 71*s)[:, None]; n[:, :, :3] = np.clip(n[:, :, :3]+g[:, :, None]*.8, 0, 255); l = Image.fromarray(n.astype('uint8')); a.alpha_composite(l, (9*s, 3*s))
    line((8, 8, 11, 255), .5, (8.4, 74.3), (79.6, 74.3)); line((96, 98, 112, 255), .3, (8.2, 74.8), (79.8, 74.8)); return a
def lay(o, a, quad, thick):
    """Puts a cartridge down: its side first, then its face."""
    e = Image.new('RGBA', a.size, (17, 17, 22, 255)); e.putalpha(a.split()[3])
    for k in range(thick, 0, -2): warp(o, e, [(x+k*.55, y+k) for x, y in quad])
    warp(o, a, quad)
def mock():
    Z = 2; o = sea(1920*Z, 1280*Z, [(255, 214, 120), (250, 150, 150), (196, 96, 196)]); sh = Image.new('L', o.size); d = ImageDraw.Draw(sh); v = lambda *p: [(x*Z, y*Z) for x, y in p]
    b = booklet.p1().resize((105*12, 148*12), Image.LANCZOS); box = v((200, 130), (880, 90), (880, 1150), (200, 1090)); side = v((85, 165), (200, 130), (200, 1090), (85, 1040)); bk = v((1190, 50), (1650, 30), (1672, 677), (1212, 697))
    us = v((965, 735), (1379, 700), (1423, 1222), (1009, 1257)); eu = v((1462, 700), (1876, 735), (1832, 1257), (1418, 1222)); us = [(x-10*Z, y-22*Z) for x, y in us]; eu = [(x+2*Z, y-22*Z) for x, y in eu]
    for p in (box, side, bk): d.polygon([(x+18*Z, y+26*Z) for x, y in p], fill=150)
    o.paste((60, 20, 70, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(22*Z))); warp(o, shade(spine(), .22), side); warp(o, front(), box); warp(o, b, bk)
    for q, a in ((us, cartridge(label.front, False)), (eu, cartridge(label.europe, True))):
        e = Image.new('RGBA', a.size, (0, 0, 0, 255)); e.putalpha(a.split()[3]); sh = Image.new('RGBA', o.size); warp(sh, e, [(x+15*Z, y+22*Z) for x, y in q]); o.paste((50, 16, 60, 255), (0, 0), sh.split()[3].filter(ImageFilter.GaussianBlur(9*Z)).point(lambda v: v*6//10)); lay(o, a, q, 10*Z)
    return o.resize((1920, 1280), Image.LANCZOS).convert('RGB')
if __name__ == '__main__':
    n = net().convert('RGB'); n.save('box.pdf', resolution=300, quality=92); n.resize((2100, 1485), Image.LANCZOS).save('../build/box.png'); front().convert('RGB').save('box-front.png'); mock().save('mock.png')
