"""python gen/data.py [2 5]: all that the demo reads from its disc, build/demo.bin: what the scenes share, then each scene's own
solids and pictures and its rows, one a picture. With numbers only those scenes are made again; "cast" makes what is shared again."""
import os, sys, pickle, importlib; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); sys.path[:0] = ['gen']
from concurrent.futures import ProcessPoolExecutor; from director import *; import world, director; from looks import *
SHARED = [f'{w}_' for w in FRIENDS]+ENEMIES+'kingcrab boss moray kraken EEL ARM LETTER_ BUBBLE GREAT SUN MOON STARS CHEST LID GOBLET CROWN * MAP'.split(); BLOCK = 128*1024; SCENES = 6
def head(D, solids, words, fixed): D.b[:64] = struct.pack('>16I', 0x47430002, len(solids), D.put(b''.join(solids)), len(D.pics), D.put(b''.join(D.pics)), len(words), D.put(struct.pack(f'>{len(words)}I', *words)), *fixed); return bytes(D.b)+bytes(-len(D.b) % 2048)
def everything(P):
    import galleon
    S = {}; world.everybody(S); world.stars(S); os.chdir('../gamecube'); galleon.shared(S); D = Shelf(1 << 31); fixed = [D.picture(n, P[n], fmt=RGBA8 if n in ('soap', 'frost') else I8 if n in SMALL else None, clamp=n in ('soap', 'gloss', 'heaven', 'cookie')) for n in FIXED]
    for n in ('leaves', 'cookie'): D.picture(n, P[n], fmt=I8, clamp=n == 'cookie')
    for n in ('glow', 'drop', 'soap', 'foamy', 'petal', 'puffs'): D.picture(n+' alone', P[n], clamp=True)
    names, T = {}, []
    for n, m in S.items():
        if n.endswith('~') or ':' in n or not any(n.startswith(p) for p in SHARED): continue
        names[n] = (len(names), float(np.linalg.norm(np.array(m.v), axis=1).max())); T.append(solid(D, m, P, S.get(n+'~'), world.SOFT.get(n)))
    b = head(D, T, [], fixed); open('build/shared.bin', 'wb').write(b); pickle.dump((names, D.names, len(D.pics)), open('build/shared.pickle', 'wb')); print('shared:', len(names), 'solids,', len(D.pics), 'pictures,', len(b) >> 10, 'KB')
def painted():
    """The pictures, kept until gen/looks.py changes."""
    k = 'build/pictures.pickle'
    if not os.path.exists(k) or os.path.getmtime(k) < os.path.getmtime('gen/looks.py'): pickle.dump(pictures(), open(k, 'wb'))
    return pickle.load(open(k, 'rb'))
def some(a): k, names, words, looks, lo, hi = a; m = importlib.import_module(f'act{k}'); director.LOOK.update(looks); s = Rows(names, words, 0); m.play(s, lo, hi); return s.packed(), max(len(i) for _, i in s.rows)
def scene(k, P, pool):
    names, pics, n = pickle.load(open('build/shared.pickle', 'rb')); D = Shelf(0, pics, n); m = importlib.import_module(f'act{k}'); S = {}; m.solids(S); names, first, T = dict(names), len(names), []; Q = {**P, **m.pictures()} if hasattr(m, 'pictures') else P
    for q in getattr(m, 'OWN', ()): D.picture(q, Q[q], clamp=True)
    for q in S:
        if not q.endswith('~'): names[q] = (len(names), float(np.linalg.norm(np.array(S[q].v), axis=1).max()))
    looks = {q.replace(' alone', ''): i for q, i in {**D.names, **{q: i for q, i in D.names.items() if q.endswith(' alone')}}.items()}; looks.update({q: i for q, i in D.names.items() if ' ' not in q and q+' alone' not in D.names}); words = [w for *_, w in m.WORDS]; N = m.BARS*BAR
    jobs = pool.map(some, [(k, names, words, looks, a, min(N, a+60)) for a in range(0, N, 60)]); T = [solid(D, S[q], Q, S.get(q+'~'), world.SOFT.get(q)) for q in S if not q.endswith('~')]; W = [D.picture('word '+w, word(w), clamp=True) for w in words]; b = head(D, T, W, [0]*9); R = list(jobs); rows = [r for q, _ in R for r in q]; assert len(rows) == N
    open(f'build/scene{k}.bin', 'wb').write(b); pickle.dump(rows, open(f'build/scene{k}.rows', 'wb')); print(f'scene {k}:', len(T), 'solids,', len(D.pics), 'pictures,', len(b) >> 10, 'KB;', N, 'rows of', sum(map(len, rows)) >> 10, 'KB, at most', max(q for _, q in R), 'items')
def together():
    """All in the order in which it is read: no row crosses from a block into the next."""
    K = [k for k in range(1, SCENES+1) if os.path.exists(f'build/scene{k}.rows')]; shared = open('build/shared.bin', 'rb').read(); at, blocks, scenes, row_at, data = 65536+len(shared), 0, [], [], []
    for k in K:
        b = open(f'build/scene{k}.bin', 'rb').read(); rows = pickle.load(open(f'build/scene{k}.rows', 'rb')); o = bytearray(); first = len(row_at)
        for r in rows:
            if len(o) % BLOCK+len(r) > BLOCK: o += bytes(-len(o) % BLOCK)
            row_at.append(blocks*BLOCK+len(o)); o += r
        o += bytes(-len(o) % BLOCK); scenes.append((at, len(b), at+len(b), blocks, first, 0, 0, 0)); data += [b, bytes(o)]; blocks += len(o)//BLOCK; at += len(b)+len(o)
    scenes += [(0,)*8]*(SCENES+1-len(K)); h = struct.pack('>8I', 0x47430002, len(row_at), len(K), 65536, len(shared), blocks, 0, 0)+b''.join(struct.pack('>8I', *q) for q in scenes)+np.array(row_at, '>u4').tobytes(); assert len(h) <= 65536
    open('build/demo.bin', 'wb').write(h+bytes(65536-len(h))+shared+b''.join(data)); print('together:', len(row_at), 'pictures,', at >> 20, 'MB')
if __name__ == '__main__':
    A = sys.argv[1:]; P = painted(); K = [int(a) for a in A if a.isdigit()] or ([] if 'cast' in A or 'none' in A else range(1, SCENES+1))
    if 'cast' in A or not os.path.exists('build/shared.pickle') or len(K) == SCENES: everything(P); K = K or range(1, SCENES+1)
    pool = ProcessPoolExecutor(8); [scene(k, P, pool) for k in K if os.path.exists(f'gen/act{k}.py')]; together()
