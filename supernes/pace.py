"""How often the painted pictures change: python pace.py from to"""
import sys; from shoot import *
a, b = map(int, sys.argv[1:3]); c = console(); old = None; at = []
for n in range(1, b+1):
    c.run()
    if n >= a: q = np.asarray(c.image()).astype(int)[34:190]; (old is not None and (np.abs(q-old).sum(-1) > 0).mean() > .2) and at.append(n); old = q
d = np.diff(at); print('pictures between one and the next:', {int(k): int((d == k).sum()) for k in np.unique(d)})
