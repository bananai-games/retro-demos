"""python shoot.py 100 b4.5 2:4.5: those pictures of the demo, in build/shots.png; "b4.5" is bar 4.5, "2:4.5" is that bar of the
second scene; then what each has cost."""
import sys; from dolphin import *; import numpy as np; from PIL import Image
class Demo(GameCube):
    def picture(s, n):
        """Asked for and read as the television gets it; what glows comes from the picture before."""
        for k in (max(1, n), n+1):
            s.poke('ask', k); end = time.time()+8
            while s.talk()['now'] != k:
                time.sleep(.01)
                if time.time() > end: raise SystemExit(f'picture {n} did not come: {s.talk()}')
        s.cost = s.talk(); time.sleep(.05); q = np.frombuffer(s.read(s.cost['fb'], 640*480*2), 'u1').reshape(480, 320, 4).astype(float); y = q[..., [0, 2]].reshape(480, 640)-16; u, v = (np.repeat(q[..., i], 2, 1)-128 for i in (1, 3)); return Image.fromarray(np.clip(np.dstack([1.164*y+1.596*v, 1.164*y-.392*u-.813*v, 1.164*y+2.017*u]), 0, 255).astype('u1'))
def number(a):
    if ':' in a: k, b = a.split(':'); return struct.unpack('>8I', open('build/demo.bin', 'rb').read(320)[int(k)*32:][:32])[4]+round(float(b)*112)
    return round(float(a[1:])*112) if a[0] == 'b' else int(a)
if __name__ == '__main__':
    d = Demo(); P = []
    for a in sys.argv[1:]: P.append(d.picture(number(a))); print(a, {k: v for k, v in d.cost.items() if k in ('busy', 'corners', 'song')})
    c = min(4 if len(P) > 9 else 3, len(P)); k = 1 if len(P) < 5 else .75 if len(P) < 10 else .6; w, h = round(640*k), round(480*k); o = Image.new('RGB', (w*c, h*-(-len(P)//c)))
    for i, q in enumerate(P): o.paste(q.resize((w, h), Image.LANCZOS), (i % c*w, i//c*h))
    o.save('build/shots.png')
