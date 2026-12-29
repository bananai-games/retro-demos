"""python shoot.py 100 200 300: those pictures of the demo, in build/shots.png; "b4.5" is bar 4.5.
Far apart, they are taken by several consoles at once, each started at its own row."""
import sys, os, re, shutil; sys.path.insert(0, '../shared')
from console import Console, sheet
from build import BOOT, boot
CORE = '../tools/sat/mednafen_saturn_libretro.dll'
O = dict(beetle_saturn_region='North America', beetle_saturn_cart='None', beetle_saturn_initial_scanline='0', beetle_saturn_last_scanline='239', beetle_saturn_horizontal_overscan='0', beetle_saturn_midsync='disabled')
class Saturn(Console):
    def image(s): i = Console.image(s); x = (i.width-320)//2; return i.crop((x, 0, x+320, 240))
def console(first=0):
    """first: the picture to start from; each such console has a folder of its own, where the core looks for its files."""
    disc = os.path.abspath('build/disc.cue')
    if not first: return Saturn(CORE, disc, O)
    d = f'build/from{first}'; os.makedirs(d+'/build', exist_ok=True); open(f'{d}/build/{BOOT}', 'wb').write(boot(first)); core, here = os.path.abspath(CORE), os.getcwd(); os.chdir(d)
    try: return Saturn(core, disc, O)
    finally: os.chdir(here); shutil.rmtree(d, ignore_errors=True)
def start(c):
    """Runs until the demo begins; how many pictures it took."""
    at = int(re.search(r'0x0*([0-9a-f]+)\s+_pictures\n', open('build/demo.map').read())[1], 16) & 0xfffff
    for n in range(1, 2000):
        c.run()
        if n > 30 and any(c.ram(0x100000+at, 4)): return n
    raise SystemExit('it does not begin: %s' % bytes(c.ram(0x100ff8, 4)).hex())
def some(W):
    a = max(0, W[0]-8)//2; c = console(a); o = []; n = start(c)*0+a*2+1
    for w in W:
        while n < w: c.run(); n += 1
        o.append(c.image())
    return o
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    W = sorted(int(float(a[1:])*112) if a[0] == 'b' else int(a) for a in sys.argv[1:]); G = []
    for w in W:
        if G and w-G[-1][-1] < 60: G[-1].append(w)
        else: G.append([w])
    with ProcessPoolExecutor(6, max_tasks_per_child=1) as p: P = sum(p.map(some, G), [])
    sheet(P, 'build/shots.png', 4); print(P[0].size, len(P))
