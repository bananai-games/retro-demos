"""The instructions, in black and one blue as they were: eight pages of A6. booklet.pdf is one A4
sheet, to print on both sides (flip on the long edge), cut across the middle, fold and staple;
booklet-pages.pdf has the pages in order, to read."""
from style import *
PW, PH = 105, 148; PAPER, INK, BLUE, PALE = (255, 255, 255, 255), (18, 18, 24, 255), (38, 128, 214, 255), (156, 203, 242, 255)
def page(n=None, title=None):
    o = Image.new('RGBA', (px(PW), px(PH)), PAPER)
    if title: ImageDraw.Draw(o).rounded_rectangle((px(8), px(9), px(PW-8), px(18)), px(2), fill=BLUE); words(o, title, 12, 13.6, 4.9, 800, PAPER, 'lm')
    if n: words(o, str(n), 8 if n % 2 == 0 else PW-8, PH-7, 3.4, 700, INK, 'lm' if n % 2 == 0 else 'rm')
    return o
def halftone(a, pitch=.62, low=.1, high=.9):
    """A figure in ink and dots: dark is black, light is paper, and between them dots at 45 degrees."""
    a = a.copy(); al = np.array(a.split()[3]).astype(float)/255; g = np.array(a.convert('L')).astype(float)/255; g = np.clip((g-.16)/.74, 0, 1)
    y, x = np.mgrid[0:a.height, 0:a.width]; p = px(pitch)/np.pi/1.0; cell = (np.cos((x+y)/p*.7071)*np.cos((x-y)/p*.7071)+1)/2
    ink = (g < low) | ((g < high) & (cell < (1-g)*.86)); rim = np.array(a.split()[3].filter(ImageFilter.MinFilter(2*(px(.35)//2)+1))) < 128
    o = np.zeros((a.height, a.width, 4), 'uint8'); o[:] = PAPER; o[ink | rim] = INK; o[:, :, 3] = (al > .5)*255; return Image.fromarray(o)
def stamp(o, name_, mm, mx, my, **k): a = halftone(fig(name_, mm, **k)); o.paste(a, (px(mx)-a.width//2, px(my)-a.height//2), a)
def bands(o, text, mx, my, mm, most):
    """Blue above, pale, then white, with a shadow: as if of chrome."""
    f = font(mm, 900)
    while f.getlength(text) > px(most): mm *= .98; f = font(mm, 900)
    def mask(r, dx=0): m = Image.new('L', o.size); ImageDraw.Draw(m).text((px(mx+dx), px(my+dx)), text, font=f, fill=255, anchor='mm', stroke_width=px(r), stroke_fill=255); return m
    o.paste(INK, (0, 0), mask(.9, .9)); o.paste(INK, (0, 0), mask(.9)); m = mask(0); t, b = m.getbbox()[1], m.getbbox()[3]; c = Image.new('RGBA', o.size, PAPER); d = ImageDraw.Draw(c); d.rectangle((0, 0, o.width, t+(b-t)*.45), fill=BLUE); d.rectangle((0, t+(b-t)*.45, o.width, t+(b-t)*.7), fill=PALE); o.paste(c, (0, 0), m)
def para(o, text, x, y, w, mm=3.25, weight=500, lead=1.36, fill=INK):
    f = font(mm, weight)
    for t in text.split('\n'):
        line = ''
        for k in t.split(' ')+[None]:
            if k is None or f.getlength(line+' '+k) > px(w): words(o, line, x, y, mm, weight, fill, 'ls'); y += mm*lead; line = k or ''
            else: line = (line+' '+k).strip()
        y += mm*.35
    return y
def head(o, text, y, x=8): words(o, text, x, y, 4, 800, BLUE, 'ls'); return y+5.4
def ball(o, x, y, mm):
    d = ImageDraw.Draw(o); r = mm/2; d.ellipse((px(x-r), px(y-r), px(x+r), px(y+r)), outline=INK, width=px(.45)); d.arc((px(x-r*.65), px(y-r*.65), px(x+r*.65), px(y+r*.65)), 190, 250, fill=BLUE, width=px(.7))
def p1():
    o = page(); d = ImageDraw.Draw(o); oneline(o, 8.5, 15.8, 8.3, BLUE, rim=.5, rimfill=INK); words(o, 'CARTRIDGE', PW-8, 11, 4, 800, INK, 'rm'); words(o, 'INSTRUCTIONS', PW-8, 15.6, 4, 800, INK, 'rm')
    stamp(o, 'boss-swim0', 29, PW*.79, 33); stamp(o, 'one-jump', 23, PW*.17, 32); bands(o, 'AXO NEON', PW/2, 42, 21, PW-17)
    for k, t in enumerate(('For one player', 'One hundred caves, or a short game of five', 'For ColecoVision with Super Game Module')): d.ellipse((px(9), px(55.2+k*4.7), px(10.2), px(56.4+k*4.7)), fill=INK); words(o, t, 12.5, 55.8+k*4.7, 3.3, 700, INK, 'lm')
    d.rounded_rectangle((px(8), px(73), px(PW-8), px(130)), px(3), fill=PALE, outline=BLUE, width=px(.5))
    for x, y, r in ((17, 83, 8), (30, 78, 4), (50, 79, 6), (22, 122, 5), (92, 124, 7), (55, 125, 4)): ball(o, x, y, r)
    stamp(o, 'boss-spit', 62, 67, 98); stamp(o, 'one-jump', 41, 29, 108); stamp(o, 'fruit-banana', 11, 58, 124)
    words(o, 'Plays, pops and scores like AXO NEON', 8, 135.5, 3.5, 700, INK, 'lm'); words(o, 'in your browser!', 8, 140, 3.5, 700, INK, 'lm'); b = (px(PW-34), px(136), px(PW-8), px(142)); d.rounded_rectangle(b, px(1), fill=BLUE); oneline(o, PW-21, 139.2, 3.5, PAPER, 'mm'); return o
def p2():
    o = page(2, 'GAME DESCRIPTION'); y = para(o, 'The sea was quiet until the giant anglerfish came, and with it urchins, crabs, jellyfish and pufferfish. They have taken all one hundred caves. One small axolotl has had enough.\nIt has no sword and no laser. It has bubbles.', 8, 26, PW-16); stamp(o, 'one-blow', 26, 36, y+12); [ball(o, 58+k*12, y+13-k*2.5, 6+k*2) for k in range(3)]
    y = head(o, 'Getting ready to play', y+32); text = 'Make sure the ColecoVision is OFF before you put in or take out a cartridge.\nThis game needs Opcode\'s Super Game Module: plug it in first. Without it the screen only tells you so.\nPut in the cartridge and switch on. After the title, choose with the stick and press the left button.'; y = para(o, text, 8, y, PW-16); y = head(o, 'The menu', y+2.5); para(o, '100 CAVES: the whole game.\nPASSWORD: goes on from a cave you reached.\nSHORT GAME: five caves, for a coffee break.', 8, y, PW-16); return o
def p3():
    o = page(3, 'USING YOUR CONTROLS'); d = ImageDraw.Draw(o); q = lambda *a: tuple(px(v) for v in a); d.rounded_rectangle(q(36, 27, 69, 104), px(4), fill=PALE, outline=INK, width=px(.6)); d.ellipse(q(42, 31, 63, 52), fill=PAPER, outline=INK, width=px(.6)); d.ellipse(q(46.5, 35.5, 58.5, 47.5), fill=BLUE, outline=INK, width=px(.6))
    for x in (33.4, 69): d.rounded_rectangle(q(x, 36, x+2.8, 48), px(.9), fill=BLUE, outline=INK, width=px(.5))
    for k, t in enumerate('123456789*0#'): x, y = 41.3+k % 3*8, 60+k//3*10; hot = t in '*#'; d.rounded_rectangle(q(x, y, x+6.4, y+7.2), px(1), fill=BLUE if hot else PAPER, outline=INK, width=px(.45)); words(o, t, x+3.2, y+(4.6 if t == '*' else 3.6), 4, 700, PAPER if hot else INK)
    def call(x0, y0, x1, y1, t, s, a):
        d.line(q(x0, y0, x1, y1), fill=INK, width=px(.4)); z = x1+(1 if a == 'l' else -1); words(o, t, z, y1-1.6, 3.3, 800, BLUE, a+'m')
        for k, u in enumerate(s.split('\n')): words(o, u, z, y1+2.2+k*3.8, 2.9, 500, INK, a+'m')
    call(34, 42, 30, 42, 'LEFT BUTTON', 'Jump. Hold it\nto ride bubbles', 'r'); call(71.5, 42, 74, 42, 'RIGHT BUTTON', 'Blow a bubble', 'l'); call(58, 37, 74, 29, 'STICK', 'Left and right: walk\nUp: jump', 'l'); call(63.5, 93.5, 74, 93.5, '* and #', 'Pause, and\nplay again', 'l')
    y = head(o, 'Good to know', 114); para(o, 'You jump up through a ledge from below. To come down, walk off its edge.\nWhere the floor has a hole, falling through it brings you back in from the top of the screen.', 8, y, PW-16); return o
def p4():
    o = page(4, 'HOW TO PLAY'); y = 29
    for n, t, s, f in ((1, 'Catch', 'Blow a bubble at an enemy. If it touches, the enemy is inside, and floats.', 'urchin-trap0'), (2, 'Burst', 'Burst the bubble: jump into it from below, land on it, or brush it with your back. Bubbles that touch burst together!', 'one-jump'), (3, 'Take', 'The enemy flies off and turns into fruit. The more you burst at once, the better the fruit.', 'fruit-grapes'), (4, 'Ride', 'Hold the jump button and a bubble carries you instead of bursting. That is the way up.', 'one-stand')):
        stamp(o, f, 17, 19, y+6)
        if n == 1: ball(o, 19, y+6, 21)
        if n == 4: ball(o, 19, y+17.5, 8)
        words(o, f'{n}. {t}', 34, y-1, 4.2, 800, BLUE, 'ls'); para(o, s, 34, y+4, PW-42); y += 26
    return o
def p5():
    o = page(5, 'WHO LIVES THERE'); y = 30
    for f, t, s in (('urchin-calm0', 'URCHIN', 'Hunts you, and leaps when you are above it.'), ('crab-calm0', 'CRAB', 'Stops, looks at you, and charges.'), ('jelly-calm0', 'JELLYFISH', 'Swims slantwise and turns back at the rock.'), ('puffer-calm0', 'PUFFERFISH', 'Hops and hops. You never know how high.')): stamp(o, f, 14, 17, y); words(o, t, 30, y-1.5, 3.8, 800, BLUE, 'ls'); para(o, s, 30, y+3.4, PW-38); y += 18.5
    d = ImageDraw.Draw(o); d.rounded_rectangle((px(8), px(99), px(PW-8), px(137)), px(2.5), fill=PALE, outline=BLUE, width=px(.5)); stamp(o, 'boss-spit', 35, 26, 118); words(o, 'THE GIANT', 46, 107, 4.2, 800, INK, 'ls'); para(o, 'In caves 25, 50, 75 and 100. Plain bubbles do nothing to it. Burst one with lightning inside: it shoots both ways. Eight hits!', 46, 112, PW-57, 3.1); return o
def p6():
    o = page(6, 'SCORING'); d = ImageDraw.Draw(o); y = 27
    for k, (t, v) in enumerate((('An empty bubble', '10'), ('Fruit of one enemy', '500'), ('of the second burst with it', '1,000'), ('of the third', '2,000'), ('of the fourth', '4,000'), ('of the fifth and sixth, each', '8,000'), ('The gem that appears', '3,000'), ('A cave cleared', '1,000'), ('A hit on the giant', '2,000'), ('The giant beaten', '20,000'), ('Each life left at the very end', '10,000'))):
        if k % 2 == 0: d.rectangle((px(8), px(y-4.4), px(PW-8), px(y+2)), fill=(222, 238, 251, 255))
        words(o, t, 11, y, 3.4, 600, INK, 'ls'); words(o, v, PW-11, y, 3.6, 800, BLUE, 'rs'); y += 6.4
    y = head(o, 'Lives', y+4); y = para(o, 'You begin with four. In the hundred caves you earn another at every 50,000 points; in the short game only at the first 50,000.', 8, y, PW-16); y = head(o, 'Game over', y+2); para(o, 'The left button goes on from the same cave, with no points. The right button ends the game.', 8, y, PW-16); stamp(o, 'one-hurt', 13, PW-18, 139); return o
def p7():
    o = page(7, 'TIPS AND PASSWORDS'); d = ImageDraw.Draw(o); y = 26
    for t in ('Do not burst one by one: gather them under the roof, then burst them all.', 'A caught enemy gets out after eleven seconds, angry and faster.', 'So does everybody if you take too long, and the last one left.', 'Keep your back to a bubble only when you mean to burst it.'): d.ellipse((px(8.3), px(y-1.9), px(9.7), px(y-.5)), fill=BLUE); y = para(o, t, 12, y, PW-20)
    y = head(o, 'My passwords', y+3); words(o, 'Every fifth cave shows one in the top row as it begins.', 8, y-.6, 2.9, 500, INK, 'ls'); y += 7
    for k in range(20):
        if k == 19: break
        x, z = 8+k % 3*30.5, y+k//3*9; words(o, f'{k*5+6}', x+6.5, z, 3.3, 700, INK, 'rs'); [d.rectangle((px(x+8.5+c*4.6), px(z-4.4), px(x+12.5+c*4.6), px(z+.9)), outline=BLUE, width=px(.35)) for c in range(4)]
    return o
def p8():
    o = page(); d = ImageDraw.Draw(o); d.rounded_rectangle((px(8), px(9), px(PW-8), px(75)), px(3), fill=PALE, outline=BLUE, width=px(.5)); stamp(o, 'four-jump', 30, 26, 46); stamp(o, 'two-jump', 30, 52.5, 46); stamp(o, 'three-jump', 30, 79, 46); words(o, 'There is more sea where this came from.', PW/2, 19, 3.9, 800, INK, most=PW-22); words(o, 'The whole Axo Neon, up to four players, free in your browser:', PW/2, 66, 2.9, 600, INK, most=PW-22); oneline(o, PW/2, 71.3, 5.4, BLUE, 'mm')
    y = head(o, 'The fine print', 86); para(o, 'Game and characters (c) 2027 Bananai. Code, pictures and music made with Claude.\nYou may copy and share this game and print this booklet freely, unchanged and at no charge. To sell them, ask us first. The source code is under the MIT licence: github.com/bananai-games/retro-demos\nAn unofficial game. Not made, licensed or approved by the owners of the ColecoVision and Super Game Module names. No warranty: when this was printed it had run in an emulator only. Does it run on your console? Tell us!', 8, y, PW-16, 2.9); return o
if __name__ == '__main__':
    P = [f().convert('RGB') for f in (p1, p2, p3, p4, p5, p6, p7, p8)]; P[0].save('booklet-pages.pdf', save_all=True, append_images=P[1:], resolution=DPI, quality=90)
    S = []
    for rows in (((8, 1), (6, 3)), ((2, 7), (4, 5))):
        o = Image.new('RGB', (px(210), px(297)), 'white'); d = ImageDraw.Draw(o)
        for r, (a, b) in enumerate(rows): o.paste(P[a-1], (0, px(r*148.5+.25))); o.paste(P[b-1], (px(105), px(r*148.5+.25)))
        [d.line((x, px(148.5), x+px(4), px(148.5)), fill='black', width=3) for x in (0, px(206))]; S.append(o)
    S[0].save('booklet.pdf', save_all=True, append_images=S[1:], resolution=DPI, quality=90)
    o = Image.new('RGB', (4*520, 2*733), 'grey'); [o.paste(p.resize((510, 719), Image.LANCZOS), (k % 4*520+5, k//4*733+7)) for k, p in enumerate(P)]; o.save('../build/booklet.png'); P[0].resize((1240, 1748), Image.LANCZOS).save('../build/booklet1.png')
