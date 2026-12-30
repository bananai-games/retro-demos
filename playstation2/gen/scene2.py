"""The sea of clouds: by moonlight, in bubbles, through a shoal of silver; then the bubbles burst."""
from world import *; from scene1 import NIGHT, SEEN
BARS = 13; WORDS = [(1.2, 3.0, 'ABOVE THE CLOUDS'), (5.4, 7.2, 'A SHOAL OF SILVER'), (10.9, 12.0, 'POP!')]
WAVES = [wave(170, 3300, 14, 0, .35), wave(105, 1750, -32, 1.4, .4), wave(66, 1010, 52, 3, .45), wave(38, 620, -8, 5, .4)]; WAVES = [(h, a, b, c*.16, d, e) for h, a, b, c, d, e in WAVES]
SUN = norm(V(-.35, .55, .6)); WARM, COLD, HAZE = (206, 216, 250), (96, 106, 164), (104, 120, 186); BURST = [10.7, 10.95, 11.1, 11.3]; PLACES = [V(0, 20, 0), V(-300, 90, 120), V(310, 60, 150), V(20, 250, 260)]
WITH = [('jelly', V(-620, 190, -150), 1.5), ('puffer', V(600, 230, -80), 1.4), ('hunter', V(-330, -100, -330), 1.3), ('cuttle', V(380, -90, -260), 1.4)]; GONE = [10.8, 11.05, 11.2, 11.0]
def solids(S):
    r = np.random.default_rng(21); W = Way(LIT, 'silver'); m, o = Mesh(), Mesh()
    def fish(m, p, R, k, bend):
        B = [(0, 0, 15), (0, 5.5, 3), (2.4, 0, 3), (0, -5.5, 3), (-2.4, 0, 3), (bend*1.5, 0, -10), (bend*5, 6.5, -18), (bend*5, -6.5, -18)]; T = [(.5, .5), (.5, .02), (.5, .5), (.5, .98), (.5, .5), (.5, .5), (.6, .1), (.6, .9)]; I = [m.point(p+R@V(*b)*k, (255, 255, 255), t) for b, t in zip(B, T)]
        for a, b, c in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4), (5, 6, 7)): m.face(I[a], I[b], I[c], W)
    for _ in range(56):
        d = norm(r.normal(size=3))*r.uniform(.25, 1)**.6; p = d*V(230, 130, 330); R = rot(r.normal()*18, r.normal()*30, r.normal()*20); k = r.uniform(1.5, 2.5); s = r.choice([-1, 1]); q = p+r.normal(size=3)*14; fish(m, p, R, k, s); fish(o, q, R@rot(0, 26*s, 0), k, -s)
    S['SHOAL'], S['SHOAL~'] = m, o
def play(s, first=0, last=1 << 30):
    ang = keys([(0, 20), (1.5, 0), (3, -34), (4.5, -60), (6, -24), (7.4, 30), (8.6, 58), (10, 20), (11, 4), (13, 0)], 14); dist = keys([(0, 1900), (1.5, 1250), (3, 900), (4.5, 760), (6, 980), (7.4, 860), (8.6, 760), (10, 900), (11, 800), (13, 760)], 14); up = keys([(0, 520), (1.5, 260), (3, 150), (4.5, 60), (6, 240), (7.4, 40), (8.6, 110), (10, 170), (11, 150), (12, 300), (13, 420)], 14)
    r = np.random.default_rng(22); puffs = [(r.uniform(-1, 1), r.uniform(0, 1), r.uniform(.7, 1.4), r.uniform(-40, 130)) for _ in range(46)]
    for t in range(BARS*BAR):
        if not first <= t < last: continue
        b, w = t/BAR, t/60; high = 760-420*(1-ease(b/2.2)); dive = max(0, b-11.0)**2*330; C = V(140*np.sin(w*.3), high+40*np.sin(w*.8), -760*w); a = np.radians(ang(b)); eye = C+V(np.sin(a)*dist(b), up(b)-dive*.75, -np.cos(a)*dist(b)); see = C+V(0, 60-dive*.95, 120); eye[1] = max(eye[1], 260-900*ease((b-11.4)/1.2))
        s.row(eye, see, SUN, WARM, COLD, HAZE, (3000, 13000), .6, roll=.07*np.sin(w*.55), veil=max(255*(1-ease(b/.9)), 255*ease((b-12.25)/.6)), over=(150, 166, 210) if b < 6 else (18, 8, 10), drift=w*.012)
        s.sky('NIGHT'); s.put('STARS', eye, a=225); at = eye+SEEN*15000; s.put('MOON.', at, s.R.T, 78, 1, (120, 140, 220), 170); s.put('MOON', at, s.R.T, 19, 1, (236, 240, 255), 255)
        for i, (n, p, cut) in enumerate(zip(FRIENDS, PLACES, BURST)):
            q = max(0, b-cut)*1.867; p = C+p+V(30*np.sin(w*.9+i*2), 34*np.sin(w*1.2+i*1.7), 40*np.sin(w*.6+i)); fall = -520*q*q*.8-dive*.2
            if q == 0: floats(s, n, p, V(np.sin(w*.4+i)*.7, .1, -1 if (b*.23+i*.3) % 1 < .42 else 1), w, i, 1.0); s.bubble(p, 118, w+i, 'GREAT')
            else: scared(s, n, p+V(0, fall-60, 0), V(np.sin(q*4+i), 0, np.cos(q*4+i)), w, i)
            if 0 < q < .5: s.spot('*ring', p, 110+320*q, None, (220, 230, 255), 255*(1-q*2)); [s.spot('*soap', p+norm(V(np.cos(j*2.4), np.sin(j*1.7), np.sin(j*2.4)))*(110+420*q), 13+j % 5*4, None, (255, 255, 255), 255*(1-q*2)) for j in range(16)]
            if q == 0:
                c = LETTERS[(i*2+(i == 1)*3) % 7]
                for j in range(15): u = w-j*.045; o = C+PLACES[i]+V(30*np.sin(u*.9+i*2), 34*np.sin(u*1.2+i*1.7), 40*np.sin(u*.6+i))+V(140*(np.sin(u*.3)-np.sin(w*.3)), 0, 760*j*.045+95); s.spot('*glow', o, 66-3*j, None, c, 170*(1-j/15)*min(1, b))
        for i, ((n, p, k), cut) in enumerate(zip(WITH, GONE)):
            on = ease((b-1.2-i*.3)/1.4); q = max(0, b-cut)*1.867; o = C+p+V(0, -700*(1-on), -500*(1-on))+V(50*np.sin(w*.7+i), 44*np.sin(w*1.1+i*2), 60*np.sin(w*.5+i*3)); d = look(norm(V(.5*np.sin(w*.5+i*2), 0, 1)), roll=.3*np.sin(w+i)); fall = -520*q*q*.8-dive*.2
            v = o-eye; z = np.linalg.norm(v); o = eye+v/z*max(z, 780); who(s, n, o+V(0, fall, 0), d@rot(0, 0, 340*q), k, swing(w*6+i), 1200)
            if q == 0: s.bubble(o, 104*k, w+i, 'GREAT')
            elif q < .5: s.spot('*ring', o, 110+320*q, None, (220, 230, 255), 255*(1-q*2))
        come = ease((b-3.2)/2.2); part = ease((b-8.8)/1.8)          # the shoal comes from below, goes round them two ways, and leaves
        if come > 0 and part < 1:
            for i in range(44):
                f = 1 if i % 2 else -1; j = i//2; a = f*(w*.62+j*2*np.pi/22)+i*.13; R = (720 if f > 0 else 1080)*(1+1.6*part)+90*np.sin(i*2.1); h = (150 if f > 0 else -60)+190*np.sin(a*2+w*.4)+(i % 5-2)*46-1100*(1-ease(come*1.6-(j/22)*.6))+900*part; p = C+V(np.sin(a)*R, h, np.cos(a)*R*1.25); d = V(np.cos(a)*f*R, 380*np.cos(a*2+w*.4)*f, -np.sin(a)*f*R*1.25); np.linalg.norm(p-eye) > 640 and s.put('SHOAL', p, look(norm(d))@rot(0, 0, 80*np.sin(i)), 1.15, swing(w*13+i*1.3))
        for x, z, k, y in puffs:
            zz = eye[2]+1200-(eye[2]-z*6500) % 6500; xx = C[0]+np.sign(x)*(260+3300*abs(x)); d = np.linalg.norm(V(xx, 0, zz)-eye*V(1, 0, 1)); s.spot('*puff', V(xx, 150+y, zz), 620*k, 420*k, (190, 204, 250), 150*ease((d-350)/700)*ease((6400-d)/1500))
        for x, y, q in WORDS:
            if x <= b < y: s.say(q)
        s.mood(t=w, sea=1, cover=.85, waves=len(WAVES), tile=3.2, over_=LOOK['puffs'], under=LOOK['fluff'], deep=(92, 104, 168), sky=(196, 210, 255), glint=0, sun=SEEN, bloom=.34, a=dict(many=420, at=C+V(0, -700, 0), wide=1500, tall=2200, look=LOOK['soap'], speed=.05), b=dict(many=260, v=(0, 40, 300), box=2600, high=1700, w=5, h=5, look=LOOK['glow']+LIGHT, c=(110, 120, 128, 110), sway=60))
