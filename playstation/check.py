"""The whole demo without a window: pictures unlike both their neighbours (a tear, a wrong
colour), how dark every cut is, the sound's level bar by bar, and one picture every two seconds."""
from shoot import *
CUTS = (0, 12, 26, 40, 55, 69, 84); N = CUTS[-1]*112
c = console(); old = []; bad = []; P = []; lum = []; first = None; same = 0
for n in range(1, N+400):
    c.run(); d, w, h, p = c.pic; a = np.frombuffer(d, '<u2').reshape(h, -1)[::2, :w:2]; a = np.stack((a >> 11 << 3, (a >> 5 & 63) << 2, (a & 31) << 3), 2).astype('i2'); lum.append(a.mean())
    if first is None and lum[-1] > .5: first = n
    if old and np.array_equal(old[-1], a): same += 1
    else:
        old.append(a); old = old[-3:]
        if len(old) == 3 and old[0].shape == old[2].shape == old[1].shape:
            x, y, z = old; k = np.minimum(np.abs(y-x), np.abs(y-z)).mean(); s = np.abs(z-x).mean()
            if k > 14 and k > 1.5*s: bad.append((n-1, round(float(k), 1), round(float(s), 1)))
    if n % 150 == 0: P.append(c.image())
print('first light', first, len(bad), 'odd pictures', bad[:40], 'the same twice', same); sheet(P, 'build/all.png', 10, .6); c.sound('build/check.wav')
s = np.frombuffer(b''.join(c.snd), '<i2').reshape(-1, 2)/32768.; B = c.rate/c.fps*112; on = int(np.argmax(np.abs(s).max(1) > .002)); print('sound from', round(on/c.rate, 2), 's, peak', round(float(abs(s).max()), 3), 'clipped', int((abs(s) > .999).sum()))
r = [np.sqrt((s[int(on+b*B):int(on+(b+1)*B)]**2).mean()) for b in range(CUTS[-1])]
for a, b in zip(CUTS, CUTS[1:]): print(a, ' '.join('%.3f' % q for q in r[a:b]))
dark = [n for n in range(first, N) if lum[n] < .5]; print('dark pictures', len(dark), [(int(g[0]), int(g[-1])) for g in np.split(np.array(dark), np.where(np.diff(dark) > 1)[0]+1) if len(g)])
