"""What the label, the box and the booklet have in common. They follow the black boxes of 1985: stars, a
picture in large dots, a silver band aslant. Nothing of the maker's is copied: names, pictures, seal and
signs are our own. Needs Axo Neon's figures (../../../../axo-neon/art/frames), ../build/chr.bin (sh build.sh)
and Arial and Segoe Script as Windows has them; the maker's name is in Baloo 2."""
import os, sys, math, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../colecovision/printed')); import style; sys.path.pop(0)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(HERE); style.DPI = 300 if os.path.basename(sys.argv[0]) != 'label.py' else 600
from style import px, fig, tile
WF = 'C:/Windows/Fonts/'; BLACK, WHITE, SILVER = (8, 8, 12, 255), (255, 255, 255, 255), (184, 190, 204, 255); PINK, SUN, BLUE, RED = (255, 104, 190, 255), (250, 184, 40, 255), (36, 104, 214, 255), (222, 40, 52, 255)
def baloo(mm): return ImageFont.truetype('../../colecovision/printed/assets/baloo2-latin.woff2', px(mm))
def face(n, mm): return ImageFont.truetype(WF+{'': 'arial.ttf', 'b': 'arialbd.ttf', 'i': 'ariali.ttf', 'bi': 'arialbi.ttf', 'x': 'ariblk.ttf', 'hand': 'segoescb.ttf', 'serif': 'georgiai.ttf'}[n], px(mm))
def panel(w, h, c=BLACK): return Image.new('RGBA', (px(w), px(h)), c)
def text(o, t, x, y, mm, n='', fill=WHITE, anchor='ls', most=None):
    f = face(n, mm)
    while most and f.getlength(t) > px(most): mm *= .98; f = face(n, mm)
    ImageDraw.Draw(o).text((px(x), px(y)), t, font=f, fill=fill, anchor=anchor); return f.getlength(t)*25.4/style.DPI
def para(o, t, x, y, w, mm, n='', fill=WHITE, lead=1.3):
    f = face(n, mm)
    for l in t.split('\n'):
        line = ''
        for k in l.split(' ')+[None]:
            if k is None or f.getlength(line+' '+k) > px(w): text(o, line, x, y, mm, n, fill); y += mm*lead; line = k or ''
            else: line = (line+' '+k).strip()
    return y
def stars(w, h, seed=3):
    o = panel(w, h); R = random.Random(seed); d = ImageDraw.Draw(o)
    for _ in range(int(w*h/55)):
        x, y = R.uniform(0, o.width), R.uniform(0, o.height); r = px(R.choice((.05, .05, .07, .09, .14))); c = R.choice(((255, 255, 255), (255, 190, 170), (170, 200, 255), (255, 230, 170))); k = R.uniform(.35, 1); d.ellipse((x-r, y-r, x+r, y+r), fill=tuple(int(v*k) for v in c)+(255,))
    for _ in range(int(w*h/2600)+1):
        x, y = R.uniform(0, o.width), R.uniform(0, o.height); g = Image.new('L', o.size); r = px(.42); ImageDraw.Draw(g).ellipse((x-r, y-r, x+r, y+r), fill=255); o.paste((130, 180, 255, 255), (0, 0), g.filter(ImageFilter.GaussianBlur(px(.25))).point(lambda v: v*3//4)); r = px(.13); d.ellipse((x-r, y-r, x+r, y+r), fill=WHITE)
    return o
def aslant(a, slope, lean=0):
    """Goes up to the right: uprights stay upright, or lean."""
    w, h = a.size; rise = int(w*slope); extra = int(h*lean); return a.transform((w+extra, h+rise), Image.AFFINE, (1, lean, -extra, slope, 1+slope*lean, -rise-slope*extra), Image.BICUBIC)
def squeezed(t, h, w, fill, lean=0, n='x'):
    """Words of that height and width, in mm."""
    f = face(n, h*1.5); b = f.getbbox(t); a = Image.new('RGBA', (b[2]-b[0], b[3]-b[1])); ImageDraw.Draw(a).text((-b[0], -b[1]), t, font=f, fill=fill); a = a.resize((px(w), px(h)), Image.LANCZOS); return aslant(a, 0, lean) if lean else a
def at(o, a, x, y): o.alpha_composite(a, (max(0, px(x)), max(0, px(y))))
def pill(w, c, fill=None):
    """The maker's name as it is on the site, in a rounded line."""
    h = w*.21; o = Image.new('RGBA', (px(w), px(h))); d = ImageDraw.Draw(o); d.rounded_rectangle((0, 0, o.width-1, o.height-1), px(h/2), outline=c, width=px(h*.1), fill=fill); m = h*.74; f = baloo(m)
    while f.getlength('Bananai.Games') > px(w-h*.9): m *= .98; f = baloo(m)
    d.text((o.width/2, o.height*.5), 'Bananai.Games', font=f, fill=c, anchor='mm'); return o
def seal(mm, c, back=BLACK, lines=('THIS GAME IS FREE:', 'COPY IT, SHARE IT,', 'AND PLAY IT', 'TOGETHER')):
    """Ours, and it promises what we can keep."""
    o = Image.new('RGBA', (px(mm)*2,)*2); d = ImageDraw.Draw(o); r = o.width/2; p = []
    for k in range(96): a = k*math.tau/96; q = r*(.995 if k % 2 else .93); p.append((r+q*math.cos(a), r+q*math.sin(a)))
    d.polygon(p, fill=c); d.ellipse((r*.2, r*.2, r*1.8, r*1.8), fill=back); d.ellipse((r*.24, r*.24, r*1.76, r*1.76), fill=back, outline=c, width=max(1, int(r*.018))); o = o.resize((px(mm),)*2, Image.LANCZOS); g = pill(mm*.72, c, back); o.alpha_composite(g, ((o.width-g.width)//2, (o.height-g.height)//2))
    for t, y in zip(lines, (.27, .35, .695, .775)): text(o, t, mm/2, mm*y, mm*.068, 'b', c, 'mm', most=mm*(.5 if y in (.27, .775) else .6))
    return o
def sprite(k, tones):
    """A figure of the game itself by its number: 0 nothing, 1 rim, 2 body, 3 light."""
    c = open('../build/chr.bin', 'rb').read(); base = FIG*1024+k*64; a = Image.new('RGBA', (16, 16))
    for t in range(4):
        b = c[base+t*16:base+t*16+16]
        for y in range(8):
            for x in range(8):
                v = (b[y] >> 7-x & 1) | (b[y+8] >> 7-x & 1)*2
                if v: a.putpixel((t//2*8+x, t % 2*8+y), tones[v])
    return a
import re; H = open('../build/data.h').read(); FIG = int(re.search(r'CHR_FIGURES (\d+)', H)[1]); NAMES = [n.strip()[2:].lower() for n in re.search(r'enum \{ (S_.*?) \}', H)[1].split(',')]
def figure(n, mm, tones): return sprite(NAMES.index(n), tones).resize((px(mm),)*2, 0)
SHOW = {'pink': {1: (20, 8, 40, 255), 2: PINK, 3: WHITE}, 'cyan': {1: (20, 8, 40, 255), 2: (80, 214, 232, 255), 3: WHITE}}
def icon(w, c=SILVER):
    """The series of this game: for two."""
    h = w*1.12; o = Image.new('RGBA', (px(w), px(h))); W, Hh = o.size; d = ImageDraw.Draw(o); p = [(0, Hh*.12), (W-1, 0), (W*.8, Hh-1), (0, Hh-1)]; d.polygon(p, fill=(10, 10, 14, 255)); d.polygon([(0, Hh*.77), (W*.846, Hh*.77), (W*.8, Hh-1), (0, Hh-1)], fill=c); d.line(p+p[:1], fill=c, width=max(2, W//60))
    t = {1: (10, 10, 14, 255), 2: c, 3: (10, 10, 14, 255)}; s = w*.43; at(o, figure('axo_jump', s, t), w*.05, h*.14); a = figure('axo_stand', s, t).transpose(0); at(o, a, w*.42, h*.35); text(o, 'TWO PLAYER', w*.06, h*.875, w*.105, 'b', (10, 10, 14, 255)); text(o, 'SERIES', w*.06, h*.97, w*.105, 'b', (10, 10, 14, 255)); return o
def dots(n, w, colours, flip=False, turn=0):
    """One of the game's figures in few large dots and few colours, with a dark rim."""
    a = Image.open(style.F+n+'.png').convert('RGBA'); a = a.crop(a.getbbox())
    if flip: a = a.transpose(0)
    if turn: a = a.rotate(turn, Image.BICUBIC, expand=True); a = a.crop(a.getbbox())
    h = round(a.height*w/a.width); g = np.array(a.resize((w*8, h*8), Image.LANCZOS)).astype(int); l = np.where(g[:, :, 3] > 120, g[:, :, :3].sum(2)/3, 128).reshape(h, 8, w, 8); dark = (l < 72).mean((1, 3)); b = np.array(a.resize((w, h), Image.BOX)).astype(int); P = np.array(colours); o = np.zeros((h+2, w+2, 4), 'uint8'); m = np.zeros((h+2, w+2), bool)
    for y in range(h):
        for x in range(w):
            if b[y, x, 3] > 120: o[y+1, x+1] = (*P[((P-b[y, x, :3])**2).sum(1).argmin()], 255) if dark[y, x] < .42 else (14, 6, 34, 255); m[y+1, x+1] = True
    q = np.pad(m, 1); near = q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]; o[near & ~m] = (14, 6, 34, 255); return Image.fromarray(o)
GIANT = [(24, 10, 70), (62, 44, 178), (104, 84, 238), (255, 150, 214), (255, 255, 255), (255, 226, 96), (232, 70, 130)]
def scene(w=92, h=78):
    """The picture on the front: w by h dots."""
    o = Image.new('RGBA', (w, h), (18, 14, 74, 255)); d = ImageDraw.Draw(o)
    for y in range(h):
        for x in range(w):
            k = (x+y//2) % 46
            if y < 46 and (k < 9 or 20 < k < 25): o.putpixel((x, y), (30, 32, 128, 255) if y < 26 or (x+y) % 2 else (18, 14, 74, 255))
    r = Image.open('../../../nes/assets/reef.png').convert('L').crop((64, 0, 64+w, 96))
    for y in range(40):
        for x in range(w):
            if r.getpixel((x, 56+y)) > 24 and 30+y < h: o.putpixel((x, 30+y), (44, 46, 166, 255))
    for x0, x1, y in ((0, 40, 60), (66, w-1, 52)):                         # two ledges
        d.rectangle((x0, y, x1, y+6), fill=(196, 44, 172, 255)); d.rectangle((x0, y+6, x1, y+6), fill=(92, 14, 110, 255))
        for x in range(x0, x1+1): o.putpixel((x, y), (255, 196, 236, 255)); (x % 5 in (1, 2)) and o.putpixel((x, y+1), (255, 196, 236, 255))
        for x in range(x0+3, x1, 7): d.polygon([(x, y+3), (x+3, y+3), (x+1, y+5)], fill=(92, 14, 110, 255))
    o.alpha_composite(dots('boss-spit', 52, GIANT), (26, 0))
    def ball(cx, cy, r, n=None, c=None):
        for a in range(720): t = a*math.pi/360; o.putpixel((min(w-1, max(0, round(cx+r*math.cos(t)))), min(h-1, max(0, round(cy+r*math.sin(t))))), (126, 236, 250, 255))
        if n: z = dots(n, int(r*1.35), c); o.alpha_composite(z, (round(cx-z.width/2), round(cy-z.height/2)))
        for a in (3.6, 3.8, 4., 4.2, 4.4): o.putpixel((round(cx+(r-2)*math.cos(a)), round(cy+(r-2)*math.sin(a))), WHITE)
    ball(12, 14, 10, 'crab-calm0', [(120, 40, 20), (236, 110, 40), (255, 176, 70), (255, 255, 255), (30, 14, 20)])
    o.alpha_composite(dots('one-jump', 27, [(120, 26, 92), (240, 92, 172), (255, 160, 212), (255, 255, 255), (34, 14, 44)]), (4, 32)); o.alpha_composite(dots('two-blow' if os.path.exists(style.F+'two-blow.png') else 'two-stand', 25, [(14, 84, 122), (50, 180, 216), (140, 232, 244), (255, 255, 255), (16, 20, 44)], flip=True), (66, 30))
    for x, y, side in ((19, 44, 1), (26, 44, 1), (69, 40, 0), (76, 40, 0)):      # eyes, by hand: so few dots need it
        d.rectangle((x-1, y-1, x+4, y+5), fill=(255, 160, 212, 255) if side else (140, 232, 244, 255)); d.rectangle((x, y, x+3, y+4), fill=WHITE); d.rectangle((x+side*2, y+1, x+side*2+1, y+4), fill=(18, 10, 40, 255)); o.putpixel((x+side*2, y+1), WHITE)
    ball(58, 62, 4); ball(51, 55, 3); ball(63, 54, 2); return o
def picture(w, h, dot):
    a = scene(round(w/dot), round(h/dot)); return a.resize((px(w), px(h)), 0)
