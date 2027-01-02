"""The box, in the manner of 1982 but a drawing of its own: box.pdf is an A3 sheet with everything
to cut, fold and glue; box-front.png is the front alone; mock.png shows box, booklet and cartridge.
No official measures were found: python box.py {width} {height} {depth} in millimetres."""
import style
style.DPI = 300
from style import *
import label, booklet
W, H, T = (float(a) for a in (sys.argv[1:4] or (140, 190, 22))); TUCK, GLUE, DUST = 14, 12, 18
BLACK, RED, SILVER, GREY = (10, 10, 14, 255), (222, 40, 52, 255), (184, 186, 191, 255), (70, 70, 78, 255)
def rect(o, x, y, w, h, **k): d = ImageDraw.Draw(o); b = (px(x), px(y), px(x+w), px(y+h)); r = k.pop('r', 0); d.rounded_rectangle(b, px(r), **k) if r else d.rectangle(b, **k)
def panel(w, h, c): return Image.new('RGBA', (px(w), px(h)), c)
def front():
    o = panel(W, H, SILVER); rect(o, 7, 7, W-14, 44, r=3, fill=BLACK); logo(o, W/2, 24, 30, W-28)
    rect(o, 7, 41, W-14, 7, fill=RED); words(o, 'ONE HUNDRED CAVES. ONE SMALL AXOLOTL.', W/2, 44.4, 4.6, 800, WHITE, most=W-20)
    x, y, w, h = 10, 56, W-20, H-94; s = sea(px(w), px(h), DEEP[:4]); r = Image.new('L', s.size); d = ImageDraw.Draw(r)
    for a, k in ((10, 9), (38, 6), (66, 12), (98, 7)): d.polygon([(px(a), 0), (px(a+k), 0), (px(a+k*2-26), px(h)), (px(a-28-k), px(h))], fill=55)
    s.paste((190, 250, 255, 255), (0, 0), r.filter(ImageFilter.GaussianBlur(px(1.4)))); R = random.Random(11); [bubble(s, R.uniform(4, w-4), R.uniform(4, h-4), R.choice((1.5, 2, 3, 4, 5.5))) for _ in range(24)]
    m = Image.new('L', s.size); ImageDraw.Draw(m).rounded_rectangle((0, 0, *(v-1 for v in s.size)), px(4), fill=255); o.paste(s, (px(x), px(y)), m); rect(o, x, y, w, h, r=4, outline=WHITE, width=px(.9))
    put(o, fig('boss-spit', W*.6), W*.63, H*.5, mm=2.5, tint=(255, 120, 220), k=.5); put(o, fig('one-jump', W*.39), W*.255, H*.615, mm=2, tint=(255, 170, 225), k=.6)
    for n, mm, a, b in (('urchin-calm0', 15, W*.19, H*.38), ('jelly-calm0', 12, W*.52, H*.735)): put(o, fig(n, mm), a, b, mm=.6, k=.3); bubble(o, a, b, mm*1.45)
    put(o, fig('fruit-banana', 12, turn=12), W*.72, H*.765, mm=.8, tint=(255, 230, 120), k=.5)
    rect(o, 10, H-33, 62, 23, r=2, fill=WHITE); words(o, 'HIGH RESOLUTION', 13, H-28.6, 4.3, 900, BLACK, 'lm', most=56); words(o, 'VIDEO GAME CARTRIDGE', 13, H-23.9, 4.3, 900, BLACK, 'lm', most=56); words(o, 'for ColecoVision', 13, H-18.9, 3.6, 700, RED, 'lm'); words(o, 'Super Game Module required', 13, H-14.3, 3.4, 700, BLACK, 'lm', most=56)
    brand(o, W-10-45, H-21.5, 12.5, fill=BLACK); return o
def back():
    o = panel(W, H, SILVER); rect(o, 7, 7, W-14, 19, r=3, fill=BLACK); logo(o, W/2, 16.5, 15, W-50); para = lambda *a, **k: booklet.para(o, *a, **k)
    words(o, 'They took the sea. Take it back, one bubble at a time.', W/2, 31.5, 4.3, 800, BLACK, most=W-22); sw = (W-20-8)/3; sh = sw*.75
    for k, t in enumerate(('Catch them in bubbles...', '...in a hundred caves...', '...and mind the giant!')): x = 10+k*(sw+4); a = Image.open(f'assets/shot{k+1}.png').convert('RGBA').resize((2048, 1536), Image.NEAREST).resize((px(sw), px(sh)), Image.LANCZOS); o.paste(a, (px(x), px(38))); rect(o, x-.6, 37.4, sw+1.2, sh+1.2, outline=WHITE, width=px(.6)); words(o, t, x+sw/2, 42+sh, 3, 700, BLACK, most=sw)
    words(o, 'Pictures from the game itself, on an emulator.', W/2, 47+sh, 2.5, 500, GREY); y = 56+sh
    y = para('The giant anglerfish has filled the caves with urchins, crabs, jellyfish and pufferfish. Blow a bubble, catch them, and burst the lot at once: the more go together, the better the fruit that rains down.', 10, y, W-20, 3.7, fill=BLACK)+3
    for t in ('100 caves with passwords, and a short game of five', 'Four battles with the giant', 'Lightning bubbles, and bubbles to ride', 'For one player'): ImageDraw.Draw(o).ellipse((px(11), px(y-2.1), px(12.6), px(y-.5)), fill=RED); words(o, t, 15, y, 3.7, 700, BLACK, 'ls'); y += 5.6
    for n, x, mm in (('urchin-calm0', .13, 15), ('crab-calm0', .31, 17), ('jelly-calm0', .5, 14), ('puffer-calm0', .68, 15), ('fruit-grapes', .86, 11)): a = fig(n, mm); o.alpha_composite(a, (px(W*x)-a.width//2, px(H-46)-a.height))
    rect(o, 10, H-44, W-20, .5, fill=BLACK); para('Needs a ColecoVision and Opcode\'s Super Game Module. An unofficial game: not made, licensed or approved by the owners of those names. Game and characters (c) 2027 Bananai. Copy it freely, unchanged and at no charge; to sell it, ask first. Program, pictures and music made with Claude.', 10, H-38.5, W-20, 2.7, fill=BLACK); oneline(o, W/2, H-13.5, 7, BLACK, 'mm'); return o
def spine():
    o = panel(H, T, SILVER); brand(o, 7, T/2, 10, fill=BLACK); rect(o, H/2+8-H*.22, 2.5, H*.44, T-5, r=2.5, fill=BLACK); logo(o, H/2+8, T/2, 12, H*.39); words(o, 'for ColecoVision', H-7, T/2-2.2, 3.5, 700, BLACK, 'rm'); words(o, 'Super Game Module', H-7, T/2+2.6, 2.9, 600, BLACK, 'rm'); return o.transpose(Image.ROTATE_270)
def lid(): o = panel(W, T, SILVER); rect(o, 6, 2.5, W*.52, T-5, r=2.5, fill=BLACK); logo(o, 6+W*.26, T/2, 11, W*.45); oneline(o, W-8, T/2, 6.5, BLACK, 'rm'); return o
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
def cartridge(s):
    """A plain black cartridge, drawn, with the label on it. Two pictures for every one of `s`."""
    a = Image.new('RGBA', (80*s, 118*s)); d = ImageDraw.Draw(a); d.rounded_rectangle((0, 0, 80*s-1, 118*s-1), 4*s, fill=(34, 34, 39, 255), outline=(74, 74, 84, 255), width=s//2); [d.rectangle((6*s, (100+k*3)*s, 74*s, (101+k*3)*s), fill=(15, 15, 18, 255)) for k in range(5)]
    l = label.front().convert('RGBA'); b = px(BLEED); l = l.crop((b, b, l.width-b, l.height-b)); l = l.resize((70*s, round(70*s*l.height/l.width)), Image.LANCZOS); a.alpha_composite(l, (5*s, 6*s)); ImageDraw.Draw(a).rectangle((5*s, 6*s, 75*s, 6*s+l.height), outline=(70, 70, 80, 255), width=2); return a
def mock():
    Z = 2; o = sea(1920*Z, 1280*Z, [(255, 214, 120), (250, 150, 150), (196, 96, 196)]); sh = Image.new('L', o.size); d = ImageDraw.Draw(sh); v = lambda *p: [(x*Z, y*Z) for x, y in p]
    b = booklet.p1().resize((105*12, 148*12), Image.LANCZOS); c = cartridge(12); box = v((230, 130), (930, 90), (930, 1150), (230, 1090)); side = v((110, 165), (230, 130), (230, 1090), (110, 1040)); bk = v((1010, 250), (1480, 205), (1520, 870), (1050, 915)); ct = v((1400, 560), (1795, 595), (1745, 1185), (1350, 1150))
    for p in (box, side, bk, ct): d.polygon([(x+18*Z, y+26*Z) for x, y in p], fill=150)
    o.paste((60, 20, 70, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(22*Z))); warp(o, shade(spine(), .22), side); warp(o, front(), box); warp(o, b, bk); warp(o, c, ct); return o.resize((1920, 1280), Image.LANCZOS).convert('RGB')
if __name__ == '__main__':
    n = net().convert('RGB'); n.save('box.pdf', resolution=300, quality=92); n.resize((2100, 1485), Image.LANCZOS).save('../build/box.png'); front().convert('RGB').save('box-front.png'); mock().save('mock.png')
