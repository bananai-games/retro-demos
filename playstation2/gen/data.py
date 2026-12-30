"""python gen/data.py [2 5]: all that the demo reads. build/scenes.bin has solids, pictures and words; build/rows.bin the
director's rows, one a picture, in lots of 256 KB. With numbers, only those scenes' rows are made again."""
import sys, os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); sys.path[:0] = ['gen', '../dreamcast/gen']
import importlib, pickle; from concurrent.futures import ProcessPoolExecutor; from pack import *; import kit, world
from PIL import ImageDraw, ImageFont, ImageFilter; from stage import BAR
SCENES = range(1, 7); LOT = 256*1024; M = {k: importlib.import_module(f'scene{k}') for k in SCENES if os.path.exists(f'gen/scene{k}.py')}
def word(text, w=512, h=64, size=40):
    """In white with a dark edge; the font is Outfit (SIL OFL)."""
    k = 4; f = ImageFont.truetype('../dreamcast/assets/outfit-variable.ttf', size*k); f.set_variation_by_axes([800]); im = Image.new('L', (w*k, h*k)); long = f.getlength(text)/k; f = f if long < w-16 else f.font_variant(size=int(size*k*(w-16)/long)); f.set_variation_by_axes([800]); ImageDraw.Draw(im).text((w*k/2, h*k/2), text, 255, f, anchor='mm')
    a = np.asarray(im.resize((w, h), Image.BOX))/255.; e = np.asarray(im.filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.GaussianBlur(5)).resize((w, h), Image.BOX))/255.; c = a[..., None]*(255, 250, 240)+(1-a[..., None])*(24, 34, 60); return np.dstack([c, np.maximum(a, e)*255])
def some(a):
    """The rows from one to another, in a process of its own."""
    k, names, words, first, lo, hi = a; s = world.Show(names, words, first); M[k].play(s, lo, hi); assert len(s.moods) == len(s.rows), (k, len(s.moods), len(s.rows)); return k, lo, s.packed(), max(len(i) for _, i in s.rows)
def build(only):
    P = world.more(world.pictures()); D = Shelf(); S = {}; world.everybody(S); common = set(S)
    for k in M: M[k].solids(S); getattr(M[k], 'draw', lambda P: 0)(P)
    names, table = {}, []
    for n in world.FIXED: D.picture(n, P[n])
    for n, m in S.items(): n.endswith('~') or names.setdefault(n, (len(names), float(np.linalg.norm(np.array(m.v), axis=1).max())))
    words, waves, first = [w for k in M for *_, w in M[k].WORDS], [], {}
    for k in M: first[k] = len(waves); waves += getattr(M[k], 'WAVES', [])
    same = os.path.exists('build/names.pkl') and pickle.load(open('build/names.pkl', 'rb')) == (names, words, first); todo = [k for k in M if not (same and only and k not in only and os.path.exists(f'build/rows{k}.pkl'))]; pickle.dump((names, words, first), open('build/names.pkl', 'wb')); pool = ProcessPoolExecutor(8); jobs = [(k, names, words, first[k], a, min(M[k].BARS*BAR, a+140)) for k in todo for a in range(0, M[k].BARS*BAR, 140)]; jobs = pool.map(some, jobs)
    for n, m in S.items():
        if n.endswith('~'): continue
        try: table.append(solid(D, m, P, S.get(n+'~'), world.SOFT.get(n)))
        except Exception: print('in the solid', n); raise
    D.painted(); W = [D.picture('word '+w, word(w)) for w in words]; T = []
    for a in D.pics: a = shrunk(a, 512 if a.shape[0] != a.shape[1] else 256); c, i = indexed(a); T.append(struct.pack('<2H2I', a.shape[1], a.shape[0], D.put(c, 128), D.put(i, 128)))
    R = {k: {} for k in todo}
    for k, lo, r, most in jobs: R[k][lo] = r; R[k, 'most'] = max(R.get((k, 'most'), 0), most)
    for k in todo: q = [x for lo in sorted(R[k]) for x in R[k][lo]]; assert len(q) == M[k].BARS*BAR; pickle.dump(q, open(f'build/rows{k}.pkl', 'wb')); print('scene', k, len(q), 'rows of', sum(map(len, q)) >> 10, 'KB, at most', R[k, 'most'], 'items')
    out, at = bytearray(), []
    for k in M:
        for r in pickle.load(open(f'build/rows{k}.pkl', 'rb')):
            r += bytes(-len(r) % 16)
            if len(out)//LOT != (len(out)+len(r)-1)//LOT: out += bytes(-len(out) % LOT)
            at.append(len(out)//LOT << 16 | len(out) % LOT//16); out += r
    out += bytes(-len(out) % LOT); open('build/rows.bin', 'wb').write(out)
    head = [len(at), D.put(struct.pack(f'<{len(at)}I', *at)), len(table), D.put(b''.join(table), 16), len(T), D.put(b''.join(T)), len(W), D.put(struct.pack(f'<{len(W)}I', *W)), len(waves), D.put(np.array(waves, '<f4').tobytes()), len(out)//LOT, D.names['soap'], D.names['gloss'], 0, 0, 0]
    assert len(T) <= 256; D.b[:64] = struct.pack('<16I', *head); D.b += bytes(-len(D.b) % 128); open('build/scenes.bin', 'wb').write(D.b); open('build/starts.txt', 'w').write(' '.join(str(sum(M[j].BARS for j in M if j < k)) for k in M))
    print(len(table), 'solids,', len(T), 'pictures of', sum(a.shape[0]*a.shape[1] for a in D.pics)//1024, 'KB,', len(at), 'rows of', len(out) >> 20, 'MB; in memory', len(D.b)//1024, 'KB')
if __name__ == '__main__': build([int(a) for a in sys.argv[1:] if a.isdigit()])
