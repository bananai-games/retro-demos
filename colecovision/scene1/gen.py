"""Makes the data of the scene: tunnel tiles, maps, axolotl, sprites, font.

The tunnel: a cell of the map is a byte phase<<4 | kind. A kind is how the
light runs across the 8x8 cell (a gradient), a phase where it starts. Adding
t<<4 to every byte moves the whole tunnel by t steps, wrapping by itself: that
one addition a cell is what the Z80 does live, 768 times a frame.
"""
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
PAL = np.array([(0,0,0),(0,0,0),(33,200,66),(94,220,120),(84,85,237),(125,118,252),(212,82,77),(66,235,245),
 (252,85,84),(255,121,120),(212,193,84),(230,206,128),(33,176,59),(201,91,186),(204,204,204),(255,255,255)], float)
BAYER = np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],
 [3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]])/64+1/128
RAMP = [1,1,4,5,7,15,7,5,4,1,1,13,9,15,9,13]
KINDS, MAPS = 14, 16
W, H = 32, 24

def ideal(ph):
    ph = np.mod(ph, 16); i = np.floor(ph).astype(int); f = (ph-i)[..., None]
    r = PAL[RAMP]
    return r[i]*(1-f) + r[(i+1) % 16]*f

def field(m):
    a = 2*np.pi*m/MAPS
    cx, cy = 128+11*np.cos(a), 96+7*np.sin(a)
    y, x = np.mgrid[0:H*8, 0:W*8]+.5
    dx, dy = x-cx, (y-cy)*1.12
    r = np.hypot(dx, dy)+1e-3
    ph = -A*16*np.log(r/30) if LOG else -r*16/P
    return ph + ARMS*16*np.arctan2(dy, dx)/(2*np.pi) + 1.1*np.sin(np.arctan2(dy,dx)*6)*0
SHARP = 1.7
LOG, A, P, ARMS = True, 1.6, 34, 2

def cells(ph):
    """Mean phase and gradient of each cell, over the wrap."""
    g = np.exp(2j*np.pi*ph/16).reshape(H, 8, W, 8).transpose(0, 2, 1, 3)
    gx = np.angle((g[..., :, 1:]*np.conj(g[..., :, :-1])).mean((2, 3)))*16/(2*np.pi)
    gy = np.angle((g[..., 1:, :]*np.conj(g[..., :-1, :])).mean((2, 3)))*16/(2*np.pi)
    q = np.arange(8)-3.5
    flat = g*np.exp(-2j*np.pi/16*(gx[..., None, None]*q[None, None, None, :]+gy[..., None, None]*q[None, None, :, None]))
    return np.mod(np.angle(flat.mean((2, 3)))*16/(2*np.pi), 16), gx, gy

def quant(img, choose=range(1, 16)):
    """8x1 rows of two colours, dithered. img h,w,3 -> pattern and colour."""
    h, w, _ = img.shape
    pat = np.zeros((h, w//8), int); col = np.zeros((h, w//8), int); out = np.zeros_like(img)
    ch = list(choose)
    for y in range(h):
        for c in range(w//8):
            t = img[y, c*8:c*8+8]; best = None
            for i in range(len(ch)):
                for j in range(i, len(ch)):
                    p, q = PAL[ch[i]], PAL[ch[j]]; d = q-p; n = (d@d) or 1
                    k = np.clip((t-p)@d/n, 0, 1); k = np.clip((k-.5)*SHARP+.5, 0, 1)
                    e = ((t-(p+k[:, None]*d))**2).sum() + .06*n*(k*(1-k)).sum()
                    if best is None or e < best[0]: best = (e, ch[i], ch[j], k)
            _, i, j, k = best
            on = k > BAYER[y % 8]
            pat[y, c] = sum(int(b) << (7-x) for x, b in enumerate(on)); col[y, c] = j << 4 | i
            out[y, c*8:c*8+8] = np.where(on[:, None], PAL[j], PAL[i])
    return pat, col, out

def kinds(all_cells, third):
    """The 14 gradients that serve a third of the screen best (k-means)."""
    v = np.concatenate([np.stack([gx[third*8:third*8+8].ravel(), gy[third*8:third*8+8].ravel()], 1) for _, gx, gy in all_cells])
    rng = np.random.default_rng(3); c = v[rng.choice(len(v), KINDS, replace=False)]
    for _ in range(60):
        k = ((v[:, None]-c[None])**2).sum(2).argmin(1)
        c = np.array([v[k == i].mean(0) if (k == i).any() else v[rng.integers(len(v))] for i in range(KINDS)])
    return c

def make():
    cs = [cells(field(m)) for m in range(MAPS)]
    q = np.arange(8)-3.5; tiles = []; maps = np.zeros((MAPS, H, W), int)
    for th in range(3):
        c = kinds(cs, th); ts = {}
        for k in range(KINDS):
            for p in range(16):
                pat, col, out = quant(ideal(p+c[k, 0]*q[None, :]+c[k, 1]*q[:, None]), [1,4,5,7,9,13,15])
                ts[p << 4 | k] = (pat[:, 0], col[:, 0], out)
        tiles.append(ts)
        for m, (ph, gx, gy) in enumerate(cs):
            s = slice(th*8, th*8+8)
            k = ((gx[s][..., None]-c[:, 0])**2+(gy[s][..., None]-c[:, 1])**2).argmin(2)
            maps[m, s] = (np.round(ph[s]).astype(int) % 16) << 4 | k
    return tiles, maps

def show(tiles, maps, m, t):
    o = np.zeros((192, 256, 3))
    for y in range(H):
        for x in range(W):
            o[y*8:y*8+8, x*8:x*8+8] = tiles[y//8][(maps[m, y, x]+(t << 4)) & 255][2]
    return o


AXO_W, AXO_H, PAD = 6, 5, 4
# The axolotl by hand, 48x38: p body, r gills, d edge, w white, k pupil, m mouth.
def axolotl(pose):
    o = Image.new('L', (AXO_W*8*4, (AXO_H*8+PAD*2)*4), 0); d = ImageDraw.Draw(o); S = 4
    def e(x, y, rx, ry, v): d.ellipse([(x-rx)*S, (y-ry+PAD)*S, (x+rx)*S, (y+ry+PAD)*S], fill=v)
    up = -1.5 if pose else 1
    for side in (-1, 1):                       # three gills a side
        for i, (gx, gy) in enumerate(((13, 5), (18, 12), (17, 19))):
            g = gy+up*(1.4-i*.5)
            for k in range(5):
                f = k/4; e(24+side*(9+(gx-9+3)*f), 15+(g-15)*f, 2.2+f*1.1, 2.2+f*1.1, 1)
    e(24+(4 if pose else -4), 37, 5, 2.2, 2)   # tail
    e(24, 30.5, 8, 7.5, 2); e(24, 14.5, 14.5, 12, 2)
    e(24, 31.5, 4.2, 5, 3)                     # belly
    for side in (-1, 1):
        e(24+side*9, 28+(up if side < 0 else -up), 3, 2.2, 2); e(24+side*5, 37, 3.4, 2, 2)
        e(24+side*7, 13.5, 4.1, 5, 3)
        e(24+side*6.3, 14.2, 2.4, 3.1, 4); e(24+side*7+.2, 12.6, .9, 1, 3)
        e(24+side*11, 20.5, 2, 1.2, 1)         # cheeks
    d.arc([21*S, (17+PAD)*S, 27*S, (22.5+PAD)*S], 10, 170, fill=1, width=5)
    m = np.asarray(o); h, w = m.shape[0]//4, m.shape[1]//4
    v = m.reshape(h, 4, w, 4).transpose(0, 2, 1, 3).reshape(h, w, 16)
    img = np.array([[np.bincount(c, minlength=5).argmax() for c in r] for r in v])
    col = np.array([1, 8, 9, 15, 1])[img]; pal = PAL.copy(); rgb = PAL[col]
    global SHARP; keep, SHARP = SHARP, 50.0
    pat, c, out = quant(rgb, [1, 8, 9, 15]); SHARP = keep
    return pat.T, c.T, out                     # column first

FONT = {'0':'0E11131519110E','1':'040C040404040E','2':'0E11010204081F','3':'1F02040201110E','5':'1F101E0101110E','8':'0E11110E11110E','9':'0E11110F01020C',
 'A':'0E11111F111111','B':'1E11111E11111E','C':'0E11101010110E','D':'1C12111111121C','E':'1F10101E10101F','F':'1F10101E101010','H':'1111111F111111',
 'I':'0E04040404040E','K':'11121418141211','L':'1010101010101F','M':'111B1515111111','N':'11111915131111','O':'0E11111111110E','R':'1E11111E141211',
 'S':'0F10100E01011E','T':'1F040404040404','V':'1111111111 0A04'.replace(' ',''),'Y':'11110A04040404','Z':'1F01020408101F','.':'00000000000C0C','-':'0000001F000000',' ':'00000000000000'}
TEXT = ['1982  -  Z80 AT 3.58 MHZ', 'ONE KILOBYTE OF RAM']
BIG = [['..#..', '.##..', '..#..', '..#..', '.###.'], ['#..#.', '#.#..', '##...', '#.#..', '#..#.'], ['###..', '#..#.', '###..', '#..#.', '###..']]

def spare(n): return (n % 16) << 4 | 14+n//16

def bubble(p):
    """An 8x8 bubble of a letter, its light going round with the phase."""
    y, x = np.mgrid[0:8, 0:8]-3.5; r = np.hypot(x, y); a = np.arctan2(y, x)-p*np.pi/8
    l = np.where(r < 4.4, .35+.65*np.clip(np.cos(a), 0, 1)*(r > 1.2), 0)
    c = np.zeros((8, 8, 3)); c = np.where((l > 0)[..., None], np.where((l > .72)[..., None], PAL[15], PAL[11]), PAL[1])
    return c

def ring():
    """The big bubble, 64x64: sixteen sprites of 16x16, the middle four empty."""
    y, x = np.mgrid[0:64, 0:64]-31.5; r = np.hypot(x, y)
    on = (r < 31.8) & (r > 29.6); a = np.arctan2(y, x)
    on |= (r < 27.5) & (r > 25) & (a > -2.7) & (a < -1.95)
    on |= (r < 27.5) & (r > 25.5) & (a > .5) & (a < .9)
    return on
def small(d):
    y, x = np.mgrid[0:16, 0:16]-7.5; r = np.hypot(x, y); a = np.arctan2(y, x)
    return ((r < d/2) & (r > d/2-1.4)) | ((r < d/2-2) & (r > d/2-3.6) & (a > -2.6) & (a < -1.7))
def drop():
    y, x = np.mgrid[0:16, 0:16]-7.5; return np.hypot(x, y) < 2.3
def sprite(b): return [sum(int(v) << (7-i) for i, v in enumerate(b[y, x:x+8])) for x in (0, 8) for y in range(16)]

def c(name, v): 
    v = [int(i) for i in np.asarray(v).ravel()]
    return f'const unsigned char {name}[{len(v)}] = {{{",".join(map(str, v))}}};\n'

if __name__ == '__main__':
    tiles, maps = make(); out = '/* Made by gen.py: do not edit. */\n'
    for th in range(3):
        out += c(f'tile_pat{th}', [tiles[th][p << 4 | k][0] for p in range(16) for k in range(KINDS)])
        out += c(f'tile_col{th}', [tiles[th][p << 4 | k][1] for p in range(16) for k in range(KINDS)])
    out += c('maps', maps)
    axo = [axolotl(n) for n in (0, 1)]
    out += c('axo_pat', [a[0] for a in axo]) + c('axo_col', [a[1] for a in axo])
    b = [quant(bubble(p), [1, 11, 15]) for p in range(16)]
    out += c('bub_pat', [x[0] for x in b]) + c('bub_col', [x[1] for x in b])
    chars = sorted(set(''.join(TEXT))-{' '}); assert len(chars) <= 30, len(chars)
    out += c('font', [[int(FONT[ch][i:i+2], 16) << 2 for i in range(0, 14, 2)]+[0] for ch in chars]) + f'#define CHARS {len(chars)}\n'
    for i, t in enumerate(TEXT):
        t = t.center(32); out += c(f'text{i}', [spare(chars.index(ch)) if ch != ' ' else spare(31) for ch in t])
    blocks = []
    for L in BIG:                              # a border of dark round each letter
        g = [[0]*6 for _ in range(7)]
        for y in range(5):
            for x in range(5):
                if L[y][x] == '#': g[y+1][x+1] = 1
        blocks.append([[spare((x+y) % 16) if v else spare(31) for x, v in enumerate(r)] for y, r in enumerate(g)])
    out += c('big', [[v for L in blocks for v in L[y]] for y in range(7)])
    dirs = [(np.cos(i*2*np.pi/24+.1)*(300+130*(i % 4)), np.sin(i*2*np.pi/24+.1)*(300+130*(i % 4))-60) for i in range(24)]
    out += 'const int fly[48] = {'+','.join(str(int(round(v))) for d in dirs for v in d)+'};\n'
    r = ring(); sp = []
    for y in range(4):
        for x in range(4): sp += sprite(r[y*16:y*16+16, x*16:x*16+16])
    for d in (6, 10, 15): sp += sprite(small(d))
    sp += sprite(drop()); out += c('sprites', sp)
    # The cells of the disc that stay dark, a run a row: first column and how many.
    runs = []
    for y in range(8, 16):
        xs = [x for x in range(32) if np.hypot(x*8+4-128, y*8+4-96) < 31]; runs.append((xs[0], len(xs)))
    out += c('runs', runs)
    out += c('disc', [spare((y-1)*6+x-13) if 0 <= y-1 < 5 and 0 <= x-13 < 6 else spare(31) for y, (x0, n) in enumerate(runs) for x in range(x0, x0+n)])
    # Where each tile of the axolotl goes, by columns, as the video chip takes an address.
    out += c('axo_at', [[a & 255, a >> 8 | 0x40] for b0 in (0x0800, 0x2800) for x in range(6) for y in range(5) for a in [b0+spare(y*6+x)*8]])
    s = np.round(np.sin(np.arange(64)*2*np.pi/64)*63).astype(int); out += 'const signed char sine[64] = {'+','.join(map(str, s))+'};\n'
    open('src/data.h', 'w', newline='\n').write(out)
    o = show(tiles, maps, 0, 0)
    for y, (x, n) in enumerate(runs): o[64+y*8:72+y*8, x*8:(x+n)*8] = 0
    o[76:116, 104:152] = axo[0][2][PAD:PAD+40]; o[64:128, 96:160][r] = PAL[7]
    for i, L in enumerate(blocks):
        for y, r_ in enumerate(L):
            for x, v in enumerate(r_): o[y*8+8:y*8+16, (x+6+i*7)*8:(x+7+i*7)*8] = b[v >> 4][2] if v & 15 == 14 else 0
    Image.fromarray(o.astype('uint8')).resize((768, 576), 0).save('build/try.png')
