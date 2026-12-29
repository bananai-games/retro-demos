"""python shoot.py 100 200 300: those pictures, in build/shots.png, with the console's own times."""
import sys, os; sys.path.insert(0, '../shared')
from console import Console, sheet
CORE = '../tools/vjag/virtualjaguar_libretro.dll'
O = dict(virtualjaguar_bios='disabled', virtualjaguar_usefastblitter='disabled', virtualjaguar_dram_timing='enabled', virtualjaguar_gpu_pipeline_timing='enabled', virtualjaguar_blitter_timing='enabled', virtualjaguar_true_color='disabled')
class Jaguar(Console):
    def image(s): i = Console.image(s); x = (i.width-320)//2; return i.crop((x, 0, x+320, 240))
def console(rom='build/demo.j64'): return Jaguar(CORE, rom, O)
if __name__ == '__main__':
    W = sorted(int(a) for a in sys.argv[1:]); c = console(); P = []
    for n in range(1, W[-1]+1):
        c.run()
        if n in W: P.append(c.image())
    print(sheet(P, 'build/shots.png', 4))
