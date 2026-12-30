"""python shoot.py 100 b4.5: those pictures of the demo, in build/shots.png; "b4.5" is bar 4.5; then what each has cost."""
import sys; from xbox import *; from PIL import Image
def number(a): return max(1, round(float(a[1:])*112)) if a[0] == 'b' else int(a)
if __name__ == '__main__':
    d = Xbox(step=1); P = []
    for a in sys.argv[1:]: q, _ = d.picture(number(a)); P.append(Image.frombytes('RGB', (640, 480), q, 'raw', 'BGRX')); print(a, {k: v for k, v in d.cost.items() if k in ('busy', 'corners', 'song')})
    c = min(4 if len(P) > 9 else 3, len(P)); k = 1 if len(P) < 5 else .75 if len(P) < 10 else .6; w, h = round(640*k), round(480*k); o = Image.new('RGB', (w*c, h*-(-len(P)//c)))
    for i, q in enumerate(P): o.paste(q.resize((w, h), Image.LANCZOS), (i % c*w, i//c*h))
    o.save('build/shots.png')
