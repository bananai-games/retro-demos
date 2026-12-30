"""The pictures: those of the PS2's demo, and what only this one shows."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import world; from director import *; import pictures as old
FIXED = 'white dry web gloss soap heaven ripple glow frost'.split(); SMALL = 'white dry web leaves cookie'.split()
def word(text, w=512, h=64, size=40):
    """In white with a dark edge; the font is Outfit (SIL OFL)."""
    k = 4; f = ImageFont.truetype('../dreamcast/assets/outfit-variable.ttf', size*k); f.set_variation_by_axes([800]); size = min(size, size*(w-24)*k/f.getlength(text)); f = f.font_variant(size=size*k); f.set_variation_by_axes([800]); im = Image.new('L', (w*k, h*k)); ImageDraw.Draw(im).text((w*k/2, h*k/2), text, 255, f, anchor='mm')
    a = np.asarray(im.resize((w, h), Image.BOX))/255.; e = np.asarray(im.filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.GaussianBlur(5)).resize((w, h), Image.BOX))/255.; return np.dstack([a[..., None]*(255, 250, 240)+(1-a[..., None])*(14, 40, 70), np.maximum(a, e)*255])
def heaven(sun, low=(206, 232, 250), high=(52, 128, 226), light=(255, 244, 214), cloud=1., seed=73):
    """The whole sky in one round picture, for what reflects it."""
    n = 128; y, x = np.mgrid[:n, :n]/n*2-1; r = np.clip(np.hypot(x, y)/.97, 0, 1); up = np.sqrt(1-r*r); d = np.dstack([x/.97, up, y/.97]); g = np.clip(d@norm(sun), 0, 1); c = old.mix(low, high, np.clip(up*1.15, 0, 1)); w = np.clip(old.noise(n, seed, 1.7)*.75, 0, 1)*np.clip(up*2.2, 0, 1)*cloud; c = c*(1-w[..., None])+255*w[..., None]; return np.clip(c+np.array(light)*(g**60*1.4+.35*g**8)[..., None], 0, 255)
def painted_ice(n=128): f = old.noise; v = np.clip(1-np.abs(f(n, 84, 1.7))*14, 0, 1)+.6*np.clip(1-np.abs(f(n, 86, 1.6))*20, 0, 1); l = 150+40*f(n, 83, 1.1)+90*v; return np.dstack([l*.78, l*.95, l*1.08]).clip(0, 255)
def pictures():
    P = world.more(world.pictures()); n = 128; f = old.noise; full = lambda v, k=8: np.full((k, k, 3), float(v)); P['white'], P['dry'] = full(255), full(128); three = lambda a: np.dstack([a]*3)
    P['web'] = three((.29+.71*(old.caustic(n)[..., 3]/255)**.8)*255); P['ripple'] = np.dstack([128+118*np.clip(f(n, 71, 1.5)*.6, -1, 1)]*3+[128+118*np.clip(f(n, 72, 1.5)*.6, -1, 1)])
    P['leaves'] = three(60+110*np.clip(f(n, 81, 1.2)*2.2+.75, 0, 1)); y, x = np.mgrid[:n, :n]/n*2-1; r = np.hypot(x, y); P['cookie'] = three(168*np.sqrt(np.clip((.93-r)*5, 0, 1)*np.clip(1.15-r*.55+.12*np.sin(r*38)*(r > .3), 0, 1)))
    d = f(n, 83, 1.1); P['frost'] = np.dstack([196+40*d, 226+22*d, np.full((n, n), 250.), 40+70*np.clip(np.abs(f(n, 82, 1.6))*2, 0, 1)+90*np.clip(1-np.abs(f(n, 84, 1.7))*14, 0, 1)])
    im = Image.new('RGB', (512, 512), (96, 54, 14)); D = ImageDraw.Draw(im); q = np.random.default_rng(9)
    for _ in range(620):
        X, Y, R, l = *q.uniform(0, 512, 2), q.uniform(24, 34), q.uniform(.7, 1.1); sq = q.uniform(.55, 1)
        for ox in (-512, 0, 512):
            for oy in (-512, 0, 512):
                for e, col in ((1.12, (92, 50, 10)), (1, (255, 214, 110)), (.80, (206, 146, 44)), (.70, (250, 200, 92)), (.3, (214, 154, 52))): D.ellipse((X+ox-R*e, Y+oy-R*e*sq, X+ox+R*e, Y+oy+R*e*sq), tuple(int(min(255, v*l)) for v in col))
    P['coins'] = np.asarray(im.resize((256, 256), Image.LANCZOS)).astype(float)
    n = 256; y, x = np.mgrid[:n, :n]/n; k = np.floor(y*8).astype(int); u = y*8 % 1; e = np.clip(np.minimum(u, 1-u)*11, 0, 1); t = q.uniform(0, 1, 8)[k]; g = f(n, 74, 1.3, 9.); gaps = q.uniform(0, 1, 8)[k]; e = e*np.clip(np.abs((x-gaps+.5) % 1-.5)*90, .25, 1); c = old.mix((112, 74, 52), (214, 166, 120), np.clip(.42+.3*t+.24*g, 0, 1)); moss = np.clip(f(n, 75, 1.7)*1.1-.35, 0, .75)[..., None]; P['hull'] = (c*(1-moss)+np.array((88, 150, 112))*moss)*(.42+.58*e)[..., None]
    # stone blocks with carved squares; marble; jungle ground, bark, leaf; falling water; snow; wallpaper; curtains of the northern light
    n = 128; y, x = np.mgrid[:n, :n]/n; joint = lambda u, k: np.clip(np.minimum(u, 1-u)*k, 0, 1); r = np.floor(y*4); X = (x*2+.5*(r % 2)) % 1; e = joint(y*4 % 1, 9)*joint(X, 18); l = (170+26*f(n, 91, 1.3)+16*f(n, 92, .7))*(.55+.45*e); P['blocks'] = np.dstack([l*1.02, l*.96, l*.82])
    v = np.clip(1-np.abs(f(n, 93, 1.8))*9, 0, 1); tile = ((np.floor(x*2)+np.floor(y*2)) % 2)[..., None]; e = joint(x*2 % 1, 30)*joint(y*2 % 1, 30); P['marble'] = ((1-tile)*np.array((236, 226, 206))+tile*np.array((96, 128, 122)))*(.72+.28*e)[..., None]*(1-.30*v)[..., None]
    g = f(n, 94, 1.4); h = f(n, 95, .8); P['jungle'] = np.dstack([96+34*g+16*h, 128+30*g+20*h, 58+14*g]).clip(0, 255); l = 128+44*np.sin((x+.02*f(n, 96, 1.7))*6.283*7)+30*f(n, 97, .9); P['bark'] = np.dstack([l*1.04, l*.80, l*.58]).clip(20, 255)
    u = np.abs(x-.5)*2; w = np.sin(np.pi*np.clip(y, 0, 1))**.6*.98; a = np.clip((w-u)*14, 0, 1); l = .72+.28*np.clip(np.abs(u*2.2-y*6 % 1), 0, 1); P['leaf'] = np.dstack([84*l, 176*l, 62*l, 255*a])
    s = np.clip(f(n, 98, 1.2, 1)+0, -2, 2); st = sum(np.sin(2*np.pi*(x*k+q.uniform())+1.3*np.sin(2*np.pi*(y+q.uniform())))*q.uniform(.4, 1) for k in (3, 5, 8, 13, 19))/2.4; P['fall'] = np.dstack([np.clip(206+34*st, 0, 255), np.clip(232+20*st, 0, 255), np.full((n, n), 255.), np.clip(150+80*st+40*s, 40, 245)])
    l = 238+8*f(n, 99, 1.5)+6*f(n, 100, .6); P['snow'] = np.dstack([l*.95, l*.98, l*1.04]).clip(0, 255); l = 150+60*f(n, 101, 1.5); P['cliff'] = np.dstack([l*.84, l*.93, l*1.10]).clip(20, 255)
    k = np.sin(x*2*np.pi*8); d = np.clip(1.2-5*np.abs(np.hypot((x*8 % 1)-.5, ((y*6+.5*(np.floor(x*8) % 2)) % 1-.5)*1.3)-.22), 0, 1); P['paper'] = np.array((112, 72, 112))+k[..., None]*7+d[..., None]*np.array((70, 58, 30)); P['paper'] = (P['paper']+10*f(n, 102, 1.4)[..., None]).clip(0, 255)
    y, x = np.mgrid[:64, :256]/np.array([64, 256])[:, None, None]; s = np.clip(.55+.45*sum(np.sin(2*np.pi*(x*k+p)) for k, p in ((5, .1), (9, .5), (17, .3), (31, .7)))/2, 0, 1); a = np.clip(y*1.15, 0, 1)**1.7*np.clip((1-y)*7, 0, 1)*s; P['aurora'] = np.dstack([(110*(1-y)+40*y), 255*y+60*(1-y), 190*np.ones_like(y), 255*a])
    im = Image.new('RGB', (512, 512), (232, 204, 150)); D = ImageDraw.Draw(im); w = [(70, 400), (150, 330), (130, 230), (230, 190), (300, 260), (390, 210), (420, 110)]         # the map: a way through six places, and a cross
    for X, Y, R, c in ((90, 420, 60, (120, 176, 190)), (150, 240, 62, (120, 170, 96)), (300, 270, 60, (214, 176, 90)), (390, 200, 54, (150, 140, 180)), (420, 90, 60, (214, 230, 240)), (250, 100, 70, (120, 176, 190))): D.ellipse((X-R*1.3, Y-R*.8, X+R*1.3, Y+R*.8), c)
    for a, b in zip(w, w[1:]): [D.line((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[0]+(b[0]-a[0])*(t+.1), a[1]+(b[1]-a[1])*(t+.1)), (120, 50, 30), 11) for t in np.arange(0, 1, .2)]
    D.line((385, 75, 455, 145), (214, 40, 40), 20); D.line((455, 75, 385, 145), (214, 40, 40), 20); D.rectangle((10, 10, 501, 501), outline=(150, 104, 60), width=12); P['map'] = np.asarray(im.resize((128, 128), Image.LANCZOS)).astype(float)
    y, x = np.mgrid[:16, :64]/np.array([16, 64])[:, None, None]; a = np.exp(-((x-.5)/.16)**2)*np.clip((.5-np.abs(x-.5))*8, 0, 1); P['beam'] = np.dstack([np.full((16, 64), 255.)]*3+[255*a])
    P['heaven'] = heaven(norm(V(.40, .84, -.30))); return P
