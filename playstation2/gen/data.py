"""python gen/data.py: the trial scene, all that the demo needs of it, into build/scene.bin."""
import sys, os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); sys.path[:0] = ['gen', '../dreamcast/gen']
import importlib; from concurrent.futures import ProcessPoolExecutor; from pack import *; from stage import Scene, BAR; import kit
from PIL import ImageDraw, ImageFont, ImageFilter
def word(text, w=512, h=64, size=40):
    """In white with a dark edge; the font is Outfit (SIL OFL)."""
    k = 4; f = ImageFont.truetype('../dreamcast/assets/outfit-variable.ttf', size*k); f.set_variation_by_axes([800]); im = Image.new('L', (w*k, h*k)); long = f.getlength(text)/k; f = f if long < w-16 else f.font_variant(size=int(size*k*(w-16)/long)); f.set_variation_by_axes([800]); ImageDraw.Draw(im).text((w*k/2, h*k/2), text, 255, f, anchor='mm')
    a = np.asarray(im.resize((w, h), Image.BOX))/255.; e = np.asarray(im.filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.GaussianBlur(5)).resize((w, h), Image.BOX))/255.; c = a[..., None]*(255, 250, 240)+(1-a[..., None])*(24, 34, 60); return np.dstack([c, np.maximum(a, e)*255])
class Show(Scene):
    """As the Dreamcast's, but every picture has its row; what shows through goes last, the farthest first."""
    def __init__(s, names, first, through, words): super().__init__(names, {}, words); s.first, s.through, s.moods = first, through, []
    def put(s, name, at, m=np.eye(3), size=1., k=1., c=(255, 255, 255), a=255, flags=0, bend=(0, 0)):
        i, r = s.names[name]; at = V(*at)
        if a < 1 or not s.seen(at, r*size): return
        last = name in s.through or a < 255; key = (0, s.first.index(name)) if name in s.first else (2, -np.linalg.norm(at-s.eye)) if last else (1, i)
        q = np.clip(np.round(np.asarray(m)*8192), -32768, 32767).astype(int).ravel(); s.items.append((key, struct.pack('<3fH2BI12h', *at, i, int(np.clip(round(k*255), 0, 255)), flags | 4*(key[0] == 2), argb(c, a), *q, int(np.clip(round(size*256), 1, 32767)), *(int(np.clip(b*1000, -32000, 32000)) for b in bend))))
    def shadow(s, *a): pass
    def packed(s): return [h[0]+struct.pack('<2H', len(i), h[1])+h[2]+b''.join(b for _, b in sorted(i, key=lambda q: q[0])) for h, i in s.rows]
def some(a):
    """The rows from one to another, in a process of its own."""
    names, words, lo, hi = a; M = importlib.import_module('storm'); s = Show(names, M.FIRST, M.THROUGH, words); M.play(s, lo, hi); return s.packed(), s.moods, max(len(i) for _, i in s.rows)
def build():
    M = importlib.import_module('storm'); D = Shelf(); P = M.pictures(); S = {}; M.solids(S); names, table = {}, []
    for n in ('soap', 'streak', 'water', 'foam', 'gloss'): D.picture(n, P[n])
    for n, m in S.items(): n.endswith('~') or names.setdefault(n, (len(names), np.linalg.norm(np.array(m.v), axis=1).max()))
    words = [w for *_, w in M.WORDS]; N = M.BARS*BAR; pool = ProcessPoolExecutor(6); jobs = pool.map(some, [(names, words, a, min(N, a+N//12+1)) for a in range(0, N, N//12+1)])
    for n, m in S.items():
        if n.endswith('~'): continue
        table.append(solid(D, m, P, S.get(n+'~'), M.SOFT.get(n)))
    D.painted(); W = [D.picture('word '+w, word(w)) for w in words]; T = []
    for a in D.pics: a = shrunk(a, 512 if a.shape[0] != a.shape[1] else 256); c, i = indexed(a); T.append(struct.pack('<2H2I', a.shape[1], a.shape[0], D.put(c, 128), D.put(i, 128)))
    jobs = list(jobs); rows, moods = [r for q, *_ in jobs for r in q], [m for _, q, _ in jobs for m in q]; assert len(rows) == N; at = [D.put(r, 16) for r in rows]
    head = [len(rows), D.put(struct.pack(f'<{len(at)}I', *at)), len(table), D.put(b''.join(table), 16), len(T), D.put(b''.join(T)), len(W), D.put(struct.pack(f'<{len(W)}I', *W)), len(M.WAVES), D.put(np.array(M.WAVES, '<f4').tobytes()), D.put(np.array(moods, '<f4').tobytes()), *(D.names[n] for n in ('soap', 'streak', 'water', 'foam', 'gloss'))]
    D.b[:64] = struct.pack('<16I', *head); D.b += bytes(-len(D.b) % 128); open('build/scene.bin', 'wb').write(D.b)
    print(len(table), 'solids,', len(T), 'pictures of', sum(a.shape[0]*a.shape[1] for a in D.pics)//1024, 'KB,', len(rows), 'rows of', sum(map(len, rows))//1024, 'KB, at most', max(q for *_, q in jobs), 'items; in all', len(D.b)//1024, 'KB')
if __name__ == '__main__': build()
