"""python gen/assets.py: the disc, build/disc.iso, from assets/ and gen/: the sound's memory, then the six scenes, each whole; and build/assets.h."""
import sys, os; sys.path.insert(0, 'gen'); sys.path.insert(1, '.')
import places, scenes, font, struct; from build import m68k; from kit import *; from figures import *
from concurrent.futures import ProcessPoolExecutor
IN = 0x1F000; be = lambda a, t='>u2': np.asarray(a).astype(t).tobytes(); col = lambda c: be([int(b) << 16 | int(g) << 8 | int(r) for r, g, b in np.clip(np.round(c), 0, 255)], '>u4')
LIGHTS = [((.50, .44, .74), (.78, .56, .30), (246, 150, 118)), ((.46, .66, .86), (.62, .66, .46), (40, 128, 196)), ((.52, .68, .82), (.62, .56, .40), (92, 180, 212)), ((.40, .44, .64), (.52, .54, .62), (52, 58, 94)), ((.58, .48, .78), (.68, .56, .40), (240, 170, 200)), ((.46, .46, .78), (.78, .62, .42), (52, 60, 128))]
HAZE = [(190, 96, 26), (30, 60, 40), (20, 60, 50), (40, 34, 40), (90, 60, 40), (52, 40, 56)]; GEMS = ((255, 80, 120), (255, 200, 60), (90, 240, 255), (120, 255, 140), (190, 120, 255))
def stacks(S):
    for k in range(3): S[f'STACK_{k}'] = places.stack((210, 330, 120)[k], (90, 74, 110)[k], 40+k)
def shoals(S):
    for k, (a, b) in enumerate((((255, 170, 60), (255, 240, 210)), ((250, 225, 80), (80, 130, 240)), ((110, 225, 240), (240, 120, 170)))):
        for p in (0, 1): S[f'SHOAL_{k}_{p}'] = places.shoal(a, b, 11+k, p*2-1)
def corals(S):
    for k, c in enumerate((((255, 120, 120), (255, 170, 110)), ((200, 120, 230), (240, 140, 200)), ((250, 200, 90), (255, 140, 90)))): S[f'CORAL_{k}'] = places.coral(k, c)
def letters(S):
    for i, (c, m) in enumerate(zip('AXONEON', [(255, 70, 160), (255, 130, 60), (255, 215, 70), (60, 215, 235), (90, 235, 130), (255, 200, 60), (90, 160, 255)])): S[f'LETTER_{i}'] = letter(c, paint(m, .25))
def solids(n):
    S = {}; [friend(S, w, 32 if n < 5 else 16, n > 3 or w != 'pink') for w in (scenes.FRIENDS if n in (2, 4, 5) else ('pink',))]
    if n == 0:
        for k in range(3): S[f'ARCH_{k}'] = places.arch(270+40*k, 330+60*k, 52+8*k, 20+k)
        stacks(S); cast(S, 'boss', 3.3); letters(S)
    if n == 1: stacks(S); corals(S); shoals(S); cast(S, 'jelly', 1.5); cast(S, 'boss', 3.3)
    if n == 2: S.update(COLUMN_0=places.column(530), COLUMN_1=places.column(280, True), LINTEL=places.lintel(420), TEMPLE=places.temple(), WEED_0=places.weed(190, 1), WEED_1=places.weed(150, 2, (120, 210, 110))); corals(S); shoals(S)
    if n == 3: stacks(S); cast(S, 'kraken', 4); S.update(SEAARM_0=arm(-.9), SEAARM_1=arm(.9), GEM_2=places.gem(GEMS[2]))
    if n == 4: S.update({f'CRYSTAL_{k}': places.crystal(k) for k in range(4)}); S.update({f'GEM_{k}': places.gem(c) for k, c in enumerate(GEMS)})
    if n == 5:
        for w in 'crab puffer star octopus cuttle jelly'.split(): cast(S, w, 1.25, 16); cast(S, w, 1.25, 16, True)
        cast(S, 'kingcrab', 2.6, 16, True); cast(S, 'boss', 2.6, 16, True); letters(S); stacks(S); S.update(BEACH=places.beach(), PALM_0=places.palm(1), PALM_1=places.palm(2), FIRE=places.fire())
    return S
# ---- the sprites: sixteen colours each, a row of colours and how they show: 0 on all, 1 behind the plane, 2 as light over it, 3 before everything
nib = lambda a: (a[:, ::2] << 4 | a[:, 1::2]).astype('u1').tobytes(); D = np.random.default_rng(1).uniform(-.5, .5, (96, 96)); grid = lambda w, h: (lambda y, x: np.hypot((x-w/2+.5)/(w/2), (y-h/2+.5)/(h/2)))(*np.mgrid[:h, :w]); q15 = lambda a: np.clip(np.round(a*15), 0, 15).astype(int)
def sprites(n):
    r = grid(64, 64); halo = np.clip(np.floor(np.clip(1-r, 0, 1)**1.7*14+D[:64, :64]+.5), 0, 15).astype(int); f = grid(64, 16); g = grid(16, 16); y, x = np.mgrid[:16, :16]
    P = [('dash', q15((1-grid(16, 4))*1.5), 2, 2), ('sun', q15(np.where(r < .98, 1-.55*r**3 if n < 5 else .8+.2*places.ripples(64, 64, 3, 1.6)*2, 0)), 1, 1), ('halo', halo, 0, 1 if n != 3 else 2), ('drop', q15(np.clip(1.25-g*1.2, 0, 1)*(g < .95)), 5, 0), ('foam', q15((1-np.abs(f-.62)/.36+places.ripples(64, 64, 4, 1.0)[:16]*1.4)*.75), 4, 2)]
    if n in (1, 2): P.append(('bubble', q15(np.clip(np.clip(1-np.abs(g-.8)/.2, 0, 1)*.75+(np.hypot(x-5, y-5) < 2), 0, 1)), 5, 0))
    if n == 3: P.append(('rain', np.full((8, 8), 6), 5, 0))
    if n == 4: P.append(('star', q15(np.clip(1-g, 0, 1)**1.2+.8*np.clip(1-(np.abs((x-7.5)*(y-7.5))/2+g), 0, 1)), 6, 0))
    if n == 5: P += [('flame', q15(np.clip(1.15-g, 0, 1)*(g < .95)), 6, 0), ('glow', halo, 7, 1)]+[(f'SPARK_{k}', q15(np.clip(1.2-g, 0, 1)*(g < .9)), 12+k, 1) for k in range(4)]
    return P+[(w, font.word(w), 3, 3) for w in scenes.words(n)]
def colours(n, pal):
    C = np.zeros((1024, 3)); C[:256] = pal; far = np.arange(128)/127; C[512:640] = np.array(HAZE[n])*(far[:, None]**1.1); k = np.arange(16)[:, None]/15; mir = (.9, .9, 1.1, .7, 1, .7)[n]
    sun = {4: ((50, 50, 40), (80, 90, 70)), 5: ((110, 116, 120), (200, 200, 180))}.get(n, ((40, 62, 50), (60, 112, 104))); halo = {3: (80, 190, 200), 4: (120, 70, 50), 5: (70, 76, 90)}.get(n, (150, 92, 44)); dash = {3: (120, 130, 150), 5: (170, 176, 190)}.get(n, (255, 206, 130))
    T = [(0, (0, 0, 0), halo, 1.1), (1, *sun, 1), (2, (0, 0, 0), dash, 1), (4, (0, 0, 0), (190, 190, 200), 1), (5, (150, 170, 210), (255, 255, 255), 1), (6, (190, 100, 190), (255, 252, 224), 1) if n != 5 else (6, (220, 40, 20), (255, 240, 130), .9), (7, (0, 0, 0), (150, 80, 30), 1.1), (8, (30, 8, 22), (150, 62, 84), 1), (9, (22, 10, 20), (96, 56, 48), 1) if n != 2 else (9, (14, 22, 30), (78, 92, 100), 1), (10, (14, 6, 20), (76, 44, 50), 1) if n != 2 else (10, (22, 18, 14), (100, 84, 60), 1), (11, (10, 14, 14), (50, 66, 40), 1)]+([(12+i, tuple(np.array(c)*.3), c, 1) for i, c in enumerate(((255, 90, 160), (255, 210, 80), (90, 230, 255), (140, 255, 130)))] if n == 5 else [])
    for row, a, b, p in T: m = mir if 8 <= row < 12 else 1; C[768+row*16:784+row*16] = (np.array(a)*(1-k**p)+np.array(b)*k**p)*m
    C[768+49] = (18, 14, 44); C[768+50:768+56] = np.linspace((70, 50, 90), (255, 246, 226), 6); return C
def pack(n):
    """A scene, as struct Pack in src/main.c."""
    s, u, h = LIGHTS[n]; begin(s, u, h, .92 if n != 4 else .7); S = solids(n); body, table = bytearray(), []; had = None
    for name, s in S.items():
        other = S.get(name[:-1]+'0') if name[-2:] == '_1' and (name[:-1]+'0') in S and len(S[name[:-1]+'0'].v) == len(s.v) and name[:4] not in ('ARCH', 'GEM_', 'WEED', 'STAC', 'CORA', 'PALM', 'LETT', 'COLU', 'CRYS') else None
        table.append(len(S)*4+len(body)); body += s.pack(other); body += b'\0'*(-len(body) % 4)
    solid = struct.pack(f'>{len(S)}I', *table)+body; P = sprites(n); tiles = bytearray(TILES.data); spr = bytearray()
    for name, a, row, how in P:
        while len(tiles) % 32: tiles.append(0)
        w, h = (256, 28) if isinstance(a, bytes) else a.shape[::-1]; spr += struct.pack('>4H', (IN+len(tiles)) >> 3, w//8 << 8 | h, 0x80, how << 12 | (how == 2) << 11 | row << 4); tiles += a if isinstance(a, bytes) else nib(a)
    skins = b''.join(struct.pack('>HH', (IN+at) >> 3, w//8 << 8 | h) for at, w, h in TILES.list); (sky, pal), line = places.skies(n); assert line == scenes.LOOK[n]['line']; plane, ramp, runs = places.planes(n)
    act = scenes.play(n, {k: i for i, k in enumerate(S)}, {k: i for i, (k, *_) in enumerate(P)}); rows = act.pack(); at = np.cumsum([len(rows)*4]+[len(r) for r in rows])[:-1]; rows = be(at, '>u4')+b''.join(rows)
    data, D0 = bytearray(paints()), {}
    for k, b in (('solids', solid), ('skins', skins), ('sprites', bytes(spr)), ('set', act.set)): data += b'\0'*(-len(data) % 16); D0[k] = len(data); data += b
    out, O = bytearray(64), {}
    parts = [('plane', be(plane, 'u1')), ('sky', be(sky, 'u1')), ('cram', col(colours(n, pal))), ('ramp', col(ramp)), ('tiles', bytes(tiles)), ('data', bytes(data))]; parts.insert(0 if n % 2 == 0 else 6, ('rows', rows))       # the rows stay when the next scene comes in: at the bottom of the memory, or at its top
    for k, b in parts: out += b'\0'*(-len(out) % 16); O[k] = len(out); out += b
    out[:60] = struct.pack('>13I4H', O['plane'], O['sky'], O['cram'], O['ramp'], O['tiles'], len(tiles), O['data'], len(data), D0['solids'], D0['skins'], D0['sprites'], D0['set'], O['rows'], len(act.set)//16, len(act.rows), runs, 0)
    print(scenes.SCENES[n].__name__, len(S), 'solids,', max(len(s.v) for s in S.values()), 'corners at most,', len(MATTER), 'paints,', len(tiles)//1024, 'KB of pictures,', len(data)//1024, 'of solids,', len(rows)//1024, 'of rows; items at most', max(len(i) for _, i in act.rows), '+', len(act.set)//16, '| in all', len(out)//1024, 'KB', flush=True)
    assert IN+len(tiles) <= 1 << 19 and len(data) < 0xc0000 and max(len(s.v) for s in S.values()) <= 360 and max(len(i) for _, i in act.rows) <= 140; return bytes(out), len(rows)+80
if __name__ == '__main__':
    import song
    os.makedirs('build', exist_ok=True); sound = song.build(m68k())[0]
    with ProcessPoolExecutor(6) as p: packs = list(p.map(pack, range(6)))
    for k in range(5): assert packs[k][1]+len(packs[k+1][0])+2048 <= 1 << 20, (k, packs[k][1]+len(packs[k+1][0]))
    disc = bytearray(b'AXO NEON, a demo by Bananai'.ljust(2048*16, b'\0')); T = []
    for b in [sound]+[b for b, _ in packs]: T.append((len(disc)//2048, -(-len(b)//2048))); disc += b.ljust(T[-1][1]*2048, b'\0')
    disc += b'\0'*2048*150; open('build/disc.iso', 'wb').write(disc); open('build/disc.cue', 'w').write('FILE "disc.iso" BINARY\n  TRACK 01 MODE1/2048\n    INDEX 01 00:00:00\n'); wave = np.round(16384*np.sin(np.arange(1024)*np.pi/512)).astype(int)
    open('build/assets.h', 'w').write(f'#define TILES_IN {IN}\n#define SCENES 6\n#define SOUND_AT {T[0][0]}\n#define SOUND_MANY {T[0][1]}\n#define SCENE_TABLE '+', '.join('{ %d, %d, %d }' % (*t, b*56) for t, b in zip(T[1:]+[(0, 0)], scenes.BARS))+'\n#define WAVE '+', '.join(map(str, wave))+'\n'); print('the disc', len(disc)//1024, 'KB')
