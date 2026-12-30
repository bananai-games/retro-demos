"""python check.py: every picture and its sound, asked for one by one: none missing, none empty; how loud each bar is; and
how much the RDP has to paint, reckoned from the rows, because the emulator does not count its time."""
import sys, struct; sys.path.insert(0, 'gen')
from film import *; import scenes
c = Console(); black, last, still = [], None, 0; t = time.time()
T = [a*56 for a in scenes.STARTS]; per = lambda q, f: [f(q[len(q)*a//T[-1]:len(q)*b//T[-1]]) for a, b in zip(T, T[1:])]
for n in range(many()):
    c.run(); c.run(); a = np.asarray(c.im)[::4, ::4]; black += [n]*int(a.max() < 24); still += last is not None and (a == last).all(); last = a
c.close(); s = np.frombuffer(b''.join(c.snd), '<i2').reshape(-1, 2)/32768; print(len(c.snd), 'pictures in', round(time.time()-t), 's; black:', len(black), '; the same as the one before:', still); print('sound', round(len(s)/32000, 2), 's, peak', round(abs(s).max(), 2), ', loudness by scene', per(s, lambda q: round(float(np.sqrt((q**2).mean())), 2)))
S = scenes.solids(); N = list(S); b = open('build/assets.bin', 'rb').read(); at, rows = struct.unpack('>2I', b[8:16]); A = []
for r in range(rows):
    o, e = struct.unpack('>2I', b[at+r*4:at+r*4+8]); q = b[at+o:at+e]; eye, look = np.array(struct.unpack('>3f', q[:12])), np.array(struct.unpack('>9f', q[12:48])).reshape(3, 3); area = 1.6      # the sky, the sea and what stands before them
    for k in range(88, len(q), 40):
        i, = struct.unpack('>H', q[k:k+2])
        if N[i][0] == '*':
            p = look@(np.array(struct.unpack('>3f', q[k+8:k+20]))-eye); m = np.array(struct.unpack('>9h', q[k+20:k+38])).reshape(3, 3)/8192*struct.unpack('>h', q[k+38:k+40])[0]/256*64
            if p[2] < -12: w, h = np.linalg.norm(m[:, 0])*250/-p[2], np.linalg.norm(m[:, 1])*250/-p[2]; x, y = p[0]*250/-p[2]+160, 120-p[1]*250/-p[2]; area += max(0, min(320, x+w)-max(0, x-w))*max(0, min(240, y+h)-max(0, y-h))/76800
    A.append(area)
print('painted, in screens: mean %.1f, at most %.1f at picture %d' % (np.mean(A), max(A), np.argmax(A)), '; by scene, mean and most', per(A, lambda q: (round(float(np.mean(q)), 1), round(float(max(q)), 1))))
