"""python gen/data.py [2 5]: all that the demo reads from its disc, build/demo.iso, from sector 32 on: what the scenes share, then each
scene's own solids and pictures and its rows, one a picture. With numbers only those scenes are made again; "song" the song too, "cast"
all that is shared."""
import os, sys, pickle, importlib; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); sys.path[:0] = ['gen']
from concurrent.futures import ProcessPoolExecutor; from director import *; import world, tune, director; from looks import *
BLOCK, SCENES, EACH, SHARED = 128*1024, 6, 6 << 20, 0x2100000-0x1140000
def head(D, solids, words, song, fixed): D.b[:64] = struct.pack('<16I', 0x58420002, len(solids), D.put(b''.join(solids)), len(D.pics), D.put(b''.join(D.pics)), len(words), D.put(struct.pack(f'<{len(words)}I', *words)), song, *fixed, *[0]*(8-len(fixed))); return bytes(D.b)+bytes(-len(D.b) % 2048)
reach = lambda m: float(np.linalg.norm(np.array(m.v), axis=1).max())
def painted():
    k = 'build/pictures.pickle'
    if not os.path.exists(k) or os.path.getmtime(k) < os.path.getmtime('gen/looks.py'): pickle.dump(pictures(), open(k, 'wb'))
    return pickle.load(open(k, 'rb'))
def everything(P, again):
    import act1; k = 'build/cast.pickle'
    if again or not os.path.exists(k): S = {}; world.everybody(S); os.chdir('../xbox'); pickle.dump((S, world.SOFT), open(k, 'wb'))
    S, soft = pickle.load(open(k, 'rb')); S = {n: m for n, m in S.items() if ':' not in n}; act1.shared(S); D = Shelf(1 << 31)
    fixed = [D.picture('white', P['white']), D.picture('cube', P['cube'], cube=True), *[D.picture(f'ripple{i}', a) for i, a in enumerate(P['ripples'])][:1], D.picture('needle', P['needle'], clamp=True)]; [D.picture(n, P[n]) for n in ('cobble', 'slide')]; names, T = {}, []
    for n, m in S.items():
        if not n.endswith('~'): names[n] = (len(names), reach(m)); T.append(solid(D, m, P, S.get(n+'~'), soft.get(n)))
    b = head(D, T, [], D.put(tune.build(sum(importlib.import_module(f'act{k}').BARS for k in range(1, SCENES+1) if os.path.exists(f'gen/act{k}.py'))+1)), fixed); assert len(b) <= SHARED, len(b); open('build/shared.bin', 'wb').write(b); pickle.dump((names, D.names, len(D.pics)), open('build/shared.pickle', 'wb')); print('shared:', len(names), 'solids,', len(D.pics), 'pictures,', len(b) >> 10, 'KB')
def some(a): k, names, words, looks, lo, hi = a; m = importlib.import_module(f'act{k}'); director.LOOK.update(looks); s = Rows(names, words, 0); m.play(s, lo, hi); return s.packed(), max(len(i) for _, i in s.rows)
def scene(k, P, pool):
    names, pics, n = pickle.load(open('build/shared.pickle', 'rb')); D = Shelf(0, pics, n); m = importlib.import_module(f'act{k}'); S = {}; m.solids(S); names, T = dict(names), []; Q = {**P, **(m.pictures() if hasattr(m, 'pictures') else {})}
    for q in getattr(m, 'OWN', ()): D.picture(q, Q[q])
    for q in S:
        if not q.endswith('~'): names[q] = (len(names), reach(S[q]))
    words = [w for *_, w in m.WORDS]; N = m.BARS*BAR; jobs = pool.map(some, [(k, names, words, dict(D.names), a, min(N, a+60)) for a in range(0, N, 60)]); T = [solid(D, S[q], Q, S.get(q+'~'), world.SOFT.get(q)) for q in S if not q.endswith('~')]; W = [D.picture('word '+w, word(w), clamp=True) for w in words]
    b = head(D, T, W, 0, []); assert len(b) <= EACH, len(b); R = list(jobs); rows = [r for q, _ in R for r in q]; assert len(rows) == N; open(f'build/scene{k}.bin', 'wb').write(b); pickle.dump(rows, open(f'build/scene{k}.rows', 'wb')); print(f'scene {k}:', len(T), 'solids,', len(D.pics), 'pictures,', len(b) >> 10, 'KB;', N, 'rows of', sum(map(len, rows)) >> 10, 'KB, at most', max(q for _, q in R), 'items')
def together():
    """All in the order in which it is read: no row crosses from a block into the next. The disc is asked for 32 KB at a time."""
    K = [k for k in range(1, SCENES+1) if os.path.exists(f'build/scene{k}.rows')]; pad = lambda b: b+bytes(-len(b) % 32768); shared = open('build/shared.bin', 'rb').read(); at, blocks, scenes, row_at, data = 64+len(pad(shared))//2048, 0, [], [], []
    for k in K:
        b = open(f'build/scene{k}.bin', 'rb').read(); size = len(b); b = pad(b); rows = pickle.load(open(f'build/scene{k}.rows', 'rb')); o = bytearray(); first, start = len(row_at), blocks
        for r in rows:
            if len(o) % BLOCK+len(r) > BLOCK: o += bytes(-len(o) % BLOCK)
            row_at.append(start*BLOCK+len(o)); o += r
        o += bytes(-len(o) % BLOCK); blocks += len(o)//BLOCK; scenes.append((at, size, at+len(b)//2048, start, first, 0, 0, 0)); data += [b, bytes(o)]; at += (len(b)+len(o))//2048
    scenes += [(0,)*8]*(SCENES+1-len(K)); h = struct.pack('<8I', 0x58420002, len(row_at), len(K), 64, len(shared), blocks, 0, 0)+b''.join(struct.pack('<8I', *q) for q in scenes)+np.array(row_at, '<u4').tobytes(); assert len(h) <= 65536
    open('build/demo.iso', 'wb').write(bytes(65536)+h+bytes(65536-len(h))+pad(shared)+b''.join(data)); print('together:', len(row_at), 'pictures,', at >> 9, 'MB')
if __name__ == '__main__':
    A = sys.argv[1:]; P = painted(); K = [int(a) for a in A if a.isdigit()]
    if not A or 'cast' in A: K = list(range(1, SCENES+1))
    if len(K) == SCENES or 'song' in A or not os.path.exists('build/shared.pickle'): everything(P, 'cast' in A)
    pool = ProcessPoolExecutor(8); [scene(k, P, pool) for k in K if os.path.exists(f'gen/act{k}.py')]; together()
