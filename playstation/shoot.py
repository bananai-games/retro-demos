"""python shoot.py 30 200 ... : those pictures, side by side in build/shots.png."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared')); from console import *
OPT = {'pcsx_rearmed_bios': 'HLE', 'pcsx_rearmed_drc': 'enabled', 'pcsx_rearmed_icache_emulation': 'enabled', 'pcsx_rearmed_spu_interpolation': 'gaussian', 'pcsx_rearmed_spu_reverb': 'enabled', 'pcsx_rearmed_dithering': 'enabled', 'pcsx_rearmed_show_bios_bootlogo': 'disabled', 'pcsx_rearmed_frameskip_type': 'disabled', 'pcsx_rearmed_neon_enhancement_enable': 'disabled'}
def console(rom='build/demo.exe'): return Console('../tools/cores/pcsx_rearmed_libretro.dll', rom, OPT)
if __name__ == '__main__':
    a = sys.argv[1:]; rom = 'build/demo.exe'
    if a[0].endswith('.exe'): rom = a.pop(0)
    N = sorted(int(x) for x in a); c = console(rom); P = []
    for n in range(1, N[-1]+1):
        c.run()
        if n in N: P.append(c.image())
    print([p.size for p in P[:3]], c.fps, c.rate, sheet(P, 'build/shots.png', 4, 1))
