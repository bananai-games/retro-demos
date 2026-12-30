"""The storm of bubbles: a raft on real waves, the kraken that rises, and thousands of bubbles that carry everybody above the clouds."""
from world import *
BARS = 13; WORDS = [(.5, 2.0, 'A PLAYSTATION 2 OF 2000'), (2.4, 3.8, 'REAL WAVES'), (4.7, 6.4, 'THE KRAKEN'), (7.3, 8.9, 'THOUSANDS OF BUBBLES')]
WAVES = [wave(118, 2900, 10, 0, .85), wave(66, 1700, -24, 1.3, .9), wave(38, 980, 38, 4, .9), wave(20, 560, -50, 2.2, .85), wave(12, 330, 18, 5.1, .8), wave(7, 205, 64, .7, .7), wave(4.5, 130, -12, 3.3, .7)]
STORM = [(-90, (30, 44, 58)), (0, (92, 110, 124)), (5, (78, 94, 112)), (20, (48, 58, 78)), (50, (30, 36, 54)), (90, (20, 24, 40))]
NIGHT = [(-90, (70, 84, 140)), (0, (96, 112, 176)), (6, (70, 86, 156)), (18, (44, 58, 124)), (40, (24, 32, 84)), (90, (10, 14, 46))]
SUN0, SUN1 = norm(V(.45, .62, -.35)), norm(V(-.42, .50, -.76)); SEEN = norm(V(-.30, .22, .92))
def solids(S):
    S['RAFT'] = raft(); S['SAIL'], S['SAIL~'] = sail_(0), sail_(1); S['SKY'] = dome(STORM, SUN0, (150, 166, 190), .5, 5); S['NIGHT'] = dome(NIGHT, SEEN, (190, 206, 255), .6, 16)
    m = Mesh(); X = np.linspace(-1, 1, 13); m.grid([[V(x*15000, 2600-2100*(x*x+z*z), -z*15000) for x in X] for z in X], [[(255, 255, 255, 235*np.clip(1.25-np.hypot(x, z), 0, 1)) for x in X] for z in X], [[(x*3.4, z*3.4) for x in X] for z in X], Way(BLEND | ALPHA | NOFOG | MOVES, 'clouds')); S['CLOUDS'] = m; stars(S)
MOON_AT = SEEN
BOLTS = [(.9, 700, -9000), (2.05, -4200, -8600), (3.7, 3600, -8800), (4.25, -900, -9000), (4.5, 1500, -8800), (5.9, -3600, -8800), (6.75, 2400, -9000)]
def play(s, first=0, last=1 << 30):
    ang = keys([(-.5, 318), (0, 322), (1, 340), (2, 384), (2.8, 408), (3.6, 392), (4.2, 362), (4.7, 354), (5.5, 368), (6.6, 354), (7.6, 350), (8.6, 354), (9.4, 360), (10, 364), (11.5, 366)], 13); dist = keys([(0, 1500), (.8, 1020), (1.8, 700), (3, 760), (4, 820), (4.8, 980), (6, 900), (7, 980), (8.2, 1150), (9.4, 1050), (10.2, 900), (11.5, 860)], 13); up = keys([(0, 330), (1, 250), (2, 200), (3, 260), (4.2, 230), (5, 130), (6, 170), (7, 240), (8.2, 210), (9.4, 130), (10.6, 90), (13, 40)], 13); aim = keys([(0, 60), (2, 90), (4, 120), (4.8, 330), (6, 330), (7, 380), (8.2, 440), (9.4, 365), (10.2, 330), (11.5, 420), (13, 560)], 13)
    sea = keys([(0, 1), (6.5, 1.1), (7.6, .9), (8.8, .38), (9.8, .2), (13, .17)], 13); calm = lambda b: ease((b-7.7)/1.6); seat = None; puffs = [(r.uniform(-1, 1), r.uniform(0, 1), r.uniform(0, 1), r.uniform(.6, 1.3)) for r in [np.random.default_rng(6)] for _ in range(34)]
    SEATS = [('pink', V(8, 66, -120), 180, 1), ('blue', V(-96, 66, -96), 200, .94), ('gold', V(100, 66, -92), 165, .94), ('plum', V(-178, 66, -40), 215, .94)]
    for t in range(BARS*BAR):
        b, w, k = t/BAR, t/60, calm(t/BAR); drop = 3400*max(0, (b-10)/3)**2.2; h = sea(b); z0 = -95*w; Q = [lift(x, z0+z, w, h, WAVES)[0] for x, z in ((0, 0), (-190, 0), (190, 0), (0, -200), (0, 200))]; C = sum(Q)/5; n = norm(np.cross(Q[4]-Q[3], Q[2]-Q[1])); n = norm(n+V(0, .25, 0)); f = norm(V(.12*np.sin(w*.7), 0, -1)); f = norm(f-n*(f@n)); X = np.cross(n, -f); Rr = np.stack([X, n, -f], 1); C = C+V(0, 34, 0)
        seat = C*V(1, 1, 1) if seat is None else seat*.94+C*.06
        if not first <= t < last: continue
        a = np.radians(ang(b)); eye = V(seat[0]+np.sin(a)*dist(b), max(0, seat[1])*.6+up(b), C[2]+np.cos(a-np.pi)*-dist(b)*-1); eye = V(seat[0]-np.sin(a)*dist(b), seat[1]*.6+up(b), C[2]-np.cos(a)*dist(b)); under = max(lift(eye[0]+x, eye[2]+z, w, h, WAVES)[0][1] for x in (-60, 60) for z in (-60, 60)); eye[1] = max(eye[1], under+85); shake = sum(np.exp(-max(0, b-q)*9)*(b >= q) for q in (4.55, 5.9))*14
        see = V(seat[0], seat[1]*.6+aim(b), C[2])+V(np.sin(w*47), np.sin(w*39+1), 0)*shake; flash = sum((b >= q)*np.exp(-(b-q)*13)*(1 if (b-q) < .03 or (b-q) > .07 else .35) for q, *_ in BOLTS); sun = norm(SUN0*(1-k)+SUN1*k); warm = mix(mix((150, 168, 196), (225, 235, 255), min(1, flash)), (190, 204, 244), k); cold = mix(mix((92, 108, 134), (170, 185, 220), min(1, flash)*.7), (92, 100, 150), k); fog = mix(mix((92, 110, 124), (170, 184, 205), min(1, flash)*.6), (96, 112, 176), k)
        s.row(eye, see, sun, warm, cold, fog, (1500+1500*k, 11000), .6, roll=.05*np.sin(w*.9)*(1-k)+.012*np.sin(w*1.7), veil=max(255*(1-ease(b/.5)), 255*ease((b-12.35)/.6)), over=(150, 166, 210) if b > 5 else (0, 0, 0), drift=w*.030)
        s.sky('SKY'); s.put('NIGHT', s.eye, a=255*k); s.put('STARS', s.eye, a=255*k); s.put('CLOUDS', s.eye*V(1, .6, 1)-V(0, drop*.8, 0), c=mix(mix((150, 158, 176), (255, 255, 255), min(1, flash)*.7), (190, 204, 244), k), a=255*(1-.35*k)*(1-ease((b-10.2)/.8)))
        for q, x, z in BOLTS:
            if q <= b < q+.20: s.put('*bolt', V(x+C[0], 1750, z+C[2]), s.R.T@np.diag([1, 4, 1])/4, 4*480/64*1., 1, (235, 240, 255), 255*np.exp(-(b-q)*11))
        if k > 0: at = s.eye+SEEN*15000; s.put('MOON.', at, s.R.T, 60, 1, (120, 140, 220), 150*k); s.put('MOON', at, s.R.T, 13, 1, (236, 240, 255), 255*k)
        for x, u, z, q in puffs:
            y = 1500+4200*u-drop*1.9
            if drop > 0 and -900 < y < 2600: s.spot('*puff', V(C[0]+np.sign(x)*(500+1900*abs(x)), y, C[2]+1400-3600*z), 520*q, 400*q, (176, 190, 236), 200*ease((b-10.2)/.6))
        # the raft and who is on it
        s.put('RAFT', C, Rr); s.put('SAIL', C, Rr, 1, .5+.5*np.sin(w*5)); fear = (1-k)*ease((b-4.3)/.5); joy = k
        for i, (who_, p, yaw, size) in enumerate(SEATS):
            bob = 9*abs(np.sin(w*5+i))*(.35+joy*3.2); at = C+Rr@(p+V(0, bob, 0)); d = np.radians(yaw+14*np.sin(w*.9+i*2)); d2 = V(np.sin(d), 0, np.cos(d)); K = V(0, 0, 0)
            u = ease((b-4.2)/.6)*(1-joy)*(i in (1, 3)); d2 = norm(d2*(1-u)+norm(V(C[0]+(-900 if i == 1 else 900), 0, C[2]+1500)-at)*V(1, 0, 1)*u*1.2+norm((s.eye-at)*V(1, 0, 1))*joy*2)
            R = Rr@look(d2, roll=.10*np.sin(w*2.2+i)); wa = 90*np.sin(w*8+i*2); fg.axolotl(s, at, R, who_, size, t+i*13, legs=(30*np.sin(w*5+i)*(1-joy), -30*np.sin(w*5+i)*(1-joy)), arms=(140+40*np.sin(w*3+i)+joy*170+wa*joy, 120-40*np.sin(w*3+i)+joy*170-wa*joy) if not fear > .5 else (330+wa*.5, 330-wa*.5), out=(60+100*joy, 60+100*joy), flutter=1.6+fear, far_at=900); s.put('BLOB', C+Rr@(p*V(1, 0, 1)+V(0, 8, 0)), Rr, .66*size, 1, (20, 18, 30), 120)
        for i in range(10): q = (w*1.5+i*.1) % 1; side = -1 if i & 1 else 1; p = C+Rr@V(side*(150+q*150), 0, -230+(i % 5)*40+q*330); l = lift(p[0], p[2], w, h, WAVES)[0]; s.spot('*foam', V(p[0], l[1]-drop+20+50*np.sin(q*3.1), p[2]), 44+90*q, None, mix((214, 226, 236), (210, 220, 250), k), 190*(1-q)*min(1, h*1.6), turn=i+q)
        # the enemies, each in its bubble
        for i, who_ in enumerate(ENEMIES):
            on = ease((b-1.0-i*.10)/.7); lifted = ease((b-7.0-i*.05)/2.4); a = i*2*np.pi/9+w*(.16+.02*(i % 3))+.4; rad = 370+75*(i % 3)+(1-on)*1700; p = V(C[0]+np.sin(a)*rad, 210+60*(i % 4)+46*np.sin(w*1.3+i*1.9)+(1-on)*700, C[2]+np.cos(a)*rad)
            side = -1 if i < 4 else 1; j = i if i < 4 else i-4
            aside = ease((b-3.9-j*.04)/.6); by = V(C[0]+side*(470+170*(j % 3)), 170+(j >> 1)*210+30*np.sin(w*1.3+i*1.9), C[2]+150+120*j); p = p*(1-aside)+by*aside
            hi = V(C[0]+side*(430+j*235), 760+40*(j % 2)+26*np.sin(w*1.4+i), C[2]+1150) if i < 8 else V(C[0]-500, 150+20*np.sin(w*1.4), C[2]+420); p = p*(1-lifted)+hi*lifted; l = lift(p[0], p[2], w, h, WAVES)[0][1]; p[1] = max(p[1], l+130)
            if on <= .02: continue
            d = p-s.eye; q = np.linalg.norm(d); p = s.eye+d/q*max(q, 520)
            R = look(norm(s.eye*.8+C*.2-p), roll=.5*np.sin(w*.8+i))@rot(30*np.sin(w*1.1+i*2), 60*np.sin(w*.7+i)*(1-lifted), 0); who(s, who_, p, R, 1.05, swing(w*7+i), 1100); u = 1+.035*np.sin(w*5+i); s.put('BUBBLE', p, s.R.T@np.diag([u, 1/u, 1]), 104, 1)
        # the moray and the anglerfish leap
        for name, t0, long, A, B, high, size in (('moray', 1.75, 1.15, V(-1500, 0, 900), V(1400, 0, 600), 900, 3.0), ('boss', 3.0, 1.1, V(1500, 0, 700), V(-1300, 0, 900), 860, 2.6), ('moray', 3.35, 1.1, V(-1500, 0, 1300), V(1300, 0, 1500), 1000, 3.0)):
            u = (b-t0)/long
            if -.1 < u < 1.3:
                way = lambda u: C*V(1, 0, 1)+A+(B-A)*u+V(0, high*4*u*(1-u)-160, 0); p = way(u); d = norm(way(u+.02)-way(u-.02)); R = look(d, roll=.35*np.sin(w*5)); who(s, name, p, R, size, swing(w*9), 9000)
                if name == 'moray': s.put('EEL', p-R@V(0, 6, 34)*size, R, size, swing(w*6))
            for e in (0.05, .95):
                v = (u-e)*2.4
                if 0 < v < 1:
                    q = C*V(1, 0, 1)+A+(B-A)*e
                    for j in range(14): g = j*2.4; o = V(np.cos(g)*(90+j*8)*v*2.2, (260+j*36)*v*(1.25-v*1.3)*1.7, np.sin(g)*(90+j*8)*v*2.2); s.spot('*foam', q+o+V(0, 30, 0), 60+90*v+j*3, None, (222, 232, 240), 220*(1-v), turn=g)
        # the kraken, and the great bubble that takes it away
        if b > 4.15:
            rise = ease((b-4.3)/.9); go_ = ease((b-7.75)/1.7); K = V(C[0]+60*np.sin(w*.4)*(1-go_), -1050+1400*rise+34*np.sin(w*2)*rise, C[2]+1450+450*go_); K = K+V(0, 1, 0)*go_*420; shrink = 1-.50*go_; size = 8*shrink; face = norm(s.eye*V(1, 0, 1)+V(0, K[1]-80, 0)-K); R = look(face, roll=.06*np.sin(w*1.7))@rot(24*np.sin(w*1.4), 34*np.sin(w*.9), 0); who(s, 'kraken', K+V(0, 120*shrink, 0), R, size, swing(w*3), 20000)
            for i in range(8):
                f = -1 if i & 1 else 1; j = i >> 1; g = np.radians(28+j*36)*f; dirn = R[:, 0]*np.sin(g)+R[:, 2]*np.cos(g); dirn = norm(dirn*V(1, 0, 1)); foot = 560+70*j; low = (-900*(1-rise)*(1+.15*j)); p = K*V(1, 0, 1)+dirn*foot*shrink+V(0, low-60, 0); p = p*(1-go_)+(K+dirn*230*shrink+V(0, -150*shrink, 0))*go_; T = np.stack([dirn, V(0, 1, 0), np.cross(dirn, V(0, 1, 0))], 1); reach = (3.0-.22*j)*(1-.68*go_)
                s.put('ARM.' if go_ > .55 else 'ARM', p, T, reach, .75+.25*np.sin(w*.8+i), flags=2, bend=(.62+.42*np.sin(w*1.05+i*1.3)*(1-.6*go_)+.45*go_, w*2.5+i*1.7))
                if go_ < .3:
                    q = (w*.9+i*.37) % 1; l = lift(p[0], p[2], w, h, WAVES)[0]; s.spot('*foam', V(l[0], l[1]+30, l[2]), 190+230*q, 90+60*q, (214, 226, 236), 200*(1-q)*rise*(1-go_*3))
            ball = ease((b-7.55)/.7)
            if ball > .02: u = 1+.05*np.sin(w*4.2)*(1.4-go_); s.put('GREAT', K+V(0, 60*shrink, 0), s.R.T@np.diag([u, 1/u, 1])/1.2, ball*7.8*(shrink*1.0+.12)*1.2, 1)
        # those who are too big for a small one
        for j, (name, x, y, z, size, rad, when) in enumerate((('moray', -1010, 500, 1450, 3.7, 2.4, 8.0), ('boss', 1010, 510, 1450, 2.0, 2.3, 8.15), ('kingcrab', 470, 130, 380, 1.0, 1.32, 7.9))):
            u = ease((b-when)/1.3)
            if u > .01:
                p = V(C[0]+x, -300+(y+300)*u+24*np.sin(w*1.2+j*2), C[2]+z); R = look(norm(s.eye-p), roll=.25*np.sin(w+j))@rot(0, 120*(name == 'moray'), 0); who(s, name, p, R, size, swing(w*5+j), 900); v = 1+.03*np.sin(w*4+j)
                if name == 'moray': s.put('EEL', p-R@V(0, 6, 34)*size, R@np.diag([1, 1, .42]), size, swing(w*4))
                s.put('GREAT', p, s.R.T@np.diag([v, 1/v, 1])/1.1, rad*1.1, 1)
        for x, y, q in WORDS:
            if x <= b < y: s.say(q)
        many = 3000*ease((b-6.7)/1.5)*(1-.55*ease((b-9.4)/1.2)); deep = mix((16, 62, 74), (22, 60, 120), k); fl = min(1, flash); rain = ease(b/.3)*(1-ease((b-7.6)/1.1))
        s.mood(t=w, sea=h, foam=1-.55*k, waves=len(WAVES), level=-drop, bloom=.34-.12*k+.2*fl, flash=fl*.55, deep=deep, sky=mix(mix((84, 102, 122), (190, 205, 230), fl*.7), (96, 112, 180), k), glint=1-.45*k, sun=norm(SUN0*(1-k)+SEEN*k),
               a=dict(many=many, at=(C[0], -80, C[2]+1500-300*k), wide=1050+500*k, tall=2100+drop*.5, look=LOOK['soap']), b=dict(many=1100*rain, v=(520, -2500, 160), w=1.1, h=34, look=LOOK['streak']+LIGHT, c=(104, 118, 128, 58*rain)))
