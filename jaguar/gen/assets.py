"""python gen/assets.py: build/assets.bin (what is copied into memory), build/more.bin (what is read
where it is, in the cartridge) and build/assets.h, which says where each thing is."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, '.')
from figures import *; import world, places, scenes, song, font; from world import shoal; from build import WHERE
out, more, H = bytearray(), bytearray(), ['/* made by gen/assets.py */']
def put(b, name=None, step=8, to=out):
    while len(to) % step: to.append(0)
    at = len(to); to.extend(b)
    if name: H.append(f'#define {name} 0x{at:X}UL')
    return at
def backdrop(up, mid, low, ray, w=256, h=200, seed=3, rays=9, stars=0):
    """The open sea behind: light from above, falling in shafts."""
    q = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w]; v = y/h*.9; a = np.zeros((h, w, 3)); up, mid, low = (np.array(c, float) for c in (up, mid, low))
    k = np.clip(v/.46, 0, 1)[..., None]**.7; a = up*(1-k)+mid*k; k = np.clip((v-.5)/.5, 0, 1)[..., None]; a = a*(1-k)+low*k; s = np.zeros((h, w))
    for _ in range(rays):
        c, wd, sl, g = q.uniform(0, w), q.uniform(5, 17), .28, q.uniform(.25, .7); dx = (x-c+sl*y+w/2) % w-w/2; s += g*np.exp(-(dx/(wd*(1+v*1.6)))**2)
    a += (s*np.clip(1-v/.85, 0, 1)**1.3)[..., None]*np.array(ray); b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]); a += ((b[y % 4, x % 4]-7.5)/16*7)[..., None]
    for _ in range(stars): a[q.integers(0, h), q.integers(0, w)] = q.uniform(120, 255)
    return np.clip(a, 1, 255)
def bubble(n=32):
    y, x = (np.mgrid[0:n, 0:n]+.5)/n*2-1; r = np.hypot(x, y); a = np.zeros((n, n, 3)); rim = np.clip(1-np.abs(r-.84)/.14, 0, 1); a += rim[..., None]*np.array([150, 230, 255])*(.55-.4*y)[..., None]; g = np.hypot(x+.36, y+.4) < .2; a[g] = 255
    c = cry(np.clip(a, 0, 255)); c[(r > 1) | ((c & 255) < 40)] = 0; return c
def halo(n=32): y, x = (np.mgrid[0:n, 0:n]+.5)/n*2-1; r = np.clip(1-np.hypot(x, y), 0, 1); return (r**1.7*105).astype(int)      # light alone, added to what is there
be = lambda a: np.asarray(a).astype('>u2').tobytes()
def spark(c, n=32):
    y, x = (np.mgrid[0:n, 0:n]+.5)/n*2-1; r = np.hypot(x, y); f = np.clip(1-r, 0, 1)**1.2+.8*np.clip(1-(np.abs(x*y)*26+r), 0, 1); a = np.clip(np.array(c)*f[..., None]*1.3+255*np.clip(.3-r, 0, 1)[..., None]*2, 0, 255); o = cry(a); o[(f < .16)] = 0; return o
S = {}
for w in CAST[:4]:
    L = lambda n, plain=True, k='o': load(f'{k}-pink'+n, w, plain); S['AXO_'+w] = L('', False); arm, gill = L('-arm'), L('-gill')
    G = [(x, y, z, a, k) for y, z, a, k, x in ((42, 7, 148, .891, 45), (27, 7, 51, 1, 40), (8, 7, -46, .823, 49))]; gills = lambda g: [(g, rot(0, 0, -a)*k, np.array([x, -y, z])) for x, y, z, a, k in G]+[(turned(g), rot(0, 0, a)*k, np.array([-x, -y, z])) for x, y, z, a, k in G]
    S.update({'ARM_'+w: arm, 'ARM_L_'+w: turned(arm), 'GILL_'+w: gill, 'GILL_L_'+w: turned(gill), 'LEG_'+w: L('-leg'), 'TAIL_'+w: L('-tail')}); S['WHOLE_'+w] = joined([(S['AXO_'+w], np.eye(3), np.zeros(3))]+gills(gill)); P = [L('', False, 'lite')]+[L(n, True, 'lite') for n in ('-gill', '-arm', '-leg', '-tail')]
    for k in range(4): e = 110*np.sin(k*np.pi/2); S[f'SWIM_{w}_{k}'] = joined([(P[0], np.eye(3), np.zeros(3))]+gills(P[1])+[(P[2], rot(0, 30+e/2, 40-e), np.array([24, 21, -13])), (turned(P[2]), rot(0, -30-e/2, -40+e), np.array([-24, 21, -13])), (P[3], rot(60+e*.5), np.array([17, 38, 0])), (P[3], rot(60-e*.5), np.array([-17, 38, 0])), (P[4], rot(0, 60*np.cos(k*np.pi/2)), np.array([0, 34, 13]))])
for k in range(3):
    S[f'BOSS_{k}'] = load('o-boss', 'boss', pose=k/2, size=2.6); S[f'KRAKEN_{k}'] = load('o-kraken', 'kraken', pose=k/2, size=4); S[f'KINGCRAB_{k}'] = load('o-kingcrab', 'kingcrab', pose=k/2, size=2.6); S[f'KINGCRAB_LITE_{k}'] = load('lite-kingcrab', 'kingcrab', pose=k/2, size=2.6); S[f'BOSS_LITE_{k}'] = load('lite-boss', 'boss', pose=k/2, size=2.6)
    for w in CAST[5:11]: S[f'{w.upper()}_{k}'] = load('o-'+w, w, pose=k/2, size=1.25); S[f'{w.upper()}_LITE_{k}'] = load('lite-'+w, w, False, k/2, 1.25)
for k in range(13):         # an arm of the kraken, bent more and more towards its tip
    s = load('o-arm', 'arm', True, 0, 2.6); c = (k-6)/6*.9; V = np.array(s.v); h = np.clip(-V[:, 1]/700, 0, 1); a = c*h+.5*h*h; dx = V[:, 0]; s.v = [(x+np.sin(q)*g*350, -np.cos(q*.7)*g*700 if g > 0 else y, z) for x, y, z, q, g in zip(V[:, 0], V[:, 1], V[:, 2], a, h)]; s.uv = [(0, 0)]*len(s.v); S[f'ARM_SEA_{k}'] = s.shine()
for n, c in dict(A=(255, 70, 190), X=(255, 130, 60), O=(255, 220, 60), N=(60, 230, 255), E=(120, 255, 110)).items(): s = letter(n); s.f = [(a, b, d, paint(c, True)) for a, b, d, _ in s.f]; S['LETTER_'+n] = s
for k, (a, b) in enumerate((((255, 170, 40), (255, 250, 220)), ((250, 230, 70), (70, 120, 255)), ((90, 230, 255), (255, 110, 170)))):
    for p in (0, 1): S[f'SHOAL_{k*2+p}'] = shoal((-1, 1)[p], a, b, 5, 11+k)
    S[f'FAR_SHOAL_{k}'] = shoal(0, a, b, 5, 11+k, True)
for k in range(4):
    S[f'CRYSTAL_{k}'] = places.crystal(k, k, 0)
    if k: S.update({f'CRYSTAL_{k}_{j}': places.crystal(k-1, k, j/12) for j in range(13)})
for k, c in enumerate(((255, 80, 120), (255, 200, 60), (90, 240, 255), (120, 255, 140), (190, 120, 255))): S[f'GEM_{k}'] = places.gem(c)
def scenery(n, near, far=None):
    o = []
    for k, (s, at) in enumerate(near): S[f'{n}_{k}'] = s; S[f'{n}_{k}_FAR'] = far[k][0] if far else s; o.append((f'{n}_{k}', f'{n}_{k}_FAR', at))
    return o
SETS = [scenery('CANYON', world.canyon(False), world.canyon(True)), scenery('TUNNEL', *places.tunnel())]; N, F = places.city(); SETS.append(scenery('CITY', N+[(places.shrine(), np.array([0, 250, 17*480]))], F+[(places.shrine(), 0)])); SETS += [scenery('SPIRE', places.spires()), scenery('STAGE', places.stage())]
# Solids first: they are copied into memory, where the graphics processor reads them.
T = bytearray(); base = WHERE['MODELS']; NUMBER = {}; had = {}
def once(b):
    if b not in had: had[b] = base+put(b)
    return had[b]
for k, (n, s) in enumerate(S.items()):
    v, f, lit, r = s.pack(); assert len(s.v) < 4096, n; T += struct.pack('>IHHIHHI', once(v), len(s.v), len(s.f), once(f), lit, r, s.skin*32768); NUMBER[n] = k
put(T, 'MESHES'); L = bytearray(); A = []
for q in SETS: A.append(4*len(SETS)+len(L)); L += struct.pack('>h', len(q))+b''.join(struct.pack('>5h', NUMBER[a], NUMBER[b], *map(int, at)) for a, b, at in q)
put(struct.pack(f'>{len(A)}I', *A)+L, 'SETS'); put(b''.join(be(cry(SKINS[n], WHOLE/255)) for n in CAST[:-1]), 'SKINS', 16)      # the arm's is one colour
P = [('bubble', 0, be(bubble())), ('halo', 2, be(halo()))]+[(f'SPARK_{k}', 0, be(spark(c))) for k, c in enumerate(((255, 90, 160), (255, 210, 80), (90, 230, 255), (140, 255, 130)))]+[(w, 1, font.word(w)) for w in scenes.WORDS]
put(b''.join(struct.pack('>IHH', put(b, None, 16), k, 0) for _, k, b in P), 'SPRITES'); SPRITE = {n: k for k, (n, _, _) in enumerate(P)}
put(struct.pack('>1024h', *[round(16384*np.sin(k*2*np.pi/1024)) for k in range(1024)]), 'SINES')
snd, at = song.sounds(); q = put(snd, 'SOUND', 16); tune, heard, _ = song.play(0, at); put(b''.join(struct.pack('>4I', base+q+a, base+q+b, c, 0) for a, b, c, _ in at.values()), 'VOICES')
put(b'', 'COPIED'); assert base+len(out) < WHERE['BACKDROP'], hex(base+len(out))
h = hues(); put(h+bytes(-len(h) % 4), 'TINTS', to=more); H.append(f'#define TINTS_N {len(h)}'); assert len(h) < WHERE['NODES'] and WHERE['HUES']+len(h) < 0x5800; put(tune, 'TUNE', to=more); H.append(f'#define TUNE_LONG {len(tune)-8}')
put(b''.join(be(cry(backdrop(*a, **k))) for a, k in ((((120, 235, 235), np.array(FOG)*[1.2, 1.15, 1.05], (8, 26, 84), (90, 130, 110)), {}), (((150, 240, 225), (50, 150, 185), (20, 80, 140), (70, 100, 90)), dict(seed=5, rays=11)), (((120, 40, 160), (40, 20, 110), (170, 50, 130), (90, 60, 160)), dict(seed=8, rays=14, stars=260)), (((16, 14, 60), (30, 60, 140), (60, 130, 170), (20, 110, 90)), dict(seed=9, rays=7, stars=170)))), 'BACKDROPS', to=more)
s = scenes.rows(NUMBER, SPRITE); R = s.pack(); at = [put(r, None, 2, more) for r in R]; put(struct.pack(f'>{len(at)}I', *at), 'ROWS', to=more); H.append(f'#define ROWS_N {len(R)}\n#define FINISH {scenes.END}')
open('build/assets.bin', 'wb').write(out); open('build/more.bin', 'wb').write(more); open('build/assets.h', 'w').write('\n'.join(H)+'\n'); print(len(S), 'solids,', len(MATTER), 'paints,', len(out)//1024, 'KB, memory up to', hex(base+len(out)), 'and', len(more)//1024, 'KB;', max(len(i) for _, i in s.rows), 'figures at most')
