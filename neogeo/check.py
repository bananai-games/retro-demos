"""The whole scene without a window: late pictures, pictures unlike both their neighbours, the
sound's level bar by bar, and whether the notes heard are those written. python check.py"""
import sys, numpy as np
from shoot import Console, where
c = Console(); A = {n: where(n) for n in ('late', 'ticks')}; word = lambda n: int.from_bytes(c.ram(A[n], 2), 'big'); old = []; bad = []; slow = []; was = 0; start = None; N = 1400
for n in range(1, N+1):
    c.run(); t = word('ticks'); v = word('late')
    if start is None and 1 <= t <= 2: start = n; s0 = sum(len(b) for b in c.snd)//4
    if v != was: slow.append((n-start, v)); was = v
    d, w, h, p = c.pic; a = np.frombuffer(d, 'u1').reshape(h, -1)[::2, ::3].astype('i2'); old = old[-2:]+[a]
    if start and len(old) == 3:
        x, y, z = old; k = np.minimum(np.abs(y-x), np.abs(y-z)).mean(); s = np.abs(z-x).mean()
        if k > 6 and k > 1.5*s: bad.append(n-1-start)
print('begins at', start, '; late', slow, '; odd pictures', bad)
s = np.frombuffer(b''.join(c.snd), '<i2').reshape(-1, 2)/32768.; B = c.rate/c.fps*112; print('peak %.2f' % abs(s).max(), 'clipped', int((abs(s) > .998).sum())); r = [np.sqrt((s[int(s0+b*B):int(s0+(b+1)*B)]**2).mean()) for b in range(12)]; print('level by bar', ' '.join('%.3f' % q for q in r))
# the lead, sixteenth by sixteenth
sys.path.insert(0, 'gen'); import song; good = bad = 0; miss = []; q = B/16
for b, (_, tn) in enumerate(song.read()):
    for i, t in enumerate(tn):
        if t in '.-': continue
        a = int(s0+(b*16+i)*q+q*.25); x = s[a:a+int(q*.75)].mean(1)*np.hanning(int(q*.75)); X = abs(np.fft.rfft(x, 1 << 16)); f = np.fft.rfftfreq(1 << 16, 1/c.rate); hz = song.hz(song.note(t)); near = X[(f > hz*.985) & (f < hz*1.015)].max(); side = np.median(X[(f > hz*.8) & (f < hz*1.25)]); ok = near > 3*side; good += ok; bad += not ok; ok or miss.append(f'{b}:{i}:{t} {near/side:.1f}')
print('notes heard', good, 'not found', bad, miss); c.sound('build/scene.wav')
