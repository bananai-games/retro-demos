"""python pace.py: the demo left to run by itself, as the console would: which pictures came late, how long the processor took."""
from shoot import *
d = Demo(); B, seen, late, last = [], [], 0, -1
for _ in range(3000):
    d.run(False); n = d.word(6)-1
    if n != last:
        if last >= 0 and n > last+1: late += n-last-1; seen.append((last, n))
        last = n; B.append((d.word(7)/1000, n))
    if n >= 1231: break
b = np.array([q for q, _ in B]); w = sorted(B)[-1]
print(len(B), 'pictures drawn of', last+1, '; missed', late, 'at bars', sorted({round(a/112, 1) for a, _ in seen})); print('the processor, in ms: mean %.1f, at most %.1f at picture %d; over 16.6: %d' % (b.mean(), w[0], w[1], (b > 16.6).sum()), '; by bar', [round(float(b[[int(n)//112 == k for _, n in B]].max()), 1) for k in range(11)])
