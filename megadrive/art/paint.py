"""Paints assets/: sixteen colours a picture, each colour one of the console's 512."""
import numpy as np
from PIL import Image, ImageDraw
AXO = '../../axo-neon/assets/pictures/'
B = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
def bayer(h, w): return np.tile(B, (h//4+1, w//4+1))[:h, :w]
def c(s): return [tuple(int(d)*255//7 for d in q) for q in s.split()]
def save(n, idx, pal): im = Image.fromarray(idx.astype('uint8'), 'P'); im.putpalette([v for p in pal for v in p]); im.save(f'assets/{n}.png')
def noise(h, w, fy, fx, seed):      # smooth, and it meets itself left and right
    r = np.random.default_rng(seed); g = r.random((fy+1, fx)); y = np.linspace(0, fy, h, endpoint=False); x = np.arange(w)*fx/w; yi, xi = y.astype(int), x.astype(int); s = lambda t: t*t*(3-2*t); u, v = s(y-yi)[:, None], s(x-xi)[None]
    a = lambda i, j: g[(yi+i)[:, None], ((xi+j) % fx)[None]]; return (a(0, 0)*(1-v)+a(0, 1)*v)*(1-u)+(a(1, 0)*(1-v)+a(1, 1)*v)*u
def snap(a): return np.round(np.asarray(a, float)/255*7)
def palette(px, n, keep=()):        # the n colours that serve a picture best
    px = snap(px).astype(int); u, k = np.unique(px, axis=0, return_counts=True); w = k**.6; cen = [np.array(q, float) for q in keep]
    if not cen: cen = [u[k.argmax()].astype(float)]
    while len(cen) < n: d = np.min([((u-q)**2).sum(1) for q in cen], 0); cen.append(u[(d*w).argmax()].astype(float))
    cen = np.array(cen)
    for _ in range(20):
        a = ((u[:, None]-cen[None])**2).sum(-1).argmin(1)
        for i in range(len(keep), n):
            if (a == i).any(): cen[i] = np.average(u[a == i], axis=0, weights=w[a == i])
    return np.round(cen).astype(int)
def fit(rgb, alpha, pal): v = ((np.asarray(rgb, float)[..., None, :]/255*7-pal)**2*(1, 1.4, .8)).sum(-1).argmin(-1)+1; v[alpha < 128] = 0; return v
rgbp = lambda p: [(0, 0, 0)]+[tuple(int(v)*255//7 for v in q) for q in p]
def sky():
    H, W = 224, 512; v = np.zeros((H, W), int); y, x = np.mgrid[0:H, 0:W]; D = bayer(H, W)
    # 1-4 sun, 5-9 clouds from shade to light, 10-11 islands, 12-15 the sun in the water (they turn)
    d = np.hypot(x-232, y-86); t = np.clip((y-46)/66*3.2+D-.4, 0, 3).astype(int); sun = (d < 41) & (y < 112); v[sun] = 1+t[sun]
    ring = (d >= 41) & (d < 50) & (y < 112) & (D < .75*(1-(d-41)/9)); v[ring] = 4
    for y0, h, fx, th, seed in ((2, 19, 6, .48, 3), (22, 13, 8, .5, 5)):
        n = noise(h, 256, 3, fx, seed)*.62+noise(h, 256, 6, fx*3, seed+20)*.38; yy = np.arange(h)[:, None]/h; m = n*np.sin(np.pi*np.clip(yy*.9+.08, 0, 1))**.5; lit = (n-np.roll(n, 2, 0))*9+1.7*yy+.7; q = np.clip(np.floor(lit*1.7+D[:h, :256]-.2), 0, 4).astype(int); q = np.where(m > th, 5+q, 0); v[y0:y0+h] = np.where(np.hstack([q, q]) > 0, np.hstack([q, q]), v[y0:y0+h])
    for a, b, h, s in ((20, 92, 15, 1), (318, 420, 19, 4), (430, 470, 7, 2)):
        X = np.arange(a, b); u = (X-a)/(b-a); top = 112-h*np.sin(np.pi*u)**.8*(.7+.3*np.sin(u*13+s)); isl = (y[:, a:b] >= top) & (y[:, a:b] < 112); w = v[:, a:b]; w[isl] = 10; w[isl & (y[:, a:b] < top+1.5)] = 11
    r = np.random.default_rng(6)
    for Y in range(112, 224):       # broken light, wider and wider
        k = Y-112; half = 26+k*.75; n = int(9+k*.05)
        for _ in range(n):
            a = 232+r.normal(0, half*.5); l = r.uniform(2, 6+k*.22)
            if Y % 2 == 0 or k < 16: v[Y, int(max(0, a-l)):int(a+l)] = 12+int(r.integers(0, 4))
        for _ in range(3): a = r.uniform(0, 512); v[Y, int(a):int(a+r.uniform(3, 8+k*.3))] = 9 if Y % 3 == 0 else 0
    save('sky', v, c('000 776 774 763 752 414 524 635 754 765 203 514 773 762 752 641'))
def wave():
    """256 wide, met with itself: foam, the lit edge, the face with light running on it, the deep."""
    H, W = 160, 256; y, x = np.mgrid[0:H, 0:W]; D = bayer(H, W); g = np.arange(W)*2*np.pi/W
    crest = 34-13*np.sin(g)-5*np.sin(2*g+.7)-2*np.sin(5*g+2); d = y-crest[None]; v = np.zeros((H, W), int)
    # 1-5 the water from light to deep, 6-10 what runs, 11-15 foam
    v[d >= 0] = np.clip(np.floor(1+np.clip(d, 0, 99)/19+D-.5), 1, 5).astype(int)[d >= 0]
    warp = noise(H, W, 5, 6, 2)*9; line = (d*.55+warp*(1+d/60)) % 9; ph = np.floor((x/W*20+d*.12+noise(H, W, 6, 5, 9)*3)).astype(int) % 5; run = (d > 7) & (line < .9+d/70) & (noise(H, W, 14, 20, 4) > .33); v[run] = 6+ph[run]
    lace = noise(H, W, 34, 40, 11)*.55+noise(H, W, 60, 80, 12)*.45; th = .30+d/26; foam = (d > -5*noise(H, W, 20, 26, 13)) & (lace > th) & (d < 20); tone = np.clip(np.floor(4.9-np.maximum(d, 0)/5+(lace-.5)*3+D-.5), 0, 4).astype(int); v[foam] = 11+tone[foam]
    for Y0, k, wide in ((62, 16, 20), (78, 15, 28), (96, 14, 36), (116, 12, 48), (138, 10, 60)):   # flecks: near lines go faster, so they lie flat
        r = np.random.default_rng(Y0)
        for _ in range(k):
            a, b, l = r.uniform(0, W), Y0+r.uniform(-8, 10), r.uniform(.4, 1)*wide/2
            for j in range(-1, 3): Y = int(b+j); e = l*(1-abs(j-.5)/2.6); X = (np.arange(int(a-e), int(a+e)+1)) % W; v[min(H-1, Y), X] = (13, 14, 12, 4)[j+1]
    np.save('build/crest.npy', crest); save('wave', v, c('000 376 266 155 134 123 266 266 377 277 266 445 556 667 777 777'))
def figures():
    names = [l.split()[0] for l in open(AXO+'sprites.txt') if l.strip()]; sheet = Image.open(AXO+'sprites.png').convert('RGBA')
    def rider(n):
        k = names.index(n); im = sheet.crop((k % 8*192, k//8*192, k % 8*192+192, k//8*192+192)); im = im.crop(im.getbbox()); im = im.resize((int(im.width*200/im.height), 200), Image.LANCZOS); o = Image.new('RGBA', (320, 320)); d = ImageDraw.Draw(o)
        for q, col in enumerate(((255, 255, 255), (255, 219, 36), (255, 109, 0))): d.ellipse((22+q*3, 236+q*7, 298-q*3, 268+q*2), fill=(*col, 255))
        d.ellipse((60, 244, 200, 252), fill=(255, 255, 219, 255)); o.alpha_composite(im, (160-im.width//2-4, 48)); return o
    ride, air = rider('one-walk1'), rider('one-jump'); small = lambda im, a: im.rotate(a, Image.BICUBIC, center=(160, 168)).resize((64, 64), Image.LANCZOS)
    fr = [small(ride, a) for a in range(-24, 25, 6)]+[small(air, a) for a in np.arange(0, 360, 15)]; a = np.hstack([np.asarray(f) for f in fr]); P = palette(a[..., :3][a[..., 3] > 200], 15, ((7, 7, 7), (1, 0, 2))); save('rider', fit(a[..., :3], a[..., 3], P), rgbp(P)); print('rider', len(fr))
    boss = Image.open(AXO+'boss.png').convert('RGBA'); pose = [boss.crop((k*480, 0, k*480+480, 480)) for k in range(3)]; fr = []
    for k in (0, 2):
        for ang in range(56, -57, -4): fr.append(pose[k].rotate(ang, Image.BICUBIC, center=(240, 240)).crop((8, 8, 472, 472)).resize((144, 144), Image.LANCZOS))
    a = np.hstack([np.asarray(f) for f in fr]); q = np.asarray(pose[2].resize((144, 144), Image.LANCZOS)); P = palette(q[..., :3][q[..., 3] > 200], 15, ((7, 7, 7), (1, 0, 2), (7, 7, 2))); save('giant', fit(a[..., :3], a[..., 3], P), rgbp(P)); print('giant', len(fr))
    # drops, in the wave's colours; the lamp, in the giant's
    y, x = np.mgrid[0:16, 0:16]-7.5; o = []
    for r in (6, 4.2, 2.8, 1.6): z = np.hypot(x, y); q = np.where(z < r, 13, 0); q[(z < r) & (x+y < -r*.2)] = 15; q[(z < r) & (x+y > r*.8)] = 1; o.append(q)
    save('drops', np.hstack(o), [(int(v), )*3 for v in np.linspace(0, 255, 16)])
if __name__ == '__main__': sky(); wave(); figures()
