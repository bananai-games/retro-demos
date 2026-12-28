"""Pictures a second of the painted scenes: python measure.py"""
import sys; from shoot import *
c = console(); old = None; at = []; lo = [78+40*112, 78+54*112, 78+68*112]
for n in range(1, lo[2]):
    c.run()
    if n >= lo[0]: q = np.asarray(c.image())[34:190].astype(int); (old is not None and (np.abs(q-old).sum(-1) > 0).mean() > .02) and at.append(n); old = q
at = np.array(at)
for a, b, n in ((lo[0], lo[1], 'valley'), (lo[1], lo[1]+560, 'cube'), (lo[1]+560, lo[2], 'models')): d = np.diff(at[(at >= a) & (at < b)]); print(n, {int(k): int((d == k).sum()) for k in np.unique(d)})
