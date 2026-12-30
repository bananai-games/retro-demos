"""python shoot.py 100 b4.5: those pictures of the demo, in build/shots.png; "b4.5" is bar 4.5; then what each has cost."""
import sys, os, time; sys.path.insert(0, '../shared')
from pcsx2 import *; from PIL import Image
class Demo(Ps2):
    """The demo, asked for one picture after the other through `talk` in src/main.c."""
    NAMES = 'ask now busy corners bytes shot late pictures sea bubbles rain draw vu'.split()
    def __init__(s, *a, **k):
        super().__init__(*a, **k); s.at = int(open('build/talk.txt').read().split()[0], 16) & 0x1ffffff
        for _ in range(150):
            if s.talk()['now']: return
            time.sleep(.2)
        print(s.text()[-3000:]); raise SystemExit('the demo did not start')
    def talk(s): return dict(zip(s.NAMES, s.words(s.at, 13)))
    def picture(s, n):
        if os.path.exists('build/shot.raw'): os.remove('build/shot.raw')
        s.poke(s.at+20, 1); s.poke(s.at, n+1)
        for _ in range(200):
            time.sleep(.02); t = s.talk()
            if t['now'] == n+1 and not t['shot']: s.cost = t; return Image.frombytes('RGBX', (640, 480), open('build/shot.raw', 'rb').read()).convert('RGB')
        print(s.text()[-300:]); raise SystemExit(f'picture {n} did not come: {t}')
if __name__ == '__main__':
    d = Demo(); P = []
    def sheet():
        c = min(3, len(P)); k = 1 if len(P) < 5 else .75; w, h = round(640*k), round(480*k); o = Image.new('RGB', (w*c, h*-(-len(P)//c)))
        for i, q in enumerate(P): o.paste(q.resize((w, h), Image.BOX if k == 1 else Image.LANCZOS), (i % c*w, i//c*h))
        o.save('build/shots.png')
    atexit.register(sheet)
    for a in sys.argv[1:]: n = round(float(a[1:])*112) if a[0] == 'b' else int(a); P.append(d.picture(n)); print(n, {k: v for k, v in d.cost.items() if k in ('busy', 'corners', 'bytes', 'sea', 'bubbles', 'vu')})
