"""The whole demo without a window: pictures unlike both their neighbours (a tear, a wrong
colour), how dark every cut is, the sound's level bar by bar, and one picture every two seconds."""
import sys; from shoot import *
c = console(sys.argv[1] if len(sys.argv) > 1 else 'bsnes'); old = []; bad = []; P = []; lum = []; first = None; N = 82*112
for n in range(1, N+200):
    c.run(); d, w, h, p = c.pic; a = np.frombuffer(d, 'u1').reshape(h, -1)[::2, ::3].astype('i2'); old.append(a); old = old[-3:]; m = a.mean(); lum.append(m)
    if first is None and m > 0: first = n
    if len(old) == 3 and old[0].shape == old[2].shape:
        x, y, z = old; k = np.minimum(np.abs(y-x), np.abs(y-z)).mean(); s = np.abs(z-x).mean()
        if k > 5 and k > 1.5*s: bad.append((n-1, round(float(k), 1), round(float(s), 1)))
    if n % 150 == 0: P.append(c.image())
print('first light', first, len(bad), 'odd pictures', bad[:60]); sheet(P, 'build/all.png', 10, .6); c.sound('build/check.wav')
s = np.frombuffer(b''.join(c.snd), '<i2').reshape(-1, 2)/32768.; B = c.rate/c.fps*112; on = int(np.argmax(np.abs(s).max(1) > .001)); print('sound from', round(on/c.rate, 2), 's, peak', round(float(abs(s).max()), 3), 'clipped', int((abs(s) > .999).sum()))
r = [np.sqrt((s[int(on+b*B):int(on+(b+1)*B)]**2).mean()) for b in range(82)]
for a, b in ((0, 12), (12, 26), (26, 40), (40, 54), (54, 68), (68, 82)): print(a, ' '.join('%.3f' % q for q in r[a:b]))
dark = [n for n in range(first, N) if lum[n] < .5]; print('dark pictures', len(dark), [(int(a), int(b)) for a, b in [(g[0], g[-1]) for g in np.split(np.array(dark), np.where(np.diff(dark) > 1)[0]+1)]])
