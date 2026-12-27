"""Paints the other scenes into assets/: the lake and its name, the words of the
end, the throat, the two columns, the city and its street, and the figures."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.append('../mastersystem/art')
from fonts import FONT
from nes import RGB, save, BAYER
from paint import AXO, bayer, fit, small
STAR, MOON, HILL, NAME = (0x01, 0x11, 0x30), (0x17, 0x37, 0x30), (0x01, 0x03, 0x13), (0x15, 0x25, 0x35)
def mask(w, h, draw, k=8):
    im = Image.new('L', (w*k, h*k)); draw(ImageDraw.Draw(im), k); return np.asarray(im.resize((w, h), Image.LANCZOS)) > 127
def letter(d, ch, x, y, w, h, t, k):
    r = lambda a, b, c, e, q: d.rounded_rectangle([(x+a)*k, (y+b)*k, (x+c)*k-1, (y+e)*k-1], q*k, fill=255)
    hole = lambda a, b, c, e, q: d.rounded_rectangle([(x+a)*k, (y+b)*k, (x+c)*k-1, (y+e)*k-1], q*k, fill=0)
    if ch == 'A': r(0, 0, w, h, 11); hole(t, t, w-t, h*.5, 3); hole(t, h*.5+t, w-t, h+20, 2)
    if ch == 'O': r(0, 0, w, h, 11); hole(t, t, w-t, h-t, 4)
    if ch == 'E': r(0, 0, w-2, h, 7); hole(t, t, w+9, (h-t)/2, 2); hole(t, (h+t)/2, w+9, h-t, 2); r(0, (h-t)/2, w-6, (h+t)/2, 2)
    if ch == 'N': r(0, 0, t, h, 3); r(w-t, 0, w, h, 3); d.polygon([((x+a)*k, (y+b)*k) for a, b in ((1, 1), (t+1, 1), (w-1, h-1), (w-t-1, h-1))], fill=255)
    if ch == 'X':
        for a, b in ((0, w), (w, 0)): d.line([((x+a+(t/2 if a == 0 else -t/2))*k, (y+2)*k), ((x+b+(t/2 if b == 0 else -t/2))*k, (y+h-2)*k)], fill=255, width=int(t*1.05*k))
def lake():
    W, H = 256, 112; y, x = np.mgrid[0:H, 0:W]; v = np.zeros((H, W), int); B = bayer(H, W); r = np.random.default_rng(4)
    for _ in range(26):
        a, b = r.integers(0, 256), int(r.choice([r.integers(1, 15), r.integers(65, 84)]))
        if b > 64 and 74 < a < 182: continue
        v[b, a] = r.choice([1, 2, 3, 3])
    def name(d, k):
        X = 15
        for c in 'AXO NEON':
            if c == ' ': X += 14; continue
            letter(d, c, X, 18, 27, 44, 9, k); X += 30
    m = mask(W, H, name); print('name ends', np.where(m.any(0))[0][[0, -1]])
    s = np.clip((y-18)/44, 0, 1); tone = np.where(s < .5, 3.2-2.2*s/.5, 3.3-2.6*(s-.5)/.5); q = np.clip(np.floor(tone+B-.5), 1, 3).astype(int); q[(s > .47) & (s < .53)] = 1
    v[m] = q[m]+12
    d = np.hypot(x-128, y-113); disc = d < 45; t = 3.25-((x-108)**2+(y-88)**2)**.5/38
    for a, b, c in ((112, 84, 7), (140, 96, 10), (128, 106, 6), (150, 80, 4), (104, 100, 4), (122, 74, 3)): t = t-np.where(np.hypot(x-a, y-b) < c, .85, 0)+np.where(np.abs(np.hypot(x-a-1, y-b-1)-c) < .6, .5, 0)
    v[disc] = np.clip(np.floor(t+B-.3), 1, 3).astype(int)[disc]+4
    side = np.minimum(np.abs(np.arange(W)-128), 128)
    for seed, base, high, tone in ((1, 104, 30, 3), (2, 110, 22, 2), (6, 112, 13, 1)):
        r = np.random.default_rng(seed); g = np.arange(W)*2*np.pi/256; line = sum(np.abs(np.sin(g*f/2+r.uniform(0, 6)))*a for f, a in ((5, .5), (11, .3), (23, .16), (47, .07))); top = base-high*line*np.clip((side-46)/40, 0, 1)
        hill = (y >= top[None]) & (side[None] > 48); v[hill] = tone+8
        edge = hill & (y < top[None]+1.2); v[edge] = min(3, tone+1)+8
    v[111] = np.where(v[111] > 0, v[111], 0); save('lake', v, (0x0f, STAR, MOON, HILL, NAME))
def words():
    W, H = 512, 64; v = np.zeros((H, W), int)
    for page, (one, two) in enumerate((('MADE WITH CLAUDE', 'ON A CHIP OF 1983'), ('PLAY AXO NEON ON', 'BANANAI.GAMES'))):
        for text, Y in ((one, 16), (two, 40)):
            X = page*256+(256-12*len(text))//2+1
            for ch in text:
                for j, row in enumerate(bytes.fromhex(FONT[ch])):
                    for i in range(5):
                        if row >> 4-i & 1: v[Y+1+j*2:Y+3+j*2, X+i*2:X+i*2+2] = 12+(3 if j < 3 else 2 if j < 5 else 1)
                X += 12
    save('words', v, (0x0f, STAR, MOON, HILL, NAME))
def throat():
    out = []
    y, x = np.mgrid[0:240, 0:320]; X, Y = (x-160+.5), (y-120+.5)*1.12; r = np.hypot(X, Y); a = np.arctan2(Y, X); r = r*(1+.07*np.cos(3*a+.6)+.03*np.cos(7*a)); B = bayer(240, 320)
    cell = np.hypot((np.arange(20)*16+8-160)[None], (np.arange(15)*16+8-120)[:, None]*1.12); zone = np.kron(np.where(cell > 92, 0, np.where(cell > 44, 1, 2)), np.ones((16, 16), int))
    for f in range(8):
        z = 2.6*np.log(r/6+.25); ph = z*1.55+f/8; u = ph % 1; ridge = np.where(u < .72, (u/.72)**1.4, 1-(u-.72)/.28); fold = .5+.5*np.sin(a*9+2.2*np.sin(np.floor(ph)*2.4+1)*0+z*1.1)
        t = .15+2.35*ridge*(.62+.38*fold)+.9*np.where((u > .56) & (u < .76), fold**6, 0); t *= np.clip((r-7)/26, 0, 1); out.append(np.clip(np.floor(t+B), 0, 3).astype(int))
    v = np.hstack(out); z3 = np.tile(zone, (1, 8)); save('throat', v+4*z3*(v > 0), (0x0f, (0x06, 0x15, 0x36), (0x05, 0x14, 0x25), (0x03, 0x04, 0x14)))
def columns():
    """A line for each angle. Left: a square column, two kinds of side in turn;
    right: three strands wound together."""
    v = np.zeros((128, 256), int); R = 50
    for n in range(128):
        a0 = n/128*np.pi
        for s in range(4):
            a, b = a0+s*np.pi/2, a0+(s+1)*np.pi/2; x0, x1 = R*np.cos(a), R*np.cos(b)
            if x0 <= x1: continue      # its back
            for px in range(int(np.ceil(64+x1-.5)), int(np.ceil(64+x0-.5))):
                u = (px+.5-64-x1)/(x0-x1); lit = (x0-x1)/(R*1.42); mid = (a+b)/2
                if s % 2 == 0: c = 2 if lit > .55 else 1; c = 3 if .14 < u < .2 or .8 < u < .86 else c; c = (3 if lit > .55 else 2) if .42 < u < .58 else c
                else: c = 3 if int(u*7) % 2 == 0 else 1; c = c-1 if lit < .5 and c == 3 else c
                if u < .045 or u > .955: c = 3
                v[n, px] = c
        order = sorted(range(3), key=lambda s: np.sin(n/128*2*np.pi/3+s*2*np.pi/3))
        for s in order:
            g = n/128*2*np.pi/3+s*2*np.pi/3; cx, dep, rr = 64+32*np.cos(g), np.sin(g), 21+3*np.sin(g)
            for px in range(int(cx-rr), int(cx+rr)+1):
                q = (px+.5-cx)/rr
                if abs(q) >= 1: continue
                light = np.sqrt(1-q*q)*.8-q*.45+dep*.35; c = 0 if abs(q) > .93 else 1 if light < .5 else 2 if light < 1.02 else 3
                if .1 < q < .24 and dep > -.4: c = 1
                v[n, 128+px] = c
    save('columns', v+0, (0x0f, (0x04, 0x15, 0x36)))
def city():
    W = 256; v = np.zeros((144, W), int); r = np.random.default_rng(11)
    for _ in range(34): v[r.integers(0, 60), r.integers(0, W)] = r.choice([1, 2, 3])
    X = 0
    while X < W:       # far away: towers with windows
        w = int(r.choice([16, 16, 24, 32])); w = min(w, W-X); top = 8*int(r.integers(5, 10)); v[top:96, X:X+w] = 1; v[top, X:X+w] = 2; v[top:96, X] = 2
        kind = r.integers(0, 3)
        for Y in range(top+3, 96, 4):
            for i in range(3, w-1, 4):
                if r.random() < (.62, .4, .25)[kind]: v[Y:Y+2, X+i:X+i+(2 if kind else 1)] = 3 if (i*7+Y*3+kind) % 5 else 2
        if w == 16: v[top-10:top, X+8] = 2; v[top-11, X+8] = 3
        X += w
    n = v[96:]; n[:] = 1; X = 0; k = 0
    for w, top, pal in ((32, 16, 1), (32, 0, 2), (48, 24, 1), (16, 8, 2), (32, 16, 2), (32, 4, 1), (32, 24, 2), (32, 8, 1)):
        c = n[:, X:X+w]; c[top:] = 0; c[top:top+2] = 2; c[top:, :1] = 2; c[top:, -1:] = 2
        for Y in range(top+7, 44, 8):
            for i in range(5, w-6, 8): c[Y:Y+4, i:i+4] = 3 if r.random() < .5 else (2 if r.random() < .3 else 0)
        c[c > 0] += 4*pal; X += w
    # Two signs, in lights.
    for text, X, Y, p in (('AXO', 40, 118, 2), ('NEON', 163, 110, 1)):
        n = v[Y-3:Y+10, X-3:X+6*len(text)+2]; n[:] = 0; n[0] = n[-1] = p*4+2; n[:, 0] = n[:, -1] = p*4+2
        for i, ch in enumerate(text):
            for j, row in enumerate(bytes.fromhex(FONT[ch])):
                for q in range(5):
                    if row >> 4-q & 1: v[Y+j, X+i*6+q] = p*4+3
    v[142:] = 12+3; save('city', v, (0x0f, (0x02, 0x12, 0x38), (0x02, 0x15, 0x35), (0x02, 0x1c, 0x3c), (0x03, 0x13, 0x25)))
def wide(y): return 3+y*.7
def street():
    v = np.zeros((96, 512), int); x = np.arange(512)-128+.5
    for y in range(96):
        w = wide(y); u = x/w; c = np.floor(u) % 2; e = np.minimum(u % 1, 1-u % 1)*w; v[y] = np.where(c == 0, 2 if y > 9 else 1, 1 if y > 40 else (1 if y % 2 else 0) if y > 24 else 0); v[y][e < .35+y/70] = 3
        if y < 5: v[y] = 3 if y < 1 else 2 if y < 3 else 1
    v[:, 472:] = 0; save('street', v+12*(v > 0), (0x0f, STAR, STAR, STAR, (0x03, 0x13, 0x25)))
def figures():
    names = [l.split()[0] for l in open(AXO+'sprites.txt') if l.strip()]; sheet = Image.open(AXO+'sprites.png').convert('RGBA'); P = ((0x0f, 0x25, 0x30), (0x0f, 0x15, 0x25))
    def one(n, turn, mirror=False):
        k = names.index(n); im = sheet.crop((k % 8*192, k//8*192, k % 8*192+192, k//8*192+192)); im = im.transpose(0) if mirror else im; rgb, m = small(im.rotate(turn, Image.BICUBIC, center=(96, 100)).crop((8, 8, 184, 184)), (48, 48)); return fit(rgb, m, P, 8, 16)
    save('spin', np.hstack([one('one-fall', -20-60*k) for k in range(6)]), (0x0f, *P))
    save('hop', np.hstack([one('one-jump', 6), one('one-jump', -8), one('one-fall', -30), one('one-walk1', 0), one('one-blow', 0)]), (0x0f, *P))
    v = np.zeros((32, 96), int); y, x = np.mgrid[0:16, 0:16]-7.5
    for k, (lift, open_) in enumerate(((3, 3), (7, 6))):    # splashes
        for s in (-1, 1):
            for j in range(4): cx, cy = s*open_*(j+1)/4*1.1, 7-lift*np.sin((j+1)/4*2.6)*1.7; q = np.hypot(x-cx, y-cy) < 1.9-.25*j; v[:16, k*16:k*16+16][q] = 2 if j < 2 else 3
    q = (np.abs(x+y) < .8) & (x > -7); v[:16, 32:48][q] = 1; q = np.hypot(x+5, y-5) < 1.6; v[:16, 32:48][q] = 3; v[:16, 32:48][(np.abs(x+y) < .8) & (x < 0) & (x > -5)] = 2; v[v > 0] += 4
    for k, (w, h, X) in enumerate(((3, 10, 48), (5, 15, 56), (9, 28, 64), (14, 32, 80))):   # lights along the street
        W = 8 if w < 8 else 16; Y, Z = np.mgrid[0:h, 0:W]; c = (W-1)/2; rr = w/2; d = np.hypot(Z-c, Y-rr+.5); q = np.where(d < rr*.55, 2, np.where(d <= rr+.1, 1, 0)); q[(Y > 2*rr-1) & (np.abs(Z-c) < max(.6, w/9))] = 3
        full = np.zeros((32 if h > 16 else 16, W), int); full[-h:] = q; v[:full.shape[0], X:X+W] = full
    save('things', v, (0x0f, (0x28, 0x30, 0x17), (0x11, 0x21, 0x30)))
if __name__ == '__main__': lake(); words(); throat(); columns(); city(); street(); figures()
