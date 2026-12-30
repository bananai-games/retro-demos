"""python pace.py: every eighth picture is asked for: how long the main processor takes, as the emulator reckons it, and how many
corners the GX is given; a sixtieth of a second is 16683 millionths. Then the demo plays by itself: how many pictures come late."""
from shoot import *
d = Demo(); d.poke('ask', 1); time.sleep(.3); N = d.talk()['pictures']; R = []
for n in range(0, N, 8):
    d.poke('ask', n+1)
    while (t := d.talk())['now'] != n+1: time.sleep(.003)
    R.append((t['busy'], t['corners'], t['gpu'], n))
b = [r[0] for r in R]; print('main processor: mean', sum(b)//len(b), ', most', max(b), 'at bar', round(max(R)[3]/112, 1), '; above a sixtieth', sum(q > 16683 for q in b), 'of', len(b), '; corners at most', max(r[1] for r in R)); was = d.talk()['late']
d.poke('ask', 0); t0 = time.time()
while (t := d.talk())['now'] <= N and time.time()-t0 < N/60*1.5: time.sleep(.1)
print('by itself:', N, 'pictures in', round(time.time()-t0, 1), 's, late', t['late']-was, '; song at most', t['song'], '; heaviest', t['heavy'])
