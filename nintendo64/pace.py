"""python pace.py: the demo plays by itself in the emulator, once through; how many pictures came late, and how long each took.
ares counts the time of the processor and of the RSP; the RDP's, that paints, it does not: see README.md."""
import shoot, struct, time, sys, numpy as np
c = shoot.Ares(sys.argv[1] if sys.argv[1:] else 'build/demo.z64'); many = struct.unpack('>I', open('build/assets.bin', 'rb').read(16)[12:])[0]; n = -1; L = {}; k = c.word(11)
while c.word(11) >= k: k = c.word(11); time.sleep(.004)         # it has gone back to the beginning
t = time.time(); first = late0 = c.word(10); lost = []
while time.time()-t < many/20 and n < many-2-(late0-first):
    k, late = c.word(11), c.word(10)
    if k != n:
        if late != late0: lost.append((k+late, late-late0)); late0 = late
        L[k+late-first] = c.word(15)/46875; n = k
    time.sleep(.004)
c.close(); q = np.array(list(L.values())); print(len(L), 'pictures seen in', round(time.time()-t, 1), 's; late:', sum(a for _, a in lost), 'at', lost[:20]); print('ms to prepare a picture: mean %.1f, at most %.1f' % (q.mean(), q.max()), '; by bar', [round(max([v for k, v in L.items() if k//56 == b], default=0), 1) for b in range(many//56)])
