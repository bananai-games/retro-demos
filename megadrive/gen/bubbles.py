"""Sixty-four bubbles and the figures they make."""
from blob import *
from song import STEP
BAR = 16*STEP
def along(p, n):      # n points at the same distance on a broken line
    p = np.array(p, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.linspace(0, d[-1], n, endpoint=False); return np.c_[tuple(np.interp(q, d, p[:, k]) for k in range(p.shape[1]))]
flat = lambda p, z=0: np.c_[p, np.full(len(p), z)]
def shapes():
    r = np.random.default_rng(5); k = np.arange(64); w = 2*np.pi
    far = r.normal(size=(64, 3)); far *= 120/np.linalg.norm(far, axis=1)[:, None]*r.uniform(.8, 1, (64, 1))
    y = 1-(k+.5)/32; a = k*np.pi*(3-5**.5); sphere = np.c_[np.cos(a)*(1-y*y)**.5, y, np.sin(a)*(1-y*y)**.5]*84
    g = np.array([-54, -18, 18, 54]); cube = np.array([(x, v, z) for v in g for x in g for z in g])
    h = k//2; s = k % 2; helix = np.c_[44*np.cos(h*w/12+s*np.pi), (h-15.5)*6.6, 44*np.sin(h*w/12+s*np.pi)]
    t = np.linspace(0, w, 200); line = np.c_[16*np.sin(t)**3, 13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)+2]*5.4; heart = np.r_[flat(along(line, 40), 0), flat(along(line*.55, 24), 0)]; heart[40:, 2] = np.where(np.arange(24) % 2, 22, -22)
    e = along(np.c_[58*np.cos(t), 42*np.sin(t)-2], 22); gills = []; o = [flat(e)]      # pink the head, blue the gills, gold the rest
    for q in (-1, 1):
        for an, l, n in ((40, 40, 3), (6, 44, 4), (-28, 32, 3)): an = np.radians(an); x0, y0 = q*70*np.cos(an), 54*np.sin(an); gills += [(x0+q*l*np.cos(an)*u, y0+l*np.sin(an)*u) for u in np.linspace(0, 1, n)]
    o.append(flat(np.array(gills+[(0, 60)]), -8)); o.append(flat(np.array([(q*26+a, b) for q in (-1, 1) for a, b in ((-5, 15), (5, 15), (-5, 5), (5, 5))]), 12))
    m = np.linspace(.12*np.pi, .88*np.pi, 9); o.append(flat(np.c_[20*np.cos(m), -16-9*np.sin(m)], 12)); o.append(flat(np.array([(-34, -58), (34, -58), (-44, -66), (44, -66)]), 4)); face = np.concatenate(o); assert len(face) == 64, len(face)
    ring = np.r_[np.c_[96*np.cos(k[:32]*w/32), np.zeros(32), 96*np.sin(k[:32]*w/32)], np.c_[52*np.cos(k[:32]*w/32), 52*np.sin(k[:32]*w/32), np.zeros(32)]]
    return [far, sphere, cube, helix, ring, heart, face]
def make(N):
    S = shapes(); put('SHAPES', bytes(int(q) & 255 for s in S for q in np.round(np.clip(s, -127, 127)).ravel())); n = picture('KELP', pic('kelp'), 1); assert n < 1536
    b4 = pic('balls'); put('BALLS', b''.join(tile(b4[y:y+8, k*16+x:k*16+x+8]) for k in range(4) for x in (0, 8) for y in (0, 8)))
    put('LOOKS', be(*(0x2000*(1+i*3//64) for i in range(64)))); put('SIZES', be(*(1664+4*(0 if z > 45 else 1 if z > 5 else 2 if z > -40 else 3) for z in range(-124, 132, 8))))
    kc = colours('kelp'); ink = [[(3, 0, 2), (5, 1, 4), (6, 2, 5), (7, 4, 6), (7, 6, 7), (7, 7, 7)], [(0, 2, 4), (0, 3, 5), (1, 5, 6), (3, 7, 7), (6, 7, 7), (7, 7, 7)], [(4, 1, 0), (6, 3, 0), (7, 5, 1), (7, 6, 3), (7, 7, 5), (7, 7, 7)]]
    sets = Sets(); o = b''; stops = [(0, 0), (.2, 0), (1, 1), (2.2, 1), (2.8, 2), (4, 2), (4.6, 3), (5.9, 3), (6.5, 4), (7.9, 4), (8.5, 5), (10, 5), (10.6, 6), (13.1, 6), (13.9, 0), (14, 0)]
    for t in range(N):
        b = t/BAR; fade = round(min(1, t/30)*min(1, max(0, (N-8-t)/46))*7)/7; one = two = mix = 0
        for (a, u), (c, v) in zip(stops, stops[1:]):
            if a <= b < c: one, two = u, v; mix = 0 if u == v else round(64*ease((b-a)/(c-a)))
        s = sets.add(be(*[lit(q, 1, fade) for q in kc], *[w for l in ink for w in [0]+[lit(q, 1, fade) for q in l]+[0]*9]))
        a = seg(t, [(0, -200), (2*BAR, 0), (8.6*BAR, 1024), (N, 1024)], False)+(26*math.sin((t-8.6*BAR)*.04) if b > 8.6 else 0); q = seg(t, [(0, 0), (1.5*BAR, 20), (3.5*BAR, 60), (5*BAR, 10), (7*BAR, 40), (8.4*BAR, 0), (N, 0)])+6*math.sin(t*.027)*(b > 8.6); c = 8*math.sin(t*.019); beat = math.exp(-(t % (8*STEP))/14) if b > 8 else 0
        o += be(s)+bytes([int(round(v)) & 255 for v in (a, q, c)]+[one, two, mix])+be(round(224*(1+.07*beat)), round(160+18*math.sin(t*.013)), round(108+8*math.sin(t*.021)))
    put('CLOUDS', o); sets.put('KELPSETS')
