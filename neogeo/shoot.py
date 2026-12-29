"""The cartridge in Geolith's core, without a window. python shoot.py 100 400 ... : those pictures in build/shots.png."""
import sys; sys.path.insert(0, '../shared')
from console import Console as C_, sheet
import subprocess
OPT = {'geolith_system_type': 'aes', 'geolith_overscan_t': '8', 'geolith_overscan_b': '8', 'geolith_overscan_l': '0', 'geolith_overscan_r': '0', 'geolith_palette': 'raw'}
def Console(): return C_('../tools/geolith/geolith_libretro.dll', 'build/demo.neo', OPT)
def where(name): return next(int(l.split()[0], 16) & 0xffff for l in subprocess.run(['../tools/sgdk/bin/nm.exe', 'build/demo.elf'], capture_output=True, text=True).stdout.splitlines() if l.split()[-1] == name)
if __name__ == '__main__':
    want = [int(a) for a in sys.argv[1:]]; c = Console(); got = []
    for n in range(1, max(want)+1):
        c.run()
        if n in want: got.append(c.image())
    print(c.fps, c.rate, got[0].size, sheet(got, 'build/shots.png', 4, 1 if len(got) > 3 else 2))
