"""How each scene keeps up: pictures drawn against pictures of the television, and late ones."""
import sys, subprocess; sys.path.insert(0, '.')
from shoot import *
c = Console('build/demo.bin'); sym = {l.split()[-1]: int(l.split()[0], 16) & 65535 for l in subprocess.run(['../tools/sgdk/bin/nm.exe', 'build/demo.elf'], capture_output=True, text=True).stdout.splitlines() if len(l.split()) == 3}
r = lambda n: c.ram(sym[n]); old = None; n0 = 0; q0 = 0; l0 = 0
for n in range(1, int(sys.argv[1]) if len(sys.argv) > 1 else 8990):
    c.run(); s = r('scene')
    if s != old: old is not None and print('scene', old, 'from', n0, 'pictures', (q-q0) & 65535, 'of', n-n0, 'late', l-l0); old, n0, q0, l0 = s, n, r('pictures'), r('late')
    q, l = r('pictures'), r('late')
print('scene', old, 'from', n0, 'pictures', (q-q0) & 65535, 'of', n-n0, 'late', l-l0)
