"""The console's colours and its rule: two of them every eight pixels."""
import numpy as np
from PIL import Image, ImageDraw
PAL = np.array([(0,0,0),(0,0,0),(33,200,66),(94,220,120),(84,85,237),(125,118,252),(212,82,77),(66,235,245),
 (252,85,84),(255,121,120),(212,193,84),(230,206,128),(33,176,59),(201,91,186),(204,204,204),(255,255,255)], float)
BAYER = np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],
 [3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]])/64+1/128
def quant(img, choose, sharp=1.7):
    """Rows of 8 pixels in the two colours that serve them best -> pattern, colour, picture."""
    h, w, _ = img.shape; t = img.reshape(-1, 8, 3).astype(float); n = len(t)
    best = np.full(n, 1e18); bi = np.zeros(n, int); bj = np.zeros(n, int); bk = np.zeros((n, 8)); ch = list(choose)
    for a in range(len(ch)):
        for b in range(a, len(ch)):
            p, d = PAL[ch[a]], PAL[ch[b]]-PAL[ch[a]]; q = (d@d) or 1
            k = np.clip(((t-p)@d/q-.5)*sharp+.5, 0, 1)
            e = ((t-(p+k[..., None]*d))**2).sum((1, 2))+.06*q*(k*(1-k)).sum(1)
            m = e < best; best[m] = e[m]; bi[m] = ch[a]; bj[m] = ch[b]; bk[m] = k[m]
    y = np.arange(n)//(w//8); on = bk > BAYER[y % 8]
    pat = (on*(1 << np.arange(7, -1, -1))).sum(1); out = np.where(on[..., None], PAL[bj][:, None], PAL[bi][:, None])
    return pat.reshape(h, w//8), (bj << 4 | bi).reshape(h, w//8), out.reshape(h, w, 3)
def cells(a):
    """Rows by byte columns -> 8 bytes a cell, cell after cell."""
    h, w = a.shape; return a.reshape(h//8, 8, w).transpose(0, 2, 1).reshape(-1, 8)
class Out:
    def __init__(s, name): s.name = name; s.t = f'/* Made by gen/: do not edit. */\n'; s.n = 0
    def c(s, name, v, kind='unsigned char'):
        v = [int(i) for i in np.asarray(v).ravel()]; s.n += len(v)*(2 if 'int' in kind else 1)
        s.t += f'const {kind} {name}[{len(v)}] = {{{",".join(map(str, v))}}};\n'; EXT.append(f'extern const {kind} {name}[{len(v)}];')
    def close(s): open(f'src/{s.name}.c', 'w', newline='\n').write(s.t); print(s.name, s.n)
EXT = []
def define(k, v): EXT.append(f'#define {k} {v}')
def header(): open('src/data.h', 'w', newline='\n').write('\n'.join(EXT)+'\n')
FONT = {'0':'0E11131519110E','1':'040C040404040E','2':'0E11010204081F','3':'1F02040201110E','4':'02060A121F0202','5':'1F101E0101110E','6':'0608101E11110E','7':'1F010204080808','8':'0E11110E11110E','9':'0E11110F01020C',
 'A':'0E11111F111111','B':'1E11111E11111E','C':'0E11101010110E','D':'1C12111111121C','E':'1F10101E10101F','F':'1F10101E101010','G':'0E11101711110F','H':'1111111F111111',
 'I':'0E04040404040E','J':'0702020202120C','K':'11121418141211','L':'1010101010101F','M':'111B1515111111','N':'11111915131111','O':'0E11111111110E','P':'1E11111E101010','Q':'0E11111115120D','R':'1E11111E141211',
 'S':'0F10100E01011E','T':'1F040404040404','U':'1111111111110E','V':'11111111110A04','W':'1111111515150A','X':'11110A040A1111','Y':'11110A04040404','Z':'1F01020408101F','.':'00000000000C0C','-':'0000001F000000',',':'0000000C0C0408',' ':'00000000000000',"'":'0C040800000000',':':'000C0C000C0C00'}
def glyph(ch): return [int(FONT[ch][i:i+2], 16) << 2 for i in range(0, 14, 2)]+[0]
def spare(n): return (n % 16) << 4 | 14+n//16

AXO_W, AXO_H, PAD = 6, 5, 4
def axolotl(pose):
    """The axolotl by hand, 48x38, four rows of room above and below; by columns."""
    S = 4; o = Image.new('L', (AXO_W*8*S, (AXO_H*8+PAD*2)*S), 0); d = ImageDraw.Draw(o)
    def e(x, y, rx, ry, v): d.ellipse([(x-rx)*S, (y-ry+PAD)*S, (x+rx)*S, (y+ry+PAD)*S], fill=v)
    up = -1.5 if pose else 1
    for side in (-1, 1):
        for i, (gx, gy) in enumerate(((13, 5), (18, 12), (17, 19))):
            g = gy+up*(1.4-i*.5)
            for k in range(5):
                f = k/4; e(24+side*(9+(gx-9+3)*f), 15+(g-15)*f, 2.2+f*1.1, 2.2+f*1.1, 1)
    e(24+(4 if pose else -4), 37, 5, 2.2, 2); e(24, 30.5, 8, 7.5, 2); e(24, 14.5, 14.5, 12, 2); e(24, 31.5, 4.2, 5, 3)
    for side in (-1, 1):
        e(24+side*9, 28+(up if side < 0 else -up), 3, 2.2, 2); e(24+side*5, 37, 3.4, 2, 2); e(24+side*7, 13.5, 4.1, 5, 3)
        e(24+side*6.3, 14.2, 2.4, 3.1, 4); e(24+side*7+.2, 12.6, .9, 1, 3); e(24+side*11, 20.5, 2, 1.2, 1)
    d.arc([21*S, (17+PAD)*S, 27*S, (22.5+PAD)*S], 10, 170, fill=1, width=5)
    m = np.asarray(o); h, w = m.shape[0]//4, m.shape[1]//4; v = m.reshape(h, 4, w, 4).transpose(0, 2, 1, 3).reshape(h, w, 16)
    img = np.array([[np.bincount(c, minlength=5).argmax() for c in r] for r in v])
    pat, c, out = quant(PAL[np.array([1, 8, 9, 15, 1])[img]], [1, 8, 9, 15], 50); return pat.T, c.T, out

MINI = '''................
r.r..........r.r
rrr.pppppppp.rrr
.rrpppppppppprr.
r.pppppppppppp.r
rrppwwppppwwpprr
rrppwkppppwkpprr
..ppwkppppwkpp..
r.pppppppppppp.r
...ppprrrrppp...
....pppppppp....
....ppwwwwpp....
..ppppwwwwpppp..
....ppwwwwpp....
....pppppppp....
....pp....pp....'''.split('\n')
FISH = '''................
................
......wwww......
r...wwwwwwww....
rr.wwwwwwwwww...
rrrwwwwwwwkwww..
rrrwwwwwwwwwwww.
rrrwwwwwwwwwww..
rr.wwwwwwwwww...
r...wwwwwwww....
......wwww......
................
................
................
................
................'''.split('\n')
CAR = '''................
................
................
................
................
....wwwwww......
...ww..ww.w.....
..wwwwwwwwwwww..
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
.www.wwwww.wwww.
................
................
................
................
................'''.split('\n')
def art(s, ch): return np.array([[c in ch for c in r] for r in s])
def sprite(b): return [sum(int(v) << (7-i) for i, v in enumerate(b[y, x:x+8])) for x in (0, 8) for y in range(16)]
def sheet():
    y, x = np.mgrid[0:64, 0:64]-31.5; r = np.hypot(x, y); a = np.arctan2(y, x)
    on = (r < 31.8) & (r > 29.6); on |= (r < 27.5) & (r > 25) & (a > -2.7) & (a < -1.95); on |= (r < 27.5) & (r > 25.5) & (a > .5) & (a < .9)
    s = [on[y*16:y*16+16, x*16:x*16+16] for y in range(4) for x in range(4)]                       # 0-15 the big bubble
    y, x = np.mgrid[0:16, 0:16]-7.5; r = np.hypot(x, y); a = np.arctan2(y, x)
    for d in (6, 10, 15): s.append(((r < d/2) & (r > d/2-1.4)) | ((r < d/2-2) & (r > d/2-3.6) & (a > -2.6) & (a < -1.7)))  # 16-18 bubbles
    s.append(r < 2.3)                                                                            # 19 a drop
    s += [art(MINI, 'r'), art(MINI, 'p'), art(MINI, 'w')]                                          # 20-22 the small axolotl
    s += [art(FISH, 'w'), art(FISH, 'r'), art(FISH, 'w')[:, ::-1], art(FISH, 'r')[:, ::-1]]         # 23-26 a fish, both ways
    z = np.zeros((16, 16), bool)
    t = z.copy(); t[7:9, 7:9] = 1; s.append(t)                                                    # 27 a star
    t = z.copy(); [t.__setitem__((i, 10-i//3), 1) for i in range(12)]; s.append(t)                 # 28 rain
    s += [art(CAR, 'w'), art(CAR, 'w')[:, ::-1]]                                                   # 29-30 a car
    t = z.copy(); t[0, 2:14] = 1; s.append(t)                                                     # 31 a glint on water
    y, x = np.mgrid[0:16, 0:64]; e = ((x-31.5)/31)**2+((y-6)/6)**2 < 1; e &= (x+y) % 2 == 0
    s += [e[:, i*16:i*16+16] for i in range(4)]                                                   # 32-35 a shadow
    s.append((r < 7.6) & ~((r < 4.8) & (r > 3.2) & (a > -2.6) & (a < -1.6)))                          # 36 a ball of light
    s.append((r < 5.6) & ~((r < 3.6) & (r > 2.2) & (a > -2.6) & (a < -1.6)))                          # 37 further away
    s.append(r < 3.7)                                                                            # 38 and further
    return [sprite(i) for i in s]
