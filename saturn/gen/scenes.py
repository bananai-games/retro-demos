"""The six scenes, bar by bar. In all of them the plane, sea or floor or clouds, is at height 0, and up is less."""
import numpy as np
from stage import *
BARS = [0, 12, 24, 36, 50, 62, 78]; END = BARS[-1]*BAR
# each: where the sun stands from the eye, where the light comes from, how bright what it misses, where the haze is all, the sea's waves, the haze on it, strokes of light on it, the horizon's line in the sky's picture
LOOK = [dict(sun=(700, -430, 5200), lit=(700, -950, -520), base=.34, fog=5200, wave=8, haze=5, glow=56, line=190), dict(sun=(0, -4000, 3000), lit=(300, -1500, -500), base=.42, fog=2600, wave=10, haze=8, glow=0, line=60), dict(sun=(0, -4000, 3000), lit=(500, -1200, -700), base=.42, fog=4200, wave=0, haze=6, glow=0, line=170),
    dict(sun=(-900, -900, 5200), lit=(-700, -900, -700), base=.32, fog=4200, wave=26, haze=4, glow=30, line=190), dict(sun=(600, -300, 5200), lit=(700, -900, -700), base=.36, fog=9000, wave=0, haze=5, glow=0, line=190), dict(sun=(-900, -1100, 5200), lit=(-300, -900, -900), base=.38, fog=7000, wave=6, haze=4, glow=46, line=190)]
SAY = [[(.5, 2.1, 'BANANAI PRESENTS'), (2.7, 4.3, 'A SEGA SATURN OF 1994'), (5.0, 6.3, 'SOMETHING IS BELOW')], [(1, 2.8, 'UNDER THE SURFACE'), (5, 6.8, 'TWO PROCESSORS'), (8.4, 10.2, 'STILL HERE')], [(1, 2.8, 'THE DROWNED CITY'), (4, 5.8, 'FOUR FRIENDS'), (7.4, 9.2, 'A FLOOR LIKE A MIRROR')], [(1, 2.8, 'THE STORM'), (6.6, 8.2, 'THE KRAKEN'), (10.2, 11.8, 'A PRESENT?')], [(1, 2.8, 'ABOVE THE CLOUDS'), (4.4, 6, 'EVERY CORNER TURNED'), (7.6, 9.2, 'NO VIDEO')],
    [(.8, 1.9, 'THE FEAST'), (2.1, 2.9, 'CRAB'), (3.1, 3.9, 'PUFFER'), (4.1, 4.9, 'STARFISH'), (5.1, 5.9, 'OCTOPUS'), (6.1, 6.9, 'CUTTLEFISH'), (7.1, 7.9, 'JELLYFISH'), (8.3, 9.3, 'AND THE KING'), (9.7, 11, 'CODE PICTURES MUSIC'), (11.2, 12.4, 'MADE WITH CLAUDE'), (12.8, 14, 'PLAY AXO NEON ON'), (14.1, 15.6, 'BANANAI.GAMES')]]
FRIENDS = ('pink', 'blue', 'gold', 'plum')
def veil(b, long, first=.45, last=.45): return -255*max(1-ease((b-.08)/first), ease((b-(long-.12-last))/last))
def facing(f): return rot(0, np.arctan2(-f[0], -f[2])*163)@rot(np.arctan2(f[1], np.hypot(f[0], f[2]))*150)
def logo(s, b, t, at, size, high, step, wet=True):
    for i in range(7):
        q = (b-i*.1)/.7
        if q <= 0: continue
        e = 1-(1-min(1, q))**3+.10*np.sin(min(1, q)*np.pi); p = V(at[0]+(i-3)*step+(step*.2 if i > 2 else -step*.22), 80-high*e+7*sin(t*7+i*90), at[2]); s.put('LETTER_%d' % i, p, rot(0, (1-min(1, q))*300+46*sin(t*5+i*60)), size, wet=wet and e < .75)
        if wet: s.splash(p, b-.05-i*.1, 7, 40+i, 40, 110)
def dusk(s):
    ang = keys([(0, 8), (1.6, -6), (3.0, -30), (4.4, 26), (5.6, 10), (7.2, -8), (8.4, 0), (12, 0)], 16); dist = keys([(0, 420), (1.6, 360), (3, 290), (4.4, 250), (5.6, 330), (6.6, 520), (7.6, 600), (8.4, 640), (12, 690)], 14); up = keys([(0, -150), (1.6, -74), (3, -110), (4.4, -170), (5.6, -230), (6.6, -120), (7.8, -84), (12, -100)], 14); see = keys([(0, -60), (1.6, -80), (3, -120), (4.4, -120), (5.6, -40), (6.6, -190), (7.8, -190), (12, -205)], 14)
    tall = keys([(0, 120), (1.2, 120), (1.75, -190), (2.35, 60), (2.9, -215), (3.7, -120), (5, -150), (6.2, -130), (6.8, -210), (7.6, -120), (12, -118)], 4); side = keys([(0, 30), (2, -30), (3.4, 40), (5, -40), (6.2, -60), (7.2, -215), (12, -225)], 14); go = keys([(0, 17), (6.4, 17), (7.3, 1), (12, .5)], 10); G = keys([(0, 420), (4.6, 420), (5.4, 200), (6.4, 210), (6.75, -330), (7.15, -110), (7.7, -40), (8.2, -96), (12, -88)], 3); z = 6500.
    for k in range(-1, 7):
        q = k*1250+300
        if not -900 < q < 700: s.still(f'ARCH_{k % 3}', (60*np.sin(k*2.1), 0, q), wet=True, mirror=True)
    for k in range(-4, 27): s.still(f'STACK_{k % 3}', ((1 if k % 2 else -1)*(620+170*((k*7) % 5)), 0, k*430+90*(k % 3)), rot(0, k*300 % 1024), far=4300, mirror=k % 2 == 0)
    for r in range(12*BAR//PACE):
        t = r*PACE; b = t/BAR; z -= 2*go(b); a = np.radians(ang(b)); y = tall(b); dy = tall(b+.04)-y; A = V(side(b), y+6*sin(t*6), z); C = V(side(b)*.5*(1-ease(b-6)), 0, z); d = dist(b); hit = 7*max(0, 1-abs(b-6.75)/.5); eye = C+V(np.sin(a)*d, up(b)+hit*sin(t*190), -np.cos(a)*d); S = eye+V(*LOOK[0]['sun'])
        s.row(eye, V(C[0], see(b), z+60), roll=.05*np.sin(t/70), veil=veil(b, 12)); s.sprite('sun', S, 1500, sky=2); s.sprite('halo', S, 5200, 4400, sky=1); s.friend(A, rot(-float(np.clip(dy*1.7, -90, 90)), 60*np.sin(t/60)-ang(b)*1.2, 50*np.sin(t/37)), t*1.3, wet=y > -90, mirror=y < -40)
        for hop, n in ((1.38, 1), (2.17, 2), (2.55, 3)): s.splash((side(hop), 0, z), b-hop, 26, n, 90, 130)
        if -90 < y < 60: s.foam(A, 170)
        if b > 4.6:
            g = G(b); gz = z+330+(0 if b < 6.3 else 40*ease((b-6.3)*2)); dg = G(b+.03)-g; gx = 90*np.sin(t/50)*(1-ease((b-5.9)/.5)); g += 9*np.sin(t/24)*(b > 7.5); bite = .5+.5*sin(t*30) if 6.45 < b < 7.4 else .35+.35*sin(t*9); s.put('BOSS_0', (gx, g, gz), rot(float(np.clip(-dg*1.3, -70, 90)), 30*np.sin(t/43), 24*np.sin(t/31)), wet=True, to=bite)
            s.splash((gx, 0, gz), b-6.5, 64, 9, 330, 420); s.splash((gx, 0, gz), b-7.0, 50, 12, 380, 200)
            if g < 180 and b > 6.45: [s.foam((gx+(k-2)*125, 0, gz-230+abs(k-2)*50+10*np.sin(t/9+k)), 230) for k in range(5)]
        if b > 8.2: logo(s, b-8.2, t, (0, 0, z-20), 1.18, 398, 72)
def under(s):
    """Under the surface: it is the plane, seen from below."""
    for k in range(26): s.still(f'STACK_{k % 3}', ((1 if k % 2 else -1)*(330+150*((k*5) % 4)), 900, k*330-1200), rot(0, k*370 % 1024), 1.5, far=2700)
    for k in range(22): s.still(f'CORAL_{k % 3}', ((1 if k % 3 else -1)*(160+90*((k*3) % 5)), 720, k*360-1000), rot(0, k*210 % 1024), 1.4, far=2100)
    ang = keys([(0, 0), (2.5, 25), (5, -28), (7, -10), (8.2, 14), (10, -16), (12, 0)], 16); dist = keys([(0, 330), (3, 270), (6, 330), (8.5, 380), (12, 420)], 14); up = keys([(0, -30), (1.6, -150), (3.4, -190), (5, 60), (6.4, -130), (8, 20), (10, 70), (12, 130)], 14)
    for r in range(12*BAR//PACE):
        t = r*PACE; b = t/BAR; z = 6200-12.5*t*.5; A = V(70*np.sin(t/85), 400-230*ease(b/2.5)*(1-.6*ease((b-9)/3))+60*np.sin(t/70), z); n = V(70*np.sin((t+6)/85), 0, z-37); a = np.radians(ang(b)); d = dist(b); eye = A+V(np.sin(a)*d, up(b), -np.cos(a)*d); eye[1] = max(40, eye[1])
        s.row(eye, A+V(0, -20-50*np.cos(t/160), 0), roll=.08*np.sin(t/80), veil=veil(b, 12)); s.friend(A, facing(n*[1, 0, 1]-A*[1, 0, 1])@rot(24*np.sin(t/40), 0, 60*np.sin(t/57)), t*1.2)
        for i in range(5): q = t*4.4+i*700; s.put(f'SHOAL_{i % 3}_0', ((270 if i & 1 else -290)+50*np.sin(t/50+i), 250+(i*97 % 230)+30*np.sin(t/60+i*2), z+1500-q % 2900), rot(0, 40*np.sin(t/50+i)), to=.5+.5*sin(t*40+i*300))
        for i in range(3): p = V((-300, 260, -120)[i]+40*np.sin(t/60+i), 330-(t*.35+i*160) % 400+120, z+(500, 900, 1300)[i]-(t*2.1+i*300) % 1500); s.put('JELLY_0', p, rot(20*np.sin(t/50+i), t+i*300), 1.1, to=.5-.5*np.cos(t*.09+i*2))
        if b > 7.4: h = ease((b-7.4)/1.5); s.put('BOSS_0', (120*np.sin(t/64), 470-190*h, z+1700-980*h-160*ease((b-11)/1)), rot(12*np.sin(t/30), 30*np.sin(t/47), 20*np.sin(t/38)), to=.5+.5*sin(t*16))
        s.cloud('bubble', A, 2, t*4, 16, 260, 260, 3)
def city(s):
    for k in range(14):
        for x in (-1, 1): s.still('COLUMN_1' if (k*5+x) % 7 == 2 else 'COLUMN_0', (x*350, 0, k*480), far=2500, mirror=True)
        if k % 3 == 1: s.still('LINTEL', (0, 0, k*480), far=2500, mirror=True)
        for x in (-1, 1): s.still(f'WEED_{k % 2}', (x*(520+70*(k*3 % 4)), 0, k*480+170), rot(0, k*200), 1.3, far=1500); s.still(f'CORAL_{(k+x) % 3}', (x*(640+50*(k*5 % 4)), 0, k*480+320), rot(0, k*140), far=1500)
    s.still('TEMPLE', (0, 0, 7000), far=4600)
    e = keys([(0, (0, -420, 900)), (1.6, (120, -150, 560)), (3.4, (-300, -60, 420)), (4.4, (-300, -110, 0)), (5.4, (-160, -170, -470)), (6.8, (0, -300, -600)), (8, (240, -90, -420)), (8.8, (300, -70, 0)), (9.6, (90, -60, 560)), (10.4, (-280, -90, 260)), (11.1, (-90, -190, -600)), (12, (0, -260, -900))], 14); l = keys([(0, 160), (2, 0), (6, 60), (10.4, 0), (11.2, 260), (12, 700)], 14)
    for r in range(12*BAR//PACE):
        t = r*PACE; b = t/BAR; z = 700+4.3*t; C = V(0, -150, z); E = e(b); eye = V(np.clip(E[0], -160, 160), E[1], z+E[2]); q = np.clip((np.hypot(E[0], E[2])-120)/360, .6, 1); c = C-V(np.sign(E[0])*390*(1-q), 0, 0); s.row(eye, C+V(0, 0, l(b)), veil=veil(b, 12))
        for i, w in enumerate(FRIENDS): a = t*3.1+i*256; P = lambda a: V(150*sin(a), 60*sin(a*2)-6, 120*sin(a+256)+[0, 60, -60, 20][i]); p = c+q*P(a); s.friend(p, facing(q*(P(a+9)-P(a))+V(0, 0, 40))@rot(0, 0, 60*sin(a)), t*1.4+i*77, w, mirror=True)
        for i in range(3): u = t*2.4+i*900; s.put(f'SHOAL_{i}_0', ((210 if i & 1 else -200), -330+40*np.sin(t/50+i), z+1500-u % 2600), rot(0, 0), to=.5+.5*sin(t*40+i*300))
        s.cloud('bubble', C, 2, t*3, 12, 300, 240, 5)
def storm(s):
    for k in range(14): a = k*.4488; s.still(f'STACK_{k % 3}', (2100*np.sin(a), 0, 2100*np.cos(a)), rot(0, k*300), 1.7, wet=False)
    ang = keys([(0, -20), (3, 24), (6, -14), (8, 16), (10.5, -12), (14, 10)], 18); d = keys([(0, 900), (2, 520), (5.4, 470), (6.6, 880), (9.6, 760), (11, 560), (14, 620)], 14); up = keys([(0, -260), (2, -90), (5.4, -110), (6.8, -90), (9, -210), (11, -170), (14, -260)], 14); K = keys([(0, 900), (5.6, 900), (6.6, -40), (7, 40), (14, 30)], 6); gem = keys([(0, 0), (9.7, 0), (10.4, 1), (14, 1)], 6); FLASH = (1.5, 4.0, 5.95, 6.5, 8.02, 9.5)
    for r in range(14*BAR//PACE):
        t = r*PACE; b = t/BAR; hop = (b*1.0) % 1; low = ease((b-6.2)/.6); y = (-190*np.sin(np.pi*min(1, hop/.8))+50*(hop > .8)*np.sin((hop-.8)*5*np.pi)+30)*(1-low)+low*(-150-30*np.sin(t/30)); A = V(120*np.sin(t/120)-190*low, y, 0-60*low); g = gem(b); lift = ease((b-12.3)/1.5)
        A += (V(0, -210, -40)-A)*ease((b-10)/1)*1.0; A[1] -= 620*lift; a = np.radians(ang(b)); eye = V(np.sin(a)*d(b), up(b)-430*lift, -np.cos(a)*d(b)); f = max([0]+[max(0, 1-(b-q)*9) if q <= b else 0 for q in FLASH]+[max(0, .6-(b-q-.1)*9) if q+.1 <= b else 0 for q in FLASH]); k = K(b)+12*np.sin(t/26); S = eye+V(*LOOK[3]['sun'])
        s.row(eye, V(0, -150*low-60-430*lift, 120*low), roll=.09*np.sin(t/42), veil=min(0, veil(b, 14, .45, .6)) if f == 0 else 150*f, base=.32+.35*f); s.friend(A, rot(-60*np.cos(np.pi*hop)*(1-low), 50*np.sin(t/50), 60*np.sin(t/33)), t*1.5, wet=y > -90 and lift == 0, mirror=y < -40)
        if low < 1: s.splash(A, hop*1.0-.02, 22, int(b)+3, 90, 130); s.splash(A, hop-.76 if hop > .76 else 0, 22, int(b)+30, 110, 110)
        if b > 5.2:
            s.put('KRAKEN_0', (0, k-150, 420), rot(20*np.sin(t/40), 20*np.sin(t/61), 16*np.sin(t/37)), 1, wet=True, to=.5-.5*np.cos(t*.05))
            for i in range(6): x = (-560, -400, -270, 270, 400, 560)[i]; s.put('SEAARM_0', (x, k*.9+150+30*sin(t*3+i*300), (420, 240, 520, 520, 240, 420)[i]), rot(0, 512 if x > 0 else 0), wet=True, to=.5+.5*sin(t*4+i*190))
            s.splash((0, 0, 420), b-6.05, 64, 5, 420, 420); s.splash((0, 0, 420), b-6.5, 60, 6, 520, 260)
            if b > 6.1: [s.foam(((i-2.5)*170, 0, 230+abs(i-2.5)*50), 260) for i in range(6)]
        if b > 9.6: G = V(0, k-420, 230)*(1-g)+(A+V(0, 92, -40))*g; s.put('GEM_2', G, rot(0, t*9), 1.5*min(1, (b-9.6)*4)); s.sprite('halo', G, 330+60*sin(t*20), more=20, sky=1)
        s.rain(46)
def heaven(s):
    hold = [0, 3.0, 6.0, 9.0]
    for r in range(12*BAR//PACE):
        t = r*PACE; b = t/BAR; n = max(k for k in range(4) if b >= hold[k]); k = ease((b-hold[n])/.8) if n else 1; a = .55*np.sin(t/170)+.25*np.sin(t/71); d = 640-90*np.sin(t/150)+500*(1-ease(b/1.6))+300*ease((b-11)/1); C = V(0, -430, 0); eye = C+V(np.sin(a)*d, -40-120*np.sin(t/120), -np.cos(a)*d); beat = .5+.5*np.cos(b*8*np.pi); S = eye+V(*LOOK[4]['sun'])
        s.row(eye, C, roll=.14*np.sin(t/110), veil=veil(b, 12), pan=t//6); s.sprite('sun', S, 1000, sky=2); s.sprite('halo', S, 5000, 4000, sky=1); m = rot(t*1.7, t*2.3, t*.9); s.put(f'CRYSTAL_{n-1}' if n and k < 1 else f'CRYSTAL_{n}', C, m, 1.05+.08*beat, to=k if n and k < 1 else None)
        for i in range(12): c = i*85.3+t*2.4; q = 170*sin(t*1.3); s.put(f'GEM_{i % 5}', C+V(330*sin(c), q*sin(c+128)*.6, 330*sin(c+256)), rot(t*5, i*70+t*7), .85+.3*beat)
        for i, w in enumerate(FRIENDS): c = i*256-t*3+60; p = lambda c: V(255*sin(c), 90*sin(c*2+t), 255*sin(c+256)); s.friend(C+p(c), facing(p(c-8)-p(c))@rot(0, 0, 80), t*1.5+i*60, w, .72)
        s.cloud('star', C, 2, t, 26, 620, 420, 9)
def feast(s):
    G = ('crab', 'puffer', 'star', 'octopus', 'cuttle', 'jelly'); s.still('BEACH', (0, 0, 0), wet=False); s.still('FIRE', (0, -40, 60)); s.still('PALM_0', (-560, -20, 260)); s.still('PALM_1', (600, -20, 200), rot(0, 480)); s.still('PALM_0', (430, -24, 420), rot(0, 300), .85); [s.still(f'STACK_{k % 3}', (x, 0, z), rot(0, k*200), 1.3, far=5000, mirror=True) for k, (x, z) in enumerate(((-1700, 2300), (-900, 3300), (1500, 2500), (2300, 3600), (400, 4100)))]
    e = keys([(0, (0, -900, -1900)), (1.5, (0, -260, -760)), (2.2, (130, -190, -690)), (5, (-150, -210, -670)), (8, (0, -200, -690)), (8.6, (190, -230, -840)), (10, (-200, -330, -820)), (12, (0, -320, -800)), (13, (0, -290, -820)), (16, (0, -330, -940))], 12); y = keys([(0, 0), (12.2, 0), (13, -90), (16, -120)])
    for r in range(16*BAR//PACE):
        t = r*PACE; b = t/BAR; beat = b*4; up = abs(np.sin(beat*np.pi)); eye = V(*e(b)); S = eye+V(*LOOK[5]['sun']); s.row(eye, (0, -150+y(b), 0), veil=veil(b, 16, .5, .4)); s.sprite('sun', S, 760, sky=2); s.sprite('halo', S, 3000, 2600, sky=1); s.cloud('flame', (0, -52, 60), 3, t*3, 22, 60, 150, 4); s.sprite('glow', (0, -90, 60), 430+40*np.sin(t*.7), more=30)
        for i, w in enumerate(FRIENDS):
            x = (-225, -80, 80, 225)[i]; sw = np.sin(beat*np.pi+i*1.57); p = V(x+24*sw, -104-34*abs(np.sin(beat*np.pi+(i % 2)*1.57)), -150-60*(i in (1, 2))+30*np.cos(beat*np.pi/2)); s.friend(p, rot(0, 60*sw+(256*ease((b % 4-3.5)*2)*4 if b % 4 > 3.5 else 0), 34*sw), beat*128+i*90, w, .92)
        for i, w in enumerate(G):       # each comes to say hello, then stays behind
            a = b-2-i; far = V((-470, -330, -190, 190, 330, 470)[i], -120-46*abs(np.sin(beat*np.pi+i)), 230); near = V(0, -270, -130)
            if a < -.15: continue
            h = ease(min((a+.15)/.35, (1.05-a)/.3)); p = far+(near-far)*h+V(0, -60*np.sin(h*np.pi), 0); s.put(w.upper()+('_0' if h > .4 else '_LITE_0'), p, rot(0, 30*np.sin(beat*np.pi/2+i), 14*np.sin(beat*np.pi)), .85+.15*h, to=.5-.5*np.cos(beat*np.pi))
        if b > 7.7: r0 = ease((b-7.7)/.6); s.put('KINGCRAB_LITE_0', (0, -760+560*r0-26*up, 360), rot(0, 0, 14*np.sin(beat*np.pi/2)), to=.5-.5*np.cos(beat*np.pi))
        if b > 9.8: r0 = ease((b-9.8)/.7); s.put('BOSS_LITE_0', (640, 420-700*r0-20*up, 620), rot(0, 40, 20*np.sin(beat*np.pi/2)), 1, wet=True, to=.5+.5*np.sin(beat*np.pi)); s.splash((560, 0, 620), b-10, 40, 3, 260, 300)
        if b > 12.4: logo(s, b-12.4, t, (0, 0, -60), 1.15, 480, 74, False)
        if b > 1.5:
            for j in range(2): q = b*1.1+j*.5; n = int(q); w = np.random.default_rng(n*7+j); s.cloud(f'SPARK_{(n+j) % 4}', (w.uniform(-900, 900), w.uniform(-1150, -800), 1300), 1, (q-n)*1023, 26, 420, 110, n*2+j)
def words(n): return [w for *_, w in SAY[n]]
SCENES = [dusk, under, city, storm, heaven, feast]
def play(n, names, sprites):
    s = Scene(names, sprites, LOOK[n]); SCENES[n](s)
    for r, (_, i) in enumerate(s.rows):
        b = r*PACE/BAR; s.items = i
        for near, far, w in SAY[n]:
            if near <= b < far: s.say(w)
    return s
