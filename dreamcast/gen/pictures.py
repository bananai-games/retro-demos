"""The pictures that cover the world, drawn by arithmetic: colours, and beside them how each surface rises (its relief)."""
import numpy as np; from PIL import Image
def noise(n, seed, slope=1.4, squash=1.):
    """Clouds of noise that begin again at their sides, about -1 to 1."""
    r = np.random.default_rng(seed); y, x = np.meshgrid(np.fft.fftfreq(n)*n, np.fft.fftfreq(n)*n, indexing='ij'); f = np.hypot(x, y*squash); f[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n)))/f**slope*(f < n/2.5)).real; a -= a.mean(); return a/(a.std()*2.2)
def relief(h, k): return np.dstack([(np.roll(h, 1, 1)-np.roll(h, -1, 1))*k, (np.roll(h, 1, 0)-np.roll(h, -1, 0))*k])
mix = lambda a, b, k: np.asarray(a, float)*(1-k[..., None])+np.asarray(b, float)*k[..., None]
def tiles(n=256):
    """Clay tiles, half pipes in rows, each row lapping over the next one down."""
    y, x = np.mgrid[:n, :n]/n; cols, rows = 8, 6; r = np.floor(y*rows).astype(int); u = x*cols % 1; v = y*rows % 1; c = np.floor(x*cols).astype(int); g = np.random.default_rng(5).uniform(-1, 1, (rows, cols)); g2 = np.random.default_rng(6).uniform(-1, 1, (rows, cols)); t = g[r, c]; pipe = np.sqrt(np.clip(1-((u-.5)/.42)**2, 0, 1)); h = pipe*(.75+.35*v)+.05*noise(n, 3)
    k = np.clip(.55+.25*pipe+.12*t+.10*noise(n, 4)+.22*(v-.5), 0, 1); a = mix((150, 62, 40), (246, 150, 96), k); a = a*(1-.10*np.clip(g2[r, c], 0, 1))[..., None]; a *= np.where(pipe < .1, .55, 1)[..., None]; a *= (1-.42*np.exp(-(v/.07)**2))[..., None]; return a, relief(h, 4.5)
def plaster(n=256):
    a = noise(n, 11, 1.6); b = noise(n, 12, .7); k = np.clip(1-np.abs(noise(n, 13, 1.9))*9, 0, 1)*(noise(n, 14, 1.8) > .35); l = 236+9*a+7*b-46*k; return np.dstack([l, l*.985, l*.955]), relief(a*.35+b*.14-k*.5, 1.6)
def stones(n=256, seed=21, warm=(250, 232, 206), dark=(196, 172, 150), N=7):
    """Paving, stones of uneven shape."""
    r = np.random.default_rng(seed); p = (np.stack(np.meshgrid(np.arange(N), np.arange(N)), -1).reshape(-1, 2)+.5+r.uniform(-.33, .33, (N*N, 2)))/N; y, x = np.mgrid[:n, :n]/n; d = np.stack([np.hypot((x-a+.5) % 1-.5, (y-b+.5) % 1-.5) for a, b in p]); i = d.argmin(0); s = np.sort(d, 0); e = np.clip((s[1]-s[0])*N*3.4, 0, 1); t = r.uniform(0, 1, N*N)[i]; f = noise(n, seed+1, .9)
    a = mix(dark, warm, np.clip(.35+.55*t+.16*f, 0, 1))*(.45+.55*np.clip(e*1.6, 0, 1))[..., None]; return a, relief(np.clip(e*2, 0, 1)**.6+.06*f, 3)
def bricks(n=256):
    y, x = np.mgrid[:n, :n]/n; R = 10; r = np.floor(y*R).astype(int); q = x*5+.5*(r % 2); c = np.floor(q).astype(int) % 5; u, v = q % 1, y*R % 1; e = np.clip(np.minimum(np.minimum(u, 1-u)*2, np.minimum(v, 1-v))*7, 0, 1); t = np.random.default_rng(31).uniform(0, 1, (R, 5))[r, c]; f = noise(n, 32, 1.); return mix((166, 140, 112), (232, 208, 172), np.clip(.35+.5*t+.2*f, 0, 1))*(.6+.4*e)[..., None], relief(e+.07*f, 3)
def planks(n=128):
    y, x = np.mgrid[:n, :n]/n; c = np.floor(x*6).astype(int); u = x*6 % 1; e = np.clip(np.minimum(u, 1-u)*12, 0, 1); f = noise(n, 41, 1.2, .12); t = np.random.default_rng(42).uniform(0, 1, 6)[c]; return mix((118, 76, 50), (206, 154, 104), np.clip(.4+.35*t+.25*f, 0, 1))*(.5+.5*e)[..., None]
def openings(n=256):
    """Four pictures in one: a window with green shutters, one with blue ones, lit panes, a door."""
    a = np.zeros((n, n, 3))+(238, 226, 206); m = n//2; y, x = np.mgrid[:m, :m]/m
    def window(shut):
        o = np.zeros((m, m, 3))+(244, 234, 214); s = lambda x0, x1, y0, y1: (x >= x0) & (x < x1) & (y >= y0) & (y < y1); o[s(.28, .72, .08, .9)] = (92, 72, 60); g = s(.32, .68, .12, .86); k = np.clip(.2+y*.9+.35*(x-.3), 0, 1); o[g] = mix((255, 214, 150), (70, 96, 140), k)[g]
        for q in (s(.485, .515, .12, .86), s(.32, .68, .44, .475)): o[q] = (240, 230, 214)
        for a0, a1 in ((.03, .27), (.73, .97)):
            q = s(a0, a1, .07, .91); o[q] = (np.array(shut)*(.72+.5*((y*16) % 1))[..., None])[q]; q = s(a0, a1, .07, .91) & ~s(a0+.03, a1-.03, .11, .87); o[q] = np.array(shut)*.9
        o[s(.22, .78, .91, .97)] = (214, 198, 176); return o
    d = np.zeros((m, m, 3))+(226, 212, 190); arch = ((np.abs(x-.5) < .32) & (y > .36)) | (np.hypot((x-.5)/.32, (y-.36)/.30) < 1); inn = ((np.abs(x-.5) < .26) & (y > .36)) | (np.hypot((x-.5)/.26, (y-.36)/.24) < 1); d[arch] = (188, 166, 140); d[inn] = (mix((60, 104, 120), (92, 150, 160), ((x*18) % 1 > .16)*1.))[inn]; d[inn & (np.abs(x-.5) < .012)] = (40, 66, 78); d[np.hypot(x-.58, y-.62) < .022] = (250, 210, 120)
    a[:m, :m], a[:m, m:], a[m:, :m], a[m:, m:] = window((58, 140, 104)), window((66, 118, 186)), window((206, 96, 74)), d; return np.clip(a, 0, 255)
def stripes(n=64): y, x = np.mgrid[:n, :n]/n; f = noise(n, 51, 1.2); return np.where(((x*4) % 1 < .5)[..., None], (250, 244, 232), (232, 84, 70))*(1+.04*f)[..., None]
def cloth(n=64): f = noise(n, 52, 1.5, .4); g = np.mgrid[:n, :n]; e = ((g[0] % 2+g[1] % 2)-1)*3; l = 240+7*f+e; return np.dstack([l, l, l]).clip(0, 255)
def leaves(n=128):
    r = np.random.default_rng(61); a = np.zeros((n, n, 3))+(38, 82, 44); y, x = np.mgrid[:n, :n]
    for i in range(330): p, q, t, s = *r.uniform(0, n, 2), r.uniform(0, np.pi), r.uniform(3, 6); dx, dy = (x-p+n/2) % n-n/2, (y-q*n/np.pi+n/2) % n-n/2; u, v = dx*np.cos(t)+dy*np.sin(t), -dx*np.sin(t)+dy*np.cos(t); k = (u/s)**2+(v/s*2.1)**2 < 1; a[k] = np.array((70, 140, 58))*r.uniform(.7, 1.45)+(20*(i % 3 == 0), 0, 0)
    return a.clip(0, 255)
def waves(n=256):
    """The sea's relief, and its colour, nearly even."""
    h = noise(n, 71, 1.7)+.45*noise(n, 72, 1.2); f = np.clip(noise(n, 73, 1.5)*1.3-.62, 0, 1); l = np.clip(.72+.13*h, 0, 1); return mix(np.dstack([l*236, l*246, l*255]), (255, 255, 255), f*.55), relief(noise(n, 71, 1.9)+.25*noise(n, 72, 1.5), 3.2)
def sky_cloud(n=256):
    y, x = np.mgrid[:n, :n]/n*2-1; h = noise(n, 81, 1.55); d = 0; r = np.random.default_rng(82)
    for i in range(15): a = r.uniform(-.68, .68); q = r.uniform(.2, .42)*(1.15-abs(a)); d = np.maximum(d, 1-np.hypot(x-a, (y-.28+q*.8*r.uniform(.3, 1.3))/.9)/q)
    a = np.clip((d*1.5+h*.32-.10)*1.6, 0, 1)*np.clip((.62-y)*5, 0, 1)*np.clip((1-np.hypot(x, y*.9))*5, 0, 1); l = np.clip(.98-.26*np.clip(y+.25, 0, 1)+.10*h, .6, 1); return np.dstack([255*l, 255*l, 255*l, 255*a])
def fruit(n=128, seed=91, N=5):
    """A heap of round things, seen from above; the colour comes from who uses it."""
    r = np.random.default_rng(seed); p = np.array([((i+.5*(j % 2)+r.uniform(-.08, .08))/N, (j+.5+r.uniform(-.08, .08))/N) for j in range(N) for i in range(N)]); y, x = np.mgrid[:n, :n]/n; d = np.stack([np.hypot((x-a+.5) % 1-.5, (y-b+.5) % 1-.5) for a, b in p])*N*1.55; i = d.argmin(0); q = d.min(0); h = np.sqrt(np.clip(1-q*q, 0, 1)); t = r.uniform(.8, 1, len(p))[i]; l = 255*t*(.35+.65*h**.7); return np.dstack([l, l*(.86+.14*r.uniform(0, 1, len(p))[i]), l]), relief(h, 2.6)
def rock(n=256):
    """Old stone in blocks, with moss in the joints and hollows."""
    a, e = stones(n, 95, (226, 222, 214), (164, 166, 168), 4); f, g = noise(n, 96, 1.5), noise(n, 97, 1.2); k = np.clip(f*1.6-.25+.5*(a[..., 0] < 105), 0, .75); return mix(a*(1+.10*g)[..., None], (108, 134, 74), k).clip(0, 255), e*.8+relief(g*.35, 3)
def glyphs(n=256):
    """Carved slabs: rings, fishes, waves and steps, four by four."""
    y, x = np.mgrid[:n, :n]/n; c, r = np.floor(x*4).astype(int), np.floor(y*4).astype(int); u, v = x*4 % 1-.5, y*4 % 1-.5; q = np.random.default_rng(99).permutation(np.arange(16) % 6).reshape(4, 4)[r, c]; d = np.hypot(u, v); w = np.arctan2(v, u)
    line = lambda a, t=.045: np.clip(1.6-np.abs(a)/t, 0, 1)
    F = [np.maximum(line(d-.30), line(d-.13)), np.maximum(line(np.hypot(u*.8+.05, v*1.5)-.24), line(np.abs(v)-np.clip(u-.18, 0, 1)*1.1)*(u > .18)*(u < .36)), np.maximum(line(v-.12*np.sin(u*12.6)+.16), line(v-.12*np.sin(u*12.6)-.12))*(np.abs(u) < .38), line(d-.06-.045*((w+d*0) % 6.2832)), np.maximum(line(np.abs(u)+np.abs(v)-.34), line(d-.10)), np.maximum(line(np.maximum(np.abs(u), np.abs(v))-.32), line(np.maximum(np.abs(u), np.abs(v))-.16))]
    g = np.select([q == i for i in range(6)], F); e = np.clip(np.minimum(.5-np.abs(u), .5-np.abs(v))*22, 0, 1); f = noise(n, 98, 1.3); h = e*.9-g*.8+.10*f; return mix((214, 200, 176), (108, 90, 78), np.clip(g*.75+(1-e)*.7, 0, 1))*(.92+.10*f)[..., None], relief(h, 3)
def sand(n=256):
    y, x = np.mgrid[:n, :n]/n; f = noise(n, 101, 1.8); h = .5+.5*np.sin(2*np.pi*(y*9+f*.55)); g = noise(n, 102, .8); return mix((206, 184, 140), (250, 236, 200), np.clip(.2+.55*h+.18*g, 0, 1)), relief(h*.8+.06*g, 3)
def caustic(n=128):
    """Where the waves gather the light on the bottom."""
    r = np.random.default_rng(103); p = r.uniform(0, 1, (26, 2)); y, x = np.mgrid[:n, :n]/n; x = x+.02*noise(n, 104, 1.8); d = np.sort(np.stack([np.hypot((x-a+.5) % 1-.5, (y-b+.5) % 1-.5) for a, b in p]), 0); k = np.clip(1-(d[1]-d[0])*13, 0, 1)**2.2; return np.dstack([np.full((n, n), 255.)]*3+[255*k])
def shaft(n=64): y, x = np.mgrid[:n, :n]/(n-1); return np.dstack([np.full((n, n), 255.)]*3+[255*np.sin(np.pi*x)**1.6*np.clip(1-y, 0, 1)**1.1*np.clip(y*14, 0, 1)])
def nightpanes(n=64):
    """What shines in a window at night."""
    y, x = np.mgrid[:n, :n]/n; o = np.zeros((n, n, 3))+(74, 48, 34); g = (x > .1) & (x < .9) & (y > .07) & (y < .93); l = np.clip(1.05-.5*np.hypot(x-.5, y-.55), 0, 1); o[g] = (np.dstack([255*l, 206*l, 116*l]))[g]; o[np.abs(x-.5) < .04] = (74, 48, 34); o[np.abs(y-.45) < .03] = (74, 48, 34); return o
def dot(n, f):
    y, x = np.mgrid[:n, :n]/(n-1)*2-1; r = np.hypot(x, y); return np.dstack([np.full((n, n), 255.)]*3+[255*np.clip(f(r, np.arctan2(y, x)), 0, 1)])
def picture(path): return np.asarray(Image.open(path).convert('RGB')).astype(float)
def all_of():
    P = {}
    for n, f in dict(tiles=tiles, plaster=plaster, stones=stones, bricks=bricks, waves=waves, fruit=fruit, rock=rock, glyphs=glyphs, sand=sand).items(): P[n], P[n+'^'] = f()
    P.update(planks=planks(), openings=openings(), stripes=stripes(), cloth=cloth(), leaves=leaves(), cloud=sky_cloud(), caustic=caustic(), shaft=shaft(), panes=nightpanes(), glow=dot(128, lambda r, a: np.clip(1-r, 0, 1)**2.4), ball=dot(64, lambda r, a: (.92-r)*14), drop=dot(32, lambda r, a: (.85-r)*3), foam=dot(64, lambda r, a: np.clip(1-r, 0, 1)**1.2*(.75+.25*noise(64, 5, 1.2))), ring=dot(64, lambda r, a: np.exp(-((r-.78)/.09)**2)*(.7+.3*np.sin(a*5))))
    for w in ('pink', 'blue', 'gold', 'plum'): a = Image.open(f'assets/skin-{w}.png').convert('RGB'); P[w] = np.asarray(a if w == 'pink' else a.resize((256, 256), Image.LANCZOS)).astype(float)
    for w in 'urchin crab puffer jelly hermit cuttle octopus star hunter boss kingcrab kraken moray arm eel'.split(): a = Image.open(f'assets/skin-{w}.png').convert('RGB'); P[w+'+'] = np.asarray(a).astype(float); P[w] = np.asarray(a.resize((256, 256) if w in ('boss', 'kingcrab', 'kraken', 'moray') else (128, 128), Image.LANCZOS)).astype(float)
    return P
