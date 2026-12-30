"""The temple of mirrors: a floor like water, gold that shows the hall, and a ray of sun that goes from shield to shield."""
from director import *; from looks import heaven
BARS = 13; WORDS = [(1.0, 2.6, 'THE TEMPLE OF MIRRORS'), (4.0, 5.4, 'CATCH THE LIGHT'), (8.6, 9.8, 'THE GOLD WAKES UP')]
SUN = norm(V(.50, .80, .34)); W, H, L = 620, 760, 3000; BLOCKS, GILT, MARBLE = Way(LIT, 'blocks'), Way(LIT), Way(LIT, 'marble'); import director; director.STILL_LIT |= {'FLOOR', 'WALLS', 'ROOF'}
DISC = V(0, 470, -L+30)
def solids(S):
    r = np.random.default_rng(31); m = Mesh(); X, Z = np.linspace(-W, W, 9), np.linspace(200, -L, 27); m.grid([[V(x, 0, z) for x in X] for z in Z], [[(126, 126, 130)]*9]*27, [[(x/300, z/300) for x in X] for z in Z], MARBLE); S['FLOOR'] = m
    m = Mesh(); c = (226, 206, 176)
    for f in (-1, 1):
        for i in range(8):
            z = 200-i*400; X = f*W; n = 5; Y = np.linspace(0, H, 7); Q = np.linspace(z, z-400, 6); K = [[m.point((X, y, q), mix((150, 128, 110), c, y/H), (q/330, y/330)) for q in Q] for y in Y]
            for a, b in zip(K, K[1:]):
                for j in range(5): q = (a[j], a[j+1], b[j+1], b[j]); m.four(*(q if f < 0 else q[::-1]), BLOCKS)
            box(m, (X-f*20-20, 250, z-385), (X-f*20+20, 262, z-15), GILT, (240, 184, 80)); box(m, (X-f*16-16, H-70, z-400), (X-f*16+16, H-34, z), GILT, (240, 184, 80))
    m.quad([(-W, 0, -L), (W, 0, -L), (W, H, -L), (-W, H, -L)], BLOCKS, (170, 150, 130), ((0, 0), (4, 0), (4, 2.5), (0, 2.5))); S['WALLS'] = m
    m = Mesh(); q = Way(LIT, 'blocks')          # the roof, with a square hole over each step
    for i in range(8):
        z = 200-i*400
        for a, b in (((-W, H, z-400), (-170, H+60, z)), ((170, H, z-400), (W, H+60, z)), ((-170, H, z-130), (170, H+60, z)), ((-170, H, z-400), (170, H+60, z-290))): box(m, a, b, q, (120, 104, 92), 1/330)
    S['ROOF'] = m
    m = lathe([(70, 0), (70, 26), (52, 40), (46, 60), (43, H-130), (50, H-110), (76, H-60), (76, H)], 14, BLOCKS, [(230, 214, 186)]*8, (4, 1/200)); S['COLUMN'] = m
    m = Mesh()
    for y, k in ((60, 60), (330, 55), (H-150, 58)): m.add(lathe([(k-14, -12), (k, -10), (k+4, 0), (k, 10), (k-14, 12)], 18, GILT, (255, 206, 100)), V(0, y, 0))
    S['RINGS'] = m
    m = lathe([(.5, 14), (30, 12), (34, 5), (72, 0), (80, 4), (84, 0), (80, -7), (.5, -9)], 24, GILT, (255, 226, 150)); S['SHIELD'] = Mesh().add(m, R=rot(256))          # looks along z
    m = lathe([(.5, 30), (60, 26), (74, 10), (150, 8), (158, 18), (170, 0), (150, -12), (.5, -12)], 32, GILT, (255, 214, 116)); o = Mesh(); o.add(m, R=rot(256))
    for i in range(16): a = i*np.pi/8; d, u = V(np.cos(a), np.sin(a), 0), V(-np.sin(a), np.cos(a), 0); k = 270 if i % 2 else 230; I = [o.point(p, (255, 206, 100)) for p in (d*165-u*26, d*165+u*26, d*k, d*180+V(0, 0, 22))]; [o.face(I[a_], I[b_], I[c_], GILT) for a_, b_, c_ in ((0, 2, 3), (2, 1, 3))]
    S['DISC'] = o; m = lathe([(60, 0), (64, 10), (30, 24), (22, 70), (40, 96), (66, 110), (60, 116), (.5, 100)], 14, GILT, (240, 180, 80)); S['BRAZIER'] = m
    m = Mesh(); [box(m, (-w, y, -d), (w, y+36, d), BLOCKS, (226, 206, 180), 1/220) for w, d, y in ((460, 330, 0), (390, 270, 36), (320, 210, 72))]; S['STEPS'] = m
    m = Mesh(); box(m, (-74, 0, -74), (74, 96, 74), BLOCKS, (220, 204, 180), 1/160); box(m, (-84, 96, -84), (84, 112, 84), GILT, (240, 184, 80)); S['BASE'] = m
def beam(s, a, b, wide, k, c=(255, 240, 180)):
    """Light from a to b."""
    a, b = V(*a), V(*b); d = b-a; l = np.linalg.norm(d)
    if l < 1 or k < 1: return
    d /= l
    for g, q in ((1, 1), (.35, 1)): r = norm(np.cross((a+b)/2-s.eye, d)); s.put('*beam', (a+b)/2, np.stack([r*wide*g/l*2, d, np.cross(r, d)*wide*g/l*2], 1), l/2/64, 1, c, k*q, last=1)
SPOTS = [V(330, 0, -760), V(-340, 0, -1240), V(340, 0, -1700), V(-330, 0, -2160)]; HOLE = V(0, H, 200-400*1-210)
CRAB = []
def shell(a, b, at, R, size):
    """Where the light from a to b meets the great crab."""
    if not CRAB: q = {}; import world; world.everybody(q); m = q['kingcrab']; v = np.array(m.v); CRAB.append(v[np.array([f[:3] for f in m.f])])
    T = CRAB[0]; a, b = (R.T@(V(*q)-at)/size for q in (a, b)); d = b-a; e, g = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]; h = np.cross(d, g); k = (e*h).sum(1); k[abs(k) < 1e-9] = 1e-9; o = a-T[:, 0]; u = (o*h).sum(1)/k; c = np.cross(o, e); v = c@d/k; t = (g*c).sum(1)/k; t = t[(u >= 0) & (v >= 0) & (u+v <= 1) & (t > 0) & (t < 1)]; return at+R@(a+d*(t.min() if len(t) else 1))*size
def play(s, first=0, last=1 << 30):
    names = [(n, V(f*470, 0, -560-i//2*430-(210 if f > 0 else 0)), f) for i, n in enumerate(ENEMIES[:8]) for f in ((-1, 1)[i & 1],)]+[(ENEMIES[8], V(-470, 0, -2500), -1)]
    E = keys([(-1, (160, 260, 380)), (0, (120, 240, 260)), (1.3, (-60, 190, 40)), (2.6, (-140, 150, -420)), (3.6, (60, 190, -420)), (4.6, (-120, 260, -560)), (5.4, (90, 300, -900)), (6.2, (-60, 300, -1280)), (7.0, (60, 280, -1640)), (7.8, (30, 240, -1880)), (8.6, (-30, 210, -1760)), (9.6, (-240, 230, -1500)), (10.8, (60, 250, -1250)), (11.8, (120, 230, -1500)), (12.5, (30, 300, -2100)), (14, (0, 420, -2800))], 10)
    A = keys([(-1, (0, 330, -1200)), (0, (0, 300, -1200)), (1.3, (0, 170, -1300)), (2.6, (60, 100, -1100)), (3.6, (300, 130, -800)), (4.6, (240, 130, -830)), (5.4, (-280, 140, -1260)), (6.2, (280, 140, -1720)), (7.0, (-260, 150, -2160)), (7.8, (0, 320, -2900)), (8.6, (0, 250, -2800)), (9.6, (60, 150, -2300)), (10.8, (0, 130, -2050)), (11.8, (0, 200, -2500)), (12.5, (0, 430, -2950)), (14, (0, 470, -2990))], 10)
    for t in range(first, last):
        b, w = t/BAR, t/60; beat = b*4*np.pi; eye, see = V(*E(b)), V(*A(b)); awake = ease((b-8.35)/.5); ray = [ease((b-(3.3+i*.95))/.30) for i in range(6)]; out = ease((b-12.0)/.7); flash = np.exp(-max(0, b-8.35)*3)*(b > 8.35); quake = 6*np.exp(-max(0, b-8.35)*3)*(b > 8.35); eye = eye+V(5*np.sin(w*.9), 4*np.sin(w*1.3), 0)+V(np.sin(w*47), np.cos(w*41), 0)*quake
        gold = V(0, 230, min(-700, max(-2300, see[2]*.6+eye[2]*.4))); lamp = DISC+V(0, 0, 160) if b > 7.2 else gold+V(0, 100, 0); lc = np.array((1.0, .72, .34))*awake+np.array((.45, .3, .14))
        s.row(eye, see, SUN, mix((1.15, 1.02, .78), (1.25, 1.05, .72), awake), mix((.22, .19, .20), (.34, .27, .20), awake), mix((.26, .28, .34), (.30, .25, .18), awake), mix((70, 58, 60), (150, 108, 52), awake), (700, 5200), (see+eye)/2, 1000, lamp, lc, 260+700*awake, gold, w, 0, 0, .34+.12*awake+.6*flash, over=(255, 244, 210, max(255*(1-ease(b/.4)), 200*flash, 255*out)), mirror=0., shine=.40, heaven='heaven', net='dry',
              a=(700*awake*(1-ease((b-12)/.5)), 0, 0, -1900, 700, 700, .12, 6, LOOK.get('glow', 0), 255, 210, 110, 200), b=(420, 6, 5, 4, 1300, 0, 0, 2.6, LOOK.get('glow', 0), 255, 226, 160, 120), roll=.02*np.sin(w*.8))
        title(s, b, WORDS); s.put('FLOOR', (0, 0, 0), flags=FLOOR); s.put('WALLS', (0, 0, 0)); s.put('ROOF', (0, 0, 0)); s.put('STEPS', (0, 0, -L+330)); s.put('DISC', DISC, rot(0, 0, 60*np.sin(w*.4)+1024*ease((b-8.3)/2.5)), 1+.05*awake*np.sin(beat), flags=GOLD); s.put('*glow', DISC+V(0, 0, 60), s.R.T, 3+6*awake+8*flash, 1, (255, 206, 110), 50+60*awake)
        for i in range(7):
            for f in (-1, 1): p = V(f*400, 0, -i*400-20); s.put('COLUMN', p); s.put('RINGS', p, flags=GOLD)
            z = -5-i*400; shaft(s, V(0, 330, z-205)+SUN*V(1, 0, 1)*-20, SUN, 210, 900, (40+12*np.sin(w+i))*(1-.4*awake), (255, 226, 170))
        for i in range(4): p = (V(190, 0, -400), V(-190, 0, -400), V(110, 0, -1236), V(-150, 0, -1236))[i]; s.put('BRAZIER', p, flags=GOLD); f = 1+.13*np.sin(w*13+i*2); s.put('*glow', p+V(0, 150, 0), s.R.T, 1.3*f, 1, (255, 140, 50), 130); [s.put('*glow', p+V(9*np.sin(w*9+i+j), 126+26*j+20*((w*2+j*.3) % 1), 0), s.R.T@np.diag([.6, 1.2, 1]), .62-.12*j, 1, (255, 210-40*j, 90-24*j), 230) for j in range(3)]
        # the guardian, in gold too; it stands still for the light, which ends on its shell
        still = ease((b-6.3)/.6)*(b < 8.35); step = 24*abs(np.sin(w*2.4))*(b < 8.35)*(1-still)+50*abs(np.sin(beat/2))*(b > 9); x = 150*np.sin(w*.7)*(1-awake)*(1-still); P = V(x, 108+92+step, -L+430+140*awake); KR = look(flat(eye-P), roll=.07*np.sin(w*4.8)*(1-still)); s.put('kingcrab', P, KR, 2.35, swing(w*4), (255, 226, 150) if b < 8.6 else (255, 255, 255), flags=GOLD*(b < 8.6))
        lens = SPOTS[3]+V(0, 118, 0)+flat(norm(P-SPOTS[3])+flat(SPOTS[2]-SPOTS[3]))*70; chest = shell(lens, P+V(0, -10, 0), P, KR, 2.35)
        ray[4] > .95 and b < 9.4 and [s.put('*glow', chest+norm(lens-chest)*24, s.R.T, q*(1+.12*np.sin(w*11)), 1, (255, 236, 170), a*(1-ease((b-9.0)/.4))) for q, a in ((2.2+2.5*ease((b-7.4)/.9), 240), (1.0, 255))]
        # the four: they walk in, then each has a shield
        for i, n in enumerate(FRIENDS):
            go = ease((b-1.6-i*.1)/(1.3+.42*i)); p0 = V(-150+100*i, 0, 60-330*b*(b < 1.9)-330*1.9*(b >= 1.9)); sp = SPOTS[i]; p = p0*(1-go)+sp*go; nxt = [SPOTS[1], SPOTS[2], SPOTS[3], chest][i]; hit = ray[i] if i else ray[0]; q = ray[i+1]
            if b > 9.2: c = V((i-1.5)*150, 0, -2020+40*(i % 2)); k = ease((b-9.2-i*.08)/.8); p = p*(1-k)+c*k
            if b > 11.7: k = ease((b-11.7-i*.05)/1.1); p = p+V(0, 0, -720*k)+V(0, 108*ease((k-.35)/.3), 0)
            d = V(0, 0, -1) if go < .1 or b > 11.6 else flat((SPOTS[i]-p0)) if go < .97 else flat(norm(nxt-sp)*V(1, 0, 1)*1.0+flat((HOLE if i == 0 else SPOTS[i-1])-sp)*.8) if b < 9.2 else flat(eye-p)
            if go < .97 or b > 11.7 or 9.2 < b < 9.9: runs(s, n, p, d if b < 9.2 or b > 11.7 else flat(V(0, 0, -1)), w, i, fast=.9)
            elif b > 9.9: cheers(s, n, p, d, w, i, beat=beat/2+(i % 2)*np.pi/2)
            else: fg.axolotl(s, p+V(0, 60+4*np.sin(w*3+i), 0), look(d), n, 1, w*60+i*13, legs=(14, -14), arms=(300, 300), out=(-20, -20), flutter=1.1)
            if go >= .97 and b < 9.2:
                P = p+V(0, 118, 0)+d*66; R = look(norm(norm((HOLE if i == 0 else SPOTS[i-1]+V(0, 118, 0))-P)+norm(nxt+V(0, 118 if i < 3 else 0, 0)-P))); s.put('SHIELD', P, R, .92, flags=GOLD); ray[i] > .1 and s.put('*glow', P+R[:, 2]*20, s.R.T, 2.4+.5*np.sin(w*8), 1, (255, 236, 170), 230*ray[i])
        at = [HOLE+SUN*220, *(q+V(0, 118, 0)+flat(norm((SPOTS+[chest])[i+1]-q)+flat(((HOLE if i == 0 else SPOTS[i-1])-q)))*70 for i, q in enumerate(SPOTS)), chest]
        for i in range(5): k = ray[i]; k > 0 and b < 9.4 and beam(s, at[i], at[i]+(at[i+1]-at[i])*k, 34, 235*(1-ease((b-9.0)/.4)))
        # the statues, that were gold and are not any more
        for i, (n, p, f) in enumerate(names):
            up = ease((b-8.7-i*.07)/.25); s.put('BASE', p); q = p+V(0, 172, 0); d = V(-f, 0, .35)
            if up <= 0: s.put(n, q, look(d), 1.15, .5, (255, 220, 130), flags=GOLD)
            else:
                k = ease((b-9.0-i*.06)/.7); a = (i-4)*.36; to = V(np.sin(a)*430, 60, -2230-np.cos(a)*180+90); q = q*(1-k)+to*k+V(0, 260*4*k*(1-k)*.5+46*abs(np.sin(beat/2+i*1.57))*(k >= 1), 0); who(s, n, q, look(flat(d*(1-k)+(eye-q)/600*k), roll=.2*np.sin(beat/2+i)*k), 1.15, swing(beat+i), 1200); up < 1 and s.put('*glow', q, s.R.T, 4, 1, (255, 220, 120), 255*(1-up)); 0 < b-8.7-i*.07 < 1 and [s.put('*glow', q+V(np.cos(j*1.05)*200, 120*np.sin(j*2.3)-140*(b-8.7), np.sin(j*1.05)*200), s.R.T, .35, 1, (255, 200, 90), 200*(1-up)) for j in range(5)]
