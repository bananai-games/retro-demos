"""python gen/assets.py: build/assets.bin and build/assets.h: all that the cartridge carries."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, '.')
from figures import *; from world import *; import scene, song; from build import WHERE
out, H = bytearray(), ['/* made by gen/assets.py */']
def put(b, name=None, step=8):
    while len(out) % step: out.append(0)
    at = len(out); out.extend(b)
    if name: H.append(f'#define {name} 0x{at:X}UL')
    return at
def backdrop(w=256, h=300):
    """The open sea behind: light from above, falling in shafts."""
    q = np.random.default_rng(3); y, x = np.mgrid[0:h, 0:w]; v = y/h; a = np.zeros((h, w, 3))
    up, mid, low = np.array([120, 235, 235.]), np.array(FOG)*[1.2, 1.15, 1.05], np.array([8, 26, 84.])
    k = np.clip(v/.46, 0, 1)[..., None]**.7; a = up*(1-k)+mid*k; k = np.clip((v-.5)/.5, 0, 1)[..., None]; a = a*(1-k)+low*k; s = np.zeros((h, w))
    for _ in range(9):
        c, wd, sl, g = q.uniform(0, w), q.uniform(5, 17), .28, q.uniform(.25, .7); dx = (x-c+sl*y+w/2) % w-w/2; s += g*np.exp(-(dx/(wd*(1+v*1.6)))**2)
    a += (s*np.clip(1-v/.85, 0, 1)**1.3)[..., None]*np.array([90, 130, 110]); b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]); a += ((b[y % 4, x % 4]-7.5)/16*7)[..., None]; return np.clip(a, 1, 255)
def bubble(n=32):
    y, x = (np.mgrid[0:n, 0:n]+.5)/n*2-1; r = np.hypot(x, y); a = np.zeros((n, n, 3)); rim = np.clip(1-np.abs(r-.84)/.14, 0, 1); a += rim[..., None]*np.array([150, 230, 255])*(.55-.4*y)[..., None]; g = np.hypot(x+.36, y+.4) < .2; a[g] = 255
    c = cry(np.clip(a, 0, 255)); c[(r > 1) | ((c & 255) < 40)] = 0; return c
def halo(n=32): y, x = (np.mgrid[0:n, 0:n]+.5)/n*2-1; r = np.clip(1-np.hypot(x, y), 0, 1); return (r**1.7*105).astype(int)      # light alone, added to what is there
be = lambda a: np.asarray(a).astype('>u2').tobytes()
S = {}; I = []
for n, m in (('AXO', 'o-pink'), ('ARM', 'o-pink-arm'), ('GILL', 'o-pink-gill'), ('LEG', 'o-pink-leg'), ('TAIL', 'o-pink-tail')): S[n] = load(m, 0, n != 'AXO')
S['ARM_L'], S['GILL_L'] = turned(S['ARM']), turned(S['GILL']); S['BOSS'] = load('o-boss', 1); S['BOSS'].v = [(x*2.6, y*2.6, z*2.6) for x, y, z in S['BOSS'].v]
NEON = dict(A=(255, 70, 190), X=(255, 130, 60), O=(255, 220, 60), N=(60, 230, 255), E=(120, 255, 110))
for n, c in NEON.items():
    s = letter(n); s.f = [(a, b, d, paint(c, True)) for a, b, d, _ in s.f]; S['LETTER_'+n] = s
for k, (a, b) in enumerate((((255, 170, 40), (255, 250, 220)), ((250, 230, 70), (70, 120, 255)), ((90, 230, 255), (255, 110, 170)))):
    for p in (0, 1): S[f'SHOAL_{k*2+p}'] = shoal((-1, 1)[p], a, b, 5, 11+k)
    S[f'FAR_SHOAL_{k}'] = shoal(0, a, b, 5, 11+k, True)
C = canyon(False)
for k, (s, o) in enumerate(C): S[f'CANYON_{k}'] = s
for k, (s, o) in enumerate(canyon(True)): S[f'FAR_CANYON_{k}'] = s
# Solids first: they are copied into memory, where the graphics processor reads them.
T = bytearray(); base = WHERE['MODELS']
for k, (n, s) in enumerate(S.items()):
    v, f, lit, r = s.pack(); assert len(s.v) < 4096; a = base+put(v); b = base+put(f); T += struct.pack('>IHHIHH', a, len(s.v), len(s.f), b, lit, r)
    if not n[-1].isdigit() or n.endswith('_0'): H.append(f'#define {n} {k}')
put(T, 'MESHES'); put(b''.join(struct.pack('>4h', *map(int, o), 0) for _, o in C), 'CHUNKS'); H.append(f'#define CHUNKS_N {len(C)}')
put(be(picture_ := cry(SKIN, WHOLE/255)), 'SKINS', 16); put(be(cry(backdrop())), 'BACKDROP', 16); put(be(bubble()), 'BUBBLE', 16); put(be(halo()), 'HALO', 16)
put(struct.pack('>1024h', *[round(16384*np.sin(k*2*np.pi/1024)) for k in range(1024)]), 'SINES'); h = hues(); put(h+bytes(-len(h) % 4), 'TINTS'); H.append(f'#define TINTS_N {len(h)}')
o, W = scene.rows(); put(o, 'TRACK'); H.append(f'#define STEPS {len(o)//40}\n#define FINISH {scene.LAST}\n#define BOSS_AT {round(way(scene.BOSS_Z)[0]+scene.BOSS_X)}, {round(way(scene.BOSS_Z)[1])}-10, {scene.BOSS_Z}')
snd, at = song.sounds(); q = put(snd, 'SOUND', 16); tune, heard, _ = song.play(0, at); put(b''.join(struct.pack('>4I', base+q+a, base+q+b, c, 0) for a, b, c, _ in at.values()), 'VOICES'); put(tune, 'TUNE'); H.append(f'#define TUNE_LONG {len(tune)-8}')
put(b'', 'COPIED'); assert base+len(out) < WHERE['ECHO']
open('build/assets.bin', 'wb').write(out); open('build/assets.h', 'w').write('\n'.join(H)+'\n'); print(len(S), 'solids,', len(MATTER), 'paints,', len(out)//1024, 'KB, memory up to', hex(base+len(out)))
