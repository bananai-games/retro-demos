"""The label: front.png, and sheet.pdf, an A4 page to print at 100%, with a card for the back. 55.4 by 97.3 mm,
of which 7.2 fold over the top, is the collectors' measure (nesdev wiki, Stone Age Gamer): python label.py 55.4 97.3 7.2"""
from common import *
import box
W, H, FOLD = (float(a) for a in ((os.path.basename(sys.argv[0]) == 'label.py' and sys.argv[1:4]) or (55.4, 97.3, 7.2))); BLEED = 3
def front():
    """With BLEED all around."""
    w, h = W+2*BLEED, H+2*BLEED; o = stars(w, h, 4); t = BLEED+FOLD; k = W/126; z = squeezed('AXO NEON', 3.6, 25, PINK); o.alpha_composite(z, (px(BLEED+3), px(BLEED+FOLD/2)-z.height//2)); at(o, pill(18, SILVER), w-BLEED-21, BLEED+FOLD/2-1.9)
    m = BLEED+4; pw = W-8; ph = 43; at(o, picture(pw, ph, pw/92), m, t+4); ImageDraw.Draw(o).rectangle((px(m), px(t+4), px(m+pw), px(t+4+ph)), outline=WHITE, width=px(.2)); box.band(o, 0, t+47.5, w, .47)
    at(o, aslant(pill(20, RED), box.SLOPE), m, t+61.5); a = Image.new('RGBA', (px(26), px(8)))
    for s, y in (('A FREE GAME', .3), ('FOR YOUR NES', 3.5)): z = squeezed(s, 2.4, 22 if y > 1 else 20, SUN, .2, 'b'); a.alpha_composite(z, (px(26)-z.width, px(y)))
    at(o, aslant(a, box.SLOPE), w-BLEED-4-26, t+58); at(o, icon(11), m, t+73); at(o, seal(13.5, SILVER), w-BLEED-4-13.5, t+72.5)
    text(o, 'Unofficial: not made, licensed', w/2+.2, t+84.2, 1.15, '', (180, 184, 196, 255), 'ms', most=14); text(o, 'or approved by Nintendo.', w/2+.2, t+85.8, 1.15, '', (180, 184, 196, 255), 'ms', most=14); return o
BACK = (('b', 'How to play'), ('', 'Control Pad: walk.  A: jump.  B: blow a bubble.'), ('', 'START: pause.  SELECT: one or two players.'), ('', 'Catch them, burst the bubbles, take the fruit.'), ('', 'Hold A to ride on a bubble.'), ('', 'Only lightning bubbles hurt the giant.'), ('', 'A password every fifth cave.'),
    ('b', 'Free game, 2027. Made with Claude.'), ('', 'Copy it freely, unchanged and at no charge.'), ('', 'Code: MIT. Characters and names: (c) Bananai.'), ('', 'github.com/bananai-games/retro-demos'), ('', 'Unofficial: not made, licensed or approved by Nintendo.'))
def back():
    o = stars(70+2*BLEED, 50+2*BLEED, 9); y = BLEED+6
    for n, t in BACK: y += 1.4 if n and y > 20 else 0; text(o, t, BLEED+4, y, 2.9 if n else 2.35, n, PINK if n else WHITE, most=62); y += 3.9 if n else 3.35
    return o
def sheet():
    o = Image.new('RGB', (px(210), px(297)), 'white'); d = ImageDraw.Draw(o); black = (0, 0, 0)
    for im, x, y, t in ((front(), 30, 42, f'Front, {W:g} x {H:g} mm; fold {FOLD:g} mm from the top'), (front(), 30, 166, 'The same, in case the first goes wrong'), (back(), 115, 42, 'For the back, 70 x 50 mm')):
        o.paste(im.convert('RGB'), (px(x), px(y))); w, h = im.width*25.4/style.DPI, im.height*25.4/style.DPI
        for a in (x+BLEED, x+w-BLEED): d.line((px(a), px(y-5), px(a), px(y-1)), fill=black, width=3); d.line((px(a), px(y+h+1), px(a), px(y+h+5)), fill=black, width=3)
        for b in (y+BLEED, y+h-BLEED): d.line((px(x-5), px(b), px(x-1), px(b)), fill=black, width=3); d.line((px(x+w+1), px(b), px(x+w+5), px(b)), fill=black, width=3)
        text(o, t, x+w/2, y-7, 2.9, 'b', black, 'ms')
        if h > 90: [d.line((px(a), px(y+BLEED+FOLD), px(a+4), px(y+BLEED+FOLD)), fill=black, width=3) for a in (x-5, x+w+1)]
    text(o, 'Axo Neon for NES: the label', 105, 17, 6, 'b', black, 'ms')
    for k, t in enumerate(('Print at 100% ("actual size")', 'on glossy sticker paper.', 'This bar must measure 50 mm:')): text(o, t, 118, 125+k*5, 3.3, '', black)
    d.rectangle((px(118), px(138.5), px(168), px(140.5)), fill=black); para(o, f'These are collectors\' measures, not official ones. Measure your cartridge before cutting; for another size:\npython label.py {W:g} {H:g} {FOLD:g}\nRound the corners by 1.6 mm.\nYou may print this label for the free game, for yourself or a friend. Not for sale without asking: bananai.games', 118, 149, 72, 3.3, '', black); o.save('sheet.pdf', resolution=style.DPI, quality=93); o.resize((1050, 1485), Image.LANCZOS).save('../build/sheet-label.png')
if __name__ == '__main__': a = front(); b = px(BLEED); a.crop((b, b, a.width-b, a.height-b)).convert('RGB').save('front.png', dpi=(style.DPI,)*2); sheet()
