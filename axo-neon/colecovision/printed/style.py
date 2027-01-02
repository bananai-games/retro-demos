"""What the label, the box and the booklet have in common. Needs Axo Neon's own figures
(../../../../axo-neon/art/frames) and the maker's tile; the lettering is Outfit and, for the
maker's name, Baloo 2 (assets/baloo2-OFL.txt)."""
import os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__))); F = '../../../../axo-neon/art/frames/'; FONT = '../../../dreamcast/assets/outfit-variable.ttf'
DPI, BLEED = 600, 3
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
def baloo(mm): return ImageFont.truetype('assets/baloo2-latin.woff2', px(mm))           # the face of the site's name
def tile(mm):
    s = px(mm); b = Image.open('../../../../bananai/public/assets/icons/icon-512.png').convert('RGBA').resize((s, s), Image.LANCZOS); m = Image.new('L', (s*4, s*4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, s*4-1, s*4-1), s*4*.22, fill=255); b.putalpha(m.resize((s, s), Image.LANCZOS)); return b
def brand(o, mx, my, mm, middle=False, fill=(255, 255, 255, 255)):
    """Who presents it: the B and the name on two lines."""
    f = baloo(mm*.7); w = mm*1.16+max(f.getlength(t) for t in ('Bananai', 'Games'))*25.4/DPI
    if middle: mx -= w/2
    o.alpha_composite(tile(mm), (px(mx), px(my)-px(mm)//2)); d = ImageDraw.Draw(o)
    for t, dy in (('Bananai', -.03), ('Games', .5)): d.text((px(mx+mm*1.16), px(my+dy*mm)), t, font=f, fill=fill, anchor='ls')
def oneline(o, mx, my, mm, fill, anchor='ls', rim=0, rimfill=None): ImageDraw.Draw(o).text((px(mx), px(my)), 'Bananai.Games', font=baloo(mm), fill=fill, anchor=anchor, stroke_width=px(rim), stroke_fill=rimfill)
