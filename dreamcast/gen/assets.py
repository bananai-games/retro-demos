"""python gen/assets.py [2 5]: each scene, or those, into build/: its solids, rows and words, and apart its pictures; then the disc."""
import sys, os; sys.path.insert(0, 'gen')
import importlib, subprocess, song, pictures, disc; from kit import *; from stage import Scene
from PIL import ImageDraw, ImageFont, ImageFilter
def word(text, w=512, h=64, size=40):
    """In white with a dark edge; the font is Outfit (SIL OFL)."""
    k = 4; f = ImageFont.truetype('assets/outfit-variable.ttf', size*k); f.set_variation_by_axes([800]); im = Image.new('L', (w*k, h*k)); ImageDraw.Draw(im).text((w*k/2, h*k/2), text, 255, f, anchor='mm')
    a = np.asarray(im.resize((w, h), Image.BOX))/255.; e = np.asarray(im.filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.GaussianBlur(5)).resize((w, h), Image.BOX))/255.; c = a[..., None]*(255, 250, 240)+(1-a[..., None])*(70, 34, 60); return np.dstack([c, np.maximum(a, e)*255])
def sown(m, i, k=42.):
    """Points all over it, to know from where it is seen."""
    P = np.array(m.v); o = []; r = np.random.default_rng(i)
    for a, b, c, _ in m.f: e, f = P[b]-P[a], P[c]-P[a]; n = int(min(4000, np.linalg.norm(np.cross(e, f))/2/k**2*2))+3; u = r.random((n, 2)); u = np.where(u.sum(1)[:, None] > 1, 1-u, u); o.append(P[a]+u[:, :1]*e+u[:, 1:]*f)
    o = np.concatenate(o); return np.column_stack([o, np.full(len(o), i)]).astype('f4')
def sides(m):
    """A house in pieces, by where they look: what is turned away is never sent."""
    G = {}
    for f in m.f: n = sum(m.n[i] for i in f[:3]); G.setdefault((int(np.argmax(np.round(np.abs(n), 1))), n[int(np.argmax(np.round(np.abs(n), 1)))] > 0), []).append(f)
    o = []
    for F in G.values():
        p = Mesh(); k = {q: i for i, q in enumerate(dict.fromkeys(i for f in F for i in f[:3]))}; I = list(k); p.v, p.n, p.c, p.t = ([a[i] for i in I] for a in (m.v, m.n, m.c, m.t)); p.plain, p.relief = m.plain[I], m.relief[I]; p.f = [(k[a], k[b], k[c], h) for a, b, c, h in F]; o.append(p)
    return o
def build(k):
    M = importlib.import_module(f'scene{k}');     D = Data(); GROUND = getattr(M, 'GROUND', (250, 200, 164)); P = pictures.all_of(); EVEN.update({n: float(norm(np.dstack([a, np.ones(a.shape[:2])]))[..., 2].mean()) for n, a in P.items() if a.shape[2] == 2}); cloud = []; S, G, still, boxes, names = {}, {}, [], [], {}; table = []
    def add(m, h=None, long=0, lit=False, reach=0):
        """reach: from how far it is worth drawing, 0 always."""
        if not lit: baked(m, M.SUN, M.WARM, M.COLD, GROUND)
        elif any(f[3].bump for f in m.f): c = m.c; baked(m, M.SUN, M.WARM, M.COLD, GROUND); m.plain = np.array(c)[:, :3]; m.c = [(*np.clip(np.array(q[:3])*1.35, 0, 255), q[3]) for q in c]
        q = -1
        if h and long: q = len(G); G[f'still {q}'] = h
        if h: v = np.array(h[0], float); boxes.append((v.min(0), v.max(0)))
        for k, p in enumerate(sides(m) if h else [m]): still.append((len(table), -1 if k else q, long, reach)); cloud.append(sown(p, len(cloud))); table.append(solid(D, p, P))
    M.stand(add); stood = len(table); M.solids(S, G)
    for n, m in S.items():
        if n.endswith('~'): continue
        names[n] = (len(table), np.linalg.norm(np.array(m.v), axis=1).max()); table.append(solid(D, m, P, S.get(n+'~')))
    D.painted(); hn = {n: i for i, n in enumerate(G)}; H = [hull(D, *G[n]) for n in G]; words = [w for *_, w in M.WORDS]; W = [D.picture('word '+w, word(w)) for w in words]
    s = Scene(names, hn, words); M.play(s, boxes); s.look(np.concatenate(cloud)); count = len(s.rows); assert count == M.BARS*112, count; rows = s.packed(); at = [D.put(r, 4) for r in rows]
    head = [count, D.put(struct.pack(f'<{len(at)}I', *at)), len(table), D.put(b''.join(table)), len(D.pics), D.put(b''.join(D.pics)), len(still), D.put(np.array(still, '<f4').tobytes()), len(W), D.put(struct.pack(f'<{len(W)}I', *W)), len(H), D.put(b''.join(H))]
    D.b[:48] = struct.pack('<12I', *head); open(f'build/scene{k}.bin', 'wb').write(D.b); open(f'build/scene{k}.pic', 'wb').write(D.shelf)
    print(f'scene {k}:', len(table), 'solids,', stood, 'still;', len(D.pics), 'pictures,', len(D.shelf)//1024, 'KB;', len(H), 'hulls;', count, 'pictures of', sum(map(len, rows))//1024, 'KB, items at most', max(len(i) for _, i in s.rows), '; the rest', (len(D.b)-sum(map(len, rows)))//1024, 'KB', flush=True)
if __name__ == '__main__':
    os.makedirs('build', exist_ok=True); some = [int(a) for a in sys.argv[1:] if a.isdigit()]
    if 'one' in sys.argv: build(some[0])
    else:
        jobs = [subprocess.Popen([sys.executable, 'gen/assets.py', 'one', str(k)]) for k in some or range(1, 7)]; bad = [j.wait() for j in jobs]
        if any(bad): sys.exit(1)
