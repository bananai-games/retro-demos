"""The wave, twice: the chase of the second scene, and the end with its words."""
from blob import *
from song import STEP
# ---- video memory: 1- planes, 888- two giants, then tables; 0xd000 drops, 0xf000 two riders
S = pic('sky').copy(); S[176:] = 0      # always behind the wave
sky, ms = plane(S, 1, 0, 0); W = pic('wave')[:144]; wave, mw = plane(W, 1+len(sky), 1, 1); print('tiles', len(sky), len(wave)); assert 1+len(sky)+len(wave) <= 888
put('TILES', b''.join(sky+wave)); H['TILES_LEN'] = 32*(len(sky)+len(wave)); put('SKYMAP', be(*ms)); put('WAVEMAP', be(*mw)); put('CREST', bytes(int(round(v)) for v in np.load('build/crest.npy')))
D = pic('drops'); put('DROPS', b''.join(tile(D[y:y+8, k*16+x:k*16+x+8]) for k in range(4) for x in (0, 8) for y in (0, 8)))
def blocks(im, sizes):      # sprites, column by column
    out = []; mask = 0; y0 = 0; n = 0
    for h in sizes:
        x0 = 0
        for w in sizes:
            p = im[y0*8:(y0+h)*8, x0*8:(x0+w)*8]; mask |= int((p > 0).any()) << n; n += 1; out += [tile(p[y*8:y*8+8, x*8:x*8+8]) for x in range(w) for y in range(h)]; x0 += w
        y0 += h
    return b''.join(out), mask
G = pic('giant'); gt = b''
for k in range(58): b, m = blocks(G[:, k*144:k*144+144], (4, 4, 4, 4, 2)); assert len(b) == 10368; gt += put(None, b[:5184], True).to_bytes(4, 'big')+put(None, b[5184:], True).to_bytes(4, 'big')+m.to_bytes(4, 'big')
put('GIANTS', gt); R = pic('rider'); rt = b''
for k in range(33): b, m = blocks(R[:, k*64:k*64+64], (4, 4)); rt += put(None, b, True).to_bytes(4, 'big')
put('RIDERS', rt); put('SINE', bytes(int(round(math.sin(i*math.pi/128)*127)) & 255 for i in range(256)))
# ---- skies: a colour a line, then one every eight, and the four lines of colours
DAY = [(0, (1, 0, 3)), (26, (3, 0, 4)), (52, (5, 1, 4)), (76, (7, 2, 2)), (96, (7, 4, 1)), (111, (7, 6, 2)), (112, (6, 3, 2)), (124, (4, 1, 3)), (150, (2, 0, 3)), (224, (1, 0, 2))]
DAWN = [(0, (1, 1, 4)), (30, (2, 2, 6)), (62, (4, 3, 6)), (88, (7, 4, 5)), (104, (7, 6, 4)), (111, (7, 7, 5)), (112, (5, 4, 5)), (130, (2, 3, 5)), (224, (1, 1, 3))]
DUSK = [(0, (0, 0, 1)), (40, (1, 0, 2)), (76, (2, 0, 3)), (100, (4, 0, 3)), (111, (5, 1, 2)), (112, (3, 0, 2)), (130, (1, 0, 2)), (224, (0, 0, 1))]
base = [colours(n) for n in ('sky', 'wave', 'rider', 'giant')]; sets = {}; packed = []
def scene(dusk, fade, white=0, day=DAY):
    k = (round(dusk*8), round(fade*7), round(white*4), day is DAWN)
    if k in sets: return sets[k]
    d, f, w = k[0]/8, k[1]/7, k[2]/4; mix = lambda q, tint: np.clip(np.round((np.array(q, float)*tint*f)*(1-w)+7*w), 0, 7).astype(int); err = np.zeros(3); g = []
    for y in [*range(113), *range(120, 240, 8)]:
        if y == 112: err[:] = 0
        c = (grad(day, y)*(1-d)+grad(DUSK, y)*d)*f*(1-w)+7*w+err; q = np.clip(np.round(c), 0, 7); err = (c-q)*(.95 if y < 113 else 0); g.append(word(q.astype(int)))
        if y == 112: g.append(0xffff)
    dark = [1-d*np.array((.35, .5, .2)), 1-d*np.array((.4, .45, .15)), 1-d*np.array((.1, .15, .05)), np.ones(3)]; pal = [word(mix(q, dark[l])) for l in range(4) for q in base[l]]; pal[0] = g[0]; sets[k] = len(packed); packed.append(be(*g, *pal)); return sets[k]
BAR = 16*STEP
def chase(N):
    """What rider, giant and sky do at every picture."""
    story = b''
    LEAPS = [(6*BAR, 7*BAR+70, -150, 330, 0), (8*BAR-6, 9*BAR+64, 330, -150, 1), (10*BAR-8, 11*BAR+30, -150, 250, 0)]
    HOPS = [(2*BAR, 2*BAR+70, 46), (3*BAR+28, 3*BAR+100, 62), (6*BAR+30, 6*BAR+104, 58), (8*BAR+28, 8*BAR+110, 76), (10*BAR+20, 11*BAR+20, 100)]
    for t in range(N):
        dusk = seg(t, [(0, 0), (3.5*BAR, 0), (5*BAR, 1), (9.5*BAR, 1), (11*BAR, .1), (N, 0)]); fade = min(1, t/28)*min(1, max(0, (N-6-t)/34)); beat = max(0, 1-(t-LEAPS[0][0]-2)/8) if t >= LEAPS[0][0]+2 else 0
        rx = seg(t, [(0, -70), (90, 90), (190, 130), (300, 100), (420, 160), (560, 120), (6*BAR, 170), (6*BAR+100, 120), (8*BAR, 90), (8*BAR+110, 170), (10*BAR, 130), (N, 128)]); lift, rf = 0, 255
        for a, b, h in HOPS:
            if a <= t < b: u = (t-a)/(b-a); lift = h*4*u*(1-u); rf = 9+int(24*ease(min(1, u*1.08))) % 24
        gx = gy = 0; gf = 255; flip = 0; sp = 0; sx = 0
        if 4.4*BAR < t < 5.9*BAR:     # only the lamp and the brow, behind the wave
            gx, gy, gf = seg(t, [(4.4*BAR, 250), (5.2*BAR, 150), (5.9*BAR, 60)]), seg(t, [(4.4*BAR, 170), (4.9*BAR, 96), (5.5*BAR, 88), (5.9*BAR, 190)])+3*math.sin(t*.11), 14; flip = 1
        for a, b, x0, x1, fl in LEAPS:
            if a <= t < b: u = (t-a)/(b-a); gx = x0+(x1-x0)*u; gy = 186-190*(4*u*(1-u))**.85; ang = min(1, u*1.02); gf = int(28*ang)+(29 if .2 < u < .75 else 0); flip = fl
            for at, w in ((a+6, .06), (b-8, .95)):
                if t == int(at): sp = 1; sx = x0+(x1-x0)*w+72
        for a, b, h in HOPS:
            if t == b and not sp: sp = 2; sx = rx+32
        story += be(round(rx), round(lift))+bytes([rf, scene(dusk, fade, .75*beat)])+be(round(gx), round(gy))+bytes([gf, flip, sp, 0])+be(round(sx), 0)
    put('STORY', story); assert len(story) == 18*N
def farewell(N):
    """Side by side, towards the day; one leap together. One pose for the giant: the words take the other's room."""
    story = b''; J = (9.7*BAR, 10.9*BAR)
    for t in range(N):
        dusk = seg(t, [(0, 1), (1.5*BAR, 1), (6*BAR, 0), (N, 0)]); fade = min(1, t/40)*min(1, max(0, (N-14-t)/80))
        rx = seg(t, [(0, -70), (BAR, 70), (3*BAR, 96), (6*BAR, 60), (9*BAR, 84), (12*BAR, 70), (N-60, 90), (N, 150)]); lift, rf = 0, 255
        for a, b, h in ((3.6*BAR, 4.2*BAR, 44), (6.6*BAR, 7.2*BAR, 48), (J[0], J[1], 84)):
            if a <= t < b: u = (t-a)/(b-a); lift = h*4*u*(1-u); rf = 9+int(24*ease(min(1, u*1.06))) % 24
        gx = seg(t, [(0, 340), (1.5*BAR, 340), (3*BAR, 176), (6*BAR, 196), (9*BAR, 168), (12*BAR, 172), (N, 200)]); gy = 92+6*math.sin(t*.05)+4*math.sin(t*.083)+seg(t, [(0, 80), (1.5*BAR, 80), (3*BAR, 0), (N, 0)]); sp = sx = 0
        if J[0] <= t < J[1]: u = (t-J[0])/(J[1]-J[0]); gy -= 84*4*u*(1-u)
        for a in (4.2*BAR, 7.2*BAR, J[1]):
            if t == int(a)+1: sp = 2; sx = rx+32
        if t == int(J[1])+3 or t == int(J[0]): sp = 1; sx = gx+72
        story += be(round(rx), round(lift))+bytes([rf, scene(dusk, fade, 0, DAWN)])+be(round(gx), round(gy))+bytes([14 if t > BAR else 255, 0, sp, 0])+be(round(sx), 0)
    put('STORY2', story)
    names = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.-,\':!/ '; f = pic('letters'); say = [(1.2, 3.5, 'AXO NEON', 'A SEA ON A CHIP'), (3.9, 6.4, 'MADE WITH CLAUDE', 'ON A CHIP OF 1988'), (6.9, 9.5, 'PLAY AXO NEON ON', 'BANANAI.GAMES'), (10.9, 13.2, 'SEE YOU', 'IN THE SEA')]
    used = sorted({c for s in say for l in s[2:] for c in l}-{' '}); fc = colours('letters'); rp = [np.array(q) for q in base[2]]; near = [0]+[1+min(range(15), key=lambda i: ((rp[i+1]-np.array(q))**2).sum()) for q in fc[1:7]]; g = b''
    for c in used:
        i = names.index(c); im = np.array(near+[0]*9)[f[i//16*16:i//16*16+16, i % 16*16:i % 16*16+16]]; g += b''.join(tile(im[y:y+8, x:x+8]) for x in (0, 8) for y in (0, 8))
    put('GLYPHS', g); H['GLYPHS_LEN'] = len(g); assert len(g) <= 324*32; o = b''
    for a, b, *two in say:
        for r, l in enumerate(two):
            x = 160-len(l)*8
            for i, c in enumerate(l):
                if c != ' ': o += be(x+i*16, 12+r*22, 0xc000 | (1212+used.index(c)*4), int(a*BAR)+i*3+r*16, int(b*BAR)+i*2)
    put('LETTERS', o+bytes(10))
def close(): assert len(packed) < 256; put('SETS', b''.join(packed)); H['SETSIZE'] = len(packed[0]); H['SETPAL'] = len(packed[0])-128; print('skies', len(packed))
