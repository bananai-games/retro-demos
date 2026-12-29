"""The whole demo without a window: late pictures, pictures unlike both their neighbours, how often
the live bubbles are new, the sound's level bar by bar, whether the notes heard are those written."""
import sys, numpy as np
from shoot import Console, where
sys.path.insert(0, 'gen'); import song
bars = song.read(); BARS = len(bars); N = BARS*112+20; H = dict(l.split()[1:] for l in open('build/where.h')); live = int(H['CLOUD0']), int(H['CLOUD1'])
c = Console(); A = {n: where(n) for n in ('late', 'ticks', 'skipped')}; word = lambda n: int.from_bytes(c.ram(A[n], 2), 'big'); old = []; bad = []; slow = []; was = 0; start = None; new = 0
for n in range(1, N+1):
    c.run(); t = word('ticks'); v = word('late')+word('skipped')
    if start is None and 1 <= t <= 2: start = n; s0 = sum(len(b) for b in c.snd)//4
    if v != was: slow.append((n-start, v)); was = v
    d, w, h, p = c.pic; a = np.frombuffer(d, 'u1').reshape(h, -1)[::4, ::12].astype('i2'); old = old[-2:]+[a]
    if start and len(old) == 3:
        x, y, z = old; q = np.abs(y-x)
        if live[0] < n-start < live[1]: new += q.max() > 0
        k = np.minimum(q, np.abs(y-z)).mean(); s = np.abs(z-x).mean()
        if k > 6 and k > 1.5*s: bad.append(n-1-start)
print('begins at', start, '; late or left out', slow, '; odd pictures', bad, '; live scene: changed pictures', new, 'of', live[1]-live[0])
s = np.frombuffer(b''.join(c.snd), '<i2').reshape(-1, 2)/32768.; B = c.rate/c.fps*112; print('peak %.2f' % abs(s).max(), 'clipped', int((abs(s) > .998).sum())); r = [np.sqrt((s[int(s0+b*B):int(s0+(b+1)*B)]**2).mean()) for b in range(BARS)]; print('level by bar', ' '.join('%.2f' % q for q in r))
good = 0; miss = []; q = B/16      # the lead, sixteenth by sixteenth
for b, (_, tn) in enumerate(bars):
    for i, t in enumerate(tn):
        if t in '.-': continue
        a = int(s0+(b*16+i)*q+q*.25); x = s[a:a+int(q*.75)].mean(1)*np.hanning(int(q*.75)); X = abs(np.fft.rfft(x, 1 << 16)); f = np.fft.rfftfreq(1 << 16, 1/c.rate); hz = song.hz(song.note(t)); near = X[(f > hz*.985) & (f < hz*1.015)].max(); side = np.median(X[(f > hz*.8) & (f < hz*1.25)]); ok = near > 3*side; good += ok; ok or miss.append(f'{b}:{i}:{t} {near/side:.1f}')
print('notes heard', good, 'not found', len(miss), miss); c.sound('build/demo.wav')
