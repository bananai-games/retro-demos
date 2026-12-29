"""python gen/hues.py: assets/hues.txt, the machine's 256 hues at full light, read off its own screen
(python build.py hues makes the cartridge that shows them)."""
import sys, os; sys.path.insert(0, '.')
from shoot import *
c = Console(CORE, 'build/hues.j64', O)
for _ in range(90): c.run()
i = c.image().convert('RGB'); os.makedirs('assets', exist_ok=True)
open('assets/hues.txt', 'w').write('\n'.join(' '.join('%02X%02X%02X' % i.getpixel((16+x*16+8, 13+y*8+4)) for x in range(16)) for y in range(16))+'\n')
