"""python pace.py: one picture in sixteen is asked for, by scene: how long the main processor takes, as the emulator reckons it, and
how many corners the GX is given; a sixtieth of a second is 16683 millionths. "run": the demo plays by itself: how many pictures come
late, and how often the disc had to be waited for."""
from shoot import *
d = Demo(speed=1.0 if 'run' in sys.argv else 0)
if 'run' in sys.argv:
    N = d.talk()['pictures']; t0 = time.time(); seen = 0
    while (t := d.talk())['now'] <= N and time.time()-t0 < N/60*1.3:
        if t['late'] > seen: print('late', t['late'], 'at picture', t['now']); seen = t['late']
        time.sleep(.02)
    print('by itself:', t['now']-1, 'pictures in', round(time.time()-t0, 1), 's; late', t['late'], '; disc waited for', t['waits'], '; song at most', t['song'], '; heaviest', t['heavy'], '; memory free', t['free'] >> 10, 'KB; bent corners at most', t['room'] >> 10, 'KB')
else:
    d.poke('ask', 1); time.sleep(.3); N = d.talk()['pictures']; head = open('build/demo.bin', 'rb').read(320); K = struct.unpack('>8I', head[:32])[2]; first = [struct.unpack('>8I', head[32+i*32:64+i*32])[4] for i in range(K)]+[N]
    for k in range(K):
        R = []
        for n in range(first[k]+8, first[k+1], 16):
            d.poke('ask', n+1); w = d.talk()['waits']
            while (t := d.talk())['now'] != n+1: time.sleep(.002)
            if t['waits'] == w: R.append((t['busy'], t['corners'], n-first[k]))
        b = sorted(r[0] for r in R); print(f'scene {k+1}: main processor: mean', sum(b)//len(b), ', most', b[-3:], 'at bar', round(max(R)[2]/112, 1), '; above a sixtieth', sum(q > 16683 for q in b), 'of', len(b), '; corners at most', max(r[1] for r in R), flush=True)
