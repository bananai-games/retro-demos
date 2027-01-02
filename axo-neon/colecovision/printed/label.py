"""The label of a real cartridge, in the manner of those of 1982: front.png, and sheet.pdf, an
A4 page to print at 100%, with a card for the back. And cover.png, a picture for a page or a box.
No official size was found: 70 by
89 mm comes from collectors' templates and pictures. The top strip folds over the cartridge's end.
Measure yours first, then: python label.py 70 89 18.5 (width, height, strip, in mm)."""
from style import *
W, H, STRIP = (float(a) for a in ((__name__ == '__main__' and sys.argv[1:4]) or (70, 89, 18.5)))
def cover():
    """With BLEED all around: nothing that matters nearer than 4 mm to the cut."""
    w, h = W+2*BLEED, H+2*BLEED; o = sea(px(w), px(h), DEEP); r = Image.new('L', o.size); d = ImageDraw.Draw(r); q = lambda a, b: (px(a), px(b))
    for x, k in ((6, 7), (24, 4), (41, 9), (61, 5)): d.polygon([q(x, 0), q(x+k, 0), q(x+k*2-20, h), q(x-22-k, h)], fill=58)
    o.paste((190, 250, 255, 255), (0, 0), r.filter(ImageFilter.GaussianBlur(px(1))))
    R = random.Random(7)
    for _ in range(26): bubble(o, R.uniform(0, w), R.uniform(h*.3, h*.95), R.choice((1, 1.4, 2, 2.6, 3.4)))
    put(o, fig('boss-spit', w*.68), w*.64, h*.525, mm=3, tint=(255, 120, 220), k=.55)
    put(o, fig('one-jump', w*.47), w*.26, h*.655, mm=1.8, tint=(255, 170, 225))
    for x, y, n, mm in ((w*.15, h*.375, 'urchin-calm0', 9),): put(o, fig(n, mm), x, y, mm=.6, k=.3); bubble(o, x, y, mm*1.45)
    put(o, fig('fruit-banana', 7.5, turn=12), w*.56, h*.79, mm=.8, tint=(255, 230, 120))
    name(o, 'AXO NEON', w/2, BLEED+10, 17, W-9)
    words(o, '100 CAVES', w*.36, BLEED+20.3, 5.2, 800, (255, 255, 255, 255), rim=.55)
    foot = Image.new('RGBA', (o.width, px(BLEED+14)), (14, 7, 40, 225)); o.alpha_composite(foot, (0, o.height-foot.height)); ImageDraw.Draw(o).rectangle((0, o.height-foot.height, o.width, o.height-foot.height+px(.5)), fill=(255, 104, 190, 255))
    y = h-BLEED-7.2; maker(o, BLEED+4, y, 6.4); words(o, 'for ColecoVision', w-BLEED-4, y-1.9, 3.3, 700, (255, 214, 92, 255), 'rm'); words(o, 'Super Game Module required', w-BLEED-4, y+2, 2.3, 600, (190, 235, 255, 255), 'rm', most=W*.38); return o.crop((px(BLEED), px(BLEED), o.width-px(BLEED), o.height-px(BLEED)))
def front():
    w, h = W+2*BLEED, H+2*BLEED; o = Image.new('RGBA', (px(w), px(h)), (0, 0, 0, 255)); d = ImageDraw.Draw(o); top = BLEED+STRIP; c = w/2
    brand(o, BLEED+4.5, BLEED+STRIP/2, 7.2); logo(o, w-BLEED-5.3, BLEED+STRIP/2, 7.4, W*.42, 'rm')
    d.rounded_rectangle((px(BLEED+2.5), px(top+1), px(w-BLEED-2.5), px(h-BLEED-3)), px(2.4), outline=WHITE, width=px(.55))
    k = (H-STRIP-4)/66.5
    brand(o, c, top+10.6*k, 12.5, True); words(o, 'PRESENTS', c, top+19.6*k, 3, 500, WHITE)
    o.alpha_composite(pixels(8.5), (px(BLEED+6.5), px(top+21.3*k))); logo(o, c, top+34.6*k, 15, W-14)
    words(o, '100 CAVES', c, top+43.4*k, 3.6, 700, SUN); words(o, 'For ColecoVision with Super Game Module', c, top+48.6*k, 2.9, 600, WHITE, most=W-14)
    y = top+54*k
    for t in ('AXO NEON and its characters \u00a9 2027 Bananai. A free game: copy it', 'unchanged and at no charge. Not made, licensed or approved by the', 'owners of the ColecoVision and Super Game Module names.', 'Program, pictures and music made with Claude. bananai.games'): words(o, t, BLEED+6.5, y, 1.75, 600, WHITE, 'lm', most=W-13); y += 2.5*k
    return o
def europe():
    """The same label in the manner of those sold in Europe: a black panel, and a white one below."""
    w, h = W+2*BLEED, H+2*BLEED; o = Image.new('RGBA', (px(w), px(h)), (0, 0, 0, 255)); d = ImageDraw.Draw(o); top = BLEED+STRIP; c = w/2; k = (H-STRIP)/70.5; a, b = BLEED+2.5, w-BLEED-2.5
    brand(o, BLEED+4.5, BLEED+STRIP/2, 7.2); logo(o, w-BLEED-5.3, BLEED+STRIP/2, 7.4, W*.42, 'rm')
    d.rounded_rectangle((px(a), px(top+1.5), px(b), px(top+38*k)), px(3), outline=WHITE, width=px(.7)); d.rounded_rectangle((px(a), px(top+40*k), px(b), px(h-BLEED-2.5)), px(3), fill=(244, 240, 226, 255))
    brand(o, c, top+10.5*k, 10.5, True); logo(o, c, top+27*k, 14.5, W-13); ink = (16, 16, 20, 255)
    for t, y, mm, z in (('HIGH RESOLUTION', 44.8, 3.5, 600), ('CARTRIDGE FOR THE', 49, 3.5, 600), ('ColecoVision', 54.3, 5.2, 800), ('CONSOLE', 59.2, 3.5, 600), ('Super Game Module required. 100 caves, one player.', 63, 1.9, 700), ('\u00a9 2027 Bananai. A free, unofficial game: not approved by the owners of those names.', 65.7, 1.45, 600)): words(o, t, c, top+y*k, mm, z, ink, most=W-10)
    return o
BACK = [('b', 'How to play'), ('', 'Stick: walk.  Left button (or up): jump.'), ('', 'Right button: blow a bubble.  * or #: pause.'), ('', 'Trap the enemies, burst the bubbles, take the fruit.'), ('', 'Hold jump to ride on bubbles.'), ('', 'Only lightning bubbles hurt the giant.'), ('', 'A password every fifth cave.'),
    ('b', 'Free game, 2027. Made with Claude.'), ('', 'Copy the ROM freely, unchanged and at no charge.'), ('', 'Code: MIT. Characters and names: (c) Bananai.'), ('', 'github.com/bananai-games/retro-demos'), ('', 'Needs the Super Game Module. An unofficial game, not'), ('', 'made or approved by the owners of the ColecoVision name.')]
def back():
    w, h = W+2*BLEED, 56+2*BLEED; o = Image.new('RGBA', (px(w), px(h)), (0, 0, 0, 255)); ImageDraw.Draw(o).rounded_rectangle((px(BLEED+2.5), px(BLEED+2.5), px(w-BLEED-2.5), px(h-BLEED-2.5)), px(2.4), outline=WHITE, width=px(.55)); y = BLEED+6
    for k, t in BACK:
        if k and y > 20: y += 1.6
        words(o, t, BLEED+5.5, y, 3 if k else 2.45, 800 if k else 500, SUN if k else WHITE, 'lm', most=W-11); y += 4.1 if k else 3.3
    return o
def sheet(parts):
    o = Image.new('RGB', (px(210), px(297)), 'white'); d = ImageDraw.Draw(o); black = (0, 0, 0)
    for im, x, y, t in parts:
        o.paste(im.convert('RGB'), (px(x), px(y))); w, h = im.width*25.4/DPI, im.height*25.4/DPI
        for a in (x+BLEED, x+w-BLEED): d.line((px(a), px(y-5), px(a), px(y-1)), fill=black, width=3); d.line((px(a), px(y+h+1), px(a), px(y+h+5)), fill=black, width=3)
        for b in (y+BLEED, y+h-BLEED): d.line((px(x-5), px(b), px(x-1), px(b)), fill=black, width=3); d.line((px(x+w+1), px(b), px(x+w+5), px(b)), fill=black, width=3)
        d.text((px(x+w/2), px(y-7.5)), t, font=font(3, 600), fill=black, anchor='mm')
    for f in (30+BLEED+STRIP, 136+BLEED+STRIP): d.line((px(15), px(f), px(19), px(f)), fill=black, width=3); d.line((px(21+W+2*BLEED), px(f), px(25+W+2*BLEED), px(f)), fill=black, width=3)          # where it folds
    d.text((px(105), px(11)), 'Axo Neon for ColecoVision: the label', font=font(6, 800), fill=black, anchor='mm')
    for k, t in enumerate(('Print at 100% ("actual size"), on glossy sticker paper. This bar must measure 50 mm:', f'No official size was found. Measure your cartridge before cutting; for another size: python label.py {W:g} {H:g} {STRIP:g}', 'You may print this label for the free game, for yourself or a friend. Not for sale without asking: bananai.games')): d.text((px(105), px(250+k*9 if k else 244)), t, font=font(3.4, 500), fill=black, anchor='mm')
    d.rectangle((px(80), px(248), px(130), px(250)), fill=black); o.save('sheet.pdf', resolution=DPI, quality=93)
    o.resize((1050, 1485), Image.LANCZOS).save('../build/sheet-label.png')
if __name__ == '__main__':
    a = front(); cover().convert('RGB').save('cover.png', dpi=(DPI, DPI)); a.convert('RGB').save('front.png', dpi=(DPI, DPI)); e = europe(); e.convert('RGB').save('front-europe.png', dpi=(DPI, DPI)); sheet([(a, 20, 30, f'Front, {W:g} x {H:g} mm; fold {STRIP:g} mm from the top'), (e, 20, 136, 'Or this front, in the European manner'), (back(), 115, 30, f'Back, {W:g} x 56 mm')])
