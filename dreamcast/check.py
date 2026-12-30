"""python check.py: the demo played once: pictures missed, black or the same as the one before; how loud each bar is."""
from film import *
c = Demo(); N = many(); seen, black, still, last = [], 0, 0, None
for n in range(N+6):
    c.run(); a = np.asarray(c.image())[::4, ::4]; seen.append(c.word(6)); black += int(a.max() < 24); still += last is not None and bool((a == last).all()); last = a
s = np.frombuffer(b''.join(c.snd), '<i2').reshape(-1, 2)/32768; step = len(s)*112//(N+6)
print(N+6, 'sixtieths,', len(set(seen)), 'pictures; black', black, '; the same as the one before', still)
print('sound', round(len(s)/c.rate, 2), 's at', c.rate, ', the screen', round(c.fps, 3), 'a second; peak', round(float(abs(s).max()), 3), '; loudness by bar', [round(float(np.sqrt((s[i:i+step]**2).mean())), 2) for i in range(0, len(s)-step//2, step)])
