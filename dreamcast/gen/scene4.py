"""The temple in the rock: one torch, and every shadow turns round it; and somebody has slept there for a long time."""
from places import *; from cast import *
SUN = norm(V(.2, .9, .3)); WARM, COLD, HAZE = (255, 190, 110), (44, 52, 84), (8, 10, 18); BARS = 15; SHADE = (58, 64, 98); GROUND = (40, 40, 60)
WORDS = [(1.6, 3.4, 'ONE TORCH'), (8.3, 9.9, 'IT WAS ASLEEP'), (12.2, 13.4, 'RUN!')]
WALL, FLOOR, ROCK = Way(CARVED | SHADED, 'glyphs', 'glyphs^'), Way(CARVED | SHADED, 'stones', 'stones^'), Way(CARVED | SHADED, 'rock', 'rock^')
WIDE, END = 900, -7600; HALL = [z for z in range(-500, -6200, -760)]; SEAT = V(0, 560, -7000)
WALK = keys([(0, (0, 0, 900)), (.8, (0, 0, 560)), (2, (-160, 0, -300)), (3.2, (150, 0, -1500)), (4.4, (-120, 0, -2700)), (5.6, (120, 0, -4000)), (6.8, (0, 0, -5400)), (7.6, (0, 0, -5800)), (9, (0, 0, -5780)), (10.4, (0, 0, -5600)), (11.4, (0, 0, -5000)), (12.2, (0, 0, -4000)), (13, (60, 0, -2700)), (14, (-60, 0, -1200)), (15.2, (0, 0, 500))], 7)
def slab(m, P, n, k, how, c=(255, 255, 255), size=330):
    """A flat piece in small ones, because the light changes from corner to corner; P: low left, low right, high left."""
    a, u, v = V(*P[0]), V(*P[1])-V(*P[0]), V(*P[2])-V(*P[0]); lu, lv = (max(1, round(np.linalg.norm(q)/size)) for q in (u, v)); q = norm(np.cross(u, v)); K = [[m.point(a+u*i/n+v*j/k, c, (i/n*lu, -j/k*lv), q) for i in range(n+1)] for j in range(k+1)]
    [m.four(x[i], x[i+1], y[i+1], y[i], how) for x, y in zip(K, K[1:]) for i in range(n)]
def column(x, z, r=84, h=1060, broken=False):
    m = Mesh(); h = h*(.42 if broken else 1); Y = [0, 60, 62, h*.5]+([h-70, h-64, h-20] if not broken else [h-30, h]); W = [1.45, 1.4, 1, .96]+([1, 1.4, 1.5] if not broken else [.98, .7]); N = 8; A = np.arange(N+1)*2*np.pi/N; K = [[m.point(V(x+np.cos(-a)*r*w, y, z+np.sin(-a)*r*w), (246, 236, 220), (j/N*2, -y/264), V(np.cos(-a), 0, np.sin(-a))) for j, a in enumerate(A)] for y, w in zip(Y, W)]
    [m.four(a[j], a[j+1], b[j+1], b[j], WALL if 1 < i < (4 if not broken else 5) else ROCK) for i, (a, b) in enumerate(zip(K, K[1:])) for j in range(N)]; v = [V(x+np.cos(a)*r*w, y, z+np.sin(a)*r*w) for y, w in ((4, 1.05), (h, 1.05)) for a in np.arange(8)*np.pi/4]
    F = [(j, (j+1) % 8, 8+(j+1) % 8) for j in range(8)]+[(j, 8+(j+1) % 8, 8+j) for j in range(8)]+[(0, j, j+1) for j in range(1, 7)]+[(8, 8+j, 9+j) for j in range(1, 7)]; return m, (v, F)
def stand(add):
    put = lambda m, h=None, long=0: add(m, h, long, lit=True, reach=3300)
    for z in range(1300, END, -700):
        for x in (-WIDE, 0): m = Mesh(); slab(m, [(x, 0, z), (x+WIDE, 0, z), (x, 0, z-700)], 4, 3, FLOOR, (240, 226, 206)); put(m)
        for f in (-1, 1):
            m = Mesh(); a, b = (z, z-700) if f < 0 else (z-700, z); slab(m, [(f*WIDE, 0, a), (f*WIDE, 0, b), (f*WIDE, 1180, a)], 3, 4, WALL, (232, 220, 206), 560); put(m)
            m = Mesh(); slab(m, [(f*WIDE, 1180, a), (f*WIDE, 1180, b), (0, 1640, a)], 2, 2, ROCK, (190, 186, 190), 420); put(m)
    for i, z in enumerate(HALL):
        for f in (-1, 1): put(*column(f*430, z, broken=(i, f) in ((2, 1), (5, -1))), 1500)
    for i, (x, z, w, h, d) in enumerate(((560, -2350, 150, 120, 110), (640, -2480, 90, 80, 120), (-600, -4500, 170, 90, 120), (-690, -900, 110, 140, 110), (700, 300, 130, 100, 130), (-640, -5900, 140, 150, 120), (620, -5600, 100, 90, 100))):
        m = Mesh(); a, b = V(x-w/2, 0, z-d/2), V(x+w/2, h, z+d/2); box(m, a, b, ROCK, (220, 214, 206), 1/200); put(m, block(a, b), 900)
    for i in range(3): m = Mesh(); k = 90*(i+1); a, b = V(-700+i*90, k-90, END), V(700-i*90, k, -6180-i*150); box(m, a, b, FLOOR, (236, 224, 208), 1/330, ('-z',)); put(m)
    m = Mesh(); slab(m, [(-WIDE, 0, END), (WIDE, 0, END), (-WIDE, 1640, END)], 8, 7, WALL, (230, 214, 200), 640); put(m); m = Mesh(); slab(m, [(WIDE, 0, 1300), (-WIDE, 0, 1300), (WIDE, 1640, 1300)], 6, 5, ROCK, (190, 190, 200), 640); put(m)
    for f in (-1, 1): m = Mesh(); a, b = V(f*560-120, 0, -7500), V(f*560+120, 900, -7260); box(m, a, b, WALL, (240, 228, 210), 1/280); put(m, block(a, b), 900)
def solids(S, G):
    for w in ('pink', 'blue', 'gold', 'plum'): fg.friend(S, w)
    fg.hulls(G); cast(S, G, 'star', 'urchin', 'hermit', 'octopus', 'crab'); giant(S); sprites(S); S['STICK'] = lathe([(3, -44), (5, 26), (9, 30), (8, 44), (2, 46)], 7, Way(LIT, 'planks')); m = Mesh(); box(m, (-1, -1, -1), (1, 1, 1), Way(CARVED | SHADED, 'rock', 'rock^'), k=.3); box(m, (-1, -1, -1), (1, -.99, 1), Way(CARVED | SHADED, 'rock', 'rock^'), k=.3, skip=('+y',)); S['STONE'] = m; G['STONE'] = block((-1, -1, -1), (1, 1, 1))
def sleepers(s, b, t, P, flame):
    """Starfish on the columns, urchins and hermit crabs by the wall: they wake as the torch comes near."""
    w = t/60
    for i, z in enumerate(HALL):
        for f in (-1, 1):
            if abs(z-flame[2]) > (1350 if b < 11 else 800): continue
            j = i*2+(f > 0); at = V(f*(430-90), 330+70*(j % 3), z)
            if j in (5, 10): at = V(f*(WIDE-16), 420, z+300)
            near = np.exp(-(np.linalg.norm(at-flame)/620)**2); at = at+V(0, 26*near*np.sin(w*3+j), 0); who(s, 'star', at, fg.facing((-f, 0, .02))@rot(0, 0, 60*j+90*near*np.sin(w*4+j)), .85, near*swing(w*9+j), 170)
            n = ('urchin', 'hermit', 'octopus', 'crab')[j % 4]; X = f*(610+130*near) if j % 4 != 2 else f*640; at = V(X, 60*.9+18*near*abs(np.sin(w*11+j)), z-330); who(s, n, at, fg.facing(norm((flame-at)*V(1, 0, 1))), .9, near*swing(w*10+j), 170, 300 if near > .55 else 0)
def play(s, boxes):
    cam = Eye([(0, 12), (1.2, 26), (2.2, 150), (3.2, 196), (4.4, 160), (5.6, 206), (6.8, 184), (7.8, 172), (8.8, 178), (10, 190), (11, 176), (12.6, 184), (14, 174), (15, 180)], [(0, 700), (1.2, 520), (2.2, 560), (4.4, 520), (5.6, 560), (6.8, 640), (7.8, 760), (9, 800), (10.4, 1050), (11.4, 900), (12.4, 680), (15, 720)], [(0, 210), (1.2, 130), (2.2, 230), (4.4, 130), (5.6, 260), (6.8, 130), (7.8, 60), (9, 60), (10.4, 110), (11.4, 190), (12.4, 130), (15, 110)], 12)
    r = np.random.default_rng(3); rocks = [(8.6+r.uniform(0, 5.4), r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(14, 46), i) for i in range(46)]; go = 0; last = WALK(0); lamp = None
    for t in range(BARS*BAR):
        b = t/BAR; w = t/60; P = WALK(b); step = P-last; last = P; go += np.linalg.norm(step); p = go/250*1024; run = np.linalg.norm(step) > .8; back = b > 9.6; D = norm(WALK(b+.06)-WALK(b-.06)) if run else V(0, 0, -1); wake = ease((b-7.95)/.35); rise = ease((b-9.0)/2.2); chase = max(0, b-11.0)
        if 7.6 < b < 11.1: D = V(0, 0, -1)
        shake = (np.exp(-max(0, b-8)*3)*(b > 8)+rise*(b < 11.2)*.6+(chase > 0)*abs(np.sin(b*np.pi*2))**6*.9)*12
        face = ease((b-7.0)/.8)*(1-ease((b-11.1)/.7)); C = P+V(0, 80, 0); C = C*(1-face*.55)+(SEAT+V(0, 150+280*rise, 0))*face*.55; eye = cam(b, P+V(0, 80, 0)); eye[0] = np.clip(eye[0], -WIDE+90, WIDE-90); eye[2] = min(eye[2], 1200); eye = eye+V(0, shake*np.sin(t*2.3), 0)
        for z in HALL:        # the eye goes round the columns
            for f in (-1, 1):
                q = eye[[0, 2]]-np.array([f*430, z]); n = np.linalg.norm(q)
                if n < 190: q = q/max(n, 1)*190; eye[0], eye[2] = f*430+q[0], z+q[1]
        R = fg.facing(D)@rot(30 if run else 0, 0, 20*fg.sn(p)*run); high = abs(fg.sn(p))*14*run; at = P+V(0, 61+high, 0); wave = 40*np.sin(w*2.1); up = 560 if 6.8 < b < 9.6 else 470
        hand = at+R@V(-44, 34, 20)+R@V(-14, 54, 10); flame = hand+V(0, 58, 0)+V(10*np.sin(w*3.1), 0, 8*np.sin(w*2.3)); flick = 1+.05*np.sin(w*23)+.04*np.sin(w*37+1); open_ = ease(b/1.4); warm = np.array(WARM)*(1.5*flick); warm = np.clip(warm, 0, 255); reach = (640+760*open_+1300*face+700*(b > 11)*min(1, chase))*flick
        s.row(eye, C, SUN, tuple(warm), SHADE, HAZE, (1900, 4700), .34, roll=.04*np.sin(b*1.3), veil=stage_of(b, BARS, .5, .4), drift=0, wind=1, lamp=(*flame, reach))
        fg.axolotl(s, at, R, t=t, legs=(200*fg.sn(p)*run, -200*fg.sn(p)*run), arms=(40*np.sin(w*5), 0), out=(up-60, 60+260*wake*(1-rise)), sun=1, shadow=0); s.put('STICK', hand+V(0, 12, 0), R@rot(16, 0, 20*np.sin(w*3)), 1.1, 1)
        sleepers(s, b, t, P, flame)
        for i in range(5): a = (w*1.7+i/5) % 1; s.spot('*spark', flame+V(6*np.sin(i*9+w*11), 4+52*a, 0), 26*(1-a)+8, 34*(1-a)+10, (255, 190-90*a, 70), 235*(1-a*.7), i+w)
        s.spot('*glow', flame+V(0, 10, 0), 170*flick, None, (255, 150, 60), 105)
        for i, (name, x, z) in enumerate((('blue', 130, 150), ('gold', -140, 210), ('plum', 20, 290))):
            q = b-.13*(i+1)*(1 if b < 11 else -.4); A = WALK(q)+V(x, 0, 60 if not (7.4 < b < 11.2) else 90); mv = np.linalg.norm(WALK(q+.02)-WALK(q-.02)) > 3; k = p+i*250; A = A+V(0, 0, -260*(chase > 0)*min(1, chase)*0); fear = wake*(b < 11.3); fg.axolotl(s, A+V(0, 55+abs(fg.sn(k))*13*mv+fear*4*abs(np.sin(w*21+i)), 0), fg.facing(D)@rot(30*mv, 0, 20*fg.sn(k)*mv), name, .9, t+i*20, legs=(200*fg.sn(k)*mv, -200*fg.sn(k)*mv), out=(60+230*fear, 60+230*fear), arms=(-210*fg.sn(k)*mv, 210*fg.sn(k)*mv), sun=1, shadow=900 if name != 'plum' or b > 7 else 0, far_at=210)
        # the giant: a statue on its seat, then not
        run_z = np.interp(chase, [0, .4, 1.2, 2, 3, 4.2], [0, 200, 1650, 3050, 4650, 6350]); g = chase*4*np.pi/2; sway = np.sin(g*2) if chase > 0 else 0; size = 6.6; sit = 1-rise; A = SEAT+V(0, -150*sit+12*np.sin(w*1.2)*wake+(abs(sway)*60 if chase > 0 else 0)-60, run_z+160*rise); lean = 60*np.clip(chase, 0, 1)
        tilt = -70*(1-wake)*1.0; R = rot(lean+20*sit-0*tilt, 0, 26*sway); giant_at(s, A, R, size, t*.25*wake, look=(0, -.4), awake=wake*(1-.9*(abs(b-8.75) < .035)), legs=(230*sit+230*sway, 230*sit-230*sway), arms=(150*sit-130*sway, 150*sit+130*sway), out=(40+300*rise*(1-min(1, chase))+120*min(1, chase),)*2, flutter=.3*wake, sun=1, shadow=1000 if 5 < b < 11.4 else 0, far=6000 if b < 12 else 900)
        for t0, x, z, k, i in rocks:          # what comes down as it stands up
            q = (b-t0)*1.867
            if q > 0: at0 = (P if t0 > 11 else V(0, 0, -5900)); X, Z = x*640, at0[2]+z*900+(200 if t0 > 11 else 0); X, Z = x*640, (WALK(t0)[2] if t0 > 11 else -5900)+z*800; y = max(k, 1300-1500*q*q); np.linalg.norm(V(X, y, Z)-eye) < (2000 if t0 < 11 else 1300) and s.put('STONE', V(X, y, Z), rot(q*600*(y > k), i*90, 0), k, 1, (225, 216, 206)); np.linalg.norm(V(X, y, Z)-eye) < 750 and b < 11 and s.shadow('STONE', V(X, y, Z), rot(q*600*(y > k), i*90, 0), k, 700)
            if q > .92 and q < 1.7: a = (q-.92)/.78; s.spot('*foam', V(X, 30+60*a, Z), 60+150*a, None, (150, 120, 90), 120*(1-a))
        for i in range(22): q = V(((i*733) % 1500)-750, ((i*421+t*(.3+i % 3*.2)) % 700)+30, ((i*577) % 1800)-900)+V(0, 0, P[2]); n = np.linalg.norm(q-flame); s.spot('*spark', q, 5+i % 3*2, None, (255, 190, 110), 200*np.exp(-n/420))
        for x, y, q in WORDS:
            if x <= b < y: s.say(q)
