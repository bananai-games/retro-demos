"""The three backdrops after the reef, in assets/: each 128 by 96, over and over across, and four
pictures one under the other, for the water moves. Run it only to draw them anew."""
import os, math, random
from PIL import Image, ImageDraw
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); K = 4; N, V = 128, 96
def page(draw):
    """What goes out at a side comes in at the other."""
    a = Image.new('L', (3*N*K, V*K)); d = ImageDraw.Draw(a)
    for s in (0, 1, 2): draw(d, lambda *p: [((x+s*N)*K, y*K) for x, y in p])
    return a.crop((N*K, 0, 2*N*K, V*K)).resize((N, V), Image.BOX).point(lambda v: 255 if v > 127 else 0)
def kelp(p):
    s = (0, 1, 0, -1)[p]
    def draw(d, P):
        for x, top, w, h in ((20, 6, 2.6, 1), (62, 40, 2.2, -1), (100, 18, 2.6, -1)):
            at = lambda y: x+h*5*math.sin((V-y)/21+.6*h)+s*2.2*((V-y)/V)**1.3
            for y in range(top, V): a, b = at(y), at(y+1); t = w*(.45+.55*(y-top)/(V-top)); d.polygon(P((a-t, y), (a+t, y), (b+t, y+1.2), (b-t, y+1.2)), fill=255)
            for n, y in enumerate(range(top+4, V-8, 11)):
                a = at(y); q = 1 if n % 2 else -1; l = 11+3*math.sin(n*2+x)
                d.polygon(P((a, y+3), (a+q*l*.4, y-3), (a+q*l, y-5-s), (a+q*l*.75, y+1), (a+q*l*.3, y+5)), fill=255)
        for x, r in ((0, 9), (80, 7)): d.ellipse(P((x-r*1.6, V-r), (x+r*1.6, V+r)), fill=255)
    return page(draw)
def temple(p):
    s = (0, 1, 0, -1)[p]
    def draw(d, P):
        box = lambda x, y, w, h, f=255: d.rectangle(P((x, y), (x+w-.3, y+h-.3)), fill=f)
        d.polygon(P((2, 26), (44, 4), (86, 26)), fill=255); d.polygon(P((16, 23), (44, 8), (72, 23)), fill=0); d.ellipse(P((39, 12), (49, 22)), fill=255)
        box(2, 28, 84, 6); box(4, 35, 80, 2)
        for x, top in ((8, 38), (32, 38), (64, 38)):
            box(x-2, top, 16, 4); box(x, top+5, 12, V-16-top-5)
            for k in (3, 8): box(x+k, top+8, 1, V-16-top-13, 0)
        box(98, 54, 12, 26); d.polygon(P((97, 57), (100, 48), (105, 55), (111, 46), (111, 57)), fill=255)
        for k in (3, 8): box(98+k, 58, 1, 20, 0)
        for k in range(3): box(2-k*2+4, 80+k*5, 80+k*4, 4)
        box(94, 80, 20, 4); d.polygon(P((90, V), (94, 88), (112, 86), (122, V)), fill=255)
        for x, h in ((119, 26), (123, 36), (91, 20)):
            for y in range(h):
                c = x+2*math.sin(y/5)+s*1.6*(y/36); d.rectangle(P((c-1, V-y-1), (c+1, V-y)), fill=255)
    return page(draw)
def vents(p):
    def draw(d, P):
        for x, w, h in ((26, 15, 44), (52, 9, 26), (92, 17, 56)):
            e = [(x-w, V), (x-w*.62, V-h*.35), (x-w*.66, V-h*.42), (x-w*.36, V-h*.8), (x-w*.42, V-h), (x+w*.42, V-h), (x+w*.34, V-h*.75), (x+w*.6, V-h*.45), (x+w*.56, V-h*.3), (x+w, V)]; d.polygon(P(*e), fill=255)
            d.line(P((x-w*.1, V-h*.85), (x-w*.25, V-h*.4), (x-w*.1, V)), fill=0, width=K)
            if h > 40:                                      # smoke: a picture further up each time, and it begins again
                for k in range(5):
                    y = V-h-6-(k+p/4)*14; r = 2.6+(k+p/4)*1.25
                    if y > r: cx = x+4*math.sin(y/13); d.ellipse(P((cx-r, y-r), (cx+r, y+r)), fill=255)
        for x in range(0, N, 16): d.polygon(P((x-9, V), (x, V-6-5*((x//16)%3)), (x+9, V)), fill=255)
    return page(draw)
for f in (kelp, temple, vents):
    o = Image.new('L', (N, 4*V)); [o.paste(f(p), (0, p*V)) for p in range(4)]; o.convert('1').save(f'assets/{f.__name__}.png')
