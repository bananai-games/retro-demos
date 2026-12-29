"""python pace.py [first bar]: every other bar, for half a bar, what each picture costs, in thousandths of a television picture:
the first SH-2's faces, its wait for the second, for VDP1, the list; how many faces each did; how long pictures stay."""
from shoot import *; import re, numpy as np
M = open('build/demo.map').read(); B = 78
def part(k):
    c = console(k*56*1); at = int(re.search(r'0x0*([0-9a-f]+)\s+_spent\n', M)[1], 16) & 0xfffff; pi = int(re.search(r'0x0*([0-9a-f]+)\s+_pictures\n', M)[1], 16) & 0xfffff; get = lambda q, n: np.frombuffer(np.frombuffer(c.ram(0x100000+q, n*4), '<u2').byteswap().tobytes(), '>u4').astype(int); o = []; was = 0; f = 0; first = 0
    while f < 1500:
        c.run(); f += 1; n = get(pi, 1)[0]
        if n and not first: first = f
        if n != was: was = n; o.append([*get(at, 6), f])
        if first and f > first+54: break
    a = np.array(o[4:], float); unit = 26874100/128/59.826/1000; return k, (a[:, :4].mean(0)/unit).round().astype(int), a[:, 4:6].mean(0).round().astype(int), np.diff(a[:, 6]).mean().round(2)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6, max_tasks_per_child=1) as p:
        for k, a, n, g in p.map(part, range(int(sys.argv[1]) if sys.argv[1:] else 0, B, 2)): print(k, 'work %d, second %d, VDP1 %d, list %d' % tuple(a), '| faces', *n, '| stays', g)
