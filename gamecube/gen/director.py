"""What the scenes are directed with: a row for each picture, packed as src/main.c reads it (Row, Item)."""
import gx; from world import *; from gx import *; import world
f4 = lambda *a: np.array([x for q in a for x in (q if hasattr(q, '__len__') else [q])], '>f4').tobytes(); LOOK = {}
STILL_LIT = {'SAND', 'SAND_FAR'}          # throw no shadow
class Rows(Show):
    """The director: as the PS2's, with what the sun, the gold and the still water must see besides."""
    def row(s, eye, see, sun, warm, amb, sky, fogged, fog, look=None, wide=900, lamp=(0, 0, 0), lampc=(0, 0, 0), lampr=1, gold=None, t=0, level=0, sea=0, bloom=.5, muffle=0, over=(0, 0, 0, 0), a=(), b=(), shoal=(), roll=0, net='web', netk=1, heaven='heaven', tint=(0, 0, 0), mirror=None, shine=.5, torch=None, edge=None, level2=0, sway=0, flow=0, lan=(), bursts=()):
        """torch: (where, how wide, from, to): then the light comes from there, and sun says where it does not look. mirror: the height of what reflects."""
        eye, see = V(*eye), V(*see); f = norm(see-eye); r = norm(np.cross(f, (0, 1, 0))); u = np.cross(r, f); c, d = np.cos(roll), np.sin(roll); r, u = r*c+u*d, u*c-r*d; look = see if look is None else look
        s.eye, s.R, s.items, s.at, s.wide, s.gold, s.level, s.mirror, s.torch = eye, np.stack([r, u, -f]), [], V(*look), wide, gold, level if sea > 0 and net != 'leaves' else 1e9, mirror, torch; k = lambda q, n: [*q, *[0]*(n-len(q))]; T = torch or ((0, 0, 0), 60, 40, 1000)
        s.head = [f4(eye, s.R.ravel(), norm(sun), warm, amb, sky, lamp, lampc, lampr, np.array(fogged)/255, fog, look, wide, gold if gold is not None else (0, 0, 0), gold is not None, t, level, sea, 1, bloom, muffle, over), 0,
                  f4(k(a, 14), k(b, 14), k(shoal, 10), LOOK.get(net, 0), netk, LOOK.get(heaven, 0), tint, mirror is not None, mirror or 0, shine, torch is not None, T[0], T[2], T[3], T[1], -1e5 if edge is None else edge, level2, sway, flow, k(lan, 8), [x for q in [*bursts, *[()]*6][:6] for x in k([y for z in q for y in (z if hasattr(z, '__len__') else [z])], 8)])]; s.rows.append((s.head, s.items))
    def put(s, name, at, m=np.eye(3), size=1., k=1., c=(255, 255, 255), a=255, flags=0, bend=(0, 0), first=None, last=0, plain=0):
        """plain: neither its shadow nor what it does in a mirror matters."""
        i, r = s.names[name]; at = V(*at); last = last or name in THROUGH or a < 255; key = (0, FIRST[name]) if name in FIRST else (2, -np.linalg.norm(at-s.eye)) if last else (1, i); base = name.rstrip('.'); R = r*size
        if a < 1: return
        flags |= LAST*(key[0] == 2) | DRY*(at[1] > s.level)
        if key[0] == 1 and not plain and base not in STILL_LIT and np.linalg.norm(at-s.at)-R < s.wide*1.35: flags |= CASTS
        if s.torch and flags & CASTS and ((at-V(*s.torch[0]))@(s.at-V(*s.torch[0])) < 0 and R < 400 or np.linalg.norm(at-V(*s.torch[0]))-R > s.torch[3]): flags &= ~CASTS
        if s.gold is not None and key[0] == 1 and np.linalg.norm(at-s.gold)-R < 900 and not flags & GOLD and name != 'SAND': flags |= MIRRORED
        if s.mirror is not None and not plain and not flags & FLOOR and base != 'BUBBLE' and base != 'GREAT' and at[1]+R > s.mirror+4 and s.seen(at*V(1, -1, 1)+V(0, 2*s.mirror, 0), R): flags |= DOUBLED
        if key[0] and not s.seen(at, R):
            if not flags & (CASTS | MIRRORED | DOUBLED): return
            flags |= UNSEEN
        q = np.clip(np.round(np.asarray(m)*8192), -32768, 32767).astype(int).ravel(); s.items.append((key, struct.pack('>3f2H4B9hH2h2H', *at, i, flags, *(int(np.clip(x, 0, 255)) for x in (*c, a)), *q, int(np.clip(round(size*256), 1, 65535)), *(int(np.clip(b*1000, -32000, 32000)) for b in bend), int(np.clip(round(k*255), 0, 255)), 0)))
    def packed(s): return [(b := h[0]+struct.pack('>f', h[1])+h[2]+struct.pack('>I', len(i))+b''.join(q for _, q in sorted(i, key=lambda q: q[0])))+bytes(-len(b) % 32) for h, i in s.rows]
def shaft(s, at, along, wide, long, a, c=(190, 246, 236)):
    """A beam of light that comes from `along`."""
    r = norm(np.cross(at-s.eye, along)); s.put('*shaft', at, np.stack([r*wide/long, along, np.cross(r, along)*wide/long], 1), long/64, 1, c, a, last=1)
def title(s, b, words): [s.say(w) for q0, q1, w in words if q0 <= b < q1]
