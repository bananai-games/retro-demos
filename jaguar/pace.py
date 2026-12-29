"""python pace.py: how many television pictures each of the demo's stays, bar by bar; three is the aim.
Six consoles at once, a scene each."""
from shoot import *; import re, struct
B = [0, 12, 26, 38, 50, 62, 78]
def scene(k):
    M = open('build/demo.map').read(); at = int(re.search(r'0x0*([0-9a-f]+)\s+pictures\n', M)[1], 16); a = B[k]*112//3; c = console(row=a or 0); n = struct.unpack('>I', c.ram(at, 4))[0]; o = []; last = 0; was = 0
    for f in range(WAIT+(B[k+1]-B[k])*112):
        c.run(); n = struct.unpack('>I', c.ram(at, 4))[0]
        if n != was:
            if was: o.append((f, f-last))
            last, was = f, n
    f0 = o[0][0]-3; r = {}
    for f, g in o: r.setdefault((f-f0)//112, []).append(g)
    return k, [f'{sum(v)/len(v):.1f}' for v in r.values()], sum(g > 3 for _, g in o), len(o)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as p:
        for k, r, late, n in p.map(scene, range(6)): print(k, ' '.join(r), '| more than three:', late, 'of', n)
