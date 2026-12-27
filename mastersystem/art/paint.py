"""Paints the pictures into assets/*.png: 16 colours each, of the console's 64.
The demo is built from the files; run this only to paint them again."""
import numpy as np, sys
from PIL import Image, ImageDraw
rng = np.random.default_rng(7)
def P(s): return [tuple(int(c)*85 for c in x) for x in s.split()]
B = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
def save(name, ix, pal):
    ix = np.asarray(ix).astype('uint8'); im = Image.fromarray(ix, 'P'); im.putpalette([v for c in (pal+[(0, 0, 0)]*16)[:16] for v in c]); im.save(f'assets/{name}.png'); print(name, ix.shape[::-1])
def near(rgb, pal, use=None):
    """An RGBA picture to the palette; 0 where it is clear."""
    a = np.asarray(rgb).astype(float); p = np.array(pal, float); use = list(use or range(1, len(pal)))
    d = ((a[..., None, :3]-p[use])**2*[.3, .5, .2]).sum(-1); r = np.array(use)[d.argmin(-1)]
    return np.where(a[..., 3] > 127, r, 0) if a.shape[-1] == 4 else r
# --- the axolotl, one drawing for every scene
PINK, PINKL, PINKD, GILL, GILLD, WHITE, INK, BLUSH = (255,170,170), (255,170,255), (255,85,170), (255,0,170), (170,0,85), (255,255,255), (0,0,0), (255,85,85)
class Pen:
    def __init__(s, w, h, k=8): s.k = k; s.im = Image.new('RGBA', (w*k, h*k), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.w, s.h = w, h
    def e(s, x, y, rx, ry, c): k = s.k; s.d.ellipse([(x-rx)*k, (y-ry)*k, (x+rx)*k, (y+ry)*k], fill=c)
    def poly(s, p, c): s.d.polygon([(x*s.k, y*s.k) for x, y in p], fill=c)
    def line(s, p, c, w): s.d.line([(x*s.k, y*s.k) for x, y in p], fill=c, width=int(w*s.k), joint='curve')
    def small(s):
        a = np.asarray(s.im).astype(float); a = a.reshape(s.h, s.k, s.w, s.k, 4); al = a[..., 3:].sum((1, 3)); c = (a[..., :3]*a[..., 3:]).sum((1, 3))/np.maximum(al, 1)
        return np.concatenate([c, al/s.k**2], -1)
def head(p, x, y, r, sway=0, eyes=True):
    for side in (-1, 1):
        for i, (gx, gy) in enumerate(((1.35, -.95), (1.6, -.35), (1.45, .25))):
            tip = (x+side*r*gx, y+r*gy+sway*side*(1.2-i*.4)); a = (x+side*r*.75, y+r*(gy*.45))
            p.line([a, tip], GILLD, r*.17); p.e(*tip, r*.2, r*.2, GILL)
            for k in (.45, .7): q = (a[0]+(tip[0]-a[0])*k, a[1]+(tip[1]-a[1])*k); p.e(q[0], q[1]-r*.13, r*.12, r*.12, GILL); p.e(q[0], q[1]+r*.13, r*.12, r*.12, GILL)
    p.e(x, y, r*1.02, r*.82, PINKD); p.e(x, y-r*.05, r*.98, r*.76, PINK); p.e(x-r*.25, y-r*.36, r*.5, r*.3, PINKL)
    if eyes:
        for side in (-1, 1):
            p.e(x+side*r*.5, y+r*.02, r*.2, r*.24, INK); p.e(x+side*r*.5+r*.06, y-r*.08, r*.08, r*.09, WHITE); p.e(x+side*r*.72, y+r*.34, r*.15, r*.08, BLUSH)
        p.d.arc([(x-r*.2)*p.k, (y+r*.1)*p.k, (x+r*.2)*p.k, (y+r*.42)*p.k], 15, 165, fill=GILLD, width=int(r*.09*p.k))
def sunset():
    pal = P('000 330 332 321 311 022 333 133 210 100 302 003 110 031 012 230'); a = np.zeros((192, 256), int); y, x = np.mgrid[0:192, 0:256]
    # clouds: strips, each its own speed
    for top, bot, n, sz in ((0, 24, 3, 15), (24, 40, 4, 9), (40, 52, 5, 6), (52, 60, 6, 4)):
        s = np.zeros((bot-top, 128)); yy, xx = np.mgrid[0:bot-top, 0:128]; base = bot-top-3
        for i in range(n):
            cx = i*128/n+rng.integers(0, 14); w = sz*rng.uniform(.8, 1.3)
            for k in range(7): dx = (k-3)*w*.42; r = w*(.62-.07*abs(k-3))*rng.uniform(.8, 1.1); s = np.maximum(s, 1-np.hypot((xx-cx-dx+64) % 128-64, (yy-base)*1.55+r*.3)/r)
        s[yy > base] = 0; lit = (yy/(base+1))+s*.35; c = np.where(s > 0, np.where(lit > 1.0-.12*B[yy % 4, xx % 4]*3, 3, np.where(lit > .72-.4*B[yy % 4, xx % 4]+.1, 4, 8)), 0)
        a[top:bot] = np.tile(c, 2)
    r = np.hypot(x-127.5, y-104); sun = (r < 42) & (y < 104)
    for k, (yy, h) in enumerate(((82, 1), (88, 2), (94, 3), (100, 3))): sun &= ~((y >= yy) & (y < yy+h))
    a[sun] = 1
    # the sea: the sun's road, then glints made of a few pieces, then waves
    for yy in range(105, 152):
        w = 14+(yy-104)*.55; f = .85-.45*(yy-104)/48
        for k in range(-7, 8):
            cx = 128+k*w/6; q = abs(k)/7
            if (yy-105) % 3 != 2 and rng.random() < f*(1.1-q): l = rng.integers(2, 5+(yy-104)//8); xx = int(cx); a[yy, xx-l//2:xx+l] = 1
    bits = [np.zeros((8, 16), int) for _ in range(5)]
    for i, b in enumerate(bits):
        for _ in range(2+i//2): u, v, l = rng.integers(0, 10), rng.integers(0, 8), rng.integers(3, 7); b[v, u:u+l] = 5 if rng.random() < .8 else 7
    for ty in range(13, 19):
        for tx in range(16):
            if (tx < 6 or tx > 9): a[ty*8:ty*8+8, tx*16:tx*16+16] = bits[rng.integers(0, 5)] if rng.random() < .75 else 0
    for i, (top, per, amp) in enumerate(((152, 64, 2), (160, 64, 2.5), (168, 64, 3), (176, 128, 4), (184, 128, 4))):
        yy, xx = np.mgrid[0:8, 0:256]; w = 4+np.sin(xx*2*np.pi/per+i)*amp*.6+np.sin(xx*4*np.pi/per+i*2)*amp*.4-1
        c = np.where(yy < w-1, -1, np.where(yy < w+.6, 6 if i > 1 else 7, np.where(yy < w+2.4, 7 if i > 2 else 5, 0)))
        a[top:top+8] = np.where(c > 0, c, a[top:top+8]*0+(0 if i else 0))
    save('sunset', a, pal)
SPR = P('000 322 323 312 302 101 333 000 311 330 320 210 023 012 111 222')     # the sprites of the first scenes
SPR[7] = (0, 0, 0)
def surfer():
    out = []
    for pose in (0, 1):
        p = Pen(48, 48); t = 1.2 if pose else -1.2
        p.poly([(1, 40+t), (6, 37+t*.7), (42, 37-t*.7), (47, 33-t), (45, 40-t), (38, 43-t*.7), (8, 43+t*.7)], (255,255,0)); p.line([(4, 40+t), (44, 38-t)], (255,170,0), 1.4); p.line([(10, 42.4+t*.7), (37, 42.6-t*.7)], (170,85,0), 1)
        p.line([(18, 32), (9, 34), (5, 29+t)], PINKD, 4)                         # tail
        p.e(17, 37, 4, 2.6, PINKD); p.e(31, 37, 4, 2.6, PINKD); p.e(24, 31, 8.5, 7.5, PINKD); p.e(24, 30.5, 7.6, 6.8, PINK); p.e(24, 32, 4.6, 4.8, PINKL)
        p.line([(17, 28), (10, 24+t*2)], PINK, 3); p.line([(31, 28), (39, 25-t*2)], PINK, 3); head(p, 24, 16.5, 14, t*1.2); out.append(near(p.small(), SPR))
    save('surfer', np.hstack(out), SPR)
def far():
    """Islands and gulls, for the first scene: 24x16 twice, gulls 16x16 twice."""
    a = np.zeros((16, 80), int); y, x = np.mgrid[0:16, 0:24]
    h = 6+3*np.sin(x*.32)+1.5*np.sin(x*.9); a[:, 0:24] = np.where((y > 15-h*np.sin((x+.5)/24*np.pi)), np.where(y > 13, 5, 14), 0)
    a[:, 24:48] = np.where((y > 15-4*np.sin((x+.5)/24*np.pi)-(np.abs(x-9) < 3)*3), np.where(y > 13, 5, 14), 0)
    for i, d in ((48, 3), (64, -2)):
        for k in range(7): yy = 8-round(d*np.sin(k/6*np.pi*.8)); a[yy, i+8+k] = a[yy, i+7-k] = 6; a[yy+1, i+8+k] = a[yy+1, i+7-k] = 15 if k < 5 else 0
    save('far', a, SPR)
from fonts import FONT, big
def logo():
    """The name in chrome, 224x56; one colour a line of the picture, more depth behind."""
    pal = P('000 333 001 012 023 133 333 332 321 310 200 100 111 222 003 303'); k = 8; w, h = 240, 56
    im = Image.new('L', (w*k, h*k), 0); d = ImageDraw.Draw(im); x = 6
    for ch in 'BANANAI':
        x += big(d, ch, x, 5, 28 if ch != 'I' else 12, 42, 8, k)+4
    m = np.asarray(im.resize((w, h), Image.LANCZOS)) > 127; print('logo width', x)
    a = np.zeros((h, w), int)
    for s in range(6, 0, -1): sh = np.zeros_like(m); sh[s:, s:] = m[:-s, :-s]; a[sh] = 11 if s > 3 else 10
    y = np.mgrid[0:h, 0:w][0]; ramp = [2, 3, 3, 4, 4, 5, 5, 6, 6, 9, 9, 8, 8, 7, 7, 6]; t = (y-5)/42*15.99; f = np.clip(t+(B[y % 4, np.mgrid[0:h, 0:w][1] % 4]-.5)*1.2, 0, 15).astype(int)
    a[m] = np.array(ramp)[f][m]; er = m.copy(); er[1:, 1:] &= m[:-1, :-1]; a[m & ~er] = 6                  # the edge that takes the light
    out = np.zeros((56, 256), int); out[:, 8:248] = a; save('logo', out, pal)
def road():
    pal = P('000 000 000 000 000 101 202 303 001 012 113 333 330 003 011 111'); H = 224; a = np.zeros((H, 256), int); y, x = np.mgrid[0:H, 0:256]
    hor = 96
    # far hills: lines of light
    m1 = 10+7*np.sin(x*2*np.pi/128)+5*np.sin(x*2*np.pi/64+1)+2.5*np.sin(x*2*np.pi/32); d1 = hor-m1-y
    a[(d1 < 0) & (y < hor)] = 8; a[(np.abs(d1) < .8)] = 7
    b = (d1 < 0) & (y < hor) & ((x+(y-hor)*0) % 16 == 0); a[b] = 5; a[(d1 < -1) & (y < hor) & (y % 6 == 0)] = 5
    # the city behind, in the middle of a quiet sky
    for bx in range(0, 128, 8):
        h = int(rng.integers(8, 34)); s = (x % 128 >= bx) & (x % 128 < bx+8-(bx % 16 == 0)) & (y >= hor-h-6) & (y < hor) & (d1 > .8); a[s] = 9
        lit = s & (x % 4 == 1) & (y % 4 == 1) & (((x//4*7+y//4*13+bx) % 5) < 2); a[lit] = 12 if bx % 24 else 10
    r = np.abs(x-127.5); k = (y-hor+1).clip(0); half = k*1.02+1.5; g = y >= hor
    a[g] = 1; a[g & (r < half*1.17)] = 2; a[g & (r < half)] = 3; a[g & (r < half*.05+.2)] = 4; a[g & (np.abs(r-half*.9) < half*.025+.2)] = 11
    save('road', a, pal)
CARP = P('000 322 323 312 302 101 333 000 311 330 320 203 023 012 111 222'); CARP[7] = (0, 0, 0)
def car():
    out = []
    for lean in (-1, 0, 1):
        p = Pen(48, 48); l = lean*2.2
        p.e(24, 44.5, 23, 3, (85,85,85)); p.d.rounded_rectangle([2*8, 34*8, 13*8, 46*8], 16, fill=INK); p.d.rounded_rectangle([35*8, 34*8, 46*8, 46*8], 16, fill=INK)
        p.poly([(10+l, 22), (38+l, 22), (43, 31), (5, 31)], (0,170,255)); p.poly([(13+l, 24), (35+l, 24), (38, 30), (10, 30)], (0,85,170))
        q = Pen(48, 48); head(q, 24+l*1.4, 14.5, 11.5, lean*1.5, eyes=False); p.im.alpha_composite(q.im)
        p.e(24+l*1.4, 9.5, 2, 4, PINKD); p.d.rounded_rectangle([3*8, 29*8, 45*8, 41*8], 30, fill=(170,0,255)); p.d.rounded_rectangle([3*8, 29*8, 45*8, 32*8], 20, fill=(255,170,255))
        for s in (0, 1): x = 5 if s == 0 else 34; p.d.rounded_rectangle([x*8, 33*8, (x+9)*8, 37*8], 12, fill=(255,85,85)); p.d.rounded_rectangle([(x+2)*8, 34*8, (x+7)*8, 35.6*8], 6, fill=(255,255,0))
        p.d.rectangle([17*8, 34*8, 31*8, 39*8], fill=INK); p.line([(19, 36.5), (29, 36.5)], (255,255,255), 1.6); out.append(near(p.small(), CARP))
    save('car', np.hstack(out), CARP)
def palms():
    """A palm of light and a sign, in four sizes: 24x64, 16x48, 16x32, 8x16."""
    a = np.zeros((64, 2*64), int)
    for kind in (0, 1):
        ox = kind*64
        for w, h, ux in ((24, 64, 0), (16, 48, 24), (16, 32, 40), (8, 16, 56)):
            p = Pen(w, h); s = h/64; cx = w/2; C = (0,170,255); M = (255,0,170)
            if kind == 0:
                p.line([(cx-1.5*s, h), (cx+1*s, h*.62), (cx, h*.26)], M, max(1.2, 3*s))
                for ang in (-168, -140, -112, -68, -40, -12):
                    v = np.radians(ang); r = min(w*.62, 15*s+2); pts = [(cx+np.cos(v)*r*t, h*.26+np.sin(v)*r*t*.9+t*t*15*s) for t in (0, .35, .7, 1)]; p.line(pts, C, max(1.1, 3*s)); 
            else:
                p.line([(cx, h), (cx, h*.3)], C, max(1.2, 3*s)); p.poly([(0, h*.05), (w, h*.05), (w, h*.42), (0, h*.42)], (255,255,0)); p.poly([(w*.08, h*.08), (w*.92, h*.08), (w*.92, h*.39), (w*.08, h*.39)], (170,0,255))
                p.poly([(w*.2, h*.12), (w*.55, h*.12), (w*.85, h*.235), (w*.55, h*.35), (w*.2, h*.35), (w*.5, h*.235)], (255,255,255))
            t = p.small(); t[..., 3] *= 1.6; a[64-h:, ox+ux:ox+ux+w] = near(t, CARP)
    save('roadside', a, CARP)
def plasma():
    """A quarter of it: the rest is this turned over. 15 steps of a wheel of colours."""
    y, x = np.mgrid[0:112, 0:128]+.5; v = np.cos(x*np.pi/64)*1.3+np.cos(y*np.pi/56)*1.2+np.cos(np.hypot((x-128)*.9, y-112)*np.pi/38)*.9+np.cos(x*np.pi/128)*np.cos(y*np.pi/112)*2
    f = v*3.4; i = np.floor(f+B[y.astype(int) % 4, x.astype(int) % 4]*.9).astype(int) % 15; save('plasma', i+1, P('000 300 310 320 330 230 130 030 031 032 033 023 013 003 103 203'))
def turning():
    """The face of the turning scene: 32x32 in four colours, edges that meet."""
    a = np.zeros((32, 32), int); y, x = np.mgrid[0:32, 0:32]; cx, cy = 15.5, 17
    for side in (-1, 1):
        for gx, gy, ty in ((8, 10, 3), (9, 15, 11), (9, 20, 20)):
            for k in range(8): px = cx+side*(gx+k*.8); py = gy+(ty-gy)*k/7; a[np.hypot(x-px, y-py) < (2.1 if k > 5 else 1.3)] = 2
    a[((x-cx)/11)**2+((y-cy)/9.4)**2 < 1] = 1
    for side in (-1, 1): ex = cx+side*5; a[(abs(x-ex) < 1.6) & (abs(y-16) < 2.1)] = 0; a[15, int(ex+.5)] = a[14, int(ex+.5)] = 3; a[(abs(x-cx-side*8) < 1.1) & (y == 20)] = 2
    for px, py in ((13, 20), (14, 21), (15, 21), (16, 21), (17, 21), (18, 20)): a[py, px] = 2
    for px, py in ((1, 29), (16, 1), (29, 28)): a[py:py+2, px:px+2] = 2
    save('turning', a, P('102 322 302 333'))
BUBP = P('000 333 233 133 033 023 013 012 332 323 313 303 203 330 320 111')
def stage():
    """Where the axolotl turns: tubes of light, a floor of tiles, a round step. Empty in the middle, 128x128 at 64,16."""
    a = np.zeros((192, 256), int); y, x = np.mgrid[0:192, 0:256]; r = np.abs(x-127.5)
    for c, tone in ((110, (7, 6, 4, 1)), (84, (12, 12, 11, 9))):
        q = np.abs(r-c); on = (y > 20) & (y < 140); a[on & (q < 5)] = 0; a[on & (q < 4.2)] = tone[0]; a[on & (q < 3)] = tone[1]; a[on & (q < 2)] = tone[2]; a[on & (q < 1)] = tone[3]
        cap = ((y > 14) & (y <= 20) | (y >= 140) & (y < 146)) & (q < 6); a[cap] = 15
    g = y >= 144; z = 900/(y-134.).clip(1); u = r*z/60; a[g] = np.where((np.floor(z/6)+np.floor(u/2.2)) % 2 > 0, 12, 7)[g]; a[(y == 144)] = 4
    e = (r/50)**2+((y-153)/8)**2; e2 = (r/50)**2+((y-157)/8)**2; g = y >= 144; a[g & (e2 < 1)] = 12; a[g & (e < 1)] = 10; a[g & (e < .82)] = 9; a[g & (e < .5)] = 1
    save('stage', a, BUBP)
def bubbles():
    pal = BUBP; out = []
    for tone in ((1, 2, 3, 4, 5), (1, 9, 10, 11, 12), (1, 8, 13, 14, 14)):
        for d in (8, 7, 6, 5, 4, 3):
            y, x = np.mgrid[0:8, 0:8]-(d/2-.5); r = np.hypot(x, y)/(d/2); c = np.zeros((8, 8), int); c[r <= 1.02] = tone[2]; c[(r <= 1.02) & (r > .72)] = tone[4]; c[(r <= .72) & (x+y > 0)] = tone[3]
            c[np.hypot(x+d*.16, y+d*.16) < d*.17] = tone[0] if d > 4 else tone[1]; out.append(c)
    save('bubbles', np.hstack(out), pal)
def font():
    a = np.zeros((8*4, 128), int); b = np.zeros((16*4, 256), int)
    for i, ch in enumerate(FONT):
        g = [[int(v) for v in f'{int(FONT[ch][k:k+2], 16):05b}'] for k in range(0, 14, 2)]; ox, oy = i % 16, i//16
        m = np.zeros((8, 8), int); m[0:7, 1:6] = g; a[oy*8:oy*8+8, ox*8:ox*8+8] = m*1
        s = np.kron(np.array(g), np.ones((2, 2), int)); f = np.zeros((16, 16), int); f[2:16, 4:14] = np.where(s, 15, f[2:16, 4:14]); f[1:15, 3:13] = np.where(s, 1, f[1:15, 3:13]); b[oy*16:oy*16+16, ox*16:ox*16+16] = f
    save('font', a, P('000 333')); save('bigfont', b, P('000 333 000 000 000 000 000 000 000 000 000 000 000 000 000 102'))
if __name__ == '__main__':
    todo = sys.argv[1:] or 'sunset surfer far logo road car palms plasma turning stage bubbles font'.split()
    for f in todo: globals()[f]()
