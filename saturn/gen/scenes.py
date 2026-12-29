"""The trial scene, bar by bar: the sea at sunset. Everybody travels towards us, the sun behind."""
import numpy as np
from stage import *
BARS = 11; END = BARS*BAR
WORDS = ['BANANAI PRESENTS', 'A SEGA SATURN OF 1994', 'TWO PROCESSORS', 'SOMETHING IS BELOW']; SAY = [(.5, 1.9, 0), (2.5, 4.0, 1), (4.3, 5.3, 2), (5.4, 6.3, 3)]
R = np.random.default_rng(11); ARCHES = [(k*1250+300, (60*np.sin(k*2.1)), k % 3) for k in range(-8, 9) if not -900 < k*1250+300 < 700]; STACKS = [(k*430+90*(k % 3), (1 if k % 2 else -1)*(620+170*((k*7) % 5)), k % 3) for k in range(-22, 28)]
SUNAT = (700, -430, 5200)
def drops(s, at, age, n, seed, wide, high):
    """What a body throws up when it breaks the water; age in bars."""
    if not 0 < age < .8: return
    q = np.random.default_rng(seed); a = q.uniform(0, 2*np.pi, n); v = q.uniform(.35, 1, n); h = q.uniform(.4, 1, n)*high; z = age/.8
    for k in range(n):
        y = -4*h[k]*z*(1-z)*(1.25-.25*v[k]); 
        if y > -4: continue
        s.sprite('drop', V(at[0]+np.cos(a[k])*wide*(.3+v[k]*z), y, at[2]+np.sin(a[k])*wide*(.3+v[k]*z)), (6+high*.022)*(1.15-z)*(.45+h[k]/high)*min(1, .3+z*4))
def foam(s, at, wide): s.sprite('foam', V(at[0], -3, at[2]), wide, wide*.22, more=6)
def rows(names, sprites):
    s = Scene(names, sprites)
    ang = keys([(0, 8), (1.6, -6), (3.0, -30), (4.4, 26), (5.6, 10), (7.2, -8), (8.4, 0), (11, 0)], 16); dist = keys([(0, 420), (1.6, 360), (3, 290), (4.4, 250), (5.6, 330), (6.6, 520), (7.6, 600), (8.4, 640), (11, 690)], 14); up = keys([(0, -150), (1.6, -74), (3, -110), (4.4, -170), (5.6, -230), (6.6, -120), (7.8, -84), (11, -100)], 14); see = keys([(0, -60), (1.6, -80), (3, -120), (4.4, -120), (5.6, -40), (6.6, -190), (7.8, -190), (11, -205)], 14)
    tall = keys([(0, 120), (1.2, 120), (1.75, -190), (2.35, 60), (2.9, -215), (3.7, -120), (5, -150), (6.2, -130), (6.8, -210), (7.6, -120), (11, -118)], 4); side = keys([(0, 30), (2, -30), (3.4, 40), (5, -40), (6.2, -60), (7.2, -215), (11, -225)], 14); go = keys([(0, 17), (6.4, 17), (7.3, 1), (11, .5)], 10); z = 6500.
    G = keys([(0, 420), (4.6, 420), (5.4, 200), (6.4, 210), (6.75, -330), (7.15, -110), (7.7, -40), (8.2, -96), (11, -88)], 3)
    for r in range(END//PACE):
        t = r*PACE; b = t/BAR; z -= go(b); a = np.radians(ang(b)); y = tall(b); dy = tall(b+.04)-y; A = V(side(b), y+6*sin(t*6), z); C = V(side(b)*.5*(1-ease((b-6)/1.0)), 0, z); d = dist(b); eye = C+V(np.sin(a)*d, up(b), -np.cos(a)*d); hit = 7*max(0, 1-abs(b-6.75)/.5)
        s.row(eye+V(0, hit*sin(t*190), 0), V(C[0], see(b), z+60), roll=.05*np.sin(t/70), sun=SUNAT, veil=-255*(1-ease(b/.5)) if b < .5 else -255*ease((b-10.35)/.55) if b > 10.35 else 0)
        for near, far, w in SAY:
            if near <= b < far: s.say(WORDS[w])
        s.sprite('sun', eye+V(*SUNAT), 1500, sky=2); s.sprite('halo', eye+V(*SUNAT), 5200, 4400, sky=1)
        for q, x, k in ARCHES:
            if -200 < q-eye[2] < 4600: s.put(f'ARCH_{k}', (x, 0, q), size=1, mirror=q-eye[2] < 2600, wet=q-eye[2] < 1500)
        for q, x, k in STACKS:
            if -100 < q-eye[2] < 4300: s.put(f'STACK_{k}', (x, 0, q), rot(0, q*3 % 1024), mirror=q-eye[2] < 1500)
        lean = float(np.clip(dy*1.7, -90, 90)); s.axolotl(A, rot(-lean, 60*np.sin(t/60)-ang(b)*1.2, 50*np.sin(t/37)), t*1.3, size=1, wet=y > -90, mirror=y < -40, more=10)
        for hop, n in ((1.38, 1), (2.17, 2), (2.55, 3)): drops(s, (side(hop), 0, z), b-hop, 26, n, 90, 130)
        if -90 < y < 60: foam(s, A, 170)
        if b > 4.6:
            g = G(b); gz = z+(330 if b < 6.3 else 330+40*ease((b-6.3)*2)); dg = G(b+.03)-g; gx = 90*np.sin(t/50)*(1-ease((b-5.9)/.5)); g += 9*np.sin(t/24)*(b > 7.5)
            bite = .5+.5*sin(t*30) if 6.45 < b < 7.4 else .35+.35*sin(t*9); s.put('BOSS_%d' % round(np.clip(bite, 0, 1)*2), (gx, g, gz), rot(float(np.clip(-dg*1.3, -70, 90)), 30*np.sin(t/43), 24*np.sin(t/31)), 1, wet=True)
            drops(s, (gx, 0, gz), b-6.5, 64, 9, 330, 420); drops(s, (gx, 0, gz), b-7.0, 50, 12, 380, 200)
            if g < 180 and b > 6.45:
                for k in range(5): foam(s, (gx+(k-2)*125, 0, gz-230+abs(k-2)*50+10*np.sin(t/9+k)), 230)
        if b > 8.0:
            for i, c in enumerate('AXONEON'):
                q = (b-8.0-i*.1)/.7
                if q <= 0: continue
                e = 1-(1-min(1, q))**3; e += .10*np.sin(min(1, q)*np.pi); s.put('LETTER_%d' % i, ((i-3)*72+(14 if i > 2 else -16), 80-398*e+7*sin(t*7+i*90), z-20), rot(0, (1-min(1, q))*300+46*sin(t*5+i*60)), 1.18, wet=e < .75)
                drops(s, ((i-3)*88, 0, z-20), b-8.05-i*.1, 7, 40+i, 40, 110)
    return s
