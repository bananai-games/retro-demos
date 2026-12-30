"""python shoot.py 100 200 b4.5: those pictures of the demo, in build/shots.png; "b4.5" is bar 4.5; then what each has cost."""
import sys, struct; sys.path.insert(0, '../shared')
from flycast import *; from console import sheet
MAGIC = struct.pack('<4I', 0x4f58412e, 0x4b4e494c, 0x4e4f454e, 0x2e43442e)
class Demo(Console):
    """The demo, asked for one picture after the other through `talk` in src/main.c."""
    def __init__(s, *a, **k):
        super().__init__(*a, **k); s.at = None
        for i in range(2400):
            s.snd = []; s.run()
            if s.at is None:
                m = C.string_at(s.mem, 1 << 24); q = m.find(MAGIC)
                while q >= 0 and s.at is None:
                    if (struct.unpack('<I', m[q+16:q+20])[0] & 0xffffff) == q: s.at = q
                    q = m.find(MAGIC, q+1)
            if s.at is not None and s.word(6): return
        raise SystemExit('the demo did not start: '+repr([q for q in s.log if q[0] > 1][:8]))
    def word(s, k): return struct.unpack('<I', s.ram(s.at+k*4, 4))[0]
    def picture(s, n):
        s.poke(s.at+20, struct.pack('<I', n+1))
        for _ in range(1500):
            s.run(False)
            if s.word(6) == n+1: break
        [s.run(k == 3) for k in range(4)]; return s.image()
    def cost(s): return dict(zip('busy wait corners faces mods bytes late'.split(), (s.word(k) for k in range(7, 14))))
if __name__ == '__main__':
    d = Demo(); P = []
    for a in sys.argv[1:]: n = round(float(a[1:])*112) if a[0] == "b" else int(a); P.append(d.picture(n)); print(n, d.cost())
    print(sheet(P, f'build/shots{os.environ.get("SHOTS", "")}.png', 3, 1 if len(P) < 5 else .75))
    leave()
