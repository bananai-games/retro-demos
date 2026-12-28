"""Six faces for the cube, 80x80 each, three a row: assets/faces.png; and the moving colours behind."""
import sys; sys.path.insert(0, 'art'); sys.path.insert(0, 'gen')
from figures import *
from snes import kmeans, fit
def boss(n, k): im = Image.open(AXO+n+'.png').convert('RGBA'); w = 480; return im.crop((k*w, 0, k*w+w, 480))
o = Image.new('RGB', (240, 160))
for i, (im, a, b) in enumerate(((cell('one-stand'), (40, 220, 230), (20, 90, 190)), (cell('two-stand'), (255, 210, 80), (240, 110, 50)), (boss('boss', 2), (255, 150, 180), (190, 40, 120)), (boss('kraken', 0), (120, 240, 170), (20, 140, 130)), (cell('crab-calm0'), (120, 160, 255), (50, 50, 180)), (cell('puffer-calm0'), (250, 130, 210), (120, 50, 190)))):
    c = Image.new('RGBA', (80, 80)); d = ImageDraw.Draw(c); d.rectangle((0, 0, 79, 79), fill=(*b, 255))
    for k in range(12): d.pieslice((-40, -40, 120, 120), k*30, k*30+15, fill=(*a, 255))
    d.rectangle((0, 0, 79, 79), outline=(255, 255, 255, 255), width=4); c.alpha_composite(small(im, 64), (8, 8)); o.paste(c.convert('RGB'), (i % 3*80, i//3*80))
a = np.asarray(o).astype(float); p = kmeans(a, 15, ((30, 10, 40), (255, 255, 255))); q = fit(a, p, 14)+1; im = Image.fromarray(q.astype('uint8'), 'P'); im.putpalette([0, 0, 0]+[int(v) for c in p for v in c]); im.save('assets/faces.png')
H, W = 128, 64; y, x = np.mgrid[0:H, 0:W]; w = 2*np.pi/64; v = np.sin(w*x+1.5*np.sin(w*y))+np.sin(w*y*1.+1.5*np.sin(w*x+1))+np.sin(w*(x+y)); v = (v-v.min())/(v.max()-v.min()); Image.fromarray((v*255).astype('uint8')).save('assets/plasma.png')
