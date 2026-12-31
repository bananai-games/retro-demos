"""The pictures: the skins of the cast as the PS2 has them, and what the city is made of."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import world; from director import *; import pictures as old
FONT = '../dreamcast/assets/outfit-variable.ttf'; RIPPLES = 16
def font(size, bold=800): f = ImageFont.truetype(FONT, size); f.set_variation_by_axes([bold]); return f
def word(text, w=512, h=64, size=40):
    """In white with a dark edge; the font is Outfit (SIL OFL)."""
    k = 4; size = min(size, size*(w-24)*k/font(size*k).getlength(text)); im = Image.new('L', (w*k, h*k)); ImageDraw.Draw(im).text((w*k/2, h*k/2), text, 255, font(int(size*k)), anchor='mm')
    a = np.asarray(im.resize((w, h), Image.BOX))/255.; e = np.asarray(im.filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.GaussianBlur(5)).resize((w, h), Image.BOX))/255.; return np.dstack([a[..., None]*(255, 250, 244)+(1-a[..., None])*(24, 10, 52), np.maximum(a, e)*255])
def tube(draw, w, h, c, k=3, thick=5):
    """What `draw` traces, as a tube of neon: nearly white inside, its colour round it."""
    im = Image.new('L', (w*k, h*k)); draw(ImageDraw.Draw(im), k, thick*k); g = lambda r: np.asarray((im.filter(ImageFilter.GaussianBlur(r*k)) if r else im).resize((w, h), Image.BOX)).astype(float)/255; c = np.array(c, float); return np.clip(np.clip(g(.6), 0, 1)[..., None]*(c*.45+150)+np.clip(g(5)*1.5, 0, 1)[..., None]*c*.55+np.clip(g(13)*1.5, 0, 1)[..., None]*c*.35, 0, 255)
def sign(text, w, h, c, size, down=False, frame=True):
    def draw(d, k, t):
        f = font(size*k, 500)
        if down: [d.text((w*k/2, h*k*(i+.5+.25)/(len(text)+.5)), x, 0, f, anchor='mm', stroke_width=t//2, stroke_fill=255) for i, x in enumerate(text)]
        else: d.text((w*k/2, h*k*.51), text, 0, f, anchor='mm', stroke_width=t//2, stroke_fill=255)
        frame and d.rounded_rectangle((10*k, 10*k, (w-10)*k, (h-10)*k), 14*k, outline=255, width=t)
    return tube(draw, w, h, c)
def ripples(n=256):
    """How the water's skin leans while it rains, over and over: rings that open; and where the street has pools (the alpha)."""
    r = np.random.default_rng(11); y, x = np.mgrid[:n, :n]; D = [(r.uniform(0, n), r.uniform(0, n), r.uniform(), r.uniform(22, 44)) for _ in range(54)]; f = old.noise; pool = np.clip(f(n, 21, 1.6)*1.3+.62, 0, 1); w = [(r.integers(-9, 10), r.integers(-9, 10), r.integers(1, 3)*r.choice((-1, 1)), r.uniform(0, 6.28)) for _ in range(14)]; o = []
    for k in range(RIPPLES):
        t = k/RIPPLES; h = sum(.10*np.sin(2*np.pi*((a*x+b*y)/n+c*t)+p) for a, b, c, p in w)
        for cx, cy, p, R in D:
            u = (t+p) % 1; dx, dy = (x-cx+n/2) % n-n/2, (y-cy+n/2) % n-n/2; q = np.hypot(dx, dy); h = h+np.sin((q-u*R)*.95)*np.exp(-((q-u*R)/5)**2)*(1-u)**1.2*1.5
        g = lambda a: np.clip(64+30*(np.roll(h, -1, a)-np.roll(h, 1, a)), 1, 127); o.append(np.dstack([pool*255, g(0), g(1), pool*255]))
    return o
def cube(n=64):
    """Six squares round the middle: whatever way one looks, the way itself, one long."""
    q = (np.arange(n)+.5)/n*2-1; u, v = np.meshgrid(q, q); e = np.ones((n, n)); return [norm(np.dstack(f))*127.5+127.5 for f in ((e, -v, -u), (-e, -v, u), (u, e, v), (u, -e, -v), (u, -v, e), (-u, -v, -e))]
def slide(n=256):
    """The city's sky as a car's body sees it: dark, with rows of lamps and signs that pass."""
    r = np.random.default_rng(41); im = Image.new('RGB', (n, n), (22, 16, 44)); d = ImageDraw.Draw(im); C = [(255, 226, 170), (255, 70, 160), (60, 200, 255), (255, 170, 60), (180, 100, 255), (120, 255, 140)]
    for i in range(8): y = i*32+8; d.rectangle((40, y, 58, y+15), C[0]); d.rectangle((198, y+8, 216, y+23), C[0])
    for i in range(26): x, y, w, h = *r.integers(0, n, 2), r.integers(8, 30), r.integers(8, 44); d.rectangle((int(x), int(y), int(x+w), int(y+h)), C[int(r.integers(1, 6))])
    return np.asarray(Image.fromarray(np.tile(np.asarray(im), (3, 3, 1))).filter(ImageFilter.GaussianBlur(3.5))).astype(float)[n:2*n, n:2*n]*1.1
def leaning(h, k):
    """A relief as a picture: which way each point of it looks (red, green, blue), and how light it is."""
    dx, dy = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k, (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k; N = norm(np.dstack([-dx, -dy, np.ones_like(h)])); return N*127.5+127.5
def pictures():
    P = world.more(world.pictures()); f = old.noise; n = 256; y, x = np.mgrid[:n, :n]/n; joint = lambda u, k: np.clip(np.minimum(u, 1-u)*k, 0, 1); full = lambda v: np.full((8, 8, 3), float(v)); P['white'] = full(255)
    r = np.random.default_rng(4); Y = y*16; row = np.floor(Y).astype(int); X = x*10+.5*(row % 2); col = np.floor(X).astype(int) % 10; t = r.uniform(.72, 1.15, (16, 10))[row, col]; e = np.clip(joint(Y % 1, 5)*joint(X % 1, 8)*1.3, 0, 1)**.6; l = (74+15*f(n, 22, 1.2)+11*f(n, 23, .6))*t*(.34+.66*e); P['cobble'] = np.dstack([l*.92, l*.95, l*1.10])
    # walls: small bricks, plaster, metal; and windows, some with who lives there still up
    Y = y*24; row = np.floor(Y).astype(int); X = x*8+.5*(row % 2); t = r.uniform(.8, 1.12, (24, 8))[row, np.floor(X).astype(int) % 8]; e = joint(Y % 1, 7)*joint(X % 1, 20); l = (150+22*f(n, 24, 1.3))*t*(.55+.45*e); P['brick'] = np.dstack([l*1.02, l*.80, l*.80]); l = 168+24*f(n, 25, 1.6)-26*np.clip(f(n, 26, 1.7), 0, 2); P['wall'] = np.dstack([l]*3).clip(20, 255)
    l = 150+50*np.sin(2*np.pi*x*24)*.5+20*f(n, 27, 1.4); P['metal'] = np.dstack([l*.92, l*.98, l*1.06]).clip(0, 255)
    im = Image.new('RGB', (256, 256), (10, 10, 20)); d = ImageDraw.Draw(im); H = [(255, 196, 110), (255, 220, 160), (30, 34, 62), (120, 220, 255), (24, 26, 50), (255, 150, 120), (28, 30, 56), (255, 206, 130)]
    for i in range(16):
        X, Y = i % 4*64, i//4*64; c = H[i % 8]; hot = max(c) > 100; d.rectangle((X, Y, X+63, Y+63), (34, 30, 46))
        for j in range(54): k = .62+.38*j/54 if hot else 1.25-.6*j/54; d.line((X+5, Y+5+j, X+58, Y+5+j), tuple(int(min(255, q*k)) for q in c))
        if hot and i % 3 == 0: d.ellipse((X+22, Y+26, X+38, Y+42), tuple(q//5 for q in c)); d.rectangle((X+17, Y+42, X+43, Y+58), tuple(q//5 for q in c))
        if hot and i % 3 == 1: d.rectangle((X+5, Y+5, X+17, Y+58), tuple(int(q*.55) for q in c)); d.rectangle((X+46, Y+5, X+58, Y+58), tuple(int(q*.55) for q in c))
        if hot and i % 3 == 2: [d.line((X+5, Y+q, X+58, Y+q), tuple(int(v*.6) for v in c), 2) for q in range(Y % 1+9, 34, 6)]
        d.line((X+31, Y+5, X+31, Y+58), (30, 26, 40), 3); d.line((X+5, Y+30, X+58, Y+30), (30, 26, 40), 3)
    P['panes'] = np.asarray(im).astype(float); PINK, CYAN, AMBER, LIME, VIOLET, RED = (255, 50, 150), (30, 210, 255), (255, 160, 30), (110, 255, 90), (170, 80, 255), (255, 50, 50)
    P['s0'] = sign('RAMEN', 256, 128, AMBER, 60); P['s1'] = sign('ARCADE', 64, 256, CYAN, 36, True); P['s2'] = sign('HOTEL', 64, 256, PINK, 40, True); P['s3'] = sign('BUBBLES', 256, 64, LIME, 36, frame=False); P['s4'] = sign('OPEN', 128, 64, RED, 32); P['s5'] = sign('AQUA BAR', 256, 128, VIOLET, 44); P['s6'] = sign('24H', 128, 128, CYAN, 46)
    def fish(d, k, t): d.ellipse((60*k, 34*k, 176*k, 94*k), outline=255, width=t); d.line((172*k, 64*k, 220*k, 32*k, 220*k, 96*k, 172*k, 64*k), 255, t, 'curve'); d.ellipse((84*k, 54*k, 94*k, 64*k), fill=255); d.arc((104*k, 44*k, 136*k, 84*k), -80, 80, 255, t)
    def cup(d, k, t): d.line((36*k, 40*k, 46*k, 112*k, 82*k, 112*k, 92*k, 40*k, 36*k, 40*k), 255, t, 'curve'); d.line((66*k, 40*k, 78*k, 12*k, 90*k, 12*k), 255, t, 'curve'); [d.ellipse((a*k, b*k, (a+9)*k, (b+9)*k), fill=255) for a, b in ((50, 96), (62, 98), (73, 95), (57, 85), (68, 86))]
    def arrow(d, k, t): d.line((20*k, 64*k, 100*k, 64*k), 255, t); d.line((72*k, 34*k, 104*k, 64*k, 72*k, 94*k), 255, t, 'curve')
    P['s7'] = tube(fish, 256, 128, PINK); P['s8'] = tube(cup, 128, 128, LIME); P['s9'] = tube(arrow, 128, 128, AMBER)
    P['slide'] = slide(); h = f(128, 71, 1.9)*1.0+.25*f(128, 72, 1.2); g = lambda a: np.clip(64+34*(np.roll(h, -1, a)-np.roll(h, 1, a))*2.2, 1, 127); P['glassy'] = np.dstack([np.full((128, 128), 64.), g(0), g(1), np.full((128, 128), 255.)]); P['ripples'] = ripples(); P['cube'] = cube(); a = np.zeros((64, 16, 4)); a[..., :3] = 255; yy, xx = np.mgrid[:64, :16]; a[..., 3] = 255*np.exp(-((xx-7.5)/2.8)**2)*np.sin(np.pi*(yy+.5)/64); P['needle'] = a; y, x = (np.mgrid[:64, :64]+.5)/64; P['ray'] = np.dstack([np.full((64, 64), 255.)]*3+[255*np.exp(-((x-.5)/(.07+.12*y))**2)*(1-.45*y)*np.clip((1-y)*9, 0, 1)]); return P
