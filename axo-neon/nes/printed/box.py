"""The box: box.pdf is an A3 sheet to cut, fold and glue, box-front.png the front alone, mock.png box, booklet and
cartridge together. 126 by 177 by 23 mm is a collector's measure, not an official one: python box.py 126 177 23."""
from common import *
W, H, T = (float(a) for a in (sys.argv[1:4] if __name__ == '__main__' and sys.argv[1:4] else (126, 177, 23))); TUCK, GLUE, DUST = 14, 12, 18; SLOPE = .186
def band(o, x, y, w, k=1.):
    """The silver band with the name, up to the right from (x, y), its upper left corner; `w` across, and `k` its size."""
    h = 40*k; a = Image.new('RGBA', (px(w), px(h)), SILVER); d = ImageDraw.Draw(a)
    for z in (21.6, 23, 31.9, 33.2): d.rectangle((0, px(z*k), a.width, px((z+.35)*k)), fill=BLACK)
    m = 11.6*k; b = squeezed('AXO NEON', 14.2*k, w-2*m-2*k, BLACK, .06); a.alpha_composite(b, (px(m), px(5.3*k))); b = squeezed('ONE HUNDRED CAVES', 5.4*k, w-2*m-4*k, BLUE, .2); a.alpha_composite(b, (px(m), px(25.2*k))); a = aslant(a, SLOPE); o.alpha_composite(a, (px(x), px(y)-int(a.width*SLOPE)))
def front():
    o = stars(W, H); m = 11.6; w = W-2*m; h = 86; a = picture(w, h, w/92); at(o, a, m, 10.5); ImageDraw.Draw(o).rectangle((px(m), px(10.5), px(m+w), px(10.5+h)), outline=WHITE, width=px(.3))
    band(o, 0, 95, W); d = ImageDraw.Draw(o)
    b = Image.new('RGBA', (px(70), px(15))); ImageDraw.Draw(b).text((px(2), px(11)), 'Two at once!', font=face('hand', 9), fill=SUN, anchor='ls', stroke_width=px(.25), stroke_fill=BLACK); b = aslant(b, SLOPE*1.05); at(o, b, m+.5, 69.5)
    at(o, aslant(pill(42, RED), SLOPE), m+1.5, 124.5); b = Image.new('RGBA', (px(58), px(15)));
    for t, y in (('A FREE GAME', .5), ('FOR YOUR NES', 7.3)): z = squeezed(t, 5, 49 if y > 1 else 44, SUN, .2, 'b'); b.alpha_composite(z, (px(58)-z.width, px(y)))
    at(o, aslant(b, SLOPE), W-m-57, 118); at(o, icon(26), m, H-37); at(o, seal(29, SILVER), W-m-29, H-38); text(o, 'An unofficial game, not made, licensed or approved by Nintendo.', W/2, H-3.2, 2, '', (170, 174, 186, 255), 'ms'); return o
def tube(o, n, x, y, w):
    """A picture of the game on a television: the glass bulges."""
    h = w*.765; a = Image.open(f'assets/shot{n}.png').convert('RGBA').crop((0, 8, 256, 232)).resize((1536, 1344), 0).resize((px(w), px(h)), Image.LANCZOS); z = 4; m = Image.new('L', (a.width//z*z, a.height//z*z)); d = ImageDraw.Draw(m); p = []
    for k in range(400): t = k*math.tau/400; c, s = math.cos(t), math.sin(t); e = .2; p.append((m.width/2*(1+math.copysign(abs(c)**e, c)*.99), m.height/2*(1+math.copysign(abs(s)**e, s)*.99)))
    d.polygon(p, fill=255); m = m.resize(a.size); o.paste(a, (px(x), px(y)), m); ImageDraw.Draw(o).line([(px(x)+u, px(y)+v) for u, v in p+p[:2]], fill=WHITE, width=px(.45), joint='curve')
def back():
    o = stars(W, H, 8); m = 7; text(o, 'AXO NEON', m, 20, 8.4, 'x', PINK, most=52); y = para(o, 'They took the sea. Take it back, one bubble at a time!', m, 28, 53, 4.9, 'bi', lead=1.16); tube(o, 3, W-m-54, 11, 54)
    y = para(o, 'The giant anglerfish is loose, and it has filled one hundred caves with urchins, crabs, jellyfish and pufferfish. All you have is bubbles. Blow one at an enemy and it is caught; burst them all at once and it rains fruit. Hold on to a bubble and it takes you up. But mind the clock: whoever is caught gets out again, and angry. Play alone, or call a friend: the pink axolotl and the blue one are in the sea together.', m, max(y+4, 58.5), W-2*m, 3.15, lead=1.32)
    y = 91; text(o, 'Players: 1 or 2 at once', m+1, y, 2.9, 'bi'); text(o, 'For use with the Nintendo Entertainment System.', W-m-1, y, 2.9, 'bi', anchor='rs'); w = (W-2*m-6)/3
    for k, n in enumerate((1, 4, 5)): tube(o, n, m+k*(w+3), y+2.5, w)
    y = 126.5; d = ImageDraw.Draw(o); d.rectangle((px(m), px(y+3), px(m+27), px(y+37)), fill=WHITE); text(o, '0.00', m+13.5, y+18, 11, 'x', BLACK, 'ms', most=24); text(o, 'No bar code here:', m+13.5, y+25, 2.6, 'b', BLACK, 'ms'); text(o, 'this game is free.', m+13.5, y+28.6, 2.6, 'b', BLACK, 'ms'); at(o, seal(30, SILVER), m+32, y+5); at(o, pill(44, RED), W-m-46, y+4); text(o, 'bananai.games', W-m-45, y+19, 3.4, 'b', SUN)
    for k, t in enumerate(('100 caves and 4 giants', 'Passwords, no battery', 'A short game of 5 caves')): text(o, t, W-m-45, y+24+k*3.8, 2.6)
    at(o, icon(13), W-m-13, y+19); para(o, 'An unofficial game: not made, licensed or approved by Nintendo, whose names belong to it. Game and characters (c) 2027 Bananai. Copy it freely, unchanged and at no charge; to sell it, ask first. Pictures taken on an emulator. Program, pictures and music made with Claude.', m, H-10.3, W-2*m, 2, fill=(190, 194, 206, 255), lead=1.25); return o
def spine(lying=False):
    o = stars(H, T, 5); z = squeezed('AXO NEON', 10.5, 74, PINK); o.alpha_composite(z, (px(36), px(T/2)-z.height//2)); at(o, tile(13), 8, T/2-6.5); at(o, pill(38, SILVER), H-48, T/2-4); return o if lying else o.transpose(Image.ROTATE_270)
def lid(): o = stars(W, T, 6); z = squeezed('AXO NEON', 9, 62, PINK); o.alpha_composite(z, (px(9), px(T/2)-z.height//2)); at(o, pill(36, SILVER), W-45, T/2-3.8); return o
def net():
    o = Image.new('RGBA', (px(420), px(297)), WHITE); x0, y0 = (420-2*W-2*T-GLUE)/2, (297-H)/2; X = [x0, x0+W, x0+W+T, x0+2*W+T, x0+2*W+2*T, x0+2*W+2*T+GLUE]; d = ImageDraw.Draw(o); q = lambda *p: [(px(a), px(b)) for a, b in p]; y1 = y0+H; ink = (20, 20, 24, 255)
    if x0 < 4 or y0-T-TUCK < 4: sys.exit('this box does not fit on an A3 sheet')
    cut = lambda *p: d.line(q(*p), fill=(120, 120, 130, 255), width=px(.2))
    def fold(a, b, c, e):
        n = int(max(c-a, e-b)/4)
        for k in range(n): d.line(q((a+(c-a)*k/n, b+(e-b)*k/n), (a+(c-a)*(k+.5)/n, b+(e-b)*(k+.5)/n)), fill=(150, 150, 160, 255), width=px(.2))
    for s, y in ((-1, y0), (1, y1)):
        a, b = X[2], X[3]; d.polygon(q((a, y), (b, y), (b, y+s*T), (b-5, y+s*(T+TUCK)), (a+5, y+s*(T+TUCK)), (a, y+s*T)), fill=BLACK)
        for a, b in ((X[1], X[2]), (X[3], X[4])): p = ((a, y), (a+2, y+s*DUST), (b-2, y+s*DUST), (b, y)); d.polygon(q(*p), fill=BLACK); cut(*p)
    a = lid(); o.paste(a, (px(X[2]), px(y0-T))); o.paste(a.rotate(180), (px(X[2]), px(y1)))
    for a, x in ((back(), 0), (spine(), 1), (front(), 2), (spine(), 3)): o.paste(a, (px(X[x]), px(y0)))
    for s, y in ((-1, y0), (1, y1)): a, b = X[2], X[3]; cut((a, y), (a, y+s*T), (a+5, y+s*(T+TUCK)), (b-5, y+s*(T+TUCK)), (b, y+s*T), (b, y)); fold(a, y+s*T, b, y+s*T); cut((X[0], y), (X[1], y))
    g = ((X[4], y0), (X[5], y0+6), (X[5], y1-6), (X[4], y1)); cut(*g); cut((X[0], y0), (X[0], y1)); a = Image.new('RGBA', (px(70), px(8)), WHITE); text(a, 'glue under the back', 35, 4, 4, '', ink, 'mm'); a = a.rotate(90, expand=True); o.paste(a, (px(X[4]+2), px(y0+H/2-35)))
    for x in X[1:5]: fold(x, y0, x, y1)
    for a, b in ((1, 2), (2, 3), (3, 4)): fold(X[a], y0, X[b], y0); fold(X[a], y1, X[b], y1)
    text(o, 'AXO NEON for NES: box. A3, print at 100 %.', x0, 14, 4.5, 'b', ink, 'lm'); text(o, 'Cut the grey lines, fold the dashed ones. This bar is 50 mm:', x0, 20, 3.5, '', ink, 'lm'); d.rectangle((px(x0), px(24), px(x0+50), px(25.6)), fill=ink); return o
def warp(o, a, quad):
    w, h = a.size; M = []
    for (x, y), (p, q) in zip(quad, ((0, 0), (w, 0), (w, h), (0, h))): M += [[x, y, 1, 0, 0, 0, -p*x, -p*y], [0, 0, 0, x, y, 1, -q*x, -q*y]]
    c = np.linalg.solve(np.array(M, float), np.array((0, 0, w, 0, w, h, 0, h), float)); o.alpha_composite(a.transform(o.size, Image.PERSPECTIVE, tuple(c), Image.BICUBIC))
def cartridge(s=12):
    """The grey shell, as in Evan Amos's photograph of one without its label: 120 by 134 mm."""
    import label
    w, h = 122*s, 136*s; R = np.random.default_rng(3); shape = Image.new('L', (w, h)); d = ImageDraw.Draw(shape); z = lambda *b: tuple(round(v*s) for v in b)
    d.rounded_rectangle(z(1, 1.6, 121, 110.5), 1.2*s, fill=255); d.rounded_rectangle(z(7.8, 100, 114.3, 135), 1.4*s, fill=255); d.rectangle(z(13, 0, 109, 1.5), fill=0)
    grain = np.array(Image.fromarray(R.integers(0, 255, (h, w), 'uint8')).filter(ImageFilter.GaussianBlur(s*.12))).astype(float); grain = (grain-grain.mean())/grain.std()
    m = np.array(shape.filter(ImageFilter.GaussianBlur(s*.5))).astype(float)/255; gy, gx = np.gradient(m); v = 126-np.linspace(0, 12, h)[:, None]+grain*3+(gx+gy)*s*40; a = np.zeros((h, w, 4), 'uint8')
    for k, t in enumerate((1, .965, .99)): a[:, :, k] = np.clip(v*t, 20, 230)
    a[:, :, 3] = np.array(shape); a = Image.fromarray(a); d = ImageDraw.Draw(a); dark, light = (72, 68, 72, 255), (158, 153, 158, 255); x0, x1 = 19.9, 45.4
    def line(c, t, *p): d.line([(x*s, y*s) for x, y in p], fill=c, width=max(1, round(t*s)))
    d.rectangle(z(x0, 1.6, x1, 18), fill=(66, 63, 67, 255))
    for k in range(4): line((98, 94, 99, 255), .5, (x0+1.6, 3.6+k*3.6), (x1-.4, 3.6+k*3.6)); line((40, 38, 42, 255), .5, (x0+1.6, 4.2+k*3.6), (x1-.4, 4.2+k*3.6))
    for k in range(28): y = 18.8+k*3.63; d.rounded_rectangle(z(x0+.5, y, x1-.4, y+2.8), .4*s, fill=(119, 115, 119, 255)); line(light, .3, (x0+.8, y+.2), (x1-.8, y+.2)); line(dark, .55, (x0+.5, y+3.1), (x1-.4, y+3.1))
    d.rounded_rectangle(z(x0+.4, 122, x1-.3, 134.6), .8*s, outline=dark, width=round(.35*s)); line(light, .25, (x0+1.2, 122.7), (x1-1, 122.7))
    for x in (x0, x1): line(dark, .45, (x, 1.6), (x, 135)); line(light, .25, (x+.45, 1.6), (x+.45, 135))
    line(dark, .4, (48.6, 1.6), (48.6, 93.2), (106.2, 93.2), (106.2, 1.6)); line(light, .25, (49, 93.7), (106.6, 93.7), (106.6, 1.6))
    d.polygon([(56.3*s, 101.2*s), (67.9*s, 101.2*s), (62.1*s, 110.8*s)], fill=(104, 100, 104, 255)); line(dark, .4, (67.9, 101.2), (56.3, 101.2), (62.1, 110.8)); line(light, .3, (62.1, 110.8), (67.9, 101.2))
    l = label.front().crop((px(label.BLEED), px(label.BLEED+label.FOLD), px(label.BLEED+label.W), px(label.BLEED+label.H))).resize((round(label.W*s), round((label.H-label.FOLD)*s)), Image.LANCZOS); m = Image.new('L', l.size); ImageDraw.Draw(m).rounded_rectangle((0, -9*s, l.width-1, l.height-1), 1.6*s, fill=255); a.paste(l, (round(49.7*s), round(2*s)), m); return a
def shade(a, k): b = Image.new('RGBA', a.size, (0, 0, 0, int(255*k))); a = a.copy(); a.alpha_composite(b); return a
def mock():
    import booklet
    Z = 2; o = style.sea(1920*Z, 1280*Z, [(206, 212, 226), (150, 158, 186), (78, 82, 118)]); sh = Image.new('L', o.size); d = ImageDraw.Draw(sh); v = lambda *p: [(x*Z, y*Z) for x, y in p]
    box = v((205, 120), (915, 75), (915, 1170), (205, 1110)); side = v((92, 160), (205, 120), (205, 1110), (92, 1058)); bk = v((1040, 70), (1800, 42), (1826, 612), (1066, 640)); ct = v((1085, 690), (1585, 655), (1632, 1210), (1132, 1245))
    for p in (box, side, bk): d.polygon([(x+18*Z, y+26*Z) for x, y in p], fill=150)
    o.paste((24, 22, 50, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(22*Z))); warp(o, shade(spine(), .3), side); warp(o, front(), box); warp(o, booklet.p1(), bk)
    a = cartridge(); e = Image.new('RGBA', a.size, (58, 55, 60, 255)); e.putalpha(a.split()[3]); sh = Image.new('RGBA', o.size); warp(sh, e, [(x+20*Z, y+26*Z) for x, y in ct]); o.paste((24, 22, 50, 255), (0, 0), sh.split()[3].filter(ImageFilter.GaussianBlur(10*Z)).point(lambda v: v*6//10))
    for k in range(14*Z, 0, -2): warp(o, e, [(x+k*.5, y+k) for x, y in ct])
    warp(o, a, ct); return o.resize((1920, 1280), Image.LANCZOS).convert('RGB')
if __name__ == '__main__': n = net().convert('RGB'); n.save('box.pdf', resolution=300, quality=92); n.resize((2100, 1485), Image.LANCZOS).save('../build/box.png'); front().convert('RGB').save('box-front.png'); mock().save('mock.png')
