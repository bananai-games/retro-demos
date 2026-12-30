"""python pace.py: every eighth picture is asked for: how long the main processor takes (as the emulator reckons it) and VU1 (as
its loops are long); a sixtieth of a second is 16683 millionths. Then the demo runs by itself: how many pictures come late."""
from shoot import *
d = Demo(); d.poke(d.at, 1); time.sleep(.3); N = d.talk()['pictures']; R = []
for n in range(0, N, 8):
    d.poke(d.at, n+1)
    while (t := d.talk())['now'] != n+1: time.sleep(.004)
    R.append((n, t['busy'], t['vu'], t['corners'], t['bytes']))
for k, w in ((1, 'main processor'), (2, 'VU1'), (3, 'corners'), (4, 'bytes for the DMA')): v = [r[k] for r in R]; m = max(R, key=lambda r: r[k]); print(w, 'mean', sum(v)//len(v), 'most', m[k], 'at bar', round(m[0]/112, 2), '; above a sixtieth', sum(q > 16683 for q in v) if k < 3 else '-')
d.poke(d.at, 0); time.sleep(N/60+1.5); t = d.talk(); print('left to run: at picture', t['now'], ', late', t['late'])
