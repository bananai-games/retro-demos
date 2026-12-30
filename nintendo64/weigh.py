"""python weigh.py 0 5 10: at those bars (s2 first: of the second scene, if assets.bin holds that alone), how long the RSP spends on each solid: the picture is drawn again without it.
Needs build/talk.z64 (python build.py talk)."""
import sys, struct, time, collections, ctypes as C; sys.path.insert(0, 'gen')
import scenes, shoot
O = [int(a[1:]) for a in sys.argv[1:] if a[0] == 's']; S = scenes.solids([scenes.ALL[k-1] for k in O] or scenes.ALL); N = list(S); F = [len(m.f) for m in S.values()]; b = open('build/assets.bin', 'rb').read(); at, n = struct.unpack('>2I', b[8:16])
c = shoot.Ares('build/talk.z64')
def put(k, v): shoot.K.WriteProcessMemory(c.h, C.c_void_p(c.at+k*4), struct.pack('<I' if c.swap else '>I', v), C.c_size_t(4), None)
def cost(r, skip):
    put(19, skip); q = []
    for _ in range(3): c.picture((r+300) % n); c.picture(r); q.append(c.word(16)/46875)
    return min(q)
for a in sys.argv[1+len(O):]:
    r = round(float(a)*56); o, e = struct.unpack('>2I', b[at+r*4:at+r*4+8]); K = collections.Counter(struct.unpack('>H', b[at+k:at+k+2])[0] for k in range(o+88, e, 40)); full = cost(r, 0); put(19, 0)
    L = sorted(((full-cost(r, i+1), N[i], m, F[i]*m) for i, m in K.items()), reverse=True); print(f'bar {a}: {full:.1f} ms;', ', '.join(f'{n} x{m} {f}f {t:.1f}' for t, n, m, f in L[:16]), f'; all {sum(q[0] for q in L):.1f}')
c.close()
