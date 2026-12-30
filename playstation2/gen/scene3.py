"""The volcano: from rock to rock over a river of lava, with the giant crab behind."""
from world import *
BARS = 13; WORDS = [(.9, 2.4, 'WHO LANDS WHERE?'), (3.4, 5.0, 'HOT AIR'), (8.0, 9.6, 'RUN!')]
WAVES = [wave(26, 1500, 10, 0, .3), wave(16, 700, -40, 2, .4), wave(9, 380, 60, 1, .4)]; WAVES = [(h, a, b, c*.35, d, e) for h, a, b, c, d, e in WAVES]
SUN = norm(V(.25, -.55, .75)); WARM, COLD, HAZE = (255, 136, 60), (172, 124, 146), (96, 30, 26); FIRE_SKY = [(-90, (120, 40, 20)), (0, (176, 62, 34)), (6, (128, 42, 38)), (18, (66, 26, 44)), (42, (28, 16, 38)), (90, (12, 8, 24))]
STEP = 350; N = 44; r = np.random.default_rng(31); X0 = np.array([190*np.sin(i*.55)+60*np.sin(i*1.7) for i in range(N)]); Y0 = np.array([110+44*np.sin(i*1.1)+(i % 3)*14 for i in range(N)]); LAND = 1.0; PACE = 2.45       # rocks in a bar
top = lambda i: V(X0[i], Y0[i], -i*STEP)
def hop(u, side=0.):
    """Where one is that has gone over u rocks, and how far it is in its jump."""
    u = np.clip(u, 0, N-2); i = int(u); f = u-i; j = ease(np.clip((f-.32)/.68, 0, 1)); a, b = top(i), top(i+1); q = np.clip((f-.32)/.68, 0, 1); return a+(b-a)*j+V(side, 150*4*q*(1-q), 0), q
def solids(S):
    S['FIRE'] = dome(bright(FIRE_SKY), norm(V(0, .1, 1)), (510, 230, 100), .8, 8); how = Way(LIT, 'basalt')
    for k in range(5): S[f'ROCK{k}'] = rocky(lathe([(190, -420), (176, -230), (150, -90), (158, -34), (146, -6), (110, 0), (.5, 2)], 11, how, (255, 240, 232), (5, 1/110)), 40+k, .05); S[f'CRAG{k}'] = rocky(lathe([(330, -300), (260, 60), (190, 330), (110, 620), (50, 860), (.5, 960)], 9, how, (210, 190, 196), (6, 1/170)), 60+k, .16)
    m = Mesh(); A = np.linspace(0, 2*np.pi, 41); q = np.random.default_rng(33); P, C = [], []; g = q.uniform(0, 6.28, 5)
    for h in np.linspace(0, 1, 15):
        R = 7200*(1-h)**1.45+900; row, col = [], []
        for a in A: n = np.sin(a*5+g[0])+.6*np.sin(a*11+g[1]+h*4)+.4*np.sin(a*19+g[2]); row.append(V(np.sin(a)*(R+260*n*(1-h)), h*5200-200, np.cos(a)*(R+260*n*(1-h)))); v = np.clip(np.sin(a*7+g[3]+np.sin(h*9)*.7)*4-3.0, 0, 1)*np.clip(h*1.7-.1, 0, 1); l = .8+.25*n*.5; col.append(mix(mix((120*l, 50*l, 58*l), (220, 80, 60), .7*(1-h)), (510, 330, 110), v))
        P.append(row); C.append(col)
    m.grid(P, C, [[(0, 0)]*41]*15, Way(NOFOG)); S['FAR'] = m
    m = Mesh(); W = Way(LIT, 'basalt'); A = np.linspace(-.12, np.pi+.12, 17); ring = lambda R, z, k: [V(np.cos(a)*R*(1.1+.12*np.sin(a*5+k)), np.sin(a)*R*(1+.10*np.sin(a*7+k))-60, z) for a in A]; P = [ring(1500, -500, 0), ring(1150, -60, 1), ring(760, 90, 2), ring(430, 40, 3), ring(380, -400, 4), ring(380, -1400, 5)]; C = [[(230, 210, 210)]*17]*4+[[(90, 60, 70)]*17, [(8, 5, 8)]*17]; m.grid(P[::-1], C[::-1], [[(j*.8, i*1.6) for j in range(17)] for i in range(6)], W); S['MOUTH'] = m
    m = Mesh(); m.quad([(-420, -80, 0), (420, -80, 0), (420, 480, 0), (-420, 480, 0)], Way(NOFOG), (4, 2, 5)); S['HOLE'] = m
def play(s, first=0, last=1 << 30):
    END = 12.1; gone = lambda b: PACE*max(0, b-1.9)*(1+.0*b)
    ang = keys([(0, -30), (1.4, 24), (2.4, 12), (4, -30), (5.5, -62), (7, -20), (8.4, 10), (9.6, 38), (10.8, 120), (12, 176), (13, 180)], 13); dist = keys([(0, 1500), (1.4, 800), (2.4, 760), (4, 800), (5.5, 900), (7, 700), (8.4, 720), (9.6, 880), (10.8, 900), (12, 760), (13, 620)], 13); up = keys([(0, 700), (1.4, 260), (2.4, 170), (4, 230), (5.5, 330), (7, 130), (8.4, 120), (9.6, 260), (10.8, 330), (12, 200), (13, 130)], 13); aim = keys([(0, 260), (1.5, 90), (5, 100), (8, 170), (10, 110), (13, 90)], 13); mid = keys([(k/8, hop(gone(k/8)-.5)[0]*V(1, .5, 1)) for k in range(-8, 14*8)], 12); r = np.random.default_rng(35); crags = [(i, f*r.uniform(760, 1500), r.integers(5), r.uniform(.7, 1.5), r.uniform(0, 1024)) for i in range(0, N+10) for f in (-1, 1) if r.random() < .55]; mouth = top(int(gone(END)+1.6))+V(0, 0, -260)
    for t in range(BARS*BAR):
        if not first <= t < last: continue
        b, w = t/BAR, t/60; g = gone(b); C = mid(b); beast = gone(b)-3.3+1.0*ease((b-7.6)/1.2)-1.2*ease((b-9.8)/1.5); a = np.radians(ang(b)); eye = C+V(np.sin(a)*dist(b), up(b)+60, -np.cos(a)*dist(b)); stamp = [0]; bp, bq = hop(max(-2, beast)) if b > 4.2 else (V(0, 0, 0), 0); f = beast % 1; quake = 13*np.exp(-f*12)*(b > 4.6)*(beast > 0); see = C+V(0, aim(b), 0)+V(np.sin(w*50), np.cos(w*43), 0)*quake
        s.row(eye, see, SUN, mix(WARM, (255, 170, 90), .3+.3*np.sin(w*3)*np.sin(w*7.3)), COLD, HAZE, (1300, 8200), .6, roll=.05*np.sin(w*.7), veil=max(255*(1-ease(b/.4)), 255*ease((b-12.4)/.5)), over=(18, 8, 10) if b < 6 else (0, 0, 0), drift=w*.02)
        s.sky('FIRE'); vol = V(eye[0]*.8+600, 0, eye[2]*.86+13500); s.put('FAR', vol); s.put('SUN.', vol+V(0, 5400, -800), s.R.T, 62+6*np.sin(w*5), 1, (255, 120, 40), 190)
        for i in range(9): q = (w*.11+i/9) % 1; s.spot('*puff', vol+V(900*q*q*2.4+300*np.sin(i*3), 5200+4200*q, 0), 900+2100*q, 800+1500*q, mix((255, 130, 70), (70, 40, 54), min(1, q*2)), 210*(1-q)*min(1, q*9), turn=i+q)
        for i in range(max(0, int(g)-7), min(N, int(g)+16)):
            sink = ease((beast-i-.9)/1.6)*(b > 4.6); p = top(i); tilt = sink*70*(1 if i % 2 else -1); s.put(f'ROCK{i % 5}', p+V(0, -430*sink, 0), rot(tilt, i*173, tilt*.6))
        for i, x, k, z, y in crags: d = V(x, -40, -i*STEP-90); abs(d[2]-eye[2]) < 7000 and s.put(f'CRAG{k}', d, rot(0, y), z)
        # who runs: they fall from the sky, shake themselves, and go
        for i, n in enumerate(FRIENDS):
            u = g-i*.46; x = (-34, 40, -30, 34)[i]; land = .35+i*.22; q = (b-land)*1.867
            if q < 0: continue
            if u <= .02:
                p = top(0)+V((-70, 60, -50, 66)[i], 0, (-60, -40, 60, 70)[i]); h = max(0, 1500-2300*q) if q < .66 else 0
                scared(s, n, p+V(0, h, 0), V(np.sin(i), 0, 1), w, i) if h or b < land+.5 else runs(s, n, p, V(np.sin(i*2+w*2), 0, -1), w, i, fast=.3, up=.1) if b < 1.7 else runs(s, n, p, V(0, 0, -1), w, i)
                if .66 < q < 1.3: [s.spot('*puff', p+V(np.cos(j*1.05)*(q-.6)*260, 20, np.sin(j*1.05)*(q-.6)*260), 60+120*(q-.6), None, (120, 80, 80), 200*(1.3-q)/.64) for j in range(6)]
                h or s.blob(p, 1, 110, p[1])
            else:
                p, q = hop(u, x); p2, _ = hop(u+.06, x); d = flat(p2-p+V(0, 0, -1)); runs(s, n, p, d, w, i, fast=1.25 if q == 0 else .35, pitch=-26*np.sin(q*6.28) if q else 0, up=.8 if q == 0 else 0, roll=.1*np.sin(u*2)); y = top(int(u))[1] if q < .3 else None; y and s.blob(p, 1, 110, y)
        # the crab, whose rocks go under
        if beast > -2 and b > 4.2:
            rise = ease((b-4.3)/.7); p, q = hop(max(0, beast)); p = p*V(1, 1, 1)+V(0, 95+260*q*(1-q)-900*(1-rise), 0); d = flat(V(0, 0, -1)+V(.3*np.sin(w*2), 0, 0)); who(s, 'kingcrab', p, look(d, roll=.12*np.sin(w*9))@rot(-30*np.sin(q*6.28), 60*np.sin(w*3), 0), 2.0, swing(w*13), 1700); rise < 1 and [s.spot('*glow', V(p[0]+np.cos(j)*230, 40+240*rise*(1-rise)*4*(.5+(j*7 % 5)/6), p[2]+np.sin(j)*230), 90, None, (255, 150, 50), 230) for j in range(14)]
            if f < .3 and rise == 1: [s.spot('*glow', V(p[0]+np.cos(j*.8)*(190+500*f), 20+330*f*(1-f*2.6)*3, p[2]+np.sin(j*.8)*(190+500*f)), 80, None, (255, 160, 60), 255*(1-f/.3)) for j in range(9)]
        # small enemies on both sides, that jump out of the lava's way and after them
        for i, (n, f, lag, k) in enumerate((('crab', -1, 1.4, 1.2), ('hermit', 1, .8, 1.25), ('urchin', -1, -.4, 1.1), ('crab', 1, 2.3, 1.1), ('hermit', -1, 3, 1.2), ('urchin', 1, -1.3, 1.15), ('urchin', -1, 4.1, 1.1))):
            u = max(0, g-lag)*.98; j = np.floor(u); e = ease((u-j-.2)/.8); q = np.clip((u-j-.2)/.8, 0, 1); z = -(j+e)*STEP; p = V(np.interp(-z/STEP, np.arange(N), X0)+f*(390+36*i), 60+60*k+210*4*q*(1-q)*.8, z); s.put(f'ROCK{(int(j)+i) % 5}', V(np.interp(j, np.arange(N), X0)+f*(390+36*i), 60, -j*STEP), rot(0, j*211+i*90), .72); s.put(f'ROCK{(int(j)+1+i) % 5}', V(np.interp(j+1, np.arange(N), X0)+f*(390+36*i), 60, -(j+1)*STEP), rot(0, (j+1)*211+i*90), .72)
            if b > 2.2: who(s, n, p, look(V(0, 0, -1))@(rot(-u*1024) if n == 'urchin' else rot(0, 80*np.sin(w*5+i))), k, swing(w*12+i), 800)
        for i in range(7):          # the lava spits
            q = (w*.55+i*.37) % 1; j = int(w*.55+i*.37); x = C[0]+(-1)**(i+j)*(330+(j*97+i*61) % 700); z = C[2]-900+((j*331+i*517) % 2600)
            for m in range(6): e = q-m*.018; e > 0 and s.spot('*glow', V(x+(i*31 % 80-40)*e*3, 620*4*e*(1-e)*(.5+(i*3 % 5)/8)-30, z+m*4), 74-8*m, None, (255, 176-10*m, 70-8*m), 255-30*m)
        for i in range(9): q = (w*.33+i*.111) % 1; k = i*2.399; s.put('HEAT', eye-s.R[2]*(620+60*i)+s.R[0]*np.sin(k)*330+V(0, -230+560*q, 0), s.R.T@np.diag([1, .8, 1]), 2.6, np.sin(np.pi*q))
        if b > 9.5: s.put('MOUTH', mouth+V(0, -Y0[int(gone(END)+1.6)]*0, 0)); s.put('HOLE', mouth+V(0, 0, -760))
        for x, y, q in WORDS:
            if x <= b < y: s.say(q)
        s.mood(t=w, sea=1, foam=0, cover=.96, waves=3, tile=1.5, over_=LOOK['crust'], under=LOOK['lava'], deep=(255, 196, 120), sky=(150, 84, 78), glint=.22, sun=norm(V(0, .3, -1)), bloom=.62, a=dict(many=900, at=vol+V(0, 5000, 0), wide=1700, tall=3600, look=LOOK['glow']+LIGHT, speed=.22, grow=5, c=(255, 130, 44, 128)), b=dict(many=800, v=(90, 330, 60), box=1700, high=1300, w=4.6, h=4.6, look=LOOK['glow']+LIGHT, c=(255, 140, 50, 128), sway=70))
