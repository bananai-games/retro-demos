"""python gen/data.py [cast]: all that the demo reads from its disc, build/demo.iso, from sector 32 on: solids, pictures, the
director's rows, one a picture, and the song. What all scenes share is kept in build/ until "cast" asks for it again."""
import os, sys, pickle; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); sys.path[:0] = ['gen']
from concurrent.futures import ProcessPoolExecutor; from director import *; import world, tune, city; from looks import *
def painted():
    k = 'build/pictures.pickle'
    if not os.path.exists(k) or os.path.getmtime(k) < os.path.getmtime('gen/looks.py'): pickle.dump(pictures(), open(k, 'wb'))
    return pickle.load(open(k, 'rb'))
def figures(again):
    k = 'build/cast.pickle'
    if again or not os.path.exists(k): S = {}; world.everybody(S); os.chdir('../xbox'); pickle.dump((S, world.SOFT), open(k, 'wb'))
    return pickle.load(open(k, 'rb'))
def some(a): names, words, lo, hi = a; s = Rows(names, words, 0); city.play(s, lo, hi); return s.packed(), max(len(i) for _, i in s.rows)
if __name__ == '__main__':
    P = painted(); S, SOFT = figures('cast' in sys.argv); S = {n: m for n, m in S.items() if ':' not in n}; city.solids(S); D = Shelf(); N = city.BARS*BAR; words = [w for *_, w in city.WORDS]
    fixed = [D.picture('white', P['white']), D.picture('cube', P['cube'], cube=True), *[D.picture(f'ripple{i}', a) for i, a in enumerate(P['ripples'])][:1], D.picture('cobble', P['cobble']), D.picture('needle', P['needle'], clamp=True)]
    names, T = {}, []
    for n, m in S.items():
        if not n.endswith('~'): names[n] = (len(names), float(np.linalg.norm(np.array(m.v), axis=1).max())); T.append(solid(D, m, P, S.get(n+'~'), SOFT.get(n)))
    W = [D.picture('word '+w, word(w), clamp=True) for w in words]
    with ProcessPoolExecutor(8) as pool: R = list(pool.map(some, [(names, words, a, min(N, a+60)) for a in range(0, N, 60)]))
    rows = [D.put(r) for q, _ in R for r in q]; at = D.put(tune.build(city.BARS+1)); h = [0x58420001, len(T), D.put(b''.join(T)), len(D.pics), D.put(b''.join(D.pics)), len(W), D.put(struct.pack(f'<{len(W)}I', *W)), len(rows), D.put(struct.pack(f'<{len(rows)}I', *rows)), at, *fixed, 0, 0]
    D.b[:72] = struct.pack('<18I', *h, len(D.b)); assert len(D.b) < 0x2c00000, len(D.b); open('build/demo.iso', 'wb').write(bytes(65536)+D.b+bytes(-len(D.b) % 2048)); print(len(T), 'solids,', len(D.pics), 'pictures,', len(rows), 'rows of', sum(len(r) for q, _ in R for r in q) >> 10, 'KB, at most', max(q for _, q in R), 'items;', len(D.b) >> 20, 'MB in all')
