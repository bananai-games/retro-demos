"""The cast from Axo Neon's own Blender builders (../../axo-neon/art/sprites.py, only read): the same
ellipsoids at the same places with few faces, and what the full model shows (eyes, mouth, belly,
the dark of the folds) baked onto one 128x128 sheet a figure. Writes assets/models/o-*.obj, whose
corners also carry a place on the sheet (vt), and assets/skin-*.png.

    blender -b --factory-startup --python art/originals.py
"""
import bpy, math, os
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'assets'); SRC = os.path.join(HERE, '..', '..', '..', 'axo-neon', 'art')
os.environ['SBB_ART'] = os.path.abspath(SRC).replace('\\', '/')
G = {'__name__': 'sprites'}; exec(compile(open(SRC+'/sprites.py', encoding='utf-8').read(), 'sprites.py', 'exec'), G)
sc = G['sc']; SCALE, FEET, SIDE, FINE = 64, 61, 128, 4      # a unit of Blender's; where the feet stand; the sheet, and how much larger it is baked

class Kit(G['Kit']):
    """The same figure without its outline, which the console draws; a thin one (an eye's) becomes a dark shape behind."""
    def __init__(s, *a, **k): super().__init__(*a, **k); s.root.rotation_euler = (0, 0, 0); s.parts = []; s.what = []
    def ell(s, loc, r, m, ol=True, rot=(0, 0, 0), fn=None):
        o = [super().ell(loc, r, m, False, rot, fn)]
        if ol and ol is not True: e = ol*(1.5 if r[0] > .18 else .5); o.append(super().ell(Vector(loc)+Vector((0, r[1]*.35, 0)), (r[0]+e, r[1]*.8, r[2]+e), s.ol, False, rot, fn))      # a mouth's is thinner, or it stops smiling
        s.parts.append(o); s.what.append((Vector(loc), Vector(r), Euler(G['rad'](*rot)).to_matrix())); return o[0]
G['Kit'] = Kit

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

sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'
for o in list(sc.collection.all_objects):
    if o.type == 'LIGHT': bpy.data.objects.remove(o, do_unlink=True)      # light comes from everywhere: the console adds its own
next(x for x in sc.world.node_tree.nodes if x.type == 'BACKGROUND').inputs[0].default_value = (1, 1, 1, 1); next(x for x in sc.world.node_tree.nodes if x.type == 'BACKGROUND').inputs[1].default_value = .8
def bake(low, parts, hide, im, far=.2, ahead=0):      # ahead: a face is looked at from the front, as it is drawn
    me = bpy.data.meshes.new('low'); me.from_pydata(low.v, [], low.f); uv = me.uv_layers.new(name='u')
    for l in me.loops: u, v = low.t[l.vertex_index]; uv.data[l.index].uv = (u/SIDE, 1-v/SIDE)
    me.normals_split_custom_set_from_vertices([Vector((0, -1, 0)) if i < ahead else n for i, n in enumerate(low.n)]); m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; me.materials.append(m)
    o = bpy.data.objects.new('low', me); sc.collection.objects.link(o)
    for q in hide: q.hide_render = True
    for q in sc.collection.all_objects: q.select_set(False)
    for q in parts: q.hide_render = False; q.select_set(True)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='COMBINED', use_selected_to_active=True, cage_extrusion=far, max_ray_distance=far*2.2, margin=3*FINE, use_clear=False)
    for q in hide: q.hide_render = False
    bpy.data.objects.remove(o, do_unlink=True)

def dull():      # no gloss: a sheet does not know where the eye is
    for m in bpy.data.materials:
        for q in m.node_tree.nodes if m.node_tree else ():
            if q.type == 'BSDF_PRINCIPLED': q.inputs['Specular IOR Level'].default_value = 0; q.inputs['Roughness'].default_value = 1
def axolotl(name, colours):
    k = G['axolotl'](colours, 'stand'); dull(); bpy.context.view_layer.update(); im = bpy.data.images.new('skin', SIDE*FINE, SIDE*FINE); im.generated_color = (0, 0, 0, 1); W = k.what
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
axolotl('pink', G['PINK'])
