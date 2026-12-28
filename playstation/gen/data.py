"""assets/ into what the program carries: models, textures in the console's colours, the two ways
through space (the caves, the slide). Everything goes in build/data.s, by name, for data.h."""
import numpy as np, glob, os, math
from PIL import Image
out = []
def put(name, b): b += bytes(-len(b) % 4); open(f'build/{name}.bin', 'wb').write(b); out.append((name, len(b)))
def model(path):
    """corners, the way they look, colours, faces of four then of three; y goes down and z away, as the console sees"""
    v, n, c, f, t, w, wn = [], [], [], [], [], [], []      # w: the same corners in a second pose
    for l in open(path):
        p = l.split()
        if p[0] == 'v': v.append([float(q) for q in p[1:4]]); c.append([int(float(q)) for q in p[4:7]])
        elif p[0] == 'vn': n.append([float(q) for q in p[1:4]])
        elif p[0] in ('w', 'wn'): (w if p[0] == 'w' else wn).append([float(q) for q in p[1:4]])
        elif p[0] == 'vt': t.append(int(p[1]) | int(p[2]) << 8)      # a place on the figure's sheet, kept beside the normal
        elif p[0] == 'f': f.append([int(q)-1 for q in p[1:]])
    while len(v) % 3:      # the console takes corners by threes, and lights the last ones by the third's distance
        for q in (v, n, c)+((t,) if t else ())+((w, wn) if w else ()): q.append(q[-1])
    turn = np.array((1, -1, -1)); v, n = np.array(v)*turn, np.array(n)*turn; w, wn = (np.array(w)*turn, np.array(wn)*turn) if w else (v[:0], n[:0]); r = int(np.linalg.norm(np.vstack((v, w)), axis=1).max())+1; Q = [q for q in f if len(q) == 4]; T = [q for q in f if len(q) == 3]
    pad = lambda a, k: np.hstack((np.rint(a*k), np.zeros((len(a), 1)))).astype('<i2').tobytes()
    look = np.hstack((np.rint(n*4096), np.array(t or [0]*len(n))[:, None])).astype('<i8').astype('<i2').tobytes()
    hull = pad(v+n*3.2, 1) +(pad(w, 1)+pad(w+wn*3.2, 1) if len(w) else b'') if t else b''      # a sheet's figure: the same corners a little further out, for its dark line; then both again in the second pose
    return np.array((len(v), len(Q), len(T), r), '<u2').tobytes()+pad(v, 1)+look+np.hstack((np.array(c), np.zeros((len(c), 1), int))).astype('u1').tobytes()+np.array([(a, b, d, e) for a, b, e, d in Q], '<u2').tobytes()+np.array([(*q, 0) for q in T], '<u2').tobytes()+hull
def colour(p): r, g, b = (int(q)*31//255 for q in p[:3]); return r | g << 5 | b << 10 | 0x8000
def texture(name, colours, clear):      # 16 colours or 256; the first is what is not there
    a = np.asarray(Image.open(f'assets/{name}.png').convert('RGB')); gone = (a.sum(2) == 0) if clear else np.zeros(a.shape[:2], bool); q = Image.fromarray(a).quantize(colours-1, Image.Quantize.MEDIANCUT if name != 'words' else Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE if clear else Image.Dither.FLOYDSTEINBERG); P = np.array(q.getpalette()[:3*(colours-1)]); P = np.pad(P, (0, 3*(colours-1)-len(P))).reshape(-1, 3); i = np.asarray(q)+1; i = np.where(gone, 0, i).astype('u1')
    b = (i[:, ::2] | i[:, 1::2] << 4).tobytes() if colours == 16 else i.tobytes(); return b, np.array([0]+[colour(p) for p in P], '<u2').tobytes()
def way(P, up0, bank=None):
    """points a row apart, each with its own right, down and ahead; the ups follow the bends smoothly"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.array(up0, float); o = b''
    for i, (p, t) in enumerate(zip(P, T)):
        u = u-t*(u@t); u /= np.linalg.norm(u); a = bank[i] if bank is not None else 0; r = np.cross(t, u); x = r*math.cos(a)+u*math.sin(a); y = np.cross(t, x); o += np.rint(p).astype('<i4').tobytes()+np.rint(np.array((x, y, t))*4096).astype('<i2').tobytes()+b'\0\0'
    return o
def ways():
    n = 420; s = np.arange(n); P = np.stack((420*np.sin(s*.045)+160*np.sin(s*.11), 260*np.sin(s*.037+1)+90*np.sin(s*.09), s*150.), 1); put('way_cave', way(P, (0, -1, 0)))
    # the slide: a heading and a slope for every row, the bends lean, and two loops
    n = 400; L = 90.; p = np.zeros(3); P = []; H = 0; B = []; E = []
    for i in range(n):
        yaw = .75*math.sin(i*.055)+.35*math.sin(i*.127+1); pitch = .26+.16*math.sin(i*.083); f = np.array((math.sin(yaw)*math.cos(pitch), math.sin(pitch), math.cos(yaw)*math.cos(pitch))); P.append(p.copy()); p = p+f*L
        B.append(-(.75*.055*math.cos(i*.055)+.35*.127*math.cos(i*.127+1))*13)
    P = np.array(P)
    for at in (205, 275):      # a circle put in the way: 26 rows, a little aside so that it does not meet itself
        m = 26; q = P[at]; t = P[at+1]-P[at]; t /= np.linalg.norm(t); r = np.cross(t, (0, -1, 0)); r /= np.linalg.norm(r); d = np.cross(t, r); d = d if d[1] > 0 else -d; R = m*L/(2*np.pi)
        ring = np.array([q+t*R*math.sin(a)-d*R*(1-math.cos(a))+r*a*46 for a in np.arange(1, m+1)*2*np.pi/m]); P = np.vstack((P[:at+1], ring, P[at+1:]+ring[-1]-q)); B = B[:at+1]+[B[at]*(1-k/m)+B[at+1]*k/m for k in range(m)]+B[at+1:]
    k = np.hanning(9); k /= k.sum(); B = np.convolve(B, k, 'same'); put('way_slide', way(P, (0, -1, 0), B)); return len(P)
def build():
    os.makedirs('build', exist_ok=True); names = []
    for p in sorted(glob.glob('assets/models/*.obj')): n = 'm_'+os.path.basename(p)[:-4].replace('-', '_'); put(n, model(p)); names.append(n)
    clut = {}
    for n, k, clear in (('words', 16, 1), ('cloud', 16, 1), ('mirror', 256, 0), ('floor', 16, 0), ('water', 16, 0), ('rock', 16, 0), ('slide', 16, 0), ('glow', 16, 1), ('star', 16, 1), ('sun', 16, 1)): b, c = texture(n, k, clear); put('t_'+n, b); put('c_'+n, c); names += ['t_'+n, 'c_'+n]
    for p in sorted(glob.glob('assets/skin-*.png')): n = os.path.basename(p)[5:-4]; b, c = texture('skin-'+n, 256, 0); put('t_skin_'+n, b); put('c_skin_'+n, c)
    put('sines', np.rint(np.sin(np.arange(4096)*2*np.pi/4096)*4096).astype('<i2').tobytes()); print('the slide has', ways(), 'rows')
    return out
def write():
    with open('build/data.s', 'w') as f:
        f.write('.section .rodata\n'+''.join(f'.global {n}\n.balign 4\n{n}: .incbin "build/{n}.bin"\n' for n, _ in out))
    with open('build/data.h', 'w') as f: f.write('/* made by gen/data.py */\n'+''.join(f'extern const uint32_t {n}[{b//4}];\n' for n, b in out))
    print('data', sum(b for _, b in out)//1024, 'KB')
