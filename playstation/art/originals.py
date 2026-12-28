"""The cast from Axo Neon's own Blender builders (../../axo-neon/art/sprites.py, only read): the same
ellipsoids at the same places with few faces, and what the full model shows (eyes, mouth, belly,
the dark of the folds) baked onto one 128x128 sheet a figure. Writes assets/models/o-*.obj, whose
corners also carry a place on the sheet (vt), and assets/skin-*.png.

    blender -b --factory-startup --python art/originals.py
"""
import bpy, math, os, sys
ASKED = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; sys.argv = []      # sprites.py would draw its own pictures if it saw names
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'assets'); SRC = os.path.join(HERE, '..', '..', '..', 'axo-neon', 'art')
os.environ['SBB_ART'] = os.path.abspath(SRC).replace('\\', '/')
G = {'__name__': 'sprites'}; exec(compile(open(SRC+'/sprites.py', encoding='utf-8').read(), 'sprites.py', 'exec'), G)
sc = G['sc']; SCALE, FEET, SIDE, FINE = 64, 61, 128, 4      # a unit of Blender's; where the feet stand; the sheet, and how much larger it is baked

class Kit(G['Kit']):
    wide = 0
    """The same figure without its outline, which the console draws; a thin one (an eye's) becomes a dark shape behind."""
    def __init__(s, *a, **k): super().__init__(*a, **k); s.root.rotation_euler = (0, 0, 0); s.parts = []; s.what = []; s.more = []; s.smile = Kit.wide
    def add(s, me, loc, m, ol): return super().add(me, loc, m, False)
    def note(s, objs, kind, loc, r, M, m, ol, fn=None): s.parts.append(objs); s.what.append((Vector(loc), Vector(r), M)); s.more.append((kind, m[0] if isinstance(m, tuple) else m, ol, fn))
    def cone(s, a, d, r, l, m, ol=True, tip=.12): o = super().cone(a, d, r, l, m, False, tip); d = Vector(d).normalized(); s.note([o], 'cone', a, (r, r*tip, l), d.to_track_quat('Z', 'Y').to_matrix(), m, ol); return o
    def ell(s, loc, r, m, ol=True, rot=(0, 0, 0), fn=None):
        if s.smile and m == '#8c1f45': r = (r[0]*1.6, r[1], r[2]*1.3)
        o = [super().ell(loc, r, m, False, rot, fn)]
        if ol and ol is not True: e = ol*(1.5 if r[0] > .21 or m == WHITE else .45); o.append(super().ell(Vector(loc)+Vector((0, r[1]*.35, 0)), (r[0]+e, r[1]*.8, r[2]+e), s.ol, False, rot, fn))      # a mouth's is thinner, or it stops smiling
        s.note(o, 'ell', loc, r, Euler(G['rad'](*rot)).to_matrix(), m, ol, fn); return o[0]
G['Kit'] = Kit; WHITE = G['WHITE']

class Low:
    """A mesh of few faces in Blender's space, every corner with its look and its place on the sheet."""
    def __init__(s): s.v = []; s.n = []; s.t = []; s.f = []
    def ball(s, what, axis, seg, front, back, F, B):
        """an ellipsoid whose rings go round `axis`, so that a face has no seam; F and B: middle and radii on the sheet"""
        loc, r, M = what; a = [Vector(q) for q in dict(front=((0, -1, 0), (1, 0, 0), (0, 0, 1)), side=((1, 0, 0), (0, 1, 0), (0, 0, 1)), up=((0, 0, 1), (1, 0, 0), (0, 1, 0)))[axis]]
        for rings, sgn, C in ((front, 1, F), (back, -1, B)):
            at = []
            for th in [0]+list(rings):
                row = []
                for k in range(seg if th else 1):
                    p = 2*math.pi*(k+.5)/seg; e = a[1]*math.cos(p)+a[2]*math.sin(p); u = a[0]*sgn*math.cos(math.radians(th))+e*math.sin(math.radians(th)); row.append(len(s.v))
                    s.v.append(loc+M@Vector([u[i]*r[i] for i in range(3)])); s.n.append((M@Vector([u[i]/r[i] for i in range(3)])).normalized()); s.t.append((C[0]+C[2]*th/90*math.cos(p), C[1]-C[3]*th/90*math.sin(p)))
                at.append(row)
            for q, w in zip(at, at[1:]):
                for k in range(seg): j = (k+1) % seg; s.f.append((q[0], w[k], w[j]) if len(q) == 1 else (q[k], w[k], w[j], q[j]))
        return s
    def cushion(s, rim, spine, thick, box, put):
        """a flat thing: its rim, and a line inside raised on both sides; both sides show the same piece of the sheet"""
        xs = [p[0] for p in rim]; zs = [p[1] for p in rim]; uv = lambda x, z: (box[0]+(box[2]-box[0])*(x-min(xs))/(max(xs)-min(xs)), box[3]-(box[3]-box[1])*(z-min(zs))/(max(zs)-min(zs)))
        for sg in (1, -1):      # the front last: its picture stays
            b = len(s.v); n = len(rim)
            for x, z in rim: s.v.append(put(x, 0, z)); s.n.append((put(x, sg*.5, z+(.6 if z > 0 else -.6))-put(x, 0, z)).normalized()); s.t.append(uv(x, z))
            for x in spine: s.v.append(put(x, sg*thick, 0)); s.n.append((put(x, sg, 0)-put(x, 0, 0)).normalized()); s.t.append(uv(x, 0))
            near = [min(range(len(spine)), key=lambda i: abs(spine[i]-x)) for x, _ in rim]
            for k in range(n):
                j = (k+1) % n; s.f.append((b+k, b+j, b+n+near[k]))
                if near[k] != near[j]: s.f.append((b+j, b+n+near[j], b+n+near[k]))
        return s
    def turned(s):      # every face seen from the side its corners look to
        for i, f in enumerate(s.f):
            c = (s.v[f[1]]-s.v[f[0]]).cross(s.v[f[2]]-s.v[f[0]])
            if c.dot(sum((s.n[k] for k in f), Vector())) < 0: s.f[i] = f[::-1]
        return s
    def save(s, name, to):
        L = ['# made by art/originals.py']; back = to.to_3x3()
        for v in s.v: p = to@v; L.append('v %.2f %.2f %.2f 150 150 150' % (p.x*SCALE, p.z*SCALE, -p.y*SCALE))
        for n in s.n: p = (back@n).normalized(); L.append('vn %.3f %.3f %.3f' % (p.x, p.z, -p.y))
        L += ['vt %d %d' % (round(min(SIDE-1, max(0, u))), round(min(SIDE-1, max(0, v)))) for u, v in s.t]+['f '+' '.join(str(i+1) for i in f) for f in s.f]
        open(f'{OUT}/models/o-{name}.obj', 'w').write('\n'.join(L)+'\n'); print('MODEL', name, len(s.v), 'corners', sum(len(f)-2 for f in s.f), 'triangles')

sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.device = 'CPU'
for o in list(sc.collection.all_objects):
    if o.type == 'LIGHT': bpy.data.objects.remove(o, do_unlink=True)      # light comes from everywhere: the console adds its own
next(x for x in sc.world.node_tree.nodes if x.type == 'BACKGROUND').inputs[0].default_value = (1, 1, 1, 1); next(x for x in sc.world.node_tree.nodes if x.type == 'BACKGROUND').inputs[1].default_value = .8
def joined(parts):
    """all of them as one mesh: they would be baked one after the other, each as slowly as all"""
    V = []; F = []; I = []; T = []; bpy.context.view_layer.update()
    for q in parts:
        b = len(V); V += [q.matrix_world@v.co for v in q.data.vertices]; m = q.data.materials[0]; m in T or T.append(m)
        for f in q.data.polygons: F.append([b+i for i in f.vertices]); I.append(T.index(m))
    me = bpy.data.meshes.new('all'); me.from_pydata(V, [], F); [me.materials.append(m) for m in T]; me.polygons.foreach_set('material_index', I); me.polygons.foreach_set('use_smooth', [True]*len(F)); o = bpy.data.objects.new('all', me); sc.collection.objects.link(o); return o
def bake(low, parts, hide, im, far=.2, ahead=0):      # ahead: a face is looked at from the front, as it is drawn
    me = bpy.data.meshes.new('low'); me.from_pydata(low.v, [], low.f); uv = me.uv_layers.new(name='u')
    for l in me.loops: u, v = low.t[l.vertex_index]; uv.data[l.index].uv = (u/SIDE, 1-v/SIDE)
    me.normals_split_custom_set_from_vertices([Vector((0, -1, 0)) if i < ahead else n for i, n in enumerate(low.n)]); m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; me.materials.append(m)
    o = bpy.data.objects.new('low', me); sc.collection.objects.link(o)
    hide = [*hide, *parts]; one = joined(parts)
    for q in hide: q.hide_render = True
    for q in sc.collection.all_objects: q.select_set(False)
    one.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='COMBINED', use_selected_to_active=True, cage_extrusion=far, max_ray_distance=far*2.2, margin=3*FINE, use_clear=False)
    for q in hide: q.hide_render = False
    bpy.data.objects.remove(o, do_unlink=True); bpy.data.objects.remove(one, do_unlink=True)

def dull():      # no gloss: a sheet does not know where the eye is
    for m in bpy.data.materials:
        for q in m.node_tree.nodes if m.node_tree else ():
            if q.type == 'BSDF_PRINCIPLED': q.inputs['Specular IOR Level'].default_value = 0; q.inputs['Roughness'].default_value = 1
def axolotl(name, colours):
    Kit.wide = 1; k = G['axolotl'](colours, 'stand'); Kit.wide = 0; dull(); bpy.context.view_layer.update(); im = bpy.data.images.new('skin', SIDE*FINE, SIDE*FINE); im.generated_color = (0, 0, 0, 1); W = k.what
    of = lambda *n: [o for i in n for o in k.parts[i]]; every = [o for p in k.parts for o in p]; gills = of(*range(9, 21), *range(25, 37)); limbs = of(4, 5, 6, 7)
    unit = Matrix.Translation((0, 0, -FEET/SCALE)); piece = lambda low, idx, hide, nm, to: (low.turned(), bake(low, of(*idx), [o for o in hide if o not in of(*idx)], im), low.save(nm, to))
    whole = Low().ball(W[8], 'front', 14, (24, 46, 68, 90), (30, 60, 90), (44, 40, 43, 39), (108, 19, 18, 18)); whole.turned(); bake(whole, of(8, 21, 22, 23, 24, 37, 38, 39, 40, 41, 42), gills+limbs+of(0, 1, 2, 3), im, .32, 1+14*3)
    torso = Low().ball(W[2], 'front', 10, (32, 62, 90), (45, 90), (108, 57, 18, 18), (108, 91, 14, 14)); torso.turned(); bake(torso, of(2, 3), gills+limbs+of(0, 1), im, .06)
    b = len(whole.v); whole.v += torso.v; whole.n += torso.n; whole.t += torso.t; whole.f += [tuple(i+b for i in f) for f in torso.f]; whole.save(name, unit)
    l = .56; t = math.radians(18); at = Vector((.62, .12, 1.22+.5*math.sin(t))); R = Euler((0, -t, 0)).to_matrix(); put = lambda x, y, z: at+R@Vector((x, x*.25+y, z))      # one gill of the six, on its own
    rim = [(-.06, .07), (.13, .1), (.24, .18), (.33, .11), (.41, .18), (.49, .12), (.6, .15), (.69, 0)]; rim += [(x, -z) for x, z in rim[-2::-1]]
    g = Low().cushion(rim, (.12, .5), .11, (1, 83, 66, 107), put); piece(g, range(29, 33), every, name+'-gill', Matrix((R.to_4x4()@Matrix.Identity(4))).inverted()@Matrix.Translation(-at))
    loc, r, M = W[7]; stand = Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))).to_4x4()      # the arm, along x from the shoulder
    piece(Low().ball(W[7], 'front', 6, (50, 90), (50, 90), (82, 118, 9, 9), (82, 118, 9, 9)), [7], every, name+'-arm', Matrix.Translation((.17, 0, 0))@stand@M.to_4x4().inverted()@Matrix.Translation(-loc))
    piece(Low().ball(W[6], 'up', 8, (50, 90), (90,), (104, 117, 10, 10), (104, 117, 10, 10)), [6], every, name+'-leg', Matrix.Translation((-.27, 0, -.36)))
    a = Low().ball(W[0], 'side', 8, (50, 90), (50, 90), (18, 118, 16, 9), (18, 118, 16, 9)); a.turned(); bake(a, of(0), [o for o in every if o not in of(0)], im)
    f = Low().ball(W[1], 'side', 8, (90,), (90,), (54, 118, 16, 9), (54, 118, 16, 9)); f.turned(); bake(f, of(1), [o for o in every if o not in of(1)], im)
    b = len(a.v); a.v += f.v; a.n += f.n; a.t += f.t; a.f += [tuple(i+b for i in q) for q in f.f]; a.save(name+'-tail', Matrix.Translation((0, -.2, -.42)))
    im.scale(SIDE, SIDE); im.filepath_raw = os.path.abspath(f'{OUT}/skin-{name}.png'); im.file_format = 'PNG'; im.save(); k.drop()

# ---- the animals of the reef and the giants: one solid each, in two poses with the same corners
FRONT = [(44, 40, 43, 39), (108, 57, 18, 18), (20, 101, 18, 18), (59, 101, 18, 18)]; BACK = [(108, 19, 18, 18), (108, 91, 14, 14)]
def put(low, v, n, t): low.v.append(v); low.n.append(n.normalized()); low.t.append(t); return len(low.v)-1
def egg(low, what, fn, seg, rings, F, B, dot, side_on=False):
    """an ellipsoid, bent as the game bends it (fn); F and B: its places on the sheet, or one dot of colour"""
    fn = fn or (lambda v: v); loc, r, M = what
    def at(u): p = Vector(fn(u)); return loc+M@Vector([p[i]*r[i] for i in range(3)])
    for sgn, C, R in ((1, F, rings), (-1, B, rings)):
        aim = (lambda c, x, z: Vector((sgn*c, x, z))) if side_on else (lambda c, x, z: Vector((x, -sgn*c, z)))      # drawn on from the front, or from both sides
        row0 = [put(low, at(aim(1, 0, 0)), M@aim(1, 0, 0), C[:2] if C else dot)]
        for th in R:
            row = []; s, c = math.sin(math.radians(th)), math.cos(math.radians(th))
            for k in range(seg): p = 2*math.pi*(k+.5)/seg; u = aim(c, s*math.cos(p), s*math.sin(p)); row.append(put(low, at(u), M@Vector([u[i]/r[i] for i in range(3)]), (C[0]+C[2]*th/90*math.cos(p), C[1]-C[3]*th/90*math.sin(p)) if C else dot))
            for k in range(seg): j = (k+1) % seg; low.f.append((row0[0], row[k], row[j]) if len(row0) == 1 else (row0[k], row[k], row[j], row0[j]))
            row0 = row
def bean(low, what, fn, dot, seg, two):
    """a small one, along its longest axis: a ring or two and its ends"""
    fn = fn or (lambda v: v); loc, r, M = what; a = max(range(3), key=lambda i: r[i]); b, c = [i for i in range(3) if i != a]; rows = []
    for h in ((-1, -.55, .55, 1) if two else (-1, 0, 1)):
        row = []
        for k in range(1 if abs(h) == 1 else seg):
            p = 2*math.pi*(k+.5)/seg; q = math.sqrt(1-h*h)*(1.08 if two else 1.12); u = Vector((0, 0, 0)); u[a] = h; u[b] = q*math.cos(p); u[c] = q*math.sin(p); w = Vector(fn(u)); row.append(put(low, loc+M@Vector([w[i]*r[i] for i in range(3)]), M@Vector([u[i]/r[i] for i in range(3)]), dot))
        rows.append(row)
    for q, w in zip(rows, rows[1:]):
        for k in range(seg): j = (k+1) % seg; low.f.append((q[0], w[k], w[j]) if len(q) == 1 else (w[0], q[j], q[k]) if len(w) == 1 else (q[k], w[k], w[j], q[j]))
def spike(low, what, dot, seg):
    a, (r0, r1, l), M = what; d = M@Vector((0, 0, 1)); ring = lambda r, z, up: [put(low, a+M@Vector((r*math.cos(p), r*math.sin(p), z)), M@Vector((math.cos(p), math.sin(p), up)), dot) for p in (2*math.pi*(k+.5)/seg for k in range(seg))]
    q = ring(r0, 0, .2)
    if r1 < r0*.6: t = put(low, a+d*l, d, dot); low.f += [(q[k], q[(k+1) % seg], t) for k in range(seg)]
    else: w = ring(r1, l, .4); t = put(low, a+d*l, d, dot); low.f += [(q[k], q[(k+1) % seg], w[(k+1) % seg], w[k]) for k in range(seg)]+[(w[k], w[(k+1) % seg], t) for k in range(seg)]
def rope(low, whats, dots, seg):
    """beads in a row, as one tube through their middles"""
    P = [w[0] for w in whats]; R = [sorted(w[1])[1] for w in whats]; n = len(P); T = [(P[min(n-1, i+1)]-P[max(0, i-1)]).normalized() for i in range(n)]; P = [P[0]-T[0]*R[0]*.4]+P[1:-1]+[P[-1]+T[-1]*R[-1]*.3]; side = T[0].cross(Vector((0, 1, 0)) if abs(T[0].y) < .8 else Vector((1, 0, 0))).normalized(); rows = []
    for p, r, t, c in zip(P, R, T, dots): side = (side-t*side.dot(t)).normalized(); up = t.cross(side); rows.append([put(low, p+(side*math.cos(a)+up*math.sin(a))*r, side*math.cos(a)+up*math.sin(a), c) for a in (2*math.pi*k/seg for k in range(seg))])
    for q, w in zip(rows, rows[1:]): low.f += [(q[k], q[(k+1) % seg], w[(k+1) % seg], w[k]) for k in range(seg)]
    for i, s in ((0, -1), (-1, 1)): e = put(low, P[i]+T[i]*R[i]*.8*s, T[i]*s, dots[i]); low.f += [(rows[i][k], rows[i][(k+1) % seg], e) for k in range(seg)]
def off(p, w): loc, r, M = w; q = M.transposed()@(p-loc); l = Vector([q[i]/r[i] for i in range(3)]).length; return max(0, l-1)*min(r)      # what has its middle inside is drawn on it
def shape(k, ropes, mains, how, plan=None):      # plan: what the first pose decided
    """which pieces are solids and which are only drawn on them; and the corners"""
    W, X = k.what, k.more; n = len(W); ropes = [[i % n for i in q] for q in ropes]; tied = {i for q in ropes for i in q}
    big = max((i for i in range(n) if X[i][0] == 'ell' and X[i][2] is True), key=lambda i: W[i][1].x*W[i][1].y*W[i][1].z) if how.get('body') is None else how['body'](W, X); M = [big]+[i for i in range(n) if mains and mains(W[i], X[i])]; own = {m: [m] for m in M}; solid = []
    for i in range(n):
        if i in M or i in tied: continue
        near = min(M, key=lambda m: off(W[i][0], W[m])); (solid if X[i][2] is True or off(W[i][0], W[near]) > how.get('far', .3) else own[near]).append(i)
    if plan: M, own, solid = plan
    look = {}; dot = lambda c: look.setdefault(c, (3+6*len(look), 124)); low = Low(); spans = []
    for j, m in enumerate(M):
        b = len(low.v); seg, rings = how['seg'] if j == 0 else (8, [50, 90]); beside = how.get('beside'); egg(low, W[m], X[m][3], seg, rings, *(((32, 31+58*j, 30, 28), (95, 31+58*j, 30, 28)) if beside else (FRONT[j], BACK[j] if j == 0 else None)), dot(X[m][1]), beside); spans.append((own[m], b, len(low.v), 0 if beside else 1+seg*(len(rings)-1)))
    for q in ropes: rope(low, [W[i] for i in q], [dot(X[i][1]) for i in q], how.get('round', 4))
    for i in solid:
        r = W[i][1]; s = max(r)
        if X[i][0] == 'cone': spike(low, W[i], dot(X[i][1]), 4 if r[0] > .15 else 3)
        else: bean(low, W[i], X[i][3], dot(X[i][1]), 6 if s > .25 else 5 if s > .12 else 4, s > .17)
    return low, spans, look, (M, own, solid)
def lines(low, faces, second):
    L = ['# made by art/originals.py']; P = lambda p: (p.x*SCALE, p.z*SCALE-FEET, -p.y*SCALE)
    L += ['v %.2f %.2f %.2f 150 150 150' % P(v) for v in low.v]+['vn %.3f %.3f %.3f' % (n.x, n.z, -n.y) for n in low.n]
    if second: L += ['w %.2f %.2f %.2f' % P(v) for v in second.v]+['wn %.3f %.3f %.3f' % (n.x, n.z, -n.y) for n in second.n]
    return L+['vt %d %d' % (round(min(SIDE-1, max(0, u))), round(min(SIDE-1, max(0, v)))) for u, v in low.t]+['f '+' '.join(str(i+1) for i in f) for f in faces]
def write(name, low, second, im):
    open(f'{OUT}/models/o-{name}.obj', 'w').write('\n'.join(lines(low, low.f, second))+'\n'); print('MODEL', name, len(low.v), 'corners', sum(len(f)-2 for f in low.f), 'triangles')
    im.scale(SIDE, SIDE); im.filepath_raw = os.path.abspath(f'{OUT}/skin-{name}.png'); im.file_format = 'PNG'; im.save()
def sheet(): im = bpy.data.images.new('skin', SIDE*FINE, SIDE*FINE); im.generated_color = (0, 0, 0, 1); dull(); bpy.context.view_layer.update(); return im
def animal(name, make, ropes=(), mains=None, **how):
    how.setdefault('seg', (10, [30, 60, 90])); a = make(0); low, spans, look, plan = shape(a, ropes, mains, how); im = sheet(); every = [o for p in a.parts for o in p]; low.turned()
    for idx, b, e, ahead in spans:
        one = Low(); one.v, one.n, one.t = low.v[b:e], low.n[b:e], low.t[b:e]; one.f = [tuple(i-b for i in f) for f in low.f if b <= f[0] < e]; mine = [o for i in idx for o in a.parts[i]]; bake(one, mine, [o for o in every if o not in mine], im, how.get('reach', .3), ahead)
    a.drop(); b = make(1); second = shape(b, ropes, mains, how, plan)[0]; b.drop(); assert len(second.v) == len(low.v), (len(second.v), len(low.v))
    import numpy as np
    px = np.array(im.pixels[:], 'f4').reshape(SIDE*FINE, SIDE*FINE, 4)
    for c, (x, y) in look.items(): v = 1-y/SIDE; X, Y = int(x*FINE), int((SIDE-y)*FINE); px[Y-3*FINE:Y+4*FINE, X-3*FINE:X+3*FINE] = [int(c[i:i+2], 16)/255 for i in (1, 3, 5)]+[1]
    im.pixels[:] = px.ravel(); assert len(look) < 21; write(name, low, second, im)
def long(name, k, rings, radius, spine):
    """a tube: its front half on one strip of the sheet, its back half on another"""
    low = Low(); n = len(rings)
    for h in (0, 1):
        for i, z in enumerate(rings):
            for j in range(4): a = math.pi*(h+j/3); c, y, up = spine(z); d = c*math.cos(a)-y*math.sin(a); put(low, up+d*radius(z)*1.04, d, (2+38*j/3+44*h, 1+125*i/(n-1)))
        for i in range(n-1):
            for j in range(3): b = h*n*4+i*4+j; low.f.append((b, b+1, b+5, b+4))
    low.turned(); im = sheet(); bake(low, k.objs[1:], [], im, .1); k.drop(); write(name, low, None, im)
ANIMALS = dict(
    urchin=dict(), crab=dict(mains=lambda w, x: x[1] == WHITE and w[1].x > .2 and x[0] == 'ell'), puffer=dict(), jelly=dict(ropes=[range(i*4, i*4+4) for i in range(6)]),
    hermit=dict(mains=lambda w, x: x[1] == WHITE and w[1].x > .18 and x[0] == 'ell', body=lambda W, X: next(i for i, w in enumerate(W) if abs(w[1].x-.52) < .001)), cuttle=dict(ropes=[range(20+i*4, 24+i*4) for i in range(6)]),
    octopus=dict(ropes=[range(i*5, i*5+5) for i in range(7)]), star=dict(ropes=[range(i*8, i*8+5) for i in range(5)], round=5))
def cast(name):
    if name in ('pink', 'blue', 'gold', 'plum'): axolotl(name, G[dict(pink='PINK', blue='TEAL', gold='YELLOW', plum='VIOLET')[name]])
    elif name in ANIMALS: animal(name, lambda f: dict(G['FRAMES'])[f'{name}-calm{f}'](), **ANIMALS[name])
    elif name == 'hunter': animal(name, G['hunter'], ropes=[range(-7, -1)], seg=(12, [24, 46, 68, 90]))
    elif name == 'boss': animal(name, lambda f: G['boss'](('swim0', 'swim1')[f]), ropes=[range(-9, -1)], seg=(14, [22, 44, 66, 90]), far=.42)
    elif name == 'kingcrab': animal(name, lambda f: G['kingcrab'](('walk0', 'ready')[f]), mains=lambda w, x: x[1] == WHITE and w[1].x > .2 and x[0] == 'ell', seg=(12, [30, 60, 90]))
    elif name == 'kraken': animal(name, lambda f: G['kraken'](('idle0', 'idle1')[f]), ropes=[range(6, 12), range(12, 18)], seg=(12, [24, 46, 68, 90]), round=5)
    elif name == 'moray': animal(name, lambda f: G['moray'](('swim0', 'swim1')[f]), mains=lambda w, x: abs(w[1].x-.37) < .001, beside=True, seg=(10, [30, 60, 90]))
    elif name == 'arm': r = lambda z: .05+.155*max(0, z/5.04)**.7; long(name, G['arm'](0), [5.04*(i/13)**.9 for i in range(14)], r, lambda z: (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, z+.09))))
    elif name == 'eel': r = lambda z: .03+.29*min(1, z/3.42*1.5)**.62*(.82+.18*z/3.42); long(name, G['eel'](0), [3.42*i/12 for i in range(13)], r, lambda z: (Vector((0, 0, 1)), Vector((0, 1, 0)), Vector((z+.02, 0, 0))))
CAST = 'pink blue gold plum urchin crab puffer jelly hermit cuttle octopus star hunter boss kingcrab kraken moray arm eel'.split()
for name in (ASKED or CAST): cast(name)
