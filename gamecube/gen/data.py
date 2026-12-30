"""python gen/data.py: all that the demo reads: build/scenes.bin, the solids and the pictures; build/rows.bin, the
director's rows, one a picture."""
import os, sys; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); sys.path[:0] = ['gen']
from concurrent.futures import ProcessPoolExecutor; from gx import *; import world, scene; from world import Show, FIRST, THROUGH; from stage import BAR
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import pictures as old
FIXED = 'white dry web gloss soap heaven ripple bubbles'.split(); f4 = lambda *a: np.array([x for q in a for x in (q if hasattr(q, '__len__') else [q])], '>f4').tobytes()
class Rows(Show):
    """The director: as the PS2's, with what the sun and the gold must see besides."""
    def row(s, eye, see, sun, warm, amb, sky, fogged, fog, look, wide, lamp=(0, 0, 0), lampc=(0, 0, 0), lampr=1, gold=None, t=0, level=0, sea=0, bloom=.5, muffle=0, over=(0, 0, 0, 0), a=(), b=(), shoal=(), roll=0):
        eye, see = V(*eye), V(*see); f = norm(see-eye); r = norm(np.cross(f, (0, 1, 0))); u = np.cross(r, f); c, d = np.cos(roll), np.sin(roll); r, u = r*c+u*d, u*c-r*d; s.eye, s.R, s.items, s.at, s.wide, s.gold, s.level = eye, np.stack([r, u, -f]), [], V(*look), wide, gold, level if sea > 0 else 1e9; k = lambda q, n: [*q, *[0]*(n-len(q))]
        s.head = [f4(eye, s.R.ravel(), norm(sun), warm, amb, sky, lamp, lampc, lampr, np.array(fogged)/255, fog, look, wide, gold if gold is not None else (0, 0, 0), gold is not None, t, level, sea, 1, bloom, muffle, over), 0, f4(k(a, 14), k(b, 14), k(shoal, 10))]; s.rows.append((s.head, s.items))
    def put(s, name, at, m=np.eye(3), size=1., k=1., c=(255, 255, 255), a=255, flags=0, bend=(0, 0), first=None, last=0):
        i, r = s.names[name]; at = V(*at); last = last or name in THROUGH or a < 255; key = (0, FIRST[name]) if name in FIRST else (2, -np.linalg.norm(at-s.eye)) if last else (1, i); base = name.rstrip('.')
        if a < 1: return
        flags |= LAST*(key[0] == 2) | DRY*(at[1] > s.level)
        if key[0] == 1 and base not in scene.STILL_LIT and np.linalg.norm(at-s.at)-r*size < s.wide*1.35: flags |= CASTS
        if s.gold is not None and key[0] == 1 and np.linalg.norm(at-s.gold)-r*size < 900 and not flags & GOLD and name != 'SAND': flags |= MIRRORED
        if key[0] and not s.seen(at, r*size):
            if not flags & (CASTS | MIRRORED): return
            flags |= UNSEEN
        q = np.clip(np.round(np.asarray(m)*8192), -32768, 32767).astype(int).ravel(); s.items.append((key, struct.pack('>3fH2B4B9hH2h', *at, i, int(np.clip(round(k*255), 0, 255)), flags, *(int(np.clip(x, 0, 255)) for x in (*c, a)), *q, int(np.clip(round(size*256), 1, 65535)), *(int(np.clip(b*1000, -32000, 32000)) for b in bend))))
    def packed(s): return [(b := h[0]+struct.pack('>f', h[1])+h[2]+struct.pack('>I', len(i))+b''.join(q for _, q in sorted(i, key=lambda q: q[0])))+bytes(-len(b) % 4) for h, i in s.rows]
def word(text, w=512, h=64, size=40):
    """In white with a dark edge; the font is Outfit (SIL OFL)."""
    k = 4; f = ImageFont.truetype('../dreamcast/assets/outfit-variable.ttf', size*k); f.set_variation_by_axes([800]); im = Image.new('L', (w*k, h*k)); ImageDraw.Draw(im).text((w*k/2, h*k/2), text, 255, f, anchor='mm')
    a = np.asarray(im.resize((w, h), Image.BOX))/255.; e = np.asarray(im.filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.GaussianBlur(5)).resize((w, h), Image.BOX))/255.; return np.dstack([a[..., None]*(255, 250, 240)+(1-a[..., None])*(14, 40, 70), np.maximum(a, e)*255])
def pictures():
    P = world.more(world.pictures()); n = 128; y, x = np.mgrid[:n, :n]/n; f = old.noise; full = lambda v, k=8: np.full((k, k, 3), float(v)); P['white'], P['dry'] = full(255), full(128)
    P['web'] = np.dstack([(.29+.71*(old.caustic(n)[..., 3]/255)**.8)*255]*3); P['ripple'] = np.dstack([128+118*np.clip(f(n, 71, 1.5)*.6, -1, 1)]*3+[128+118*np.clip(f(n, 72, 1.5)*.6, -1, 1)])
    x, y = x*2-1, y*2-1; r = np.clip(np.hypot(x, y)/.97, 0, 1); up = np.sqrt(1-r*r); d = np.dstack([x/.97, up, y/.97]); g = np.clip(d@norm(scene.SUN), 0, 1); c = old.mix((206, 232, 250), (52, 128, 226), np.clip(up*1.15, 0, 1)); w = np.clip(f(n, 73, 1.7)*.75, 0, 1)*np.clip(up*2.2, 0, 1); c = c*(1-w[..., None])+255*w[..., None]; P['heaven'] = np.clip(c+(255, 244, 214)*(g**60*1.4+.35*g**8)[..., None], 0, 255)
    im = Image.new('RGB', (512, 512), (96, 54, 14)); D = ImageDraw.Draw(im); q = np.random.default_rng(9)
    for _ in range(620):
        X, Y, R, l = *q.uniform(0, 512, 2), q.uniform(24, 34), q.uniform(.7, 1.1); sq = q.uniform(.55, 1)
        for ox in (-512, 0, 512):
            for oy in (-512, 0, 512):
                for e, col in ((1.12, (92, 50, 10)), (1, (255, 214, 110)), (.80, (206, 146, 44)), (.70, (250, 200, 92)), (.3, (214, 154, 52))): D.ellipse((X+ox-R*e, Y+oy-R*e*sq, X+ox+R*e, Y+oy+R*e*sq), tuple(int(min(255, v*l)) for v in col))
    P['coins'] = np.asarray(im.resize((256, 256), Image.LANCZOS)).astype(float)
    n = 256; y, x = np.mgrid[:n, :n]/n; k = np.floor(y*8).astype(int); u = y*8 % 1; e = np.clip(np.minimum(u, 1-u)*11, 0, 1); t = q.uniform(0, 1, 8)[k]; g = f(n, 74, 1.3, 9.); gaps = q.uniform(0, 1, 8)[k]; e = e*np.clip(np.abs((x-gaps+.5) % 1-.5)*90, .25, 1); c = old.mix((112, 74, 52), (214, 166, 120), np.clip(.42+.3*t+.24*g, 0, 1)); moss = np.clip(f(n, 75, 1.7)*1.1-.35, 0, .75)[..., None]; P['hull'] = (c*(1-moss)+np.array((88, 150, 112))*moss)*(.42+.58*e)[..., None]
    P['bubbles'] = P['soap']; return P
def some(a): names, words, looks, lo, hi = a; scene.LOOK.update(looks); s = Rows(names, words, 0); scene.play(s, lo, hi); return s.packed(), max(len(i) for _, i in s.rows)
def build():
    P = pictures(); D = Shelf(); S = {}; world.everybody(S); os.chdir('../gamecube'); scene.solids(S); names, table = {}, []; fixed = [D.picture(n, P[n], fmt=RGBA8 if n in ('soap', 'bubbles') else I8 if n in ('white', 'dry', 'web') else None, clamp=n in ('soap', 'gloss', 'heaven')) for n in FIXED]; motes = {n: D.picture(n+' alone', P[n], clamp=True) for n in ('glow', 'drop', 'soap', 'foamy')}; scene.LOOK.update(motes)
    used = lambda n: any(n.startswith(p) for p in scene.USES)
    for n, m in S.items(): n.endswith('~') or used(n) and names.setdefault(n, (len(names), float(np.linalg.norm(np.array(m.v), axis=1).max())))
    words = [w for *_, w in scene.WORDS]; N = scene.BARS*BAR; pool = ProcessPoolExecutor(8); R = list(pool.map(some, [(names, words, motes, a, min(N, a+80)) for a in range(0, N, 80)])); rows = [r for q, _ in R for r in q]; assert len(rows) == N
    for n in names: table.append(solid(D, S[n], P, S.get(n+'~'), world.SOFT.get(n)))
    W = [D.picture('word '+w, word(w), clamp=True) for w in words]; at = np.cumsum([0]+[len(r) for r in rows[:-1]]); head = [0x47430001, N, D.put(at.astype('>u4').tobytes()), len(table), D.put(b''.join(table)), len(D.pics), D.put(b''.join(D.pics)), len(W), D.put(struct.pack(f'>{len(W)}I', *W)), *fixed]; D.b[:68] = struct.pack('>17I', *head); open('build/scenes.bin', 'wb').write(D.b); open('build/rows.bin', 'wb').write(b''.join(rows)); print(len(table), 'solids,', len(D.pics), 'pictures,', len(D.b) >> 10, 'KB;', N, 'rows of', sum(map(len, rows)) >> 10, 'KB, at most', max(m for _, m in R), 'items')
if __name__ == '__main__': build()
