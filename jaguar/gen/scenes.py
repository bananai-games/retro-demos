"""The six scenes, bar by bar: where the eye is, who is on, what is said."""
from stage import *
import world, places
from world import way
BARS = [0, 12, 26, 38, 50, 62, 78]; END = BARS[-1]*BAR
WORDS = ['BANANAI PRESENTS', 'AN ATARI JAGUAR OF 1993', 'EVERYTHING IS 3D', 'SHADED DOT BY DOT', 'UH-OH', 'ONE LAMP LIGHTS THE ROCK', 'FASTER!', 'THE DROWNED CITY', 'FOUR FRIENDS', '20 PICTURES A SECOND', 'THE ABYSS', 'LIGHTS THAT LIVE', 'SOMEBODY IS AWAKE', 'A PRESENT?', 'EVERY CORNER TURNED', 'EVERY FACE SORTED', 'NO VIDEO', 'THE FEAST',
    'CRAB', 'PUFFER', 'STARFISH', 'OCTOPUS', 'CUTTLEFISH', 'JELLYFISH', 'AND THE KING', 'CODE PICTURES MUSIC', 'MADE WITH CLAUDE', 'PLAY AXO NEON ON', 'BANANAI.GAMES']
SAY = {0: [(1, 2.6, 0), (3, 4.8, 1), (5.2, 6.8, 2)], 1: [(.6, 1.9, 4), (3, 4.8, 5), (6.6, 8.2, 9), (9.4, 10.6, 6)], 2: [(.6, 2.2, 7), (3, 4.6, 8)], 3: [(.6, 2, 10), (3, 4.8, 11), (6.2, 7.6, 12), (9.6, 11, 13)], 4: [(1, 2.7, 14), (4, 5.7, 15), (7, 8.6, 16)],
    5: [(.5, 1.8, 17), (2.1, 2.9, 18), (3.1, 3.9, 19), (4.1, 4.9, 20), (5.1, 5.9, 21), (6.1, 6.9, 22), (7.1, 7.9, 23), (8.2, 9.6, 24), (9.9, 11.2, 25), (11.4, 12.8, 26), (13, 14, 27), (14.1, 15.8, 28)]}
BLACK = -256
def veil(b, long, first=.35, last=.35): return min(0, BLACK*(1-min(1, max(0, (b-.055)/first))), BLACK*(1-min(1, max(0, (long-.055-b)/last))))
def talk(s, n, b):
    for a, z, k in SAY[n]:
        if a <= b < z: s.say(WORDS[k])
def canyon(s, t, b, v, K={}):
    if not K:
        T = np.arange(0, 1400); sp = np.interp(T, [0, 660, 860, 1400], [7.4, 7.4, 1.2, 1.2]); K.update(z=np.cumsum(sp)+2500, ang=keys([(0, 35), (1, 14), (3, -24), (4, -20), (5.3, -128), (6.4, -172), (8, -180), (12, -180)], 10), d=keys([(0, 900), (1.5, 330), (3.7, 270), (5, 330), (6.8, 400), (8, 430), (12, 380)], 10), h=keys([(0, -110), (1.6, -25), (3.6, 25), (5, -60), (6.8, -95), (12, -80)], 10), boss=keys([(0, 0), (6.6, 0), (8, 1), (12, 1)], 14), dark=keys([(0, 0), (4.3, 0), (6.5, 1), (12, 1)], 14))
    z = K['z'][t]; x, y = way(z); x1, y1 = way(z+60); y -= 30+18*np.sin(t/31); y1 -= 30+18*np.sin((t+8)/31); x += 34*np.sin(t/57); A = V(x, y, z); a = np.radians(K['ang'](b)); d, dark = K['d'](b), K['dark'](b); q = K['boss'](b); lunge = ease((b-11.2)/.7)
    X, Y = way(9550); B = V(X+230, Y-10+32*sin(t*5), 9550)+lunge*(A+V(0, 60, 260)-V(X+230, Y-10, 9550)); shake = lunge*9
    eye = A+V(np.sin(a)*d+shake*sin(t*170), K['h'](b)+shake*sin(t*233), np.cos(a)*d); see = A*(1-.62*q)+(V(X+138, Y-170, 9550))*.62*q; light = 118*(1-.93*dark)
    r = 0 if t < 784 else min(1500, (t-784)*14); r = r/4 if 0 < r < 700 and t//4 % 4 == 1 else r
    s.row(eye, see, light=light, fog=900-500*dark, reach=r, lamp=B+V(-24, -239, -203), bright=50+light/2, dull=58+light*.75, near=1300 if t < 640 else 700, set=0, dim=light-118, veil=v)
    if t < 800: s.shoals(A, t, limit=500 if t > 560 else None)
    s.axolotl(A, rot(0, np.arctan2(x1-x, 60)*163+16*np.cos(t/57)+512)@rot(-np.arctan2(y1-y, 60)*130, 0, 36*np.sin(t/43)), t, full=True)
    if t > 700: s.boss(B, rot(0, 0, 32*sin(t*4)), t, bite=lunge*(.5+.5*sin(t*40)))
    if b > 8.6: s.logo(t-8.6*BAR)
    s.bubbles(A, t, 11)
    if r and np.linalg.norm(B-eye) > 330: s.sprite('halo', B+V(-24, -239, -203), r/2/256*140+30)
def tunnel(s, t, b, v, K={}):
    if not K: K.update(ang=keys([(0, 24), (3, -22), (5.4, -30), (6.3, -178), (8.6, -186), (9.3, -20), (12, 16), (14, 0)]), d=keys([(0, 420), (3, 300), (5.4, 270), (6.3, 330), (8.6, 300), (9.3, 300), (14, 330)]), gap=keys([(0, 1500), (1.6, 620), (4.6, 520), (5.2, 330), (5.8, 560), (8.8, 560), (9.6, 400), (10.4, 520), (11.2, 370), (12, 480), (13.4, 300), (14, 230)]))
    z = -8300+10.7*t; bo = places.bore; x, y = bo(z); x += 70*np.sin(t/41); y += 45*np.sin(t/29); A = V(x, y, z); f = norm(V(*bo(z+80), z+80)-V(*bo(z), z)); g = K['gap'](b); zb = z-g; B = V(*bo(zb), zb)+V(20*sin(t*8), 70+14*sin(t*11), 0); fb = norm(A-B)
    a = np.radians(K['ang'](b)); d = K['d'](b); ze = z+np.cos(a)*d; c = V(*bo(ze), ze); eye = c+V(np.sign(np.sin(a))*abs(np.sin(a))**.5*200, 26*np.sin(t/50), 0); look = lambda f, r=0: rot(0, np.arctan2(-f[0], -f[2])*163)@rot(np.arctan2(f[1], np.hypot(f[0], f[2]))*163, 0, r)
    shake = 5*max(0, 1-(g-230)/250); lamp = B+look(fb)@V(-24, -239, -203)*.8; flick = 1+.08*sin(t*61)
    s.row(eye+V(shake*sin(t*170), shake*sin(t*233), 0), A*.75+B*.25 if abs(K['ang'](b)) < 90 else A+f*200, roll=.12*np.sin(t/37), light=8, fog=700, reach=1250*flick, lamp=lamp, sun=(0, -9000, 13000 if np.cos(a) > 0 else -13000), bright=42, dull=62, near=900, set=1, back=0, veil=v if v < 0 else 254*ease((b-13.6)/.33))
    s.axolotl(A, look(f, 40*np.sin(t/23)), t*1.7, full=True, more=6); s.boss(B, look(fb, 24*np.sin(t/19)), t, .8, more=-20, bite=.5+.5*sin(t*(18 if g > 450 else 36)))
    s.sprite('halo', lamp, 330); s.bubbles(A-f*120, t*2, 8, 160, 160)
def city(s, t, b, v, K={}):
    if not K: K.update(e=keys([(0, (0, -330, 900)), (1.6, (120, -60, 560)), (3.4, (-420, 60, 380)), (4.3, (-330, 30, 0)), (5.2, (-160, 40, -460)), (6.5, (0, -120, -560)), (7.8, (230, -140, -430)), (8.6, (330, -60, 0)), (9.5, (60, 40, 540)), (10.4, (-330, -20, 0)), (11.2, (-90, -120, -600)), (12, (0, -170, -900))], 14), l=keys([(0, 160), (2, 0), (6, 60), (10.4, 0), (11.2, 260), (12, 700)], 14), st=keys([(0, 1), (10, 1), (12, .5)]))
    z = 700+5.0*t; C = V(0, -10, z); eye = C+K['e'](b); eye[0] = np.clip(eye[0], -270, 270) if abs((eye[2] % 480)-240) < 150 else eye[0]
    tight = np.clip((np.hypot(eye[0], eye[2]-z)-120)/360, .6, 1); C2 = C-V(np.sign(eye[0])*300*(1-tight), 0, 0)       # they gather and make room when the eye goes by
    s.row(eye, C+V(0, 0, K['l'](b)), light=128, fog=800, sun=(7600, -12000, 7000 if eye[2] > z else -7000), bright=112, dull=150, near=760, set=2, back=2, veil=v if b > 1 else (254*(1-ease(b/.5)) if b > .06 else 254))
    for i, w in enumerate(('pink', 'blue', 'gold', 'plum')):
        a = t*3.1+i*256; p = C2+tight*V(150*sin(a), 70*sin(a*2)*.8-10, 120*sin(a+256)+[0, 60, -60, 20][i]); n = C2+tight*V(150*sin(a+9), 56*sin(a*2+18)-10, 120*sin(a+265)+[0, 60, -60, 20][i])+V(0, 0, 45); f = norm(n-p)
        s.put(f'SWIM_{w}_{int(t/5+i*2) % 4}', p, rot(0, np.arctan2(-f[0], -f[2])*163)@rot(np.arctan2(f[1], np.hypot(f[0], f[2]))*110, 0, 60*sin(a)))
    s.shoals(C+V(0, -120, 0), t, 2); s.bubbles(C, t, 9, 260)
def abyss(s, t, b, v, K={}):
    if not K: K.update(a=keys([(0, 0), (6, 300), (12, 520)], 16), d=keys([(0, 620), (3, 340), (5.6, 420), (6.6, 760), (9, 640), (10.5, 420), (12, 330)], 14), h=keys([(0, -300), (3, -40), (6, -60), (6.8, 90), (9, 40), (12, -30)], 14), k=keys([(0, 1500), (5.6, 1500), (7.4, 330), (12, 300)], 14), gem=keys([(0, 0), (9, 0), (9.6, 1), (12, 1)]))
    a = K['a'](b)*np.pi/512; A = V(30*np.sin(t/70), 60*np.sin(t/50)-20*(b > 6), 0); k = K['k'](b); kr = V(0, 60+k, 620); turned = ease((b-6)/.8); a = a*(1-turned)+(np.pi+.35*np.sin(t/130))*turned
    eye = A+V(np.sin(a)*K['d'](b), K['h'](b), np.cos(a)*K['d'](b)); J = [V(230*sin(i*205+t*.9), 560-(t*1.15+i*243) % 1200, 230*sin(i*205+t*.9+256)+(60 if b > 6 else 0)) for i in range(5)]; g = K['gem'](b); G = kr+V(0, -330, -160)+ease(g)*(A+V(0, 70, 90)-kr-V(0, -330, -160)); lamp = G if g > .02 else min(J, key=lambda p: np.linalg.norm(p-A)); reach = 700+70*sin(t*9) if g < .02 else 850
    s.row(eye, A*(1-.5*turned)+(kr+V(0, -140, 0))*.5*turned, light=10, fog=500, reach=reach, lamp=lamp, sun=(4000, -13000, -6000 if turned > .5 else 8000), bright=62, dull=70, set=3, near=3000, back=1, dim=-88, tilt=30, veil=v if b < 11.5 else 254*ease((b-11.5)/.42))
    f = norm(V(np.sin(a), 0, np.cos(a))) if b < 6 else V(0, 0, 1); s.axolotl(A, rot(0, np.arctan2(-f[0], -f[2])*163+50*np.sin(t/47))@rot(20*np.sin(t/33), 0, 30*np.sin(t/39)), t*.8, full=b < 6, more=16)
    for i, p in enumerate(J):
        if b < 6.8 or i < 2: s.put(f'JELLY_LITE_{round(1-np.cos(t*.09+i))}', p, rot(20*sin(t*4+i*200), t*2+i*200), .8+.12*(i % 3), more=44); s.sprite('halo', p+V(0, 6, 0), 210)
    if b > 5.4:
        s.put(f'KRAKEN_{round(1-np.cos(t*.05))}', kr, rot(0, 0, 14*sin(t*3)), more=30)
        for i in range(4): x = (-430, -230, 230, 430)[i]; s.put(f'ARM_SEA_{int(6*(1+sin(t*5+i*220))) % 13}', (x, 330+k*1.2+40*sin(t*4+i*300), 560-120*(i % 3 == 0)), rot(0, 512 if x > 0 else 0), more=24)
    if g > .02: s.put('GEM_2', G, rot(0, t*9), 1.5, more=100); s.sprite('halo', G, 260+60*sin(t*20))
    s.bubbles(A, t, 9, 330, 330)
def crystals(s, t, b, v):
    hold = [0, 2.8, 5.8, 8.8]; n = max(k for k in range(4) if b >= hold[k]); k = ease((b-hold[n]+(.45 if False else 0))/.5) if n else 1; name = f'CRYSTAL_{n}_{round(k*12)}' if n and k < 1 else f'CRYSTAL_{n}'
    a = .5*np.sin(t/170)+t/420; d = 610-70*np.sin(t/150); eye = V(np.sin(a)*d, -90*np.sin(t/120), np.cos(a)*d); beat = .5+.5*np.cos(b*8*np.pi); lamp = V(330*sin(t*5), -200*sin(t*3), 330*sin(t*5+256))
    s.row(eye, V(0, 0, 0), roll=.16*np.sin(t/110), light=60, fog=1500, reach=620, lamp=lamp, sun=(*(np.array([eye[0], -300, eye[2]])/np.linalg.norm([eye[0], 300, eye[2]])*15500),), bright=88, dull=112, set=-1, back=3, pan=t//5, veil=v if b > 1 else 254*(1-ease(b/.5)) if b > .06 else 254)
    s.put(name, (0, 0, 0), rot(t*1.7, t*2.3, t*.9), 1+.07*beat); s.sprite('halo', lamp, 200)
    for i in range(10): c = i*102.4+t*2.4; tilt = 180*sin(t*1.3); s.put(f'GEM_{i % 5}', (300*sin(c), tilt*sin(c+128)*.6, 300*sin(c+256)), rot(t*5, i*70+t*7), .8+.3*beat)
    for i, w in enumerate(('pink', 'blue', 'gold', 'plum')):
        c = i*256-t*3+60; s.put(f'SWIM_{w}_{int(t/4+i) % 4}', (215*sin(c), 120*sin(c*2+t), 215*sin(c+256)), rot(0, c+256+512)@rot(0, 0, 90), .62, more=20)
    for i in range(12): q = i*2749; s.sprite(f'SPARK_{i % 4}', V((q % 900)-450, ((q*7) % 700)-350, ((q*13) % 900)-450), 16+16*abs(sin(t*9+i*97)))
def feast(s, t, b, v, K={}):
    G = ('crab', 'puffer', 'star', 'octopus', 'cuttle', 'jelly')
    if not K: K.update(e=keys([(0, (0, -420, -1500)), (1.4, (0, 20, -720)), (2, (120, 90, -640)), (5, (-140, 60, -620)), (8, (0, 60, -640)), (8.6, (190, 110, -760)), (10, (-200, 0, -700)), (12, (0, 40, -620)), (13, (0, 60, -640)), (16, (0, 20, -780))], 12), y=keys([(0, 0), (12.2, 30), (13, -20), (16, -40)]))
    beat = b*4; up = abs(np.sin(beat*np.pi)); s.row(K['e'](b), (0, 80+K['y'](b), 0), light=70, fog=1300, reach=500, lamp=(0, -160, -200), sun=(6000, -11500, -9500), bright=100, dull=138, near=3000, set=4, back=4, veil=v)
    for i, w in enumerate(('blue', 'pink', 'gold', 'plum')):
        x = (-210, -72, 72, 210)[i]; sw = np.sin(beat*np.pi+i*1.57); p = V(x+24*sw, 188-34*abs(np.sin(beat*np.pi+(i % 2)*1.57)), 40-60*(i in (1, 2))+30*np.cos(beat*np.pi/2)); m = rot(0, 60*sw+(256*ease((b % 4-3.5)*2)*4 if b % 4 > 3.5 else 0), 34*sw)
        s.put(f'SWIM_{w}_{int(beat*2+i) % 4}', p, m)
    for i, w in enumerate(G):       # each comes to say hello, then stays behind
        a = b-2-i; far = V((-480, -330, -190, 190, 330, 480)[i], 130-46*abs(np.sin(beat*np.pi+i)), 330); near = V(0, 40, -330)
        if a < -.15: continue
        h = ease(min((a+.15)/.35, (1.05-a)/.3)); p = far+(near-far)*h+V(0, -60*np.sin(h*np.pi), 0); s.animal(w if h > .4 else w+'_lite', p, rot(0, 30*np.sin(beat*np.pi/2+i), 14*np.sin(beat*np.pi)), beat/2, .85+.15*h, more=10)
    if b > 7.7: r = ease((b-7.7)/.6); s.animal('kingcrab_lite', (0, 700-560*r-26*up, 560), rot(0, 0, 14*np.sin(beat*np.pi/2)), beat/2, 1, more=0)
    if b > 9.8: r = ease((b-9.8)/.7); s.boss((520, 600-560*r-20*up, 520), rot(0, 40, 20*np.sin(beat*np.pi/2)), t, .75, bite=.5+.5*np.sin(beat*np.pi), more=6, lite='_LITE')
    if b > 12: s.logo(t-12*BAR, -92)
    if b > 1.5:
        for j in range(2):      # fireworks
            q = b*1.1+j*.5; n = int(q); a = q-n; w = np.random.default_rng(n*7+j); c = V(w.uniform(-420, 420), w.uniform(-500, -400), 620)
            for i in range(9): e = i*.698+n; r = 50+130*(1-(1-a)**2.4); s.sprite(f'SPARK_{(n+j) % 4}', c+V(np.cos(e)*r*(1 if i % 2 else .6), np.sin(e)*r*(1 if i % 2 else .6)+90*a*a, 0), 70*(1-a)+8)
SCENES = [canyon, tunnel, city, abyss, crystals, feast]
def rows(names, sprites):
    s = Scene(names, sprites)
    for r in range(END//PACE):
        t = r*PACE; n = max(k for k in range(6) if t >= BARS[k]*BAR); u = t-BARS[n]*BAR; b = u/BAR; long = BARS[n+1]-BARS[n]
        cut = {0: (.35, .12), 1: (.2, .35), 2: (.3, .4), 3: (.4, .4), 4: (.3, .4), 5: (.4, .8)}[n]; SCENES[n](s, u, b, veil(b, long, *cut)); talk(s, n, b)
    return s
