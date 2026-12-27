"""The whole demo without a window: single pictures unlike both their neighbours (a tear, a
wrong colour) and the sound's level bar by bar. python check.py"""
import sys; sys.path.insert(0, '.')
from shoot import *
c = Console('build/demo.bin'); old = []; bad = []; keep = {}
for n in range(1, 8985):
    c.run(); d, w, h, p = c.pic; a = np.frombuffer(d, 'u1').reshape(h, -1)[::2, ::3].astype('i2'); old.append(a); old = old[-3:]
    if len(old) == 3 and old[0].shape == old[2].shape:
        x, y, z = old; k = np.minimum(np.abs(y-x), np.abs(y-z)).mean(); s = np.abs(z-x).mean()
        if k > 5 and k > 1.5*s: bad.append((n-1, round(float(k), 1), round(float(s), 1)))
print(len(bad), 'odd pictures', bad[:40])
s = np.frombuffer(b''.join(c.snd), '<i2').reshape(-1, 2)/32768.; B = 735.9*112; o = len(s)-735*8984+735*5; print('peak', abs(s).max(), 'clipped', int((abs(s) > .999).sum()))
r = [np.sqrt((s[int(5*735+b*B):int(5*735+(b+1)*B)]**2).mean()) for b in range(80)]
for a, b in ((0, 12), (12, 24), (24, 38), (38, 52), (52, 66), (66, 80)): print(a, ' '.join('%.3f' % q for q in r[a:b]))
