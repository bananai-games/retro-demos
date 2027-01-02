"""Between the compiler and the assembler: python gen/zero.py name room, on build/name.asm.
1. Every module gets a zero page area of its own name: the linker puts the local names of two
   modules on the same bytes otherwise.
2. The variables the module uses most, those that stand still, move to the zero page, `room` bytes
   of them: an instruction that reaches them there takes a cycle and a byte less."""
import re, sys, collections
n, room = sys.argv[1], int(sys.argv[2]); L = open(f'build/{n}.asm').read().split('\n'); size = {}; at = {}; area = ''
for i, l in enumerate(L):
    if l.startswith('\t.area'): area = l.split()[1]
    m = re.match(r'(_\w+_\d{5}_\d+|_\w+_PARM_\d+):$', l)          # locals kept still, and what is handed over: of this module only
    if m and area == 'BSS' and (d := re.match(r'\t\.ds (\d+)$', L[i+1])) and int(d[1]) <= 4: size[m[1]] = int(d[1]); at[m[1]] = i
use = collections.Counter(); depth = 1; ref = re.compile(r'^(\t\w{3}\t)(\()?(_\w+)'); weight = 1
for l in L:
    w = re.search(r'count=([\d.]+)', l)
    if w: weight = float(w[1])
    m = ref.match(l)
    if m and m[3] in size: use[m[3]] += weight+1
pick = set()
for v, _ in use.most_common():
    if v.count('_PARM_') and n != 'game': continue
    if size[v] <= room: pick.add(v); room -= size[v]
out = []; skip = 0; moved = []
for i, l in enumerate(L):
    if skip: skip -= 1; continue
    m = re.match(r'(_\w+):$', l)
    if m and m[1] in pick and at[m[1]] == i: moved += [l, L[i+1]]; skip = 1; continue
    m = ref.match(l)
    if m and m[3] in pick: l = m[1]+'*'+l[len(m[1]):]
    out.append(l)
k = next(i for i, l in enumerate(out) if re.match(r'\t\.area ZP\s', l)); out[k] = f'\t.area ZP_{n} (PAG)'; out[k+1:k+1] = moved
open(f'build/{n}.asm', 'w', newline='\n').write(re.sub(r'\.area\tOSEG    ', f'.area OSEG_{n} ', '\n'.join(out))); print(n, 'zero page:', len(pick), 'moved,', room, 'bytes unused')
