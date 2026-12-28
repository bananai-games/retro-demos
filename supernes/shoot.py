"""python shoot.py 30 200 ... : those pictures, side by side in build/shots.png."""
import sys; sys.path.insert(0, '../shared')
from console import *
def console(core='bsnes', rom='build/demo.sfc'): return Console(f'../tools/cores/{core}_libretro.dll', rom)
if __name__ == '__main__':
    c = console(); want = [int(a) for a in sys.argv[1:]]; P = []
    for n in range(1, max(want)+1):
        c.run()
        if n in want: P.append(c.image())
    print(c.rate, c.fps, P[0].size, sheet(P, 'build/shots.png'))
