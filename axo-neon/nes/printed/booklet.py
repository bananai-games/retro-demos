"""The instructions, lying down, in black and white inside, as they were: sixteen pages of 139 by 105 mm. booklet.pdf is two A4
sheets, to print on both sides (flip on the short edge), cut, fold and staple; booklet-pages.pdf has the pages in order, to read."""
from common import *
PW, PH = 139, 105; PAPER, INK, DIM = (255, 255, 255, 255), (22, 22, 26, 255), (120, 120, 126, 255); M = 8; CW = PW-2*M
GREY = {1: INK, 2: (148, 148, 154, 255), 3: PAPER}; DARK = {1: INK, 2: (92, 92, 98, 255), 3: (232, 232, 236, 255)}
def page(n, title=None):
    o = panel(PW, PH, PAPER); n and text(o, str(n), M-3 if n % 2 else PW-M+3, PH-5, 2.9, '', INK, 'ls' if n % 2 else 'rs'); title and head(o, title, 12.5); return o
def head(o, t, y, x=M): text(o, t, x, y, 4.9, 'bi', INK); return y+5.6
def p(o, t, x, y, w, n='', mm=3.05): return para(o, t, x, y, w, mm, n, INK, 1.27)
def sub(o, t, y, x=M): text(o, t, x, y, 3.4, 'b', INK); return y+4.2
def frame(o, x, y, w, h, t=.3): ImageDraw.Draw(o).rectangle((px(x), px(y), px(x+w), px(y+h)), outline=INK, width=px(t))
def put(o, n, x, y, mm, tones=GREY, flip=False): a = figure(n, mm, tones); at(o, a.transpose(0) if flip else a, x, y)
def shot(o, n, x, y, w): a = Image.open(f'assets/shot{n}.png').convert('L').convert('RGBA').crop((0, 8, 256, 232)).resize((1536, 1344), 0).resize((px(w), px(w*.82)), Image.LANCZOS); at(o, a, x, y)
def cover(seed): return stars(PW, PH, seed)
def p1():
    o = cover(12); z = aslant(squeezed('AXO NEON', 21, 86, PINK, .1), .14); at(o, z, 27, 14); z = aslant(squeezed('INSTRUCTION BOOKLET', 4.4, 60, WHITE, .12, 'b'), .14); at(o, z, 20, 76); at(o, icon(17), 88, 71); return o
def p2():
    o = page(0); frame(o, 7, 10, PW-14, PH-20, .35); frame(o, 11.5, 14.5, PW-23, PH-29, .35); text(o, 'L', 15, 26.5, 12, 'serif', INK); y = 22.5; f = face('serif', 5.1)
    rows = ('ook for this seal and you know', 'that nobody has asked you for money.', 'The game, its source code, its box, its', 'label and this booklet are free: copy them', 'and share them as they are.', 'If you paid for this one, somebody', 'has sold you something', 'that was yours already.')
    for k, t in enumerate(rows): text(o, t, 22.5 if k < 1 else 15.5, y+4+k*7.5-(1 if k < 1 else 0), 5.1, 'serif', INK)
    at(o, seal(42, SUN, PAPER), PW-51, PH-50); return o
def p3():
    o = page(2); y = p(o, 'Thank you for choosing Axo Neon for the Nintendo Entertainment System.', M, 11.5, CW, 'b', 3.4); frame(o, M, 18, CW, 25); text(o, 'OBJECT OF THE GAME', M+3.5, 23.8, 3.4, '', INK); p(o, 'The giant anglerfish has come, and with it urchins, crabs, jellyfish and pufferfish. They have taken all one hundred caves. You are a small axolotl with no sword and no laser. You have bubbles. Catch them, burst them, eat the fruit, and go down to the giant: alone, or with a friend.', M+3.5, 28, CW-7, 'b')
    p(o, 'Please read this booklet, or do not: nothing in the game will hurt you.', M, 50, CW); y = head(o, '1. PRECAUTIONS', 60)
    for k, t in enumerate(('Turn the power OFF before you put in or take out the cartridge.', 'Do not touch the connectors, and keep them dry and clean. Do not blow on them: blow bubbles.', 'It has been tried in an emulator only. Does it run on your console? Tell us!', 'It is made for consoles of 60 pictures a second. On a European one it is a sixth slower.')): text(o, f'{k+1})', M, y, 3.05, '', INK); y = p(o, t, M+5, y, CW-5)+.6
    return o
def pad(o, x, y, w):
    """The controller, in lines, after a photograph."""
    s = w/123; d = ImageDraw.Draw(o); b = lambda *q: tuple(px(v) for v in (x+q[0]*s, y+q[1]*s, x+q[2]*s, y+q[3]*s)); t = px(.35); r = lambda q, k, **a: d.rounded_rectangle(b(*q), px(k*s), outline=INK, width=t, **a); r((0, 0, 123, 53), 2, fill=PAPER); r((4, 9, 119, 49), 1.5)
    c = [(14, 25), (21, 25), (21, 18), (29, 18), (29, 25), (36, 25), (36, 33), (29, 33), (29, 40), (21, 40), (21, 33), (14, 33)]; d.polygon([(px(x+u*s), px(y+v*s)) for u, v in c], outline=INK, width=t, fill=PAPER); d.ellipse(b(23, 27, 27, 31), outline=INK, width=t)
    for q in ((42, 9, 74, 13.5), (42, 15.5, 74, 20), (42, 46, 74, 49)): r(q, .6)
    r((42, 22, 74, 28), 1); text(o, 'SELECT', x+50*s, y+26.6*s, 3.1*s, 'b', INK, 'ms'); text(o, 'START', x+66*s, y+26.6*s, 3.1*s, 'b', INK, 'ms'); r((42, 30, 74, 43), 1.5)
    for q in ((46, 35, 55, 39), (61, 35, 70, 39)): d.rounded_rectangle(b(*q), px(2*s), fill=INK)
    for q, n in ((80, 'B'), (98, 'A')): r((q, 28, q+15, 43), 1.5); d.ellipse(b(q+2, 30, q+13, 41), fill=INK); text(o, n, x+(q+12.5)*s, y+47.8*s, 4.2*s, 'b', INK, 'ms')
def p4():
    o = page(3, '2. NAMES OF CONTROLLER PARTS'); text(o, 'AND OPERATING INSTRUCTIONS', M+6.8, 18, 4.9, 'bi', INK); p(o, 'Controller 1 moves the pink axolotl, Controller 2 the blue one.', M, 24.5, CW); x, y, w = M, 34, 62; s = w/123; pad(o, x, y, w); d = ImageDraw.Draw(o)
    def call(a, b, c, e, t, an='ls'): d.line([(px(x+a*s), px(y+b*s)), (px(x+a*s), px(e)), (px(c), px(e))], fill=INK, width=px(.25)); text(o, t, c+(.8 if an == 'ls' else -.8), e+1, 2.75, '', INK, an)
    call(25, 18, 28, 31, 'Control Pad'); call(50, 39, 29, 66, 'SELECT button', 'rs'); call(66, 39, 44, 69.5, 'START button'); call(88, 41, 56, 66, 'B button'); d.line([(px(x+105.5*s), px(y+41*s)), (px(x+105.5*s), px(62.5)), (px(63), px(62.5))], fill=INK, width=px(.25)); text(o, 'A button', 63.8, 63.5, 2.75, '', INK)
    c = 78; z = sub(o, 'A Button', 32.5, c); z = p(o, 'Jump. You pass up through the ledges. Hold it down and you ride on bubbles instead of bursting them.', c, z, PW-M-c); z = sub(o, 'B Button', z+2, c); z = p(o, 'Blow a bubble, the way you are facing.', c, z, PW-M-c); z = sub(o, 'Control Pad', z+2, c); p(o, 'Left and right: walk. In the menu and in the passwords, all four ways.', c, z, PW-M-c)
    z = sub(o, 'START button', 78); p(o, 'Stops the game, and shows your last password. Press it again to go on.', M, z, 58); z = sub(o, 'SELECT button', 78, c); p(o, 'On the title: one player or two.', c, z, PW-M-c); return o
def p5():
    o = page(4, '3. HOW TO BEGIN'); shot(o, 1, M, 18, 50); x = M+55; w = PW-M-x; y = sub(o, 'The title', 21, x); y = p(o, 'Choose 1 PLAYER or 2 PLAYERS with SELECT or the Control Pad, then press START or the A Button.', x, y, w); y = sub(o, 'The menu', y+2.5, x); y = p(o, 'Three ways to play, and the B Button takes you back to the title.', x, y, w); y = 68
    for a, b in (('100 CAVES', 'The whole game, from the first cave.'), ('PASSWORD', 'Goes on from a cave you have reached. Up and down change a letter, left and right choose which one; then press the A Button.'), ('SHORT GAME: 5 CAVES', 'Four caves and a giant, for a coffee break. No passwords here.')): text(o, a, M, y, 3.05, 'b', INK); y = p(o, b, M+39, y, CW-39)+1.6
    return o
def p6():
    o = page(5, '4. HOW TO PLAY'); text(o, '[Characters]', PW-M-34, 12, 3.4, 'b', INK); put(o, 'axo_stand', PW-M-38, 14, 18); put(o, 'axo_stand', PW-M-16, 14, 18, DARK, True); text(o, 'Player 1, pink', PW-M-29, 36, 2.6, '', INK, 'ms'); text(o, 'Player 2, blue', PW-M-7, 36, 2.6, '', INK, 'ms'); p(o, 'Each cave is one screen. It is cleared when no enemy is left. Three things do it:', M, 19.5, 74); y = 44
    for n, f, t, s in ((1, 'caught_urchin', 'Catch', 'Blow a bubble at an enemy. If it touches, the enemy is inside, and floats up under the roof.'), (2, 'burst_1', 'Burst', 'Jump into the bubble from below, land on it, or brush it with your back. Bubbles that touch burst together: the more at once, the more they are worth.'), (3, 'banana', 'Take', 'The enemy flies off and turns into fruit. Take it before it is gone.')): put(o, f, M+1, y-4, 13); text(o, f'{n}. {t}', M+19, y, 3.4, 'b', INK); p(o, s, M+19, y+4.2, CW-19); y += 19.5
    return o
def p7():
    o = page(6); text(o, '[Rules and Suggestions]', M, 12, 3.4, 'b', INK); y = 18
    for k, t in enumerate(('Hold the A Button and a bubble carries you instead of bursting. That is the way up where no ledge is near.', 'Do not burst one by one. Gather them under the roof, then burst them all.', 'A caught enemy gets out after eleven seconds, angry and faster.', 'If you take too long everybody gets angry, and so does the last one left.', 'You come down by walking off a ledge. Where the floor has a hole, whoever falls through it comes in again from the top.', 'Some bubbles drift in with lightning inside. Burst one, and it shoots both ways and sweeps away whoever is there.', 'A gem appears in every cave after a while. It is worth 3,000 points.')): text(o, f'{k+1}.', M, y, 3.05, '', INK); y = p(o, t, M+5.5, y, CW-5.5)+1.3
    for k, n in enumerate(('bubble', 'lit', 'gem', 'grapes', 'cherry', 'pine')): put(o, n, M+12+k*17, 79, 12)
    return o
def p8():
    o = page(7); text(o, '[Who lives there]', M, 12, 3.4, 'b', INK); d = ImageDraw.Draw(o)
    for k in range(25): d.line((px(PW/2), px(17+k*3), px(PW/2), px(18.5+k*3)), fill=INK, width=px(.25)); d.line((px(M+k*CW/25), px(55), px(M+(k+.5)*CW/25), px(55)), fill=INK, width=px(.25))
    for k, (n, t, s) in enumerate((('urchin_1', 'Urchin', 'It hunts you, and leaps when you are above it.'), ('crab_1', 'Crab', 'It stops, looks at you, and charges. Be somewhere else.'), ('jelly_1', 'Jellyfish', 'It swims slantwise, and turns back where it meets the rock.'), ('puffer_1', 'Pufferfish', 'It hops and hops. You never know how high.'))): x, y = M+k % 2*(CW/2+4), 18+k//2*40; put(o, n, x, y, 21); text(o, t, x+25, y+5, 3.4, 'b', INK); p(o, s, x+25, y+9.5, CW/2-31)
    return o
def p9():
    o = page(8); text(o, '[The giant]', M, 12, 3.4, 'b', INK); c = open('../build/chr.bin', 'rb').read(); base = int(re.search(r'CHR_GIANT1100 (\d+)', H)[1])*1024; a = Image.new('RGBA', (88, 80))
    for t in range(110):
        for y in range(8):
            b0, b1 = c[base+t*16+y], c[base+t*16+y+8]
            for x in range(8): v = (b0 >> 7-x & 1) | (b1 >> 7-x & 1)*2; v and a.putpixel((t % 11*8+x, t//11*8+y), GREY[v])
    at(o, a.resize((px(66), px(60)), 0), PW-M-65, 14); y = p(o, 'It waits in caves 25, 50, 75 and 100, and at the end of the short game.\nPlain bubbles burst on it and do nothing. Wait for one with lightning inside, bring it level with the giant, and burst it: the lightning goes both ways.', M, 19, 54); y = p(o, 'Eight hits, and it is beaten.', M, y+1, 54, 'b'); p(o, 'It spits out small urchins. They can be caught like any other, and they are a good reason not to stand still. The weaker it gets, the faster it swims.', M, 82, CW); return o
def p10():
    o = page(9, '5. TWO PLAYERS'); shot(o, 3, PW-M-48, 17, 48); y = 20; w = CW-54
    for t in ('Both play at the same time. Player 1 begins at the left, Player 2 at the right.', 'Lives are your own; the score is common, and an extra life goes to both.', 'One catches, the other bursts: it is often quicker so.', 'You can ride and burst one another\'s bubbles. Nobody can hurt a friend, but waking up an urchin over a friend\'s head has been known to happen.', 'When one has no lives left the other goes on alone. With "A GOES ON" you are both back.'): text(o, '\u2022', M, y, 3.4, '', INK); y = p(o, t, M+4, y, w-4)+1.8
    return o
def p11():
    o = page(10, '6. SCORING'); y = 20; d = ImageDraw.Draw(o)
    for k, (t, v) in enumerate((('An empty bubble', '10'), ('The fruit of one enemy', '500'), ('of the second burst with it', '1,000'), ('of the third', '2,000'), ('of the fourth', '4,000'), ('of the fifth and the sixth, each', '8,000'), ('The gem', '3,000'), ('A cave cleared', '1,000'), ('A hit on the giant', '2,000'), ('The giant beaten', '20,000'), ('Each life left at the very end', '10,000'))): text(o, t, M, y, 3.2, '', INK); text(o, v, M+68, y, 3.2, 'b', INK, 'rs'); d.line((px(M), px(y+1.6), px(M+68), px(y+1.6)), fill=(190, 190, 196, 255), width=px(.15)); y += 6.5
    for k, (n, t) in enumerate((('p500', 'banana'), ('p1000', 'cherry'), ('p2000', 'grapes'), ('p4000', 'orange'), ('p8000', 'pine'))): put(o, t, 92, 15+k*15, 12); text(o, ('500', '1,000', '2,000', '4,000', '8,000')[k], 108, 22.8+k*15, 3.4, 'b', INK)
    return o
def p12():
    o = page(11); y = head(o, '7. LIVES', 12.5); y = p(o, 'You begin with four. In the hundred caves another comes at every 50,000 points, in the short game only at the first 50,000. Whoever touches an enemy loses one, and blinks for a moment: then nothing can hurt you.', M, y, 84); put(o, 'axo_hurt', PW-M-26, 8, 24); y = head(o, '8. GAME OVER', 46); y = p(o, 'The A Button goes on from the same cave, with no points. The B Button ends the game.', M, y, CW); y = head(o, '9. PASSWORDS', y+7); p(o, 'As caves 6, 11, 16 and so on begin, four letters appear on the screen. They bring you back there with new lives and no points. You see them again when you pause and when the game is over, so there is no hurry. Write them on the next page. They are the same as in Axo Neon for ColecoVision.', M, y, CW); return o
def p13():
    o = page(12); text(o, 'MEMO: MY PASSWORDS', M, 12, 3.4, 'b', INK)
    for k in range(19): x, y = M+k//7*42, 18+k % 7*11.4; text(o, f'Cave {k*5+6}', x, y+5, 3, '', INK); [frame(o, x+15+c*5.8, y, 5, 6.5, .2) for c in range(4)]
    return o
def p14():
    o = page(13); text(o, 'MEMO', M, 12, 3.4, 'b', INK); [ImageDraw.Draw(o).line((px(M), px(y), px(PW-M), px(y)), fill=(170, 170, 178, 255), width=px(.15)) for y in range(22, 98, 8)]; return o
def p15():
    o = page(14); text(o, 'UNLIMITED FREEDOM, LIMITED WARRANTY', PW/2, 12.5, 3.6, 'b', INK, 'ms'); p(o, 'Game and characters (c) 2027 Bananai. Code, pictures and music made with Claude.\nYou may copy and share this game, and print this booklet, the label and the box, freely, unchanged and at no charge. You may put the game on a cartridge for yourself or a friend. To sell it, ask us first.\nThe source code is under the MIT licence, the pictures (not the characters) and the music under CC BY 4.0. The characters and the names Axo Neon and Bananai are reserved. All of it is at github.com/bananai-games/retro-demos\nIt comes with no warranty of any kind. If it fails, you get your money back: nothing.\nThis is an unofficial game. It was not made, licensed or approved by Nintendo, and has no part in any of its products. Nintendo Entertainment System and NES are names of their owner.', M, 20, CW); return o
def p16():
    o = cover(21); text(o, 'The whole Axo Neon, for up to four players,', PW/2, 40, 3.6, '', WHITE, 'ms'); text(o, 'is free in your browser.', PW/2, 45.5, 3.6, '', WHITE, 'ms'); at(o, pill(46, SUN), PW/2-23, 76); text(o, 'https://bananai.games', PW/2, 92, 3.1, '', WHITE, 'ms'); return o
if __name__ == '__main__':
    P = [f().convert('RGB') for f in (p1, p2, p3, p4, p5, p6, p7, p8, p9, p10, p11, p12, p13, p14, p15, p16)]; P[0].save('booklet-pages.pdf', save_all=True, append_images=P[1:], resolution=300, quality=92); S = []
    for side in (((16, 1), (14, 3)), ((2, 15), (4, 13)), ((12, 5), (10, 7)), ((6, 11), (8, 9))):        # flipped on the short edge: the back's upper leaf is the front's upper one
        o = Image.new('RGB', (px(297), px(210)), 'white'); d = ImageDraw.Draw(o); m = (297-2*PW)/2
        for r, (a, b) in enumerate(side): o.paste(P[a-1], (px(m), px(r*105))); o.paste(P[b-1], (px(m)+P[a-1].width, px(r*105)))
        for x in (m, m+2*PW): d.line((px(x), 0, px(x), px(210)), fill=(150, 150, 150), width=2)
        [d.line((x, px(105), x+px(5), px(105)), fill='black', width=3) for x in (0, px(292))]; S.append(o)
    S[0].save('booklet.pdf', save_all=True, append_images=S[1:], resolution=300, quality=92); o = Image.new('RGB', (4*520, 4*395), 'grey'); [o.paste(a.resize((512, 387), Image.LANCZOS), (k % 4*520+4, k//4*395+4)) for k, a in enumerate(P)]; o.save('../build/booklet.png')
