"""python check.py: plays the demo once and measures it: pictures late or left out, the sound's level,
and whether each note of the song can be heard at its height."""
from shoot import *; import re, struct, numpy as np
sys.path.insert(0, 'gen'); import song, scenes
c = console(); M = open('build/demo.map').read(); where = lambda n: int(re.search(r'0x0*([0-9a-f]+)\s+'+n+r'\n', M)[1], 16); word = lambda n: struct.unpack('>I', c.ram(where(n), 4))[0]
at, start, seen, first = [], 0, [], 0
while not start or len(at) < scenes.END-3:
    c.run(); first += not start; start = start or word('start_at'); 
    if start: at.append(sum(map(len, c.snd))//4); seen.append(word('pictures'))
n = seen[-1]; gaps = np.diff([k for k in range(1, len(seen)) if seen[k] != seen[k-1]]); print('starts at', first, '|', n, 'pictures in', len(at), '| each shown for', {int(k): int((gaps == k).sum()) for k in np.unique(gaps)}, '| late', word('late'))
a = np.frombuffer(b''.join(c.snd), '<i2').reshape(-1, 2).astype(float)/32768; m = a.mean(1); r = c.rate; print('peak %.2f, loudness %.3f, at the limit %d' % (np.abs(a).max(), np.sqrt((a**2).mean()), (np.abs(a) > .999).sum()))
_, S = song.sounds(); _, heard, _ = song.play(0, S); ok = weak = 0; bad = []
for p, bar, k, x, n16 in song.lines():
        if p in ('beat', 'tick'): continue
        i = at[min(len(at)-1, (bar*16+k)*7+3)]; w = m[i:i+int(min(n16, 6)*7*r/60.05)]; f = 440*2**((12*(int(x[-1])+1)+song.NOTE[x[:-1]]-69)/12); z = np.exp(-2j*np.pi*np.arange(len(w))/r*1.0*f)*np.hanning(len(w)); p0 = abs((w*z).sum())
        far = max(f*.03, 1.8*r/len(w))      # half a semitone, or as near as so short a note can be told from another
        o = [abs((w*np.exp(-2j*np.pi*np.arange(len(w))/r*(f+d))*np.hanning(len(w))).sum()) for d in (-far, far)]
        if p0 > max(o)*.8 and p0/len(w) > .0008: ok += 1
        else: weak += 1; bad.append((p, bar, x))
print('notes heard', ok, 'of', ok+weak, bad[:12])
import collections; print('unheard, by part', dict(collections.Counter(b[0] for b in bad)))
