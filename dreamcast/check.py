"""python check.py: the demo played once: pictures missed, black or the same as the one before; how loud each scene is."""
from film import *
if __name__ == '__main__':
    c = Demo(); N = many(); seen, black, still, last = [], [], [], None
    for n in range(N+6):
        c.run(); a = np.frombuffer(c.pic, 'u1')[::61]; seen.append(c.word(6)); black += [n]*int(a[a != 255].max(initial=0) < 24); still += [n]*int(last is not None and bool((a == last).all())); last = a
    s = np.frombuffer(b''.join(c.snd), '<i2').reshape(-1, 2)/32768; k = len(s)/(N+6)*112; T = (0, 11, 24, 38, 53, 66, 80); by = lambda q: [sum(a*112 <= n < b*112 for n in q) for a, b in zip(T, T[1:])]
    print(N+6, 'sixtieths,', len(set(seen)), 'pictures; black, by scene', by(black), '; the same as the one before', by(still))
    print('sound', round(len(s)/c.rate, 2), 's, the screen', round(c.fps, 3), 'a second; peak', round(float(abs(s).max()), 3), '; at the limit', int((abs(s) > .999).sum()), '; loudness by scene', [round(float(np.sqrt((s[int(a*k):int(b*k)]**2).mean())), 2) for a, b in zip(T, T[1:])])
    leave()
