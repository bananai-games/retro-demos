"""The mountain of ice: a sledge by the northern light, a leap over the void, and the kraken asleep in the ice."""
from director import *; from looks import heaven; import director, pictures as old
BARS = 13; from looks import painted_ice; WORDS = [(.8, 2.3, 'THE MOUNTAIN OF ICE'), (4.6, 5.6, 'NO BRAKES'), (8.6, 9.9, 'SOMETHING SLEEPS HERE')]
MOON = norm(V(.42, .60, .34)); SEEN = norm(V(.30, .34, 1)); NIGHT_ = [(-90, (26, 54, 84)), (0, (56, 108, 140)), (7, (36, 78, 122)), (24, (14, 34, 78)), (90, (6, 12, 40))]; director.STILL_LIT |= {'LAKE', 'PEAKS'}
GAP, SHORE, WALL, FALL = -5700, -11300, -13500, .36; YL = FALL*SHORE-250; bumps = old.noise(64, 501, 1.8)
path = lambda z: (250*np.sin(z/1250)+110*np.sin(z/610))*np.clip((z-SHORE)/900, 0, 1)
def grain(x, z, k): u, v = (x/k*64) % 64, (z/k*64) % 64; i, j = int(u), int(v); f, g = u-i, v-j; n = lambda a, b: bumps[b % 64, a % 64]; return (n(i, j)*(1-f)+n(i+1, j)*f)*(1-g)+(n(i, j+1)*(1-f)+n(i+1, j+1)*f)*g
slope = lambda z: FALL*max(z, SHORE)+90*ease((GAP+700-z)/600)*(z > GAP)-250*ease((GAP-z)/90)
def high(x, z):
    d = abs(x-path(z)); lake = ease((SHORE-z)/300); pit = -900*(GAP-360 < z < GAP); side = ease((d-(300+560*lake))/620); return slope(z)+pit+side*(330+90*grain(x, z, 2600))+20*grain(x, z, 900)*(1-lake)-lake*18*(side < .05)
def pictures(): return {'frosted': painted_ice()}
def solids(S):
    r = np.random.default_rng(51); S['NIGHT'] = dome(NIGHT_, SEEN, (170, 220, 240), .8, 40); S['NIGHT'].f = [(a, c, b, h) for a, b, c, h in S['NIGHT'].f]
    solids.at = {}
    for i, x in enumerate(range(-2000, 2000, 1000)):
        for j, z in enumerate(range(-14300, 700, 1000)):
            c, m = ground(high, x, x+1000, z, z+1000, 16, Way(LIT, 'snow'), lambda x, z: mix((236, 242, 255), (120, 150, 200), np.clip((abs(high(x+20, z)-high(x-20, z))+abs(high(x, z+20)-high(x, z-20)-14))/90, 0, 1)), 1/300); y = float(np.mean([p[1] for p in m.v])); m.v = [p-V(0, y, 0) for p in m.v]; S[f'SNOW{i}_{j}'] = m
    m = Mesh(); q = Way(LIT, 'cliff'); X = np.linspace(-1000, 1000, 13); m.grid([[V(x, 0, z) for x in X] for z in np.linspace(1000, -1200, 13)], [[(150, 176, 206)]*13]*13, [[(x/500, i*.37) for x in X] for i in range(13)], q); S['LAKE'] = m
    for k in range(2):
        m = Mesh(); m.add(lathe([(17, -20), (14, 90)], 7, Way(LIT, 'bark'), (150, 120, 110)))
        for i in range(4):
            y, R = 60+i*86, 128-i*26; a = np.linspace(0, 2*np.pi, 10)[:-1]; tip = V(0, y+150-i*8, 0); L = [V(np.cos(t)*R*(1 if j % 2 else .74), y-(10 if j % 2 else -14), np.sin(t)*R*(1 if j % 2 else .74)) for j, t in enumerate(np.append(a, a[0]))]; L[-1] = L[0]; M = [p*.45+tip*.55 for p in L]
            for j in range(9): I = [m.point(p, c) for p, c in ((L[j], (54, 112, 104)), (L[j+1], (54, 112, 104)), (M[j+1], (222, 236, 250)), (M[j], (222, 236, 250)), (tip, (246, 250, 255)))]; m.four(I[1], I[0], I[3], I[2], Way(LIT)); m.face(I[2], I[3], I[4], Way(LIT))
        S[f'PINE{k}'] = Mesh().add(m, k=1+.35*k)
        m = Mesh(); q = np.random.default_rng(520+k)
        for i in range(6):
            h, R = q.uniform(120, 330), q.uniform(26, 52); c = lathe([(R, -30), (R*1.1, h*.7), (.5, h)], 6, Way(GLASS | FROST), (255, 255, 255)); m.add(c, V(*(q.uniform(-70, 70, 3)*V(1, 0, 1))), rot(q.uniform(-90, 90), q.uniform(0, 1024), q.uniform(-90, 90)))
        o = Mesh()          # flat faces: the light breaks at the edges
        for a, b, c_, h in m.f: n = norm(np.cross(m.v[b]-m.v[a], m.v[c_]-m.v[a])); np.linalg.norm(np.cross(m.v[b]-m.v[a], m.v[c_]-m.v[a])) > 1 and o.face(*(o.point(m.v[i], n=n) for i in (a, b, c_)), h)
        S[f'CRYSTAL{k}'] = o; THROUGH.add(f'CRYSTAL{k}'); S[f'ROCK{k}'] = rocky(lathe([(260, -160), (230, 60), (150, 240), (70, 360), (.5, 420)], 9, Way(LIT, 'cliff'), (210, 224, 244), (3, 1/200)), 530+k, .24)
        m = Mesh(); n = 48; A = np.linspace(-1.15, 1.15, n+1); q = np.random.default_rng(540); H = q.uniform(0, 6.28, 4)          # the northern light
        for f in (0, 1):
            K = [[V(np.sin(a+f*.09*np.sin(a*9+H[1]))*(9000-1500*k), 2300+900*k+500*np.sin(a*3+H[0]+f)+y*(2900+500*np.sin(a*7)), np.cos(a)*(9000-1500*k)+900*np.sin(a*5+H[2]+f*1.2)) for a in A] for y in (0, .5, 1)]; m = Mesh(); C = [(*((150, 255, 210) if k == 0 else (200, 150, 255)), 255*min(1, (1-abs(a)/1.15)*4)) for a in A]; m.grid(K, [C]*3, [[(a*1.6, 1-y) for a in A] for y in (0, .5, 1)], Way(ADD | BLEND | NOFOG, 'aurora')); m.f = m.f+[(a, c, b, h) for a, b, c, h in m.f]; S[f'AURORA{k}'+'~'*f] = m
        THROUGH.add(f'AURORA{k}')
    m = Mesh(); A = np.linspace(0, 2*np.pi, 73); q = np.random.default_rng(55); H = [q.uniform(.3, 1)*(1.25 if i % 3 == 0 else .8) for i in range(72)]; H.append(H[0]); P = [[V(np.sin(a)*11000, -3600, np.cos(a)*11000) for a in A], [V(np.sin(a)*11600, h*1300, np.cos(a)*11600) for a, h in zip(A, H)], [V(np.sin(a)*12200, h*2900, np.cos(a)*12200) for a, h in zip(A, H)]]
    m.grid(P, [[(40, 78, 112)]*73, [(62, 104, 146)]*73, [(170, 206, 232)]*73], [[(0, 0)]*73]*3, Way(NOFOG)); m.f = m.f+[(a, c, b, h) for a, b, c, h in m.f]; S['PEAKS'] = m
    m = Mesh(); W = Way(LIT, 'planks'); [box(m, (x-20, 24, -210), (x+20, 34, 200), W, (240, 180, 130), 1/110) for x in (-66, -22, 22, 66)]
    for x in (-74, 74):
        L = [V(x, 0, 210), V(x, 0, -150), V(x, 14, -230), V(x, 50, -280), V(x, 92, -276), V(x, 110, -244)]
        for a, b in zip(L, L[1:]): d = norm(b-a); u = np.cross(d, (1, 0, 0))*6; e = V(7, 0, 0); [m.quad(Q, Way(LIT | WET), (230, 70, 70)) for Q in ([a-e+u, a+e+u, b+e+u, b-e+u], [a+e+u, a-e+u, b-e+u, b+e+u], [a-e-u, a+e-u, b+e-u, b-e-u], [a+e-u, a+e+u, b+e+u, b+e-u], [a+e+u, a+e-u, b+e-u, b+e+u], [a-e+u, a-e-u, b-e-u, b-e+u], [a-e-u, a-e+u, b-e+u, b-e-u])]
        for z in (-120, 120): box(m, (x-6, 0, z-8), (x+6, 26, z+8), Way(LIT), (230, 70, 70))
    S['SLEDGE'] = m; m = Mesh(); X, Y = np.linspace(-900, 900, 25), np.linspace(-40, 1300, 17); q = np.random.default_rng(56); J = q.normal(0, .16, (17, 25, 2)); K = [[m.point((x, y, 60*np.cos(x/600)), t=(x/600, y/600), n=norm(V(*J[j, i]*2, 1))) for i, x in enumerate(X)] for j, y in enumerate(Y)]; [m.four(K[j][i], K[j][i+1], K[j+1][i+1], K[j+1][i], Way(LIT, 'frosted')) for j in range(16) for i in range(24)]; S['ICE'] = m; THROUGH.add('ICE')
    m = Mesh()          # round it, the rock
    for i in range(15): a = np.pi*i/14; p = V(np.cos(a)*1120, np.sin(a)*1330-60, 0); m.add(rocky(lathe([(.5, -260), (210, -170), (270, 0), (200, 180), (.5, 260)], 8, Way(LIT, 'cliff'), (190, 210, 236), (3, 1/220)), 560+i, .24), p, rot(i*70, i*130, 0), 1.15)
    m.quad([(-1300, -100, -900), (1300, -100, -900), (1300, 1500, -900), (-1300, 1500, -900)], Way(LIT), (30, 60, 96)); S['CAVE'] = m
    m = Mesh(); q = [V(0, 1.2, 0), V(-.8, -.3, .4), V(.7, -.5, .5), V(.1, -.8, -.7)]
    for a, b, c in ((0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)): n = norm(np.cross(q[b]-q[a], q[c]-q[a])); m.face(*(m.point(q[i]*64, (214, 236, 255), n=n) for i in (a, b, c)), Way(LIT | WET))
    S['SHARD'] = m
GO = keys([(-1, 500), (0, -300), (3.6, GAP+300), (8.0, SHORE-150), (8.8, SHORE-640), (9.6, SHORE-820), (14, SHORE-840)], 8)
def sledge(b):
    """Where it is, and how much it flies."""
    z = GO(b); x = path(z)+70*np.sin(b*3.1)*np.clip((z-SHORE)/900, 0, 1); y = slope(z) if z > SHORE else YL; q = np.clip((GAP+60-z)/2050, 0, 1)*(z < GAP+60)
    if 0 < q < 1: a, c = slope(GAP+60), slope(GAP+60-2050); y = a+(c-a)*q+4*q*(1-q)*330
    return V(x, max(y, YL)+4, z), 0 < q < 1
def play(s, first=0, last=1 << 30):
    r = np.random.default_rng(57); wood = []; H = {(i, j): float(np.mean([high(x+u*1000/16, z+v*1000/16) for u in range(17) for v in range(17)])) for i, x in enumerate(range(-2000, 2000, 1000)) for j, z in enumerate(range(-14300, 700, 1000))}
    for z in np.arange(500, WALL+500, -210):
        for f in (-1, 1):
            for row in range(3):
                if r.random() < .34: continue
                zz = z+r.uniform(-90, 90); x = path(zz)+f*(640+row*300+r.uniform(-40, 120)+520*ease((SHORE-zz)/300))
                if GAP-420 < zz < GAP+60: continue
                k = r.choice(['PINE', 'CRYSTAL', 'ROCK'], p=[.62, .22, .16] if row else [.36, .44, .20]); wood.append((f'{k}{r.integers(2)}', V(x, high(x, zz)-12, zz), rot(0, r.uniform(0, 1024)), r.uniform(.75, 1.3)))
    E = keys([(-1, (300, 330, -700)), (0, (260, 260, -640)), (1.3, (130, 150, -520)), (2.4, (-240, 170, -430)), (3.2, (-330, 210, 90)), (3.9, (-420, 60, -560)), (4.9, (-440, 30, -700)), (5.6, (-60, 230, 640)), (6.8, (160, 250, 620)), (7.6, (330, 200, 260)), (8.4, (230, 240, 420)), (9.2, (60, 250, 430)), (10.3, (-140, 220, 430)), (11.2, (-260, 190, 760)), (12, (0, 260, 960)), (14, (0, 330, 1080))], 10)
    A = keys([(-1, (0, 90, 0)), (0, (0, 90, 60)), (3.2, (0, 90, -40)), (3.9, (0, 110, 0)), (4.9, (0, 60, -40)), (5.6, (0, 40, -300)), (6.8, (0, 20, -420)), (7.6, (0, 90, -40)), (8.4, (0, 190, -700)), (9.2, (0, 420, -1500)), (10.3, (0, 430, -1500)), (11.2, (0, 480, -1300)), (12, (0, 640, -1200)), (14, (0, 820, -1200))], 10)
    for t in range(first, last):
        b, w = t/BAR, t/60; at, air = sledge(b); boom = b-10.35; crack = sum(np.exp(-(b-q)*7) for q in (9.3, 9.75, 10.1, 10.35) if b >= q); eye, see = at+V(*E(b)), at+V(*A(b)); eye[1] = max(eye[1], (high(eye[0], eye[2]) if eye[2] > SHORE else YL)+70); eye = eye+V(np.sin(w*41), np.cos(w*47), 0)*(2.5*(b < 8)*(not air)+15*min(1, crack)); lake = b > 7.2; grab = ease((b-11.25)/.7); throw = ease((b-12.35)/.55)
        green = .5+.5*np.sin(w*.6); s.row(eye, see, MOON, (.80, .93, 1.14), (.20, .30, .40), mix((.20, .44, .46), (.34, .34, .54), green), (52, 100, 134), (1300, 7600), (at+V(0, 0, -250) if b < 8.6 else at+V(0, 0, -900)), 1050 if b < 8.6 else 1500, t=w, bloom=.42+.3*min(1, crack), net='dry', mirror=YL if lake else None, shine=.62, over=(226, 240, 255, 255*max(1-ease(b/.5), .75*np.exp(-max(0, boom)*6)*(boom > 0))) if b < 12 else (16, 20, 56, 255*ease((b-12.55)/.4)),
              b=(900, 90, -190, 260 if b < 8 else 40, 1400, 0, 0, 5.4, LOOK.get('drop', 0), 236, 244, 255, 190), a=() if air or b > 8.8 else (160, *(at+V(0, -10, 210)), 210, 120, 1.5, 20, LOOK.get('foamy', 0), 240, 248, 255, 130), roll=.05*np.sin(b*3.1+.5)*(b < 8)); title(s, b, WORDS)
        s.put('NIGHT', eye); s.put('STARS', eye, a=200); s.put('MOON', eye+SEEN*15000, s.R.T, 20, 1, (232, 244, 255)); s.put('MOON.', eye+SEEN*15000, s.R.T, 60, 1, (90, 150, 210), 120); s.put('PEAKS', eye*V(1, 0, 1)+V(0, eye[1]*.93-400, 0)); [s.put(f'AURORA{k}', eye*V(1, .97, 1), rot(0, 512*(b > 5.2 and b < 7.2 or b > 8.05)+(-70 if k else 60)+16*np.sin(w*.2+k)), 1, swing(w*(.7+.2*k)+k), a=170+50*np.sin(w*.9+k*2)) for k in (0, 1)]
        for (i, j), y in H.items(): x, z = -2000+i*1000+500, -14300+j*1000+500; abs(z-eye[2]) < 5600 and s.put(f'SNOW{i}_{j}', V(x, y, z), plain=abs(z-at[2]) > 2600)
        if lake: s.put('LAKE', V(0, YL, SHORE-1250), flags=FLOOR)
        for n, p, R, k in wood:
            d = np.linalg.norm((p-eye)*V(1, 0, 1)); (300 if n[0] == 'R' else 200)*k < d < (4300 if n[0] != 'C' else 2600) and s.put(n, p, R, k, plain=d > 1900)
        # the four on their sledge, whose nose follows the ground; then the kraken has it
        nxt, _ = sledge(b+.05); d = norm(nxt-at+V(0, 0, -1)); K = V(0, YL+430, WALL-430+330*ease(boom/.7)); G = look(-d, roll=.10*np.sin(b*3.1))
        hold = V(120+140*np.sin(w*1.6), YL+620+60*np.sin(w*2.1), WALL+760); at = at*(1-grab)+hold*grab+V(0, 1500, 900)*throw; G = G@rot(150*np.sin(w*2.2)*grab, 500*throw+90*np.sin(w*1.4)*grab, 120*np.sin(w*1.8)*grab); s.put('SLEDGE', at, G)
        for i, n in enumerate(FRIENDS):
            q = w*7+i; wild = air or grab > .1 or crack > .4; h = 470 if wild else 230+90*np.sin(q); p = at+G@V(0, 80+(22*abs(np.sin(w*4+i)) if air else 0), -140+92*i); X = np.stack([-G[:, 0], G[:, 1], -G[:, 2]], 1); fg.axolotl(s, p, X@rot(0, (60*np.sin(w*1.3+i*1.4)) if b < 8.8 else 70*np.sin(w*3+i)), n, .95, w*60+i*13, legs=(210, 210), arms=(h, h if wild else 230-90*np.sin(q)), out=(70, 70), flutter=2.6 if wild else 1.6)
        # who comes after them, each in its own way
        for i, n in enumerate(ENEMIES):
            back = .42+.10*(i // 3)+.05*(i % 2)+.55*ease((b-4.9)/.6)*(1-ease((b-7.7)/.7)); p, up = sledge(b-back+.10*np.sin(b*1.7+i)*(b < 7.6)); x = ((i % 3)-1)*150+50*np.sin(w*1.3+i*2); p = p+V(x+(x*1.4 if b > 8.3 else 0), 58, 0); p[1] = max(p[1], (high(p[0], p[2]) if p[2] > SHORE else YL)+58) if not up else p[1]; roll_ = n in ('urchin', 'puffer', 'jelly') and b < 8.6
            face_ = flat(d) if b < 8.8 else flat(K-p); R = look(face_, roll=.25*np.sin(w*3+i))@(rot(w*900+i*200, 0, 0) if roll_ else rot(-60*(b < 8.8), 0, 0)); who(s, n, p+V(0, 40*abs(np.sin(w*7+i))*(b > 9.2), 0), R, 1.05, swing(w*9+i), 900); b < 8.4 and not up and s.put('*foam', p+V(0, -30, 60), s.R.T, 1.1, 1, (240, 248, 255), 90, last=1)
        # and who was asleep
        if b > 7.6:
            s.put('CAVE', V(0, YL, WALL)); wake = ease((b-9.1)/.3); lamp_ = V(0, YL+420, WALL+60)
            if boom < 0 : s.put('ICE', V(0, YL, WALL+150), a=120, plain=1); s.put('*glow', lamp_, s.R.T, 14, 1, (60, 150, 190), 20+110*min(1, crack))
            for p in kraken(s, K, look(flat(eye-K)+V(0, .1, 0), roll=.05*np.sin(w*2)*wake), 4.3, w*(.25+1.2*wake), YL-30, 330+130*ease(boom/.6), .55, .12+.36*ease(boom/.5), 2.1+.9*ease(boom/.5), 1.): pass
            if boom > 0:
                q = np.random.default_rng(58); u = boom*1.867
                for i in range(54):
                    p0, v, sp = V(q.uniform(-850, 850), q.uniform(40, 1200), 0), V(q.uniform(-1, 1), q.uniform(.1, 1.1), q.uniform(.7, 1.9))*680, q.uniform(-900, 900, 3); p = V(0, YL, WALL+150)+p0+v*u+V(0, -620*u*u, 0)
                    if p[1] < YL+20: p[1] = YL+20; sp = sp*0
                    u < 4.5 and s.put('SHARD', p, rot(*(sp*min(u, 1.4)+i*70)), q.uniform(.5, 1.7))
                for i in range(12): u < 1.6 and s.put('*foam', V(np.cos(i)*700*(.4+u), YL+120+260*(i % 3)+120*u, WALL+260+500*u), s.R.T, 5+4*u, 1, (232, 244, 255), 200*(1-u/1.6), last=1)
