"""The army on the beach: hundreds that march on four, the kraken behind them, and a battle of bubbles."""
from world import *
BARS = 15; WORDS = [(1.0, 2.8, 'THREE HUNDRED AGAINST FOUR'), (5.5, 7.0, 'AND THE KRAKEN'), (8.1, 9.3, 'CHARGE!'), (10.2, 12.0, 'BUBBLES!')]
WAVES = [wave(26, 1300, 180, 0, .8), wave(15, 640, 150, 1.3, .8), wave(8, 330, 214, 4, .8), wave(4, 170, 170, 2, .7)]
SUN = norm(V(.45, .5, .55)); WARM, COLD, HAZE = (226, 170, 170), (108, 98, 152), (206, 142, 168); DAY = [(-90, (70, 60, 110)), (0, (236, 156, 156)), (5, (206, 134, 170)), (16, (130, 100, 176)), (38, (62, 64, 142)), (90, (24, 28, 86))]
LINES, ROWS = 20, 15; dunes = old.noise(64, 501, 1.9)
def high(x, z): k = np.clip((700-z)/900, 0, 1.0); u, v = (x/5200*64) % 64, (z/5200*64) % 64; i, j = int(u), int(v); f, g = u-i, v-j; q = lambda a, b: dunes[b % 64, a % 64]; n = (q(i, j)*(1-f)+q(i+1, j)*f)*(1-g)+(q(i, j+1)*(1-f)+q(i+1, j+1)*f)*g; far = np.clip((-z-4200)/2600, 0, 1); return -70+215*k+(16+240*far)*n*k+520*far*far
def solids(S):
    S['PINK'] = dome(bright(DAY), norm(V(.3, .05, 1)), (510, 412, 320), .8, 6); how = Way(LIT, 'sandy'); play.land = []
    for x in range(-3600, 3600, 900):
        for z in range(-6300, 900, 900): c, m = ground(high, x, x+900, z, z+900, 10 if z > -3600 else 7, how, lambda x, z: mix((172, 150, 142), (110, 96, 108), np.clip((z-300)/160, 0, 1)), 1/360); n = f'LAND{len(play.land)}'; S[n] = m; play.land.append((n, c))
def play(s, first=0, last=1 << 30):
    r = np.random.default_rng(51); land = [(f'LAND{i}', V(x+450, 0, z+450)) for i, (x, z) in enumerate((x, z) for x in range(-3600, 3600, 900) for z in range(-6300, 900, 900))]; army = [(ENEMIES[(i//4*2+j//4*5) % 9], (i-LINES/2+.5)*165+r.uniform(-16, 16)+(82 if j % 2 else 0), -j*175+r.uniform(-14, 14), r.uniform(0, 1), r.uniform(0, 1)) for j in range(ROWS) for i in range(LINES)]
    ang = keys([(0, 186), (1.6, 176), (3.2, 150), (4.4, 60), (5.2, 6), (6.6, -14), (7.6, 40), (8.3, 150), (9.2, 170), (10.2, 146), (11.4, 100), (12.6, 40), (14, 14), (15, 6)], 13); dist = keys([(0, 1500), (1.6, 900), (3.2, 760), (4.4, 700), (5.2, 900), (6.6, 1000), (7.6, 900), (8.3, 700), (9.2, 760), (10.2, 900), (11.4, 1150), (12.6, 1300), (15, 1600)], 13); up = keys([(0, 760), (1.6, 330), (3.2, 170), (4.4, 130), (5.2, 120), (6.6, 200), (7.6, 260), (8.3, 210), (9.2, 170), (10.2, 230), (11.4, 330), (12.6, 200), (15, 330)], 13); aim = keys([(0, 60), (3, 120), (5.2, 300), (6.6, 330), (8, 130), (9.6, 160), (11, 420), (12.6, 520), (15, 700)], 13); front = keys([(0, -2300), (3, -1500), (6.4, -900), (8.1, -860), (8.5, -800), (9.7, -230), (10.6, -40), (15, 60)], 9)
    for t in range(BARS*BAR):
        if not first <= t < last: continue
        b, w = t/BAR, t/60; H0 = high(0, 60); C = V(0, H0, 60); a = np.radians(ang(b)); eye = C+V(np.sin(a)*dist(b), up(b), -np.cos(a)*dist(b)); eye[1] = max(eye[1], high(eye[0], eye[2])+80, 90); deep = -900*ease((b-3)/2)*0; see = C+V(0, aim(b), -260*(1-ease((b-4)/1.0))+0*deep-240*ease((b-7.4)/.8)*(1-ease((b-12)/1.5))); quake = 9*np.exp(-max(0, b-5.0)*3)*(b > 5)+4*(8.2 < b < 9.8); see = see+V(np.sin(w*47), np.sin(w*41+1), 0)*quake
        s.row(eye, see, SUN, WARM, COLD, HAZE, (2600, 9500), .6, roll=.02*np.sin(w*.8), veil=max(255*(1-ease(b/.7)), 255*ease((b-14.35)/.6)), over=(214, 206, 236) if b < 7 else (255, 236, 214), drift=w*.01)
        s.sky('PINK'); at = eye+norm(V(.3, .02, 1))*15000; s.put('SUN.', at, s.R.T, 90, 1, (255, 170, 120), 150)
        for n, c in land: s.put(n, c)
        z0 = front(b); charge = ease((b-8.2)/.4); stop = ease((b-6.2)/.4)*(1-charge)
        for i, (n, x, z, p1, p2) in enumerate(army):
            Z = z0+z*(1-.25*charge); X = x*(1-.22*charge*np.exp(z/900)); caught = 9.35+(-z/2600)*2.4+p1*.9+abs(x)/4000; q = (b-caught)*1.867; g = high(X, Z); f = w*(9+5*charge)+(p1*6.28 if b > 8 else (i//LINES)*1.6); hop_ = abs(np.sin(f))*(26+30*charge)*(1-.6*stop); d = flat(V(-X*.35*charge, 0, 700)); R = look(d, roll=.14*np.sin(f))
            if q <= 0: P = V(X, g+60+hop_, Z); size = 1.
            else: P = V(X+90*np.sin(w*.7+p1*9), g+60+(150+90*p2)*q*ease(q/1.2)+26*np.sin(w*1.6+p2*9), Z+70*np.sin(w*.6+p2*7)-30*q); R = R@rot(200*np.sin(w*.9+p1*6), 300*np.sin(w*.5+p2*6), 160*np.sin(w*.8+p1*4)); size = 1.
            if not s.seen(P, 110): continue
            z = np.linalg.norm(P-eye)
            if z < (190 if q <= 0 else 330): continue
            name = n if z < 380 else n+'.' if z < 600 else n+':'; s.put(name, P, R, size, swing(f*1.0+p1), c=(255, 255, 255)); q <= 0 and z < 1500 and s.blob(V(X, 0, Z), 1, 90, g+3)
            if q > 0: s.bubble(P, 100*ease(q/.35), w+i) if z < 560 else s.spot('*soap', P, 100*ease(q/.35), None, (255, 255, 255), 255)
            elif -.32 < q: e = 1+q/.32; o = C+V((i % 4-1.5)*110, 90, -60); s.spot('*soap', o+(P-o)*e+V(0, 160*4*e*(1-e)*.6, 0), 30+50*e)
        for j, (n, x, y, z, k) in enumerate((('kingcrab', -330, 118, -420, 2.1), ('boss', 420, 250, -460, 1.9))):         # their captains
            Z = z0*(.85)+z*.4; q = (b-10.7-j*.25)*1.867; P = V(x, high(x, Z)+y+(20*abs(np.sin(w*8))*(1-stop) if n == 'kingcrab' else 24*np.sin(w*2)), Z)
            if q > 0: P = P+V(0, 230*q*ease(q), -70*q)
            if np.linalg.norm(P-eye) > 420: who(s, n, P, look(flat(V(-x*.4, 0, 700)))@rot(0, 0, 60*np.sin(w*6)*(q <= 0)+240*max(0, q)*.3), k, swing(w*10), 800); q > 0 and s.bubble(P, (260 if j == 0 else 250)*ease(q/.4), w, 'GREAT')
        for i, n in enumerate(FRIENDS):
            x = (-165, -55, 55, 165)[i]; p = V(x, high(x, 60+20*(i % 2)), 60+20*(i % 2)); kr = ease((b-5.0)/.3)*(1-ease((b-7.2)/.4)); blow = 9.0 < b < 12.2; up_ = ease((b-12.6-i*.12)/1.6)
            if up_ > 0: P = p+V(30*np.sin(w+i), 60+430*up_*(1+.2*(i % 2)), -60*up_); floats(s, n, P, flat(eye-P), w, i); s.bubble(P, 116*min(1, up_*5), w+i, 'GREAT')
            elif kr > .5 or 8.2 < b < 9.0: scared(s, n, p, V(np.sin(i)*.3, 0, 1 if kr > .5 else -1), w, i, blob=110)
            elif blow: q = w*7+i; fg.axolotl(s, p+V(0, 60+22*abs(np.sin(q)), 0), look(flat(V(.5*np.sin(w*2.2+i*1.6), 0, -1)))@rot(30*np.sin(q)), n, 1, t+i*9, legs=(20, -20), arms=(250+40*np.sin(q*2), 250-40*np.sin(q*2)), out=(-10, -10), flutter=1.6, far_at=900); s.blob(p, 1, 110, p[1])
            else: runs(s, n, p, V(.35*np.sin(w*.9+i*2), 0, -1), w, i, fast=.25, up=.1, blob=110, far=700) if b < 12 else cheers(s, n, p, V(0, 0, -1), w, i, blob=110)
        if b > 4.6:
            rise = ease((b-4.7)/1.0); play_ = ease((b-9.6)/.8); K = V(60*np.sin(w*.4), -900+1190*rise+30*np.sin(w*1.6)+60*abs(np.sin(w*3.4))*play_, 1900); R = look(norm((C if b < 9 else eye)*V(1, 0, 1)+V(0, 160, 0)-K*V(1, 1, 1)+V(0, 120, 0)), roll=.06*np.sin(w*1.7)+.14*np.sin(w*3.4)*play_)
            for p in kraken(s, K, R, 6.4, w*(1+.5*play_), -40, 480, .5-.1*play_, .42+.2*play_, 3.0, rise=rise): q = (w*.9+p[0]*.01) % 1; s.spot('*foam', V(p[0], 24, p[2]), 170+200*q, 70+50*q, (236, 214, 230), 190*(1-q)*rise)
        for i in range(12): q = (w*.22+i*.31) % 1; x = -2600+i*470; s.spot('*foam', V(x+60*np.sin(i), 8, 440-40*np.sin(q*3.14)), 330, 26, (255, 240, 240), 130*np.sin(q*3.14))
        for x, y, q in WORDS:
            if x <= b < y: s.say(q)
        many = 2600*ease((b-9.2)/1.4); s.mood(t=w, sea=1, foam=.9, waves=len(WAVES), deep=(70, 66, 130), sky=(240, 170, 190), glint=.8, sun=norm(V(.3, .1, 1)), bloom=.34, a=dict(many=many, at=(0, -20, -500 if b < 11.5 else -300), wide=1500, tall=1700, look=LOOK['soap'], speed=.12), b=dict(many=300, v=(260, 20, 60), box=1700, high=700, w=4, h=4, look=LOOK['glow'], c=(128, 110, 100, 60), sway=30))
