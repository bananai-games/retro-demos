"""python pace.py: the demo left to run by itself, as the console would: by scene, which pictures came late and how long the
processor took, in thousandths of a second."""
from shoot import *
d = Demo(); B, last = {}, -1; many = int(open('build/pictures.txt').read()); T = [a*112 for a in (0, 11, 24, 38, 53, 66, 80)]
while last < many-1:
    d.run(False); n = d.word(6)-1
    if n != last: B[n] = d.word(7)/1000; last = n
for k, (a, b) in enumerate(zip(T, T[1:])):
    q = {n: v for n, v in B.items() if a <= n < b}; v = np.array(list(q.values())); lost = [n for n in range(a, b) if n not in B]
    if len(v): print(f'scene {k+1}: {b-a} pictures, {len(lost)} never shown; the processor: mean {v.mean():.1f}, most {v.max():.1f} at bar {max(q, key=q.get)/112:.1f}; missing by bar:', {c: sum(n//112 == c for n in lost) for c in sorted({n//112 for n in lost})})
leave()
