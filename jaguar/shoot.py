"""python shoot.py 100 200 300: those pictures, in build/shots.png; "3:4.5" is bar 4.5 of scene 3.
Far apart, they are taken by several consoles at once, each started at its own row."""
import sys, os; sys.path.insert(0, '../shared')
from console import Console, sheet
CORE = '../tools/vjag/virtualjaguar_libretro.dll'
O = dict(virtualjaguar_bios='disabled', virtualjaguar_usefastblitter='disabled', virtualjaguar_dram_timing='enabled', virtualjaguar_gpu_pipeline_timing='enabled', virtualjaguar_blitter_timing='enabled', virtualjaguar_true_color='disabled')
class Jaguar(Console):
    def image(s): i = Console.image(s); x = (i.width-320)//2; return i.crop((x, 0, x+320, 239))      # the core leaves its last line black
def console(rom='build/demo.j64', row=0):
    if row:
        b = bytearray(open(rom, 'rb').read()); b[0x408:0x40c] = row.to_bytes(4, 'big'); rom = f'build/row{row}.j64'; open(rom, 'wb').write(b)
    c = Jaguar(CORE, rom, O)
    if row: os.remove(rom)
    return c
WAIT = 100                       # what the start takes, about, in pictures
def some(W):
    c = console(row=max(0, W[0]//3-8)); at = max(0, W[0]//3-8)*3; P = []
    for n in range(at-WAIT, W[-1]+1):
        c.run()
        if n in W: P.append(c.image())
    return P
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    B = [0, 12, 26, 38, 50, 62, 78]; W = [round((B[int(a.split(':')[0])]+float(a.split(':')[1]))*112) if ':' in a else int(a) for a in sys.argv[1:]]; W.sort(); G = [[W[0]]]
    for w in W[1:]: G[-1].append(w) if w-G[-1][-1] < 60 else G.append([w])
    with ProcessPoolExecutor(5) as p: P = sum(p.map(some, G), [])
    print(sheet(P, 'build/shots.png', 4))
