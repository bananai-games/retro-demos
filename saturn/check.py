"""python check.py: plays the demo once and measures it: pictures late, faults, the sound's level,
and whether each note of the song can be heard at its height."""
from shoot import *; import re, numpy as np
sys.path.insert(0, 'gen'); import song
M = open('build/demo.map').read(); c = console()
def word(n, at=None): q = at or int(re.search(r'0x0*([0-9a-f]+)\s+_'+n+r'\n', M)[1], 16) & 0xfffff; return int.from_bytes(np.frombuffer(c.ram(0x100000+q, 4), '<u2').byteswap().tobytes(), 'big')
at, seen, start, n = [], [], 0, 0
while len(at) < song.BARS*song.BAR:
    c.run(); n += 1; s = word('start_at'); s = s if word('pictures') else 0
    if s and not start: start = n; print('starts at', n)
    if s: at.append(sum(map(len, c.snd))//4); seen.append(word('pictures'))
turn = [k for k in range(1, len(seen)) if seen[k] != seen[k-1]]; g = np.diff(turn); slow = {}
for k, n in zip(turn, g):
    if n > 2: b = int(k*4/song.BAR)/4; slow[b] = slow.get(b, 0)+int(n)-2
print('television pictures lost, by bar', slow); print(seen[-1], 'pictures in', len(at), '| each shown for', {int(k): int((g == k).sum()) for k in np.unique(g)}, '| late', word('late'), '| fault %08x' % word('', 0xff8), '| fps', round(c.fps, 3), 'rate', c.rate)
a = np.frombuffer(b''.join(c.snd), '<i2').reshape(-1, 2).astype(float)/32768; m = a.mean(1); r = c.rate; print('peak %.2f, loudness %.3f (left %.3f, right %.3f), at the limit %d' % (np.abs(a).max(), np.sqrt((m**2).mean()), *np.sqrt((a**2).mean(0)), (np.abs(a) > .999).sum()))
ok, bad = 0, []
for p, bar, k, x, n16 in song.lines():
    if p.rstrip('0123456789') in ('beat', 'tick', 'boom'): continue
    i = at[min(len(at)-1, (bar*16+k)*7+3)]; w = m[i:i+int(min(n16, 6)*7*r/c.fps)]; f = 440*2**((12*(int(x[-1])+1)+song.NOTE[x[:-1]]-69)/12); h = np.hanning(len(w)); z = lambda f: abs((w*np.exp(-2j*np.pi*np.arange(len(w))/r*f)*h).sum()); far = max(f*.03, 1.8*r/len(w))
    if z(f) > max(z(f-far), z(f+far))*.8 and z(f)/len(w) > .0008: ok += 1
    else: bad.append((p, bar, k, x))
print('notes heard', ok, 'of', ok+len(bad), bad[:14]); c.sound('build/check.wav')
