"""python check.py: plays the demo once and measures it: pictures late or left out, the sound's level,
and whether each note of the song can be heard at its height."""
from shoot import *; import re, struct, numpy as np
sys.path.insert(0, 'gen'); import song, scene
c = console(); M = open('build/demo.map').read(); where = lambda n: int(re.search(r'0x0*([0-9a-f]+)\s+'+n+r'\n', M)[1], 16); word = lambda n: struct.unpack('>I', c.ram(where(n), 4))[0]
at, start, seen, first = [], 0, [], 0
while not start or len(at) < scene.LAST:
    c.run(); first += not start; start = start or word('start_at'); 
    if start: at.append(sum(map(len, c.snd))//4); seen.append(word('pictures'))
n = seen[-1]; gaps = np.diff([k for k in range(1, len(seen)) if seen[k] != seen[k-1]]); print('starts at', first, '|', n, 'pictures in', len(at), '| each shown for', {int(k): int((gaps == k).sum()) for k in np.unique(gaps)}, '| late', word('late'))
a = np.frombuffer(b''.join(c.snd), '<i2').reshape(-1, 2).astype(float)/32768; m = a.mean(1); r = c.rate; print('peak %.2f, loudness %.3f, at the limit %d' % (np.abs(a).max(), np.sqrt((a**2).mean()), (np.abs(a) > .999).sum()))
_, S = song.sounds(); _, heard, _ = song.play(0, S); ok = weak = 0; bad = []
for l in open('assets/song.txt'):
    if l[0] == '#' or not l.strip(): continue
    p, bar, *q = l.split(); q = [x for x in q if x != '|']
    if p in ('beat', 'tick'): continue
    for k, x in enumerate(q):
        if x in '-.' : continue
        e = k+1
        while e < len(q) and q[e] == '-': e += 1
        i = at[min(len(at)-1, ((int(bar)*16+k)*7+3))]; w = m[i:i+int(min(e-k, 6)*7*r/60.05)]; f = 440*2**((12*(int(x[-1])+1)+song.NOTE[x[:-1]]-69)/12); z = np.exp(-2j*np.pi*np.arange(len(w))/r*1.0*f)*np.hanning(len(w)); p0 = abs((w*z).sum())
        far = max(f*.03, 1.8*r/len(w))      # half a semitone, or as near as so short a note can be told from another
        o = [abs((w*np.exp(-2j*np.pi*np.arange(len(w))/r*(f+d))*np.hanning(len(w))).sum()) for d in (-far, far)]
        if p0 > max(o)*.8 and p0/len(w) > .0008: ok += 1
        else: weak += 1; bad.append((p, k//16+int(bar), x))
print('notes heard', ok, 'of', ok+weak, bad[:12])
import collections; print('unheard, by part', dict(collections.Counter(b[0] for b in bad)))
