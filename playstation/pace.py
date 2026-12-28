"""How many pictures a second each scene draws, and what a picture costs the processor."""
from shoot import *
import re
def symbol(n): return int(re.search(r'0x([0-9a-f]+)\s+'+n+r'\n', open('build/demo.map').read()).group(1), 16) & 0x1fffff
if __name__ == '__main__':
    c = console(); [c.run() for _ in range(84*112+200)]; a = np.frombuffer(c.ram(symbol('stat'), 96), '<u4').reshape(6, 4)
    for i, (n, s, m, d) in enumerate(a): print(i+1, n, 'pictures,', round(60*n/max(1, d), 1), 'a second; darks to prepare one: mean %.2f, longest %.2f' % (s/max(1, n)/263, m/263))
