"""What the scenes are directed with: a row for each picture, packed as src/main.c reads it (Row, Item)."""
import nv; from world import *; from nv import *; import world
f4 = lambda *a: np.array([x for q in a for x in (q if hasattr(q, '__len__') else [q])], '<f4').tobytes()
LOOK = {}
def torch_behind(s, flags, at, R): T = s.torch; return bool(T and flags & CASTS and ((at-V(*T[0]))@norm(s.at-V(*T[0])) < R*.3 or np.linalg.norm(at-V(*T[0]))-R > T[1]))
class Rows(Show):
    def row(s, eye, see, sun, key, up, down, fogged, fog, look=None, wide=900, lamps=(), t=0, rain=0, wet=-1, gloss=.6, bloom=.5, over=(0, 0, 0, 0), roll=0, muffle=0, torch=None, ground='cobble', tile=1/340, bump=26, sky='slide', skyv=(.35, .16, 1/2600, 0), web=None, webv=(.5, 1/420, 0, 0), confetti=0, pane=0):
        """lamps: (where, how far, colour), of which the four that matter most round `look` are kept. torch: (where, how far, how wide): then the great light comes
        from there, and `sun` does not matter. ground, tile, bump: the wet floor at height 0. sky, skyv: what shines in cars and glass. web: the light through water."""
        eye, see = V(*eye), V(*see); f = norm(see-eye); r = norm(np.cross(f, (0, 1, 0))); u = np.cross(r, f); c, d = np.cos(roll), np.sin(roll); r, u = r*c+u*d, u*c-r*d; look = see if look is None else V(*look)
        s.eye, s.R, s.items, s.at, s.wide, s.wet, s.torch = eye, np.stack([r, u, -f]), [], look, wide, wet, torch; T = torch or ((0, 0, 0), 1000, 1); L = sorted(lamps, key=lambda q: -max(q[2])*max(.001, 1-(np.linalg.norm(V(*q[0])-look)/(q[1]*1.6))**2)); f_ = lambda q: max(q[2])*max(.001, 1-(np.linalg.norm(V(*q[0])-look)/(q[1]*1.6))**2); low = f_(L[4]) if len(L) > 4 else 0; L = [(p, q, V(*c)*ease((f_((p, q, c))-low)/.25)) for p, q, c in L[:4]]; L = [*L, *[((0, -9999, 0), 1, (0, 0, 0))]*(4-len(L))]
        s.head = [f4(eye, s.R.ravel(), norm(sun), key, up, down, [x for p, q, c in L for x in (*p, q, *c, 0)], fogged, fog, look, wide, t, rain, wet, gloss, bloom, over, muffle), 0, f4(1), f4(3 if torch else 2 if web else 0, T[0], T[1], T[2], LOOK[ground], tile, bump, LOOK[sky], skyv, LOOK[web] if web else 0, webv, confetti, pane, (0,)*3)]; s.shown = 1; s.rows.append((s.head, s.items))
    def say(s, w, a=1): s.head[1] = s.words.index(w)+1; s.head[2] = f4(a)
    def put(s, name, at, m=np.eye(3), size=1., k=1., c=(255, 255, 255), a=255, flags=0, bend=(0, 0), first=None, last=0, plain=0):
        """plain: neither its shadow nor how it looks in the street matters."""
        i, r = s.names[name]; at = V(*at); last = last or name in THROUGH or a < 255; key = (0, FIRST[name]) if name in FIRST and not last else (2, -np.linalg.norm(at-s.eye)) if last else (1, i); R = r*size
        if a < 1: return
        flags |= LAST*(key[0] == 2)
        if key[0] == 1 and not plain and name not in world.STILL and np.linalg.norm(at-s.at)-R < s.wide*1.4: flags |= CASTS
        if torch_behind(s, flags, at, R): flags &= ~CASTS
        if s.wet > 0 and not plain and at[1]+R > 2 and s.seen(at*V(1, -1, 1), R): flags |= DOUBLED
        if key[0] and not s.seen(at, R):
            if not flags & (CASTS | DOUBLED): return
            flags |= UNSEEN
        pack = lambda i, flags: s.items.append((key, struct.pack('<3f2H4B9hH2h2H', *at, i, flags, *(int(np.clip(x, 0, 255)) for x in (c[2], c[1], c[0], a)), *q, int(np.clip(round(size*256), 1, 65535)), *(int(np.clip(b*1000, -32000, 32000)) for b in bend), int(np.clip(round(k*255), 0, 255)), 0))); q = np.clip(np.round(np.asarray(m)*8192), -32768, 32767).astype(int).ravel(); light = flags & (CASTS | DOUBLED)
        if light and name+'.' in s.names and np.linalg.norm(at-s.eye) > 700: pack(s.names[name+'.'][0], flags | UNSEEN); flags &= ~light          # who is not near throws the shadow of its plainer twin, and shows that in the street
        flags & UNSEEN and not flags & (CASTS | DOUBLED) or pack(i, flags)
    def packed(s): return [h[0]+struct.pack('<f', h[1])+h[2]+h[3]+struct.pack('<I', len(i))+b''.join(q for _, q in sorted(i, key=lambda q: q[0])) for h, i in s.rows]
    def glow(s, at, wide, c, a=255): s.spot('*glow', at, wide*32, c=c, a=a)
    def shaft(s, at, along, wide, long, a, c=(200, 226, 255)):
        """A beam of light that goes from `at` along `along`."""
        along = norm(along); r = norm(np.cross(along, V(*at)+along*long/2-s.eye)); m = V(*at)+along*long/2; k = max(1, wide/long); s.put('*ray', m, np.stack([r*wide/long, -along, np.cross(r, -along)*wide/long], 1), long/128, 1, c, a, last=1)
world.STILL = set(); world.THROUGH.add('*ray')
def neck(s, P, k):
    """The moray's body along the points P: the eel's own, in short pieces."""
    for i, (a, b) in enumerate(zip(P, P[1:])): d = b-a; n = np.linalg.norm(d); s.put('NECK', a, look(-d/n, (0, 0, 1) if abs(d[1]) > .8*n else (0, 1, 0)), k*(1-.03*i))
