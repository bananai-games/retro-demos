"""Everything the cartridge carries. python -I gen/make.py [part ...]"""
import sys, os; sys.path.insert(0, os.path.join(os.getcwd(), 'gen'))
from common import *
import live, city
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
LOG, A, P, ARMS = True, 1.6, 34, 2

def slopes(ph):
    """Mean phase and gradient of each cell, over the wrap."""
    g = np.exp(2j*np.pi*ph/16).reshape(H, 8, W, 8).transpose(0, 2, 1, 3)
    gx = np.angle((g[..., :, 1:]*np.conj(g[..., :, :-1])).mean((2, 3)))*16/(2*np.pi)
    gy = np.angle((g[..., 1:, :]*np.conj(g[..., :-1, :])).mean((2, 3)))*16/(2*np.pi)
    q = np.arange(8)-3.5
    flat = g*np.exp(-2j*np.pi/16*(gx[..., None, None]*q[None, None, None, :]+gy[..., None, None]*q[None, None, :, None]))
    return np.mod(np.angle(flat.mean((2, 3)))*16/(2*np.pi), 16), gx, gy

def kinds(all_cells, third):
    """The 14 gradients that serve a third of the screen best (k-means)."""
    v = np.concatenate([np.stack([gx[third*8:third*8+8].ravel(), gy[third*8:third*8+8].ravel()], 1) for _, gx, gy in all_cells])
    rng = np.random.default_rng(3); c = v[rng.choice(len(v), KINDS, replace=False)]
    for _ in range(60):
        k = ((v[:, None]-c[None])**2).sum(2).argmin(1)
        c = np.array([v[k == i].mean(0) if (k == i).any() else v[rng.integers(len(v))] for i in range(KINDS)])
    return c

def make():
    cs = [slopes(field(m)) for m in range(MAPS)]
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


BIG = [['..#..', '.##..', '..#..', '..#..', '.###.'], ['#..#.', '#.#..', '##...', '#.#..', '#..#.'], ['###..', '#..#.', '###..', '#..#.', '###..']]

def bubble(p):
    """An 8x8 bubble of a letter, its light going round with the phase."""
    y, x = np.mgrid[0:8, 0:8]-3.5; r = np.hypot(x, y); a = np.arctan2(y, x)-p*np.pi/8
    l = np.where(r < 4.4, .35+.65*np.clip(np.cos(a), 0, 1)*(r > 1.2), 0)
    c = np.zeros((8, 8, 3)); c = np.where((l > 0)[..., None], np.where((l > .72)[..., None], PAL[15], PAL[11]), PAL[1])
    return c


CH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.-':"            # the letters of the plain font, in order
def words(o, name, lines, code, colw=32):
    """Lines for a third where only some tiles are free: its own few letters."""
    chars = sorted(set(''.join(lines))-{' '}); assert len(chars) <= 30, chars
    o.c(name+'_font', [glyph(c) for c in chars]); define(name.upper()+'_CHARS', len(chars))
    for i, t in enumerate(lines): o.c(f'{name}_{i}', [code(chars.index(c)) if c != ' ' else code(-1) for c in t]); define(f'{name.upper()}_{i}_N', len(t))
def common():
    o = Out('common'); s = sheet(); o.c('sprites', s); define('SPRITES', len(s))
    o.c('font', [glyph(c) for c in CH])
    o.c('sine', [int(round(np.sin(i*np.pi/128)*127)) & 255 for i in range(256)])
    axo = [axolotl(n) for n in (0, 1)]; o.c('axo_pat', [a[0] for a in axo]); o.c('axo_col', [a[1] for a in axo])
    def where(code): return [[a & 255, a >> 8 | 0x40] for b0 in (0x0800, 0x2800) for x in range(6) for y in range(5) for a in [b0+code(y*6+x)*8]]
    o.c('axo_at', where(spare)); o.c('axo_at2', where(spare2))
    b = [quant(bubble(p), [1, 11, 15]) for p in range(16)]; o.c('bub_pat', [x[0] for x in b]); o.c('bub_col', [x[1] for x in b])
    dirs = [(np.cos(i*2*np.pi/24+.1)*(300+130*(i % 4)), np.sin(i*2*np.pi/24+.1)*(300+130*(i % 4))-60) for i in range(24)]
    o.c('fly', [int(round(v)) for d in dirs for v in d], 'int')
    runs = []
    for y in range(8, 16):
        xs = [x for x in range(32) if np.hypot(x*8+4-128, y*8+4-96) < 31]; runs.append((xs[0], len(xs)))
    o.c('runs', runs)
    for name, code in (('disc', spare), ('disc2', spare2)):
        o.c(name, [code((y-1)*6+x-13) if 0 <= y-1 < 5 and 0 <= x-13 < 6 else code(-1) for y, (x0, n) in enumerate(runs) for x in range(x0, x0+n)])
    # The opening circle: half the width, in cells, of each row by its distance from the middle.
    o.c('iris', [[int(min(16, max(0, round(np.sqrt(max(0, r*r-(d+.5)**2)))))) for d in range(12)] for r in np.linspace(0, 20.5, 32)])
    o.close()
def spare(n): return DARK if n < 0 else (n % 16) << 4 | 14+n//16
DARK = 0xFF
def spare2(n): return 0xFF if n < 0 else (0xF0 | n if n < 15 else (n-15) << 4 | 15)
def big(L, code, back=None):
    """Letters of bubbles, with only a shadow to the right and below."""
    h, w = len(L)+1, len(L[0])+1; g = np.zeros((h, w), int)
    m = np.zeros((h+1, w+1), int); m[1:h, 1:w] = [[c == '#' for c in r] for r in L]
    return m[1:, 1:], (m[:-1, :-1] | m[1:, :-1] | m[:-1, 1:])
def segments(L, code):
    """Runs of cells: row, column, how many, the cells; 255 ends."""
    a, sh = big(L, code); out = []
    for y in range(a.shape[0]):
        x = 0
        while x < a.shape[1]:
            if not (a[y, x] or sh[y, x]): x += 1; continue
            s = x
            while x < a.shape[1] and (a[y, x] or sh[y, x]): x += 1
            out += [y, s, x-s]+[code((x_+y)) if a[y, x_] else code(-1) for x_ in range(s, x)]
    return out+[255]
def tunnel():
    tiles, maps = make(); o = Out('bank0')
    for th in range(3):
        o.c(f'tile_pat{th}', [tiles[th][p << 4 | k][0] for p in range(16) for k in range(KINDS)])
        o.c(f'tile_col{th}', [tiles[th][p << 4 | k][1] for p in range(16) for k in range(KINDS)])
    words(o, 'tun', [' ONE KILOBYTE OF MEMORY ', ' Z80 AT 3.58 MHZ  -  1982 '], spare)
    one_kb = [' '.join(r).replace('.', ' ') for r in zip(*[[r.replace('.', ' ') for r in L] for L in BIG])]
    o.c('one_kb', segments(one_kb, lambda n: spare(n if n < 0 else n % 16))); o.close()
    o = Out('bank1'); o.c('maps', maps); o.close()
    Image.fromarray(show(tiles, maps, 0, 0).astype('uint8')).save('build/tunnel.png')

def ball():
    """Sixteen turns of a ball of 80 pixels, each already moved by its own pixels to the right."""
    o = Out('bank2'); R = 40; fr = []; ax = np.radians(20)
    for f in range(16):
        y, x = np.mgrid[0:80, 0:88]+.5; x = x-R-(f & 7); y = y-R; rr = np.hypot(x, y); on = rr < R-.3
        z = np.sqrt(np.clip(R*R-x*x-y*y, 0, None))/R; X, Y = x/R, y/R
        u, v = X*np.cos(ax)+Y*np.sin(ax), -X*np.sin(ax)+Y*np.cos(ax)          # its axis leans
        lon = np.arctan2(u, z)-f/16*np.pi/2; lat = np.arcsin(np.clip(v, -1, 1))
        chk = (np.floor(lon/(np.pi/4))+np.floor(lat/(np.pi/6))) % 2 == 0
        light = np.clip((-.5*X-.62*Y+.6*z), 0, 1); shine = np.clip(light-.93, 0, 1)*12
        l = np.where(chk, .42+.85*light, .03+.30*light)+shine; l = np.where(rr > R-1.6, .75, l)
        b = on & (l > BAYER[np.ix_(np.arange(80) % 8, (np.arange(88)-(f & 7)) % 8)])
        by = (b.reshape(80, 11, 8)*(1 << np.arange(7, -1, -1))).sum(2).T                 # a column after another
        fr.append(np.concatenate([np.concatenate([np.zeros(8, int), c]) for c in by]+[np.zeros(8, int)]))
        if f == 0: Image.fromarray((b*255).astype('uint8')).resize((352, 320), 0).save('build/ball.png')
    o.c('ball_frames', fr); o.close()
    o = Out('floor')
    # The floor from line 152: squares that go away; a line's two colours change places as it runs.
    pat = np.zeros((40, 256), bool); depth = []
    for i in range(40):
        z = 260/(i+5.5); x = (np.arange(256)+.5-128)*z/17.; pat[i] = np.floor(x/8) % 2 == 0; depth.append(int(round(z*5.2)) & 255)
    by = (pat.reshape(40, 32, 8)*(1 << np.arange(7, -1, -1))).sum(2)
    o.c('floor_pat', cells(by)); o.c('floor_z', depth); o.close()

ABC = {'B': ['###.', '#..#', '###.', '#..#', '###.'], 'A': ['.##.', '#..#', '####', '#..#', '#..#'], 'N': ['#..#', '##.#', '#.##', '#..#', '#..#'], 'I': ['#', '#', '#', '#', '#']}
LINES = ['SIX SCENES, ONE SONG', 'AND ONE AXOLOTL', 'CODE, PICTURES AND MUSIC', 'MADE WITH CLAUDE', 'PLAY FREE AT', 'BANANAI.GAMES', 'A 1982 CONSOLE', 'STILL HAS A FEW TRICKS']
def finale():
    o = Out('bank6'); words(o, 'fin', LINES, spare2)
    for c, L in ABC.items(): o.c('letter_'+c, segments([r.replace('.', ' ') for r in L], lambda n: spare2(n if n < 0 else n*2 % 15)))
    b = [quant(bubble(p*16/15), [1, 11, 15]) for p in range(15)]; o.c('fin_pat', [x[0] for x in b]); o.c('fin_col', [x[1] for x in b])
    p, c = live.level_tiles([1, 4, 5, 13, 9, 11]); o.c('plasma_pat', p); o.c('plasma_col', c)
    o.c('plasma_tri', [min(14, abs(((i+128) % 256)-128)*15//128) for i in range(256)]); o.close()

if __name__ == '__main__':
    common(); tunnel(); ball(); live.sea(words, spare2); live.solids(); city.city()
    for f in ('finale',):
        if f in globals(): globals()[f]()
    header()
