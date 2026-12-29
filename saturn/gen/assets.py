"""python gen/assets.py: everything the cartridge holds, from assets/ and gen/, to build/assets.bin and assets.h."""
import sys; sys.path.insert(0, 'gen')
import places, scenes, font, song, struct, os
sys.path.insert(1, '.'); from build import m68k; from kit import *; from figures import *
os.makedirs('build', exist_ok=True); be = lambda a, t='>u2': np.asarray(a).astype(t).tobytes()
S = {}
for k in range(3): S[f'ARCH_{k}'] = places.arch(270+40*k, 330+60*k, 52+8*k, 20+k); S[f'STACK_{k}'] = places.stack((210, 330, 120)[k], (90, 74, 110)[k], 40+k)
for w in ('pink',):
    for n, f in (('BODY', ''), ('ARM', '-arm'), ('LEG', '-leg'), ('GILL', '-gill'), ('TAIL', '-tail')): S[f'{n}_{w}'] = load(f'o-{w}{f}', w)
    for n in ('ARM', 'GILL'): S[f'{n}_L_{w}'] = turned(S[f'{n}_{w}'])
def big(s, k): s.v = [tuple(np.array(v)*k) for v in s.v]; return s
for k in range(3): S[f'BOSS_{k}'] = big(load('o-boss', 'boss', pose=k/2), 3.3)
for i, (c, m) in enumerate(zip('AXONEON', [(255, 70, 160), (255, 130, 60), (255, 215, 70), (60, 215, 235), (90, 235, 130), (255, 200, 60), (90, 160, 255)])): S[f'LETTER_{i}'] = letter(c, paint(m, .25))
# ---- the solids
solids = bytearray(); table = []
for n, s in S.items(): table.append(len(S)*4+len(solids)); solids += s.pack(); solids += b'\0'*(-len(solids) % 4)
solids = struct.pack(f'>{len(S)}I', *table)+solids
# ---- the sprites: sixteen colours each, a row of colours and how they show: 0 before all, 1 behind the sea, 2 as light over it, 3 on top
def disc(n, f): y, x = np.mgrid[:n, :n]; return np.clip(np.round(f(np.hypot(x-n/2+.5, y-n/2+.5)/(n/2))*15), 0, 15).astype(int)
nib = lambda a: (a[:, ::2] << 4 | a[:, 1::2]).astype('u1').tobytes(); D = np.random.default_rng(1).uniform(-.5, .5, (96, 96))
def halo(n=64): y, x = np.mgrid[:n, :n]; r = np.hypot(x-n/2+.5, y-n/2+.5)/(n/2); return np.clip(np.floor(np.clip(1-r, 0, 1)**1.7*14+D[:n, :n]+.5), 0, 15).astype(int)
def foam(w=64, h=16): y, x = np.mgrid[:h, :w]; r = np.hypot((x-w/2+.5)/(w/2), (y-h/2+.5)/(h/2)); n = places.ripples(64, 64, 4, 1.0)[:h, :w]; return np.clip(np.round((1-np.abs(r-.62)/.36+n*1.4)*11), 0, 15).astype(int)
def dash(w=16, h=4): y, x = np.mgrid[:h, :w]; return np.clip(np.round((1-np.hypot((x-w/2+.5)/(w/2), (y-h/2+.5)/(h/2)))*22), 0, 15).astype(int)
P = [('dash', dash(), 2, 2), ('sun', disc(64, lambda r: np.where(r < .98, 1-.55*r**3, 0)), 1, 1), ('halo', halo(), 0, 1), ('drop', disc(16, lambda r: np.clip(1.25-r*1.2, 0, 1)*(r < .95)), 5, 0), ('foam', foam(), 4, 2)]+[(w, font.word(w), 3, 3) for w in scenes.WORDS]
tiles = bytearray(TILES.data); IN = 0x1F000; sprites = bytearray()
for n, a, row, how in P:
    while len(tiles) % 32: tiles.append(0)
    w, h = (256, 28) if isinstance(a, bytes) else a.shape[::-1]; sprites += struct.pack('>4H', (IN+len(tiles)) >> 3, w//8 << 8 | h, 0x80, how << 12 | (how == 2) << 11 | row << 4); tiles += a if isinstance(a, bytes) else nib(a)
skins = b''.join(struct.pack('>HH', (IN+at) >> 3, w//8 << 8 | h) for at, w, h in TILES.list)
# ---- the colours: the sky, the sea (which src/main.c turns), the haze upon it, the sprites
C = np.zeros((1024, 3)); sky, pal = places.sky(); C[1:1+len(pal)] = pal; C[0] = pal[0]; far = np.arange(128)/127; C[512:640] = np.array([190, 96, 26])*(far[:, None]**1.1)
k = np.arange(16)[:, None]/15
for row, a, b, p in ((0, (0, 0, 0), (150, 92, 44), 1.1), (1, (40, 62, 50), (60, 112, 104), 1), (2, (0, 0, 0), (255, 206, 130), 1), (4, (0, 0, 0), (190, 190, 200), 1), (5, (150, 170, 210), (255, 255, 255), 1), (8, (30, 8, 22), (150, 62, 84), 1), (9, (22, 10, 20), (96, 56, 48), 1), (10, (14, 6, 20), (76, 44, 50), 1), (11, (10, 14, 14), (50, 66, 40), 1)): C[768+row*16:784+row*16] = np.array(a)*(1-k**p)+np.array(b)*k**p
C[768+48+1] = (18, 14, 44); C[768+48+2:768+56] = np.linspace((70, 50, 90), (255, 246, 226), 6)
col = lambda c: be([int(b) << 16 | int(g) << 8 | int(r) for r, g, b in np.clip(np.round(c), 0, 255)], '>u4')
wave = be(np.round(16384*np.sin(np.arange(1024)*np.pi/512)), '>i2')
# ---- the director's rows
names = {n: i for i, n in enumerate(S)}; act = scenes.rows(names, {n: i for i, (n, *_) in enumerate(P)}); rows = act.pack(); at = np.cumsum([len(rows)*4]+[len(r) for r in rows])[:-1]; rows = be(at, '>u4')+b''.join(rows)
data, H = bytearray(), {}
for n, b in (('WAVE', wave), ('RAMP', col(places.ramp())), ('PAINTS', paints()), ('SOLIDS', solids), ('TILES', skins), ('SPRITES', bytes(sprites))):
    data += b'\0'*(-len(data) % 16); H['AT_'+n] = len(data); data += b
out = bytearray()
for n, b in (('DATA', bytes(data)), ('ROWS', rows), ('VDP1', bytes(tiles)), ('SEA', be(places.sea(), 'u1')), ('SKY', be(sky, 'u1')), ('CRAM', col(C)), ('SOUND', song.build(m68k())[0])):
    out += b'\0'*(-len(out) % 16); H['CART_'+n] = 0x10000+len(out); H['SIZE_'+n] = len(b); out += b
H.update(CART_FIRST=0xfff0, ROWS=len(act.rows), TILES_IN=IN, SPRITE_DASH=0)
assert len(data) < 0xc0000 and len(rows) <= 1 << 20 and IN+len(tiles) < 1 << 19, (len(data), len(tiles)); open('build/assets.bin', 'wb').write(out); open('build/assets.h', 'w').write(''.join(f'#define {k} {v}\n' for k, v in H.items()))
print(len(S), 'solids', {n: (len(s.v), struct.unpack('>H', s.pack()[2:4])[0]) for n, s in S.items()}); print(len(MATTER), 'paints,', len(TILES.list), 'tiles,', len(tiles)//1024, 'KB of pictures,', len(data)//1024, 'KB of data (rows', len(rows)//1024, '),', 'at most', max(len(i) for _, i in act.rows), 'items')
