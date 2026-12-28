"""python art/look.py names: models drawn plainly, hidden faces left out as the console does."""
import sys, numpy as np, math
from PIL import Image, ImageDraw
from models import R
def load(n):
    v, c, nn, f = [], [], [], []
    for l in open(f'assets/models/{n}.obj'):
        p = l.split()
        if p[0] == 'v': v.append([float(q) for q in p[1:4]]); c.append([float(q) for q in p[4:7]])
        elif p[0] == 'vn': nn.append([float(q) for q in p[1:]])
        elif p[0] == 'f': f.append([int(q)-1 for q in p[1:]])
    return np.array(v), np.array(c), np.array(nn), f
def draw(n, ay, size=240):
    v, c, nn, f = load(n); M = R(16, 0, 0)@R(0, ay, 0); p = v@M.T; k = size*.44/np.abs(v-0).max(); q = nn@M.T; L = np.array((-.4, .7, .6)); lit = np.clip(c*(.35+.75*np.clip(q@L, 0, 1))[:, None], 0, 255); im = Image.new('RGB', (size, size), (50, 60, 90)); d = ImageDraw.Draw(im); s = np.stack((size/2+p[:, 0]*k, size/2-p[:, 1]*k), 1)
    for t in sorted(f, key=lambda t: p[t][:, 2].mean()):
        a = s[t]; ar = sum(a[i-1][0]*a[i][1]-a[i][0]*a[i-1][1] for i in range(len(t)))
        if ar < 0: d.polygon([tuple(x) for x in a], fill=tuple(int(x) for x in lit[t].mean(0)))
    return im
if __name__ == '__main__':
    P = [draw(n, a) for n in sys.argv[1:] for a in (25, 150)]; o = Image.new('RGB', (min(8, len(P))*240, -(-len(P)//8)*240)); [o.paste(p, (i % 8*240, i//8*240)) for i, p in enumerate(P)]; o.save('build/look.png')
