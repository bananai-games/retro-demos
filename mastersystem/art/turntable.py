"""The axolotl in three dimensions, of flat faces, all the way round: 75 pictures
of 128x128 in assets/turn.png. Balls squeezed and joined, lit by one lamp."""
import numpy as np
from PIL import Image
from paint import P, save
N, S, Z = 75, 128, 4
def ico():
    t = (1+5**.5)/2; v = [(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]
    f = [(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    return np.array(v)/np.linalg.norm(v[0]), f
def split(v, f):
    v = [tuple(p) for p in v]; m = {}; out = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in m: p = np.add(v[a], v[b]); v.append(tuple(p/np.linalg.norm(p))); m[k] = len(v)-1
        return m[k]
    for a, b, c in f: d, e, g = mid(a, b), mid(b, c), mid(c, a); out += [(a, d, g), (d, b, e), (g, e, c), (d, e, g)]
    return np.array(v), out
V0, F0 = ico(); V1, F1 = split(V0, F0)
parts = []
def ball(c, r, tone, fine=1, turn=0):
    v = (V1 if fine else V0)*np.array(r); q = np.radians(turn); v = np.stack([v[:, 0]*np.cos(q)-v[:, 1]*np.sin(q), v[:, 0]*np.sin(q)+v[:, 1]*np.cos(q), v[:, 2]], 1)+c; parts.append((v, F1 if fine else F0, tone))
# x right, y up, z to the viewer
ball((0, .52, 0), (.62, .48, .5), 0); ball((0, -.32, -.02), (.36, .42, .32), 0); ball((0, -.36, .14), (.24, .32, .22), 1)
for s in (-1, 1):
    ball((s*.28, .56, .43), (.11, .15, .09), 2, 0); ball((s*.31, .62, .51), (.04, .05, .03), 3, 0); ball((s*.42, .36, .36), (.09, .05, .05), 5, 0)
    ball((s*.38, -.2, .12), (.2, .09, .1), 0, 0, s*-30); ball((s*.2, -.74, .1), (.15, .1, .2), 0, 0)
    for a, l in ((42, .5), (12, .56), (-18, .46)):
        q = np.radians(a); c = (s*(.52+np.cos(q)*l*.5), .56+np.sin(q)*l*.7, -.08); ball(c, (l*.5, .085, .09), 4, 0, a if s > 0 else 180-a); ball((s*(.52+np.cos(q)*l), .56+np.sin(q)*l*1.15, -.08), (.11, .11, .11), 4, 0)
ball((0, -.5, -.42), (.12, .16, .34), 0, 0); ball((0, -.42, -.74), (.07, .24, .2), 4, 0)
PAL = P('000 312 322 323 333 302 211 201 100 001 313 303 203 102 311 212')
RAMP = {0: [6, 15, 1, 2, 2, 3, 3], 1: [15, 1, 2, 3, 3, 4, 4], 2: [8, 9, 9, 9, 9, 9, 9], 3: [4]*7, 4: [13, 7, 12, 5, 5, 11, 10], 5: [14]*7}
L = np.array([-.45, .7, .65]); L /= np.linalg.norm(L)
def picture(k):
    q = k/N*2*np.pi; c, s = np.cos(q), np.sin(q); W = S*2; zb = np.full((W, W), -9.); out = np.zeros((W, W), int); tilt = .22; ct, st = np.cos(tilt), np.sin(tilt)
    for v, f, tone in parts:
        x = v[:, 0]*c+v[:, 2]*s; z = -v[:, 0]*s+v[:, 2]*c; y = v[:, 1]*ct-z*st; z = v[:, 1]*st+z*ct; p = np.stack([x, y, z], 1); g = 4.4/(4.4-z); sx = W/2+x*g*W*.385; sy = W*.52-y*g*W*.385
        for a, b, d in f:
            n = np.cross(p[b]-p[a], p[d]-p[a]); n /= np.linalg.norm(n)+1e-9
            if n@(np.array([0, 0, 4.4])-p[a]) <= 0: continue
            xs, ys = sx[[a, b, d]], sy[[a, b, d]]; x0, x1, y0, y1 = int(max(0, xs.min())), int(min(W-1, xs.max()+1)), int(max(0, ys.min())), int(min(W-1, ys.max()+1)); yy, xx = np.mgrid[y0:y1+1, x0:x1+1]
            D = (ys[1]-ys[2])*(xs[0]-xs[2])+(xs[2]-xs[1])*(ys[0]-ys[2])
            if abs(D) < 1e-6: continue
            u = ((ys[1]-ys[2])*(xx-xs[2])+(xs[2]-xs[1])*(yy-ys[2]))/D; w = ((ys[2]-ys[0])*(xx-xs[2])+(xs[0]-xs[2])*(yy-ys[2]))/D; t = 1-u-w; zz = u*p[a, 2]+w*p[b, 2]+t*p[d, 2]
            on = (u >= -.001) & (w >= -.001) & (t >= -.001) & (zz > zb[y0:y1+1, x0:x1+1]); lit = int(np.clip((n@L*.62+.42)*7, 0, 6)); zb[y0:y1+1, x0:x1+1][on] = zz[on]; out[y0:y1+1, x0:x1+1][on] = RAMP[tone][lit]
    o = out.reshape(S, 2, S, 2).transpose(0, 2, 1, 3).reshape(S, S, 4)
    return np.apply_along_axis(lambda t: np.bincount(t, minlength=16).argmax(), 2, o)
if __name__ == '__main__':
    fr = [picture(k) for k in range(N)]; sheet = fr+[np.zeros((S, S), int)]*(-N % 8); save('turn', np.vstack([np.hstack(sheet[i:i+8]) for i in range(0, N, 8)]), PAL)
    c = []
    for f in fr: t = f.reshape(16, 8, 16, 8).transpose(0, 2, 1, 3).reshape(256, 64); c.append(len({min(bytes(q.astype('uint8')) for q in (a.reshape(8, 8), a.reshape(8, 8)[:, ::-1], a.reshape(8, 8)[::-1], a.reshape(8, 8)[::-1, ::-1])) for a in t}))
    print('tiles a picture', min(c), max(c), sum(c)*32)
