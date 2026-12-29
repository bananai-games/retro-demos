"""blender -b --factory-startup -P art/lighter.py: assets/models, the demos' models with fewer faces,
from the PlayStation demo's (which art/originals.py there took from the Blender originals)."""
import bpy, os
SRC, OUT = '../playstation/assets/models/', 'assets/models/'
HOW = {'o-pink': .56, 'o-pink-arm': .5, 'o-pink-gill': .42, 'o-pink-leg': .5, 'o-pink-tail': .45, 'o-boss': .42}
def read(n):
    V, K, T, F = [], [], [], []
    for l in open(SRC+n+'.obj'):
        w = l.split()
        if not w: continue
        if w[0] == 'v': V.append([float(x) for x in w[1:4]]); K.append(w[4:7])
        elif w[0] == 'vt': T.append((float(w[1])/128, float(w[2])/128))
        elif w[0] == 'f': F.append([int(x)-1 for x in w[1:]])
    return V, K, T, F
for n, k in HOW.items():
    V, K, T, F = read(n); m = bpy.data.meshes.new(n)
    at, first, to = {}, [], []                      # corners in one place become one
    for v in V:
        q = tuple(round(x, 1) for x in v)
        if q not in at: at[q] = len(first); first.append(v)
        to.append(at[q])
    G = [f for f in F if len({to[i] for i in f}) == len(f)]; m.from_pydata(first, [], [[to[i] for i in f] for f in G]); m.validate()
    if T:
        u = m.uv_layers.new()
        for p, f in zip(m.polygons, G):
            for l, i in zip(p.loop_indices, f): u.data[l].uv = T[i]
    o = bpy.data.objects.new(n, m); bpy.context.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = k; d.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); u = e.uv_layers.active; P, S, C = {}, [], []
    for p in e.polygons:
        f = []
        for l, i in zip(p.loop_indices, p.vertices):
            t = tuple(round(x*128, 1) for x in u.data[l].uv) if u else (0, 0); q = (i, t)
            if q not in P: P[q] = len(S); S.append((e.vertices[i].co[:], e.vertices[i].normal[:], t))
            f.append(P[q]+1)
        C.append(f)
    with open(OUT+n+'.obj', 'w', newline='\n') as w:
        w.write('# made by art/lighter.py\n')
        for v, _, _ in S: w.write('v %.2f %.2f %.2f 255 255 255\n' % v)
        for _, q, _ in S: w.write('vn %.3f %.3f %.3f\n' % q)
        if T:
            for _, _, t in S: w.write('vt %.1f %.1f\n' % t)
        for f in C: w.write('f %d %d %d\n' % tuple(f))
    print(n, len(F), '->', len(C), 'faces,', len(S), 'corners')
