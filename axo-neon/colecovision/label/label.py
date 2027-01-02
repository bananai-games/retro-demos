"""The label of a real cartridge, in the manner of those of 1982: front.png, and sheet.pdf, an
A4 page to print at 100%, with a card for the back. And cover.png, a picture for a page or a box.
Needs Axo Neon's own figures (../../../../axo-neon/art/frames). No official size was found: 70 by
89 mm comes from collectors' templates and pictures. The top strip folds over the cartridge's end.
Measure yours first, then: python label.py 70 89 18.5 (width, height, strip, in mm)."""
import os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__))); F = '../../../../axo-neon/art/frames/'; FONT = '../../../dreamcast/assets/outfit-variable.ttf'
W, H, STRIP = (float(a) for a in (sys.argv[1:4] or (70, 89, 18.5))); DPI, BLEED = 600, 3
def px(mm): return round(mm*DPI/25.4)
def font(mm, weight): f = ImageFont.truetype(FONT, px(mm)); f.set_variation_by_axes([weight]); return f
def fig(name, mm, flip=False, turn=0):
    a = Image.open(F+name+'.png').convert('RGBA'); a = a.crop(a.getbbox()); a = a.resize((px(mm), round(a.height*px(mm)/a.width)), Image.LANCZOS)
    if flip: a = a.transpose(0)
    return a.rotate(turn, Image.BICUBIC, expand=True) if turn else a
def sea(w, h, stops):
    y = np.linspace(0, len(stops)-1.001, h); k = y.astype(int); f = (y-k)[:, None]; s = np.array(stops, float); return Image.fromarray(np.repeat((s[k]*(1-f)+s[k+1]*f)[:, None], w, 1).astype('uint8')).convert('RGBA')
DEEP = [(70, 205, 245), (58, 120, 238), (72, 62, 190), (38, 22, 96), (16, 8, 44)]
def glow(o, a, x, y, mm=1.6, tint=(120, 240, 255), k=.8):
    big = Image.new('L', o.size); big.paste(a.split()[3], (x, y)); big = big.filter(ImageFilter.GaussianBlur(px(mm))).point(lambda v: int(v*k)); l = Image.new('RGBA', o.size, tint+(0,)); l.putalpha(big); o.alpha_composite(l)
def put(o, a, mx, my, **k): x, y = px(mx)-a.width//2, px(my)-a.height//2; glow(o, a, x, y, **k); o.alpha_composite(a, (max(x, 0), max(y, 0))) if x >= 0 and y >= 0 else o.paste(a, (x, y), a)
def bubble(o, mx, my, mm):
    r = px(mm/2); s = Image.new('RGBA', (r*2+4, r*2+4)); d = ImageDraw.Draw(s); d.ellipse((2, 2, r*2, r*2), fill=(170, 240, 255, 38), outline=(205, 250, 255, 215), width=max(2, r//11)); d.arc((r*.38, r*.38, r*1.62, r*1.62), 195, 255, fill=(255, 255, 255, 235), width=max(3, r//7)); o.alpha_composite(s, (max(0, px(mx)-r), max(0, px(my)-r)))
def words(o, text, mx, my, mm, weight, fill, anchor='mm', rim=0, rimfill=(22, 8, 60, 255), most=None):
    f = font(mm, weight)
    while most and f.getlength(text) > px(most): mm *= .97; f = font(mm, weight)
    ImageDraw.Draw(o).text((px(mx), px(my)), text, font=f, fill=fill, anchor=anchor, stroke_width=px(rim), stroke_fill=rimfill)
def name(o, text, mx, my, mm, most):
    f = font(mm, 900)
    while f.getlength(text) > px(most): mm *= .98; f = font(mm, 900)
    def mask(rim): m = Image.new('L', o.size); ImageDraw.Draw(m).text((px(mx), px(my)), text, font=f, fill=255, anchor='mm', stroke_width=px(rim), stroke_fill=255); return m
    a = mask(2.2); g = Image.new('RGBA', o.size, (255, 90, 200, 0)); g.putalpha(a.filter(ImageFilter.GaussianBlur(px(1.3))).point(lambda v: int(v*.85))); o.alpha_composite(g); o.paste((22, 8, 60, 255), (0, 0), a); o.paste((255, 255, 255, 255), (0, 0), mask(.65))
    m = mask(0); t, b = m.getbbox()[1], m.getbbox()[3]; c = np.zeros((o.height, o.width, 3)); y = np.clip((np.arange(o.height)-t)/(b-t), 0, 1)[:, None]; c[:] = (np.array((255, 96, 190))*(1-y)+np.array((255, 205, 84))*y)[:, None]; o.paste(Image.fromarray(c.astype('uint8')), (0, 0), m)
def maker(o, mx, my, mm):
    """The B on its blue, and the name; `mx` is its left side."""
    s = px(mm); b = Image.open('../../../../bananai/public/assets/icons/icon-512.png').convert('RGBA').resize((s, s), Image.LANCZOS); m = Image.new('L', (s*4, s*4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, s*4-1, s*4-1), s*4*.22, fill=255); b.putalpha(m.resize((s, s), Image.LANCZOS)); o.alpha_composite(b, (px(mx), px(my)-s//2)); words(o, 'bananai.games', mx+mm+1.4, my, mm*.56, 700, (255, 255, 255, 255), 'lm')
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
WHITE, PINK, SUN = (255, 255, 255, 255), (255, 104, 190, 255), (255, 214, 92, 255)
def logo(o, mx, my, mm, most, anchor='mm'):
    """Flat, as they were printed then: pink, a black line, a yellow one."""
    f = font(mm, 900)
    while f.getlength('AXO NEON') > px(most): mm *= .98; f = font(mm, 900)
    for rim, c in ((.105, SUN), (.06, (0, 0, 0, 255)), (0, PINK)): ImageDraw.Draw(o).text((px(mx), px(my)), 'AXO NEON', font=f, fill=c, anchor=anchor, stroke_width=px(mm*rim), stroke_fill=c)
def pixels(mm):
    """The axolotl of the game itself, dot by dot."""
    L = open('../assets/sprites.txt').read().split('\n'); k = next(n for n, l in enumerate(L) if l.startswith('axo_stand')); g = [l.split()[0] for l in L[k+1:k+17]]; a = Image.new('RGBA', (16, 16))
    for y, r in enumerate(g):
        for x, c in enumerate(r): a.putpixel((x, y), {'#': PINK, 'o': WHITE}.get(c, (0, 0, 0, 0)))
    return a.resize((px(mm), px(mm)), 0)
def brand(o, mx, my, mm, middle=False):
    """Who presents it: the B and the name on two lines."""
    f = font(mm*.56, 800); w = mm+mm*.18+max(f.getlength(t) for t in ('BANANAI', 'GAMES'))*25.4/DPI
    if middle: mx -= w/2
    s = px(mm); b = Image.open('../../../../bananai/public/assets/icons/icon-512.png').convert('RGBA').resize((s, s), Image.LANCZOS); m = Image.new('L', (s*4, s*4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, s*4-1, s*4-1), s*4*.22, fill=255); b.putalpha(m.resize((s, s), Image.LANCZOS)); o.alpha_composite(b, (px(mx), px(my)-s//2))
    for t, dy in (('BANANAI', -.25), ('GAMES', .25)): words(o, t, mx+mm*1.18, my+dy*mm, mm*.56, 800, WHITE, 'lm')
def front():
    w, h = W+2*BLEED, H+2*BLEED; o = Image.new('RGBA', (px(w), px(h)), (0, 0, 0, 255)); d = ImageDraw.Draw(o); top = BLEED+STRIP; c = w/2
    brand(o, BLEED+4.5, BLEED+STRIP/2, 7); logo(o, w-BLEED-5.3, BLEED+STRIP/2, 7.4, W*.42, 'rm')
    d.rounded_rectangle((px(BLEED+2.5), px(top+1), px(w-BLEED-2.5), px(h-BLEED-3)), px(2.4), outline=WHITE, width=px(.55))
    k = (H-STRIP-4)/66.5
    brand(o, c, top+11*k, 11, True); words(o, 'PRESENTS', c, top+19.6*k, 3, 500, WHITE)
    o.alpha_composite(pixels(8.5), (px(BLEED+6.5), px(top+21.3*k))); logo(o, c, top+34.6*k, 15, W-14)
    words(o, '100 CAVES', c, top+43.4*k, 3.6, 700, SUN); words(o, 'For ColecoVision with Super Game Module', c, top+48.6*k, 2.9, 600, WHITE, most=W-14)
    y = top+54*k
    for t in ('AXO NEON and its characters \u00a9 2027 Bananai. A free game: copy it', 'unchanged and at no charge. Not made, licensed or approved by the', 'owners of the ColecoVision and Super Game Module names.', 'Program, pictures and music made with Claude. bananai.games'): words(o, t, BLEED+6.5, y, 1.75, 600, WHITE, 'lm', most=W-13); y += 2.5*k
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
    f = 38+BLEED+STRIP; d.line((px(15), px(f), px(19), px(f)), fill=black, width=3); d.line((px(21+W+2*BLEED), px(f), px(25+W+2*BLEED), px(f)), fill=black, width=3)          # where it folds
    d.text((px(105), px(14)), 'Axo Neon for ColecoVision: the label', font=font(6, 800), fill=black, anchor='mm')
    for k, t in enumerate(('Print at 100% ("actual size"), on glossy sticker paper. This bar must measure 50 mm:', f'No official size was found. Measure your cartridge before cutting; for another size: python label.py {W:g} {H:g} {STRIP:g}', 'You may print this label for the free game, for yourself or a friend. Not for sale without asking: bananai.games')): d.text((px(105), px(226+k*12 if k else 222)), t, font=font(3.4, 500), fill=black, anchor='mm')
    d.rectangle((px(80), px(227), px(130), px(229)), fill=black); o.save('sheet.pdf', resolution=DPI, quality=93)
    o.resize((1050, 1485), Image.LANCZOS).save('../build/sheet-label.png')
if __name__ == '__main__':
    a = front(); cover().convert('RGB').save('cover.png', dpi=(DPI, DPI)); a.convert('RGB').save('front.png', dpi=(DPI, DPI)); sheet([(a, 20, 38, f'Front, {W:g} x {H:g} mm; fold {STRIP:g} mm from the top'), (back(), 115, 38, f'Back, {W:g} x 56 mm')])
