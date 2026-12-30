"""python pace.py [run]: every sixteenth picture is asked for: how long the main processor takes (as the emulator reckons it) and
VU1 (as its loops are long), by scene; a sixtieth of a second is 16683 millionths. With "run" the demo plays by itself instead:
how many pictures come late."""
from shoot import *
d = Demo(); d.poke(d.at, 1); time.sleep(.3); N = d.talk()['pictures']; S = [int(a)*112 for a in open('build/starts.txt').read().split()]+[N]
if 'run' in sys.argv:
    d.poke(d.at, 0); t0 = time.time(); was = 0; k = 1
    while (t := d.talk())['now'] < N and time.time()-t0 < N/60*1.3:
        if k < len(S) and t['now'] >= S[k] or t['now'] == N: print('scene', k, 'late', t['late']-was, flush=True); was = t['late']; k += 1
        time.sleep(.1)
    print('at picture', t['now'], 'of', N, ', late', t['late'])
else:
    for k, (a, b) in enumerate(zip(S, S[1:])):
        R = []
        for n in range(a, b, 16):
            d.poke(d.at, n+1)
            while (t := d.talk())['now'] != n+1: time.sleep(.004)
            R.append((n, t['busy'], t['vu'], t['bytes']))
        print('scene', k+1, *(f'{w}: mean {sum(r[j] for r in R)//len(R)}, most {max(r[j] for r in R)} at bar {max(R, key=lambda r: r[j])[0]/112:.1f}, above a sixtieth {sum(r[j] > 16683 for r in R)} of {len(R)};' for j, w in ((1, 'main processor'), (2, 'VU1'))), 'bytes at most', max(r[3] for r in R), flush=True)
